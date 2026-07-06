# Clinical Workflow Automation Agent

An AI-powered clinical assistant backend that helps doctors search patients, retrieve prescriptions, query hospital SOPs (RAG), schedule appointments, and draft emails — with **human-in-the-loop approval** for sensitive actions.

Built with **clean layered architecture**, **LangGraph** for agent orchestration, **PostgreSQL** for structured data, and **ChromaDB** for document retrieval.

> **Note:** This is a portfolio / demonstration project. It is not intended for production clinical use without proper HIPAA compliance, auth, audit logging, and security hardening.

---

## Why This Project Exists

Hospital staff routinely switch between multiple systems: EHR for patient data, document repositories for SOPs, calendar tools for appointments, and email for follow-ups. This project demonstrates an **AI workflow agent** that unifies those tasks behind a single conversational interface while enforcing guardrails:

- **No hallucinated patient data** — tools fetch from PostgreSQL
- **No fabricated SOP content** — RAG returns real document chunks
- **Human approval** before sending emails or scheduling appointments
- **Conversation memory** across turns via LangGraph checkpointing

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (Chat UI)                       │
│              HTML / CSS / JS  →  served at /                 │
└─────────────────────────────┬───────────────────────────────┘
                              │ HTTP POST /chat
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (FastAPI)                     │
│         Request validation · Response extraction             │
│         Thread management · Approval resume                  │
└─────────────────────────────┬───────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   LangGraph Agent (Reasoning)                  │
│   chatbot → tools → update_context → chatbot → END           │
│   Checkpointing · Interrupts · System prompt                 │
└──────────────┬──────────────────────────────┬───────────────┘
               │                              │
               ▼                              ▼
┌──────────────────────────┐    ┌──────────────────────────────┐
│         Tools            │    │         RAG Pipeline          │
│  (LLM-facing interface)  │    │  PDF → chunks → embeddings   │
│  Structured dict returns │    │  ChromaDB → retriever        │
└──────────────┬───────────┘    └──────────────────────────────┘
               │
               ▼
┌──────────────────────────┐
│        Services          │
│  Business logic · Validation │
└──────────────┬───────────┘
               │
               ▼
┌──────────────────────────┐
│      Repositories        │
│  SQLAlchemy queries only │
└──────────────┬───────────┘
               │
               ▼
┌──────────────────────────┐
│   PostgreSQL (patients,  │
│   prescriptions, appts)  │
└──────────────────────────┘
```

### Layer Responsibilities (Single Responsibility Principle)

| Layer | Responsibility | Must NOT contain |
|-------|----------------|------------------|
| **API** | HTTP in/out, thread IDs, approval resume | SQL, business logic, prompts |
| **LangGraph** | Reasoning, routing, memory, interrupts | SQL, business logic |
| **Tools** | Expose capabilities to the LLM | SQL, formatted strings |
| **Services** | Validation, workflows | SQL queries, LLM calls |
| **Repositories** | Database access | Business logic |
| **RAG** | Load, chunk, embed, retrieve | Answer generation |
| **Models** | SQLAlchemy ORM definitions | Logic |

**Swapping implementations** (e.g. Gemini → OpenAI, PostgreSQL → MySQL, ChromaDB → Pinecone) requires changes in only one layer.

---

## Features

| Feature | Implementation |
|---------|----------------|
| Patient search | PostgreSQL + fuzzy name match |
| Prescription lookup | Latest prescription per patient |
| Hospital SOP Q&A | RAG over PDF documents (ChromaDB) |
| Appointment scheduling | DB write with human approval |
| Email drafting & sending | Simulated send with human approval |
| Ambiguity handling | Asks doctor to clarify when multiple patients match |
| Conversation memory | LangGraph SQLite checkpointer + `thread_id` |
| Structured tool outputs | Pydantic models → dict (Gemini formats natural language) |

---

## Tech Stack

| Category | Technology |
|----------|------------|
| API | FastAPI, Uvicorn, Pydantic v2 |
| Agent | LangGraph, LangChain |
| LLM | Google Gemini 2.5 Flash |
| Embeddings | Google `gemini-embedding-001` |
| Database | PostgreSQL, SQLAlchemy 2.0, Alembic |
| Vector Store | ChromaDB |
| PDF Parsing | pypdf |
| Frontend | Vanilla HTML / CSS / JavaScript |

---

## Project Structure

```
aidemo/
├── README.md
├── .env                          # Environment variables (not committed)
├── docker-compose.yml            # One-command setup (PostgreSQL + app)
└── Server/
    ├── Dockerfile
    ├── alembic/                  # Database migrations
    ├── frontend/                 # Chat UI (served at /)
    │   ├── index.html
    │   ├── styles.css
    │   └── app.js
    ├── knowledge/
    │   ├── hospital_docs/        # Place text-extractable PDFs here
    │   └── chroma/               # Vector index (generated)
    ├── app/
    │   ├── main.py               # FastAPI entry point
    │   ├── api/                  # HTTP layer
    │   ├── core/                 # Config, DB, LLM, embeddings, logging
    │   ├── graph/                # LangGraph agent
    │   │   ├── builder.py
    │   │   ├── state.py
    │   │   ├── prompts.py
    │   │   ├── interrupts.py
    │   │   ├── checkpointer.py
    │   │   ├── nodes/
    │   │   └── routers/
    │   ├── tools/                # LLM tools
    │   ├── services/             # Business logic
    │   ├── repositories/         # Data access
    │   ├── models/               # SQLAlchemy ORM
    │   ├── schemas/              # Pydantic DTOs
    │   └── rag/                  # Document ingestion & retrieval
    ├── requirements.txt
    └── .env.example
```

---

## LangGraph Workflow

```
START
  │
  ▼
chatbot ──(tool calls?)──► tools ──► update_context ──► chatbot
  │
  └──(no tools)──► END
```

- **chatbot** — binds Gemini with tools, injects system prompt + session context
- **tools** — executes `search_patient`, `get_prescription`, `retrieve_hospital_sop`, etc.
- **update_context** — extracts structured results into `state.context` (selected patient, prescription, etc.)
- **interrupt** — pauses graph inside `send_email` / `schedule_appointment` until doctor approves

---

## Quick Start

### Prerequisites

- Python 3.11+ (3.12 recommended)
- PostgreSQL running locally
- [Google AI Studio API key](https://aistudio.google.com/apikey)

### 1. Clone and set up environment

```bash
git clone <your-repo-url>
cd aidemo/Server

python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure environment

Create `.env` at project root (`aidemo/.env`) or `Server/.env`:

```env
GEMINI_API_KEY=your_api_key_here
DATABASE_URL=postgresql+psycopg://postgres:yourpassword@localhost:5432/clinical_agent
```

> If your password contains `@`, URL-encode it as `%40`.

Copy from `Server/.env.example` for all available settings.

### 3. Create database and run migrations

```sql
CREATE DATABASE clinical_agent;
```

```bash
cd Server
alembic upgrade head
```

This creates `patients`, `prescriptions`, `appointments` tables and seeds sample data (including two patients named Rahul for ambiguity-demo).

### 4. Ingest hospital SOP documents

Place **text-extractable** PDFs in `Server/knowledge/hospital_docs/`, then:

```bash
python -m app.rag.ingest
```

Verify you see `Indexed N chunks into ChromaDB` where N > 0. If N is 0, the PDF is likely image-based — use a searchable PDF instead.

### 5. Run the server

```bash
uvicorn app.main:app --reload
```

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/ | Chat UI |
| http://127.0.0.1:8000/docs | Swagger API docs |
| http://127.0.0.1:8000/chat | Chat API endpoint |

---

## API Usage

### Normal chat

```json
POST /chat
{
  "message": "What is Rahul's date of birth?"
}
```

Response includes `thread_id` — reuse it for follow-up messages.

### Continue conversation

```json
POST /chat
{
  "thread_id": "abc-123-from-response",
  "message": "Use patient ID 1"
}
```

### Approve sensitive action

When `requires_approval: true`:

```json
POST /chat
{
  "thread_id": "abc-123-from-response",
  "approval_response": "approved"
}
```

---

## Demo Script (2 minutes)

1. **Patient lookup and prescription retrieval**
   > "What is Rahul's date of birth?"
   → Agent finds Rahul Sharma and Rahul Verma, asks for clarification, then returns Rahul Sharma's prescription.

2. **Appointment scheduling with approval**
   > "Schedule an appointment for Rahul Sharma with Dr. Rao on July 9."
   → Agent asks for the patient and date, then shows the approval panel and confirms the booking after approval.

3. **RAG over hospital SOPs**
   > "Ok, list the things unit heads need to remember according to hospital SOP."
   → Agent retrieves the SOP passage from ChromaDB and synthesizes the answer.

---

## Screenshots

These screenshots match the three demo flows above.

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

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| Tools return `dict`, not formatted strings | LLM generates natural language; avoids double-formatting |
| Repository pattern | Testable data layer; SQL isolated from business logic |
| LangGraph interrupts for approval | Native pause/resume; no custom state machine |
| `context` dict in agent state | Scales better than many individual state fields |
| Alembic migrations (no `create_all`) | Production-standard schema versioning |
| Rate-limited RAG ingest | Respects Gemini free-tier embedding quotas |
| Separate `prompts.py` | Prompts are configuration, not buried in code |

---

## Sample Seed Data

| Patient | DOB | Email |
|---------|-----|-------|
| Rahul Sharma | 1998-04-10 | rahul@gmail.com |
| Rahul Verma | 1997-11-02 | rahulv@gmail.com |
| Priya Rao | 1996-01-15 | priya@gmail.com |

---

## Docker Setup

Run the entire stack (PostgreSQL + FastAPI server) with a single command:

```bash
# Add your GEMINI_API_KEY to .env first
docker compose up --build
```

Then run migrations and (optionally) ingest SOPs:

```bash
docker compose exec server alembic upgrade head
docker compose exec server python -m app.rag.ingest
```

Open http://localhost:8000 to use the Chat UI.

---

## What I Would Add for Production

- Authentication & role-based access (doctor, admin)
- HIPAA-compliant audit logging
- Unit & integration tests
- Real email provider (SendGrid / SES)
- Postgres checkpointer instead of SQLite
- Observability (OpenTelemetry, structured logs)
- Input sanitization and rate limiting on API

---

## License

MIT (or specify your preferred license)

## Author

Sayeesh Mahale — [LinkedIn](https://linkedin.com/in/sayeesh-mahale-55788b2b9/)
