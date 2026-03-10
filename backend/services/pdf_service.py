from pypdf import PdfReader

from utils.chunking import chunk_text
from utils.section_extractor import extract_section_3_2


def extract_chunks_from_pdf(file_path: str, source_file: str) -> list[dict]:
    reader = PdfReader(file_path)
    pages = [page.extract_text() or "" for page in reader.pages]
    full_text = "\n".join(pages)
    section_text = extract_section_3_2(full_text)
    chunks = chunk_text(section_text, chunk_size=500, overlap=50)

    results: list[dict] = []
    for index, chunk in enumerate(chunks):
        results.append(
            {
                "chunk_text": chunk,
                "section": "3.2",
                "source_file": source_file,
                "chunk_id": f"3.2-{index:03d}",
            }
        )
    return results
