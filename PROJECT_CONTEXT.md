# 📁 RAG-System-Context.md

## 1. 项目概述 (Project Overview)
* **名称**: Local-Folder-RAG
* **核心功能**: 支持本地多格式文件（Doc, Excel, TXT, MD）的递归解析、向量化存储、以及基于大模型的检索增强生成（RAG）对话。
* **特色**: 
    * 支持物理文件夹选择与解析。
    * 多模型热切换（OpenAI 协议兼容）。
    * 内置本地 Embedding 微服务。
    * 支持联网搜索补全。

## 2. 技术栈 (Tech Stack)
* **Frontend**: React + Vite + Ant Design
* **Backend**: Python FastAPI + LangChain
* **Database**: 
    * **Vector DB**: Milvus (Standalone)
    * **Relational DB**: SQLite (管理模型配置与任务状态)
* **Embedding**: Local Sentence-Transformers Service (HTTP)
* **LLM Integration**: 兼容 OpenAI 格式的 API（火山方舟、硅基流动、月之暗面等）

## 3. 核心业务逻辑 (Core Logic)
1.  **ETL 流程**: 前端传路径 -> 后端 `DirectoryLoader` 递归扫描 -> `RecursiveCharacterTextSplitter` 切片 -> 调用本地 Embedding 服务 -> 存入 Milvus。
2.  **RAG 流程**: 用户提问 -> 检索 Milvus 相似块 -> (可选) 联网搜索 -> 注入 Prompt -> LLM 流式回答。
3.  **配置管理**: 通过数据库 `llm_configs` 表的 `is_active` 字段动态初始化 LangChain 的 `ChatOpenAI` 实例。

## 4. 任务指南 (Implementation Roadmap)

### Phase 1: Infrastructure
- [ ] 编写 `docker-compose.yml` 启动 Milvus 和 Attu。
- [ ] 编写基于 FastAPI 的 Embedding 服务，加载 `bge-small-zh-v1.5` 模型。

### Phase 2: Backend Development
- [ ] 设计数据库表结构（SQLAlchemy）。
- [ ] 实现文件解析接口 `/api/parse`，需支持异步后台任务 (`BackgroundTasks`)。
- [ ] 实现 RAG 检索与对话接口 `/api/chat`，支持 SSE 流式输出。

### Phase 3: Frontend Development
- [ ] 使用 Vite 搭建 React + Antd 基础骨架。
- [ ] 实现文件夹选择逻辑与解析进度实时展示。
- [ ] 开发类似 DeepSeek 的对话界面。

## 5. 关键规范 (Coding Standards)
* **语言**: 后端代码注释、文档使用中文，变量命名使用英文。
* **响应格式**: 统一使用 `{"code": 200, "data": {}, "msg": ""}`。
* **错误处理**: 所有文件读取操作需包含 `try-except` 块，防止因单个文件损坏导致整个目录解析失败。
* **LLM 兼容性**: 封装一个 `get_llm_client()` 工具函数，根据数据库配置返回实例。

