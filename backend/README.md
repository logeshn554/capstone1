# Loan Application Chatbot Backend

## Run

```powershell
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## Env File

Create/update `backend/.env` with:

- `FRONTEND_ORIGIN=http://localhost:5173`
- `REDIS_URL=redis://localhost:6379/0`
- `PRIVATE_CHAT_TTL_SECONDS=3600`
- `QDRANT_URL=http://localhost:6333`
- `QDRANT_API_KEY=`
- `LLM_BASE_URL=https://api.openai.com/v1`
- `LLM_API_KEY=your_llm_api_key_here`
- `LLM_MODEL=gpt-4o-mini`
- `MONGODB_URI=mongodb://localhost:27017`
- `MONGODB_DB=loan_chatbot`

## Notes

- Normal chat history is stored in MongoDB.
- Private chat remains in Redis with TTL.
- If Redis/Qdrant/MongoDB are unavailable, the starter uses in-memory fallback where implemented.
