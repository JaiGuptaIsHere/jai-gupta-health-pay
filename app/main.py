from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.services import PDFService, claim_validator
from app.agents import document_classifier
from app.agents.agent_router import agent_router
from app.models.schemas import ClaimProcessingResponse, ProcessedDocument, ValidationResult, ClaimDecision
from typing import List
import logging
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    description="AI-powered medical claims processing system",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "SuperClaims API",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/api/v1/test-pdf-extraction")
async def test_pdf_extraction(file: UploadFile = File(...)):
    """Test endpoint to verify PDF text extraction works"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
        content = await file.read()
        
        if not PDFService.validate_pdf(content):
            raise HTTPException(status_code=400, detail="Invalid PDF file")
        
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

@app.post("/api/v1/test-classification")
async def test_classification(file: UploadFile = File(...)):
    """Test endpoint to classify a document"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
        content = await file.read()
        
        if not PDFService.validate_pdf(content):
            raise HTTPException(status_code=400, detail="Invalid PDF file")
        
        extracted_text = await PDFService.extract_text_from_pdf(content, file.filename)
        classification = await document_classifier.process(extracted_text, file.filename)
        
        return {
            "filename": file.filename,
            "classification": classification,
            "text_preview": extracted_text[:300] + "..." if len(extracted_text) > 300 else extracted_text
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in test_classification: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error classifying document: {str(e)}")

@app.post("/api/v1/test-full-extraction")
async def test_full_extraction(file: UploadFile = File(...)):
    """Test endpoint for full pipeline: extract text -> classify -> extract data"""
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
        content = await file.read()
        
        if not PDFService.validate_pdf(content):
            raise HTTPException(status_code=400, detail="Invalid PDF file")
        
        extracted_text = await PDFService.extract_text_from_pdf(content, file.filename)
        
        classification = await document_classifier.process(extracted_text, file.filename)
        
        extracted_data = await agent_router.route_and_extract(
            classification["type"],
            extracted_text
        )
        
        return {
            "filename": file.filename,
            "classification": classification,
            "extracted_data": extracted_data
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in test_full_extraction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

@app.post("/process-claim", response_model=ClaimProcessingResponse)
async def process_claim(files: List[UploadFile] = File(...)):
    """
    Main endpoint: Process multiple medical claim PDFs
    
    Steps:
    1. Extract text from each PDF
    2. Classify each document
    3. Extract structured data using specialized agents
    4. Validate for missing documents and discrepancies
    5. Generate final claim decision
    """
    start_time = time.time()
    
    try:
        logger.info(f"Processing claim with {len(files)} files")
        
        if len(files) > settings.max_files:
            raise HTTPException(
                status_code=400,
                detail=f"Too many files. Maximum {settings.max_files} allowed"
            )
        
        processed_documents = []
        
        for file in files:
            try:
                if not file.filename.lower().endswith('.pdf'):
                    logger.warning(f"Skipping non-PDF file: {file.filename}")
                    continue
                
                content = await file.read()
                
                if not PDFService.validate_pdf(content):
                    logger.warning(f"Invalid PDF file: {file.filename}")
                    continue
                
                logger.info(f"Extracting text from {file.filename}")
                extracted_text = await PDFService.extract_text_from_pdf(content, file.filename)
                
                logger.info(f"Classifying {file.filename}")
                classification = await document_classifier.process(extracted_text, file.filename)
                
                logger.info(f"Extracting data from {file.filename}")
                extracted_data = await agent_router.route_and_extract(
                    classification["type"],
                    extracted_text
                )
                
                processed_documents.append({
                    "filename": file.filename,
                    "document_type": classification["type"],
                    "classification": classification,
                    "extracted_data": extracted_data,
                    "text_length": len(extracted_text)
                })
                
                logger.info(f"Successfully processed {file.filename}")
                
            except Exception as e:
                logger.error(f"Error processing {file.filename}: {str(e)}")
                continue
        
        if not processed_documents:
            raise HTTPException(
                status_code=400,
                detail="No valid documents were processed"
            )
        
        logger.info("Validating claim")
        validation_result = claim_validator.validate_claim(processed_documents)
        
        logger.info("Generating claim decision")
        claim_decision = claim_validator.generate_claim_decision(
            validation_result,
            processed_documents
        )
        
        processing_time = time.time() - start_time
        
        logger.info(f"Claim processing complete in {processing_time:.2f}s. Decision: {claim_decision['status']}")
        
        return ClaimProcessingResponse(
            documents=processed_documents,
            validation=validation_result,
            claim_decision=claim_decision,
            processing_time_seconds=round(processing_time, 2)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing claim: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing claim: {str(e)}")
