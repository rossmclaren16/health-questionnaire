import React from 'react';
import './LoadingSpinner.css';

function LoadingSpinner() {
  return (
    <div className="spinner-overlay">
      <div className="spinner">
        <div className="spinner-ring"></div>
        <div className="spinner-text">
          <p>Processing your questionnaire...</p>
          <p className="spinner-subtext">Extracting data with OCR</p>
        </div>
      </div>
    </div>
  );
}

export default LoadingSpinner;
