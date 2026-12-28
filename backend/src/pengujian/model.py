import uuid
from datetime import datetime
from sqlmodel import SQLModel


class CreateSesi(SQLModel):
    nama_sesi: str
    deskripsi: str | None = None


class ReadSesi(SQLModel):
    id: uuid.UUID
    nama_sesi: str
    deskripsi: str | None
    status: str
    tanggal_mulai: datetime
    tanggal_selesai: datetime | None


class ReadSesiDetail(ReadSesi):
    total_pengujian: int = 0
    akses_diterima: int = 0
    akses_ditolak: int = 0