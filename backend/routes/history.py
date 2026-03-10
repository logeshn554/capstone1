from datetime import datetime
from typing import Any

from fastapi import APIRouter

from models.schema import ConversationSummary, MessageRecord
from services.mongo_service import mongo_service
from services.redis_service import redis_service

router = APIRouter()


@router.get("/chat-history/{user_id}", response_model=list[ConversationSummary])
def get_chat_history(user_id: str) -> list[ConversationSummary]:
    rows = mongo_service.get_conversation_summaries(user_id)
    return [
        ConversationSummary(
            conversation_id=row["conversation_id"],
            preview=row["preview"],
            updated_at=row["updated_at"],
        )
        for row in rows
    ]


@router.get("/conversation/{user_id}/{conversation_id}", response_model=list[MessageRecord])
def get_conversation_messages(user_id: str, conversation_id: str) -> list[MessageRecord]:
    """Fetch all messages for a specific conversation."""
    messages = mongo_service.get_conversation_messages(user_id, conversation_id)
    return [
        MessageRecord(
            id=msg["_id"],
            role=msg["role"],
            content=msg["content"],
            timestamp=datetime.fromisoformat(msg["timestamp"].isoformat() if hasattr(msg["timestamp"], "isoformat") else msg["timestamp"]),
        )
        for msg in messages
    ]


@router.get("/private-chat/{user_id}", response_model=list[MessageRecord])
def get_private_chat(user_id: str) -> list[MessageRecord]:
    rows = redis_service.get_private_messages(user_id)
    return [
        MessageRecord(
            id=row["id"],
            role=row["role"],
            content=row["content"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
        )
        for row in rows
    ]
