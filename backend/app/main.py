from __future__ import annotations

import asyncio
import json
from typing import AsyncIterator

import httpx
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .db import db_session, engine
from .models import Base
from .schemas import ChatRequest, LlmConfigIn, ParseRequest
from .services.config_service import ConfigService
from .services.task_service import TaskService
from .settings import settings
from .utils.api import fail, ok


Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"] ,
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    embedding = {"ok": False, "msg": ""}
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            r = await client.get(f"{settings.embedding_base_url}/meta")
            r.raise_for_status()
            embedding = {"ok": True, "msg": "ok", "data": r.json()}
    except Exception as e:
        embedding = {"ok": False, "msg": str(e)}
    return ok({"embedding": embedding})


@app.get("/api/configs/llm")
def list_llm_configs():
    with db_session() as db:
        svc = ConfigService(db)
        return ok({"items": svc.list_llm()})


@app.post("/api/configs/llm")
def create_llm_config(payload: LlmConfigIn):
    with db_session() as db:
        svc = ConfigService(db)
        item = svc.create_llm(payload.model_dump())
        return ok({"item": item})


@app.put("/api/configs/llm/{config_id}")
def update_llm_config(config_id: str, payload: LlmConfigIn):
    with db_session() as db:
        svc = ConfigService(db)
        try:
            item = svc.update_llm(config_id, payload.model_dump())
        except ValueError:
            raise HTTPException(status_code=404, detail="not_found")
        return ok({"item": item})


@app.delete("/api/configs/llm/{config_id}")
def delete_llm_config(config_id: str):
    with db_session() as db:
        svc = ConfigService(db)
        svc.delete_llm(config_id)
        return ok({})


@app.post("/api/configs/llm/{config_id}/activate")
def activate_llm_config(config_id: str):
    with db_session() as db:
        svc = ConfigService(db)
        svc.activate_llm(config_id)
        return ok({})


async def _noop_ingest(task_id: str) -> None:
    await asyncio.sleep(0.1)
    with db_session() as db:
        TaskService(db).set_task_state(task_id, status="success", progress=100)


@app.post("/api/parse")
def parse_folder(payload: ParseRequest, bg: BackgroundTasks):
    with db_session() as db:
        task = TaskService(db).create_task(payload.folder_path)
    bg.add_task(_noop_ingest, task.id)
    return ok({"task_id": task.id})


@app.get("/api/tasks")
def list_tasks(limit: int = 50):
    with db_session() as db:
        return ok({"items": TaskService(db).list_tasks(limit=limit)})


@app.get("/api/tasks/{task_id}")
def get_task(task_id: str):
    with db_session() as db:
        task = TaskService(db).get_task(task_id)
        if task is None:
            return fail("not_found", code=404)
        return ok({"task": task})


@app.get("/api/tasks/{task_id}/errors")
def get_task_errors(task_id: str, limit: int = 200):
    with db_session() as db:
        return ok({"items": TaskService(db).list_errors(task_id, limit=limit)})


async def _sse_stream() -> AsyncIterator[bytes]:
    yield b"event: token\ndata: hello\n\n"
    yield b"event: done\ndata: {}\n\n"


@app.post("/api/chat")
async def chat(payload: ChatRequest):
    return StreamingResponse(_sse_stream(), media_type="text/event-stream")

