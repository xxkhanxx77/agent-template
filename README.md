# Isuzu RAG Chatbot API

This project is a FastAPI service for an automotive question-answering assistant backed by retrieval-augmented generation (RAG). It loads vehicle brochure content into Pinecone, retrieves relevant document chunks with OpenAI embeddings, and answers with an LLM through OpenRouter.

The codebase currently exposes health and chat endpoints, keeps multi-turn chat history in memory, and includes helper scripts for PDF ingestion and vector search experiments.

## What It Does

- Serves a FastAPI API with Swagger docs.
- Retrieves brochure context from Pinecone before generating answers.
- Supports three chat paths:
  - `POST /interview/chat`
  - `POST /interview/chat-langchain`
  - `POST /interview/chat-langchain-summary`
- Summarizes retrieved context before answering in the session-aware LangChain flow.
- Stores chat history per `session_id` in process memory.

## Tech Stack

- Python 3.12
- FastAPI + Uvicorn
- LangChain
- OpenAI SDK
- OpenRouter
- Pinecone
- PyPDF
- PyYAML
- pytest

## Request Flow

```text
Client
  -> FastAPI route
  -> Controller
  -> InterviewService
  -> DocumentStore
  -> OpenAI embeddings + Pinecone retrieval
  -> OpenRouter LLM response
  -> JSON response
```

More detailed diagrams are in [ARCHITECTURE.md](/Users/admin/Desktop/hobbies/ai-practice/ARCHITECTURE.md) and [SEQUENCE_DIAGRAMS.md](/Users/admin/Desktop/hobbies/ai-practice/SEQUENCE_DIAGRAMS.md).

## Project Structure

```text
ai-practice/
├── server.py
├── config.yaml
├── api/
│   ├── controller/
│   ├── router/
│   ├── schemas/
│   └── service/
├── lib/
│   ├── common/
│   └── rag/
├── scripts/
├── tests/
└── data/
```

## Setup

### 1. Prerequisites

- Python 3.12+
- `uv`

Install `uv` if needed:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure secrets

The app reads from `config.yaml` at import time. If you are starting from the template, copy `config copy.yaml` and add the missing `openrouter` section used by the current service implementation.

Example:

```yaml
server:
  host: "0.0.0.0"
  port: 8000

pinecone:
  api_key: "your-pinecone-key"
  index_name: "your-index-name"

openai:
  api_key: "your-openai-key"

openrouter:
  api_key: "your-openrouter-key"
  base_url: "https://openrouter.ai/api/v1"
  model: "openai/gpt-4o-mini"
```

Important notes:

- `config copy.yaml` currently does not include `openrouter`, but the code requires it.
- The interview router creates the service on import, so missing credentials can break server startup before the first request.

## Run the API

```bash
uv run uvicorn server:app --reload
```

Open:

- Swagger UI: `http://127.0.0.1:8000/docs`
- Root endpoint: `http://127.0.0.1:8000/`
- Health endpoint: `http://127.0.0.1:8000/health/`

## API Endpoints

### `GET /`

Simple root check.

Response:

```json
{"message": "hello"}
```

### `GET /health/`

Returns service health and timestamp.

### `POST /interview/chat`

Basic RAG chat using `AsyncOpenAI` against the configured OpenRouter model.

Request:

```json
{"message": "What engine does the D-Max use?"}
```

### `POST /interview/chat-langchain`

RAG chat using LangChain message objects.

### `POST /interview/chat-langchain-summary`

Session-aware RAG chat with summarized retrieved context.

Request:

```json
{
  "message": "Summarize the D-Max engine specs",
  "session_id": null
}
```

Response shape:

```json
{
  "session_id": "uuid",
  "message": "assistant reply",
  "sources_used": 3,
  "history_count": 2
}
```

## Data Ingestion and Debug Scripts

These scripts are useful for local experiments:

- `uv run python scripts/test_read_pdf.py`
- `uv run python scripts/test_upload_pdf.py`
- `uv run python scripts/test_search.py`
- `uv run python scripts/test_upsert.py`
- `uv run python scripts/test_chat.py`

They assume valid API credentials and an accessible Pinecone index.

## Tests

Run:

```bash
uv run pytest
```

Current test coverage focuses on text chunking in `DocumentStore`.

## Known Limitations

- Session history is stored in memory and resets on process restart.
- Service dependencies are initialized eagerly during import.
- The config template is behind the current runtime requirements.
- Error handling returns string messages rather than structured error payloads.

## Documentation

- System design: [ARCHITECTURE.md](/Users/admin/Desktop/hobbies/ai-practice/ARCHITECTURE.md)
- Runtime diagrams: [SEQUENCE_DIAGRAMS.md](/Users/admin/Desktop/hobbies/ai-practice/SEQUENCE_DIAGRAMS.md)
