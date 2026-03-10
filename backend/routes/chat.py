from datetime import datetime

from fastapi import APIRouter

from models.schema import ChatRequest, ChatResponse
from services.llm_service import answer_with_context
from services.mongo_service import mongo_service
from services.qdrant_service import qdrant_service
from services.redis_service import redis_service

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest) -> ChatResponse:
    # Step 1: Retrieve relevant chunks from FAISS vector database
    contexts = qdrant_service.search_section_chunks(request.message, limit=3)
    print(f"[INFO] Retrieved {len(contexts)} chunks from Section 3.2 for question: {request.message[:50]}...")
    
    # Step 2: Pass chunks to LLM for grounded answer generation
    answer, citations = answer_with_context(request.message, contexts)
    print(f"[OK] LLM generated answer with {len(citations)} citations")

    now = datetime.utcnow()

    if request.chat_mode == "private":
        redis_service.push_private_message(request.user_id, "user", request.message)
        redis_service.push_private_message(request.user_id, "bot", answer)
    else:
        mongo_service.save_message(
            user_id=request.user_id,
            conversation_id=request.conversation_id,
            role="user",
            content=request.message,
            timestamp=now,
        )
        mongo_service.save_message(
            user_id=request.user_id,
            conversation_id=request.conversation_id,
            role="bot",
            content=answer,
            timestamp=datetime.utcnow(),
        )

    return ChatResponse(answer=answer, citations=citations, timestamp=datetime.utcnow())
