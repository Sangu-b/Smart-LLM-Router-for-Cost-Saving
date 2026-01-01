"""Check recent routing decisions from the database."""
from database import get_db, RequestLog

print("\n" + "="*80)
print("RECENT ROUTING DECISIONS")
print("="*80)

with get_db() as db:
    logs = db.query(RequestLog).order_by(RequestLog.timestamp.desc()).limit(10).all()
    
    if not logs:
        print("No requests logged yet.")
    else:
        for log in logs:
            tier_name = ["Easy", "Medium", "Hard"][log.complexity_score - 1]
            print(f"\n📝 Prompt: {log.prompt_text[:60]}...")
            print(f"   Tier {log.complexity_score} ({tier_name}) → {log.selected_model}")
            if log.tokens_in > 0:
                print(f"   Tokens: {log.tokens_in} in, {log.tokens_out} out")
                print(f"   Cost: ${log.actual_cost:.4f} | Saved: ${log.savings_vs_premium:.4f}")

print("\n" + "="*80)
