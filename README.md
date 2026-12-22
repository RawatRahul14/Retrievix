# Retrievix

### Agentic Knowledge Intelligence Platform

Retrievix is an agentic Retrieval-Augmented Generation (RAG) platform designed to transform document-based knowledge into contextual, conversational intelligence.

It goes beyond traditional RAG pipelines by combining semantic retrieval, neural reranking, evidence evaluation, contextual memory, and agentic workflows.

Powered by LangGraph, Retrievix maintains conversation context across sessions, understands follow-up questions, retrieves relevant information from knowledge bases, and generates responses grounded in retrieved evidence.

## Core Features

- **Document Processing:** Extract and process document content using Docling.
- **Semantic Search:** Generate vector embeddings and retrieve relevant document chunks using PostgreSQL and pgvector.
- **Neural Reranking:** Improve retrieval precision using BGE Reranker.
- **Agentic RAG:** Coordinate multiple specialized agent nodes through LangGraph.
- **Contextual Query Understanding:** Interpret follow-up questions using conversation history and active context.
- **Contextual Memory:** Discover, select, create, and update conversation contexts.
- **Persistent Sessions:** Store users, sessions, contexts, and messages in MongoDB.
- **Evidence Evaluation:** Evaluate whether retrieved information sufficiently supports an answer.
- **Grounded Generation:** Generate responses with supporting sources and citations.
- **REST API:** Expose functionality through a FastAPI backend.

## Architecture

Retrievix is organized around three major components:

### Retrieval Pipeline

The retrieval pipeline transforms user queries into relevant, ranked evidence.

1. Document ingestion and extraction using Docling.
2. Text chunking and embedding generation.
3. Vector storage in PostgreSQL with pgvector.
4. Semantic retrieval of relevant chunks.
5. Neural reranking using BGE Reranker.
6. Context construction for downstream generation.

### Agentic Workflow

The agent workflow is orchestrated using LangGraph.

The main workflow includes:

1. **Context Analysis:** Determine whether the active conversation context is sufficient.
2. **Context Discovery:** Identify potentially relevant existing contexts.
3. **Context Selection:** Select the most appropriate context for the current query.
4. **Context Operation:** Create or update conversation contexts as required.
5. **Query Contextualization:** Rewrite follow-up questions into standalone queries when necessary.
6. **Retrieval:** Retrieve relevant evidence from the knowledge base.
7. **Evidence Evaluation:** Determine whether the retrieved evidence is sufficient to answer the query.
8. **Answer Generation:** Generate a response grounded in retrieved information.
9. **Memory Updates:** Maintain conversation and session state for subsequent interactions.

If the available evidence is insufficient, the workflow can return an appropriate response rather than generating an unsupported answer.

### Contextual Memory

Retrievix uses MongoDB for persistent conversational memory.

It maintains:

- Users
- Sessions
- Conversation contexts
- Messages
- Active context information
- Recent conversation history

LangGraph checkpointing is also backed by MongoDB, allowing graph execution state to persist across interactions.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.11 |
| API Framework | FastAPI |
| Agent Orchestration | LangGraph |
| LLM Integration | LangChain |
| Language Model | OpenAI GPT-4o-mini |
| Embeddings | BGE Small English v1.5 |
| Reranking | BGE Reranker Base |
| Document Processing | Docling |
| Vector Database | PostgreSQL + pgvector |
| Persistent Memory | MongoDB |
| Data Validation | Pydantic |
| Dependency Management | uv |

## Project Structure

```text
Directory structure:
└── rawatrahul14-retrievix/
    ├── README.md
    ├── alembic.ini
    ├── LICENSE
    ├── pyproject.toml
    ├── .python-version
    ├── migrations/
    │   ├── README
    │   ├── env.py
    │   ├── script.py.mako
    │   └── versions/
    │       └── 5317aac59922_create_documents_and_chunks_tables.py
    ├── src/
    │   └── retrievix/
    │       ├── __init__.py
    │       ├── main.py
    │       ├── agent/
    │       │   ├── __init__.py
    │       │   ├── edges.py
    │       │   ├── graph.py
    │       │   ├── schemas.py
    │       │   ├── state.py
    │       │   ├── memory/
    │       │   │   ├── __init__.py
    │       │   │   ├── context_discovery.py
    │       │   │   └── repository.py
    │       │   ├── node/
    │       │   │   ├── __init__.py
    │       │   │   ├── answer_generation.py
    │       │   │   ├── context_analyzer.py
    │       │   │   ├── context_association.py
    │       │   │   ├── context_discovery.py
    │       │   │   ├── context_operation.py
    │       │   │   ├── context_selection.py
    │       │   │   ├── context_summary.py
    │       │   │   ├── evidence_evaluation.py
    │       │   │   ├── insufficient_evidence.py
    │       │   │   ├── query_contextualizer.py
    │       │   │   ├── retrieval.py
    │       │   │   └── session_update.py
    │       │   └── services/
    │       │       └── context_operations.py
    │       ├── api/
    │       │   ├── __init__.py
    │       │   ├── routes/
    │       │   │   └── v1/
    │       │   │       ├── __init__.py
    │       │   │       ├── health.py
    │       │   │       ├── message.py
    │       │   │       ├── session.py
    │       │   │       └── user.py
    │       │   ├── schemas/
    │       │   │   ├── message.py
    │       │   │   ├── session.py
    │       │   │   └── user.py
    │       │   └── services/
    │       │       ├── message.py
    │       │       ├── session.py
    │       │       └── user.py
    │       ├── core/
    │       │   ├── __init__.py
    │       │   ├── config.py
    │       │   ├── database.py
    │       │   └── logging.py
    │       ├── database/
    │       │   ├── __init__.py
    │       │   ├── base.py
    │       │   ├── repository.py
    │       │   └── models/
    │       │       ├── __init__.py
    │       │       ├── chunk.py
    │       │       └── document.py
    │       ├── ingestion/
    │       │   ├── __init__.py
    │       │   ├── chunker.py
    │       │   ├── embedder.py
    │       │   ├── parser.py
    │       │   ├── pipeline.py
    │       │   └── schemas.py
    │       └── retrieval/
    │           ├── __init__.py
    │           ├── context_builder.py
    │           ├── pipeline.py
    │           ├── reranker.py
    │           ├── retriever.py
    │           └── schemas.py
    └── tests/
        ├── __init__.py
        ├── manual_context_analyzer.py
        ├── test_agent_graph.py
        ├── test_answer_generation.py
        ├── test_config.py
        ├── test_context_association.py
        ├── test_context_discovery.py
        ├── test_context_discovery_node.py
        ├── test_context_operation_node.py
        ├── test_context_operations.py
        ├── test_context_selection_node.py
        ├── test_context_summary.py
        ├── test_evidence_evaluation.py
        ├── test_ingestion.py
        ├── test_logging.py
        ├── test_memory.py
        ├── test_memory_repository.py
        ├── test_query_contextualizer.py
        ├── test_retrieval_node.py
        ├── test_session_update.py
        └── test_workflow.py
```

*This is a simplified architectural overview. Actual module organization may evolve.*

## Getting Started

### Prerequisites

- Python 3.11+
- uv
- PostgreSQL
- PostgreSQL pgvector extension
- MongoDB
- OpenAI API key

### Installation

Clone the repository:

```bash
git clone https://github.com/rawatrahul14/Retrievix.git
cd Retrievix
```

Install dependencies:

```bash
uv sync
```

### Environment Configuration

Create a `.env` file in the project root and configure the required environment variables.

At minimum, configure:

- OpenAI API key
- PostgreSQL connection URL
- MongoDB connection URL
- MongoDB database name
- Application configuration

Keep credentials out of version control.

### Database Setup

Ensure PostgreSQL is running with the pgvector extension available.

Start your MongoDB instance or configure your MongoDB connection string.

Run the project's database migrations before starting the application.

## Containerization

Retrievix uses Docker to run its PostgreSQL infrastructure with the pgvector extension.

The PostgreSQL database is deployed using the `pgvector/pgvector:pg17` Docker image, providing a consistent and reproducible database environment for vector storage and similarity search.

Example:

```bash
docker run -d \
    --name retrievix-postgres \
    -e POSTGRES_USER = retrievix \
    -e POSTGRES_PASSWORD = your_password \
    -e POSTGRES_DB = retrievix \
    -p 5432:5432 \
    pgvector/pgvector:pg17
```

Docker simplifies database setup and keeps the PostgreSQL environment isolated from the host system.


### Running the Backend

Start the FastAPI application using the configured application entry point.

For a typical development setup:

```bash
uv run uvicorn retrievix.main:app --reload
```

The API will be available at:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

Health check:

```text
http://localhost:8000/health
```

## API Overview

The backend exposes REST endpoints under `/api/v1`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health |
| GET | `/ready` | Application readiness |
| GET | `/api/v1/users` | List users |
| POST | `/api/v1/users` | Create user |
| GET | `/api/v1/users/{user_id}/sessions` | List sessions |
| POST | `/api/v1/users/{user_id}/sessions` | Create session |
| GET | `/api/v1/users/{user_id}/sessions/{session_id}` | Retrieve session |
| GET | `/api/v1/users/{user_id}/sessions/{session_id}/messages` | Retrieve conversation history |
| POST | `/api/v1/users/{user_id}/sessions/{session_id}/messages` | Send a message |

Interactive API documentation is available through FastAPI Swagger UI.

## Frontend

Retrievix has a separate React-based frontend repository.

**[Retrievix UI](https://github.com/YOUR_USERNAME/retrievix-ui)**

The frontend communicates with this backend through the REST API and provides workspace management, session navigation, and conversational interaction.

## Design Principles

Retrievix is built around several engineering principles:

- **Modularity:** Keep retrieval, agent orchestration, memory, and API layers independently organized.
- **Context Awareness:** Treat conversations as evolving contexts rather than isolated queries.
- **Grounded Responses:** Prefer evidence-backed answers over unsupported generation.
- **Persistent State:** Preserve conversation history and agent execution state.
- **Separation of Concerns:** Keep data access, business logic, and agent orchestration distinct.

## Project Status

Retrievix has a functional full-stack implementation with:

- Document ingestion and retrieval.
- Semantic search and neural reranking.
- LangGraph-based agent orchestration.
- Contextual memory and session management.
- Persistent conversation history.
- FastAPI backend integration.
- Separate React frontend.

The current implementation focuses on a functional, modular agentic RAG system. Production deployment and further optimization remain future improvements.