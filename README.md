# SuperClaims - AI-Powered Medical Claims Processing System

## 📋 Table of Contents
- [Project Overview](#project-overview)
- [Folder Structure](#folder-structure)
- [Architecture](#architecture)
- [Setup Instructions](#setup-instructions)
- [API Endpoints](#api-endpoints)
- [AI Tools Used](#ai-tools-used)
- [Prompt Examples](#prompt-examples)
- [Sample Request/Response](#sample-requestresponse)
- [Testing Guide](#testing-guide)
- [Limitations & Future Improvements](#limitations--future-improvements)

---

## 🎯 Project Overview

SuperClaims is a FastAPI-based backend system that uses LLM-powered agents to automatically process medical insurance claims. The system accepts multiple PDF documents (bills, discharge summaries, insurance ID cards), extracts structured data, validates consistency, and generates automated claim decisions.

**Key Features:**
- Multi-document PDF processing
- AI-powered document classification
- Specialized extraction agents for different document types
- Cross-document validation
- Automated claim approval/rejection/manual review decisions

---

## 📁 Folder Structure

```
superclaims/
├── app/
│   ├── __init__.py                 # App package initializer
│   ├── main.py                     # FastAPI application & endpoints
│   ├── config.py                   # Configuration & environment variables
│   │
│   ├── api/
│   │   ├── __init__.py             # API package initializer
│   │   └── routes.py               # API route definitions (if separated)
│   │
│   ├── agents/
│   │   ├── __init__.py             # Agents package initializer
│   │   ├── base_agent.py           # Base agent class with common functionality
│   │   ├── classifier.py           # Document classification agent
│   │   ├── bill_agent.py           # Hospital bill extraction agent
│   │   ├── discharge_agent.py      # Discharge summary extraction agent
│   │   ├── id_agent.py             # Insurance ID card extraction agent
│   │   ├── pharmacy_agent.py       # Pharmacy bill extraction agent
│   │   └── agent_router.py         # Routes documents to appropriate agents
│   │
│   ├── services/
│   │   ├── __init__.py             # Services package initializer
│   │   ├── pdf_service.py          # PDF text extraction service
│   │   ├── llm_service.py          # LLM provider abstraction (OpenAI/Anthropic)
│   │   └── validator.py            # Claim validation & decision logic
│   │
│   └── models/
│       ├── __init__.py             # Models package initializer
│       └── schemas.py              # Pydantic models for request/response
│
├── tests/
│   ├── __init__.py                 # Tests package initializer
│   └── test_api.py                 # API endpoint tests
│
├── sample_data/
│   └── (sample PDFs for testing)   # Sample medical documents
│
├── .env                            # Environment variables (not in git)
├── .env.example                    # Example environment variables template
├── .gitignore                      # Git ignore rules
├── requirements.txt                # Python dependencies
├── run.py                          # Application entry point
└── README.md                       # This file
```

### **Role of Each Component**

**Core Application:**
- `app/main.py` - FastAPI app initialization, CORS, route registration, all endpoints
- `app/config.py` - Loads environment variables, manages configuration settings

**Agents (AI Processing):**
- `base_agent.py` - Abstract base class with LLM calling & JSON parsing
- `classifier.py` - Identifies document type (bill, discharge, ID, etc.)
- `bill_agent.py` - Extracts patient name, amounts, dates from bills
- `discharge_agent.py` - Extracts diagnosis, procedures, medications
- `id_agent.py` - Extracts policy numbers, coverage details
- `pharmacy_agent.py` - Extracts prescriptions, medications
- `agent_router.py` - Dispatches documents to correct agent based on type

**Services (Business Logic):**
- `pdf_service.py` - PDF validation & text extraction (pdfplumber + PyPDF2)
- `llm_service.py` - Unified interface for OpenAI/Anthropic APIs
- `validator.py` - Cross-document validation, missing docs, discrepancy detection

**Models:**
- `schemas.py` - Pydantic models for type-safe request/response validation

---

## 🏗️ Architecture

### **High-Level Architecture**

```
┌─────────────┐
│   Client    │
│  (Upload)   │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────┐
│         FastAPI Application             │
│  POST /process-claim (main endpoint)    │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│      PDF Service (Text Extraction)      │
│  • pdfplumber (primary)                 │
│  • PyPDF2 (fallback)                    │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│    Document Classifier (LLM Agent)      │
│  Identifies: bill, discharge, id_card,  │
│  pharmacy_bill, claim_form, other       │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│         Agent Router                    │
│  Routes to appropriate extraction agent │
└──────┬──────────────────────────────────┘
       │
       ├──► BillAgent (amounts, dates)
       ├──► DischargeAgent (diagnosis, procedures)
       ├──► IDAgent (policy, coverage)
       └──► PharmacyAgent (medications)
       │
       ▼
┌─────────────────────────────────────────┐
│       Validation Service                │
│  • Check missing documents              │
│  • Cross-check patient names            │
│  • Validate date consistency            │
│  • Verify amount sanity                 │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│       Decision Engine                   │
│  • Approved (all good)                  │
│  • Rejected (critical issues)           │
│  • Manual Review (minor issues)         │
└──────┬──────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────┐
│      JSON Response to Client            │
│  { documents, validation, decision }    │
└─────────────────────────────────────────┘
```

### **Data Flow**

1. **Input:** Multiple PDF files uploaded
2. **Text Extraction:** PDFs → Raw text using pdfplumber/PyPDF2
3. **Classification:** Text → Document type using LLM
4. **Extraction:** Text → Structured JSON using specialized agents
5. **Validation:** Cross-document consistency checks
6. **Decision:** Approved/Rejected/Manual Review based on validation

### **Agent System Design**

Each agent follows a consistent pattern:
```python
class SpecializedAgent(BaseAgent):
    def __init__(self):
        super().__init__("AgentName")
    
    async def process(self, text: str) -> dict:
        # 1. Craft prompt with system + user message
        # 2. Call LLM with JSON mode
        # 3. Parse and validate response
        # 4. Return structured data
```

---

## 🚀 Setup Instructions

### **Prerequisites**
- Python 3.10 or higher
- OpenAI API key (or Anthropic Claude API key)
- Git (optional)

### **Step 1: Clone or Download the Project**
```bash
git clone <repository-url>
cd superclaims
```

### **Step 2: Create Virtual Environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### **Step 3: Install Dependencies**
```bash
pip install -r requirements.txt
```

### **Step 4: Configure Environment Variables**
```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your API keys
# Windows: notepad .env
# Mac/Linux: nano .env
```

**.env file should contain:**
```env
OPENAI_API_KEY=sk-your-openai-api-key-here
ANTHROPIC_API_KEY=your-anthropic-key-here-optional

LLM_PROVIDER=openai
MODEL_NAME=gpt-4-turbo-preview

APP_NAME=SuperClaims
DEBUG=True
HOST=0.0.0.0
PORT=8000

MAX_FILE_SIZE_MB=10
MAX_FILES=10
```

### **Step 5: Run the Application**
```bash
python run.py
```

The server will start at `http://localhost:8000`

### **Step 6: Access Interactive API Documentation**
Open in browser:
```
http://localhost:8000/docs
```

---

## 🔌 API Endpoints

### **1. GET /** - Root Endpoint
**Description:** Welcome message and health check

**Response:**
```json
{
  "message": "SuperClaims API",
  "status": "running",
  "version": "1.0.0"
}
```

---

### **2. GET /health** - Health Check
**Description:** Verify service is healthy

**Response:**
```json
{
  "status": "healthy"
}
```

---

### **3. POST /api/v1/test-pdf-extraction** - Test PDF Text Extraction
**Description:** Upload a PDF and get extracted raw text

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: file (PDF)

**Response:**
```json
{
  "filename": "document.pdf",
  "text_length": 1234,
  "extracted_text": "First 500 chars...",
  "full_text": "Complete text..."
}
```

**Use Case:** Debug PDF extraction issues

---

### **4. POST /api/v1/test-classification** - Test Document Classification
**Description:** Upload a PDF and see how it's classified

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: file (PDF)

**Response:**
```json
{
  "filename": "bill.pdf",
  "classification": {
    "type": "bill",
    "confidence": 0.95,
    "reasoning": "Document contains billing items and amounts"
  },
  "text_preview": "INVOICE..."
}
```

**Use Case:** Test if classifier correctly identifies document types

---

### **5. POST /api/v1/test-full-extraction** - Test Single Document Pipeline
**Description:** Full pipeline for a single document: extract → classify → extract data

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: file (PDF)

**Response:**
```json
{
  "filename": "hospital_bill.pdf",
  "classification": {
    "type": "bill",
    "confidence": 0.95,
    "reasoning": "Medical bill structure detected"
  },
  "extracted_data": {
    "patient_name": "John Doe",
    "hospital_name": "General Hospital",
    "bill_date": "2024-01-15",
    "total_amount": 15000.00,
    "currency": "USD",
    "items": [
      {"description": "Room charges", "amount": 5000.00},
      {"description": "Surgery", "amount": 10000.00}
    ],
    "bill_number": "INV-12345",
    "patient_id": "PT-789"
  }
}
```

**Use Case:** Test individual agent extraction quality

---

### **6. POST /process-claim** - Main Claims Processing Endpoint ⭐
**Description:** Complete claims processing with multiple documents

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: files[] (multiple PDFs)

**Response:**
```json
{
  "documents": [
    {
      "filename": "bill.pdf",
      "document_type": "bill",
      "classification": {
        "type": "bill",
        "confidence": 0.95,
        "reasoning": "Hospital invoice structure"
      },
      "extracted_data": {
        "patient_name": "John Doe",
        "hospital_name": "General Hospital",
        "bill_date": "2024-01-15",
        "total_amount": 15000.00,
        "currency": "USD",
        "items": [...]
      },
      "text_length": 1234
    },
    {
      "filename": "discharge.pdf",
      "document_type": "discharge_summary",
      "classification": {...},
      "extracted_data": {
        "patient_name": "John Doe",
        "admission_date": "2024-01-10",
        "discharge_date": "2024-01-15",
        "diagnosis": "Appendicitis",
        "doctor_name": "Dr. Sarah Smith",
        "hospital_name": "General Hospital",
        "procedures": ["Emergency appendectomy"],
        "medications": ["Antibiotics", "Pain medication"]
      }
    },
    {
      "filename": "id_card.pdf",
      "document_type": "id_card",
      "classification": {...},
      "extracted_data": {
        "policy_number": "ABC123456",
        "patient_name": "John Doe",
        "date_of_birth": "1990-01-01",
        "insurance_provider": "Blue Cross",
        "coverage_type": "PPO",
        "effective_date": "2023-01-01"
      }
    }
  ],
  "validation": {
    "missing_documents": [],
    "discrepancies": [],
    "validation_passed": true
  },
  "claim_decision": {
    "status": "approved",
    "reason": "All required documents present and consistent",
    "confidence": 0.95
  },
  "processing_time_seconds": 12.34
}
```

**Validation Checks:**
1. **Missing Documents:** Flags if bill, discharge_summary, or id_card is missing
2. **Patient Name Consistency:** Checks if names match across documents (80% fuzzy match)
3. **Date Logic:** 
   - Admission date must be before discharge date
   - Bill date should be within 30 days of discharge
4. **Amount Sanity:** No negative or extremely high amounts

**Decision Logic:**
- **Approved:** All required docs present, no discrepancies
- **Rejected:** Missing ID card OR patient name mismatch
- **Manual Review:** Missing optional docs OR minor date discrepancies

**Use Case:** Production endpoint for claim processing

---

## 🤖 AI Tools Used

### **Development Assistance**
- **Claude (Anthropic)** - Used for:
  - Architecture design and planning
  - Code generation for agents and services
  - Prompt engineering guidance
  - Documentation generation
  - Debugging and optimization suggestions

### **LLM Providers (Runtime)**
- **OpenAI GPT-4** - Primary LLM for:
  - Document classification
  - Structured data extraction
  - JSON response generation
  
- **Anthropic Claude** (Optional) - Alternative LLM provider
  - Can be switched via `LLM_PROVIDER=anthropic` in .env

### **How AI Assisted Development**

1. **Architecture Design:** 
   - Claude helped design the agent-based architecture
   - Suggested separation of concerns (services, agents, validators)

2. **Code Generation:**
   - Generated boilerplate for FastAPI endpoints
   - Created agent classes with consistent patterns
   - Built validation logic with edge case handling

3. **Prompt Engineering:**
   - Designed effective system and user prompts for each agent
   - Optimized for JSON output reliability
   - Added reasoning explanations for transparency

4. **Error Handling:**
   - Suggested robust error handling patterns
   - Added fallback mechanisms for PDF extraction
   - Implemented validation safeguards

5. **Documentation:**
   - Generated comprehensive README
   - Created clear API documentation
   - Added inline code comments

---

## 📝 Prompt Examples

### **Prompt 1: Document Classification**

**System Prompt:**
```
You are a medical document classification expert. 
Your job is to classify medical claim documents into one of these categories:
- bill: Hospital bills, medical bills, invoices
- discharge_summary: Hospital discharge summaries, medical reports
- id_card: Insurance ID cards, policy cards, member cards
- pharmacy_bill: Pharmacy receipts, prescription bills
- claim_form: Insurance claim forms, reimbursement forms
- other: Any document that doesn't fit the above categories

Respond ONLY with valid JSON. No additional text or explanation outside the JSON.
```

**User Prompt:**
```
Classify this medical document.

Filename hint: hospital_invoice.pdf

Document text (first 2000 characters):
GENERAL HOSPITAL
INVOICE #12345

Patient: John Doe
Date: January 15, 2024

Room Charges: $5,000
Surgery: $10,000
Total: $15,000

Analyze the content and classify it into one of these types:
- bill
- discharge_summary
- id_card
- pharmacy_bill
- claim_form
- other

Respond with JSON in this exact format:
{
  "type": "one_of_the_types_above",
  "confidence": 0.95,
  "reasoning": "Brief explanation of why this classification"
}
```

**Expected Response:**
```json
{
  "type": "bill",
  "confidence": 0.98,
  "reasoning": "Document contains invoice number, billing items with amounts, and hospital header indicating this is a medical bill"
}
```

---

### **Prompt 2: Bill Data Extraction**

**System Prompt:**
```
You are a medical billing expert. Extract structured data from medical bills.
Always respond with valid JSON only. Use null for missing values.
```

**User Prompt:**
```
Extract all relevant information from this medical bill.

Bill text:
GENERAL HOSPITAL
Invoice #12345

Patient: John Doe
Patient ID: PT-789
Date: January 15, 2024

Room Charges: $5,000
Surgery Fee: $10,000
Medication: $500

Total Amount Due: $15,500

Extract and return JSON in this exact format:
{
  "patient_name": "patient full name or null",
  "hospital_name": "hospital/clinic name or null",
  "bill_date": "YYYY-MM-DD or null",
  "total_amount": 0.0,
  "currency": "USD",
  "items": [
    {"description": "service/item name", "amount": 0.0}
  ],
  "bill_number": "invoice/bill number or null",
  "patient_id": "patient ID if present or null"
}

Important:
- Extract ALL line items if present
- Use null for missing fields
- Format dates as YYYY-MM-DD
- Extract numbers as floats (no currency symbols)
```

**Expected Response:**
```json
{
  "patient_name": "John Doe",
  "hospital_name": "General Hospital",
  "bill_date": "2024-01-15",
  "total_amount": 15500.0,
  "currency": "USD",
  "items": [
    {"description": "Room Charges", "amount": 5000.0},
    {"description": "Surgery Fee", "amount": 10000.0},
    {"description": "Medication", "amount": 500.0}
  ],
  "bill_number": "12345",
  "patient_id": "PT-789"
}
```

---

### **Prompt 3: Discharge Summary Extraction**

**System Prompt:**
```
You are a medical records expert. Extract structured data from discharge summaries.
Always respond with valid JSON only. Use null for missing values.
```

**User Prompt:**
```
Extract all relevant information from this discharge summary.

Discharge summary text:
DISCHARGE SUMMARY

Patient: John Doe
Patient ID: PT-789
Admission Date: January 10, 2024
Discharge Date: January 15, 2024

Primary Diagnosis: Acute Appendicitis
Secondary Diagnoses: Hypertension

Attending Physician: Dr. Sarah Smith
Hospital: General Hospital

Procedures Performed:
- Emergency appendectomy
- Post-operative monitoring

Medications Prescribed:
- Antibiotics (Amoxicillin)
- Pain medication (Ibuprofen)

Extract and return JSON in this exact format:
{
  "patient_name": "patient full name or null",
  "admission_date": "YYYY-MM-DD or null",
  "discharge_date": "YYYY-MM-DD or null",
  "diagnosis": "primary diagnosis or null",
  "secondary_diagnoses": ["list of secondary diagnoses or empty array"],
  "doctor_name": "attending doctor name or null",
  "hospital_name": "hospital name or null",
  "procedures": ["list of procedures performed or empty array"],
  "medications": ["list of medications prescribed or empty array"],
  "patient_id": "patient ID if present or null"
}

Important:
- Format dates as YYYY-MM-DD
- Extract all diagnoses, procedures, and medications
- Use null for missing fields
```

**Expected Response:**
```json
{
  "patient_name": "John Doe",
  "admission_date": "2024-01-10",
  "discharge_date": "2024-01-15",
  "diagnosis": "Acute Appendicitis",
  "secondary_diagnoses": ["Hypertension"],
  "doctor_name": "Dr. Sarah Smith",
  "hospital_name": "General Hospital",
  "procedures": [
    "Emergency appendectomy",
    "Post-operative monitoring"
  ],
  "medications": [
    "Antibiotics (Amoxicillin)",
    "Pain medication (Ibuprofen)"
  ],
  "patient_id": "PT-789"
}
```

---

## 📊 Sample Request/Response

### **Using cURL (Command Line)**

```bash
curl -X POST "http://localhost:8000/process-claim" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "files=@hospital_bill.pdf" \
  -F "files=@discharge_summary.pdf" \
  -F "files=@insurance_id.pdf"
```

### **Using Python requests**

```python
import requests

url = "http://localhost:8000/process-claim"

files = [
    ('files', open('hospital_bill.pdf', 'rb')),
    ('files', open('discharge_summary.pdf', 'rb')),
    ('files', open('insurance_id.pdf', 'rb'))
]

response = requests.post(url, files=files)
print(response.json())
```

### **Using JavaScript (Fetch API)**

```javascript
const formData = new FormData();
formData.append('files', billFile);
formData.append('files', dischargeFile);
formData.append('files', idCardFile);

fetch('http://localhost:8000/process-claim', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

---

## 🧪 Testing Guide

### **Manual Testing via Swagger UI**

1. Start the server: `python run.py`
2. Open browser: `http://localhost:8000/docs`
3. Test endpoints in this order:

**Step 1:** Test PDF extraction
- Endpoint: `POST /api/v1/test-pdf-extraction`
- Upload any PDF
- Verify text is extracted

**Step 2:** Test classification
- Endpoint: `POST /api/v1/test-classification`
- Upload a medical bill PDF
- Verify it's classified as "bill"

**Step 3:** Test full extraction
- Endpoint: `POST /api/v1/test-full-extraction`
- Upload a medical bill PDF
- Verify structured data is extracted

**Step 4:** Test complete claim processing
- Endpoint: `POST /process-claim`
- Upload 3 PDFs (bill, discharge, ID card)
- Verify full response with validation

### **Test Scenarios**

**Scenario 1: Approved Claim**
- Upload: Bill + Discharge + ID Card (all with matching patient names)
- Expected: `"status": "approved"`

**Scenario 2: Rejected - Missing ID**
- Upload: Bill + Discharge (no ID card)
- Expected: `"status": "rejected"`, missing ID card

**Scenario 3: Rejected - Name Mismatch**
- Upload: Bill (John Doe) + Discharge (Jane Smith) + ID (John Doe)
- Expected: `"status": "rejected"`, name mismatch

**Scenario 4: Manual Review - Date Issue**
- Upload: Bill dated 60 days after discharge
- Expected: `"status": "manual_review"`, date discrepancy

---

## ⚠️ Limitations & Future Improvements

### **Current Limitations**

1. **Image-based PDFs:** Scanned PDFs without text layer won't extract properly
   - Solution: Add OCR (Tesseract, AWS Textract)

2. **LLM Costs:** Each request makes multiple LLM calls
   - Solution: Add caching, use smaller models for classification

3. **Single Language:** Only supports English
   - Solution: Add multi-language support with language detection

4. **No Database:** Doesn't persist claim history
   - Solution: Add PostgreSQL/MongoDB for storage

5. **Synchronous Processing:** Processes files sequentially
   - Solution: Add async task queue (Celery, Redis)

### **Future Improvements**

**Technical:**
- [ ] Add Redis caching for LLM responses
- [ ] Implement LangGraph for visual workflow orchestration
- [ ] Add database (PostgreSQL) for claim history
- [ ] Implement async task processing with Celery
- [ ] Add OCR support for scanned documents
- [ ] Implement rate limiting and authentication

**Features:**
- [ ] Email notifications for claim decisions
- [ ] Admin dashboard for claim review
- [ ] Bulk claim processing
- [ ] Document templates for common claim types
- [ ] Integration with insurance provider APIs
- [ ] Support for additional document types (lab reports, prescriptions)

**Monitoring:**
- [ ] Add Prometheus metrics
- [ ] Implement structured logging
- [ ] Error tracking (Sentry)
- [ ] Performance monitoring (New Relic, DataDog)

---

## 📄 License

This project was created as part of a backend developer assignment.

---

## 👤 Author

Jai Gupta

---

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- Anthropic for Claude API
- FastAPI framework
- pdfplumber and PyPDF2 libraries
