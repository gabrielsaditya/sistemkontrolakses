
from fastapi import APIRouter, status, Depends
from ..auth.dependency import SessionDep, require_role
from .model import CreateSesi, ReadSesi, ReadSesiDetail
from .service import PengujianService
import uuid

router = APIRouter(
    prefix="/pengujian",
    tags=["pengujian"],
    dependencies=[Depends(require_role("admin"))]
)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_session(session: SessionDep, form: CreateSesi):
    servis = PengujianService(session)
    return servis.create_sesi(form)


@router.get("/", status_code=status.HTTP_200_OK)
def get_session(session: SessionDep):
    servis = PengujianService(session)
    return servis.get_all_sesi()


@router.get("/aktif", status_code=status.HTTP_200_OK)
def get_session_aktif(session: SessionDep):
    servis = PengujianService(session)
    return servis.get_sesi_aktif()


@router.get("/{id}", status_code=status.HTTP_200_OK)
def get_session_by_id(session: SessionDep, id: uuid.UUID):
    servis = PengujianService(session)
    return servis.get_sesi_by_id(id)


@router.patch("/{id}/stop", status_code=status.HTTP_200_OK)
def stop_sesi(session: SessionDep, id: uuid.UUID):
    servis = PengujianService(session)
    return servis.akhiri_sesi(id)


@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_sesi(session: SessionDep, id: uuid.UUID):
    servis = PengujianService(session)
    return servis.delete_sesi(id)


@router.delete("/", status_code=status.HTTP_200_OK)
def delete_all_sesi(session: SessionDep):
    servis = PengujianService(session)
    return servis.delete_all_sesi()
