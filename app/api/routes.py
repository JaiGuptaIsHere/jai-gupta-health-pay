from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from app.services import PDFService
import logging

router = APIRouter(prefix="/api/v1", tags=["claims"])
logger = logging.getLogger(__name__)

@router.post("/test-pdf-extraction")
async def test_pdf_extraction(file: UploadFile = File(...)):
    """
    Test endpoint to verify PDF text extraction works.
    Upload a PDF and get the extracted text back.
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
        # Read file content
        content = await file.read()
        
        # Validate PDF
        if not PDFService.validate_pdf(content):
            raise HTTPException(status_code=400, detail="Invalid PDF file")
        
        # Extract text
        extracted_text = await PDFService.extract_text_from_pdf(content, file.filename)
        
        return {
            "filename": file.filename,
            "text_length": len(extracted_text),
            "extracted_text": extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text,
            "full_text": extracted_text
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in test_pdf_extraction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")