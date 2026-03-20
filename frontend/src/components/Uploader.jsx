// Uploader.jsx
// Upload screen — drag & drop resume PDF + paste JD text

import React, { useState, useRef } from "react";

export default function Uploader({ onSubmit, loading }) {
  const [resumeFile, setResumeFile] = useState(null);
  const [jdText, setJdText] = useState("");
  const [dragging, setDragging] = useState(false);
  const [error, setError] = useState("");
  const fileInputRef = useRef(null);

  function handleDrop(e) {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file && file.type === "application/pdf") {
      setResumeFile(file);
      setError("");
    } else {
      setError("Only PDF files are accepted.");
    }
  }

  function handleFileChange(e) {
    const file = e.target.files[0];
    if (file) {
      setResumeFile(file);
      setError("");
    }
  }

  function handleSubmit() {
    if (!resumeFile) return setError("Please upload your resume PDF.");
    if (!jdText.trim()) return setError("Please paste the job description.");
    setError("");
    onSubmit(resumeFile, jdText);
  }

  return (
    <div className="uploader">
      <div className="uploader__header">
        <span className="uploader__tag">STEP 01</span>
        <h2 className="uploader__title">Upload Your Documents</h2>
        <p className="uploader__subtitle">
          We'll parse your resume and the job description to build your personalized learning path.
        </p>
      </div>

      <div className="uploader__grid">
        {/* Resume drop zone */}
        <div
          className={`drop-zone ${dragging ? "drop-zone--active" : ""} ${resumeFile ? "drop-zone--filled" : ""}`}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf"
            style={{ display: "none" }}
            onChange={handleFileChange}
          />
          <div className="drop-zone__icon">
            {resumeFile ? (
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            ) : (
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m6.75 12H9m1.5-12H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
              </svg>
            )}
          </div>
          <div className="drop-zone__label">
            {resumeFile ? (
              <>
                <span className="drop-zone__filename">{resumeFile.name}</span>
                <span className="drop-zone__hint">Click to replace</span>
              </>
            ) : (
              <>
                <span className="drop-zone__cta">Drop resume here</span>
                <span className="drop-zone__hint">PDF only · click to browse</span>
              </>
            )}
          </div>
          <div className="drop-zone__corner drop-zone__corner--tl" />
          <div className="drop-zone__corner drop-zone__corner--br" />
        </div>

        {/* JD text area */}
        <div className="jd-panel">
          <label className="jd-panel__label">Job Description</label>
          <textarea
            className="jd-panel__textarea"
            placeholder="Paste the full job description here — role title, required skills, responsibilities..."
            value={jdText}
            onChange={(e) => setJdText(e.target.value)}
            rows={12}
          />
          <span className="jd-panel__count">{jdText.length} chars</span>
        </div>
      </div>

      {error && <p className="uploader__error">{error}</p>}

      <button
        className={`btn-analyze ${loading ? "btn-analyze--loading" : ""}`}
        onClick={handleSubmit}
        disabled={loading}
      >
        {loading ? (
          <span className="btn-analyze__inner">
            <span className="spinner" />
            Analyzing Profile...
          </span>
        ) : (
          <span className="btn-analyze__inner">
            Generate My Learning Path
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
            </svg>
          </span>
        )}
      </button>
    </div>
  );
}
