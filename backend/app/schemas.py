from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ApiResponse(BaseModel):
    code: int = 200
    data: Any = Field(default_factory=dict)
    msg: str = ""


class LlmConfigIn(BaseModel):
    name: str
    base_url: str
    model: str
    api_key: str
    temperature: float = 0.7


class LlmConfigOut(BaseModel):
    id: str
    name: str
    base_url: str
    model: str
    api_key_masked: str
    temperature: float
    is_active: bool
    created_at: str
    updated_at: str


class ParseRequest(BaseModel):
    folder_path: str


Stage = Literal["scan", "parse", "split", "embed", "upsert"]
TaskStatus = Literal["queued", "running", "success", "failed", "canceled"]


class IngestTaskOut(BaseModel):
    id: str
    folder_path: str
    status: TaskStatus
    stage: Stage | None
    progress: int
    totals: dict
    error_count: int
    created_at: str
    updated_at: str


class IngestErrorOut(BaseModel):
    id: str
    task_id: str
    file_path: str
    error_message: str
    created_at: str


class ChatRequest(BaseModel):
    session_id: str | None = None
    message: str
    enable_web_search: bool = False
    top_k: int = 5

