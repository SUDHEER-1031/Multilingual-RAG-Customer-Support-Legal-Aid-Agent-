# NyayaMitra AI – Architecture Guide

## 1. Overview

NyayaMitra AI is a document-grounded Multilingual Retrieval-Augmented Generation (RAG) system designed to help citizens understand government schemes, eligibility requirements, official notifications, and general legal rights in **Telugu (`te`)**, **Hindi (`hi`)**, and **English (`en`)**.

## 2. System Layers

1. **Presentation Layer (`frontend/` – Next.js App Router, TypeScript, Tailwind CSS v4)**
   - 9 dedicated routes: Landing (`/`), Login/Register (`/login`, `/register`), AI Chat (`/chat`), Government Schemes (`/schemes`, `/schemes/[id]`), Legal Aid (`/legal`), PDF Viewer (`/viewer/[id]`), Admin Dashboard (`/admin`), Chat History (`/history`), and Settings (`/settings`).
   - Full UI localization dictionary (`en`, `hi`, `te`), light/dark theme persistence, microphone recording via `MediaRecorder`, editable speech transcripts, and clickable page-linked source citations.
   - Zero backend or AI API keys exposed to browser bundles.

2. **API & Security Layer (`backend/app/api/v1/`, `backend/app/core/`)**
   - FastAPI gateway with Pydantic v2 validation and uniform JSON error handlers.
   - `bcrypt` password hashing, stateless JWT authentication (`PyJWT`), strict `require_admin` RBAC guard on `/api/v1/admin/*` and `/api/v1/schemes/admin/*`, and `slowapi` rate limiting.
   - Strict PDF upload validation: extension, MIME type, size limit, `%PDF-` magic signature, and PyMuPDF structural readability verification.

3. **Document Ingestion & Vector Indexing (`backend/app/services/ingestion/`, `embeddings/`, `vectorstore/`)**
   - Dual-pass PDF extraction: **PyMuPDF** (`pymupdf`) for fast page-aware text extraction and **PDFPlumber** for structured tables.
   - Configurable chunking (`CHUNK_SIZE`, `CHUNK_OVERLAP`) via LangChain `RecursiveCharacterTextSplitter`, tagging every chunk with `document_id`, `document_name`, `version_number`, `is_active`, `category`, `jurisdiction`, `publication_date`, `official_url`, `page_number`, `section_title`, and `source_type`.
   - OpenAI embeddings (`text-embedding-3-small`) stored in **Qdrant** with metadata payload indexes and version-aware deactivation on reprocessing.

4. **Multilingual RAG & Hallucination Mitigation (`backend/app/services/rag/`)**
   - **Language Detection**: Unicode script detection (`\u0C00-\u0C7F` Telugu, `\u0900-\u097F` Devanagari) + explicit UI override.
   - **Modular Retrieval**: `BaseRetriever` + `BaseReranker` + `reciprocal_rank_fusion` enabling seamless addition of sparse BM25 hybrid search and cross-encoder reranking.
   - **Zero-Hallucination Short-Circuit**: When no retrieved chunk meets `RAG_SCORE_THRESHOLD`, LLM synthesis is skipped and a localized missing-evidence notice is returned.
   - **Verified Citations & Staleness Guard**: Returned references are cross-checked against retrieved chunks, stripped if unverified, separated into *Official Document Facts* vs. *Plain-Language Explanation*, and flagged with staleness warnings (`DOCUMENT_STALE_DAYS`) and legal disclaimers.
