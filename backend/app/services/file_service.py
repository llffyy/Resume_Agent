import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.core.config import get_settings


settings = get_settings()


def create_task_dir(task_id: str) -> Path:
    task_dir = settings.upload_path / task_id
    task_dir.mkdir(parents=True, exist_ok=True)
    return task_dir


def safe_suffix(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    return suffix if suffix else ".bin"


def save_upload(task_id: str, upload: UploadFile, prefix: str) -> str:
    task_dir = create_task_dir(task_id)
    file_name = f"{prefix}_{uuid.uuid4().hex}{safe_suffix(upload.filename or '')}"
    target = task_dir / file_name
    with target.open("wb") as buffer:
        shutil.copyfileobj(upload.file, buffer)
    return str(target)


def output_dir_for_task(task_id: str) -> Path:
    task_output_dir = settings.output_path / task_id
    task_output_dir.mkdir(parents=True, exist_ok=True)
    return task_output_dir

