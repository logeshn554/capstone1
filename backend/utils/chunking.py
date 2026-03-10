def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    if not text.strip():
        return []

    words = text.split()
    if len(words) <= chunk_size:
        return [text]

    chunks: list[str] = []
    step = max(1, chunk_size - overlap)
    for index in range(0, len(words), step):
        chunk_words = words[index : index + chunk_size]
        if not chunk_words:
            break
        chunks.append(" ".join(chunk_words))
        if index + chunk_size >= len(words):
            break
    return chunks
