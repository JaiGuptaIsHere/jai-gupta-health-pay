import logging
from typing import List, Dict, Any
from datetime import datetime
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)

class ClaimValidator:
    """Service for validating medical claims"""
    
    def __init__(self):
        self.required_documents = ["bill", "discharge_summary", "id_card"]
        self.optional_documents = ["pharmacy_bill", "claim_form"]
    
    def validate_claim(self, processed_documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate a complete claim submission
        
        Args:
            processed_documents: List of processed documents with classification and extracted data
            
        Returns:
            dict: {
                "missing_documents": [str],
                "discrepancies": [str],
                "validation_passed": bool
            }
        """
        logger.info(f"Validating claim with {len(processed_documents)} documents")
        
        missing_docs = self._check_missing_documents(processed_documents)
        discrepancies = self._check_discrepancies(processed_documents)
        
        validation_passed = len(missing_docs) == 0 and len(discrepancies) == 0
        
        return {
            "missing_documents": missing_docs,
            "discrepancies": discrepancies,
            "validation_passed": validation_passed
        }
    
    def _check_missing_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        """Check for missing required documents"""
        present_types = set()
        
        for doc in documents:
            doc_type = doc.get("document_type") or doc.get("classification", {}).get("type")
            if doc_type:
                present_types.add(doc_type)
        
        missing = []
        for required in self.required_documents:
            if required not in present_types:
                missing.append(required)
        
        if missing:
            logger.warning(f"Missing required documents: {missing}")
        
        return missing
    
    def _check_discrepancies(self, documents: List[Dict[str, Any]]) -> List[str]:
        """Check for discrepancies across documents"""
        discrepancies = []
        
        # Extract data from each document
        extracted_data = []
        for doc in documents:
            doc_type = doc.get("document_type") or doc.get("classification", {}).get("type")
            data = doc.get("extracted_data", {})
            
            if doc_type and data:
                extracted_data.append({
                    "type": doc_type,
                    "data": data,
                    "filename": doc.get("filename", "unknown")
                })
        
        if len(extracted_data) < 2:
            # Need at least 2 documents to check for discrepancies
            return discrepancies
        
        # Check patient name consistency
        name_discrepancy = self._check_patient_names(extracted_data)
        if name_discrepancy:
            discrepancies.append(name_discrepancy)
        
        # Check date consistency
        date_discrepancies = self._check_date_consistency(extracted_data)
        discrepancies.extend(date_discrepancies)
        
        # Check amount consistency (bill vs pharmacy)
        amount_discrepancy = self._check_amount_consistency(extracted_data)
        if amount_discrepancy:
            discrepancies.append(amount_discrepancy)
        
        if discrepancies:
            logger.warning(f"Found {len(discrepancies)} discrepancies")
        
        return discrepancies
    
    def _check_patient_names(self, extracted_data: List[Dict]) -> str:
        """Check if patient names match across documents"""
        names = {}
        
        for item in extracted_data:
            patient_name = item["data"].get("patient_name")
            if patient_name and patient_name.strip():
                names[item["type"]] = patient_name.strip().lower()
        
        if len(names) < 2:
            return None
        
        # Compare all names
        name_list = list(names.values())
        base_name = name_list[0]
        
        for i, name in enumerate(name_list[1:], 1):
            similarity = self._string_similarity(base_name, name)
            
            # If similarity is less than 80%, flag as discrepancy
            if similarity < 0.8:
                doc_types = list(names.keys())
                return f"Patient name mismatch: '{names[doc_types[0]]}' in {doc_types[0]} vs '{names[doc_types[i]]}' in {doc_types[i]}"
        
        return None
    
    def _check_date_consistency(self, extracted_data: List[Dict]) -> List[str]:
        """Check date consistency across documents"""
        discrepancies = []
        
        # Extract dates from different documents
        bill_date = None
        admission_date = None
        discharge_date = None
        prescription_date = None
        
        for item in extracted_data:
            doc_type = item["type"]
            data = item["data"]
            
            if doc_type == "bill":
                bill_date = data.get("bill_date")
            elif doc_type == "discharge_summary":
                admission_date = data.get("admission_date")
                discharge_date = data.get("discharge_date")
            elif doc_type == "pharmacy_bill":
                prescription_date = data.get("prescription_date")
        
        # Check if admission date is before discharge date
        if admission_date and discharge_date:
            try:
                adm = datetime.fromisoformat(admission_date)
                dis = datetime.fromisoformat(discharge_date)
                
                if adm > dis:
                    discrepancies.append(
                        f"Admission date ({admission_date}) is after discharge date ({discharge_date})"
                    )
            except ValueError:
                pass
        
        # Check if bill date is reasonably close to discharge date
        if bill_date and discharge_date:
            try:
                bill = datetime.fromisoformat(bill_date)
                dis = datetime.fromisoformat(discharge_date)
                
                # Bill should typically be within 30 days of discharge
                diff = abs((bill - dis).days)
                if diff > 30:
                    discrepancies.append(
                        f"Bill date ({bill_date}) is {diff} days from discharge date ({discharge_date})"
                    )
            except ValueError:
                pass
        
        return discrepancies
    
    def _check_amount_consistency(self, extracted_data: List[Dict]) -> str:
        """Check if amounts are consistent (basic sanity check)"""
        bill_amount = None
        pharmacy_amount = None
        
        for item in extracted_data:
            doc_type = item["type"]
            data = item["data"]
            
            if doc_type == "bill":
                bill_amount = data.get("total_amount")
            elif doc_type == "pharmacy_bill":
                pharmacy_amount = data.get("total_amount")
        
        # Basic sanity check: amounts should be positive
        if bill_amount is not None and bill_amount < 0:
            return "Bill amount is negative"
        
        if pharmacy_amount is not None and pharmacy_amount < 0:
            return "Pharmacy bill amount is negative"
        
        # Check for unreasonably high amounts (potential data entry errors)
        if bill_amount is not None and bill_amount > 1000000:
            return f"Bill amount (${bill_amount:,.2f}) is unusually high"
        
        return None
    
    def _string_similarity(self, str1: str, str2: str) -> float:
        """Calculate similarity between two strings (0.0 to 1.0)"""
        return SequenceMatcher(None, str1, str2).ratio()
    
    def generate_claim_decision(self, validation_result: Dict[str, Any], 
                               processed_documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate final claim decision based on validation results
        
        Args:
            validation_result: Result from validate_claim()
            processed_documents: List of processed documents
            
        Returns:
            dict: {
                "status": "approved" | "rejected" | "manual_review",
                "reason": str,
                "confidence": float
            }
        """
        missing_docs = validation_result["missing_documents"]
        discrepancies = validation_result["discrepancies"]
        
        # Decision logic
        if len(missing_docs) == 0 and len(discrepancies) == 0:
            return {
                "status": "approved",
                "reason": "All required documents present and consistent",
                "confidence": 0.95
            }
        
        # Critical issues -> rejection
        critical_issues = []
        
        # Missing critical documents
        if "id_card" in missing_docs:
            critical_issues.append("Missing insurance ID card")
        
        if "bill" in missing_docs and "discharge_summary" in missing_docs:
            critical_issues.append("Missing both bill and discharge summary")
        
        # Critical discrepancies
        for disc in discrepancies:
            if "name mismatch" in disc.lower():
                critical_issues.append(disc)
        
        if critical_issues:
            return {
                "status": "rejected",
                "reason": f"Critical issues found: {'; '.join(critical_issues)}",
                "confidence": 0.9
            }
        
        # Non-critical issues -> manual review
        if len(missing_docs) > 0 or len(discrepancies) > 0:
            issues = []
            if missing_docs:
                issues.append(f"Missing documents: {', '.join(missing_docs)}")
            if discrepancies:
                issues.append(f"Discrepancies: {'; '.join(discrepancies)}")
            
            return {
                "status": "manual_review",
                "reason": f"Requires review: {'; '.join(issues)}",
                "confidence": 0.7
            }
        
        # Default to manual review if uncertain
        return {
            "status": "manual_review",
            "reason": "Unable to automatically determine claim status",
            "confidence": 0.5
        }

# Singleton
claim_validator = ClaimValidator()