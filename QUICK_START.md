# QUICK START GUIDE

## 🚀 Fastest Way to Get Running

### Option 1: Windows (One-Click Setup)

1. Double-click `setup.bat` in the project root
2. Wait for setup to complete
3. **Configure** `backend/.env` if needed
4. Open two terminals:

   **Terminal 1:**
   ```
   cd backend
   venv\Scripts\activate
   python main.py
   ```

   **Terminal 2:**
   ```
   cd frontend
   npm run dev
   ```

5. Open `http://localhost:3453` in your browser

---

### Option 2: macOS/Linux (Bash Setup)

1. Run: `bash setup.sh`
2. Wait for setup to complete
3. **Configure** `backend/.env` if needed
4. Open two terminals:

   **Terminal 1:**
   ```
   cd backend
   source venv/bin/activate
   python main.py
   ```

   **Terminal 2:**
   ```
   cd frontend
   npm run dev
   ```

5. Open `http://localhost:3453` in your browser

---

### Option 3: Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env if needed
python main.py
```

**Frontend (new terminal):**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

---

## 📋 Checklist Before Running

- [ ] Backend `.env` configured
- [ ] Python 3.8+ installed
- [ ] Node.js 14+ installed
- [ ] Port 7865 (backend) is available
- [ ] Port 3453 (frontend) is available

---

## 🔑 Configuration

1. Copy `backend/.env.example` to `backend/.env`
2. Review and adjust settings as needed:
   ```
   BACKEND_PORT=7865
   FRONTEND_ORIGIN=http://localhost:3453
   ```

---

## ✅ Verify It's Working

- **Backend**: Visit `http://localhost:7865/docs` (Swagger UI)
- **Frontend**: Open `http://localhost:3453` in browser
- **Upload a PDF**: Drag and drop your questionnaire to test

---

## 🆘 Common Issues

| Issue | Solution |
|-------|----------|
| "Cannot connect to backend" | Ensure backend is running on port 7865 |
| "API key not configured" | Add key to `backend/.env` and restart |
| "
---

**That's it! Enjoy your Health Questionnaire Analyzer 🎉**
