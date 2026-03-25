# KnowledgeHub AI

> Enterprise Knowledge Base RAG Platform - Intelligent Q&A with Document Retrieval

[中文文档](./README_CN.md)

## Overview

KnowledgeHub AI is an enterprise-grade intelligent knowledge retrieval and Q&A platform based on RAG (Retrieval-Augmented Generation) technology. It transforms scattered enterprise knowledge assets (documents, wikis, code, databases) into an intelligent Q&A system, enabling employees to access information precisely using natural language.

## Features

### Core Features (P0)
- **Document Management** - Support for PDF/Word/Markdown/HTML/TXT uploads
- **Vector Retrieval** - Semantic similarity search with Top-K results
- **Intelligent Q&A** - RAG-based natural language Q&A
- **Knowledge Base Management** - Multi-knowledge base creation with permission isolation
- **Citation Tracing** - Answers include source references and links
- **User Authentication** - SSO single sign-on, RBAC permission control

### Enhanced Features (P1)
- **Knowledge Graph** - Entity relationship extraction and visualization
- **Hybrid Retrieval** - Keyword + semantic + graph fusion search
- **Conversation History** - Multi-turn dialogue context memory
- **Data Source Connectors** - Confluence/Notion/Feishu/Database integration

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Milvus 2.x (Vector Database)
- Redis 7+

### Installation

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"

# Configure environment
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start the development server
uvicorn src.main:app --reload
```

### Docker Deployment

```bash
docker-compose up -d
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Client Layer                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Web App   │  │  Mobile App │  │   API Consumers     │  │
│  │   (React)   │  │  (Flutter)  │  │   (Third-party)     │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       RAG Engine Layer                       │
│  ┌─────────────────────────────────────────────────────────┐│
│  │                      RAG Pipeline                        ││
│  │  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐  ││
│  │  │  Query  │ → │ Retrieve│ → │  Rerank │ → │   LLM   │  ││
│  │  │  Parse  │   │  (Vec)  │   │  Model  │   │Generate │  ││
│  │  └─────────┘   └─────────┘   └─────────┘   └─────────┘  ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                        Data Layer                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  PostgreSQL │  │   Milvus    │  │       Redis         │  │
│  │  - Metadata │  │  - Vectors  │  │  - Cache/Session    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## RAG Pipeline

The core RAG pipeline follows this flow:

1. **Query Parse** - Understand user intent and extract key information
2. **Retrieve** - Semantic search in vector database (Milvus)
3. **Rerank** - Re-order results by relevance
4. **Generate** - LLM generates answer with citations

## API Documentation

Once the server is running, access the API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
knowledgehub-ai/
├── backend/
│   ├── src/
│   │   ├── api/           # API routes
│   │   ├── core/          # Core modules
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   ├── rag/           # RAG engine
│   │   │   ├── embeddings/
│   │   │   ├── retrievers/
│   │   │   ├── rerankers/
│   │   │   └── llms/
│   │   ├── processors/    # Document processors
│   │   └── connectors/    # External connectors
│   ├── config/            # Configuration
│   └── tests/             # Tests
├── deploy/                # Deployment configs
├── docs/                  # Documentation
└── scripts/               # Utility scripts
```

## Success Metrics

| Metric | Target |
|--------|--------|
| Retrieval Accuracy | > 85% |
| Q&A Relevance | > 4.0/5.0 |
| End-to-end Latency | < 3s (P95) |
| System Availability | 99.9% SLA |

## License

MIT License

## Contributing

Contributions are welcome! Please read our contributing guidelines before submitting a pull request.
