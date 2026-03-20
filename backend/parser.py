import os
import json
import re
import time
from groq import Groq
from pdfminer.high_level import extract_text
from io import BytesIO


_api_key = os.environ.get("GROQ_API_KEY")
if not _api_key:
    raise ValueError("GROQ_API_KEY environment variable not set")
client = Groq(api_key=_api_key)


def _call_groq(prompt: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )
    return response.choices[0].message.content


# ── helpers ────────────────────────────────────────────────────────────────────

def pdf_to_text(file_bytes: bytes) -> str:
    """Pull raw text out of a PDF. Returns empty string on failure."""
    try:
        return extract_text(BytesIO(file_bytes))
    except Exception as e:
        print(f"[parser] pdf extraction failed: {e}")
        return ""


def _clean_json_response(raw: str) -> str:
    """
    Gemini sometimes wraps JSON in markdown fences.
    Strip those out before we try to parse.
    """
    raw = raw.strip()
    # remove ```json ... ``` or ``` ... ```
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?", "", raw)
        raw = re.sub(r"```$", "", raw)
    return raw.strip()


# ── core extraction ────────────────────────────────────────────────────────────

def extract_skills_from_resume(resume_text: str) -> dict:
    """
    Send the resume to Gemini and get back a structured skill profile.
    
    Returns a dict like:
    {
        "technical_skills": [{"skill": "Python", "level": "advanced"}, ...],
        "soft_skills": ["communication", ...],
        "experience_years": 3,
        "domain": "software engineering"
    }
    """
    prompt = f"""
You are a resume parser for a corporate onboarding system.

Given the resume text below, extract all skills and return ONLY a valid JSON object.
No explanation, no markdown, just raw JSON.

JSON format:
{{
    "technical_skills": [
        {{"skill": "<skill name>", "level": "<beginner|intermediate|advanced>"}}
    ],
    "soft_skills": ["<skill>", ...],
    "experience_years": <number or 0 if fresher>,
    "domain": "<primary domain e.g. software engineering, data science, logistics, etc.>",
    "education": "<highest qualification in one line>"
}}

Rules:
- Infer skill level from context (years used, project complexity, certifications)
- If a skill is mentioned without context, default level to "intermediate"
- Keep skill names concise and standardized (e.g. "Machine Learning" not "ML/AI stuff")
- Extract a maximum of 30 technical skills

Resume:
\"\"\"
{resume_text[:4000]}
\"\"\"
"""
    try:
        cleaned = _clean_json_response(_call_groq(prompt))
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"[parser] resume JSON parse error: {e}")
        # return a safe empty structure so the pipeline doesn't crash
        return {
            "technical_skills": [],
            "soft_skills": [],
            "experience_years": 0,
            "domain": "unknown",
            "education": ""
        }
    except Exception as e:
        print(f"[parser] gemini call failed for resume: {e}")
        raise


def extract_skills_from_jd(jd_text: str) -> dict:
    """
    Parse a job description and pull out what the role actually demands.

    Returns:
    {
        "required_skills": [{"skill": "...", "importance": "must-have|nice-to-have"}],
        "role_title": "...",
        "seniority": "junior|mid|senior",
        "domain": "..."
    }
    """
    prompt = f"""
You are a job description analyst for a corporate HR system.

Parse the job description below and return ONLY a valid JSON object. No markdown, no explanation.

JSON format:
{{
    "required_skills": [
        {{"skill": "<skill name>", "importance": "<must-have|nice-to-have>"}}
    ],
    "role_title": "<exact job title>",
    "seniority": "<junior|mid|senior>",
    "domain": "<primary domain>",
    "responsibilities": ["<one line summary>", ...]
}}

Rules:
- Separate "must-have" (explicitly required) from "nice-to-have" (preferred/bonus)
- Standardize skill names the same way a resume parser would
- responsibilities: max 5 bullet points, each one sentence

Job Description:
\"\"\"
{jd_text[:3000]}
\"\"\"
"""
    try:
        cleaned = _clean_json_response(_call_groq(prompt))
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"[parser] JD JSON parse error: {e}")
        return {
            "required_skills": [],
            "role_title": "Unknown Role",
            "seniority": "mid",
            "domain": "unknown",
            "responsibilities": []
        }
    except Exception as e:
        print(f"[parser] gemini call failed for JD: {e}")
        raise


# ── unified entry point ────────────────────────────────────────────────────────

def parse_documents(resume_bytes: bytes, jd_text: str) -> dict:
    """
    Main function called by the FastAPI route.
    Takes raw PDF bytes for the resume and plain text for the JD.

    Returns combined parsed data that the gap engine will consume.
    """
    resume_text = pdf_to_text(resume_bytes)

    if not resume_text.strip():
        raise ValueError("Could not extract text from the resume PDF. Is it a scanned image?")

    if not jd_text.strip():
        raise ValueError("Job description text is empty.")

    print("[parser] extracting resume skills...")
    candidate_profile = extract_skills_from_resume(resume_text)

    print("[parser] extracting JD requirements...")
    job_profile = extract_skills_from_jd(jd_text)

    return {
        "candidate": candidate_profile,
        "job": job_profile,
        # pass raw text along for the reasoning module later
        "raw": {
            "resume_snippet": resume_text[:500],
            "jd_snippet": jd_text[:300]
        }
    }


# ── quick local test ───────────────────────────────────────────────────────────
# run:  python parser.py
# (only runs when you execute this file directly, not when imported)

if __name__ == "__main__":
    sample_resume = """
    John Doe
    Software Engineer | 3 years experience
    Skills: Python (advanced), Django, REST APIs, PostgreSQL, basic Docker knowledge
    Education: B.Tech Computer Science, 2021
    Projects: Built an internal HR dashboard using React + FastAPI
    """

    sample_jd = """
    Role: Backend Engineer
    We are looking for a mid-level backend engineer with strong Python skills.
    Must have: Python, FastAPI or Django, PostgreSQL, Docker, REST API design
    Nice to have: Kubernetes, Redis, CI/CD pipelines
    You will be responsible for building scalable microservices and maintaining production systems.
    """

    result = parse_documents(sample_resume.encode(), sample_jd)
    print(json.dumps(result, indent=2))
