"""Quick test script to verify smart routing."""
import requests
import json

API_URL = "http://localhost:8002/v1/chat/completions"

print("="*80)
print("TEST 1: Simple Prompt (Expected: gpt-4o-mini)")
print("="*80)

response1 = requests.post(
    API_URL,
    json={
        "model": "auto",
        "messages": [{"role": "user", "content": "Say hello!"}]
    }
)

if response1.status_code == 200:
    data1 = response1.json()
    print(f"✅ SUCCESS")
    print(f"Model Used: {data1['model']}")
    print(f"Response: {data1['choices'][0]['message']['content']}")
    print(f"Tokens: {data1['usage']['prompt_tokens']} in, {data1['usage']['completion_tokens']} out")
else:
    print(f"❌ FAILED: {response1.status_code}")
    print(response1.text)

print("\n" + "="*80)
print("TEST 2: Complex Coding Prompt (Expected: gpt-4o)")
print("="*80)

response2 = requests.post(
    API_URL,
    json={
        "model": "auto",
        "messages": [{
            "role": "user",
            "content": "Write a complex Python script to calculate Fibonacci sequence using recursion with memoization."
        }]
    }
)

if response2.status_code == 200:
    data2 = response2.json()
    print(f"✅ SUCCESS")
    print(f"Model Used: {data2['model']}")
    print(f"Response: {data2['choices'][0]['message']['content'][:200]}...")
    print(f"Tokens: {data2['usage']['prompt_tokens']} in, {data2['usage']['completion_tokens']} out")
else:
    print(f"❌ FAILED: {response2.status_code}")
    print(response2.text)

print("\n" + "="*80)
print("VERIFICATION COMPLETE")
print("="*80)
