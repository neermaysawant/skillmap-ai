// SkillGapChart.jsx
// Shows matched / weak / missing skills as tagged groups + a match score ring

import React, { useState } from "react";

function ScoreRing({ percentage }) {
  const radius = 54;
  const circ = 2 * Math.PI * radius;
  const offset = circ - (percentage / 100) * circ;

  // colour shifts from red → amber → green based on score
  const color =
    percentage >= 75 ? "#4ade80"
    : percentage >= 45 ? "#f59e0b"
    : "#f87171";

  return (
    <div className="score-ring">
      <svg width="140" height="140" viewBox="0 0 140 140">
        {/* track */}
        <circle cx="70" cy="70" r={radius} fill="none" stroke="#1e293b" strokeWidth="10" />
        {/* progress */}
        <circle
          cx="70" cy="70" r={radius}
          fill="none"
          stroke={color}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          transform="rotate(-90 70 70)"
          style={{ transition: "stroke-dashoffset 1s ease" }}
        />
      </svg>
      <div className="score-ring__label">
        <span className="score-ring__number" style={{ color }}>{percentage}%</span>
        <span className="score-ring__text">match</span>
      </div>
    </div>
  );
}

function SkillTag({ skill, type }) {
  const typeLabels = {
    matched: "✓",
    weak: "~",
    missing: "✗",
  };
  return (
    <span className={`skill-tag skill-tag--${type}`}>
      <span className="skill-tag__icon">{typeLabels[type]}</span>
      {skill}
    </span>
  );
}

export default function SkillGapChart({ gapReport, candidateProfile, jobProfile }) {
  const [activeTab, setActiveTab] = useState("all");

  const { matched_skills, weak_skills, missing_skills, match_percentage, summary, seniority_gap } = gapReport;

  const tabs = [
    { id: "all", label: "Overview" },
    { id: "missing", label: `Missing (${missing_skills.length})` },
    { id: "weak", label: `Needs Work (${weak_skills.length})` },
    { id: "matched", label: `Strong (${matched_skills.length})` },
  ];

  return (
    <div className="gap-chart">
      <div className="gap-chart__header">
        <div className="gap-chart__meta">
          <span className="section-tag">STEP 02</span>
          <h2 className="section-title">Skill Gap Analysis</h2>
          <p className="section-sub">
            {jobProfile.role_title && (
              <><strong>{jobProfile.role_title}</strong> · {jobProfile.seniority} level</>
            )}
          </p>
        </div>
        <ScoreRing percentage={match_percentage} />
      </div>

      {/* summary banner */}
      <div className={`gap-summary gap-summary--${match_percentage >= 75 ? "good" : match_percentage >= 45 ? "mid" : "low"}`}>
        <span className="gap-summary__icon">
          {match_percentage >= 75 ? "◈" : match_percentage >= 45 ? "◇" : "◻"}
        </span>
        <span>{summary}</span>
      </div>

      {/* seniority gap badge */}
      {seniority_gap !== "none" && (
        <div className="seniority-badge">
          <span className="seniority-badge__label">Experience gap:</span>
          <span className={`seniority-badge__value seniority-badge--${seniority_gap}`}>
            {seniority_gap}
          </span>
        </div>
      )}

      {/* tab nav */}
      <div className="tab-nav">
        {tabs.map(tab => (
          <button
            key={tab.id}
            className={`tab-nav__btn ${activeTab === tab.id ? "tab-nav__btn--active" : ""}`}
            onClick={() => setActiveTab(tab.id)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* skill tags grid */}
      <div className="skill-grid">
        {(activeTab === "all" || activeTab === "matched") &&
          matched_skills.map(skill => (
            <SkillTag key={skill} skill={skill} type="matched" />
          ))
        }
        {(activeTab === "all" || activeTab === "weak") &&
          weak_skills.map(w => (
            <SkillTag key={w.skill} skill={`${w.skill} (${w.current_level})`} type="weak" />
          ))
        }
        {(activeTab === "all" || activeTab === "missing") &&
          missing_skills.map(m => (
            <SkillTag key={m.skill} skill={m.skill} type="missing" />
          ))
        }
        {matched_skills.length === 0 && weak_skills.length === 0 && missing_skills.length === 0 && (
          <p className="skill-grid__empty">No skills to display.</p>
        )}
      </div>

      {/* missing skills detail — only in missing tab */}
      {activeTab === "missing" && missing_skills.length > 0 && (
        <div className="missing-detail">
          <h4 className="missing-detail__heading">Priority breakdown</h4>
          {missing_skills.map((m, i) => (
            <div key={m.skill} className="missing-item">
              <div className="missing-item__top">
                <span className="missing-item__rank">#{i + 1}</span>
                <span className="missing-item__skill">{m.skill}</span>
                <span className={`missing-item__badge ${m.importance === "must-have" ? "badge--must" : "badge--nice"}`}>
                  {m.importance}
                </span>
              </div>
              <p className="missing-item__reason">{m.reason}</p>
              <div className="missing-item__bar">
                <div
                  className="missing-item__fill"
                  style={{ width: `${Math.min(m.priority_score * 80, 100)}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
