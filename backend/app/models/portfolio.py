from pydantic import BaseModel
from typing import List

class Profile(BaseModel):
    name: str
    role: str
    location: str
    summary: str


class Project(BaseModel):
    name: str
    description: str
    technologies: List[str]


class Experience(BaseModel):
    company: str
    role: str
    duration: str
    description: str


class Portfolio(BaseModel):
    profile: Profile
    skills: List[str]
    projects: List[Project]
    experience: List[Experience]

class ProfileResponse(BaseModel):
    name: str
    role: str
    location: str
    summary: str


class SkillsResponse(BaseModel):
    skills: List[str]


class ProjectsResponse(BaseModel):
    projects: List[Project]


class ExperienceResponse(BaseModel):
    experience: List[Experience]