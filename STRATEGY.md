# Interview Practice Strategy

> AI Engineer role — automotive industry (Isuzu)
> Stack: FastAPI + OpenRouter + Pinecone + ChromaDB

---

## What The Interviewer Wants To See

From the JD, they're checking **5 things**:

```
1. Can you build a RAG pipeline?          (vector DB + embeddings + retrieval)
2. Can you build an AI agent?             (stateful, multi-turn, decision-making)
3. Do you understand prompt engineering?  (system prompts, guardrails, safety)
4. Can you optimize cost?                 (token management, caching, summary)
5. Can you work with real AI tools?       (Pinecone, LangChain, OpenAI, etc.)
```

Your demo should hit ALL 5 in one project.

---

## The Demo: Car Expert Chatbot with RAG

A chatbot that answers questions about Isuzu vehicles using **real PDF data** (not hallucination). It remembers conversation, stays on topic, and retrieves relevant information from documents.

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

## What You Already Have

```
✅ FastAPI server with health check
✅ Interview route + controller + schema
✅ Config loader (YAML)
✅ Logger
```

## What You Need To Build

```
Phase 1 — RAG Pipeline (Pinecone)              PRIORITY: ★★★★★
Phase 2 — LLM Service (OpenRouter)              PRIORITY: ★★★★★
Phase 3 — Session Chat History                   PRIORITY: ★★★★☆
Phase 4 — Guardrails (Topic Restriction)         PRIORITY: ★★★☆☆
Phase 5 — Chat Summary (Token Optimization)      PRIORITY: ★★☆☆☆
```

---

## Phase 1: RAG Pipeline (Pinecone)

> **Why first:** This is the #1 thing the JD cares about. "Implement vector-based search, embeddings, and RAG systems" is a bullet point.

### 1.1 — Setup Pinecone

```
1. Sign up at https://app.pinecone.io (Google login, free tier)
2. Create index:
   - Name: "car-documents"
   - Dimensions: 1536 (for OpenAI text-embedding-3-small)
              or 384  (for local all-MiniLM-L6-v2)
   - Metric: cosine
3. Copy API key
```

### 1.2 — Prepare Car Data

Download or create a PDF with Isuzu car info. Even 2-3 pages is enough:
- Model names, prices
- Engine specs
- Features comparison

Save to `data/` folder.

### 1.3 — Create `lib/rag/document_store.py`

This file does the **RAG pipeline**:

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
        # OpenAI client (for embeddings) or SentenceTransformer (free)

    def load_pdf(self, pdf_path: str):
        # 1. PdfReader → extract text per page
        # 2. Split text into ~500 character chunks (simple split)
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

### 1.4 — Create a script to load PDF

```python
# scripts/load_documents.py
# Run once: python scripts/load_documents.py
# Loads PDF → chunks → embeds → stores in Pinecone
```

### What to explain in interview:

> "I extract text from PDF, split into overlapping chunks of ~500 characters to preserve context at boundaries, embed each chunk using text-embedding-3-small, and store in Pinecone. At query time, I embed the user's question with the same model and do cosine similarity search to find the top 3 most relevant chunks."

---

## Phase 2: LLM Service (OpenRouter)

> **Why:** Shows you can integrate LLMs and orchestrate the full flow.

### 2.1 — Create `api/service/interview_service.py`

This is the **brain** of the app. It orchestrates everything:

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

### 2.2 — The prompt structure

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

### What to explain in interview:

> "I use a layered prompt: system prompt for persona and guardrails, then RAG context from Pinecone, then conversation history for continuity, then the user's current message. This ensures the model stays on topic, uses real data, and remembers the conversation."

---

## Phase 3: Session Chat History

> **Why:** Shows you can build stateful applications.

### 3.1 — In-memory session store

```python
# Simple dict — explain you'd use PostgreSQL + Redis in production
sessions: dict[str, list[dict]] = {}

# Key = session_id (UUID)
# Value = [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
```

### 3.2 — Session flow

```
Request WITHOUT session_id:
  → Generate UUID → Create empty history → Return session_id

Request WITH session_id:
  → Load existing history → Append to prompt → Continue conversation
```

### 3.3 — Update schema

```python
class InterviewRequest(BaseModel):
    message: str
    session_id: str | None = None  # None = new, string = continue

class InterviewResponse(BaseModel):
    session_id: str
    message: str
    sources_used: int       # RAG chunks retrieved
    history_count: int      # Messages in session
```

### What to explain in interview:

> "For this demo I use in-memory dict. In production, I'd use PostgreSQL as source of truth and Redis as cache — read from Redis first for speed, fallback to PostgreSQL on cache miss. Each message is stored with session_id, role, content, and timestamp. I load the last 20-30 messages as context for the LLM."

---

## Phase 4: Guardrails

> **Why:** JD says "ensure AI safety, fairness, and privacy compliance"

### 4.1 — System prompt guardrail (easy, do this)

Already in the system prompt: "You ONLY discuss cars..."

### 4.2 — Pre-check guardrail (if time permits)

```python
async def is_on_topic(self, message: str) -> bool:
    # Option A: Keyword check (fast, free, no API call)
    off_topic_keywords = ["code", "python", "recipe", "homework"]
    if any(kw in message.lower() for kw in off_topic_keywords):
        return False

    # Option B: LLM classifier (better but costs tokens)
    # Ask a cheap model: "Is this message about cars? Answer yes/no"

    return True
```

### What to explain in interview:

> "I use two layers: the system prompt for soft enforcement — the model usually follows it but could be jailbroken. For hard enforcement, I add a pre-check before calling the main LLM — either keyword filtering for zero cost, or a cheap classifier call for better accuracy. This prevents wasting tokens on off-topic requests."

---

## Phase 5: Chat Summary (Token Optimization)

> **Why:** JD says "token optimization and API cost management"

### 5.1 — When history gets too long

```python
if len(chat_history) > 10:
    # Take older messages (all except last 6)
    older = chat_history[:-6]
    recent = chat_history[-6:]

    # Ask LLM to compress older messages into a summary
    summary = await self.summarize(older)

    # Replace history with: [summary_message, ...recent_messages]
    chat_history = [
        {"role": "system", "content": f"Previous conversation summary: {summary}"},
        *recent,
    ]
```

### What to explain in interview:

> "As conversations grow, sending all messages gets expensive and hits context limits. I compress older messages into a summary while keeping recent ones intact. This reduces token usage by ~70% on long conversations while preserving context."

---

## Folder Structure After All Phases

```
ai-practice/
├── server.py
├── config.yaml
├── data/
│   └── isuzu-brochure.pdf              ← Car data for RAG
├── scripts/
│   └── load_documents.py               ← One-time: load PDF into Pinecone
├── api/
│   ├── router/
│   │   ├── __init__.py
│   │   ├── health_route.py
│   │   └── interview_route.py           ← Update: pass session_id
│   ├── controller/
│   │   └── interview_controller.py      ← Update: use service
│   ├── service/                         ← NEW
│   │   ├── __init__.py
│   │   └── interview_service.py         ← Brain: LLM + RAG + session + guardrail
│   └── schemas/
│       └── interview.py                 ← Update: add session_id, response fields
├── lib/
│   ├── common/
│   │   ├── config.py
│   │   └── logger.py
│   └── rag/                             ← NEW
│       ├── __init__.py
│       └── document_store.py            ← Pinecone + embeddings
├── pyproject.toml
└── requirements.txt
```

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

## Interview Talking Points — Map to JD

| They Ask | You Show | You Say |
|---|---|---|
| "How do you implement RAG?" | Live demo: query about car specs | "PDF → chunk → embed with text-embedding-3-small → Pinecone. At query time, embed the question, cosine similarity search, inject top-k results into prompt." |
| "What vector DB experience?" | Pinecone index with real data | "I used Pinecone here. I've also evaluated FAISS for local/offline use and ChromaDB for prototyping. Pinecone's managed infrastructure is best for production." |
| "How do you handle AI safety?" | Guardrail demo: off-topic rejected | "Two-layer approach: system prompt for soft enforcement, pre-check classifier for hard enforcement. Also input sanitization and output validation." |
| "How do you manage token costs?" | Chat summary logic | "Summarize old history, limit retrieved chunks, use cheaper models for classification tasks, track usage per session." |
| "What about AI agents?" | Service orchestration flow | "My service acts as an orchestrator — guardrail check → RAG retrieval → prompt assembly → LLM call → session persistence. For complex workflows, I'd use LangGraph with multiple nodes running in parallel." |
| "LangChain/LlamaIndex experience?" | Explain your RAG approach | "I built RAG from scratch here to show I understand the internals. For complex workflows I'd use LangChain for LLM abstraction and LangGraph for multi-agent orchestration with parallel nodes." |
| "How do embeddings work?" | Show the embedding code | "Text → neural network → dense vector in high-dimensional space. Similar meaning = close vectors. Cosine similarity measures closeness. I use text-embedding-3-small (1536 dims) for quality/cost balance." |

---

## Architecture Diagram (Draw This On Whiteboard)

```
                    ┌─────────────────────────────────────┐
                    │           FastAPI Server              │
                    │                                       │
  User Request ────►│  Route → Controller → Service         │
                    │                          │            │
                    │              ┌────────────┼──────┐    │
                    │              │            │      │    │
                    │              ▼            ▼      ▼    │
                    │         ┌────────┐  ┌────────┐  ┌──┐ │
                    │         │Guardrail│  │  RAG   │  │  │ │
                    │         │ Check   │  │ Search │  │S │ │
                    │         └────┬───┘  └───┬────┘  │e │ │
                    │              │          │        │s │ │
                    │              ▼          ▼        │s │ │
                    │         ┌──────────────────────┐ │i │ │
                    │         │   Prompt Assembly     │ │o │ │
                    │         │  system + RAG context │ │n │ │
                    │         │  + history + user msg │ │  │ │
                    │         └──────────┬───────────┘ │S │ │
                    │                    │             │t │ │
                    │                    ▼             │o │ │
                    │         ┌──────────────────────┐ │r │ │
                    │         │   OpenRouter (LLM)    │ │e │ │
                    │         └──────────┬───────────┘ │  │ │
                    │                    │             │  │ │
                    │                    ▼             │  │ │
                    │              Save to session ────►  │ │
                    │                    │             └──┘ │
                    └────────────────────┼──────────────────┘
                                        │
                    ┌───────────────┐    │    ┌───────────────┐
                    │   Pinecone    │    │    │  PostgreSQL   │
                    │  (vectors)    │    │    │  (sessions)   │
                    │               │    │    │  * in-memory  │
                    │  PDF chunks   │    │    │    for demo    │
                    │  + embeddings │    ▼    │               │
                    └───────────────┘  User   └───────────────┘
```

---

## If They Ask "What Would You Improve?"

1. **PostgreSQL + Redis** for session persistence (not in-memory)
2. **LangGraph** for multi-node agent (router → evaluator → responder)
3. **Streaming** with SSE for real-time token delivery
4. **Multi-modal** — accept car images, use vision models
5. **Evaluation pipeline** — track answer quality, retrieval relevance
6. **Hybrid search** — combine vector search with keyword search (BM25)
7. **Authentication** — Bearer token per user
8. **Observability** — LangSmith tracing for debugging agent flows
