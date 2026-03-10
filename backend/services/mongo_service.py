import os
from datetime import datetime
from typing import Any

from pymongo import DESCENDING, MongoClient


class MongoService:
    def __init__(self) -> None:
        self._memory_rows: list[dict[str, Any]] = []
        self.client = None
        self.db = None
        self.messages = None

        mongodb_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        database_name = os.getenv("MONGODB_DB", "loan_chatbot")

        try:
            self.client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=1500)
            self.client.admin.command("ping")
            self.db = self.client[database_name]
            self.messages = self.db["messages"]
            self.messages.create_index(
                [("user_id", 1), ("conversation_id", 1), ("timestamp", DESCENDING)]
            )
        except Exception:
            self.client = None
            self.db = None
            self.messages = None

    def save_message(
        self,
        *,
        user_id: str,
        conversation_id: str,
        role: str,
        content: str,
        timestamp: datetime,
    ) -> None:
        row = {
            "user_id": user_id,
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
            "timestamp": timestamp,
        }

        if self.messages is not None:
            self.messages.insert_one(row)
            return

        self._memory_rows.append(row)

    def get_conversation_messages(self, user_id: str, conversation_id: str) -> list[dict[str, Any]]:
        """Get all messages in a conversation."""
        if self.messages is None:
            return [
                row for row in self._memory_rows
                if row["user_id"] == user_id and row["conversation_id"] == conversation_id
            ]

        docs = list(
            self.messages.find(
                {"user_id": user_id, "conversation_id": conversation_id}
            ).sort("timestamp", 1)
        )
        return docs

    def get_conversation_summaries(self, user_id: str) -> list[dict[str, Any]]:
        if self.messages is None:
            grouped: dict[str, list[dict[str, Any]]] = {}
            for row in self._memory_rows:
                if row["user_id"] != user_id:
                    continue
                grouped.setdefault(row["conversation_id"], []).append(row)

            result: list[dict[str, Any]] = []
            for conversation_id, rows in grouped.items():
                rows.sort(key=lambda item: item["timestamp"])
                last = rows[-1]
                result.append(
                    {
                        "conversation_id": conversation_id,
                        "preview": last["content"][:60],
                        "updated_at": last["timestamp"],
                    }
                )
            result.sort(key=lambda item: item["updated_at"], reverse=True)
            return result

        pipeline = [
            {"$match": {"user_id": user_id}},
            {"$sort": {"timestamp": 1}},
            {
                "$group": {
                    "_id": "$conversation_id",
                    "updated_at": {"$last": "$timestamp"},
                    "preview": {"$last": "$content"},
                }
            },
            {"$sort": {"updated_at": -1}},
        ]

        docs = list(self.messages.aggregate(pipeline))
        return [
            {
                "conversation_id": doc["_id"],
                "preview": (doc.get("preview") or "")[:60],
                "updated_at": doc["updated_at"],
            }
            for doc in docs
        ]


mongo_service = MongoService()
