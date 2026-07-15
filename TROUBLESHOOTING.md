# TROUBLESHOOTING GUIDE

## Connection Issues

### "Cannot connect to backend" Error

**Symptom**: Frontend shows error banner saying API is not reachable

**Solutions**:
1. Check backend is running
   ```bash
   # Terminal where backend should be running
   # Should see: "Uvicorn running on http://0.0.0.0:7865"
   ```

2. Verify port 7865 is not blocked
   ```bash
   # Windows: Check if port is in use
   netstat -ano | findstr :7865
   
   # macOS/Linux: Check if port is in use
   lsof -i :7865
   ```

3. If port 7865 is in use:
   - Edit `backend/config.py` and change `backend_port`
   - Update frontend `.env` `REACT_APP_API_URL` to match

4. Restart both frontend and backend

5. Clear browser cache: `Ctrl+Shift+Del` → Clear all

---

## PDF Processing Issues

### "No text could be extracted from the PDF"

**Symptom**: After uploading a PDF, the app reports it couldn't extract any text.

**Solutions**:
1. Ensure the PDF is not a pure scanned image (pdfplumber works with text-based PDFs)
2. Try a different PDF to verify the issue is file-specific
3. Check the backend logs for more details on the error

---

### "Error extracting text from PDF"

**Symptom**: Backend logs show an error during PDF text extraction.

**Solutions**:
1. Verify pdfplumber is installed: `pip install pdfplumber`
2. Check the PDF is not corrupted
3. Restart the backend after installing dependencies

---

### "Error processing questionnaire"

**Symptom**: Generic error after upload

**Solutions**:
1. Check backend logs for the full error message

2. File might be too large (>10MB)
   - Compress PDF or split into pages

3. PDF might be corrupted or password-protected
   - Try a different PDF file

4. Restart the backend service

---

## PDF & File Issues

### "File must be a PDF" Error

**Symptom**: Error when uploading non-PDF file

**Solutions**:
1. Ensure file is actually a PDF
   - Check file extension is `.pdf`
   - Check file was fully downloaded

2. Upload a different PDF:
   - Try a known-good PDF first
   - Test with sample questionnaire

---

### "Error reading PDF" or "No text extracted"

**Symptom**: PDF uploads but no scores are extracted

**Solutions**:
1. PDF might be scanned image (not text)
   - Tesseract OCR fallback handles scanned PDFs automatically
   - Try a text-based PDF instead

2. Questionnaire format might be different
   - Current parser expects standard format
   - Check PDF contains expected section names:
     - IMMUNITY, AUTOIMMUNITY, ALLERGIES, ADRENALS, BONES

3. PDF might be corrupted
   - Try opening in PDF reader first
   - If it opens fine, there might be parsing issue

4. Check OCR output in logs:
   - View browser console (F12)
   - Look for "OCR extraction complete" message

---

## Installation Issues

### "Python: command not found"

**Symptom**: Bash/terminal can't find Python

**Solutions**:
1. Python might not be installed
   ```bash
   python3 --version  # Try python3 instead
   ```

2. Add Python to PATH (Windows):
   - Reinstall Python
   - During installation, check "Add Python to PATH"

3. macOS/Linux: Use `python3` instead of `python`
   ```bash
   cd backend
   python3 -m venv venv
   ```

---

### "npm: command not found"

**Symptom**: Terminal can't find npm

**Solutions**:
1. Node.js/npm might not be installed
   ```bash
   node --version
   npm --version
   ```

2. Install from https://nodejs.org/ (includes npm)

3. Add Node to PATH (Windows):
   - Reinstall Node.js
   - During installation, check "Add to PATH"

4. Restart terminal after installation

---

### "ModuleNotFoundError: No module named 'fastapi'"

**Symptom**: Backend crashes with import error

**Solutions**:
1. Virtual environment might not be activated
   ```bash
   # Windows
   backend\venv\Scripts\activate
   
   # macOS/Linux
   source backend/venv/bin/activate
   ```

2. Dependencies might not be installed
   ```bash
   pip install -r requirements.txt
   ```

3. Wrong Python version:
   ```bash
   python --version  # Need 3.8+
   ```

---

### "npm ERR! code ERESOLVE"

**Symptom**: npm install fails with dependency conflicts

**Solutions**:
1. Clear npm cache
   ```bash
   npm cache clean --force
   ```

2. Use legacy dependency resolution
   ```bash
   npm install --legacy-peer-deps
   ```

3. Delete node_modules and package-lock.json
   ```bash
   rm -rf node_modules package-lock.json
   npm install
   ```

---

## Port Issues

### "Address already in use" Error

**Symptom**: Backend won't start, port 7865 already in use

**Solutions**:
1. Find what's using the port
   ```bash
   # Windows
   netstat -ano | findstr :7865
   
   # macOS/Linux
   lsof -i :7865
   ```

2. Kill the process:
   ```bash
   # Windows (replace PID from above)
   taskkill /PID <PID> /F
   
   # macOS/Linux
   kill -9 <PID>
   ```

3. Change port in `backend/config.py`:
   ```python
   backend_port: int = 8765  # Change from 7865
   ```

4. Update frontend `.env`:
   ```
   REACT_APP_API_URL=http://localhost:8765
   ```

---

## Frontend Issues

### Frontend won't load / blank page

**Symptom**: Browser shows blank page at localhost:3453

**Solutions**:
1. Check React logs in terminal
   - Look for error messages
   - Common: missing dependencies

2. Hard refresh browser
   ```
   Ctrl+Shift+R (Windows/Linux)
   Cmd+Shift+R (macOS)
   ```

3. Clear browser cache
   - F12 → Application → Clear storage

4. Reinstall dependencies
   ```bash
   cd frontend
   rm -rf node_modules package-lock.json
   npm install
   npm run dev
   ```

---

### "CORS error" in Browser Console

**Symptom**: Browser console shows CORS policy error

**Solutions**:
1. Backend CORS might be misconfigured
   - Edit `backend/config.py`
   - Verify `frontend_origin` matches your frontend URL

2. For local development:
   ```python
   # backend/config.py
   frontend_origin: str = "http://localhost:3453"
   ```

3. Restart backend after changes

---

## Chart Display Issues

### Chart not showing / blank chart area

**Symptom**: Upload succeeds but no bar chart displays

**Solutions**:
1. Results might be empty
   - Check "View Raw Data" section
   - Verify section_totals has values

2. Recharts might not be installed
   ```bash
   cd frontend
   npm install recharts
   ```

3. Data format might be wrong
   - Check browser console for errors
   - Look for Recharts-specific errors

---

## Performance Issues

### Upload processing is very slow

**Symptom**: After uploading, takes >30 seconds to process

**Solutions**:
1. PDF may be large or complex
   - Typical processing: 5-15 seconds
   - Try a smaller PDF

2. File is very large (>10MB)
   - Try smaller PDF
   - Compress original file

3. Scanned PDFs take longer
   - Tesseract OCR fallback is slower than pdfplumber
   - Wait for processing to complete

---

### Chart rendering is slow

**Symptom**: Results display after upload but chart takes time to render

**Solutions**:
1. Browser might be struggling
   - Close other tabs
   - Restart browser

2. Too much data
   - Result data seems excessive
   - Check "View Raw Data" for size

---

## Getting Help

If you're stuck:

1. **Check the logs**
   - Backend: Terminal where you ran `python main.py`
   - Frontend: Browser console (F12)

2. **Check the environment**
   - `.env` files configured correctly
   - API keys valid
   - Ports available

3. **Restart everything**
   - Kill both backend and frontend
   - Close browser completely
   - Start fresh

4. **Check documentation**
   - README.md for overview
   - ARCHITECTURE.md for design
   - QUICK_START.md for setup

5. **Enable debug mode**
   ```python
   # backend/main.py
   logging.basicConfig(level=logging.DEBUG)
   ```

---

**Last Updated**: 2026-03-23
**Version**: 1.0.0
