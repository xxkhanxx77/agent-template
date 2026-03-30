# Architecture

This document describes the current system architecture of the FastAPI-based Isuzu RAG chatbot service. It focuses on the code that exists in the repository today, not on planned future work.

## System Overview

```mermaid
graph TD
    Client[Client or Swagger UI] --> Server[FastAPI app in server.py]
    Server --> Router[api.router]
    Router --> HealthRoute[health_route]
    Router --> InterviewRoute[interview_route]
    InterviewRoute --> Controller[InterviewController]
    Controller --> Service[InterviewService]
    Service --> Store[DocumentStore]
    Store --> OpenAIEmbeddings[OpenAI Embeddings API]
    Store --> Pinecone[Pinecone Index]
    Service --> OpenRouter[OpenRouter LLM Gateway]
    OpenRouter --> Model[Configured chat model]
    Service --> Memory[In-memory session store]
    Service --> Config[config.yaml]
    Store --> Config
```

## Code Architecture

The codebase is organized into a thin API layer, a service layer, and shared infrastructure helpers.

### Entry Point

- `server.py`
- Creates the FastAPI app.
- Registers the aggregated router.
- Uses `config.yaml` for host and port when run directly.

### Router Layer

- `api/router/__init__.py`
- `api/router/health_route.py`
- `api/router/interview_route.py`

Responsibilities:

- Define public HTTP endpoints.
- Validate request and response shapes through Pydantic schemas.
- Forward requests to the controller layer.

### Controller Layer

- `api/controller/interview_controller.py`

Responsibilities:

- Instantiate the interview service.
- Call the correct service method for each endpoint.
- Catch exceptions and convert them into simple JSON responses.

### Service Layer

- `api/service/interview_service.py`

Responsibilities:

- Coordinate retrieval and generation.
- Build prompts and LangChain message lists.
- Summarize retrieved context.
- Manage chat sessions in memory with UUID keys.
- Call OpenRouter either directly through `AsyncOpenAI` or through `ChatOpenAI`.

### Shared Infrastructure

- `lib/common/config.py`
- `lib/common/logger.py`
- `lib/rag/document_store.py`

Responsibilities:

- Load YAML config.
- Provide a shared logger.
- Read PDFs, chunk text, embed text, query Pinecone, and upsert vectors.

## Layer Boundaries

```mermaid
graph LR
    A[Routes] --> B[Controller]
    B --> C[Service]
    C --> D[Shared libraries]
    D --> E[External APIs]
```

Boundary rules in the current code:

- Routes do not talk to external services directly.
- Controllers do not implement retrieval logic.
- The service layer owns orchestration.
- `DocumentStore` owns embeddings, PDF extraction, and vector search.

## Main Runtime Paths

### Health path

`/health/` is isolated from the RAG pipeline and simply returns a timestamped health response.

### Basic chat path

`/interview/chat`:

- Receives the user message.
- Runs vector search through `DocumentStore.search`.
- Builds a prompt with retrieved context.
- Calls OpenRouter through the `AsyncOpenAI` client.

### LangChain chat path

`/interview/chat-langchain`:

- Uses the same retrieval flow.
- Sends `SystemMessage` and `HumanMessage` objects through `ChatOpenAI`.

### Session-aware summary path

`/interview/chat-langchain-summary`:

- Resolves or creates a `session_id`.
- Retrieves top matching chunks from Pinecone.
- Summarizes the raw retrieved context.
- Combines system prompt, summarized context, prior history, and the new user message.
- Saves the new turn in the in-memory session dictionary.

## Retrieval-Augmented Generation Design

```mermaid
graph TD
    PDF[PDF brochure] --> Extract[Extract text with PyPDF]
    Extract --> Chunk[Chunk text with overlap]
    Chunk --> Embed[Create embeddings with OpenAI]
    Embed --> Upsert[Upsert vectors into Pinecone]
    Query[User question] --> QueryEmbed[Embed question]
    QueryEmbed --> Search[Search Pinecone top_k]
    Search --> Context[Return matching chunk text]
    Context --> Prompt[Build LLM prompt]
    Prompt --> Answer[Generate answer]
```

Current retrieval characteristics:

- Chunking uses fixed-size character windows with overlap.
- Embeddings use `text-embedding-3-small`.
- Query results include metadata text for prompt assembly.
- The summary flow compresses retrieved context before the final answer step.

## Module Responsibilities

### `server.py`

- Application startup and app factory.
- Router registration.

### `api/router/interview_route.py`

- Declares the three chat endpoints.
- Holds a module-level controller instance.

### `api/controller/interview_controller.py`

- Thin adapter from route payloads to service calls.

### `api/service/interview_service.py`

- Core orchestration logic.
- Session management.
- Prompt construction.
- LangChain and direct OpenAI-client execution paths.

### `lib/rag/document_store.py`

- Pinecone client creation.
- OpenAI embedding generation.
- PDF loading and text extraction.
- Chunk generation.
- Vector upsert and similarity search.

## Configuration Model

Runtime configuration is loaded from `config.yaml`.

Expected sections:

- `server`
- `pinecone`
- `openai`
- `openrouter`

Important implementation detail:

- The current checked-in template file does not fully match the code.
- Because service objects are created during import, configuration errors surface early during app startup.

## Operational Characteristics

### Strengths

- Clear separation between route handling and orchestration.
- Minimal code path from HTTP request to RAG answer.
- Easy to test and reason about the text chunking logic.

### Current limitations

- Session state is process-local and not durable.
- External clients are created eagerly, not lazily.
- The service layer mixes business logic, session state, and third-party client setup.
- Tests around full request flow are not present yet.

## Related Docs

- Runtime flows: [SEQUENCE_DIAGRAMS.md](/Users/admin/Desktop/hobbies/ai-practice/SEQUENCE_DIAGRAMS.md)
- Project overview: [README.md](/Users/admin/Desktop/hobbies/ai-practice/README.md)
