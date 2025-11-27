import logging
from typing import Optional
import PyPDF2
import pdfplumber
from io import BytesIO

logger = logging.getLogger(__name__)

class PDFService:
    """Service for extracting text from PDF files"""
    
    @staticmethod
    async def extract_text_from_pdf(file_content: bytes, filename: str) -> str:
        """
        Extract text from PDF using multiple methods for robustness.
        
        Args:
            file_content: PDF file content as bytes
            filename: Name of the file (for logging)
            
        Returns:
            Extracted text as string
        """
        try:
            # Method 1: Try pdfplumber first (better for complex layouts)
            text = PDFService._extract_with_pdfplumber(file_content)
            
            if text and len(text.strip()) > 50:  # Reasonable amount of text
                logger.info(f"Successfully extracted text from {filename} using pdfplumber")
                return text
            
            # Method 2: Fallback to PyPDF2
            logger.warning(f"pdfplumber extracted minimal text, trying PyPDF2 for {filename}")
            text = PDFService._extract_with_pypdf2(file_content)
            
            if text and len(text.strip()) > 20:
                logger.info(f"Successfully extracted text from {filename} using PyPDF2")
                return text
            
            # If both fail
            logger.error(f"Failed to extract meaningful text from {filename}")
            return ""
            
        except Exception as e:
            logger.error(f"Error extracting text from {filename}: {str(e)}")
            raise
    
    @staticmethod
    def _extract_with_pdfplumber(file_content: bytes) -> str:
        """Extract text using pdfplumber (better for tables and complex layouts)"""
        try:
            pdf_file = BytesIO(file_content)
            text_parts = []
            
            with pdfplumber.open(pdf_file) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(f"\n--- Page {page_num} ---\n")
                        text_parts.append(page_text)
            
            return "\n".join(text_parts)
        except Exception as e:
            logger.warning(f"pdfplumber extraction failed: {str(e)}")
            return ""
    
    @staticmethod
    def _extract_with_pypdf2(file_content: bytes) -> str:
        """Extract text using PyPDF2 (fallback method)"""
        try:
            pdf_file = BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text_parts = []
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(f"\n--- Page {page_num} ---\n")
                    text_parts.append(page_text)
            
            return "\n".join(text_parts)
        except Exception as e:
            logger.warning(f"PyPDF2 extraction failed: {str(e)}")
            return ""
    
    @staticmethod
    def validate_pdf(file_content: bytes) -> bool:
        """
        Validate if the file is a valid PDF
        
        Args:
            file_content: File content as bytes
            
        Returns:
            True if valid PDF, False otherwise
        """
        try:
            pdf_file = BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            # Try to access the first page
            _ = len(pdf_reader.pages)
            return True
        except Exception as e:
            logger.error(f"PDF validation failed: {str(e)}")
            return False