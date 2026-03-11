from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.ai.assistant import generate_resume_data
from app.services.pdf_service import generate_resume_pdf
import os
import uuid

router = APIRouter(prefix="/resume", tags=["Resume"])

RESUME_DIR = "resumes"
os.makedirs(RESUME_DIR, exist_ok=True)


class ResumeRequest(BaseModel):
    message: str
    phone_number: str = ""


@router.post("/generate")
async def create_resume(data: ResumeRequest):
    resume_data = await generate_resume_data(data.message)
    if not resume_data:
        return {"error": "Could not generate resume. Please provide more details."}

    file_name = f"{uuid.uuid4()}.pdf"
    file_path = os.path.join(RESUME_DIR, file_name)
    generate_resume_pdf(resume_data, file_path)

    return {
        "status": "success",
        "download_url": f"/resume/download/{file_name}",
        "resume_data": resume_data
    }


@router.get("/download/{file_name}")
def download_resume(file_name: str):
    file_path = os.path.join(RESUME_DIR, file_name)
    if not os.path.exists(file_path):
        return {"error": "File not found"}
    return FileResponse(file_path, media_type="application/pdf", filename="resume.pdf")
