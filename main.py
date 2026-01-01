from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
import uvicorn
import time
import asyncio
import litellm
import os
import uuid
from sqlalchemy.orm import Session

# Configure LiteLLM
os.environ["GEMINI_API_KEY"] = os.getenv("GEMINI_API_KEY", "")
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY", os.getenv("GEMINI_API_KEY", ""))
litellm.drop_params = True  # Drop unsupported params automatically
litellm.set_verbose = False  # Disable verbose logging

from database import init_db, get_db_session, RequestLog
from router import ModelRouter

# Retry configuration
MAX_RETRIES = 5
INITIAL_BACKOFF_SECONDS = 15.0  # Start with 15s since Gemini rate limits can be ~60s

# Mock mode - set to True to test without API calls (useful when quota exhausted)
MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true"


def create_mock_response(model_name: str, messages: list):
    """Create a mock LLM response for testing when API is unavailable."""
    last_message = messages[-1]["content"] if messages else "Hello"
    mock_content = f"[MOCK RESPONSE] This is a simulated response to: '{last_message[:50]}...'" if len(last_message) > 50 else f"[MOCK RESPONSE] This is a simulated response to: '{last_message}'"
    
    prompt_tokens = len(last_message.split()) * 2
    completion_tokens = 25
    
    # Create a simple object with attributes
    class MockObject:
        pass
    
    # Build usage
    usage = MockObject()
    usage.prompt_tokens = prompt_tokens
    usage.completion_tokens = completion_tokens
    usage.total_tokens = prompt_tokens + completion_tokens
    
    # Build message
    message = MockObject()
    message.role = "assistant"
    message.content = mock_content
    
    # Build choice
    choice = MockObject()
    choice.index = 0
    choice.message = message
    choice.finish_reason = "stop"
    
    # Build response
    response = MockObject()
    response.id = f"mock-{uuid.uuid4().hex[:8]}"
    response.object = "chat.completion"
    response.created = int(time.time())
    response.model = model_name
    response.choices = [choice]
    response.usage = usage
    
    return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager for the FastAPI application.
    Handles startup and shutdown events.
    """
    # Startup: Initialize database tables
    print("🚀 Initializing database...")
    init_db()
    print("✅ Database initialized successfully")
    
    yield
    
    # Shutdown: Cleanup if needed
    print("👋 Shutting down...")


app = FastAPI(
    title="Smart-Switch LLM Gateway",
    description="OpenAI-compatible API Gateway with intelligent routing",
    version="1.0.0",
    lifespan=lifespan
)

# Initialize the router
router = ModelRouter()


# ============================================================================
# Pydantic Models (OpenAI-Compatible)
# ============================================================================

class Message(BaseModel):
    """A chat message in the conversation."""
    role: str = Field(..., description="Role of the message author (system, user, assistant)")
    content: str = Field(..., description="Content of the message")
    name: Optional[str] = Field(None, description="Name of the author")


class ChatCompletionRequest(BaseModel):
    """OpenAI-compatible chat completion request."""
    model: str = Field(default="gpt-4o-mini", description="Model to use (will be overridden by router)")
    messages: List[Message] = Field(..., description="List of messages in the conversation")
    temperature: Optional[float] = Field(1.0, ge=0.0, le=2.0, description="Sampling temperature")
    top_p: Optional[float] = Field(1.0, ge=0.0, le=1.0, description="Nucleus sampling parameter")
    n: Optional[int] = Field(1, ge=1, description="Number of completions to generate")
    stream: Optional[bool] = Field(False, description="Whether to stream responses")
    stop: Optional[Union[str, List[str]]] = Field(None, description="Stop sequences")
    max_tokens: Optional[int] = Field(None, description="Maximum tokens to generate")
    presence_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0)
    frequency_penalty: Optional[float] = Field(0.0, ge=-2.0, le=2.0)
    logit_bias: Optional[Dict[str, float]] = Field(None)
    user: Optional[str] = Field(None, description="Unique user identifier")


class ChatCompletionChoice(BaseModel):
    """A single completion choice."""
    index: int
    message: Message
    finish_reason: Optional[str] = None


class Usage(BaseModel):
    """Token usage statistics."""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletionResponse(BaseModel):
    """OpenAI-compatible chat completion response."""
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatCompletionChoice]
    usage: Usage


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify the service is running.
    """
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "service": "smart-switch-router",
            "version": "1.0.0"
        }
    )


@app.post("/v1/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(
    request: ChatCompletionRequest,
    db: Session = Depends(get_db_session)
):
    """
    OpenAI-compatible chat completions endpoint with intelligent routing.
    
    This endpoint:
    1. Analyzes the incoming prompt
    2. Routes to the most cost-effective model based on complexity
    3. Logs metrics to the database
    4. Returns an OpenAI-compatible response
    """
    start_time = time.time()
    
    try:
        # Extract the last user message for classification
        user_messages = [msg for msg in request.messages if msg.role == "user"]
        if not user_messages:
            raise HTTPException(status_code=400, detail="No user messages found in request")
        
        last_user_message = user_messages[-1].content
        
        # Route the request based on complexity
        routing_decision = router.route(last_user_message)
        selected_model = routing_decision.selected_model
        
        print(f"📊 Routing Decision: {routing_decision.reasoning} → {selected_model}")
        
        # Prepare messages for LiteLLM
        messages = [{"role": msg.role, "content": msg.content} for msg in request.messages]
        
        # Prepare parameters - only include what the model supports
        litellm_params = {
            "model": selected_model,
            "messages": messages,
            "temperature": request.temperature,
            "top_p": request.top_p,
        }
        
        # Add optional parameters only if specified
        if request.max_tokens:
            litellm_params["max_tokens"] = request.max_tokens
        if request.stop:
            litellm_params["stop"] = request.stop
            
        # Only add these for OpenAI models (Gemini doesn't support them)
        if not selected_model.startswith("gemini/"):
            litellm_params["presence_penalty"] = request.presence_penalty
            litellm_params["frequency_penalty"] = request.frequency_penalty
        
        # Use mock mode if enabled (for testing without API)
        if MOCK_MODE:
            print("🎭 MOCK MODE: Generating simulated response")
            response = create_mock_response(selected_model, messages)
        else:
            # Call LiteLLM with retry logic for rate limits
            response = None
            last_error = None
            
            for attempt in range(MAX_RETRIES):
                try:
                    response = litellm.completion(**litellm_params)
                    break  # Success - exit retry loop
                except (litellm.RateLimitError, litellm.BadRequestError) as e:
                    error_str = str(e).lower()
                    # Check if it's actually a rate limit error (429 or quota exceeded)
                    if "429" in error_str or "quota" in error_str or "rate" in error_str:
                        last_error = e
                        if attempt < MAX_RETRIES - 1:
                            wait_time = INITIAL_BACKOFF_SECONDS * (2 ** attempt)
                            print(f"⏳ Rate limited. Retrying in {wait_time:.1f}s (attempt {attempt + 1}/{MAX_RETRIES})...")
                            await asyncio.sleep(wait_time)
                        else:
                            print(f"❌ Rate limit exceeded after {MAX_RETRIES} retries")
                            raise
                    else:
                        raise  # Re-raise if it's not a rate limit error
            
            if response is None:
                raise last_error or Exception("No response received")
        
        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000
        
        # Extract token usage
        tokens_in = response.usage.prompt_tokens
        tokens_out = response.usage.completion_tokens
        
        # Calculate costs
        actual_cost = router.calculate_cost(selected_model, tokens_in, tokens_out)
        savings = router.calculate_savings(selected_model, tokens_in, tokens_out)
        
        # Log to database
        log_entry = RequestLog(
            prompt_text=last_user_message,
            complexity_score=routing_decision.complexity_score,
            selected_model=selected_model,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            actual_cost=actual_cost,
            savings_vs_premium=savings,
            latency_ms=latency_ms
        )
        db.add(log_entry)
        db.commit()
        
        print(f"💰 Cost: ${actual_cost:.4f} | Savings: ${savings:.4f} | Latency: {latency_ms:.0f}ms")
        
        # Convert LiteLLM response to our format
        return ChatCompletionResponse(
            id=response.id,
            object="chat.completion",
            created=response.created,
            model=selected_model,
            choices=[
                ChatCompletionChoice(
                    index=choice.index,
                    message=Message(
                        role=choice.message.role,
                        content=choice.message.content
                    ),
                    finish_reason=choice.finish_reason
                )
                for choice in response.choices
            ],
            usage=Usage(
                prompt_tokens=tokens_in,
                completion_tokens=tokens_out,
                total_tokens=tokens_in + tokens_out
            )
        )
        
    except Exception as e:
        # Log error and re-raise
        print(f"❌ Error processing request: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@app.get("/v1/models")
async def list_models():
    """
    List available models (OpenAI-compatible endpoint).
    """
    return {
        "object": "list",
        "data": [
            {"id": "gemini-1.5-flash", "object": "model", "owned_by": "google"},
            {"id": "gemini-1.5-pro", "object": "model", "owned_by": "google"},
            {"id": "gpt-4o-mini", "object": "model", "owned_by": "openai"},
            {"id": "gpt-4o", "object": "model", "owned_by": "openai"},
        ]
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
