import React, { useState, useEffect } from 'react';
import axios from 'axios';
import FileUpload from './components/FileUpload';
import ResultsDisplay from './components/ResultsDisplay';
import LoadingSpinner from './components/LoadingSpinner';
import './App.css';

function App() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [apiReady, setApiReady] = useState(false);
  const [gender, setGender] = useState(''); // '' = auto-detect

  // Check API health on mount
  useEffect(() => {
    checkAPIHealth();
  }, []);

  const checkAPIHealth = async () => {
    try {
      const response = await axios.get('/health');
      setApiReady(true);
    } catch (err) {
      setError('Cannot connect to backend API. Ensure backend is running on port 7865.');
      setApiReady(false);
    }
  };

  const handleFileUpload = async (file) => {
    if (!apiReady) {
      setError('API is not ready. Check your configuration.');
      return;
    }

    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      if (gender) {
        formData.append('gender', gender);
      }

      const response = await axios.post(
        '/process-questionnaire',
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      );

      setResults(response.data);
    } catch (err) {
      const errorMessage = err.response?.data?.detail || err.message;
      setError(`Error processing file: ${errorMessage}`);
      console.error('Upload error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleNewFile = () => {
    setResults(null);
    setError(null);
    setGender('');
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>NNC Health Questionnaire Analyzer</h1>
        <p>Process PDF questionnaires and visualize health scores</p>
      </header>

      <main className="app-main">
        {error && (
          <div className="error-banner">
            <p>{error}</p>
            {error.includes('Cannot connect') && (
              <button onClick={checkAPIHealth} className="retry-btn">
                Retry Connection
              </button>
            )}
          </div>
        )}

        {!results ? (
          <>
            {/* Gender selector */}
            <div className="gender-selector">
              <label>Gender (optional — auto-detected from PDF):</label>
              <div className="gender-buttons">
                <button
                  className={`gender-btn ${gender === '' ? 'active' : ''}`}
                  onClick={() => setGender('')}
                >
                  Auto-detect
                </button>
                <button
                  className={`gender-btn ${gender === 'female' ? 'active' : ''}`}
                  onClick={() => setGender('female')}
                >
                  Female
                </button>
                <button
                  className={`gender-btn ${gender === 'male' ? 'active' : ''}`}
                  onClick={() => setGender('male')}
                >
                  Male
                </button>
              </div>
            </div>

            <FileUpload onFileUpload={handleFileUpload} disabled={loading || !apiReady} />
          </>
        ) : (
          <>
            <ResultsDisplay data={results} />
            <button onClick={handleNewFile} className="new-file-btn">
              Process Another File
            </button>
          </>
        )}

        {loading && <LoadingSpinner />}
      </main>

      <footer className="app-footer">
        <p>Health Questionnaire v2.0 | NNC</p>
      </footer>
    </div>
  );
}

export default App;
