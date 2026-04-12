from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..models import LlmConfigModel
from ..settings import settings
from ..utils.crypto import get_fernet, mask_api_key


def _now() -> str:
    return dt.datetime.utcnow().replace(tzinfo=dt.timezone.utc).isoformat()


class ConfigService:
    def __init__(self, db: Session):
        self.db = db
        self.fernet = get_fernet(settings.api_secret)

    def list_llm(self) -> list[dict]:
        rows = self.db.execute(select(LlmConfigModel).order_by(LlmConfigModel.created_at.desc())).scalars().all()
        out: list[dict] = []
        for r in rows:
            api_key = self.fernet.decrypt(r.api_key_encrypted.encode("utf-8")).decode("utf-8")
            out.append(
                {
                    "id": r.id,
                    "name": r.name,
                    "base_url": r.base_url,
                    "model": r.model,
                    "api_key_masked": mask_api_key(api_key),
                    "temperature": float(r.temperature),
                    "is_active": bool(r.is_active),
                    "created_at": r.created_at,
                    "updated_at": r.updated_at,
                }
            )
        return out

    def create_llm(self, payload: dict) -> dict:
        now = _now()
        item = LlmConfigModel(
            id=str(uuid.uuid4()),
            name=payload["name"],
            base_url=payload["base_url"],
            model=payload["model"],
            api_key_encrypted=self.fernet.encrypt(payload["api_key"].encode("utf-8")).decode("utf-8"),
            temperature=float(payload.get("temperature", 0.7)),
            is_active=False,
            created_at=now,
            updated_at=now,
        )
        self.db.add(item)
        self.db.commit()
        return {
            "id": item.id,
            "name": item.name,
            "base_url": item.base_url,
            "model": item.model,
            "api_key_masked": mask_api_key(payload["api_key"]),
            "temperature": float(item.temperature),
            "is_active": bool(item.is_active),
            "created_at": item.created_at,
            "updated_at": item.updated_at,
        }

    def update_llm(self, config_id: str, payload: dict) -> dict:
        row = self.db.get(LlmConfigModel, config_id)
        if row is None:
            raise ValueError("not_found")
        row.name = payload["name"]
        row.base_url = payload["base_url"]
        row.model = payload["model"]
        row.api_key_encrypted = self.fernet.encrypt(payload["api_key"].encode("utf-8")).decode("utf-8")
        row.temperature = float(payload.get("temperature", 0.7))
        row.updated_at = _now()
        self.db.commit()
        return {
            "id": row.id,
            "name": row.name,
            "base_url": row.base_url,
            "model": row.model,
            "api_key_masked": mask_api_key(payload["api_key"]),
            "temperature": float(row.temperature),
            "is_active": bool(row.is_active),
            "created_at": row.created_at,
            "updated_at": row.updated_at,
        }

    def delete_llm(self, config_id: str) -> None:
        row = self.db.get(LlmConfigModel, config_id)
        if row is None:
            return
        self.db.delete(row)
        self.db.commit()

    def activate_llm(self, config_id: str) -> None:
        rows = self.db.execute(select(LlmConfigModel)).scalars().all()
        for r in rows:
            r.is_active = r.id == config_id
            r.updated_at = _now()
        self.db.commit()

    def get_active_llm(self) -> dict | None:
        row = self.db.execute(select(LlmConfigModel).where(LlmConfigModel.is_active == True)).scalars().first()
        if row is None:
            return None
        api_key = self.fernet.decrypt(row.api_key_encrypted.encode("utf-8")).decode("utf-8")
        return {
            "id": row.id,
            "name": row.name,
            "base_url": row.base_url,
            "model": row.model,
            "api_key": api_key,
            "temperature": float(row.temperature),
        }

