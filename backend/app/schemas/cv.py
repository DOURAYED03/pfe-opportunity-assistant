from pydantic import BaseModel, Field


class EducationEntry(BaseModel):
    degree: str = ""
    institution: str = ""
    graduation_date: str = ""
    details: list[str] = Field(default_factory=list)


class ExperienceEntry(BaseModel):
    role: str = ""
    organization: str = ""
    period: str = ""
    responsibilities: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class ProjectEntry(BaseModel):
    name: str = ""
    description: str = ""
    technologies: list[str] = Field(default_factory=list)


class CVProfile(BaseModel):
    """Structured profile extracted from a CV; unknown facts remain empty."""

    full_name: str | None = None
    professional_summary: str = ""
    education: list[EducationEntry] = Field(default_factory=list)
    technical_skills: list[str] = Field(default_factory=list)
    soft_skills: list[str] = Field(default_factory=list)
    experience: list[ExperienceEntry] = Field(default_factory=list)
    projects: list[ProjectEntry] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    target_roles: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
