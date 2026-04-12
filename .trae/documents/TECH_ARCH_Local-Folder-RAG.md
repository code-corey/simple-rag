## 1.Architecture design

```mermaid
graph TD
  A["用户浏览器"] --> B["React 前端（Vite + Ant Design）"]
  B --> C["FastAPI 后端（LangChain）"]
  C --> D["SQLite（配置与任务状态）"]
  C --> E["Milvus 向量库（Standalone）"]
  C --> F["本地 Embedding 微服务（HTTP）"]
  C --> G["LLM API（OpenAI 协议兼容）"]
  C --> H["联网搜索 Provider（可选）"]

  subgraph "Frontend Layer"
    B
  end

  subgraph "Backend Layer"
    C
  end

  subgraph "Data Layer"
    D
    E
  end

  subgraph "Local Services"
    F
  end

  subgraph "External Services"
    G
    H
  end
```

## 2.Technology Description

* Frontend: React\@18 + vite + Ant Design

* Backend: Python FastAPI + LangChain

* Database: Milvus（Vector DB）+ SQLite（配置/任务/会话元数据）

* Embedding: Sentence-Transformers 本地服务（HTTP，示例模型：bge-small-zh-v1.5）

## 3.Route definitions

| Route     | Purpose                                      |
| --------- | -------------------------------------------- |
| /         | 工作台：文件夹入库、任务进度、错误摘要、运行状态与启动向导入口              |
| /chat     | RAG 对话：会话与流式回答、引用片段、可选联网开关                   |
| /settings | 模型与系统配置：LLM 配置管理、激活切换、Embedding/Milvus 连通性测试 |

## 4.API definitions (If it includes backend services)

### 4.1 TypeScript shared types（前后端通用数据结构）

```ts
export type ApiResponse<T> = { code: number; data: T; msg: string };

export type LlmConfig = {
  id: string;
  name: string;
  base_url: string;
  model: string;
  api_key_masked?: string; // 返回时脱敏
  temperature: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type IngestTask = {
  id: string;
  folder_path: string;
  status: 'queued' | 'running' | 'success' | 'failed' | 'canceled';
  stage?: 'scan' | 'parse' | 'split' | 'embed' | 'upsert';
  progress: number; // 0-100
  totals?: { files: number; chunks: number };
  error_count: number;
  created_at: string;
  updated_at: string;
};

export type ChatRequest = {
  session_id?: string;
  message: string;
  enable_web_search: boolean;
  top_k: number;
};

export type ChatChunkCitation = {
  source_path: string;
  chunk_id: string;
  preview: string;
  score: number;
};
```

### 4.2 Core API

#### 解析入库

`POST /api/parse`

Request:

| Param Name   | Param Type | isRequired | Description |
| ------------ | ---------- | ---------- | ----------- |
| folder\_path | string     | true       | 本地文件夹路径     |

Response（启动任务）:

| Param Name | Param Type | Description |
| ---------- | ---------- | ----------- |
| task\_id   | string     | 入库任务 ID     |

#### 查询任务状态

`GET /api/tasks/{task_id}`

Response: `ApiResponse<IngestTask>`

#### RAG 对话（SSE 流式）

`POST /api/chat`

Request: `ChatRequest`

Response: `text/event-stream`（逐 token 输出）；结束时附带 citations 元数据（或单独事件类型）。

#### LLM 配置管理

* `GET /api/configs/llm`

* `POST /api/configs/llm`

* `PUT /api/configs/llm/{id}`

* `DELETE /api/configs/llm/{id}`

* `POST /api/configs/llm/{id}/activate`（将该配置置为 is\_active=true，其它置为 false）

#### 依赖健康检查

`GET /api/health`

Response（示例字段）:

* milvus: up/down

* embedding: up/down

* llm: ok/invalid\_credentials

## 5.Server architecture diagram (If it includes backend services)

```mermaid
graph TD
  A["前端（React）"] --> B["API Router（FastAPI）"]
  B --> C["Service：IngestService"]
  B --> D["Service：ChatRagService"]
  B --> E["Service：ConfigService"]
  C --> F["Repository：SQLite"]
  C --> G["Repository：Milvus"]
  C --> H["Client：Embedding HTTP"]
  D --> G
  D --> I["Client：LLM（OpenAI 协议）"]
  D --> J["Client：WebSearch（可选）"]
  E --> F

  subgraph "Server"
    B
    C
    D
    E
    F
    G
  end
```

## 6.Data model(if applicable)

### 6.1 Data model definition

```mermaid
erDiagram
  LLM_CONFIGS ||--o{ CHAT_SESSIONS : "active_model_used_by"
  CHAT_SESSIONS ||--o{ CHAT_MESSAGES : "contains"
  INGEST_TASKS ||--o{ INGEST_ERRORS : "has"
  INGEST_TASKS ||--o{ FILE_INDEX : "produces"

  LLM_CONFIGS {
    string id
    string name
    string base_url
    string model
    string api_key_encrypted
    float temperature
    boolean is_active
    datetime created_at
    datetime updated_at
  }

  INGEST_TASKS {
    string id
    string folder_path
    string status
    string stage
    int progress
    int error_count
    datetime created_at
    datetime updated_at
  }

  INGEST_ERRORS {
    string id
    string task_id
    string file_path
    string error_message
    datetime created_at
  }

  FILE_INDEX {
    string id
    string task_id
    string file_path
    string file_type
    int chunk_count
    datetime updated_at
  }

  CHAT_SESSIONS {
    string id
    string title
    string llm_config_id
    datetime created_at
    datetime updated_at
  }

  CHAT_MESSAGES {
    string id
    string session_id
    string role
    string content
    string citations_json
    datetime created_at
  }
```

### 6.2 Data Definition Language

> 说明：本方案避免使用物理外键约束，改用逻辑外键字段（如 task\_id/session\_id）。

LLM 配置表（llm\_configs）

```sql
CREATE TABLE llm_configs (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  base_url TEXT NOT NULL,
  model TEXT NOT NULL,
  api_key_encrypted TEXT NOT NULL,
  temperature REAL NOT NULL DEFAULT 0.7,
  is_active INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX idx_llm_configs_is_active ON llm_configs(is_active);
```

入库任务表（ingest\_tasks）

```sql
CREATE TABLE ingest_tasks (
  id TEXT PRIMARY KEY,
  folder_path TEXT NOT NULL,
  status TEXT NOT NULL,
  stage TEXT,
  progress INTEGER NOT NULL DEFAULT 0,
  error_count INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX idx_ingest_tasks_created_at ON ingest_tasks(created_at);
```

入库错误表（ingest\_errors）

```sql
CREATE TABLE ingest_errors (
  id TEXT PRIMARY KEY,
  task_id TEXT NOT NULL,
  file_path TEXT NOT NULL,
  error_message TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE INDEX idx_ingest_errors_task_id ON ingest_errors(task_id);
```

文件索引表（file\_index）

```sql
CREATE TABLE file_index (
  id TEXT PRIMARY KEY,
  task_id TEXT NOT NULL,
  file_path TEXT NOT NULL,
  file_type TEXT NOT NULL,
  chunk_count INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);

CREATE INDEX idx_file_index_task_id ON file_index(task_id);
CREATE INDEX idx_file_index_file_path ON file_index(file_path);
```

对话会话与消息（chat\_sessions, chat\_messages）

```sql
CREATE TABLE chat_sessions (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  llm_config_id TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE chat_messages (
  id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL,
  role TEXT NOT NULL,
  content TEXT NOT NULL,
  citations_json TEXT,
  created_at TEXT NOT NULL
);

CREATE INDEX idx_chat_messages_session_id ON chat_messages(session_id);
CREATE INDEX idx_chat_messages_created_at ON chat_messages(created_at);
```

Milvus Collection（示例：rag
