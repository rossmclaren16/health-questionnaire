import React, { useRef } from 'react';
import './FileUpload.css';

function FileUpload({ onFileUpload, disabled }) {
  const fileInputRef = useRef(null);

  const handleClick = () => {
    fileInputRef.current?.click();
  };

  const validateFile = (file) => {
    // Check file extension
    const fileName = file.name.toLowerCase();
    const isPDF = fileName.endsWith('.pdf');
    
    // Check MIME type (more reliable than extension)
    const isPDFType = file.type === 'application/pdf' || 
                     file.type === 'application/x-pdf' ||
                     file.type === '' || // Some browsers don't set MIME type
                     file.type.startsWith('application/');
    
    return isPDF && isPDFType;
  };

  const handleChange = (event) => {
    const file = event.target.files?.[0];
    if (file) {
      if (!validateFile(file)) {
        alert('Please upload a valid PDF file');
        event.target.value = ''; // Reset file input
        return;
      }
      onFileUpload(file);
    }
  };

  const handleDrop = (event) => {
    event.preventDefault();
    event.stopPropagation();

    const file = event.dataTransfer.files?.[0];
    if (file && validateFile(file)) {
      onFileUpload(file);
    } else {
      alert('Please upload a valid PDF file');
    }
  };

  const handleDragOver = (event) => {
    event.preventDefault();
    event.stopPropagation();
  };

  return (
    <div
      className={`file-upload ${disabled ? 'disabled' : ''}`}
      onDrop={handleDrop}
      onDragOver={handleDragOver}
    >
      <div className="upload-icon">📄</div>
      <h2>Upload Your Questionnaire</h2>
      <p>Drag and drop your PDF here, or click to browse</p>
      <button onClick={handleClick} disabled={disabled} className="upload-btn">
        {disabled ? 'Processing...' : 'Select PDF File'}
      </button>
      <p className="file-format">PDF format only • Max size: 10MB</p>

      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf"
        onChange={handleChange}
        disabled={disabled}
        style={{ display: 'none' }}
      />
    </div>
  );
}

export default FileUpload;
