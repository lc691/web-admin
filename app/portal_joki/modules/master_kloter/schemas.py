"""Pydantic schemas for Master Kloter API requests."""

from pydantic import BaseModel, Field


class CreateKloterRequest(BaseModel):
    kode: str = Field(..., min_length=1, max_length=20)
    nama: str = Field(..., min_length=1, max_length=100)
    keterangan: str = ""
    urutan: int = 0
    aktif: bool = True


class UpdateKloterRequest(BaseModel):
    kode: str = Field(..., min_length=1, max_length=20)
    nama: str = Field(..., min_length=1, max_length=100)
    keterangan: str = ""
    urutan: int = 0
    aktif: bool = True


class KloterStatusRequest(BaseModel):
    aktif: bool


class BulkKloterDeleteRequest(BaseModel):
    ids: list[int] = Field(..., min_length=1)


class BulkKloterStatusRequest(BaseModel):
    ids: list[int] = Field(..., min_length=1)
    aktif: bool
