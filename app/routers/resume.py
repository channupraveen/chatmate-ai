from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.ai.assistant import format_resume_preview, generate_resume_data
from app.config import settings
from app.services.pdf_service import generate_resume_pdf
import uuid

router = APIRouter(prefix="/resume", tags=["Resume"])

RESUME_DIR = Path(settings.RESUME_STORAGE_DIR)
RESUME_DIR.mkdir(parents=True, exist_ok=True)


class ResumeRequest(BaseModel):
    message: str
    phone_number: str = ""


@router.post("/generate")
async def create_resume(data: ResumeRequest):
    resume_data = await generate_resume_data(data.message)
    if not resume_data:
        raise HTTPException(status_code=422, detail="Could not generate resume. Please provide more details.")

    file_name = f"{uuid.uuid4()}.pdf"
    file_path = RESUME_DIR / file_name
    generate_resume_pdf(resume_data, str(file_path))

    return {
        "status": "success",
        "download_url": f"{settings.BASE_URL}/resume/download/{file_name}",
        "resume_data": resume_data,
        "preview": format_resume_preview(resume_data),
    }


@router.get("/download/{file_name}")
def download_resume(file_name: str):
    file_path = (RESUME_DIR / file_name).resolve()
    if RESUME_DIR.resolve() not in file_path.parents:
        raise HTTPException(status_code=400, detail="Invalid file path.")
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(file_path, media_type="application/pdf", filename="resume.pdf")
