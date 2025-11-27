from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict, Any
from datetime import date

class DocumentType(BaseModel):
    type: Literal["bill", "discharge_summary", "id_card", "pharmacy_bill", "claim_form", "other"]
    confidence: float = Field(ge=0.0, le=1.0)

class ClassificationResult(BaseModel):
    type: str
    confidence: float
    reasoning: str

class ProcessedDocument(BaseModel):
    filename: str
    document_type: str
    classification: ClassificationResult
    extracted_data: Dict[str, Any]
    text_length: Optional[int] = None

class ValidationResult(BaseModel):
    missing_documents: List[str] = []
    discrepancies: List[str] = []
    validation_passed: bool

class ClaimDecision(BaseModel):
    status: Literal["approved", "rejected", "manual_review"]
    reason: str
    confidence: Optional[float] = None

class ClaimProcessingResponse(BaseModel):
    documents: List[ProcessedDocument]
    validation: ValidationResult
    claim_decision: ClaimDecision
    processing_time_seconds: Optional[float] = None