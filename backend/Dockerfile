FROM python:3.11-slim

WORKDIR /app

# Install system dependencies:
# - gcc: for compiling Python C extensions
# - curl: for health checks
# - tesseract-ocr: OCR engine for scanned PDF fallback
# - poppler-utils: pdf2image dependency for rendering PDF pages to images
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    tesseract-ocr \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 7865

# Run the application
CMD ["python", "main.py"]
