"""Request schemas for holiday management APIs."""

from typing import Optional

from pydantic import BaseModel, Field


class HolidayWriteRequest(BaseModel):
    tanggal: str = Field(..., min_length=1)
    nama: str = Field(..., min_length=1)
    keterangan: Optional[str] = None


class HolidayUpdateRequest(HolidayWriteRequest):
    holiday_id: int = Field(..., gt=0)


class HolidayIdRequest(BaseModel):
    holiday_id: int = Field(..., gt=0)


class BulkHolidayDeleteRequest(BaseModel):
    holiday_ids: list[int] = Field(..., min_length=1)
