from fastapi import APIRouter, UploadFile, File, Form
import os
import shutil

from app.services.rag_service import process_file
from app.config import UPLOAD_DIR

router = APIRouter()


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    session_id: str = Form(...)
):

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # ✅ Pass session_id properly
    process_file(file_path, session_id)
    print("UPLOAD SESSION:", session_id)

    return {"status": "File uploaded and processed successfully"}