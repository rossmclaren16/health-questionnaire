# ARCHITECTURE & WORKFLOW

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     FRONTEND (React)                        │
│                    Port 3453                                │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  • File Upload Component                            │  │
│  │  • PDF File Drag & Drop                             │  │
│  │  • Results Display                                  │  │
│  │  • Recharts Bar Graph                              │  │
│  │  • Loading Spinner                                 │  │
│  └─────────────────────────────────────────────────────┘  │
│                          ↕                                  │
│                    REST API (Axios)                         │
│                          ↕                                  │
└─────────────────────────────────────────────────────────────┘
                           ↕
                    HTTP POST /process-questionnaire
                    multipart/form-data (PDF file)
                           ↕
┌─────────────────────────────────────────────────────────────┐
│                     BACKEND (FastAPI)                       │
│                    Port 7865                                │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  📥 File Endpoint                                   │  │
│  │  └─ Receive PDF file from frontend                 │  │
│  └─────────────────────────────────────────────────────┘  │
│                          ↓                                  │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  🔍 OCR Processing (ocr_client.py)                 │  │
│  │  └─ Extract text with pdfplumber                   │  │
│  │  └─ Tesseract OCR fallback for scanned PDFs        │  │
│  └─────────────────────────────────────────────────────┘  │
│                          ↓                                  │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  📊 Data Processing (questionnaire_processor.py)   │  │
│  │  └─ Parse OCR text                                 │  │
│  │  └─ Extract scores by section                      │  │
│  │  └─ Calculate totals (sum)                         │  │
│  │  └─ Format for chart display                       │  │
│  └─────────────────────────────────────────────────────┘  │
│                          ↓                                  │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  📤 Response Endpoint                              │  │
│  │  └─ Send JSON results to frontend                  │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                           ↕
                    HTTP 200 JSON Response
                  (section_totals, chart_data)
                           ↕
┌─────────────────────────────────────────────────────────────┐
│                   LOCAL PROCESSING                          │
│              pdfplumber + Tesseract OCR                     │
│  • Text extraction from PDFs                               │
│  • Runs on local machine                                   │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. User Uploads PDF
```
User Browser → React Component → FileUpload Handler
```

### 2. File Sent to Backend
```
POST /process-questionnaire
multipart/form-data {
  file: <Binary PDF Content>
}
```

### 3. Backend Processes PDF
```
FastAPI Endpoint
  ↓
Extract bytes from upload
  ↓
Send to pdfplumber for text extraction
  ↓
Receive extracted text
  ↓
Parse text for scores and sections
```

### 4. Processing Logic
```
Raw OCR Text
  ↓
Identify Sections:
  • IMMUNITY
  • AUTOIMMUNITY
  • ALLERGIES
  • ADRENALS
  • BONES
  ↓
Extract Scores (1-10 scale)
  ↓
Group by Section
  ↓
Calculate Sum per Section
  ↓
Format for Chart (Recharts)
```

### 5. Response Sent to Frontend
```
HTTP 200 JSON {
  "section_totals": {
    "IMMUNITY": 45,
    "AUTOIMMUNITY": 38,
    ...
  },
  "charts_data": [
    {"name": "IMMUNITY", "score": 45},
    ...
  ],
  "total_all_sections": 215,
  "scores_by_section": {...}
}
```

### 6. Frontend Displays Results
```
ResultsDisplay Component
  ↓
Render Summary Card (Total Score)
  ↓
Render Bar Chart (Recharts)
  ↓
Render Section Cards (Detailed)
  ↓
Optional: Raw JSON viewer
```

## Component Communication

### Frontend Components
- **App.jsx** (Main)
  - State: results, loading, error, apiReady
  - Handles file upload flow
  - Manages API calls
  
- **FileUpload.js**
  - Receives: onFileUpload callback, disabled state
  - Handles: drag-drop, click-to-browse
  - Emits: file object

- **ResultsDisplay.js**
  - Receives: processed data
  - Renders: bar chart, summary cards, details
  - Uses: Recharts library

- **LoadingSpinner.js**
  - Simple spinner overlay
  - Shows during processing

### Backend Modules
- **main.py**
  - FastAPI app setup
  - CORS configuration
  - Endpoint handlers
  - Error handling

- **ocr_client.py**
  - pdfplumber text extraction
  - Tesseract OCR fallback
  - Response parsing

- **questionnaire_processor.py**
  - Text parsing logic
  - Section identification
  - Score extraction
  - Chart data formatting

- **config.py**
  - Environment variables
  - Settings management

## Technologies Used

### Frontend
- **React 18**: UI framework
- **Recharts**: Chart visualization
- **Axios**: HTTP client
- **CSS3**: Styling with gradients & animations

### Backend
- **FastAPI**: Web framework
- **Uvicorn**: ASGI server
- **Python 3.8+**: Runtime
- **Pydantic**: Data validation
- **CORS**: Cross-origin support

### External
- **pdfplumber**: PDF text extraction library
- **Tesseract OCR**: Fallback for scanned/image-based PDFs

## Key Design Decisions

1. **Local OCR** vs Cloud
   - pdfplumber chosen for simplicity and zero external dependencies
   - Tesseract fallback for scanned PDFs

2. **In-Memory Processing**
   - No database
   - Stateless API
   - Suitable for one-off analyses

3. **Bar Chart Display**
   - Simple, clear visualization
   - Recharts for React integration
   - Color-coded sections

4. **1-10 Scoring**
   - Flexible parsing
   - Sum aggregation (easy to modify to average/etc)
   - Clear scoring semantics

## Scalability Notes

- **Current**: Single-user, synchronous processing
- **Bottleneck**: Large scanned PDFs (Tesseract is slower)
- **To Scale**:
  - Add request queuing (Celery/RQ)
  - Implement job tracking
  - Add result caching
  - Use PostgreSQL for persistence
  - Add WebSocket for real-time updates

## Security Considerations

- ✅ CORS configured (frontend-only origin)
- ✅ File type validation (PDF only)
- ✅ API key in environment (not hardcoded)
- ⚠️ No authentication on endpoints (add if needed)
- ⚠️ No rate limiting (add for production)
- ⚠️ No file size limits enforced (add max size check)

---

**Last Updated**: 2026-03-23
