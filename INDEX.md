# Health Questionnaire Analyzer - Complete Documentation

## 📚 Documentation Map

Welcome! This project includes comprehensive documentation. Here's where to find what you need:

### **Getting Started**
- **[QUICK_START.md](./QUICK_START.md)** ← **START HERE** 
  - One-click setup scripts
  - Fastest way to get running
  - Platform-specific instructions (Windows/Mac/Linux)

### **Core Documentation**
1. **[README.md](./README.md)**
   - Project overview
   - Features & requirements
   - Complete setup guide
   - API endpoints

2. **[ARCHITECTURE.md](./ARCHITECTURE.md)**
   - System design overview
   - Data flow diagrams
   - Component breakdown
   - Technology stack

3. **[TROUBLESHOOTING.md](./TROUBLESHOOTING.md)**
   - Common issues & solutions
   - Connection problems
   - API errors
   - Installation issues

### **Advanced Setup**
- **[DOCKER.md](./DOCKER.md)**
  - Container-based deployment
  - Docker Compose configuration
  - Production setup
  - Development in Docker

---

## 🚀 Quick Navigation

### I want to...

#### **Run the app locally (fastest)**
→ Go to [QUICK_START.md](./QUICK_START.md)

#### **Understand how it works**
→ Read [ARCHITECTURE.md](./ARCHITECTURE.md)

#### **Troubleshoot an issue**
→ Check [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

#### **Deploy with Docker**
→ Follow [DOCKER.md](./DOCKER.md)

#### **Set up manually**
→ See [README.md](./README.md) sections:
  - Backend Setup
  - Frontend Setup

---

## 📋 Project Structure

```
health-questionnaire/
├── 📄 README.md              (Main documentation)
├── 📄 QUICK_START.md         (Quick setup guide)
├── 📄 ARCHITECTURE.md        (System design)
├── 📄 TROUBLESHOOTING.md     (Problem solving)
├── 📄 DOCKER.md              (Docker setup)
├── 📄 INDEX.md               (This file)
│
├── 📁 backend/               (Python FastAPI)
│   ├── main.py              (Main API)
│   ├── config.py            (Settings)
│   ├── ocr_client.py        (OCR integration)
│   ├── questionnaire_processor.py (Data processing)
│   ├── requirements.txt      (Dependencies)
│   ├── .env.example         (Config template)
│   ├── Dockerfile           (Container setup)
│   └── .gitignore
│
├── 📁 frontend/              (React)
│   ├── src/
│   │   ├── App.jsx          (Main component)
│   │   ├── main.jsx         (Entry point)
│   │   └── components/      (UI components)
│   ├── public/
│   │   └── index.html       (HTML template)
│   ├── package.json         (Dependencies)
│   ├── .env.example         (Config template)
│   ├── Dockerfile           (Container setup)
│   └── .gitignore
│
├── 📄 docker-compose.yml     (Multi-container setup)
├── 📄 setup.bat              (Windows auto-setup)
└── 📄 setup.sh               (macOS/Linux auto-setup)
```

---

## 🎯 Step-by-Step Start

### Option 1: **Automatic Setup** (Recommended)

**Windows:**
```bash
double-click setup.bat
```

**macOS/Linux:**
```bash
bash setup.sh
```

Then follow the on-screen instructions.

### Option 2: **Quick Manual Setup**

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env if needed
python main.py

# Frontend (new terminal)
cd frontend
npm install
cp .env.example .env
npm run dev
```

Visit http://localhost:3453 in your browser.

### Option 3: **Docker**

```bash
echo "BACKEND_PORT=7865" > .env
docker-compose up --build
```

Visit http://localhost:3453

---

## ⚙️ Configuration Checklist

- [ ] Backend `.env` configured
- [ ] Backend running on port 7865
- [ ] Frontend running on port 3453
- [ ] Both `.env` files created from `.env.example`
- [ ] Python 3.8+ installed
- [ ] Node.js 14+ installed

---

## 🔍 Key Features

| Feature | Location | Status |
|---------|----------|--------|
| PDF Upload | Frontend/FileUpload.jsx | ✅ |
| PDF Text Extraction | Backend/ocr_client.py | ✅ |
| Section Scoring | Backend/questionnaire_processor.py | ✅ |
| Bar Charts | Frontend/ResultsDisplay.jsx | ✅ |
| Real-time UI | Frontend/App.jsx | ✅ |
| REST API | Backend/main.py | ✅ |
| Docker Support | docker-compose.yml | ✅ |

---

## 📊 Questionnaire Sections

The system tracks **5 health categories**:

1. **IMMUNITY** - General immune system health
2. **AUTOIMMUNITY** - Autoimmune condition markers  
3. **ALLERGIES** - Allergy and sensitivity levels
4. **ADRENALS** - Adrenal gland function
5. **BONES** - Bone health and density

Each section: **1-10 scoring scale** → **Sum aggregation**

---

## 🔧 Technology Stack

```
Frontend:  React 18 + Recharts + Axios + CSS3
Backend:   Python 3.8+ + FastAPI + Uvicorn
Backend:   Python 3.8+ + FastAPI + Uvicorn + pdfplumber
Deployment: Docker + Docker Compose
```

---

## 📞 Support

### Quick Reference

- **Setup Issues** → [QUICK_START.md](./QUICK_START.md)
- **Problem Solving** → [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)
- **How It Works** → [ARCHITECTURE.md](./ARCHITECTURE.md)
- **Docker Issues** → [DOCKER.md](./DOCKER.md)

### Debugging Tips

1. **Check Logs**
   - Backend: Terminal where you ran `python main.py`
   - Frontend: Browser console (Press F12)

2. **Verify Configuration**
   - API key in `backend/.env`
   - Ports not in use
   - `.env` files created from examples

3. **Restart Services**
   - Kill both backend and frontend
   - Kill any running servers on ports 7865/3453
   - Start fresh

---

## 🎓 Learning Resources

### To Learn More

- **FastAPI**: https://fastapi.tiangolo.com/
- **React**: https://react.dev/
- **Recharts**: https://recharts.org/
- **pdfplumber**: https://github.com/jsvine/pdfplumber

### Project-Specific

- Deep dive: Read [ARCHITECTURE.md](./ARCHITECTURE.md)
- Troubleshooting: Check [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)
- Docker: See [DOCKER.md](./DOCKER.md)

---

## 🚀 Next Steps

1. **First Time?** → Go to [QUICK_START.md](./QUICK_START.md)
2. **Already Setup?** → Open http://localhost:3453
3. **Need Help?** → Check [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)
4. **Want to Understand?** → Read [ARCHITECTURE.md](./ARCHITECTURE.md)

---

## 📝 File Descriptions

### Backend Files

| File | Purpose |
|------|---------|
| `main.py` | FastAPI application with endpoints |
| `config.py` | Environment variables & settings |
| `ocr_client.py` | PDF text extraction (pdfplumber) |
| `questionnaire_processor.py` | Score calculation logic |
| `requirements.txt` | Python dependencies |

### Frontend Files

| File | Purpose |
|------|---------|
| `App.js` | Main application container |
| `index.js` | React entry point |
| `components/FileUpload.js` | PDF upload interface |
| `components/ResultsDisplay.js` | Results & charts view |
| `components/LoadingSpinner.js` | Loading indicator |
| `package.json` | Node dependencies |

---

## ⚡ Performance

- **Setup Time**: 3-5 minutes (one-time)
- **OCR Processing**: 5-15 seconds per file
- **Chart Rendering**: <1 second
- **Typical Full Flow**: 10-20 seconds end-to-end

---

## 🔐 Security Notes

✅ **Implemented:**
- CORS configured for frontend only
- File type validation (PDF only)
- API key in environment (not hardcoded)

⚠️ **Not Implemented (Optional for Production):**
- API authentication
- Rate limiting
- File size limits
- Input sanitization

---

## 📅 Version Info

- **Version**: 1.0.0
- **Last Updated**: March 23, 2026
- **Python**: 3.8+
- **Node.js**: 14+
- **Docker**: 20.10+

---

## 🎉 You're All Set!

All documentation is in markdown files. Each has a specific purpose:

- **Starting out** → [QUICK_START.md](./QUICK_START.md)
- **Getting stuck** → [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)
- **Deep learning** → [ARCHITECTURE.md](./ARCHITECTURE.md)
- **Docker setup** → [DOCKER.md](./DOCKER.md)

**Ready to go? → [QUICK_START.md](./QUICK_START.md)**

---

**Happy analyzing! 🏥📊**
