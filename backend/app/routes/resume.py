
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter(
    prefix="/resume",
    tags=["Resume"]
)

RESUME_FILE = (
    Path(__file__).resolve().parents[3]
    / "resume"
    / "resume.pdf"
)


@router.get("/download")
def download_resume():
    print("Resume path:", RESUME_FILE)
    print("Resume exists:", RESUME_FILE.exists())
    if not RESUME_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail="Resume file not found"
        )

    return FileResponse(
        path=RESUME_FILE,
        media_type="application/pdf",
        filename="resume.pdf"
    )
