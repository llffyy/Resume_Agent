from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db, init_db
from app.models.task import Task
from app.schemas.task import TaskCreateResponse, TaskDetail
from app.services.file_service import save_upload
from app.services.workflow_service import run_full_workflow


settings = get_settings()
app = FastAPI(title=settings.app_name)

origins = ["*"] if settings.backend_cors_origins == "*" else [
    item.strip() for item in settings.backend_cors_origins.split(",") if item.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    init_db()


def _task_to_detail(task: Task) -> TaskDetail:
    return TaskDetail(
        task_id=task.id,
        status=task.status,
        job_title=task.job_title,
        company_name=task.company_name,
        direction=task.direction,
        jd_text_override=task.jd_text_override,
        allow_new_projects=bool(task.allow_new_projects),
        target_style=task.target_style,
        error_message=task.error_message,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


def _get_task_or_404(task_id: str, db: Session) -> Task:
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/api/tasks/create", response_model=TaskCreateResponse)
async def create_task(
    resume_file: UploadFile = File(...),
    jd_images: list[UploadFile] = File(...),
    job_title: str = Form(""),
    company_name: str = Form(""),
    direction: str = Form(""),
    jd_text_override: str = Form(""),
    allow_new_projects: bool = Form(True),
    target_style: str = Form("AI 应用工程师"),
    db: Session = Depends(get_db),
):
    resume_suffix = Path(resume_file.filename or "").suffix.lower()
    if resume_suffix not in {".docx", ".pdf", ".md", ".markdown", ".txt"}:
        raise HTTPException(status_code=400, detail="Unsupported resume file type")

    task_id = uuid.uuid4().hex
    resume_path = save_upload(task_id, resume_file, "resume")
    jd_paths = [save_upload(task_id, image, "jd") for image in jd_images]

    task = Task(
        id=task_id,
        status="created",
        resume_path=resume_path,
        jd_image_paths=jd_paths,
        job_title=job_title,
        company_name=company_name,
        direction=direction,
        jd_text_override=jd_text_override,
        allow_new_projects=1 if allow_new_projects else 0,
        target_style=target_style,
        result={},
    )
    db.add(task)
    db.commit()
    return TaskCreateResponse(task_id=task_id, status=task.status)


@app.get("/api/tasks/{task_id}", response_model=TaskDetail)
def get_task(task_id: str, db: Session = Depends(get_db)):
    return _task_to_detail(_get_task_or_404(task_id, db))


@app.post("/api/tasks/{task_id}/run")
def run_task(task_id: str, db: Session = Depends(get_db)):
    task = _get_task_or_404(task_id, db)
    task.status = "running"
    task.error_message = ""
    db.commit()
    try:
        result = run_full_workflow(task)
        task.result = result
        task.status = "completed"
        db.commit()
        return {"task_id": task_id, "status": task.status}
    except Exception as exc:
        task.status = "failed"
        task.error_message = str(exc)
        db.commit()
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/tasks/{task_id}/result")
def get_result(task_id: str, db: Session = Depends(get_db)):
    task = _get_task_or_404(task_id, db)
    if not task.result:
        raise HTTPException(status_code=404, detail="Result not generated yet")
    return task.result


def _version_file_path(task: Task, kind: str, version_index: int) -> str:
    versions = task.result.get("resume_versions", []) if task.result else []
    if versions:
        if version_index < 0 or version_index >= len(versions):
            raise HTTPException(status_code=404, detail="Version not found")
        return versions[version_index].get("output_files", {}).get(kind, "")
    return task.result.get("output_files", {}).get(kind, "") if task.result else ""


@app.get("/api/tasks/{task_id}/download/markdown")
def download_markdown(task_id: str, version_index: int = 0, db: Session = Depends(get_db)):
    task = _get_task_or_404(task_id, db)
    path = _version_file_path(task, "markdown", version_index)
    if not path or not Path(path).exists():
        raise HTTPException(status_code=404, detail="Markdown file not found")
    return FileResponse(path, media_type="text/markdown", filename="optimized_resume.md")


@app.get("/api/tasks/{task_id}/download/docx")
def download_docx(task_id: str, version_index: int = 0, db: Session = Depends(get_db)):
    task = _get_task_or_404(task_id, db)
    path = _version_file_path(task, "docx", version_index)
    if not path or not Path(path).exists():
        raise HTTPException(status_code=404, detail="DOCX file not found")
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="optimized_resume.docx",
    )
