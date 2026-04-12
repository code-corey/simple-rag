from __future__ import annotations

from ..schemas import ApiResponse


def ok(data=None, msg: str = "") -> ApiResponse:
    return ApiResponse(code=200, data=data or {}, msg=msg)


def fail(msg: str, code: int = 500, data=None) -> ApiResponse:
    return ApiResponse(code=code, data=data or {}, msg=msg)
