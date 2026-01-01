"""
Intelligent routing engine for the Smart-Switch LLM Gateway.

This module contains:
- ComplexityClassifier: Analyzes prompts and assigns complexity scores
- ModelRouter: Maps complexity scores to appropriate LLM models
"""
import re
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class RoutingDecision:
    """Result of the routing decision."""
    complexity_score: int
    selected_model: str
    reasoning: str


class ComplexityClassifier:
    """
    Analyzes incoming prompts and classifies them by complexity.
    
    Returns a score of:
    - 1 (Easy): Simple greetings, formatting, basic questions
    - 2 (Medium): Data extraction, translation, moderate reasoning
    - 3 (Hard): Complex coding, legal analysis, advanced reasoning, math
    """
    
    # Keywords for each tier (lowercase for case-insensitive matching)
    TIER_3_KEYWORDS = [
        # Programming & Technical
        'code', 'function', 'algorithm', 'debug', 'refactor', 'implement',
        'class', 'api', 'database', 'sql', 'regex', 'optimize',
        'architecture', 'design pattern', 'bug', 'error', 'exception',
        
        # Advanced Reasoning
        'analyze', 'compare', 'evaluate', 'critique', 'argue',
        'proof', 'theorem', 'calculate', 'solve', 'derive',
        
        # Legal & Professional
        'legal', 'contract', 'compliance', 'regulation', 'policy',
        'lawsuit', 'liability', 'terms and conditions',
        
        # Math & Science
        'equation', 'formula', 'integrate', 'differentiate',
        'probability', 'statistics', 'quantum', 'molecular'
    ]
    
    TIER_2_KEYWORDS = [
        # Data Processing
        'extract', 'parse', 'transform', 'convert', 'format',
        'translate', 'summarize', 'categorize', 'classify',
        
        # Moderate Reasoning
        'explain', 'describe', 'outline', 'list', 'compare',
        'difference', 'similarity', 'pros and cons',
        
        # Content Creation
        'write', 'draft', 'create', 'generate', 'compose',
        'rewrite', 'paraphrase', 'edit'
    ]
    
    TIER_1_KEYWORDS = [
        # Simple Interactions
        'hello', 'hi', 'hey', 'thanks', 'thank you', 'bye',
        'what is', 'who is', 'where is', 'when is',
        
        # Basic Formatting
        'bold', 'italic', 'format', 'capitalize', 'uppercase', 'lowercase'
    ]
    
    def __init__(self):
        """Initialize the complexity classifier."""
        pass
    
    def classify(self, prompt: str) -> int:
        """
        Classify a prompt's complexity level.
        
        Args:
            prompt: The user's input prompt
            
        Returns:
            Complexity score (1, 2, or 3)
        """
        if not prompt or len(prompt.strip()) == 0:
            return 1  # Empty prompts are trivial
        
        prompt_lower = prompt.lower()
        
        # Check for Tier 3 (Hard) keywords
        tier_3_count = sum(1 for keyword in self.TIER_3_KEYWORDS if keyword in prompt_lower)
        if tier_3_count > 0:
            return 3
        
        # Check for Tier 2 (Medium) keywords
        tier_2_count = sum(1 for keyword in self.TIER_2_KEYWORDS if keyword in prompt_lower)
        if tier_2_count > 0:
            return 2
        
        # Check for Tier 1 (Easy) keywords
        tier_1_count = sum(1 for keyword in self.TIER_1_KEYWORDS if keyword in prompt_lower)
        if tier_1_count > 0:
            return 1
        
        # Heuristics for unknown prompts
        # Long, complex prompts are likely harder
        if len(prompt) > 500:
            return 3
        elif len(prompt) > 200:
            return 2
        
        # Check for question marks (questions are typically medium complexity)
        if '?' in prompt:
            return 2
        
        # Default to Easy for very short prompts
        if len(prompt) < 50:
            return 1
        
        # Default to Medium for everything else
        return 2


class ModelRouter:
    """
    Maps complexity scores to appropriate LLM models.
    
    Routing strategy:
    - Tier 1 (Easy): Use cheapest model (gemini-2.0-flash)
    - Tier 2 (Medium): Use balanced model (gemini-2.0-flash)
    - Tier 3 (Hard): Use premium model (gemini-1.5-pro-latest)
    """
    
    # Model mapping configuration
    MODEL_MAP: Dict[int, str] = {
        1: "gemini/gemini-2.0-flash",      # Tier 1: Easy tasks (free tier available)
        2: "gemini/gemini-2.0-flash",      # Tier 2: Medium tasks
        3: "gemini/gemini-1.5-pro-latest"  # Tier 3: Hard tasks
    }
    
    # Cost per 1M tokens (approximate, as of 2024)
    MODEL_COSTS: Dict[str, Dict[str, float]] = {
        "gemini/gemini-2.0-flash": {"input": 0.10, "output": 0.40},  # Very cheap
        "gemini/gemini-1.5-pro-latest": {"input": 1.25, "output": 5.00},
        "gemini-1.5-flash": {"input": 0.075, "output": 0.30},
        "gemini-1.5-pro": {"input": 1.25, "output": 5.00},
        "gpt-4o-mini": {"input": 0.15, "output": 0.60},
        "gpt-4o": {"input": 2.50, "output": 10.00},
        "claude-3-5-sonnet-20241022": {"input": 3.00, "output": 15.00},
        "llama-3-8b": {"input": 0.05, "output": 0.08}  # Approximate for hosted version
    }
    
    # Premium model to compare against for savings calculation
    PREMIUM_MODEL = "gemini/gemini-1.5-pro-latest"
    
    def __init__(self):
        """Initialize the model router."""
        self.classifier = ComplexityClassifier()
    
    def route(self, prompt: str) -> RoutingDecision:
        """
        Analyze a prompt and determine which model to route it to.
        
        Args:
            prompt: The user's input prompt
            
        Returns:
            RoutingDecision with complexity score, model, and reasoning
        """
        # Classify the prompt
        complexity = self.classifier.classify(prompt)
        
        # Select the appropriate model
        model = self.MODEL_MAP.get(complexity, "gpt-4o-mini")
        
        # Generate reasoning
        tier_names = {1: "Easy", 2: "Medium", 3: "Hard"}
        reasoning = f"Classified as Tier {complexity} ({tier_names[complexity]})"
        
        return RoutingDecision(
            complexity_score=complexity,
            selected_model=model,
            reasoning=reasoning
        )
    
    def calculate_cost(self, model: str, tokens_in: int, tokens_out: int) -> float:
        """
        Calculate the cost of a request in dollars.
        
        Args:
            model: Model name
            tokens_in: Input tokens
            tokens_out: Output tokens
            
        Returns:
            Cost in dollars
        """
        if model not in self.MODEL_COSTS:
            # Default to gemini-flash costs if model not found
            model = "gemini/gemini-2.0-flash"
        
        costs = self.MODEL_COSTS[model]
        input_cost = (tokens_in / 1_000_000) * costs["input"]
        output_cost = (tokens_out / 1_000_000) * costs["output"]
        
        return input_cost + output_cost
    
    def calculate_savings(self, actual_model: str, tokens_in: int, tokens_out: int) -> float:
        """
        Calculate savings vs using the premium model.
        
        Args:
            actual_model: Model that was actually used
            tokens_in: Input tokens
            tokens_out: Output tokens
            
        Returns:
            Savings in dollars (positive if saved money)
        """
        premium_cost = self.calculate_cost(self.PREMIUM_MODEL, tokens_in, tokens_out)
        actual_cost = self.calculate_cost(actual_model, tokens_in, tokens_out)
        
        return premium_cost - actual_cost
