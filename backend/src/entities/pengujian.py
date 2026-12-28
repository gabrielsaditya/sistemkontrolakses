import uuid
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Relationship
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .log_akses import TabelLogAkses


class SesiPengujian(SQLModel, table=True):
    __tablename__ = "pengujian"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True
    )

    nama_sesi: str
    deskripsi: str | None = None
    status: str = "aktif"

    tanggal_mulai: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    tanggal_selesai: datetime | None = None

    log_akses: list["TabelLogAkses"] = Relationship(
        back_populates="sesi"
    )