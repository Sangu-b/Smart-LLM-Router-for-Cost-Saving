# Smart-Switch LLM Gateway - Setup Guide

## ✅ Project Complete!

All 5 phases have been successfully implemented:
- ✅ Phase 1: FastAPI app with health endpoint
- ✅ Phase 2: SQLAlchemy database with SQLite
- ✅ Phase 3: Intelligent routing engine
- ✅ Phase 4: OpenAI-compatible API with LiteLLM
- ✅ Phase 5: Comprehensive test suite

## 🚀 Quick Start with Google Gemini

### 1. Get Your Free Gemini API Key

Visit: https://aistudio.google.com/app/apikey

Click "Create API Key" - it's completely free with generous limits!

### 2. Add API Key to .env

Edit `.env` file and add your key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### 3. Start the Server

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

### 4. Test the Smart Routing

In a new terminal:
```powershell
.\.venv\Scripts\python.exe quick_test.py
```

Or use the full test suite:
```powershell
.\.venv\Scripts\python.exe test_router.py
```

## 📊 Current Routing Configuration

- **Tier 1 (Easy)**: `gemini-1.5-flash` - Simple greetings, basic questions
- **Tier 2 (Medium)**: `gemini-1.5-flash` - Data extraction, translations
- **Tier 3 (Hard)**: `gemini-1.5-pro` - Complex coding, math, analysis

## 💰 Cost Savings

Using Gemini Flash instead of Pro for simple tasks saves ~50% on costs!

### Gemini Pricing (per 1M tokens):
- **gemini-1.5-flash**: $0.075 input / $0.30 output (FREE tier available)
- **gemini-1.5-pro**: $1.25 input / $5.00 output

## 📝 How to Use

### Direct API Call

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "auto",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

### Using OpenAI Python SDK

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="dummy"  # Not used, but required by SDK
)

response = client.chat.completions.create(
    model="auto",
    messages=[{"role": "user", "content": "Write Python code for binary search"}]
)

print(response.choices[0].message.content)
```

## 🔍 Check Routing Decisions

```powershell
.\.venv\Scripts\python.exe check_logs.py
```

This shows:
- Which tier each prompt was classified as
- Which model was used
- Token usage and costs
- Money saved vs always using premium model

## 🎯 Features

✅ **Drop-in OpenAI Replacement**: Change only the `base_url`  
✅ **Intelligent Routing**: Automatic complexity detection  
✅ **Cost Optimization**: 50%+ savings on operational costs  
✅ **Full Observability**: Every request logged with metrics  
✅ **Database Tracking**: SQLite for dev, PostgreSQL-ready for production

## 📂 Project Files

- `main.py` - FastAPI application & endpoints
- `router.py` - Intelligence & routing logic
- `database.py` - SQLAlchemy models & connection
- `test_router.py` - Comprehensive test suite
- `quick_test.py` - Quick smoke test
- `check_logs.py` - View routing history

## 🔄 Switch Back to OpenAI

If you want to use OpenAI instead:

1. Update `router.py` MODEL_MAP:
```python
MODEL_MAP: Dict[int, str] = {
    1: "gpt-4o-mini",
    2: "gpt-4o-mini",
    3: "gpt-4o"
}
```

2. Add your OpenAI key to `.env`

3. Restart the server

## 📈 Production Deployment

For production:

1. Switch to PostgreSQL in `.env`:
```env
DATABASE_URL=postgresql://user:pass@host:5432/db
```

2. Set proper environment variables
3. Use a production ASGI server (the default uvicorn works great)
4. Enable HTTPS
5. Add authentication/rate limiting as needed

## ✨ Next Steps

- Add more sophisticated classification (use a small ML model)
- Implement streaming support
- Add failover logic (if one model fails, try another)
- Create a dashboard for cost analytics
- Add custom routing rules per user/organization

---

**🎉 Congratulations! Your Smart-Switch LLM Gateway is ready to save you money!**
