// App.jsx
import React, { useState } from "react";
import Uploader from "./components/Uploader";
import SkillGapChart from "./components/SkillGapChart";
import RoadmapView from "./components/RoadmapView";
import { analyzeProfile } from "./api";
import "./index.css";

const VIEWS = { UPLOAD: "upload", GAP: "gap", ROADMAP: "roadmap" };

export default function App() {
  const [view, setView] = useState(VIEWS.UPLOAD);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  async function handleSubmit(resumeFile, jdText) {
    setLoading(true);
    setError("");
    try {
      const data = await analyzeProfile(resumeFile, jdText);
      setResult(data);
      setView(VIEWS.GAP);
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    setResult(null);
    setView(VIEWS.UPLOAD);
    setError("");
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="topbar__brand" onClick={reset} style={{ cursor: "pointer" }}>
          <svg width="20" height="20" viewBox="0 0 22 22" fill="none" style={{flexShrink:0}}>
            <path d="M6 3 L16 3 L13 11 L13 18 L15 18 L15 20 L7 20 L7 18 L9 18 L9 11 Z" stroke="#7dd3fc" strokeWidth="1.3" fill="#7dd3fc0a" strokeLinejoin="round"/>
            <circle cx="14" cy="6" r="1.4" fill="#84cc16"/>
            <circle cx="9.5" cy="8.5" r="0.8" fill="#7dd3fc" opacity="0.5"/>
          </svg>
          <span className="topbar__name">Skill Map AI</span>
          <span className="topbar__tagline">by Gin&amp;Tonic</span>
        </div>

        {result && (
          <nav className="topbar__steps">
            {[
              { id: VIEWS.GAP, label: "02 · Gap Analysis" },
              { id: VIEWS.ROADMAP, label: "03 · Roadmap" },
            ].map(step => (
              <button
                key={step.id}
                className={`topbar__step ${view === step.id ? "topbar__step--active" : ""}`}
                onClick={() => setView(step.id)}
              >
                {step.label}
              </button>
            ))}
          </nav>
        )}

        <button className="topbar__reset" onClick={reset}>
          {result ? "← New Analysis" : ""}
        </button>
      </header>

      <main className="main">
        {error && (
          <div className="error-banner">
            <span>⚠ {error}</span>
            <button onClick={() => setError("")}>✕</button>
          </div>
        )}

        {view === VIEWS.UPLOAD && (
          <Uploader onSubmit={handleSubmit} loading={loading} />
        )}

        {view === VIEWS.GAP && result && (
          <div className="view-gap">
            <SkillGapChart
              gapReport={result.gap_report}
              candidateProfile={result.candidate}
              jobProfile={result.job}
            />
            <div className="view-gap__cta">
              <button className="btn-next" onClick={() => setView(VIEWS.ROADMAP)}>
                View Learning Pathway
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="18" height="18">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
                </svg>
              </button>
            </div>
          </div>
        )}

        {view === VIEWS.ROADMAP && result && (
          <RoadmapView
            pathway={result.pathway}
            gapReport={result.gap_report}
          />
        )}
      </main>

      <footer className="footer">
        <span>Skill Map AI · ARTPARK CodeForge 2025</span>
        <span>by Gin&amp;Tonic</span>
      </footer>
    </div>
  );
}