// ReasoningTrace.jsx
// Expandable panel showing the "why" behind a module recommendation.
// Used inside RoadmapView as a sub-component of each module card.

import React, { useState } from "react";

export default function ReasoningTrace({ trace, isPrereq, isUpgrade, coversGap }) {
  const [open, setOpen] = useState(false);

  if (!trace) return null;

  // figure out a badge label based on why this module is here
  let badge = null;
  if (isPrereq) badge = { label: "Prerequisite", cls: "trace-badge--prereq" };
  else if (isUpgrade) badge = { label: "Level Up", cls: "trace-badge--upgrade" };
  else if (coversGap) badge = { label: `Fills: ${coversGap}`, cls: "trace-badge--gap" };

  return (
    <div className={`trace-panel ${open ? "trace-panel--open" : ""}`}>
      <button
        className="trace-toggle"
        onClick={() => setOpen(prev => !prev)}
        aria-expanded={open}
      >
        <span className="trace-toggle__icon">
          {/* brain / reasoning icon */}
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" width="14" height="14">
            <path strokeLinecap="round" strokeLinejoin="round"
              d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09z" />
          </svg>
        </span>
        <span className="trace-toggle__label">Why this module?</span>
        {badge && <span className={`trace-badge ${badge.cls}`}>{badge.label}</span>}
        <span className="trace-toggle__chevron">{open ? "−" : "+"}</span>
      </button>

      {open && (
        <div className="trace-body">
          <p className="trace-text">{trace}</p>
        </div>
      )}
    </div>
  );
}
