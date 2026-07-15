import React, { useRef } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
  ReferenceLine,
} from 'recharts';
import './ResultsDisplay.css';

// Threshold colors matching the graph template
const THRESHOLD_COLORS = {
  green: '#4CAF50',
  amber: '#FF9800',
  red: '#F44336',
};

function getBarColor(score) {
  if (score <= 13) return THRESHOLD_COLORS.green;
  if (score <= 24) return THRESHOLD_COLORS.amber;
  return THRESHOLD_COLORS.red;
}

function ResultsDisplay({ data }) {
  const chartRef = useRef(null);
  const chartData = data.chart_data || [];
  const pdfUrl = data.pdf_url ? data.pdf_url : null;
  const pi = data.patient_info || {};
  const patientName = `${pi.first_name || ''} ${pi.last_name || ''}`.trim();

  // Patient details for the info card - using tiles with rounded boxes and shadows
  const patientDetails = [
    { label: 'First Name', value: pi.first_name },
    { label: 'Last Name', value: pi.last_name },
    { label: 'Email Address', value: pi.email },
    { label: 'Address', value: pi.address },
    { label: 'Contact Number', value: pi.mobile_phone },
    { label: 'Contact Person', value: pi.contact_person },
    { label: 'Reason for Consult', value: pi.reason_for_consult, fullWidth: true },
    { label: 'Medical History', value: pi.medical_history, fullWidth: true },
    { label: 'Medications or Supplements', value: pi.medications, fullWidth: true },
    { label: 'Family History', value: pi.family_history, fullWidth: true },
  ].filter(d => d.value); // only show non-empty fields

  return (
    <div className="results-container">
      {/* Patient header */}
      {patientName && (
        <div className="patient-header">
          <h2>{patientName} — Questionnaire Results</h2>
          {pi.percentage && (
            <p className="patient-score-summary">
              Overall: {pi.total_score} / {pi.total_possible} ({pi.percentage}%)
            </p>
          )}
          <p className="patient-gender">Gender: {data.gender}</p>
        </div>
      )}

      {/* Patient details card */}
      {patientDetails.length > 0 && (
        <div className="patient-details-card">
          <h3>Patient Details</h3>
          <div className="patient-details-grid">
            {patientDetails.map((detail) => (
              <div
                key={detail.label}
                className={`patient-detail-item ${detail.fullWidth ? 'full-width' : ''}`}
              >
                <span className="detail-label">{detail.label}</span>
                <span className="detail-value">{detail.value}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Summary cards */}
      <div className="results-summary">
        <div className="summary-card total-score">
          <h3>Total Score</h3>
          <p className="score-value">{data.total_all_sections}</p>
          <p className="score-max">out of {data.max_possible}</p>
        </div>
        <div className="summary-card section-count">
          <h3>Sections</h3>
          <p className="score-value">{chartData.length}</p>
        </div>
      </div>

      {/* Main bar chart — matching the graph template */}
      <div className="chart-container" ref={chartRef}>
        <h2>{patientName ? `${patientName} Questionnaire Results` : 'Questionnaire Results'}</h2>

        {/* Threshold Legend */}
        <div className="threshold-legend">
          <div className="legend-item">
            <span className="legend-swatch" style={{ background: THRESHOLD_COLORS.green }} />
            <span>0 &lt; Y &le; 13</span>
          </div>
          <div className="legend-item">
            <span className="legend-swatch" style={{ background: THRESHOLD_COLORS.amber }} />
            <span>13 &lt; Y &le; 24</span>
          </div>
          <div className="legend-item">
            <span className="legend-swatch" style={{ background: THRESHOLD_COLORS.red }} />
            <span>24 &lt; Y &le; 50</span>
          </div>
        </div>

        <ResponsiveContainer width="100%" height={500}>
          <BarChart
            data={chartData}
            margin={{ top: 10, right: 20, left: 10, bottom: 120 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" vertical={false} />
            <XAxis
              dataKey="name"
              angle={-55}
              textAnchor="end"
              height={120}
              interval={0}
              tick={{ fontSize: 11 }}
            />
            <YAxis
              domain={[0, 50]}
              ticks={[0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50]}
              tick={{ fontSize: 12 }}
            />
            {/* Threshold reference lines */}
            <ReferenceLine y={13} stroke={THRESHOLD_COLORS.green} strokeDasharray="4 4" strokeWidth={1.5} />
            <ReferenceLine y={24} stroke={THRESHOLD_COLORS.amber} strokeDasharray="4 4" strokeWidth={1.5} />
            <Tooltip
              contentStyle={{
                background: 'rgba(255, 255, 255, 0.97)',
                border: '1px solid #ccc',
                borderRadius: '6px',
                boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
              }}
              formatter={(value, name, props) => {
                const color = getBarColor(value);
                return [
                  <span style={{ color }}><strong>{value}</strong> / 50</span>,
                  props.payload.name,
                ];
              }}
            />
            <Bar dataKey="score" radius={[4, 4, 0, 0]} maxBarSize={30}>
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={getBarColor(entry.score)} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Detailed section cards */}
      <div className="sections-detail">
        <h2>Detailed Results</h2>
        <div className="sections-grid">
          {chartData.map((item) => (
            <div
              key={item.name}
              className="section-card"
              style={{ borderLeftColor: getBarColor(item.score) }}
            >
              <div className="section-header">
                <h4>{item.name}</h4>
                <div
                  className="section-color-dot"
                  style={{ backgroundColor: getBarColor(item.score) }}
                />
              </div>
              <p className="section-score" style={{ color: getBarColor(item.score) }}>
                {item.score}
              </p>
              <p className="section-max">/ {item.maxScore}</p>
            </div>
          ))}
        </div>
      </div>

      {/* PDF Export */}
      {pdfUrl && (
        <div className="pdf-export">
          <h2>PDF Report</h2>
          <div className="pdf-thumb-card">
            <span className="pdf-thumb-icon">📄</span>
            <span className="pdf-thumb-label">{data.pdf_filename}</span>
          </div>
          <div className="pdf-actions">
            <a
              href={pdfUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="pdf-btn pdf-btn-view"
            >
              View PDF
            </a>
            <a
              href={pdfUrl}
              download={data.pdf_filename}
              className="pdf-btn pdf-btn-download"
            >
              Download PDF
            </a>
          </div>
        </div>
      )}

      {/* Raw data toggle */}
      <div className="raw-data">
        <details>
          <summary>View Raw Data</summary>
          <pre>{JSON.stringify(data, null, 2)}</pre>
        </details>
      </div>
    </div>
  );
}

export default ResultsDisplay;
