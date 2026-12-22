from fastapi import APIRouter
from app.services.portfolio_service import get_portfolio

from app.models.portfolio import (
    ProfileResponse,
    SkillsResponse,
    ProjectsResponse,
    ExperienceResponse
)

router = APIRouter(
    prefix="/portfolio",
    tags=["Portfolio"]
)


@router.get("/profile", response_model=ProfileResponse)
def get_profile():

    portfolio = get_portfolio()
    return portfolio.profile


@router.get("/skills", response_model=SkillsResponse)
def get_skills():

    portfolio = get_portfolio()
    return {
        "skills": portfolio.skills
    }


@router.get("/projects", response_model=ProjectsResponse)
def get_projects():

    portfolio = get_portfolio()
    return {
        "projects": portfolio.projects
    }


@router.get("/experience", response_model=ExperienceResponse)
def get_experience():

    portfolio = get_portfolio()
    return {
        "experience": portfolio.experience
    }
