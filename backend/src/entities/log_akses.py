from sqlmodel import Field, SQLModel, Relationship
from sqlalchemy import Column, JSON, Index, text
from datetime import datetime, timezone
import uuid
from typing import TYPE_CHECKING
from ..entities import SesiPengujian

if TYPE_CHECKING:
    from ..entities.pekerja import Pekerja

class TabelLogAkses(SQLModel, table=True):
    __tablename__ = "log_akses"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    id_pekerja: uuid.UUID = Field(
        foreign_key="pekerja.id",
        ondelete="RESTRICT"
    )
    id_sesi: uuid.UUID | None = Field(
        default=None,
        foreign_key="pengujian.id",
        ondelete="SET NULL"
    )
    uid_rfid: str
    nama_pekerja: str
    tanggal_akses: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    item_terdeteksi: list[str] = Field(
        sa_column=Column(JSON, nullable=False)
    )

    path_gambar_raw: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False)
    )

    path_gambar_terdeteksi: list[str] = Field(
    default_factory=list,
    sa_column=Column(JSON, nullable=False)
    )

    #size foto
    size_foto_raw: list[float] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    size_foto_terdeteksi: list[float] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))

    #keputusan akses 
    keputusan_akses: bool

    #latensi
    latensi_request: float
    latensi_inferensi_yolo: float
    latensi_total: float

    #cpu & ram usage
    pemakaian_cpu: float
    pemakaian_ram: float

    pekerja: "Pekerja" = Relationship(back_populates="log_akses")

    sesi: "SesiPengujian | None" = Relationship(
        back_populates="log_akses"
    )
    #indexing
    __table_args__ = (
        
        #indexing berdasar tanggal dan id -> descend
        Index(
            'ix_log_akses_tanggal_id',
            text('tanggal_akses DESC'),
            text('id DESC')
        ),

        #indexing berdasar 
        Index(
            'ix_log_akses_pekerja_tanggal_id',
            'id_pekerja',
            text('tanggal_akses DESC'),
            text('id DESC')
        )
    )