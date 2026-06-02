# Menscape Clinic Chatbot — API Reference

This document is intended for frontend developers building a UI that converses with this API. All endpoints are served by a FastAPI backend with a RAG pipeline powered by Pinecone and an LLM via OpenRouter.

---

## Base URL

```
http://localhost:8000
```

For production, replace with the deployed server address.

---

## Endpoints Overview

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Root check |
| GET | `/health/` | Service health status |
| POST | `/interview/chat` | Single-turn chat (stateless) |
| POST | `/interview/chat-langchain` | Single-turn chat via LangChain (stateless) |
| POST | `/interview/chat-langchain-summary` | Multi-turn chat with session history |

Interactive docs (Swagger UI) available at: `http://localhost:8000/docs`

---

## GET `/`

Simple root check.

**Response**
```json
{ "message": "hello" }
```

---

## GET `/health/`

Returns service health and current timestamp.

**Response**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-01T12:00:00.000000"
}
```

---

## POST `/interview/chat`

Single-turn stateless chat. Retrieves relevant clinic context from Pinecone and answers using the LLM. No session history is maintained between calls.

Use this for: simple one-off questions where you don't need conversation memory.

**Request**
```json
{
  "message": "What ED treatments do you offer?"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | yes | The user's question |

**Response**
```json
{
  "message": "Menscape offers several ED treatments including..."
}
```

| Field | Type | Description |
|-------|------|-------------|
| `message` | string | The assistant's reply |

---

## POST `/interview/chat-langchain`

Single-turn stateless chat using LangChain message objects internally. Same behavior as `/interview/chat` from the frontend's perspective — no session memory.

**Request**
```json
{
  "message": "How much does the Men's Health Check cost?"
}
```

**Response**
```json
{
  "message": "The Men's Health Check has three tiers: Basic at ฿9,900..."
}
```

Same request/response shape as `/interview/chat`.

---

## POST `/interview/chat-langchain-summary`

Multi-turn chat with session history. This is the recommended endpoint for a conversational UI. The server maintains conversation history per `session_id` in memory.

Use this for: a full chat interface where the user can ask follow-up questions.

**Request**
```json
{
  "message": "Tell me about shockwave therapy",
  "session_id": null
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | yes | The user's message |
| `session_id` | string or null | no | Pass `null` or omit on the first message. The server creates a new session and returns a `session_id`. Pass that ID on every subsequent message to continue the conversation. |

**Response**
```json
{
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "message": "Focus Shockwave Therapy uses acoustic waves to...",
  "sources_used": 3,
  "history_count": 2
}
```

| Field | Type | Description |
|-------|------|-------------|
| `session_id` | string (UUID) | Save this and send it with every follow-up message |
| `message` | string | The assistant's reply |
| `sources_used` | integer | Number of knowledge base chunks retrieved for this response |
| `history_count` | integer | Total number of messages in this session so far |

**Conversation flow example**

```
Turn 1:  POST { message: "What is shockwave therapy?", session_id: null }
         <- { session_id: "abc-123", message: "...", ... }

Turn 2:  POST { message: "How many sessions do I need?", session_id: "abc-123" }
         <- { session_id: "abc-123", message: "...", ... }

Turn 3:  POST { message: "What is the cost?", session_id: "abc-123" }
         <- { session_id: "abc-123", message: "...", ... }
```

---

## CORS

CORS is not configured by default. If your frontend runs on a different origin (e.g. `http://localhost:3000`), add CORS middleware to `server.py` before making requests:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Error Responses

Errors return a string message in the response body. The shape is not a structured JSON error — handle them as plain text strings from the `message` field or catch non-2xx HTTP status codes.

---

## Recommended Endpoint for a Chat UI

Use **`POST /interview/chat-langchain-summary`** for any chat interface. It is the only endpoint that:
- Maintains conversation history across multiple turns
- Returns a `session_id` to track the conversation
- Summarizes retrieved context before answering (better quality responses)

Store the `session_id` in frontend state (e.g. `useState`, `localStorage`) after the first response and send it with every subsequent message.

---

## Knowledge Base

The chatbot is trained on Menscape Clinic's services and packages including:
- Erectile Dysfunction treatments
- Premature Ejaculation treatments
- Low Libido programs
- IV Drip therapy formulas
- Men's Health Check packages (Basic / Popular / Complete with pricing)
- All other clinic services and packages

If a question falls outside the knowledge base, the bot will suggest contacting the clinic directly via WhatsApp.
