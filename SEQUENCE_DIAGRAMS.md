# Sequence Diagrams

This document captures the main runtime flows in the repository using Mermaid sequence diagrams.

## 1. Health Check Flow

```mermaid
sequenceDiagram
    actor Client
    participant FastAPI as FastAPI Router
    participant Health as health_route.py

    Client->>FastAPI: GET /health/
    FastAPI->>Health: health_check()
    Health-->>FastAPI: HealthResponse(status, timestamp)
    FastAPI-->>Client: 200 OK JSON
```

## 2. Session-Aware Chat Flow

This is the most complete path in the current codebase and corresponds to `POST /interview/chat-langchain-summary`.

```mermaid
sequenceDiagram
    actor User
    participant Route as interview_route.py
    participant Controller as InterviewController
    participant Service as InterviewService
    participant Store as DocumentStore
    participant OpenAI as OpenAI Embeddings
    participant Pinecone as Pinecone
    participant OpenRouter as OpenRouter via ChatOpenAI
    participant Memory as in-memory sessions

    User->>Route: POST /interview/chat-langchain-summary
    Route->>Controller: chat_langchain_summary(body)
    Controller->>Service: chat_langchain_with_summary_context_chat_session(message, session_id)

    alt session missing or unknown
        Service->>Memory: create UUID session
        Memory-->>Service: empty history
    else existing session
        Service->>Memory: load history
        Memory-->>Service: prior messages
    end

    Service->>Store: search(message, top_k=3)
    Store->>OpenAI: embeddings.create(query)
    OpenAI-->>Store: query embedding
    Store->>Pinecone: index.query(vector, include_metadata=true)
    Pinecone-->>Store: top matches with metadata.text
    Store-->>Service: matching chunks

    Service->>OpenRouter: summarize retrieved context
    OpenRouter-->>Service: summarized context

    Service->>OpenRouter: final answer with system prompt + summary + history + user message
    OpenRouter-->>Service: assistant response

    Service->>Memory: append user message and assistant reply
    Memory-->>Service: updated session

    Service-->>Controller: {session_id, message, sources_used, history_count}
    Controller-->>Route: response dict
    Route-->>User: 200 OK JSON
```

## 3. Direct Chat Flow

This flow corresponds to `POST /interview/chat`.

```mermaid
sequenceDiagram
    actor User
    participant Route as interview_route.py
    participant Controller as InterviewController
    participant Service as InterviewService
    participant Store as DocumentStore
    participant OpenAI as OpenAI Embeddings
    participant Pinecone as Pinecone
    participant OpenRouter as AsyncOpenAI client

    User->>Route: POST /interview/chat
    Route->>Controller: chat(body)
    Controller->>Service: chat(message)
    Service->>Store: search(message)
    Store->>OpenAI: embeddings.create(query)
    OpenAI-->>Store: query embedding
    Store->>Pinecone: similarity search
    Pinecone-->>Store: top matching chunks
    Store-->>Service: context text
    Service->>OpenRouter: chat.completions.create(messages)
    OpenRouter-->>Service: model response
    Service-->>Controller: reply text
    Controller-->>Route: {"message": "..."}
    Route-->>User: 200 OK JSON
```

## 4. PDF Ingestion and Upsert Flow

This is the path used by the helper scripts when loading brochure content into Pinecone.

```mermaid
sequenceDiagram
    actor Developer
    participant Script as scripts/test_upload_pdf.py
    participant Store as DocumentStore
    participant PDF as PdfReader
    participant OpenAI as OpenAI Embeddings
    participant Pinecone as Pinecone

    Developer->>Script: run upload script
    Script->>Store: load_pdf(pdf_path)
    Store->>PDF: read pages
    PDF-->>Store: extracted text
    Store->>Store: chunk_text(text, chunk_size=500, overlap=50)
    Store-->>Script: chunks

    Script->>Store: embed_chunks(chunks)
    loop for each chunk
        Store->>OpenAI: embeddings.create(chunk)
        OpenAI-->>Store: embedding vector
    end
    Store-->>Script: embeddings

    Script->>Store: upsert_pinecone(chunks, embeddings)
    Store->>Pinecone: index.upsert(vectors)
    Pinecone-->>Store: upsert complete
    Store-->>Script: done
```

## 5. Import-Time Initialization Flow

This flow is worth documenting because it affects startup behavior.

```mermaid
sequenceDiagram
    participant Python as Python import system
    participant Server as server.py
    participant Router as interview_route.py
    participant Controller as InterviewController
    participant Service as InterviewService
    participant Store as DocumentStore
    participant Config as config.yaml

    Python->>Server: import server.py
    Server->>Router: import api.router
    Router->>Controller: create controller instance
    Controller->>Service: create service instance
    Service->>Store: create document store
    Service->>Config: read openrouter settings
    Store->>Config: read pinecone and openai settings
```

This means missing or invalid config can fail application startup before any request is handled.
