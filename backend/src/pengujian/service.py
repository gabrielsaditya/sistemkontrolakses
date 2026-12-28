
from ..entities.pengujian import SesiPengujian
from ..core.db import SessionDep
from sqlmodel import select
from fastapi import HTTPException
from datetime import datetime, timezone
import uuid
from .model import CreateSesi
from sqlmodel import select, or_, delete


class PengujianService:
    def __init__(self, session: SessionDep):
        self.session = session

    def create_sesi(self, form: CreateSesi):
        try:
            sesi_aktif = self.session.exec(
                select(SesiPengujian).where(
                    SesiPengujian.status == "aktif"
                )
            ).first()

            if sesi_aktif:
                raise HTTPException(400, "MASIH ADA SESI PENGUJIAN")

            sesi_baru = SesiPengujian(
                nama_sesi=form.nama_sesi,
                deskripsi=form.deskripsi
            )

            self.session.add(sesi_baru)
            self.session.commit()
            self.session.refresh(sesi_baru)

            return sesi_baru

        except HTTPException:
            raise
        except Exception:
            self.session.rollback()
            raise HTTPException(500, "GAGAL CREATE SESI")

    def get_all_sesi(self):
        try:
            return self.session.exec(
                select(SesiPengujian).order_by(
                    SesiPengujian.tanggal_mulai.desc()
                )
            ).all()

        except Exception:
            raise HTTPException(500, "GAGAL GET ALL SESI")

    def get_sesi_aktif(self):
        try:
            return self.session.exec(
                select(SesiPengujian).where(
                    SesiPengujian.status == "aktif"
                )
            ).first()

        except Exception:
            raise HTTPException(500, "GAGAL GET SESI AKTIF")

    def get_sesi_by_id(self, id: uuid.UUID):
        try:
            sesi = self.session.get(SesiPengujian, id)

            if not sesi:
                raise HTTPException(404, "SESI TIDAK DITEMUKAN")

            return sesi

        except HTTPException:
            raise
        except Exception:
            raise HTTPException(500, "GAGAL GET SESI")

    def akhiri_sesi(self, id: uuid.UUID):
        try:
            sesi = self.session.get(SesiPengujian, id)

            if not sesi:
                raise HTTPException(404, "SESI TIDAK DITEMUKAN")

            if sesi.status != "aktif":
                raise HTTPException(400, "SESI SUDAH SELESAI")

            sesi.status = "selesai"
            sesi.tanggal_selesai = datetime.now(timezone.utc)

            self.session.add(sesi)
            self.session.commit()
            self.session.refresh(sesi)

            return sesi

        except HTTPException:
            raise
        except Exception:
            self.session.rollback()
            raise HTTPException(500, "GAGAL MENGAKHIRI SESI")
    def delete_sesi(self, id: uuid.UUID):
        try:
            sesi = self.session.get(SesiPengujian, id)

            if not sesi:
                raise HTTPException(400, "SESI TIDAK ADA")

            if sesi.status == "aktif":
                raise HTTPException(400, "SESI SEDANG AKTIF")

            self.session.delete(sesi)
            self.session.commit()

            return {
                "deleted": True,
                "status": "Success"
            }

        except HTTPException:
            self.session.rollback()
            raise

        except Exception as e:
            self.session.rollback
            raise HTTPException(
                status_code=500,
                detail=f"GAGAL DELETE SESI: {e}"
            )

    def delete_all_sesi(self):
        try:
            query = delete(SesiPengujian)
            self.session.exec(query)
            self.session.commit()

            return {
                "deleted": True,
                "Status": "Success"
            }

        except HTTPException:
            self.session.rollback()
            raise

        except Exception as e:
            self.session.rollback()
            raise HTTPException(
                status_code=500,
                detail=f"GAGAL DELETE SEMUA SESI: {e}"
            )