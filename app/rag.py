"""
Step 2 of the RAG pipeline: Answer questions using retrieved context.

Flow: User question → embed → search ChromaDB → build prompt → LLM → answer
"""

from typing import List
from openai import OpenAI

from app.ingestion import get_chroma_client, get_collection, get_embeddings
from app.config import (
    OPENAI_API_KEY, OPENAI_BASE_URL, LLM_MODEL, TOP_K_RESULTS
)

# System prompt — tells the LLM its role and how to behave
SYSTEM_PROMPT = """You are a helpful assistant for a construction company called My Home Constructions.
You answer questions based ONLY on the provided document excerpts below.
If the answer is not in the provided context, say clearly: "I couldn't find this information in the uploaded documents."
Always mention which document and page number your answer comes from.
Be concise and professional. Use bullet points for lists."""


def retrieve_context(question: str, top_k: int = TOP_K_RESULTS) -> List[dict]:
    """
    Embed the question and retrieve the most similar chunks from ChromaDB.
    Returns a list of dicts with 'text', 'source', and 'page'.
    """
    embedder = get_embeddings()
    question_embedding = embedder.embed_query(question)

    client = get_chroma_client()
    collection = get_collection(client)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection.count() or 1),
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks.append({
            "text": doc,
            "source": meta.get("source", "unknown"),
            "page": meta.get("page", "?"),
            "relevance_score": round(1 - dist, 3),  # convert distance to similarity
        })

    return chunks


def build_prompt(question: str, chunks: List[dict]) -> str:
    """Assemble the context-aware prompt from retrieved chunks."""
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(
            f"[Source {i}: {chunk['source']}, Page {chunk['page']}]\n{chunk['text']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    return f"""Use the following document excerpts to answer the question.

DOCUMENT EXCERPTS:
{context}

QUESTION: {question}

ANSWER:"""


def ask_question(question: str) -> dict:
    """
    Full RAG query pipeline.
    Returns the answer, sources used, and evaluation metadata.
    """
    # Check if any documents have been ingested
    client_chroma = get_chroma_client()
    collection = get_collection(client_chroma)
    if collection.count() == 0:
        return {
            "answer": "No documents have been uploaded yet. Please upload a construction PDF first.",
            "sources": [],
            "question": question,
            "model": LLM_MODEL,
            "chunks_used": 0,
        }

    # Step 1: Retrieve relevant context
    chunks = retrieve_context(question)

    # Step 2: Build the prompt
    user_prompt = build_prompt(question, chunks)

    # Step 3: Call the LLM
    llm = OpenAI(
        api_key=OPENAI_API_KEY,
        base_url=OPENAI_BASE_URL,
    )

    response = llm.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,   # low temperature = more factual, less creative
        max_tokens=1024,
    )

    answer = response.choices[0].message.content.strip()

    # Step 4: Return answer + sources + evaluation info
    sources = [
        {"source": c["source"], "page": c["page"], "relevance": c["relevance_score"]}
        for c in chunks
    ]

    return {
        "answer": answer,
        "sources": sources,
        "question": question,
        "model": LLM_MODEL,
        "chunks_used": len(chunks),
    }
