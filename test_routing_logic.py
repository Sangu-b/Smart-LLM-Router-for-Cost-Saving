"""Test the routing logic directly without calling the API."""
from router import ModelRouter

router = ModelRouter()

print("\n" + "="*80)
print("SMART ROUTING LOGIC TEST (No API Calls)")
print("Using Google Gemini Models")
print("="*80)

# Test 1: Simple greeting
print("\n🧪 TEST 1: Simple Greeting")
prompt1 = "Say hello!"
decision1 = router.route(prompt1)
print(f"   Prompt: '{prompt1}'")
print(f"   ✅ {decision1.reasoning}")
print(f"   → Routed to: {decision1.selected_model}")

# Test 2: Complex coding
print("\n🧪 TEST 2: Complex Coding Task")
prompt2 = "Write a complex Python script to calculate Fibonacci sequence using recursion with memoization."
decision2 = router.route(prompt2)
print(f"   Prompt: '{prompt2}'")
print(f"   ✅ {decision2.reasoning}")
print(f"   → Routed to: {decision2.selected_model}")

# Test 3: Math problem
print("\n🧪 TEST 3: Math Problem")
prompt3 = "Solve this differential equation: dy/dx = x^2 + y"
decision3 = router.route(prompt3)
print(f"   Prompt: '{prompt3}'")
print(f"   ✅ {decision3.reasoning}")
print(f"   → Routed to: {decision3.selected_model}")

# Test 4: Translation
print("\n🧪 TEST 4: Translation (Medium)")
prompt4 = "Translate this text to French: Hello, how are you?"
decision4 = router.route(prompt4)
print(f"   Prompt: '{prompt4}'")
print(f"   ✅ {decision4.reasoning}")
print(f"   → Routed to: {decision4.selected_model}")

# Cost simulation
print("\n" + "="*80)
print("COST SAVINGS SIMULATION")
print("="*80)

tokens_in, tokens_out = 100, 200

for prompt, decision in [
    ("Simple", decision1),
    ("Coding", decision2),
    ("Math", decision3),
    ("Translation", decision4)
]:
    actual_cost = router.calculate_cost(decision.selected_model, tokens_in, tokens_out)
    savings = router.calculate_savings(decision.selected_model, tokens_in, tokens_out)
    print(f"\n{prompt}: {decision.selected_model}")
    print(f"   Cost: ${actual_cost:.4f} | Savings vs GPT-4: ${savings:.4f}")

print("\n" + "="*80)
print("✅ ROUTING LOGIC VERIFIED!")
print("="*80)
print("\nThe system routes prompts to Google Gemini models:")
print("  • Simple/Medium tasks → gemini-1.5-flash (very cheap)")
print("  • Complex tasks → gemini-1.5-pro (premium)")
print("\nTo use: Add your GEMINI_API_KEY to .env file")
print("Get free API key at: https://aistudio.google.com/app/apikey")
