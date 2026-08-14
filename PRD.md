# Product Requirements Document

## Construction AI Assistant

## 1. Overview

Construction teams spend a large amount of time searching through long PDFs such as specifications, contracts, method statements, and safety manuals. The goal of this product is to reduce that search time by providing a natural-language question answering assistant that returns grounded answers directly from uploaded construction documents.

This project is a retrieval-augmented generation (RAG) MVP built with FastAPI, LangChain, ChromaDB, OpenAI-compatible APIs, and Docker.

## 2. Problem Statement

Site teams, project managers, and operations staff often need quick answers to questions like:

- What PPE is required on site?
- What is the fire safety procedure?
- Which contract clause covers change orders?
- What are the installation tolerances for this material?

Today, those answers are usually buried inside large documents. Searching manually is slow, error-prone, and inconsistent, especially when multiple PDFs are involved.

## 3. Product Goal

Enable users to upload construction documents and ask questions in plain English, with answers that are:

- Fast
- Source-grounded
- Easy to verify
- Specific to the uploaded documents

## 4. Target Users

- Site engineers
- Project managers
- Construction coordinators
- Safety officers
- QA/QC teams
- Office staff handling project documentation

## 5. Core User Stories

1. As a user, I want to upload a construction PDF so that the assistant can search it later.
2. As a user, I want to ask a question in natural language so that I do not need to know where the answer is stored.
3. As a user, I want answers with source references so that I can trust and verify them.
4. As a user, I want to remove outdated documents so that the knowledge base stays current.
5. As a user, I want the service to be easy to run in a containerized environment so that it can be demoed or deployed consistently.

## 6. Scope

### In Scope

- PDF upload and ingestion
- Text extraction from PDFs
- Chunking and embedding of document text
- Persistent vector storage in ChromaDB
- Semantic retrieval for user questions
- LLM-generated answers grounded in retrieved context
- Source references showing document name and page number
- API endpoints for upload, ask, list documents, and delete document
- Dockerized deployment

### Out of Scope

- Authentication and role-based access control
- Multi-user document permissions
- OCR for scanned PDFs
- DOCX, Excel, image, and email ingestion
- Multi-turn conversation memory
- Automated evaluation dashboard
- Mobile-specific UI

## 7. Functional Requirements

### 7.1 Document Ingestion

- The system must accept PDF uploads.
- The system must reject unsupported file types.
- The system must extract text from each page.
- The system must split text into overlapping chunks for retrieval.
- The system must embed chunks using an OpenAI-compatible embedding model.
- The system must store chunks and metadata in ChromaDB.
- The system must store at least:
  - source filename
  - page number
  - chunk index

### 7.2 Question Answering

- The system must accept a user question in plain English.
- The system must embed the question and retrieve the most relevant chunks.
- The system must send retrieved context to the LLM.
- The system must generate a concise answer based only on the retrieved document excerpts.
- The system must return the answer with source references.
- If no documents are uploaded, the system must respond with a helpful message instead of failing.

### 7.3 Source Grounding

- The assistant must reference the uploaded documents in its response.
- The assistant must show page numbers when available.
- If the answer cannot be found in the documents, the assistant must explicitly say so.

### 7.4 Document Management

- The system must list uploaded documents.
- The system must delete all indexed chunks for a selected document.

## 8. Non-Functional Requirements

### Performance

- Ingestion should complete within a reasonable time for typical construction PDFs.
- Question answering should return within a short interactive latency for demo use.

### Reliability

- The app should not crash when the user asks a question before documents are uploaded.
- The app should clean up temporary files after ingestion.

### Maintainability

- The API should be modular, separating routes, ingestion, retrieval, and configuration.
- The system should be easy to run locally and in containers.

### Portability

- The application should run with Docker and Docker Compose.
- The application should use environment variables for model and storage configuration.

## 9. UX Requirements

- The interface should allow quick upload and chat access.
- The response should be concise and easy to scan.
- The assistant should feel professional, since it is used in a construction context.
- Sources should be visible so users can validate answers quickly.

## 10. Technical Approach

### Stack

- Backend: FastAPI
- RAG framework: LangChain
- Vector database: ChromaDB
- LLM and embeddings: OpenAI-compatible APIs
- Runtime: Docker / Docker Compose
- Frontend: lightweight HTML/CSS/JavaScript

### Flow

1. User uploads a PDF.
2. The backend extracts pages and splits them into chunks.
3. Chunks are embedded and stored in ChromaDB.
4. User asks a question.
5. The backend retrieves the top relevant chunks.
6. The LLM answers using only the retrieved context.
7. The API returns the answer with source metadata.

## 11. Success Metrics

- Reduction in time spent searching construction documents
- Percentage of answers that include valid source citations
- Number of successful uploads and question requests
- User confidence in answer quality
- Low rate of unsupported or hallucinated answers

## 12. Risks and Mitigations

### Risk: Hallucinated answers

Mitigation:

- Use retrieval grounding
- Instruct the model to answer only from provided excerpts
- Return an explicit "not found" message when context is insufficient

### Risk: Poor PDF text extraction

Mitigation:

- Validate ingestion results
- Reject empty or scanned PDFs that do not produce usable text

### Risk: Irrelevant retrieval

Mitigation:

- Tune chunk size, overlap, and top-k retrieval
- Consider adding reranking in a future version

### Risk: Outdated document content

Mitigation:

- Support deletion of documents
- Keep ingestion metadata tied to source filenames

## 13. MVP Acceptance Criteria

The MVP is successful when:

- A user can upload a PDF and ingest it into ChromaDB
- A user can ask a question and receive a grounded answer
- The answer includes document and page references
- The system behaves safely when no documents are available
- The app runs locally or in Docker without manual infrastructure setup

## 14. Future Enhancements

- Multi-turn chat memory
- OCR for scanned documents
- Support for DOCX and Excel files
- Authentication and project-level permissions
- Answer evaluation and logging
- Reranking for better retrieval quality
- Cloud deployment

## 15. Resume-Friendly Summary

Built a RAG-powered Construction AI Assistant that reduced manual search across lengthy specs, contracts, and safety manuals by enabling natural-language document Q&A with source-grounded responses. Defined ingestion, retrieval, and response-quality workflows and shipped an end-to-end MVP using FastAPI, LangChain, ChromaDB, OpenAI-compatible APIs, and Docker.
