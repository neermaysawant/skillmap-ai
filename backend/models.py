# models.py
# ---------------------------------------------------------------------------
# Pydantic schemas for all API request and response shapes.
# Keeping these in one place makes it easy to see the full data contract
# between backend and frontend at a glance.
# ---------------------------------------------------------------------------

from pydantic import BaseModel, Field
from typing import Optional


# ── parsed skill structures ───────────────────────────────────────────────────

class TechnicalSkill(BaseModel):
    skill: str
    level: str = "intermediate"   # beginner | intermediate | advanced


class RequiredSkill(BaseModel):
    skill: str
    importance: str = "must-have"   # must-have | nice-to-have


class CandidateProfile(BaseModel):
    technical_skills: list[TechnicalSkill] = []
    soft_skills: list[str] = []
    experience_years: int = 0
    domain: str = ""
    education: str = ""


class JobProfile(BaseModel):
    required_skills: list[RequiredSkill] = []
    role_title: str = ""
    seniority: str = "mid"
    domain: str = ""
    responsibilities: list[str] = []


# ── gap report ────────────────────────────────────────────────────────────────

class WeakSkill(BaseModel):
    skill: str
    current_level: str
    required_level: str
    importance: str


class MissingSkill(BaseModel):
    skill: str
    importance: str
    priority_score: float
    reason: str


class GapReport(BaseModel):
    matched_skills: list[str] = []
    weak_skills: list[WeakSkill] = []
    missing_skills: list[MissingSkill] = []
    match_percentage: float = 0.0
    seniority_gap: str = "none"
    total_required: int = 0
    summary: str = ""


# ── pathway / roadmap ─────────────────────────────────────────────────────────

class Module(BaseModel):
    order: int
    course_id: str
    title: str
    level: str
    domain: str
    duration_hr: int
    description: str
    prereqs: list[str] = []
    covers_gap: str = ""
    is_prereq: bool = False
    is_upgrade: bool = False
    trace: str = ""     # reasoning explanation — populated by reasoning.py


class Pathway(BaseModel):
    modules: list[Module] = []
    total_hours: int = 0
    phase_breakdown: dict[str, int] = {}
    estimated_weeks: float = 0.0
    overall_trace: str = ""
    message: str = ""   # shown when no gaps found


# ── full API response ─────────────────────────────────────────────────────────

class AnalysisResponse(BaseModel):
    candidate: CandidateProfile
    job: JobProfile
    gap_report: GapReport
    pathway: Pathway
    raw_snippet: dict = Field(default_factory=dict)   # for debug/transparency
