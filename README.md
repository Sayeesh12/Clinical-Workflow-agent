# Clinical Workflow Automation Agent

An AI-powered clinical assistant backend that helps doctors search patients, retrieve prescriptions, query hospital SOPs (RAG), schedule appointments, and draft emails — with **Human-in-the-Loop (HITL) approval** for sensitive actions.

Refactored into a modern **Model Context Protocol (MCP)** architecture with **Amazon S3** document storage, **offline automated RAG ingestion**, and **Gmail API** email integration.

> **Note:** This is a portfolio / demonstration project. It is not intended for production clinical use without proper HIPAA compliance, auth, audit logging, and security hardening.

---

## Architecture Overview

```
                                React Frontend
                                      │
                                FastAPI Backend
                                      │
                               LangGraph Agent
                                 + MCP Client
                                      │
           ┌──────────────────────────┼──────────────────────────┐
           │                          │                          │
           ▼                          ▼                          ▼
  Patient MCP Server         Knowledge MCP Server      Communication MCP Server
           │                          │                          │
           ▼                          ▼                          ▼
    Patient Service           Knowledge Service            Gmail Service
           │                          │                          │
           ▼                          ▼                          ▼
   Patient Repository              ChromaDB                  Gmail API
           │                          ▲
           ▼                          │
       PostgreSQL             Amazon S3 (PDFs)
```

---

## System Design & Key Architecture Principles

1. **Layered Separation of Concerns**:
   - **API Layer (`app/api/`)**: Handles FastAPI HTTP request/response parsing and interrupt resolution.
   - **Agent Layer (`app/graph/`)**: LangGraph StateGraph governing chatbot reasoning, context merging, and human approval interrupts.
   - **Protocol Layer (`app/mcp/`)**: Central **MCP Client** routing execution requests across independent **MCP Servers** (`patient`, `knowledge`, `communication`).
   - **Service Layer (`app/services/`)**: Enforces domain business rules (`patient_service`, `prescription_service`, `appointment_service`, `s3_service`, `gmail_service`).
   - **Repository Layer (`app/repositories/`)**: Encapsulates SQLAlchemy database queries. Business logic is strictly kept out of repositories.

2. **Model Context Protocol (MCP) Architecture**:
   Decouples capabilities into 3 specialized MCP Servers:
   - **Patient MCP Server** (`app/mcp/patient_server.py`): Patient lookup, profile retrieval, prescription queries, appointment scheduling.
   - **Knowledge MCP Server** (`app/mcp/knowledge_server.py`): SOP searching and document chunk retrieval.
   - **Communication MCP Server** (`app/mcp/communication_server.py`): External email dispatch via official Gmail API.

3. **Offline Knowledge Ingestion Pipeline (Amazon S3 + ChromaDB)**:
   ```
   Hospital SOP PDFs ──► Amazon S3 ──► Parser ──► Chunker ──► Embedder ──► ChromaDB
   ```
   - **S3 Storage**: Source SOP PDFs reside in Amazon S3 (`S3_BUCKET_NAME`). Embeddings and vectors are **never** stored in S3.
   - **Offline Ingestion**: Full PDF parsing and vector indexing run offline on upload/update.
   - **Runtime Query Optimization**: During runtime interactions, the agent only embeds the doctor's search string. Full document re-parsing/re-embedding is avoided.

---

## Tech Stack

| Category | Technology |
|----------|------------|
| **API Framework** | FastAPI, Uvicorn, Pydantic v2 |
| **Agent & Protocol** | LangGraph, LangChain, **Model Context Protocol (MCP)** |
| **LLM** | Google Gemini 2.5 Flash |
| **Embeddings** | Google `gemini-embedding-001` |
| **Cloud Storage** | **Amazon S3** (`boto3`) |
| **Email Integration** | **Gmail API** (`google-api-python-client`) |
| **Database & ORM** | PostgreSQL, SQLAlchemy 2.0, Alembic |
| **Vector Store** | ChromaDB |
| **PDF Parsing** | pypdf |
| **Testing** | pytest, pytest-cov |
| **Frontend** | Vanilla HTML / CSS / JavaScript |

---

## Project Structure

```
aidemo/
├── README.md
├── INTERVIEW_GUIDE.md            # Technical interview preparation guide
├── .env.example                  # Environment configuration template
├── docker-compose.yml            # Container setup (PostgreSQL + FastAPI Server)
└── Server/
    ├── Dockerfile
    ├── alembic/                  # Database migrations
    ├── frontend/                 # Chat UI (served at /)
    ├── knowledge/
    │   ├── hospital_docs/        # Local PDF staging directory
    │   └── chroma/               # Local ChromaDB vector index
    ├── app/
    │   ├── main.py               # FastAPI entry point
    │   ├── api/                  # FastAPI routes (`chat.py`)
    │   ├── core/                 # Config, DB, LLM, embeddings, logging
    │   ├── graph/                # LangGraph agent state graph & interrupts
    │   ├── mcp/                  # MCP Client & MCP Servers
    │   ├── services/             # S3, Gmail, Patient, Prescription, Appointment services
    │   ├── ingestion/            # Offline S3-to-ChromaDB ingestion pipeline
    │   ├── tools/                # LLM tools (routing via MCP Client + HITL)
    │   ├── repositories/         # SQLAlchemy data access layer
    │   ├── models/               # SQLAlchemy ORM Models
    │   ├── schemas/              # Pydantic DTOs
    │   └── rag/                  # Retriever & vector store access
    └── tests/                    # Automated testing suite
        ├── conftest.py
        ├── test_patient_service.py
        ├── test_rag.py
        └── test_mcp.py
```

---

## Runtime Workflow

```
User / Frontend
      │  HTTP POST /chat
      ▼
FastAPI API Layer
      │
      ▼
LangGraph Agent StateGraph
      │  (Tool Execution Decision)
      ▼
MCP Client Execution Layer
      │
      ▼
Target MCP Server  (Patient / Knowledge / Communication)
      │
      ▼
Domain Services (PostgreSQL / ChromaDB / S3 / Gmail API)
```

---

## Environment Setup & Configuration

Copy `.env.example` to `.env` in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
EMBED_INGEST_BATCH_SIZE=8
EMBED_INGEST_DELAY_SECONDS=2.0
EMBED_INGEST_RETRY_SECONDS=40
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/clinical_agent
CHROMA_PERSIST_DIRECTORY=knowledge/chroma
CHECKPOINT_DB_PATH=checkpoints.db
LOG_LEVEL=INFO
SOP_DOCUMENTS_PATH=knowledge/hospital_docs

# Amazon S3 Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key_id_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key_here
AWS_REGION=us-east-1
S3_BUCKET_NAME=clinical-sop-documents

# Gmail API Configuration
GOOGLE_CLIENT_ID=your_google_client_id_here
GOOGLE_CLIENT_SECRET=your_google_client_secret_here
GMAIL_REFRESH_TOKEN=your_gmail_refresh_token_here
```

---

## Quick Start

### 1. Clone & Install Dependencies

```bash
git clone <your-repo-url>
cd aidemo/Server

python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Database Migration

```bash
cd Server
alembic upgrade head
```

### 3. Run Offline Ingestion (S3 to ChromaDB)

```bash
python -m app.ingestion.ingest_documents
```

### 4. Run Automated Tests

```bash
pytest
```

### 5. Run Application Server

```bash
uvicorn app.main:app --reload --port 8000
```

Access the UI at `http://localhost:8000`.

---

## Docker Compose Setup

Run PostgreSQL and FastAPI backend via Docker Compose:

```bash
docker-compose up --build
```

Run database migrations and offline ingestion inside container:

```bash
docker-compose exec server alembic upgrade head
docker-compose exec server python -m app.ingestion.ingest_documents
```

---

## Screenshots

### Patient search and prescription lookup

![Patient search and prescription lookup](screenshots/Screenshot%202026-07-05%20173846.png)

*The agent resolves an ambiguous patient query, asks for clarification, and returns Rahul Sharma's prescription.*

### Appointment scheduling with approval

![Appointment approval flow](screenshots/Screenshot%202026-07-06%20175854.png)

*An appointment request triggers the human approval panel with the patient, doctor, and date.*

![Appointment approved](screenshots/Screenshot%202026-07-06%20175953.png)

*After approval, the agent confirms the appointment was successfully scheduled.*

### Hospital SOP RAG demo

![Hospital SOP excerpt](screenshots/Screenshot%202026-07-06%20180143.png)

*A hospital SOP page is retrieved and displayed as source material for the RAG workflow.*

![RAG answer from hospital SOP](screenshots/Screenshot%202026-07-06%20180340.png)

*The agent synthesizes a final answer from the retrieved SOP content.*

---

## Future Improvements

1. **HIPAA & Audit Trail Hardening**:
   - Implement audit logging middleware for PHI (Protected Health Information) data accesses.
   - Integrate RBAC (Role-Based Access Control) with JWT token authorization.

2. **Asynchronous Task Queue**:
   - Move PDF S3 document parsing and ingestion jobs to background workers via Celery / Redis.

3. **Advanced RAG Retrieval**:
   - Implement Hybrid Search (BM25 keyword search + Dense Vector Embeddings) and Reranking for enhanced medical document retrieval accuracy.

---

## License

MIT

## Author

Sayeesh Mahale — [LinkedIn](https://linkedin.com/in/sayeesh-mahale-55788b2b9/)
