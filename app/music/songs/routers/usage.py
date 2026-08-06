"""
Songs Usage Router
==================

Endpoint usage Songs.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.music.repositories.usage.types import UsageMode
from app.music.services.usage import service as usage_service

router = APIRouter()


# ==========================================================
# 8. USAGE (STATIC)
# ==========================================================

@router.get("/usage")
def usage_batches(
    mode: UsageMode = "normal",
):
    return usage_service.usage_batches(mode=mode)


@router.get("/usage/day/{day}")
def usage(
    day: int,
    mode: UsageMode = "normal",
):
    result = usage_service.usage(day=day, mode=mode)
    if result is None:
        raise HTTPException(status_code=404, detail="Export batch not found.")
    return result


@router.delete("/usage/day/{day}")
def delete_usage(
    day: int,
    mode: UsageMode = "normal",
):
    deleted = usage_service.delete_batch(day=day, mode=mode)
    if not deleted:
        raise HTTPException(status_code=404, detail="Export batch not found.")
    return {"deleted": True, "day": day, "mode": mode}


@router.delete("/usage")
def reset_usage(
    mode: UsageMode = "normal",
):
    deleted = usage_service.reset_batches(mode=mode)
    return {"deleted": deleted, "mode": mode}
