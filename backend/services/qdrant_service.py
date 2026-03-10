import os
import numpy as np
import pickle
from pathlib import Path
import uuid
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

try:
    import faiss
except ImportError:
    faiss = None

VECTOR_SIZE = 1536
EMBEDDING_MODEL = "text-embedding-3-small"


def get_embedding(text: str) -> list[float]:
    """Get real embedding from the API."""
    base_url = os.getenv("LLM_BASE_URL", "").rstrip("/")
    api_key = os.getenv("LLM_API_KEY", "")

    if not base_url or not api_key:
        raise RuntimeError("LLM_BASE_URL and LLM_API_KEY must be set in .env")

    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            f"{base_url}/embeddings",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={"model": EMBEDDING_MODEL, "input": text},
        )
        resp.raise_for_status()
        return resp.json()["data"][0]["embedding"]


def get_embeddings_batch(texts: list[str], batch_size: int = 20) -> list[list[float]]:
    """Get embeddings for a batch of texts."""
    base_url = os.getenv("LLM_BASE_URL", "").rstrip("/")
    api_key = os.getenv("LLM_API_KEY", "")

    if not base_url or not api_key:
        raise RuntimeError("LLM_BASE_URL and LLM_API_KEY must be set in .env")

    all_embeddings: list[list[float]] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(
                f"{base_url}/embeddings",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={"model": EMBEDDING_MODEL, "input": batch},
            )
            resp.raise_for_status()
            data = resp.json()["data"]
            # Sort by index to maintain order
            data.sort(key=lambda x: x["index"])
            all_embeddings.extend([item["embedding"] for item in data])
        print(f"  [OK] Embedded batch {i // batch_size + 1} ({len(batch)} texts)")
    return all_embeddings


class FAISSService:
    """Vector storage using FAISS with real API embeddings."""

    def __init__(self) -> None:
        self.chunks: list[dict[str, Any]] = []
        self.index = None
        self.storage_path = Path(__file__).parent.parent / "faiss_storage"
        self.storage_path.mkdir(exist_ok=True)

        # Try to load existing index
        self._load_index()

        if self.index is None:
            if faiss is not None:
                self.index = faiss.IndexFlatIP(VECTOR_SIZE)  # Inner product for cosine sim
                print(f"[OK] FAISS initialized (new index, {VECTOR_SIZE}-dim)")
            else:
                print("[OK] FAISS in-memory storage initialized")

    def _load_index(self) -> None:
        """Load FAISS index and chunks from disk if they exist."""
        index_path = self.storage_path / "faiss_index.bin"
        chunks_path = self.storage_path / "chunks.pkl"

        if index_path.exists() and chunks_path.exists() and faiss is not None:
            try:
                self.index = faiss.read_index(str(index_path))
                with open(chunks_path, "rb") as f:
                    self.chunks = pickle.load(f)
                print(f"[OK] Loaded FAISS index: {self.index.ntotal} vectors ({VECTOR_SIZE}-dim)")
            except Exception as e:
                print(f"[WARN] Failed to load FAISS index: {e}. Starting fresh.")
                self.index = None
                self.chunks = []

    def _save_index(self) -> None:
        """Save FAISS index and chunks to disk."""
        if self.index is None or faiss is None:
            return
        try:
            index_path = self.storage_path / "faiss_index.bin"
            chunks_path = self.storage_path / "chunks.pkl"
            faiss.write_index(self.index, str(index_path))
            with open(chunks_path, "wb") as f:
                pickle.dump(self.chunks, f)
        except Exception as e:
            print(f"[WARN] Failed to save FAISS index: {e}")

    def upsert_chunks(self, chunks: list[dict[str, Any]]) -> int:
        """Add chunks with real embeddings to the vector store."""
        texts = [c["chunk_text"] for c in chunks]
        print(f"[INFO] Generating embeddings for {len(texts)} chunks via API...")
        embeddings = get_embeddings_batch(texts)

        for chunk in chunks:
            chunk["chunk_id"] = str(uuid.uuid4())
            chunk["section"] = chunk.get("section", "3.2")
            self.chunks.append(chunk)

        if self.index is not None and embeddings:
            vectors_array = np.array(embeddings, dtype=np.float32)
            # Normalize for cosine similarity
            faiss.normalize_L2(vectors_array)
            self.index.add(vectors_array)
            self._save_index()
            print(f"[OK] Added {len(chunks)} vectors to FAISS (total: {self.index.ntotal})")

        return len(chunks)

    def search_section_chunks(self, question: str, limit: int = 3) -> list[dict[str, Any]]:
        """Search for chunks semantically similar to the question."""
        query_vector = get_embedding(question)
        query_array = np.array([query_vector], dtype=np.float32)
        faiss.normalize_L2(query_array)

        if self.index is not None and self.index.ntotal > 0:
            k = min(limit * 3, self.index.ntotal)
            distances, indices = self.index.search(query_array, k)

            results = []
            for idx in indices[0]:
                if 0 <= idx < len(self.chunks):
                    chunk = self.chunks[idx]
                    if chunk.get("section") == "3.2":
                        results.append({
                            "chunk_text": chunk.get("chunk_text", ""),
                            "source_file": chunk.get("source_file", "unknown"),
                            "chunk_id": chunk.get("chunk_id", "unknown"),
                        })
                        if len(results) >= limit:
                            break
            return results

        # Fallback: return first few matching chunks
        filtered = [c for c in self.chunks if c.get("section") == "3.2"]
        return [
            {
                "chunk_text": c.get("chunk_text", ""),
                "source_file": c.get("source_file", "unknown"),
                "chunk_id": c.get("chunk_id", "unknown"),
            }
            for c in filtered[:limit]
        ]


qdrant_service = FAISSService()
