// RoadmapView.jsx
// The main roadmap — vertical timeline of learning modules with
// phase grouping, domain badges, and embedded reasoning traces.

import React from "react";
import ReasoningTrace from "./ReasoningTrace";

const DOMAIN_COLORS = {
  "software engineering": "#3b82f6",
  "data science":         "#8b5cf6",
  "devops":               "#f59e0b",
  "cloud":                "#06b6d4",
  "security":             "#ef4444",
  "management":           "#10b981",
  "operations":           "#f97316",
  "hr":                   "#ec4899",
  "finance":              "#84cc16",
  "business":             "#a78bfa",
  "soft skills":          "#94a3b8",
  "data":                 "#6366f1",
};

function getDomainColor(domain) {
  return DOMAIN_COLORS[domain?.toLowerCase()] || "#64748b";
}

function LevelDot({ level }) {
  const colors = { beginner: "#4ade80", intermediate: "#f59e0b", advanced: "#f87171" };
  return (
    <span
      className="level-dot"
      style={{ background: colors[level] || "#64748b" }}
      title={level}
    />
  );
}

function ModuleCard({ module, index }) {
  const domainColor = getDomainColor(module.domain);

  return (
    <div className={`module-card ${module.is_prereq ? "module-card--prereq" : ""}`}>
      {/* connector line + node */}
      <div className="module-card__connector">
        <div className="module-card__node" style={{ borderColor: domainColor }}>
          <span className="module-card__index">{index}</span>
        </div>
        <div className="module-card__line" style={{ background: domainColor + "33" }} />
      </div>

      {/* card body */}
      <div className="module-card__body" style={{ borderLeftColor: domainColor }}>
        <div className="module-card__top">
          <div className="module-card__title-row">
            <LevelDot level={module.level} />
            <h3 className="module-card__title">{module.title}</h3>
          </div>
          <div className="module-card__badges">
            <span className="module-badge" style={{ color: domainColor, borderColor: domainColor + "55" }}>
              {module.domain}
            </span>
            <span className="module-badge module-badge--level">{module.level}</span>
            <span className="module-badge module-badge--hours">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" width="11" height="11">
                <circle cx="12" cy="12" r="10" />
                <path strokeLinecap="round" d="M12 6v6l4 2" />
              </svg>
              {module.duration_hr}h
            </span>
          </div>
        </div>

        <p className="module-card__desc">{module.description}</p>

        {module.prereqs?.length > 0 && (
          <p className="module-card__prereqs">
            <span>Requires: </span>
            {module.prereqs.join(", ")}
          </p>
        )}

        <ReasoningTrace
          trace={module.trace}
          isPrereq={module.is_prereq}
          isUpgrade={module.is_upgrade}
          coversGap={module.covers_gap}
        />
      </div>
    </div>
  );
}

function PhaseBlock({ domain, hours, color }) {
  return (
    <div className="phase-block">
      <span className="phase-block__dot" style={{ background: color }} />
      <span className="phase-block__domain">{domain}</span>
      <span className="phase-block__hours">{hours}h</span>
    </div>
  );
}

export default function RoadmapView({ pathway, gapReport }) {
  const { modules, total_hours, estimated_weeks, phase_breakdown, overall_trace, message } = pathway;

  if (!modules || modules.length === 0) {
    return (
      <div className="roadmap-empty">
        <span className="roadmap-empty__icon">◈</span>
        <p>{message || "No learning path generated. The candidate may already meet all requirements."}</p>
      </div>
    );
  }

  return (
    <div className="roadmap">
      <div className="roadmap__header">
        <span className="section-tag">STEP 03</span>
        <h2 className="section-title">Your Learning Pathway</h2>
      </div>

      {/* overall reasoning trace */}
      {overall_trace && (
        <div className="overall-trace">
          <span className="overall-trace__icon">◈</span>
          <p className="overall-trace__text">{overall_trace}</p>
        </div>
      )}

      {/* stats bar */}
      <div className="roadmap__stats">
        <div className="stat-pill">
          <span className="stat-pill__value">{modules.length}</span>
          <span className="stat-pill__label">Modules</span>
        </div>
        <div className="stat-pill">
          <span className="stat-pill__value">{total_hours}h</span>
          <span className="stat-pill__label">Total Hours</span>
        </div>
        <div className="stat-pill">
          <span className="stat-pill__value">{estimated_weeks}w</span>
          <span className="stat-pill__label">Est. Completion</span>
        </div>
        <div className="stat-pill">
          <span className="stat-pill__value">{gapReport?.match_percentage ?? "--"}%</span>
          <span className="stat-pill__label">Current Match</span>
        </div>
      </div>

      {/* phase breakdown */}
      {phase_breakdown && Object.keys(phase_breakdown).length > 0 && (
        <div className="phase-breakdown">
          <h4 className="phase-breakdown__heading">By Domain</h4>
          <div className="phase-breakdown__list">
            {Object.entries(phase_breakdown)
              .sort((a, b) => b[1] - a[1])
              .map(([domain, hours]) => (
                <PhaseBlock
                  key={domain}
                  domain={domain}
                  hours={hours}
                  color={getDomainColor(domain)}
                />
              ))
            }
          </div>
        </div>
      )}

      {/* timeline */}
      <div className="roadmap__timeline">
        {modules.map((mod, i) => (
          <ModuleCard key={mod.course_id} module={mod} index={i + 1} />
        ))}
      </div>

      <div className="roadmap__footer">
        <span>Study pace assumed: 10 hours/week</span>
        <span>·</span>
        <span>{estimated_weeks} weeks to role readiness</span>
      </div>
    </div>
  );
}
