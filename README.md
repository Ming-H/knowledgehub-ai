# KnowledgeHub AI

**Enterprise Knowledge Base RAG Platform**

## Overview

KnowledgeHub AI is an enterprise-grade intelligent knowledge retrieval and Q&A platform based on RAG (Retrieval-Augmented Generation) technology. It transforms scattered enterprise knowledge assets (documents, wikis, code, databases) into an intelligent Q&A system, enabling employees to access information precisely using natural language.

## Features

### Core Features (P0)
- **Document Management**: Support for PDF/Word/Markdown/HTML/TXT uploads
- **Vector Retrieval**: Semantic similarity search with Top-K results
- **Intelligent Q&A**: RAG-based natural language Q&A
- **Knowledge Base Management**: Multi-knowledge base creation with permission isolation
- **Citation Tracing**: Answers include source references and links
- **User Authentication**: SSO single sign-on, RBAC permission control

### Enhanced Features (P1)
- **Knowledge Graph**: Entity relationship extraction and visualization
- **Hybrid Retrieval**: Keyword + semantic + graph fusion search
- **Conversation History**: Multi-turn dialogue context memory
- **Data Source Connectors**: Confluence/Notion/Feishu/Database integration
- **Open API**: RESTful API for third-party integration
- **Analytics**: Q&A quality assessment and popular question analysis

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Client Layer                                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   Web App   │  │  Mobile App │  │  Desktop    │  │   API Consumers     │ │
│  │  (React)    │  │  (Flutter)  │  │  (Electron) │  │   (Third-party)     │ │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘ │
└─────────┼────────────────┼────────────────┼────────────────────┼────────────┘
          │                │                │                    │
          └────────────────┴────────────────┴────────────────────┘
                                    │
                          ┌─────────▼─────────┐
                          │   API Gateway     │
                          └─────────┬─────────┘
                                    │
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Service Layer                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   Auth      │  │  Document   │  │  Search     │  │    Chat             │ │
│  │   Service   │  │  Service    │  │  Service    │  │    Service          │ │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘ │
└─────────┼────────────────┼────────────────┼────────────────────┼────────────┘
          │                │                │                    │
┌─────────────────────────────────────────────────────────────────────────────┐
│                              RAG Engine Layer                                │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                        RAG Pipeline                                    │  │
│  │  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐  │  │
│  │  │  Query  │ → │ Retrieve│ → │  Rerank │ → │ Prompt  │ → │  LLM    │  │  │
│  │  │ Parse   │   │  (Vec)  │   │  Model  │   │ Builder │   │ Generate│  │  │
│  │  └─────────┘   └─────────┘   └─────────┘   └─────────┘   └─────────┘  │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Data Layer                                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │  PostgreSQL │  │  Milvus     │  │   Neo4j     │  │    Redis            │ │
│  │  - Metadata │  │  - Vectors  │  │  - Graph    │  │  - Cache/Session    │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Tech Stack

### Backend
- **Language**: Python 3.11+
- **Framework**: FastAPI
- **Task Queue**: Celery + Redis
- **Vector DB**: Milvus 2.x
- **Relational DB**: PostgreSQL 15+
- **Graph DB**: Neo4j 5.x
- **Search Engine**: Elasticsearch 8.x
- **Cache**: Redis 7.x

### AI/ML
- **Embedding**: BGE-large-zh / M3E
- **Rerank**: BGE-reranker-v2-m3
- **LLM**: OpenAI / Qwen / Local LLM

### Frontend
- **Framework**: React 18 + TypeScript
- **UI Library**: Ant Design 5.x
- **State Management**: Zustand
- **Build Tool**: Vite

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 15+
- Redis 7+

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd knowledgehub-ai

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate
pip install -e ".[dev]"

# Copy and configure environment
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start the development server
uvicorn src.main:app --reload

# Frontend setup (in another terminal)
cd ../frontend
npm install
npm run dev
```

### Docker Deployment

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

## API Documentation

Once the server is running, access the API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
knowledgehub-ai/
├── backend/                 # Backend service
│   ├── src/                 # Source code
│   │   ├── api/             # API routes
│   │   ├── core/            # Core modules
│   │   ├── models/          # Database models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # Business logic
│   │   ├── rag/             # RAG engine
│   │   ├── processors/      # Document processors
│   │   ├── connectors/      # External connectors
│   │   ├── graph/           # Knowledge graph
│   │   └── workers/         # Celery tasks
│   ├── config/              # Configuration
│   ├── tests/               # Tests
│   └── alembic/             # Database migrations
├── frontend/                # Frontend application
├── deploy/                  # Deployment configs
├── docs/                    # Documentation
└── scripts/                 # Utility scripts
```

## Development Roadmap

### Phase 1: MVP (8 weeks)
- Basic architecture
- Document processing
- Vector retrieval
- RAG Q&A

### Phase 2: Enhancement (6 weeks)
- Multi-knowledge base & permissions
- Hybrid retrieval
- External connectors

### Phase 3: Advanced Features (6 weeks)
- Knowledge graph
- Agent & API
- Private deployment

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
