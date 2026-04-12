from __future__ import annotations

import base64
import hashlib

from cryptography.fernet import Fernet


def _derive_key(secret: str) -> bytes:
    raw = hashlib.sha256(secret.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(raw)


def get_fernet(secret: str) -> Fernet:
    return Fernet(_derive_key(secret))


def mask_api_key(api_key: str) -> str:
    v = api_key.strip()
    if len(v) <= 8:
        return "***"
    return v[:4] + "***" + v[-4:]

