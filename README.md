# NyayaMitra AI – Multilingual Government Scheme & Legal Aid Assistant

NyayaMitra AI is a production-oriented **Multilingual Retrieval-Augmented Generation (RAG)** web application built to help citizens understand government welfare schemes, eligibility requirements, official notifications, and general legal rights in **Telugu (`te`)**, **Hindi (`hi`)**, and **English (`en`)**.

## Key Features

- **Multilingual AI Chatbot (`te`, `hi`, `en`)**: Automatic script/language detection, selectable language preference, contextual follow-ups, and cross-lingual retrieval against uploaded official PDFs.
- **Anti-Hallucination Guardrails**: Strict retrieval score thresholding, short-circuiting with localized refusal messages when evidence is missing, separation of **Official Document Facts** from **Plain-Language Explanations**, verified `[Document, Page X]` citations, publication-date staleness warnings, and legal non-advice disclaimers.
- **Document Ingestion Pipeline**: Admin-only PDF uploads validated by magic signature and PyMuPDF structural checks, dual extraction using **PyMuPDF** (text + pages) and **PDFPlumber** (structured tables), LangChain chunking, OpenAI embeddings, and **Qdrant** vector indexing with version control.
- **Government Schemes & Preliminary Eligibility Checker**: Searchable scheme directory backed by uploaded PDFs, required document checklists, application procedures, official URLs from source docs, and an interactive preliminary eligibility checker.
- **Legal Information & Aid Module**: Jurisdiction filtering, statutory document overview, NALSA/SLSA/DLSA legal aid channel directory, and grounded legal Q&A.
- **Voice Assistant**: Browser microphone recording transcribed via **OpenAI Whisper** (`te`/`hi`/`en`), editable transcript before submission, and optional Text-to-Speech playback.
- **PDF Document Viewer**: Split-pane PDF stream and page-by-page extracted text viewer supporting direct citation deep-links (`/viewer/<doc_id>?page=N`).
- **Admin Dashboard & RBAC**: Role-based access control, document upload, status & error tracking, document reprocessing/versioning, category management, and deletion across PostgreSQL, Qdrant, and storage.
- **Evaluation & Testing Suite**: Unit tests, FastAPI integration tests, and a multilingual RAG evaluation runner computing `Precision@k`, `MRR`, citation accuracy, faithfulness, and hallucination-trap refusal rates.

## Technology Stack

- **Frontend**: Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4, Lucide Icons
- **Backend**: Python 3.14, FastAPI, SQLAlchemy 2.0, Alembic, LangChain, SlowAPI, PyJWT, bcrypt
- **AI & Voice**: OpenAI Chat API, OpenAI Embeddings (`text-embedding-3-small`), OpenAI Whisper (`whisper-1`)
- **Databases**: PostgreSQL 16 (relational metadata, users, chats, schemes), Qdrant (vector search)
- **PDF Processing**: PyMuPDF (`pymupdf`), PDFPlumber (`pdfplumber`)
- **Deployment**: Docker, Docker Compose, AWS-ready S3/RDS/ECS configuration

## Project Structure

```text
├── backend/
│   ├── alembic/                  # Database migrations
│   ├── app/
│   │   ├── api/v1/               # FastAPI route modules (auth, chat, admin, schemes, legal, voice, history)
│   │   ├── core/                 # Settings, JWT/bcrypt security, RBAC, rate limiting, error handling
│   │   ├── db/                   # SQLAlchemy engine, ORM models, seed CLI
│   │   ├── eval/                 # Multilingual benchmark dataset, metrics, and runner
│   │   ├── schemas/              # Pydantic v2 schemas
│   │   └── services/             # Storage (Local/S3), Ingestion, Embeddings, Qdrant, RAG, Schemes, Voice
│   └── tests/                    # Unit and API integration tests
├── frontend/                     # Next.js 16 TypeScript application (9 main pages)
├── sample_docs/                  # Starter reference PDF generator and sample documents
├── docs/                         # Architecture, official PDF guide, AWS deployment guide
├── docker-compose.yml            # PostgreSQL, Qdrant, FastAPI backend, Next.js frontend
└── .env.example                  # Required environment variables template
```

## Quick Start

### 1. Configure Environment Variables

Copy `.env.example` to `.env` and set your credentials (`OPENAI_API_KEY`, `SECRET_KEY`, `DATABASE_URL`, `QDRANT_URL`):

```bash
cp .env.example .env
```

> **Note**: Never expose `OPENAI_API_KEY` or `SECRET_KEY` in `frontend/.env*` or `NEXT_PUBLIC_*` variables. If `OPENAI_API_KEY` is omitted, the backend refuses AI/embedding/Whisper requests cleanly with `503 Service Unavailable` rather than fabricating responses.

### 2. Option A: Run Everything with Docker Compose (Recommended)

```bash
docker compose up --build
```

- Frontend: `http://localhost:3000`
- Backend API & Swagger Docs: `http://localhost:8000/docs`
- Qdrant Dashboard: `http://localhost:6333/dashboard`

Seed an administrator user inside the running backend container:

```bash
docker compose exec backend python -m app.db.seed --email admin@nyayamitra.example --password YourStrongPassword123!
```

### 3. Option B: Local Development (Without Docker)

#### Backend (Python 3.11+ / 3.14)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set `DATABASE_URL` (PostgreSQL, or `sqlite:///./nyayamitra_local.db` for local non-Postgres dev) and `OPENAI_API_KEY` in `.env`, then initialize database and start FastAPI:

```powershell
alembic upgrade head
python -m app.db.seed --email admin@nyayamitra.example --password YourStrongPassword123!
uvicorn app.main:app --reload --port 8000
```

#### Frontend (Node.js 20+)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

## Starter Sample Documents & Official PDFs

Generate the starter reference PDFs into `sample_docs/`:

```powershell
backend\.venv\Scripts\python.exe sample_docs\generate_sample_pdfs.py
```

Log in as Admin at `/login`, open `/admin`, upload any PDF from `sample_docs/` (or authentic official PDFs downloaded per [docs/obtaining-official-pdfs.md](docs/obtaining-official-pdfs.md)), and click **Extract Scheme Card** on scheme documents to populate `/schemes`.

## Running Tests & RAG Evaluation

### Backend Unit & Integration Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest
```

### Multilingual RAG Evaluation Benchmark

Run the deterministic offline retrieval/guardrail benchmark (`Precision@k`, `MRR`, citation accuracy, hallucination refusal across English, Hindi, and Telugu):

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.eval.runner --mode offline --k 3
```

To run the benchmark end-to-end against live OpenAI embeddings and GPT (requires `OPENAI_API_KEY` in `.env`):

```powershell
.\.venv\Scripts\python.exe -m app.eval.runner --mode live --k 3
```

### Frontend TypeScript & Production Build Check

```powershell
cd frontend
npx tsc --noEmit
npm run build
```

## Additional Documentation

- [Architecture Guide](docs/architecture.md)
- [Obtaining Official Government PDFs](docs/obtaining-official-pdfs.md)
- [AWS Production Deployment Guide](docs/deployment-aws.md)
