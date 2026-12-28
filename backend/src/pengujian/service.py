from ..entities.pengujian import SesiPengujian
from ..core.db import SessionDep
from sqlmodel import select, or, delete
from fastapi import HTTPException
import uuid
from typing import List
from .model import CreateSesi

class PengujianService:
    def __init__(self, session: SessionDep):
        self.session = session

    def create_sesi(self, form: CreateSesi):
        try:
            sesi_aktif = self.session.exec(
                select(SesiPengujian).where(
                    SesiPengujian.status == "aktif"
                ).first()
            )

            if sesi_aktif:
                raise HTTPException(400, "MASIH ADA SESI PENGUJIAN")

            sesi_baru = SesiPengujian(
                nama_sesi= CreateSesi.nama_sesi,
                deskripsi = CreateSesi.deskripsi
            )

            self.session.add(sesi_baru)
            self.session.commit()
            self.session.refresh(sesi_baru)
        except Exception as e:
            self.session.rollback()
            raise HTTPException(500, "GAGAL CREATE SESI")

    def get_all_sesi():
        pass

    def get_sesi_by_id():
        pass

    def akhiri_sesi():
        pass