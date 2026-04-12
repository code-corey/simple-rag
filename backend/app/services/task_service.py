from __future__ import annotations

import datetime as dt
import json
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import IngestErrorModel, IngestTaskModel


def _now() -> str:
    return dt.datetime.utcnow().replace(tzinfo=dt.timezone.utc).isoformat()


class TaskService:
    def __init__(self, db: Session):
        self.db = db

    def create_task(self, folder_path: str) -> IngestTaskModel:
        now = _now()
        task = IngestTaskModel(
            id=str(uuid.uuid4()),
            folder_path=folder_path,
            status="queued",
            stage=None,
            progress=0,
            totals_json=json.dumps({"files": 0, "chunks": 0}, ensure_ascii=False),
            error_count=0,
            created_at=now,
            updated_at=now,
        )
        self.db.add(task)
        self.db.commit()
        return task

    def set_task_state(self, task_id: str, *, status: str | None = None, stage: str | None = None, progress: int | None = None, totals: dict | None = None, error_count: int | None = None) -> None:
        task = self.db.get(IngestTaskModel, task_id)
        if task is None:
            return
        if status is not None:
            task.status = status
        if stage is not None:
            task.stage = stage
        if progress is not None:
            task.progress = int(progress)
        if totals is not None:
            task.totals_json = json.dumps(totals, ensure_ascii=False)
        if error_count is not None:
            task.error_count = int(error_count)
        task.updated_at = _now()
        self.db.commit()

    def get_task(self, task_id: str) -> dict | None:
        task = self.db.get(IngestTaskModel, task_id)
        if task is None:
            return None
        return {
            "id": task.id,
            "folder_path": task.folder_path,
            "status": task.status,
            "stage": task.stage,
            "progress": int(task.progress),
            "totals": json.loads(task.totals_json or "{}"),
            "error_count": int(task.error_count),
            "created_at": task.created_at,
            "updated_at": task.updated_at,
        }

    def list_tasks(self, limit: int = 50) -> list[dict]:
        rows = self.db.execute(select(IngestTaskModel).order_by(IngestTaskModel.created_at.desc()).limit(limit)).scalars().all()
        out: list[dict] = []
        for t in rows:
            out.append(
                {
                    "id": t.id,
                    "folder_path": t.folder_path,
                    "status": t.status,
                    "stage": t.stage,
                    "progress": int(t.progress),
                    "totals": json.loads(t.totals_json or "{}"),
                    "error_count": int(t.error_count),
                    "created_at": t.created_at,
                    "updated_at": t.updated_at,
                }
            )
        return out

    def add_error(self, task_id: str, file_path: str, error_message: str) -> None:
        err = IngestErrorModel(
            id=str(uuid.uuid4()),
            task_id=task_id,
            file_path=file_path,
            error_message=error_message,
            created_at=_now(),
        )
        self.db.add(err)
        task = self.db.get(IngestTaskModel, task_id)
        if task is not None:
            task.error_count = int(task.error_count) + 1
            task.updated_at = _now()
        self.db.commit()

    def list_errors(self, task_id: str, limit: int = 200) -> list[dict]:
        rows = (
            self.db.execute(
                select(IngestErrorModel)
                .where(IngestErrorModel.task_id == task_id)
                .order_by(IngestErrorModel.created_at.desc())
                .limit(limit)
            )
            .scalars()
            .all()
        )
        return [
            {
                "id": r.id,
                "task_id": r.task_id,
                "file_path": r.file_path,
                "error_message": r.error_message,
                "created_at": r.created_at,
            }
            for r in rows
        ]

