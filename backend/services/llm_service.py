import os
from typing import Any

import httpx
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent.parent / ".env")


FALLBACK_NOT_FOUND = "The information is not available in Section 3.2."


def answer_with_context(question: str, contexts: list[dict[str, Any]]) -> tuple[str, list[str]]:
    """Generate LLM answer using only retrieved Section 3.2 chunks as context."""
    if not contexts:
        print("[WARN] No contexts retrieved from FAISS")
        return FALLBACK_NOT_FOUND, []

    snippets = [item["chunk_text"].strip() for item in contexts if item.get("chunk_text")]
    if not snippets:
        print("[WARN] No valid text in retrieved chunks")
        return FALLBACK_NOT_FOUND, []

    citations = [f"{item['source_file']}#{item['chunk_id']}" for item in contexts]
    context_text = "\n\n".join(
        [f"[{index + 1}] {snippet}" for index, snippet in enumerate(snippets)]
    )

    base_url = os.getenv("LLM_BASE_URL", "").rstrip("/")
    api_key = os.getenv("LLM_API_KEY", "")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")

    print(f"[DEBUG] LLM_BASE_URL={base_url}")
    print(f"[DEBUG] LLM_API_KEY={'set (' + api_key[:8] + '...)' if api_key else 'NOT SET'}")
    print(f"[DEBUG] LLM_MODEL={model}")

    if not base_url or not api_key:
        print("[WARN] LLM env vars missing, returning raw chunk")
        return f"Based on Section 3.2: {snippets[0]}", citations

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a helpful loan policy assistant. "
                    "You will be given context passages retrieved from a loan policy document. "
                    "Use the provided context to answer the user's question accurately and concisely. "
                    "If the context does not contain enough information to answer, say so."
                ),
            },
            {
                "role": "user",
                "content": f"Question: {question}\n\nRelevant passages from the loan policy document:\n{context_text}",
            },
        ],
        "temperature": 0.3,
    }

    try:
        print(f"[INFO] Calling LLM API: {base_url}/chat/completions")
        print(f"   Model: {model}")
        print(f"   Context chunks: {len(snippets)}")
        
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            body = response.json()
            text = body["choices"][0]["message"]["content"].strip()
            if not text:
                return FALLBACK_NOT_FOUND, citations
            print(f"[OK] LLM response received: {len(text)} chars")
            return text, citations
    except Exception as e:
        print(f"[ERROR] LLM API call failed: {e}")
        print(f"   Falling back to direct chunk response")
        return f"Based on Section 3.2: {snippets[0]}", citations
