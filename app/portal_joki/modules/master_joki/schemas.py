"""Pydantic schemas for Master Joki API requests."""

from typing import Optional

from pydantic import BaseModel, Field


class CreateJokiRequest(BaseModel):
    kode: str = Field(..., min_length=1, max_length=20)
    nama: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1)
    no_hp: Optional[str] = Field(None, max_length=20)
    keterangan: Optional[str] = None
    harga_per_judul: float = Field(180, ge=0)
    max_absen: int = Field(4, ge=1)


class UpdateJokiRequest(BaseModel):
    kode: Optional[str] = Field(None, min_length=1, max_length=20)
    nama: Optional[str] = Field(None, min_length=1, max_length=100)
    no_hp: Optional[str] = Field(None, max_length=20)
    keterangan: Optional[str] = None
    harga_per_judul: Optional[float] = Field(None, ge=0)
    max_absen: Optional[int] = Field(None, ge=1)
    aktif: Optional[bool] = None


class JokiStatusRequest(BaseModel):
    aktif: bool


class ResetJokiPasswordRequest(BaseModel):
    new_password: Optional[str] = None
