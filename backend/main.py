"""
Health Questionnaire Processing API
FastAPI backend for processing PDF questionnaires and generating health scores
"""

import os

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Dict, Optional
import logging

from config import settings
from ocr_client import extract_text_from_pdf
from pdf_generator import generate_pdf, RESULTS_DIR
from questionnaire_processor import (
    process_questionnaire,
    get_sections_for_gender,
    get_all_section_names,
    THRESHOLDS,
    COMMON_SECTIONS,
    FEMALE_SECTIONS,
    MALE_SECTIONS,
)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Health Questionnaire API",
    description="Process PDF questionnaires and generate health scores",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated PDFs as static files
os.makedirs(RESULTS_DIR, exist_ok=True)
app.mount("/results", StaticFiles(directory=RESULTS_DIR), name="results")


# Pydantic models
class PatientInfo(BaseModel):
    first_name: str = ""
    last_name: str = ""
    email: str = ""
    total_score: str = ""
    total_possible: str = ""
    percentage: str = ""


class QuestionnaireResponse(BaseModel):
    patient_info: PatientInfo
    gender: str
    section_totals: Dict[str, int]
    chart_data: List[Dict]
    total_all_sections: int
    max_possible: int
    scores_by_section: Dict[str, List[int]]
    thresholds: Dict[str, List]


class HealthStatus(BaseModel):
    status: str
    message: str


class SectionsInfo(BaseModel):
    common_sections: List[str]
    female_sections: List[str]
    male_sections: List[str]
    thresholds: Dict


@app.get("/health", response_model=HealthStatus)
async def health_check():
    """Check API health and configuration status."""
    return HealthStatus(status="ready", message="API is running")


@app.get("/sections")
async def get_sections(gender: str = Query("female", pattern="^(male|female)$")):
    """Get all section definitions for a given gender."""
    sections = get_sections_for_gender(gender)
    return {
        "gender": gender,
        "sections": sections,
        "section_count": len(sections),
        "thresholds": THRESHOLDS,
    }


@app.post("/process-questionnaire")
async def process_questionnaire_endpoint(
    file: UploadFile = File(...),
    gender: Optional[str] = Form(None),
):
    """
    Upload PDF questionnaire and get processed results.
    Gender can be provided or auto-detected from the PDF.
    """
    # Validate file type
    if not file.filename or not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    try:
        file_content = await file.read()
        logger.info(f"Processing PDF: {file.filename} ({len(file_content)} bytes)")

        # Extract text from PDF using pdfplumber
        ocr_result = await extract_text_from_pdf(file_content)
        logger.info(f"OCR extraction complete, flat: {len(ocr_result['flat'])} chars, md: {len(ocr_result['markdown'])} chars")

        # Process questionnaire with optional gender override
        results = process_questionnaire(ocr_result, gender=gender)

        # Generate PDF report
        try:
            pdf_filename = generate_pdf(results)
            results["pdf_url"] = f"/results/{pdf_filename}"
            results["pdf_filename"] = pdf_filename
            logger.info(f"PDF generated: {pdf_filename}")
        except Exception as pdf_err:
            logger.warning(f"PDF generation failed: {pdf_err}")
            results["pdf_url"] = None
            results["pdf_filename"] = None

        return results

    except Exception as e:
        logger.error(f"Error processing questionnaire: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing questionnaire: {str(e)}"
        )


@app.get("/")
async def root():
    """
    API root endpoint with documentation.
    """
    return {
        "name": "Health Questionnaire API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "process": "/process-questionnaire",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=settings.backend_port
    )
