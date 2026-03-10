import os
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, HTTPException, UploadFile

from services.pdf_service import extract_chunks_from_pdf
from services.qdrant_service import qdrant_service

router = APIRouter()


@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)) -> dict:
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    temp_path = ""
    try:
        with NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(await file.read())
            temp_path = temp_file.name

        chunks = extract_chunks_from_pdf(temp_path, source_file=file.filename)
        inserted = qdrant_service.upsert_chunks(chunks)
        return {"status": "ok", "chunks": inserted}
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
