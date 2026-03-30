# Car Expert AI Chatbot - Step-by-Step Development Guide

> AI Engineer demo — automotive industry (Isuzu)
> Stack: FastAPI + OpenRouter + Pinecone

---

## Project Overview

A **RAG-powered AI chatbot** that answers questions about Isuzu vehicles using real PDF data. It retrieves relevant information from documents, remembers conversations, and stays on topic.

**What the interviewer wants to see:**

```
1. Can you build a RAG pipeline?          (vector DB + embeddings + retrieval)
2. Can you build an AI agent?             (stateful, multi-turn, decision-making)
3. Do you understand prompt engineering?   (system prompts, guardrails, safety)
4. Can you optimize cost?                 (token management, caching, summary)
5. Can you work with real AI tools?       (Pinecone, LangChain, OpenAI, etc.)
```

---

## Current Progress

```
✅ FastAPI server with health check
✅ Interview route + controller + schema
✅ Config loader (YAML)
✅ Logger
```

---

## Final Folder Structure

```
ai-practice/
├── server.py                            # FastAPI app entry point
├── config.yaml                          # Server + API keys config
├── data/
│   └── isuzu-brochure.pdf               # Car data for RAG
├── scripts/
│   └── load_documents.py                # One-time: load PDF into Pinecone
├── api/
│   ├── router/
│   │   ├── __init__.py                  # Combines all routers
│   │   ├── health_route.py              # GET /health
│   │   └── interview_route.py           # POST /interview
│   ├── controller/
│   │   └── interview_controller.py      # Request handling logic
│   ├── service/
│   │   └── interview_service.py         # Brain: LLM + RAG + session + guardrail
│   └── schemas/
│       └── interview.py                 # Pydantic request/response models
├── lib/
│   ├── common/
│   │   ├── config.py                    # YAML config loader
│   │   └── logger.py                    # Structured logging
│   └── rag/
│       └── document_store.py            # Pinecone + embeddings
├── pyproject.toml
└── requirements.txt
```

---

## Step-by-Step Development Plan

### Phase 1: RAG Pipeline (Pinecone) — PRIORITY: ★★★★★

> This is the #1 thing the JD cares about.

#### Step 1.1 — Setup Pinecone

```
1. Sign up at https://app.pinecone.io (free tier)
2. Create index:
   - Name: "car-documents"
   - Dimensions: 1536 (for OpenAI text-embedding-3-small)
   - Metric: cosine
3. Copy API key → add to config.yaml
```

#### Step 1.2 — Prepare Car Data

Download or create a PDF with Isuzu car info (2-3 pages is enough):
- Model names, prices
- Engine specs
- Features comparison

Save to `data/` folder.

#### Step 1.3 — Create `lib/rag/document_store.py`

```
PDF  →  Extract text  →  Split into chunks  →  Embed chunks  →  Store in Pinecone
                                                                        │
User query  →  Embed query  →  Search Pinecone  →  Get top 3 chunks  ──┘
```

**What to implement:**

```python
class DocumentStore:
    def __init__(self):
        # Pinecone client
        # OpenAI client (for embeddings)

    def load_pdf(self, pdf_path: str):
        # 1. PdfReader → extract text per page
        # 2. Split text into ~500 character chunks
        # 3. Embed each chunk → get vector
        # 4. Upsert to Pinecone with metadata {"text": chunk, "page": n}

    def search(self, query: str, top_k: int = 3) -> list[str]:
        # 1. Embed the query
        # 2. Pinecone query → top_k results
        # 3. Return the text from metadata
```

**Chunking strategy (keep it simple):**

```python
def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    chunks = []
    for i in range(0, len(text), chunk_size - overlap):
        chunks.append(text[i:i + chunk_size])
    return chunks
```

#### Step 1.4 — Create `scripts/load_documents.py`

```python
# Run once: python scripts/load_documents.py
# Loads PDF → chunks → embeds → stores in Pinecone
```

**Interview talking point:**
> "I extract text from PDF, split into overlapping chunks of ~500 characters to preserve context at boundaries, embed each chunk using text-embedding-3-small, and store in Pinecone. At query time, I embed the user's question with the same model and do cosine similarity search to find the top 3 most relevant chunks."

---

### Phase 2: LLM Service (OpenRouter) — PRIORITY: ★★★★★

> Shows you can integrate LLMs and orchestrate the full flow.

#### Step 2.1 — Update `config.yaml`

```yaml
server:
  host: "0.0.0.0"
  port: 8000

openrouter:
  api_key: ${OPENROUTER_API_KEY}
  model: "openai/gpt-4o-mini"
  base_url: "https://openrouter.ai/api/v1"

pinecone:
  api_key: ${PINECONE_API_KEY}
  index_name: "car-documents"

openai:
  api_key: ${OPENAI_API_KEY}   # for embeddings only
```

#### Step 2.2 — Create `api/service/interview_service.py`

This is the **brain** of the app:

```python
class InterviewService:

    async def chat(self, session_id, message) -> dict:
        # 1. Resolve session (new or existing)
        # 2. Guardrail check (is this about cars?)
        # 3. RAG search (get relevant chunks from Pinecone)
        # 4. Build prompt (system + RAG context + history + user message)
        # 5. Call OpenRouter
        # 6. Save messages to session
        # 7. Return response
```

#### Step 2.3 — The prompt structure

```python
messages = [
    # Layer 1: Persona + Guardrail
    {"role": "system", "content": """You are a car expert assistant for Isuzu.
    You ONLY discuss cars, vehicles, and automotive topics.
    If asked about unrelated topics, politely decline.
    Base your answers on the provided context. If the context doesn't
    contain the answer, say you don't have that information."""},

    # Layer 2: RAG Context (retrieved from Pinecone)
    {"role": "system", "content": f"""Relevant information from our database:
    ---
    {context_chunk_1}
    ---
    {context_chunk_2}
    ---
    {context_chunk_3}"""},

    # Layer 3: Chat History (from session)
    {"role": "user", "content": "previous question..."},
    {"role": "assistant", "content": "previous answer..."},

    # Layer 4: Current Question
    {"role": "user", "content": "How much is the D-Max?"},
]
```

#### Step 2.4 — Update controller to use service

```python
class InterviewController:
    def __init__(self):
        self.service = InterviewService()

    async def reply(self, request: InterviewRequest):
        result = await self.service.chat(request.session_id, request.message)
        return result
```

**Interview talking point:**
> "I use a layered prompt: system prompt for persona and guardrails, then RAG context from Pinecone, then conversation history for continuity, then the user's current message. This ensures the model stays on topic, uses real data, and remembers the conversation."

---

### Phase 3: Session Chat History — PRIORITY: ★★★★☆

> Shows you can build stateful applications.

#### Step 3.1 — In-memory session store

```python
# Simple dict — explain you'd use PostgreSQL + Redis in production
sessions: dict[str, list[dict]] = {}

# Key = session_id (UUID)
# Value = [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
```

#### Step 3.2 — Session flow

```
Request WITHOUT session_id:
  → Generate UUID → Create empty history → Return session_id

Request WITH session_id:
  → Load existing history → Append to prompt → Continue conversation
```

#### Step 3.3 — Update schema

```python
class InterviewRequest(BaseModel):
    message: str
    session_id: str | None = None  # None = new session, string = continue

class InterviewResponse(BaseModel):
    session_id: str
    message: str
    sources_used: int       # RAG chunks retrieved
    history_count: int      # Messages in session
```

**Interview talking point:**
> "For this demo I use in-memory dict. In production, I'd use PostgreSQL as source of truth and Redis as cache — read from Redis first for speed, fallback to PostgreSQL on cache miss."

---

### Phase 4: Guardrails (Topic Restriction) — PRIORITY: ★★★☆☆

> JD says "ensure AI safety, fairness, and privacy compliance"

#### Step 4.1 — System prompt guardrail (already done in Phase 2)

Already in the system prompt: "You ONLY discuss cars..."

#### Step 4.2 — Pre-check guardrail (if time permits)

```python
async def is_on_topic(self, message: str) -> bool:
    # Option A: Keyword check (fast, free, no API call)
    off_topic_keywords = ["code", "python", "recipe", "homework"]
    if any(kw in message.lower() for kw in off_topic_keywords):
        return False

    # Option B: LLM classifier (better but costs tokens)
    return True
```

**Interview talking point:**
> "Two layers: system prompt for soft enforcement, pre-check for hard enforcement. This prevents wasting tokens on off-topic requests."

---

### Phase 5: Chat Summary (Token Optimization) — PRIORITY: ★★☆☆☆

> JD says "token optimization and API cost management"

#### Step 5.1 — When history gets too long

```python
if len(chat_history) > 10:
    older = chat_history[:-6]
    recent = chat_history[-6:]

    summary = await self.summarize(older)

    chat_history = [
        {"role": "system", "content": f"Previous conversation summary: {summary}"},
        *recent,
    ]
```

**Interview talking point:**
> "As conversations grow, sending all messages gets expensive. I compress older messages into a summary while keeping recent ones intact. This reduces token usage by ~70% on long conversations."

---

## Coding Order

```
Step 1:  uv add openai pinecone pypdf                          (2 min)
Step 2:  Update config.yaml (add pinecone, openai, openrouter)  (3 min)
Step 3:  lib/rag/document_store.py                              (15 min)
Step 4:  Download/create car PDF → data/isuzu-brochure.pdf      (5 min)
Step 5:  scripts/load_documents.py → run it once                (5 min)
         ──── CHECKPOINT: PDF data is in Pinecone ────
Step 6:  api/service/interview_service.py                       (15 min)
Step 7:  Update schemas (add session_id, response model)        (3 min)
Step 8:  Update controller (use service)                        (3 min)
Step 9:  Update route (pass session_id through)                 (2 min)
         ──── CHECKPOINT: Working chatbot with RAG + sessions ────
Step 10: Test with curl                                         (5 min)
Step 11: Add guardrail pre-check (if time)                      (5 min)
Step 12: Add chat summary (if time)                             (5 min)
         ──── DONE ────
```

---

## Flow Diagram

```
User: "How much is the D-Max V-Cross?"
                │
    ┌───────────▼────────────┐
    │   Guardrail Check      │  ← Is this about cars? Yes → continue
    └───────────┬────────────┘
                │
    ┌───────────▼────────────┐
    │   Pinecone Search      │  ← Find relevant chunks from PDF
    │   "D-Max V-Cross"      │     Returns: pricing, specs, features
    └───────────┬────────────┘
                │
    ┌───────────▼────────────┐
    │   Build LLM Prompt     │  ← System prompt + RAG context + chat history + user query
    └───────────┬────────────┘
                │
    ┌───────────▼────────────┐
    │   OpenRouter Call       │  ← GPT-4o-mini via OpenRouter
    └───────────┬────────────┘
                │
    ┌───────────▼────────────┐
    │   Save to Session      │  ← Store user msg + AI msg in session
    └───────────┬────────────┘
                │
                ▼
AI: "The Isuzu D-Max V-Cross 3.0 starts at 1,169,000 THB..."
     (grounded in PDF data, not made up)
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health/` | Health check |
| `POST` | `/interview/` | Chat with the car expert (send message, get AI response) |

---

## Test Script (curl)

### Load documents first
```bash
python scripts/load_documents.py
```

### Test 1: New session
```bash
curl -X POST http://localhost:8000/interview/ \
  -H "Content-Type: application/json" \
  -d '{"message": "What Isuzu models are available?"}'
```

### Test 2: Continue session
```bash
curl -X POST http://localhost:8000/interview/ \
  -H "Content-Type: application/json" \
  -d '{"message": "How much is the top model?", "session_id": "FROM_PREVIOUS_RESPONSE"}'
```

### Test 3: Guardrail — should be rejected
```bash
curl -X POST http://localhost:8000/interview/ \
  -H "Content-Type: application/json" \
  -d '{"message": "Write me a Python script to sort a list"}'
```

### Test 4: RAG — should use PDF data
```bash
curl -X POST http://localhost:8000/interview/ \
  -H "Content-Type: application/json" \
  -d '{"message": "What engine does the D-Max use? What is the horsepower?"}'
```

---

## Future Improvements (mention in interview)

1. **PostgreSQL + Redis** for session persistence (not in-memory)
2. **LangGraph** for multi-node agent (router → evaluator → responder)
3. **Streaming** with SSE for real-time token delivery
4. **Authentication** — Bearer token per user
5. **Hybrid search** — combine vector search with keyword search (BM25)
6. **Observability** — LangSmith tracing for debugging agent flows
7. **Docker + Terraform** for production deployment on GCP

---

## Key Libraries

| Library | Purpose |
|---------|---------|
| FastAPI | HTTP framework |
| Pinecone | Vector database for RAG |
| OpenAI | Embeddings (text-embedding-3-small) |
| OpenRouter | LLM gateway (GPT-4o-mini) |
| PyPDF | PDF text extraction |
| Pydantic | Data validation |
| PyYAML | Config loading |
| uv | Package manager |
