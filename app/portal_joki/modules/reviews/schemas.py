"""Request schemas for Review feature adapters."""
from typing import Optional
from pydantic import BaseModel, Field

class ReviewApproveRequest(BaseModel):
    komentar: Optional[str] = None

class ReviewCommentRequest(BaseModel):
    komentar: str = Field(..., min_length=1)
