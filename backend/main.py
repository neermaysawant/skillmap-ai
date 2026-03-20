# main.py
# ---------------------------------------------------------------------------
# FastAPI application — the single entry point for the backend.
#
# Routes:
#   POST /analyze      — main pipeline: parse → gap → pathway → trace
#   GET  /health       — quick liveness check
#   GET  /catalog      — returns the full course catalog (used by frontend)
#
# Run locally:
#   uvicorn main:app --reload --port 8000
# ---------------------------------------------------------------------------

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import traceback
import sys
from pathlib import Path

# make sure backend package is importable from root and backend folder
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))
project_root = backend_dir.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    # preferred: explicit backend package name (avoids stdlib parser conflict)
    from backend.parser import parse_documents
    from backend.gap_engine import compute_skill_gap
    from backend.pathway_builder import build_pathway
    from backend.reasoning import generate_full_trace
    from backend.course_catalog import COURSES
    from backend.models import AnalysisResponse, CandidateProfile, JobProfile, GapReport, Pathway
except ImportError:
    # fallback for direct execution from backend dir with module name main
    from parser import parse_documents
    from gap_engine import compute_skill_gap
    from pathway_builder import build_pathway
    from reasoning import generate_full_trace
    from course_catalog import COURSES
    from models import AnalysisResponse, CandidateProfile, JobProfile, GapReport, Pathway


app = FastAPI(
    title="AdaptIQ Onboarding Engine",
    description="AI-driven adaptive learning pathway generator for corporate onboarding.",
    version="1.0.0"
)

# allow the React dev server to call us without CORS errors
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── health check ──────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "service": "AdaptIQ Backend"}


# ── course catalog ────────────────────────────────────────────────────────────

@app.get("/catalog")
def get_catalog():
    """Returns all available courses. Frontend uses this to show the full library."""
    return {"courses": COURSES, "total": len(COURSES)}


# ── main analysis pipeline ────────────────────────────────────────────────────

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    resume: UploadFile = File(..., description="Candidate resume as PDF"),
    jd_text: str = Form(..., description="Job description as plain text")
):
    """
    Full pipeline:
      1. Parse resume PDF + JD text via Gemini
      2. Compute skill gap (pure algorithm)
      3. Build ordered learning pathway (graph-based)
      4. Generate reasoning traces per module (Gemini)
      5. Return structured response
    """

    # -- validate inputs -------------------------------------------------------
    if not resume.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Resume must be a PDF file.")

    if not jd_text.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    # -- read file bytes -------------------------------------------------------
    try:
        resume_bytes = await resume.read()
    except Exception:
        raise HTTPException(status_code=400, detail="Failed to read the uploaded resume file.")

    # -- step 1: parse ---------------------------------------------------------
    try:
        parsed = parse_documents(resume_bytes, jd_text)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Parsing failed: {str(e)}")

    # -- step 2: gap analysis --------------------------------------------------
    try:
        gap_report = compute_skill_gap(parsed)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Gap analysis failed: {str(e)}")

    # -- step 3: build pathway -------------------------------------------------
    try:
        pathway = build_pathway(gap_report, parsed)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Pathway generation failed: {str(e)}")

    # -- step 4: reasoning traces ----------------------------------------------
    try:
        pathway = generate_full_trace(pathway, parsed, gap_report)
    except Exception as e:
        # traces failing shouldn't kill the whole response
        print(f"[main] reasoning trace generation failed: {e}")

    # -- step 5: build response ------------------------------------------------
    # cast raw dicts to pydantic models
    candidate_model = CandidateProfile(**parsed["candidate"])
    job_model = JobProfile(**parsed["job"])
    gap_model = GapReport(**gap_report)
    pathway_model = Pathway(**pathway)

    return AnalysisResponse(
        candidate=candidate_model,
        job=job_model,
        gap_report=gap_model,
        pathway=pathway_model,
        raw_snippet=parsed.get("raw", {})
    )


# ── run directly for debugging ────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
