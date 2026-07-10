from pydantic import BaseModel, Field

from app.schemas.project import ProjectExperience


class ImmutablePersonalInfo(BaseModel):
    # 个人信息必须保持 immutable，后续 Agent 不允许改动这些字段。
    name: str = ""
    phone: str = ""
    email: str = ""
    school: str = ""
    degree: str = ""
    major: str = ""
    graduation_time: str = ""
    immutable: bool = True


class ResumeStructured(BaseModel):
    personal_info: ImmutablePersonalInfo = Field(default_factory=ImmutablePersonalInfo)
    education: list[dict] = Field(default_factory=list)
    target: str = ""
    summary: str = ""
    skills: list[str] = Field(default_factory=list)
    projects: list[ProjectExperience] = Field(default_factory=list)
    original_projects: list[ProjectExperience] = Field(default_factory=list)
    project_count: int = 0
    project_quality_score: int = 0
    whether_need_generate_projects: bool = True
    internships: list[dict] = Field(default_factory=list)
    research: list[dict] = Field(default_factory=list)
    certificates: list[str] = Field(default_factory=list)
    awards: list[str] = Field(default_factory=list)
    raw_text: str = ""
