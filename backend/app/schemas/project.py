from pydantic import BaseModel, Field


class ProjectExperience(BaseModel):
    name: str
    project_time: str = ""
    project_type: str = ""
    background: str
    tech_stack: list[str] = Field(default_factory=list)
    my_role: str
    core_features: list[str] = Field(default_factory=list)
    technical_highlights: list[str] = Field(default_factory=list)
    measurable_results: list[str] = Field(default_factory=list)
    reproduction_steps: list[str] = Field(default_factory=list)
    reproducible_method: str = ""
    github_search_keywords: list[str] = Field(default_factory=list)
    source: str = "generated"
