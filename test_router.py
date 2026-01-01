"""
Test script for the Smart-Switch LLM Gateway.

This script sends three different types of prompts to verify the routing logic:
1. Simple greeting (Tier 1 - Easy)
2. Math problem (Tier 3 - Hard)
3. Coding request (Tier 3 - Hard)

Then queries the database to verify routing decisions and display cost savings.
"""
import requests
import json
import time
from database import get_db, RequestLog
from sqlalchemy import func


# Configuration
API_BASE_URL = "http://localhost:8000"
ENDPOINT = f"{API_BASE_URL}/v1/chat/completions"


def send_chat_request(prompt: str, description: str):
    """Send a chat completion request to the gateway."""
    print(f"\n{'='*80}")
    print(f"📤 Testing: {description}")
    print(f"{'='*80}")
    print(f"Prompt: {prompt}")
    
    payload = {
        "model": "gpt-4o",  # This will be overridden by the router
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 150
    }
    
    try:
        start_time = time.time()
        response = requests.post(ENDPOINT, json=payload, timeout=30)
        elapsed_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success! (HTTP {response.status_code})")
            print(f"⏱️  Latency: {elapsed_time*1000:.0f}ms")
            print(f"🤖 Model Used: {data['model']}")
            print(f"📊 Tokens: {data['usage']['prompt_tokens']} in, {data['usage']['completion_tokens']} out")
            print(f"💬 Response: {data['choices'][0]['message']['content'][:200]}...")
            return True
        else:
            print(f"❌ Failed with HTTP {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {str(e)}")
        return False


def test_health_check():
    """Test the health check endpoint."""
    print(f"\n{'='*80}")
    print("🏥 Testing Health Check")
    print(f"{'='*80}")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed!")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed with HTTP {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Health check request failed: {str(e)}")
        print("💡 Make sure the server is running with: uvicorn main:app --reload")
        return False


def verify_database_routing():
    """Query the database to verify routing decisions."""
    print(f"\n{'='*80}")
    print("📊 DATABASE VERIFICATION")
    print(f"{'='*80}")
    
    try:
        with get_db() as db:
            # Get all logs
            logs = db.query(RequestLog).order_by(RequestLog.timestamp.desc()).limit(10).all()
            
            if not logs:
                print("⚠️  No requests logged yet in the database")
                return
            
            print(f"\nFound {len(logs)} recent requests:\n")
            
            # Display table header
            print(f"{'ID':<5} {'Complexity':<12} {'Model':<20} {'Tokens In':<10} {'Tokens Out':<11} {'Cost':<10} {'Savings':<10}")
            print("-" * 90)
            
            total_cost = 0
            total_savings = 0
            complexity_counts = {1: 0, 2: 0, 3: 0}
            
            for log in logs:
                complexity_counts[log.complexity_score] += 1
                total_cost += log.actual_cost
                total_savings += log.savings_vs_premium
                
                print(f"{log.id:<5} "
                      f"Tier {log.complexity_score} ({['Easy', 'Med', 'Hard'][log.complexity_score-1]:<4}) "
                      f"{log.selected_model:<20} "
                      f"{log.tokens_in:<10} "
                      f"{log.tokens_out:<11} "
                      f"${log.actual_cost:<9.4f} "
                      f"${log.savings_vs_premium:<9.4f}")
            
            # Summary
            print("\n" + "="*80)
            print("📈 SUMMARY")
            print("="*80)
            print(f"Tier 1 (Easy):   {complexity_counts[1]} requests")
            print(f"Tier 2 (Medium): {complexity_counts[2]} requests")
            print(f"Tier 3 (Hard):   {complexity_counts[3]} requests")
            print(f"\n💰 Total Cost:    ${total_cost:.4f}")
            print(f"💵 Total Savings: ${total_savings:.4f}")
            
            if total_savings > 0:
                savings_percentage = (total_savings / (total_cost + total_savings)) * 100
                print(f"📊 Cost Reduction: {savings_percentage:.1f}%")
            
            # Verify routing logic
            print("\n🔍 ROUTING VERIFICATION:")
            tier_1_logs = [l for l in logs if l.complexity_score == 1]
            tier_2_logs = [l for l in logs if l.complexity_score == 2]
            tier_3_logs = [l for l in logs if l.complexity_score == 3]
            
            if tier_1_logs:
                tier_1_models = set(l.selected_model for l in tier_1_logs)
                print(f"✅ Tier 1 (Easy) → {', '.join(tier_1_models)}")
            
            if tier_2_logs:
                tier_2_models = set(l.selected_model for l in tier_2_logs)
                print(f"✅ Tier 2 (Medium) → {', '.join(tier_2_models)}")
            
            if tier_3_logs:
                tier_3_models = set(l.selected_model for l in tier_3_logs)
                print(f"✅ Tier 3 (Hard) → {', '.join(tier_3_models)}")
                
    except Exception as e:
        print(f"❌ Database verification failed: {str(e)}")


def main():
    """Run all tests."""
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                  SMART-SWITCH LLM GATEWAY TEST SUITE                          ║
╚═══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Test 1: Health Check
    if not test_health_check():
        print("\n❌ Server is not responding. Please start it first!")
        print("Run: uvicorn main:app --reload")
        return
    
    # Test 2: Simple Greeting (Tier 1 - Easy)
    send_chat_request(
        "Hello! How are you today?",
        "Simple Greeting (Expected: Tier 1 - Easy → gpt-4o-mini)"
    )
    
    time.sleep(1)  # Brief pause between requests
    
    # Test 3: Math Problem (Tier 3 - Hard)
    send_chat_request(
        "Solve this equation: If x^2 + 5x + 6 = 0, what are the values of x?",
        "Math Problem (Expected: Tier 3 - Hard → gpt-4o)"
    )
    
    time.sleep(1)
    
    # Test 4: Coding Request (Tier 3 - Hard)
    send_chat_request(
        "Write a Python function to implement binary search on a sorted list.",
        "Coding Request (Expected: Tier 3 - Hard → gpt-4o)"
    )
    
    time.sleep(1)
    
    # Test 5: Medium Complexity (Tier 2)
    send_chat_request(
        "Summarize the key differences between REST and GraphQL APIs.",
        "Technical Summary (Expected: Tier 2 - Medium → gpt-4o-mini)"
    )
    
    # Verify routing in database
    time.sleep(2)  # Give database time to commit
    verify_database_routing()
    
    print("\n" + "="*80)
    print("✅ Test suite completed!")
    print("="*80)


if __name__ == "__main__":
    main()
