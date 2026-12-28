from sqlmodel import SQLModel
import uuid
from datetime import datetime

class CreateSesi:
    nama_sesi: str,
    deskripsi: str