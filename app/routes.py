"""
FastAPI routes:
  POST /api/upload  - Upload a PDF and ingest it into ChromaDB
  POST /api/ask     - Ask a question, get a RAG-powered answer
  GET  /api/docs-list - List all ingested documents
  DELETE /api/docs/{filename} - Remove a document
"""

import os
import tempfile

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.ingestion import ingest_pdf, list_ingested_documents, delete_document
from app.rag import ask_question

router = APIRouter()


# ── Request / Response models ──────────────────────────────────────────────────

class QuestionRequest(BaseModel):
    question: str

    model_config = {"json_schema_extra": {"example": {"question": "What are the fire safety requirements on site?"}}}


class AnswerResponse(BaseModel):
    answer: str
    sources: list
    question: str
    model: str
    chunks_used: int


# ── Endpoints ──────────────────────────────────────────────────────────────────

@router.post("/upload", summary="Upload a construction PDF")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF file (spec sheet, safety manual, contract, etc.)
    The file is chunked, embedded, and stored in ChromaDB.
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # Save to a temp file so PyPDFLoader can read it from disk
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        result = ingest_pdf(file_path=tmp_path, filename=file.filename)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    finally:
        os.unlink(tmp_path)  # always clean up the temp file

    return {
        "success": True,
        "message": f"Successfully ingested '{file.filename}'",
        **result,
    }


@router.post("/ask", response_model=AnswerResponse, summary="Ask a question")
def ask(request: QuestionRequest):
    """
    Ask a question about the uploaded construction documents.
    Returns an answer with source references and page numbers.
    """
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        result = ask_question(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM error: {str(e)}")

    return result


@router.get("/docs-list", summary="List all ingested documents")
def list_documents():
    """Return the filenames of all documents currently stored in ChromaDB."""
    docs = list_ingested_documents()
    return {"documents": docs, "count": len(docs)}


@router.delete("/docs/{filename}", summary="Delete a document")
def remove_document(filename: str):
    """Remove all chunks for a given document from ChromaDB."""
    deleted = delete_document(filename)
    if deleted == 0:
        raise HTTPException(status_code=404, detail=f"Document '{filename}' not found.")
    return {"success": True, "chunks_deleted": deleted, "filename": filename}
