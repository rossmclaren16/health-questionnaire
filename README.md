# Health Questionnaire Analyzer

A full-stack application for processing PDF health questionnaires and visualizing results with interactive charts. **Production-ready** with Docker/Nginx containerization.

## ⚡ Quick Start

### Prerequisites
- Docker & Docker Compose installed

### 1. Launch Application
**Windows (PowerShell)**:
```powershell
.\Launch-NNC-Q.ps1
```

**Linux/macOS**:
```bash
docker-compose up --build -d
```

The app will be available at **http://localhost:3453** (opens automatically on Windows).

---

## Features

- 📄 **PDF Upload**: Drag-and-drop questionnaire upload
- 🔍 **OCR Processing**: pdfplumber for text extraction with Tesseract OCR fallback
- 📊 **Interactive Charts**: Recharts bar graphs with color-coded thresholds
- ⚡ **Real-time Results**: Instant visualization of health scores
- 📑 **PDF Reports**: Single-page professional reports with bar charts
- 🎨 **Modern UI**: React/Vite with gradient design
- 🔄 **Auto-Restart**: Containers auto-recover on failure
- 🏥 **Gender Detection**: Auto-detect or manually select Female/Male

---

## Architecture

```
┌─────────────────────┐
│    Browser (3453)   │
└──────────┬──────────┘
           │
      ┌────▼────┐
      │  Nginx  │ Reverse Proxy
      │ Proxy   │ Route API calls
      └────┬────┘
           │
    ┌──────┴──────┐
    │             │
┌───▼────┐   ┌───▼─────┐
│Frontend │   │ Backend │
│(Vite)  │   │(FastAPI)│
└────────┘   └───┬─────┘
                 │
           ┌─────▼─────┐
           │ pdfplumber│
           │(Local)    │
           │+ Tesseract│
           └───────────┘
```

---

## Project Structure

```
health-questionnaire/
├── backend/
│   ├── main.py                    # FastAPI application
│   ├── config.py                  # Configuration (settings)
│   ├── ocr_client.py              # PDF text extraction (pdfplumber)
│   ├── questionnaire_processor.py # Scoring & parsing logic
│   ├── pdf_generator.py           # PDF report generation
│   ├── requirements.txt           # Python dependencies
│   ├── Dockerfile                 # Backend container
│   ├── .env                       # API credentials (git-ignored)
│   └── .env.example               # Template
├── frontend/
│   ├── src/
│   │   ├── App.jsx                # Main container
│   │   ├── App.css
│   │   ├── main.jsx
│   │   ├── index.css
│   │   └── components/
│   │       ├── FileUpload.jsx      # Upload form
│   │       ├── ResultsDisplay.jsx  # Charts & PDF panel
│   │       └── LoadingSpinner.jsx
│   ├── public/index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── Dockerfile                 # Frontend container
│   └── .env.example
├── nginx.conf                     # Reverse proxy configuration
├── docker-compose.yml             # Multi-container orchestration
├── Launch-NNC-Q.ps1              # Windows launcher script
├── README.md                      # This file
├── PROJECT_STATUS.md              # Detailed project status
├── TODO.md                        # Roadmap & feature tracking
└── results/                       # Generated PDFs (persistent)
```

---

## Usage

### Via Browser (Recommended)

1. **Upload PDF**: Drag-and-drop into the upload area (or click to browse)
2. **Select Gender** (optional): Auto-detect, Female, or Male
3. **Process**: Click "Process Questionnaire" — takes 5-15 seconds
4. **View Results**:
   - Total score summary
   - Interactive bar chart with color-coded thresholds
   - Detailed breakdown by section
5. **Export PDF**:
   - Click "View PDF" to open in browser tab
   - Click "Download PDF" to save to your computer
6. **Process Another**: Click "Process Another File" to start over

### API Endpoints

All endpoints are accessed through Nginx on port 3453.

```bash
# Health check (see OCR status)
curl http://localhost:3453/health

# Upload & process questionnaire
curl -X POST http://localhost:3453/process-questionnaire \
  -F "file=@questionnaire.pdf" \
  -F "gender=female"

# Get available sections
curl http://localhost:3453/sections?gender=female

# View generated PDFs
curl http://localhost:3453/results/Isobel_Noonan_Graph.pdf
```

### Swagger Documentation

Interactive API docs available at: **http://localhost:3453/docs**

---

## Configuration

### Backend (.env file)
Located in `backend/.env`:
```
BACKEND_PORT=7865
FRONTEND_ORIGIN=http://localhost:3453
```

### Frontend
Environment variables in `frontend/.env`:
```
VITE_API_URL=http://localhost:7865
```
(Note: In Docker, this is handled via Nginx proxy)

---

## Docker Deployment

### Start Services
```bash
docker-compose up --build -d
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f nginx
```

### Stop Services
```bash
docker-compose down
```

### Rebuild (e.g., after code changes)
```bash
docker-compose up --build -d
```

---

## Local Development (Without Docker)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate (Windows)
pip install -r requirements.txt
python main.py  # Runs on localhost:7865
```

### Frontend
```bash
cd frontend
npm install
npm run dev  # Runs on localhost:3453 with Vite dev server
```

---

---

## Questionnaire Sections

The application processes questionnaires with assessment areas:
- **IMMUNITY**: Overall immune system health
- **AUTOIMMUNITY**: Autoimmune condition indicators
- **ALLERGIES**: Allergy and sensitivity assessment
- **ADRENALS**: Adrenal gland function
- **BONES**: Bone health and density

Each section uses a **0-50 scale** for scoring with color-coded thresholds:
- 🟢 **Green (0–13)**: Low risk
- 🟡 **Amber (14–24)**: Moderate risk
- 🔴 **Red (25–50)**: High risk

---

## Performance

- **OCR Processing**: 5-15 seconds depending on PDF size
- **Maximum PDF Size**: 10 MB recommended
- **App Startup**: ~15-25 seconds (first launch)
- **Subsequent Launches**: ~5-10 seconds
- **PDF Report Generation**: <1 second

---

## Troubleshooting

### "Cannot connect to backend API"
**Cause**: Backend service not responding  
**Solution**:
- Verify all containers are running: `docker ps`
- Check container logs: `docker logs health-questionnaire-backend`
- Ensure `.env` file exists in `backend/` folder with API key set
- Restart: `docker-compose restart`

- Restart: `docker-compose restart`

### "Error processing questionnaire"
**Cause**: PDF format issues or processing errors  
**Solution**:
- Ensure PDF contains readable text (not image scan)gs health-questionnaire-backend`

### "PDF download creates .url shortcut"
**Solution**: Use "Download PDF" button instead of dragging from link. Downloaded file will be actual PDF.

### "Application slow to start"
**Solution**: First launch is slower (~15-25s) due to Docker build. Subsequent starts are faster (~5-10s).

### "Port 3453 already in use"
**Solution**:
```bash
# Find process using port
lsof -i :3453  # macOS/Linux
netstat -ano | findstr :3453  # Windows

# Kill process or change docker-compose port mapping
```

---

## Advanced

### Adding New Assessment Sections

Edit `backend/questionnaire_processor.py`:
```python
COMMON_SECTIONS = [
    "IMMUNITY",
    "AUTOIMMUNITY", 
    "ALLERGIES",
    "ADRENALS",
    "BONES",
    "NEW_SECTION",  # Add here
]
```

### Customizing Colors

**Chart colors**: Edit `frontend/src/components/ResultsDisplay.jsx`:
```javascript
const THRESHOLD_COLORS = {
  green: '#4CAF50',    // Modify hex values
  amber: '#FF9800',
  red: '#F44336',
};
```

**PDF colors**: Edit `backend/pdf_generator.py`:
```python
COLORS = {
    'green': '#4CAF50',
    'amber': '#FF9800',
    'red': '#F44336',
}
```

### Extending PDF Report

Edit `backend/pdf_generator.py` in the `generate_pdf()` function to add additional pages, charts, or sections.

---

## Project Status & Roadmap

See **[PROJECT_STATUS.md](PROJECT_STATUS.md)** for current implementation details.  
See **[TODO.md](TODO.md)** for features in progress and planned enhancements.

---

## Support & Documentation

- **API Docs**: http://localhost:3453/docs (Swagger)
- **ReDoc**: http://localhost:3453/redoc
- **Issues**: Check logs with `docker compose logs <service>`
- **Architecture**: See [PROJECT_STATUS.md](PROJECT_STATUS.md)

---

## License

MIT License - feel free to use and modify

---

**Health Questionnaire Analyzer v2.0**  
Built with FastAPI, React, Vite, Docker, and Nginx.  
*Last Updated: March 24, 2026*
