from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class TaskCreateResponse(BaseModel):
    task_id: str
    status: str


class TaskDetail(BaseModel):
    task_id: str
    status: str
    job_title: str = ""
    company_name: str = ""
    direction: str = ""
    jd_text_override: str = ""
    allow_new_projects: bool = True
    target_style: str = ""
    error_message: str = ""
    created_at: datetime
    updated_at: datetime


class TaskResult(BaseModel):
    task_id: str
    jd_text: str = ""
    jd_structured: dict[str, Any] = Field(default_factory=dict)
    resume_structured: dict[str, Any] = Field(default_factory=dict)
    matching_report: dict[str, Any] = Field(default_factory=dict)
    missing_skill_analysis: dict[str, Any] = Field(default_factory=dict)
    github_references: list[dict[str, Any]] = Field(default_factory=list)
    generated_projects: list[dict[str, Any]] = Field(default_factory=list)
    optimized_resume_markdown: str = ""
    change_log: list[str] = Field(default_factory=list)
    ats_review: dict[str, Any] = Field(default_factory=dict)
    hr_review: dict[str, Any] = Field(default_factory=dict)
    interview_questions: list[dict[str, Any]] = Field(default_factory=list)
    learning_roadmap: dict[str, Any] = Field(default_factory=dict)
    reproduction_guides: list[dict[str, Any]] = Field(default_factory=list)
    output_files: dict[str, str] = Field(default_factory=dict)
