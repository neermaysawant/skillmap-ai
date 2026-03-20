# Skill Map AI
### AI-Driven Adaptive Onboarding Engine
**Team:** Gin&Tonic — Neermay Sawant & Shrushti Nipane
**Hackathon:** ARTPARK CodeForge 2025

---

## What It Does

Most corporate onboarding hands every new hire the same training plan — regardless of what they already know. Senior engineers sit through Python basics. Freshers get thrown into Kubernetes on day one.

**Skill Map AI fixes this.**

Upload a resume PDF and paste a job description. The system parses both, identifies the exact skill gap between the candidate's current abilities and the role's requirements, then generates a personalized, ordered learning pathway — with a reasoning trace explaining every single recommendation.

---

## Live Demo Flow

```
Resume PDF + Job Description
        ↓
Groq (LLaMA 3.3 70B) extracts structured skills from both documents
        ↓
Gap Engine (pure Python algorithm) computes what's missing + priority scores
        ↓
Pathway Builder maps gaps → ordered courses via dependency graph (DFS)
        ↓
Reasoning Engine explains why each module was recommended
        ↓
React frontend renders the roadmap with full traceability
```

---

## Features

- **Intelligent Parsing** — Extracts technical skills, experience level, and domain from resumes and job descriptions using LLaMA 3.3 70B via Groq API
- **Skill Gap Analysis** — Fuzzy matching + synonym resolution compares candidate profile against JD requirements; scores each gap by importance and seniority weight
- **Adaptive Learning Pathway** — Dependency-aware topological sort (DFS) ensures prerequisites are always taught before advanced modules
- **Reasoning Trace** — Every module in the roadmap has an expandable plain-English explanation of why it was recommended
- **Cross-Domain Support** — Works across software engineering, data science, DevOps, cloud, operations, HR, finance, and more (38 courses, 9 domains)
- **Zero Hallucinations** — All course recommendations are strictly grounded in the hardcoded catalog; the LLM never generates course names

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     React Frontend                       │
│   Uploader → SkillGapChart → RoadmapView                │
│              ReasoningTrace (expandable, per module)     │
└────────────────────────┬────────────────────────────────┘
                         │ HTTP POST multipart/form-data
┌────────────────────────▼────────────────────────────────┐
│                   FastAPI Backend                        │
│                                                          │
│  parser.py          → Groq API (LLaMA 3.3 70B)         │
│  gap_engine.py      → Pure Python (no LLM)             │
│  pathway_builder.py → Dependency graph DFS              │
│  reasoning.py       → Groq API (LLaMA 3.3 70B)         │
│  course_catalog.py  → 38-course static registry         │
│  models.py          → Pydantic v2 schemas               │
└─────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite 5, plain CSS (Ice Water dark theme) |
| Backend | Python, FastAPI, Uvicorn |
| LLM | LLaMA 3.3 70B Versatile via Groq API |
| PDF Parsing | pdfminer.six |
| Skill Matching | difflib SequenceMatcher + custom synonym map |
| Schema Validation | Pydantic v2 |
| API Communication | FastAPI CORS + multipart/form-data |

---

## Skill Gap Algorithm (Original Implementation)

The core `gap_engine.py` contains **zero LLM calls** — it is a fully original algorithmic implementation:

**1. Normalization**
All skill names are lowercased, punctuation-stripped, and resolved through a hand-built synonym map (`ml → machine learning`, `k8s → kubernetes`, `postgres → postgresql`, etc.)

**2. Fuzzy Matching**
`difflib.SequenceMatcher` compares each required JD skill against every candidate skill. A configurable threshold (default `0.72`) determines a match — this handles real-world variations like `postgres` vs `postgresql` or `REST` vs `REST API`.

**3. Priority Scoring**
Each missing skill receives a priority score:
```
priority = importance_weight × seniority_multiplier
```
Where `importance_weight` is `1.0` for must-haves and `0.5` for nice-to-haves, and `seniority_multiplier` adjusts gap severity based on role level (junior/mid/senior).

**4. Weak Skill Detection**
Skills present in the candidate profile but at a lower level than the role demands are flagged separately as "needs improvement" rather than fully missing — they receive upgrade course recommendations.

**5. Pathway Ordering (DFS)**
`pathway_builder.py` runs a recursive depth-first search over each course's `prereqs` list, automatically inserting dependencies before the courses that require them. A course only appears once even if it covers multiple gaps.

---

## Project Structure

```
skillmap-ai/
├── backend/
│   ├── main.py              # FastAPI app — 3 routes: /analyze /health /catalog
│   ├── parser.py            # Groq-powered resume + JD skill extraction
│   ├── gap_engine.py        # Original skill gap algorithm (pure Python)
│   ├── pathway_builder.py   # DFS dependency-aware course ordering
│   ├── reasoning.py         # Per-module + overall reasoning trace generator
│   ├── course_catalog.py    # 38-course static catalog across 9 domains
│   ├── models.py            # Pydantic v2 request/response schemas
│   ├── __init__.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── src/
│       ├── App.jsx              # 3-view state machine: Upload → Gap → Roadmap
│       ├── main.jsx             # React entry point
│       ├── api.js               # All backend calls (single fetch layer)
│       ├── index.css            # Ice Water dark theme
│       └── components/
│           ├── Uploader.jsx         # Drag & drop PDF + JD textarea
│           ├── SkillGapChart.jsx    # Score ring + tabbed skill breakdown
│           ├── RoadmapView.jsx      # Timeline with domain-colored modules
│           └── ReasoningTrace.jsx   # Expandable "why this module?" panel
└── README.md
```

---

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 18+
- Free Groq API key → [console.groq.com](https://console.groq.com)

### Backend

```bash
# 1. Go to backend folder
cd skillmap-ai/backend

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your Groq API key
# Windows:
set GROQ_API_KEY=your_key_here

# Mac/Linux:
export GROQ_API_KEY=your_key_here

# 4. Start the server
uvicorn main:app --reload --port 8000
```

Backend will be live at `http://localhost:8000`
Auto-generated API docs at `http://localhost:8000/docs`

### Frontend

```bash
# 1. Go to frontend folder
cd skillmap-ai/frontend

# 2. Install dependencies
npm install

# 3. Start dev server
npm run dev
```

Frontend will be live at `http://localhost:3000`

### Docker (optional)

```bash
# Build
docker build -t skillmap-ai .

# Run (pass your Groq key at runtime)
docker run -e GROQ_API_KEY=your_key_here -p 8000:8000 skillmap-ai
```

---

## Dependencies

### Backend (`requirements.txt`)
```
fastapi
uvicorn
python-multipart
pdfminer.six
google-generativeai
pydantic
groq
```

### Frontend (`package.json`)
```json
{
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.1",
    "vite": "^5.4.1"
  }
}
```

---

## Datasets & Sources

| Dataset | Usage |
|---|---|
| [Kaggle Resume Dataset](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset/data) | Reference for skill extraction prompt design and validation |
| [O*NET Database](https://www.onetcenter.org/db_releases.html) | Skill taxonomy and domain classification reference |
| [Kaggle Jobs & JD Dataset](https://www.kaggle.com/datasets/kshitizregmi/jobs-and-job-description) | JD parsing prompt validation across diverse roles |

Course catalog (`course_catalog.py`) is an **original curated dataset** of 38 courses across 9 domains built specifically for this project — covering both technical desk roles and operational/labor roles.

---

## API Reference

### `POST /analyze`
Main pipeline endpoint.

**Request:** `multipart/form-data`
- `resume` — PDF file
- `jd_text` — Job description as plain text

**Response:** JSON with `candidate`, `job`, `gap_report`, `pathway` (with reasoning traces)

### `GET /health`
Liveness check. Returns `{"status": "ok", "service": "Skill Map AI Backend"}`

### `GET /catalog`
Returns all 38 courses in the catalog with full metadata.

---

## Evaluation Criteria Mapping

| Criterion | Implementation |
|---|---|
| **Technical Sophistication (20%)** | Fuzzy matching (SequenceMatcher), synonym resolution, DFS dependency graph, weighted priority scoring |
| **Grounding & Reliability (15%)** | All courses strictly from `course_catalog.py` — LLM never generates course names or content |
| **Reasoning Trace (10%)** | Every module card has an expandable "Why this module?" explanation generated by LLaMA 3.3 70B |
| **Product Impact (10%)** | Tested across fresher, mid-level, and senior personas; cross-domain from software to logistics |
| **User Experience (15%)** | 3-view flow: Upload → Gap Analysis → Roadmap; Ice Water dark theme; domain-colored timeline |
| **Cross-Domain Scalability (10%)** | 9 domains: software engineering, data science, DevOps, cloud, security, operations, HR, finance, management |
| **Communication & Documentation (20%)** | This README + demo video + 5-slide technical deck |

---

## Team Gin&Tonic

**Neermay Sawant** · **Shrushti Nipane**

ARTPARK CodeForge Hackathon 2025
