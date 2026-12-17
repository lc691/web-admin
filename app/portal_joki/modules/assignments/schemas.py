"""Request schemas for assignment feature adapters."""
from datetime import date
from pydantic import BaseModel

class UpdatePenugasanRequest(BaseModel):
    tanggal: date
    joki_id: int
    kloter_id: int
    absen_awal: int
    absen_akhir: int
    target_judul: int
    instruksi: str
    deadline: date | None = None

class UpdateStatusRequest(BaseModel):
    status: int

class CreatePenugasanRequest(BaseModel):
    tanggal: date
    joki_id: int
    kloter_id: int
    absen_awal: int
    absen_akhir: int
    target_judul: int
    instruksi: str
    deadline: date | None = None
