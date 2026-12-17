"""Request schemas for Catatan feature adapters."""
from pydantic import BaseModel, Field
class CreateCatatanRequest(BaseModel):
    penugasan_id: int = Field(..., gt=0)
    keterangan: str = ""
class BulkDeleteCatatanRequest(BaseModel):
    ids: list[int] = Field(..., min_length=1)
