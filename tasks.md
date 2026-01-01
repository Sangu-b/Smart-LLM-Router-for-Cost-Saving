# ---

**📝 Tasks Specification: LLM Smart-Router Phase 1**

## **Phase 1: Environment & Foundation**

* **\[ \] Task 001:** Initialize a new Python 12 project with pyproject.toml or requirements.txt.  
  * *Dependencies:* fastapi, uvicorn, litellm, sqlalchemy, psycopg2-binary, python-dotenv.  
* **\[ \] Task 002:** Create a .env file template with keys for OpenAI, Anthropic, and your PostgreSQL connection string.  
* **\[ \] Task 003:** Set up a basic FastAPI app structure with a single "health check" endpoint (/health).

## **Phase 2: Data Persistence (PostgreSQL)**

* **\[ \] Task 004:** Implement the SQLAlchemy Database Model (database.py) based on the request\_logs schema in the spec.md.  
* **\[ \] Task 005:** Create a database connection utility to handle session creation and table initialization on startup.

## **Phase 3: The Routing Engine**

* **\[ \] Task 006:** Implement the ComplexityClassifier class.  
  * *Approach:* Use a tiny local model (via Ollama/Phi-3) or a keyword-based heuristic to return a score of 1 (Easy), 2 (Medium), or 3 (Hard).  
* **\[ \] Task 007:** Implement the ModelRouter logic.  
  * *Requirement:* Match the complexity score to a model string (e.g., 1 \-\> gpt-4o-mini, 3 \-\> gpt-4o).

## **Phase 4: The Proxy API Layer**

* **\[ \] Task 008:** Create the POST /v1/chat/completions endpoint.  
  * *Workflow:* Intercept request → Classify → Route via litellm.completion() → Log result to DB → Return response to user.  
* **\[ \] Task 009:** Ensure the response format perfectly matches the OpenAI SDK format.

## **Phase 5: Verification & Testing**

* **\[ \] Task 010:** Write a test script (test\_router.py) that sends three different prompts (simple greeting, math problem, and coding request) and verifies they were routed to different models in the database.

### ---

