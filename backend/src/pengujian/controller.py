from fastapi import APIRouter, status, Depends, HTTPException
from ..auth.dependency import SessionDep
from .model import CreateSesi, ReadSesi, ReadSesiDetail
from .service import Log