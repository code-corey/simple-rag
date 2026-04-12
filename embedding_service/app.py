from __future__ import annotations

import os
import time
from typing import Any

from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer


MODEL_NAME = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-zh-v1.5")


class EmbedRequest(BaseModel):
    texts: list[str]


app = FastAPI(title="Local Embedding Service")

_model: SentenceTransformer | None = None
_dim: int | None = None


def _get_model() -> SentenceTransformer:
    global _model, _dim
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME, device="cpu")
        _dim = int(_model.get_sentence_embedding_dimension())
    return _model


@app.get("/meta")
def meta() -> dict[str, Any]:
    m = _get_model()
    return {"model": MODEL_NAME, "dim": int(m.get_sentence_embedding_dimension())}


@app.post("/embed")
def embed(req: EmbedRequest) -> dict[str, Any]:
    t0 = time.time()
    m = _get_model()
    vectors = m.encode(req.texts, normalize_embeddings=True).tolist()
    return {"vectors": vectors, "elapsed_ms": int((time.time() - t0) * 1000)}

