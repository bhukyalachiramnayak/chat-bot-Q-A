"""
Step 1 of the RAG pipeline: Ingest PDFs into ChromaDB.

Flow: PDF file → extract text → split into chunks → embed → store in ChromaDB
"""

import os
import uuid
from typing import List

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
import chromadb
from chromadb.config import Settings

from app.config import (
    OPENAI_API_KEY, OPENAI_BASE_URL, EMBEDDING_MODEL,
    CHROMA_PERSIST_DIR, COLLECTION_NAME,
    CHUNK_SIZE, CHUNK_OVERLAP
)


def get_chroma_client():
    """Create (or reuse) a persistent ChromaDB client."""
    os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
    return chromadb.PersistentClient(
        path=CHROMA_PERSIST_DIR,
        settings=Settings(anonymized_telemetry=False)
    )


def get_collection(client: chromadb.PersistentClient):
    """Get or create the ChromaDB collection."""
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}  # cosine similarity for semantic search
    )


def get_embeddings():
    """Return the OpenAI-compatible embeddings object (works with Groq base URL too)."""
    return OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        openai_api_key=OPENAI_API_KEY,
        openai_api_base=OPENAI_BASE_URL,
    )


def ingest_pdf(file_path: str, filename: str) -> dict:
    """
    Full ingestion pipeline for a single PDF.
    Returns a summary of what was stored.
    """
    # --- 1. Load PDF pages ---
    loader = PyPDFLoader(file_path)
    pages = loader.load()

    if not pages:
        raise ValueError(f"Could not extract text from {filename}. Is it a scanned PDF?")

    # --- 2. Split into chunks ---
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],  # try paragraph → sentence → word
    )
    chunks = splitter.split_documents(pages)

    if not chunks:
        raise ValueError("No text chunks could be created from the document.")

    # --- 3. Generate embeddings ---
    embedder = get_embeddings()
    texts = [chunk.page_content for chunk in chunks]
    embeddings = embedder.embed_documents(texts)

    # --- 4. Store in ChromaDB ---
    client = get_chroma_client()
    collection = get_collection(client)

    ids = [str(uuid.uuid4()) for _ in chunks]
    metadatas = [
        {
            "source": filename,
            "page": chunk.metadata.get("page", 0) + 1,  # 1-indexed for readability
            "chunk_index": i,
        }
        for i, chunk in enumerate(chunks)
    ]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    return {
        "filename": filename,
        "pages_loaded": len(pages),
        "chunks_stored": len(chunks),
        "collection": COLLECTION_NAME,
    }


def list_ingested_documents() -> List[str]:
    """Return unique document filenames stored in ChromaDB."""
    client = get_chroma_client()
    collection = get_collection(client)
    results = collection.get(include=["metadatas"])

    if not results["metadatas"]:
        return []

    sources = list({m["source"] for m in results["metadatas"] if "source" in m})
    return sorted(sources)


def delete_document(filename: str) -> int:
    """Delete all chunks for a given filename. Returns number of chunks deleted."""
    client = get_chroma_client()
    collection = get_collection(client)

    # Find IDs matching this filename
    results = collection.get(
        where={"source": filename},
        include=["metadatas"]
    )
    ids_to_delete = results["ids"]

    if ids_to_delete:
        collection.delete(ids=ids_to_delete)

    return len(ids_to_delete)
