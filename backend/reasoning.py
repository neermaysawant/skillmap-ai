# reasoning.py
# ---------------------------------------------------------------------------
# Generates the "why" behind every module in the learning pathway.
# This is what the judges mean by "Reasoning Trace (10%)".
#
# We use Gemini here because the explanations need to feel natural and
# context-aware, not template-y. But we keep the prompt tight so it
# doesn't hallucinate or go off-script.
# ---------------------------------------------------------------------------

import os
from groq import Groq


_api_key = os.environ.get("GROQ_API_KEY")
if not _api_key:
    raise ValueError("GROQ_API_KEY environment variable not set")
client = Groq(api_key=_api_key)


def _call_groq(prompt: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    return response.choices[0].message.content


# ── per-module trace ──────────────────────────────────────────────────────────

def generate_module_trace(
    module: dict,
    candidate_profile: dict,
    job_profile: dict,
    gap_report: dict
) -> str:
    """
    Returns a 2-3 sentence plain-English explanation for why this specific
    module was included in the learning path.

    Keeps it grounded — only references what's actually in the data.
    """
    role_title = job_profile.get("role_title", "this role")
    seniority = job_profile.get("seniority", "mid")
    candidate_domain = candidate_profile.get("domain", "your field")
    exp_years = candidate_profile.get("experience_years", 0)

    covers_gap = module.get("covers_gap", "")
    is_prereq = module.get("is_prereq", False)
    is_upgrade = module.get("is_upgrade", False)
    module_title = module.get("title", "")
    module_level = module.get("level", "")

    # build a context string that gives Gemini enough to work with
    context = f"""
Role: {role_title} ({seniority}-level)
Candidate experience: {exp_years} years in {candidate_domain}
Module: {module_title} ({module_level})
Why it was added: {"prerequisite for another module" if is_prereq else ("leveling up an existing skill" if is_upgrade else f"directly addresses missing skill: {covers_gap}")}
Matched skills candidate already has: {', '.join(gap_report.get('matched_skills', [])) or 'none listed'}
"""

    prompt = f"""
You are writing a short reasoning trace for a corporate onboarding system.
Explain in 2-3 sentences why the following module was included in this person's learning path.

Be specific and refer to the role and the candidate's background.
Do NOT use phrases like "Based on the data" or "According to the analysis".
Write as if you are a friendly learning advisor speaking directly to the candidate.
Keep it under 60 words total.

Context:
{context}
"""

    try:
        return _call_groq(prompt).strip()
    except Exception as e:
        print(f"[reasoning] trace generation failed for {module_title}: {e}")
        # fallback to a template-based reason so we never return blank
        return _fallback_trace(module, covers_gap, is_prereq, is_upgrade, role_title)


def _fallback_trace(module, covers_gap, is_prereq, is_upgrade, role_title) -> str:
    """Used when Gemini call fails — still returns something sensible."""
    title = module.get("title", "This module")
    if is_prereq:
        return f"{title} was added as a foundational prerequisite. Completing it first ensures you have the base knowledge needed for the modules ahead."
    elif is_upgrade:
        return f"You already have some exposure to this area, but {title} will bring you up to the level expected for {role_title}."
    elif covers_gap:
        return f"{title} directly addresses a gap in your profile. {covers_gap} is required for {role_title} and wasn't found in your resume."
    else:
        return f"{title} was recommended to strengthen your readiness for {role_title}."


# ── full pathway trace ────────────────────────────────────────────────────────

def generate_full_trace(pathway: dict, parsed_data: dict, gap_report: dict) -> dict:
    """
    Adds a `trace` field to every module in the pathway.
    Also generates an overall summary trace for the top of the roadmap page.

    Returns the pathway dict with traces injected.
    """
    candidate = parsed_data["candidate"]
    job = parsed_data["job"]

    modules = pathway.get("modules", [])

    print(f"[reasoning] generating traces for {len(modules)} modules...")

    for module in modules:
        trace = generate_module_trace(module, candidate, job, gap_report)
        module["trace"] = trace

    # overall summary trace
    pathway["overall_trace"] = _generate_overall_trace(pathway, parsed_data, gap_report)

    return pathway


def _generate_overall_trace(pathway: dict, parsed_data: dict, gap_report: dict) -> str:
    """
    A short paragraph shown at the top of the roadmap — explains the
    overall strategy behind this person's learning path.
    """
    candidate = parsed_data["candidate"]
    job = parsed_data["job"]

    role_title = job.get("role_title", "the target role")
    seniority = job.get("seniority", "mid")
    match_pct = gap_report.get("match_percentage", 0)
    total_hours = pathway.get("total_hours", 0)
    est_weeks = pathway.get("estimated_weeks", 0)
    n_modules = len(pathway.get("modules", []))
    summary = gap_report.get("summary", "")

    prompt = f"""
You are summarizing a personalized onboarding plan for a new hire.

Write a 3-4 sentence paragraph that explains:
1. How well the candidate currently matches the role
2. What the overall learning strategy is (e.g. fill critical gaps first, then level up)
3. A realistic expectation for completion

Tone: professional but encouraging. No bullet points. No markdown.
Do NOT invent specific course names or skills not mentioned below.
Keep it under 80 words.

Facts to use:
- Role: {role_title} ({seniority}-level)
- Current match: {match_pct}%
- Modules in path: {n_modules}
- Total study hours: {total_hours}
- Estimated completion at 10hr/week: {est_weeks} weeks
- Gap summary: {summary}
"""

    try:
        return _call_groq(prompt).strip()
    except Exception as e:
        print(f"[reasoning] overall trace failed: {e}")
        return (
            f"Your current profile matches {match_pct}% of the requirements for {role_title}. "
            f"This pathway covers {n_modules} modules totalling {total_hours} hours, "
            f"estimated at {est_weeks} weeks at a 10-hour weekly pace. "
            f"Must-have gaps are prioritized first, followed by recommended upskilling."
        )


# ── quick test ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    dummy_module = {
        "order": 1,
        "course_id": "py_basics",
        "title": "Python Programming Fundamentals",
        "level": "beginner",
        "domain": "software engineering",
        "duration_hr": 12,
        "covers_gap": "Python",
        "is_prereq": False,
        "is_upgrade": False,
    }

    dummy_candidate = {
        "domain": "data entry",
        "experience_years": 1,
    }

    dummy_job = {
        "role_title": "Junior Data Analyst",
        "seniority": "junior",
    }

    dummy_gap = {
        "matched_skills": ["Excel"],
        "match_percentage": 30.0,
        "summary": "Significant gaps found."
    }

    trace = generate_module_trace(dummy_module, dummy_candidate, dummy_job, dummy_gap)
    print("Module trace:")
    print(trace)
