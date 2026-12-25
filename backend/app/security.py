"""Local demo bearer tokens. Only log server-generated or allowlisted fields."""
import json
import logging
import os
from secrets import compare_digest
from uuid import uuid4

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from .audit import trace
from .permissions import ACTORS, can

logger = logging.getLogger("engine")


def tokens():
    values = {role: os.getenv(role.upper() + "_TOKEN", "") for role in ACTORS}
    if len(set(values.values())) != len(values) or any(
        len(v) < 16 or not v.isascii() or not v.isalnum() for v in values.values()
    ):
        raise RuntimeError("Set three distinct alphanumeric demo tokens (16+ characters)")
    return values


async def protect(request: Request, call_next):
    cid = uuid4().hex
    marker = trace.set(cid)
    status = 500
    role = None
    try:
        if request.url.path.startswith("/api/") and request.url.path != "/api/health":
            supplied = request.headers.get("authorization", "").encode()
            role = next((r for r, v in request.app.state.tokens.items()
                         if compare_digest(supplied, ("Bearer " + v).encode())), None)
            request.state.role = role
        if not role and request.url.path.startswith("/api/") and request.url.path != "/api/health":
            response = JSONResponse({"detail": "Enter a demo token"}, status_code=401)
        else:
            response = await call_next(request)
        status = response.status_code
        response.headers["X-Correlation-ID"] = cid
        return response
    finally:
        route = request.scope.get("route")
        logger.warning(json.dumps(dict(correlation_id=cid, role=role, status=status,
                                       route=getattr(route, "path", "other"))))
        trace.reset(marker)


def authorize(request, action):
    if not can(request.state.role, action):
        raise HTTPException(403, "Demo role cannot perform this action")
