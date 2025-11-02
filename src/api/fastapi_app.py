import os
import tempfile
from typing import List, Dict
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from ..matching.hybrid_matcher import match_resume_vacancy


class MatchResult(BaseModel):
    score: float
    explanation: str
    detailed_scores: Dict[str, float]
    resume_data: Dict
    vacancy_data: Dict


class HealthResponse(BaseModel):
    status: str
    version: str

app = FastAPI(
    title="Resume Matcher API",
    description="API for matching resumes with job descriptions",
    version="1.0.0"
)


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check."""
    return {
        "status": "ok",
        "version": "1.0.0"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "1.0.0"
    }


@app.post("/api/match", response_model=MatchResult)
async def match_resume(
    resume: UploadFile = File(..., description="Resume PDF file"),
    vacancy: UploadFile = File(..., description="Vacancy PDF file")
):
    if not resume.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Resume must be a PDF file")
    if not vacancy.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Vacancy must be a PDF file")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        resume_path = Path(temp_dir) / resume.filename
        vacancy_path = Path(temp_dir) / vacancy.filename
        
        with open(resume_path, 'wb') as f:
            f.write(await resume.read())
        
        with open(vacancy_path, 'wb') as f:
            f.write(await vacancy.read())
        
        try:
            result = match_resume_vacancy(str(resume_path), str(vacancy_path))
            return result
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")


@app.post("/api/batch")
async def batch_match(
    resumes: List[UploadFile] = File(..., description="Multiple resume PDF files"),
    vacancy: UploadFile = File(..., description="Vacancy PDF file")
):
    if not vacancy.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Vacancy must be a PDF file")
    
    results = []
    
    with tempfile.TemporaryDirectory() as temp_dir:
        vacancy_path = Path(temp_dir) / vacancy.filename
        with open(vacancy_path, 'wb') as f:
            f.write(await vacancy.read())
        
        for resume in resumes:
            if not resume.filename.endswith('.pdf'):
                continue
            
            try:
                resume_path = Path(temp_dir) / resume.filename
                with open(resume_path, 'wb') as f:
                    f.write(await resume.read())
                
                result = match_resume_vacancy(str(resume_path), str(vacancy_path))
                result['filename'] = resume.filename
                results.append(result)
                
            except Exception as e:
                print(f"Error processing {resume.filename}: {e}")
                continue
    
    results.sort(key=lambda x: x['score'], reverse=True)
    
    return {
        "total_resumes": len(results),
        "results": results
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
