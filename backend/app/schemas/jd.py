from pydantic import BaseModel, Field


class JDStructured(BaseModel):
    job_title: str = ""
    responsibilities: list[str] = Field(default_factory=list)
    hard_requirements: list[str] = Field(default_factory=list)
    soft_requirements: list[str] = Field(default_factory=list)
    tech_stack: list[str] = Field(default_factory=list)
    education_requirement: str = ""
    experience_requirement: str = ""
    bonus_points: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)

