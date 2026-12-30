from fastapi import APIRouter, status, Depends, HTTPException
from ..auth.dependency import SessionDep
from .model import ReadLog, UpdateLog, CreateLog
from .service import LogAksesService
import uuid
from typing import List
from ..auth.dependency import require_role
from ..core.config import ALAMAT_STORAGE
from fastapi.responses import FileResponse

router = APIRouter(prefix='/logs', tags=['logs'], dependencies=[Depends(require_role('admin'))])

@router.post("/", response_model=ReadLog, status_code=status.HTTP_201_CREATED)
def create_logs(session: SessionDep, form: CreateLog):
    servis = LogAksesService(session)
    return servis.create_log(form)

# @router.get("/", response_model=List[ReadLog], status_code=status.HTTP_200_OK)
# def read_logs(session: SessionDep, offset: int=0, limit: int=10, search: str | None =None):
#     servis = LogAksesService(session)
#     return servis.read_log(
#         limit=limit,
#         offset=offset,
#         search=search
#     )

@router.get("/", status_code=status.HTTP_200_OK)
def read_logs(
    session: SessionDep,
    offset: int = 0,
    limit: int = 10,
    search: str | None = None
):
    servis = LogAksesService(session)

    try:
        data = servis.read_log(
            limit=limit,
            offset=offset,
            search=search
        )

        print("HASIL QUERY:", len(data))
        print("DATA PERTAMA:", data[0] if data else None)

        return data

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise

@router.patch("/{id_log}", status_code=status.HTTP_200_OK)
def edit_logs(session: SessionDep, id_log: uuid.UUID,form: UpdateLog):
    servis = LogAksesService(session)
    return servis.edit_log(id_log, form)

@router.delete("/{id_log}", status_code=status.HTTP_200_OK)
def delete_log(session: SessionDep, id_log: uuid.UUID):
    servis = LogAksesService(session)
    return servis.delete_log(id_log)

@router.delete("/", status_code=status.HTTP_200_OK)
def delete_all_log(session: SessionDep):
    servis = LogAksesService(session)
    return servis.delete_all_log()

#endpoint storage supaya frontend bisa mudah akses foto
@router.get("/storage/{file_path:path}")
def lihat_foto(file_path: str):
    file = (ALAMAT_STORAGE / file_path).resolve()

    if not file.is_relative_to(ALAMAT_STORAGE):
        raise HTTPException(403, "FORBIDDEN")

    if not file.is_file():
        raise HTTPException(404, "FOTO TIDAK DITEMUKAN")

    return FileResponse(file)