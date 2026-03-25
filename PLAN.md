# KnowledgeHub AI - 企业知识库 RAG 平台

## 项目规划文档 v1.0

---

## 1. 项目概述

### 项目名称
**KnowledgeHub AI** - 企业级智能知识库检索与问答平台

### 一句话描述
基于 RAG（检索增强生成）技术，将企业分散的知识资产（文档、Wiki、代码、数据库）转化为智能问答系统，让员工用自然语言即可精准获取所需信息。

### 目标用户
| 用户群体 | 痛点 | 价值主张 |
|---------|------|---------|
| 中大型企业（500+员工） | 知识碎片化、查找效率低 | 一站式知识检索，提升23%工作效率 |
| 技术团队 | 文档分散、版本混乱 | 代码+文档联合检索，上下文关联 |
| 客服/销售团队 | 培训成本高、响应慢 | 智能问答辅助，降低培训成本 |
| 合规/法务部门 | 政策检索困难 | 精准定位条款，合规风险降低 |

### 市场定位
- **定价策略**: 企业版 ¥29,999/年起（按员工数阶梯定价）
- **目标市场**: 中国企业数字化转型刚需市场
- **竞争优势**: 国产化部署、知识图谱增强、多模态支持

---

## 2. 核心功能清单

### P0 - MVP 核心功能（必须有）

| 功能模块 | 功能描述 | 技术要点 |
|---------|---------|---------|
| **文档管理** | 支持 PDF/Word/Markdown/HTML/TXT 多格式上传 | Apache Tika 文档解析 |
| **向量检索** | 语义相似度检索，Top-K 结果返回 | Embedding + 向量数据库 |
| **智能问答** | 基于 RAG 的自然语言问答 | LLM + Context 注入 |
| **知识库管理** | 多知识库创建、权限隔离 | 租户隔离架构 |
| **引用溯源** | 回答附带原文出处和链接 | Citation 生成 |
| **用户认证** | SSO 单点登录、RBAC 权限控制 | LDAP/OIDC 集成 |

### P1 - 增强功能（第二阶段）

| 功能模块 | 功能描述 | 技术要点 |
|---------|---------|---------|
| **知识图谱** | 实体关系抽取、可视化展示 | Neo4j + NER 模型 |
| **混合检索** | 关键词 + 语义 + 图谱融合检索 | RRF 融合算法 |
| **对话历史** | 多轮对话上下文记忆 | Session 管理 |
| **数据源连接** | Confluence/Notion/飞书/数据库直连 | API Connector |
| **API 开放** | RESTful API 供第三方系统调用 | API Gateway |
| **统计分析** | 问答质量评估、热门问题分析 | Elasticsearch 聚合 |

### P2 - 高级功能（第三阶段）

| 功能模块 | 功能描述 | 技术要点 |
|---------|---------|---------|
| **多模态支持** | 图片/视频/音频内容理解 | 多模态 Embedding |
| **Agent 工作流** | 复杂任务自动拆解执行 | LangChain Agent |
| **私有化部署** | 支持完全离线部署 | 本地 LLM + 向量库 |
| **知识推理** | 基于规则的逻辑推理 | 规则引擎 + LLM |
| **多语言支持** | 跨语言检索和问答 | 多语言 Embedding |
| **移动端** | iOS/Android 原生应用 | React Native/Flutter |

---

## 3. 技术架构

### 3.1 系统架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              客户端层 (Client Layer)                         │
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
                          │   (Kong/Nginx)    │
                          │  - 限流熔断        │
                          │  - 认证鉴权        │
                          │  - 日志追踪        │
                          └─────────┬─────────┘
                                    │
┌─────────────────────────────────────────────────────────────────────────────┐
│                              应用服务层 (Service Layer)                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   Auth      │  │  Document   │  │  Search     │  │    Chat             │ │
│  │   Service   │  │  Service    │  │  Service    │  │    Service          │ │
│  │  - SSO/LDAP │  │  - 解析分块  │  │  - 混合检索  │  │  - RAG 问答         │ │
│  │  - RBAC     │  │  - 版本管理  │  │  - 重排序   │  │  - 对话管理         │ │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘ │
│         │                │                │                    │            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │  Connector  │  │  Knowledge  │  │  Analytics  │  │    Notification     │ │
│  │  Service    │  │  Graph Svc  │  │  Service    │  │    Service          │ │
│  │  - 外部集成  │  │  - 实体抽取  │  │  - 使用统计  │  │  - 消息推送         │ │
│  │  - 定时同步  │  │  - 关系构建  │  │  - 质量评估  │  │  - 邮件通知         │ │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘ │
└─────────┼────────────────┼────────────────┼────────────────────┼────────────┘
          │                │                │                    │
          └────────────────┴────────────────┴────────────────────┘
                                    │
┌─────────────────────────────────────────────────────────────────────────────┐
│                              核心引擎层 (Engine Layer)                        │
│                                                                              │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                        RAG Engine Pipeline                             │  │
│  │  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐  │  │
│  │  │  Query  │ → │ Retrieve│ → │  Rerank │ → │ Prompt  │ → │  LLM    │  │  │
│  │  │ Parse   │   │  (Vec)  │   │  Model  │   │ Builder │   │ Generate│  │  │
│  │  └─────────┘   └─────────┘   └─────────┘   └─────────┘   └─────────┘  │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────┐   │
│  │  Embedding Model │  │   Rerank Model   │  │      LLM Providers       │   │
│  │  - BGE-large-zh  │  │  - BGE-reranker  │  │  - OpenAI / Azure        │   │
│  │  - M3E-base      │  │  - CoHERE        │  │  - 文心一言 / 通义千问    │   │
│  │  - Multi-modal   │  │  - Cross-encoder │  │  - 本地 LLM (LLaMA/Qwen) │   │
│  └──────────────────┘  └──────────────────┘  └──────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
┌─────────────────────────────────────────────────────────────────────────────┐
│                              数据存储层 (Data Layer)                          │
│                                                                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │  PostgreSQL │  │  Milvus     │  │   Neo4j     │  │    Redis            │ │
│  │  - 元数据    │  │  - 向量存储  │  │  - 知识图谱  │  │  - 缓存/Session     │ │
│  │  - 用户数据  │  │  - 1536维   │  │  - 实体关系  │  │  - 消息队列         │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────────────┘ │
│                                                                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │ MinIO/OSS   │  │Elasticsearch│  │   Kafka     │  │   ClickHouse        │ │
│  │ - 文件存储   │  │ - 全文检索   │  │ - 事件流    │  │  - 分析报表         │ │
│  │ - 原始文档  │  │ - 日志搜索   │  │ - CDC同步   │  │  - 用户行为         │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 技术栈选择

#### 后端技术栈

| 组件 | 技术选型 | 选型理由 |
|-----|---------|---------|
| **开发语言** | Python 3.11+ | AI 生态丰富，开发效率高 |
| **Web 框架** | FastAPI | 异步高性能，自动 API 文档 |
| **任务队列** | Celery + Redis | 文档处理异步化 |
| **向量数据库** | Milvus 2.x | 开源、高性能、支持标量过滤 |
| **关系数据库** | PostgreSQL 15+ | JSONB 支持，成熟稳定 |
| **图数据库** | Neo4j 5.x | 知识图谱存储，Cypher 查询 |
| **全文检索** | Elasticsearch 8.x | BM25 检索，日志分析 |
| **缓存** | Redis 7.x | Session、热点数据缓存 |
| **消息队列** | Kafka | 高吞吐，事件溯源 |
| **对象存储** | MinIO / 阿里云 OSS | 文档存储，S3 兼容 |

#### AI/ML 技术栈

| 组件 | 技术选型 | 选型理由 |
|-----|---------|---------|
| **Embedding** | BGE-large-zh / M3E | 中文效果最佳，开源免费 |
| **Rerank** | BGE-reranker-v2-m3 | 多语言支持，排序精度高 |
| **LLM** | 可插拔架构 | 支持多厂商切换 |
| → OpenAI | GPT-4o / GPT-4-turbo | 综合能力最强 |
| → 国产云 | 文心一言 / 通义千问 | 合规、数据不出境 |
| → 本地部署 | Qwen2.5-72B / LLaMA3 | 私有化场景 |
| **LLM 框架** | LangChain / LlamaIndex | Agent 编排，工具调用 |
| **文档解析** | Apache Tika / Unstructured | 多格式支持 |

#### 前端技术栈

| 组件 | 技术选型 | 选型理由 |
|-----|---------|---------|
| **框架** | React 18 + TypeScript | 生态成熟，类型安全 |
| **UI 组件** | Ant Design 5.x | 企业级组件库 |
| **状态管理** | Zustand | 轻量、简单 |
| **构建工具** | Vite | 开发体验好，构建快 |
| **图表** | ECharts / AntV G6 | 知识图谱可视化 |

#### 基础设施

| 组件 | 技术选型 | 选型理由 |
|-----|---------|---------|
| **容器化** | Docker + Kubernetes | 标准化部署，弹性伸缩 |
| **CI/CD** | GitLab CI / GitHub Actions | 自动化测试部署 |
| **监控** | Prometheus + Grafana | 指标监控告警 |
| **日志** | ELK Stack | 集中式日志管理 |
| **链路追踪** | Jaeger / SkyWalking | 分布式追踪 |

### 3.3 目录结构

```
knowledgehub-ai/
├── README.md
├── PLAN.md                          # 本规划文档
├── docker-compose.yml               # 本地开发环境
├── Makefile                         # 常用命令
│
├── backend/                         # 后端服务
│   ├── pyproject.toml               # Poetry 依赖管理
│   ├── alembic.ini                  # 数据库迁移配置
│   ├── alembic/                     # 数据库迁移脚本
│   │   └── versions/
│   ├── config/                      # 配置文件
│   │   ├── __init__.py
│   │   ├── settings.py              # Pydantic Settings
│   │   └── logging.py
│   ├── src/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI 入口
│   │   ├── api/                     # API 路由层
│   │   │   ├── __init__.py
│   │   │   ├── deps.py              # 依赖注入
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── auth.py          # 认证相关
│   │   │   │   ├── documents.py     # 文档管理
│   │   │   │   ├── knowledge_bases.py
│   │   │   │   ├── chat.py          # 问答接口
│   │   │   │   ├── search.py        # 检索接口
│   │   │   │   ├── connectors.py    # 外部连接器
│   │   │   │   └── analytics.py     # 统计分析
│   │   ├── core/                    # 核心模块
│   │   │   ├── __init__.py
│   │   │   ├── security.py          # JWT、密码哈希
│   │   │   ├── exceptions.py        # 自定义异常
│   │   │   └── middleware.py        # 中间件
│   │   ├── models/                  # 数据模型 (SQLAlchemy)
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── knowledge_base.py
│   │   │   ├── document.py
│   │   │   ├── chunk.py
│   │   │   ├── chat.py
│   │   │   └── tenant.py
│   │   ├── schemas/                 # Pydantic 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── document.py
│   │   │   ├── chat.py
│   │   │   └── common.py
│   │   ├── services/                # 业务逻辑层
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── document_service.py
│   │   │   ├── kb_service.py
│   │   │   └── chat_service.py
│   │   ├── rag/                     # RAG 核心引擎
│   │   │   ├── __init__.py
│   │   │   ├── embeddings/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py
│   │   │   │   ├── bge.py
│   │   │   │   └── openai.py
│   │   │   ├── vectorstores/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py
│   │   │   │   └── milvus.py
│   │   │   ├── retrievers/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py
│   │   │   │   ├── vector_retriever.py
│   │   │   │   ├── hybrid_retriever.py
│   │   │   │   └── graph_retriever.py
│   │   │   ├── rerankers/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py
│   │   │   │   └── bge_reranker.py
│   │   │   ├── llms/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py
│   │   │   │   ├── openai.py
│   │   │   │   ├── qwen.py
│   │   │   │   └── local.py
│   │   │   ├── prompts/
│   │   │   │   ├── __init__.py
│   │   │   │   └── templates.py
│   │   │   └── pipeline.py          # RAG Pipeline
│   │   ├── processors/              # 文档处理器
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── pdf.py
│   │   │   ├── docx.py
│   │   │   ├── markdown.py
│   │   │   ├── html.py
│   │   │   └── chunker.py           # 文本分块策略
│   │   ├── connectors/              # 外部数据源连接器
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── confluence.py
│   │   │   ├── notion.py
│   │   │   ├── feishu.py
│   │   │   ├── database.py
│   │   │   └── git.py
│   │   ├── graph/                   # 知识图谱
│   │   │   ├── __init__.py
│   │   │   ├── neo4j_client.py
│   │   │   ├── entity_extractor.py
│   │   │   ├── relation_builder.py
│   │   │   └── visualizer.py
│   │   └── workers/                 # Celery 任务
│   │       ├── __init__.py
│   │       ├── document_tasks.py
│   │       ├── embedding_tasks.py
│   │       └── sync_tasks.py
│   └── tests/                       # 测试
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_api/
│       ├── test_services/
│       └── test_rag/
│
├── frontend/                        # 前端应用
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── api/                     # API 客户端
│   │   │   ├── client.ts
│   │   │   ├── auth.ts
│   │   │   ├── documents.ts
│   │   │   └── chat.ts
│   │   ├── components/              # 通用组件
│   │   │   ├── Layout/
│   │   │   ├── Chat/
│   │   │   ├── Document/
│   │   │   └── Graph/
│   │   ├── pages/                   # 页面
│   │   │   ├── Login.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── KnowledgeBases.tsx
│   │   │   ├── Documents.tsx
│   │   │   ├── Chat.tsx
│   │   │   ├── Settings.tsx
│   │   │   └── Analytics.tsx
│   │   ├── stores/                  # Zustand 状态
│   │   │   ├── authStore.ts
│   │   │   ├── chatStore.ts
│   │   │   └── kbStore.ts
│   │   ├── hooks/                   # 自定义 Hooks
│   │   ├── utils/                   # 工具函数
│   │   └── styles/                  # 全局样式
│   └── public/
│
├── deploy/                          # 部署配置
│   ├── docker/
│   │   ├── Dockerfile.backend
│   │   ├── Dockerfile.frontend
│   │   └── Dockerfile.worker
│   ├── k8s/
│   │   ├── namespace.yaml
│   │   ├── configmap.yaml
│   │   ├── secrets.yaml
│   │   ├── backend-deployment.yaml
│   │   ├── frontend-deployment.yaml
│   │   ├── milvus-deployment.yaml
│   │   └── neo4j-deployment.yaml
│   └── terraform/                   # IaC
│       └── aws/
│
├── docs/                            # 文档
│   ├── architecture.md
│   ├── api.md
│   ├── deployment.md
│   └── development.md
│
└── scripts/                         # 脚本工具
    ├── init_db.py
    ├── seed_data.py
    └── benchmark.py
```

---

## 4. API 设计

### 4.1 核心 API 端点

#### 认证模块 `/api/v1/auth`

| 方法 | 端点 | 描述 |
|-----|------|------|
| POST | `/login` | 用户登录，返回 JWT |
| POST | `/logout` | 用户登出 |
| POST | `/refresh` | 刷新 Token |
| GET | `/me` | 获取当前用户信息 |
| GET | `/sso/{provider}` | SSO 登录跳转 |
| GET | `/sso/{provider}/callback` | SSO 回调 |

#### 知识库管理 `/api/v1/knowledge-bases`

| 方法 | 端点 | 描述 |
|-----|------|------|
| GET | `/` | 获取知识库列表 |
| POST | `/` | 创建知识库 |
| GET | `/{kb_id}` | 获取知识库详情 |
| PUT | `/{kb_id}` | 更新知识库 |
| DELETE | `/{kb_id}` | 删除知识库 |
| GET | `/{kb_id}/stats` | 获取知识库统计 |

#### 文档管理 `/api/v1/knowledge-bases/{kb_id}/documents`

| 方法 | 端点 | 描述 |
|-----|------|------|
| GET | `/` | 获取文档列表 |
| POST | `/upload` | 上传文档 |
| POST | `/import` | 从外部源导入 |
| GET | `/{doc_id}` | 获取文档详情 |
| PUT | `/{doc_id}` | 更新文档元信息 |
| DELETE | `/{doc_id}` | 删除文档 |
| GET | `/{doc_id}/chunks` | 获取文档分块 |
| POST | `/{doc_id}/reindex` | 重新索引文档 |

#### 检索 `/api/v1/search`

| 方法 | 端点 | 描述 |
|-----|------|------|
| POST | `/` | 语义检索 |
| POST | `/hybrid` | 混合检索（向量+关键词） |
| POST | `/graph` | 图谱检索 |

#### 问答 `/api/v1/chat`

| 方法 | 端点 | 描述 |
|-----|------|------|
| POST | `/sessions` | 创建对话会话 |
| GET | `/sessions` | 获取会话列表 |
| GET | `/sessions/{session_id}` | 获取会话历史 |
| DELETE | `/sessions/{session_id}` | 删除会话 |
| POST | `/completions` | 单次问答（无状态） |
| POST | `/sessions/{session_id}/messages` | 发送消息（多轮对话） |
| POST | `/stream` | 流式问答（SSE） |

#### 连接器 `/api/v1/connectors`

| 方法 | 端点 | 描述 |
|-----|------|------|
| GET | `/` | 获取连接器列表 |
| POST | `/` | 创建连接器 |
| GET | `/{connector_id}` | 获取连接器详情 |
| PUT | `/{connector_id}` | 更新连接器 |
| DELETE | `/{connector_id}` | 删除连接器 |
| POST | `/{connector_id}/sync` | 触发同步 |
| GET | `/{connector_id}/status` | 获取同步状态 |

#### 统计分析 `/api/v1/analytics`

| 方法 | 端点 | 描述 |
|-----|------|------|
| GET | `/overview` | 总览数据 |
| GET | `/queries` | 查询统计 |
| GET | `/documents` | 文档统计 |
| GET | `/users` | 用户活跃度 |

### 4.2 数据模型

#### User（用户）

```python
class User(BaseModel):
    id: UUID
    email: str
    username: str
    full_name: Optional[str]
    role: Literal["admin", "editor", "viewer"]
    tenant_id: UUID
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
```

#### KnowledgeBase（知识库）

```python
class KnowledgeBase(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    embedding_model: str = "bge-large-zh"
    chunk_size: int = 512
    chunk_overlap: int = 50
    tenant_id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    document_count: int = 0
    total_chunks: int = 0
```

#### Document（文档）

```python
class Document(BaseModel):
    id: UUID
    kb_id: UUID
    filename: str
    file_type: str  # pdf, docx, md, html, txt
    file_size: int
    storage_path: str
    status: Literal["pending", "processing", "indexed", "failed"]
    metadata: dict = {}
    created_at: datetime
    updated_at: datetime
    chunk_count: int = 0
```

#### Chunk（文档分块）

```python
class Chunk(BaseModel):
    id: UUID
    doc_id: UUID
    kb_id: UUID
    content: str
    embedding: Optional[List[float]]  # 1536维向量
    metadata: dict = {}
    page_number: Optional[int]
    position: int  # 在文档中的位置
    created_at: datetime
```

#### ChatMessage（对话消息）

```python
class ChatMessage(BaseModel):
    id: UUID
    session_id: UUID
    role: Literal["user", "assistant", "system"]
    content: str
    citations: List[Citation] = []
    created_at: datetime

class Citation(BaseModel):
    chunk_id: UUID
    doc_id: UUID
    doc_name: str
    content: str  # 引用的原文片段
    score: float  # 相似度分数
    page_number: Optional[int]
```

#### SearchRequest（检索请求）

```python
class SearchRequest(BaseModel):
    query: str
    kb_ids: List[UUID]
    top_k: int = 10
    rerank: bool = True
    filters: Optional[dict] = None  # 元数据过滤
    hybrid_alpha: float = 0.5  # 向量检索权重

class SearchResult(BaseModel):
    chunks: List[ChunkResult]
    total: int
    latency_ms: float

class ChunkResult(BaseModel):
    chunk_id: UUID
    doc_id: UUID
    doc_name: str
    content: str
    score: float
    metadata: dict
```

#### ChatRequest（问答请求）

```python
class ChatRequest(BaseModel):
    query: str
    kb_ids: List[UUID]
    session_id: Optional[UUID]  # 多轮对话时传入
    top_k: int = 5
    temperature: float = 0.7
    max_tokens: int = 2048
    stream: bool = False
    citation: bool = True

class ChatResponse(BaseModel):
    answer: str
    citations: List[Citation]
    session_id: UUID
    model: str
    usage: TokenUsage
    latency_ms: float
```

---

## 5. 开发计划

### Phase 1: MVP 核心功能（8 周）

| 周次 | 交付物 | 详细任务 |
|-----|--------|---------|
| W1-2 | **基础架构** | - 项目脚手架搭建<br>- Docker Compose 开发环境<br>- PostgreSQL + Milvus + Redis 部署<br>- 用户认证模块（JWT） |
| W3-4 | **文档处理** | - 文档上传 API<br>- PDF/Word/MD 解析器<br>- 文本分块策略<br>- Celery 异步处理 |
| W5-6 | **向量检索** | - Embedding 服务集成<br>- Milvus 向量存储<br>- 语义检索 API<br>- 元数据过滤 |
| W7-8 | **RAG 问答** | - LLM Provider 抽象层<br>- Prompt 模板系统<br>- 问答 API<br>- 引用溯源<br>- 前端 MVP |

**里程碑**: MVP 可演示，支持单知识库文档问答

### Phase 2: 功能增强（6 周）

| 周次 | 交付物 | 详细任务 |
|-----|--------|---------|
| W9-10 | **多知识库 & 权限** | - 多租户架构<br>- RBAC 权限控制<br>- SSO 集成（LDAP/OIDC） |
| W11-12 | **混合检索** | - Elasticsearch 全文检索<br>- RRF 融合算法<br>- Rerank 模型集成 |
| W13-14 | **外部连接器** | - Confluence 连接器<br>- Notion 连接器<br>- 定时同步任务 |

**里程碑**: 企业级功能完备，支持多数据源接入

### Phase 3: 高级功能（6 周）

| 周次 | 交付物 | 详细任务 |
|-----|--------|---------|
| W15-16 | **知识图谱** | - Neo4j 集成<br>- 实体识别（NER）<br>- 关系抽取<br>- 图谱可视化 |
| W17-18 | **Agent & API** | - LangChain Agent<br>- 工具调用<br>- 开放 API<br>- Webhook |
| W19-20 | **私有化部署** | - 本地 LLM 集成<br>- 离线部署包<br>- K8s 生产部署<br>- 监控告警 |

**里程碑**: 产品完整度达到 GA 标准

### Phase 4: 优化 & 运营（持续）

| 阶段 | 交付物 | 详细任务 |
|-----|--------|---------|
| 性能优化 | - 查询延迟 < 500ms<br>- 支持 10K+ 并发 | 缓存策略、索引优化、异步处理 |
| 功能扩展 | - 多模态支持<br>- 移动端 App | 图片/视频理解、React Native |
| 运营支持 | - 用户文档<br>- API SDK | SDK (Python/Java/JS)、开发者文档 |

---

## 6. 成功指标

### 6.1 产品指标

| 指标 | 目标值 | 衡量方式 |
|-----|-------|---------|
| **检索准确率** | > 85% | 人工标注测试集评测 |
| **问答相关性** | > 4.0/5.0 | 用户反馈评分 |
| **端到端延迟** | < 3s (P95) | 监控系统统计 |
| **首字节延迟** | < 500ms | 流式响应 TTFB |

### 6.2 业务指标

| 指标 | 目标值 | 衡量方式 |
|-----|-------|---------|
| **客户获取** | 10 家付费客户（6 个月） | 销售统计 |
| **客户留存** | > 90% 年留存率 | 订阅续费率 |
| **NPS 得分** | > 50 | 用户调研 |
| **ARPU** | > ¥50,000/年 | 客单价统计 |

### 6.3 技术指标

| 指标 | 目标值 | 衡量方式 |
|-----|-------|---------|
| **系统可用性** | 99.9% SLA | 监控系统 |
| **文档处理吞吐** | 1000 文档/小时 | 压力测试 |
| **并发用户** | 500+ 在线用户 | 负载测试 |
| **API 响应成功率** | > 99.5% | 日志分析 |

### 6.4 验收标准

#### MVP 验收清单

- [ ] 用户可通过 SSO 登录系统
- [ ] 用户可创建/删除知识库
- [ ] 系统支持 PDF/Word/Markdown 文档上传
- [ ] 文档上传后自动解析、分块、向量化
- [ ] 用户可通过自然语言检索文档
- [ ] 系统返回 Top-10 相关结果
- [ ] 问答结果包含原文引用
- [ ] 检索延迟 < 1s
- [ ] 问答延迟 < 5s

#### GA 验收清单

- [ ] 支持多租户数据隔离
- [ ] RBAC 权限控制完备
- [ ] 混合检索准确率 > 85%
- [ ] 支持 Confluence/Notion 数据同步
- [ ] 知识图谱可视化可用
- [ ] 开放 API 文档完整
- [ ] 支持 K8s 生产部署
- [ ] 监控告警配置完备
- [ ] 用户文档齐全

---

## 附录

### A. 技术风险与缓解措施

| 风险 | 影响 | 缓解措施 |
|-----|------|---------|
| LLM 输出不可控 | 问答质量不稳定 | Prompt 工程、输出校验、人工审核 |
| 向量检索精度 | 检索结果不相关 | 多路召回、Rerank、混合检索 |
| 大文档处理慢 | 用户体验差 | 异步处理、进度反馈、增量索引 |
| 私有化部署复杂 | 交付周期长 | 容器化、Helm Charts、部署脚本 |

### B. 参考资源

- [RAG 最佳实践](https://www.pinecone.io/learn/retrieval-augmented-generation/)
- [Milvus 官方文档](https://milvus.io/docs)
- [LangChain 文档](https://python.langchain.com/docs)
- [BGE Embedding](https://huggingface.co/BAAI/bge-large-zh)
- [FastAPI 最佳实践](https://fastapi.tiangolo.com/tutorial/)

### C. 版本历史

| 版本 | 日期 | 变更内容 |
|-----|------|---------|
| v1.0 | 2026-03-25 | 初始版本 |

---

*本文档由 Claude Code 生成，用于 KnowledgeHub AI 项目规划。*
