from __future__ import annotations

from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.database import get_dict_cursor_dep
from app.music.services.auto_name_generator import AutoNameGeneratorService
from app.music.services.auto_name_generator.generator import GenerationError

router = APIRouter(prefix="/auto-name-generator", tags=["Auto Name Generator"])
Genre = Literal["ALL", "POP", "ROMANTIC", "HEARTBREAK", "EMOTIONAL", "MELANCHOLIC",
                "INSPIRATIONAL", "EDM", "DANCE", "REGGAE", "CINEMATIC", "DARK", "NATURE"]


class GenerateRequest(BaseModel):
    count: int = Field(default=50, ge=1, le=500)
    gender: Literal["ALL", "P", "L"] = "ALL"
    genre: Genre = "ALL"


@router.post("/generate")
def generate(payload: GenerateRequest, db=Depends(get_dict_cursor_dep)):
    cursor, _connection = db
    try:
        result = AutoNameGeneratorService.generate(
            cursor, count=payload.count, gender=payload.gender, genre=payload.genre
        )
        return {"success": True, **result}
    except GenerationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        # Keep SQL/database internals out of API responses.
        raise HTTPException(status_code=500, detail="Gagal memeriksa database atau membuat nama.") from exc
