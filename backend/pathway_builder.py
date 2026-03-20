# pathway_builder.py
# ---------------------------------------------------------------------------
# Takes the gap report from gap_engine and maps it to an ordered sequence
# of courses from the catalog.
#
# The ordering uses a simple dependency-aware topological sort so that
# prerequisites always appear before the courses that need them.
# No LLM here — this is pure graph logic.
# ---------------------------------------------------------------------------

from difflib import SequenceMatcher
from course_catalog import COURSES, get_course_by_id


FUZZY_THRESHOLD = 0.68   # slightly looser than gap_engine since we're matching to catalog tags


# ── fuzzy tag matching ────────────────────────────────────────────────────────

def _tag_similarity(skill: str, tag: str) -> float:
    a = skill.lower().strip()
    b = tag.lower().strip()
    return SequenceMatcher(None, a, b).ratio()


def _find_courses_for_skill(skill: str, already_included: set) -> list[dict]:
    """
    Given a missing skill name, find all catalog courses that cover it.
    Skips courses already in the roadmap.
    """
    matches = []
    skill_norm = skill.lower().strip()

    for course in COURSES:
        if course["id"] in already_included:
            continue

        for tag in course["skill_tags"]:
            sim = _tag_similarity(skill_norm, tag)
            if sim >= FUZZY_THRESHOLD:
                matches.append((course, sim))
                break   # one match per course is enough

    # sort by similarity score descending, return just the course dicts
    matches.sort(key=lambda x: x[1], reverse=True)
    return [m[0] for m in matches]


# ── dependency resolution ─────────────────────────────────────────────────────

def _resolve_prereqs(course_id: str, included: set, resolved: list):
    """
    Recursive DFS to pull in prerequisites before the course itself.
    Mutates `resolved` in place — adds course ids in dependency order.
    """
    course = get_course_by_id(course_id)
    if not course or course_id in included:
        return

    for prereq_id in course.get("prereqs", []):
        if prereq_id not in included:
            _resolve_prereqs(prereq_id, included, resolved)

    if course_id not in included:
        resolved.append(course_id)
        included.add(course_id)


def _build_ordered_course_list(skill_gaps: list[dict]) -> list[dict]:
    """
    Takes prioritized skill gaps and returns an ordered list of courses
    with prereqs inserted automatically.

    Steps:
    1. For each missing skill (priority order), find matching courses
    2. For each matched course, resolve its prereqs first
    3. Deduplicate — a course only appears once even if it covers multiple gaps
    """
    included_ids = set()
    ordered_ids = []

    for gap in skill_gaps:
        skill = gap["skill"]
        courses = _find_courses_for_skill(skill, set())   # pass empty set to get all candidates

        if not courses:
            continue

        # take the best matching course for this skill
        best = courses[0]
        _resolve_prereqs(best["id"], included_ids, ordered_ids)

    # now fetch full course objects
    result = []
    for cid in ordered_ids:
        course = get_course_by_id(cid)
        if course:
            result.append(course)

    return result


# ── weak skill handling ───────────────────────────────────────────────────────

def _get_upgrade_courses(weak_skills: list[dict], included_ids: set) -> list[dict]:
    """
    For skills the candidate has but at a lower level than needed,
    find intermediate/advanced courses to level them up.
    These get appended after the main gap courses.
    """
    upgrade_courses = []

    for weak in weak_skills:
        skill = weak["skill"]
        needed_level_rank = {"junior": 1, "mid": 2, "senior": 3}
        target_rank = needed_level_rank.get(weak.get("required_level", "mid"), 2)

        for course in COURSES:
            if course["id"] in included_ids:
                continue
            level_rank = {"beginner": 1, "intermediate": 2, "advanced": 3}
            course_rank = level_rank.get(course["level"], 1)

            # only suggest courses that are at or above the target level
            if course_rank < target_rank:
                continue

            for tag in course["skill_tags"]:
                if _tag_similarity(skill.lower(), tag) >= FUZZY_THRESHOLD:
                    upgrade_courses.append(course)
                    included_ids.add(course["id"])
                    break

    return upgrade_courses


# ── main entry point ──────────────────────────────────────────────────────────

def build_pathway(gap_report: dict, parsed_data: dict) -> dict:
    """
    Combines gap analysis + catalog matching into a full learning pathway.

    Returns:
    {
        "modules": [
            {
                "order": int,
                "course_id": str,
                "title": str,
                "level": str,
                "domain": str,
                "duration_hr": int,
                "description": str,
                "covers_gap": str,      # which missing skill triggered this
                "is_prereq": bool,      # true if added as a dependency, not directly requested
                "is_upgrade": bool,     # true if leveling up an existing skill
            },
            ...
        ],
        "total_hours": int,
        "phase_breakdown": {...},       # hours split by domain
        "estimated_weeks": float,       # assuming 10hr/week study pace
    }
    """
    missing_skills = gap_report.get("missing_skills", [])
    weak_skills = gap_report.get("weak_skills", [])

    # build main gap courses
    ordered_courses = _build_ordered_course_list(missing_skills)

    # track what we've included so far
    included_ids = {c["id"] for c in ordered_courses}

    # append upgrade courses for weak skills
    upgrade_courses = _get_upgrade_courses(weak_skills, included_ids)

    # figure out which course covers which gap (for the reasoning trace)
    gap_coverage_map = _build_gap_coverage_map(missing_skills, ordered_courses)

    # combine everything
    all_courses = ordered_courses + upgrade_courses

    if not all_courses:
        return {
            "modules": [],
            "total_hours": 0,
            "phase_breakdown": {},
            "estimated_weeks": 0,
            "message": "No significant skill gaps found. Candidate appears well-suited for this role."
        }

    # build the final module list
    modules = []
    direct_course_ids = {c["id"] for c in ordered_courses}
    upgrade_ids = {c["id"] for c in upgrade_courses}

    # figure out which ones are prereqs (pulled in by dependency, not directly matched)
    directly_matched_ids = set()
    for gap in missing_skills:
        candidates = _find_courses_for_skill(gap["skill"], set())
        if candidates:
            directly_matched_ids.add(candidates[0]["id"])

    for idx, course in enumerate(all_courses, start=1):
        is_prereq = course["id"] not in directly_matched_ids and course["id"] not in upgrade_ids
        is_upgrade = course["id"] in upgrade_ids
        covers_gap = gap_coverage_map.get(course["id"], "")

        modules.append({
            "order": idx,
            "course_id": course["id"],
            "title": course["title"],
            "level": course["level"],
            "domain": course["domain"],
            "duration_hr": course["duration_hr"],
            "description": course["description"],
            "prereqs": course.get("prereqs", []),
            "covers_gap": covers_gap,
            "is_prereq": is_prereq,
            "is_upgrade": is_upgrade,
        })

    # totals
    total_hours = sum(m["duration_hr"] for m in modules)
    estimated_weeks = round(total_hours / 10, 1)   # 10hr/week assumption

    # domain breakdown
    phase_breakdown = {}
    for m in modules:
        domain = m["domain"]
        phase_breakdown[domain] = phase_breakdown.get(domain, 0) + m["duration_hr"]

    return {
        "modules": modules,
        "total_hours": total_hours,
        "phase_breakdown": phase_breakdown,
        "estimated_weeks": estimated_weeks,
    }


def _build_gap_coverage_map(missing_skills: list[dict], courses: list[dict]) -> dict:
    """Maps course_id → which gap skill it was added to cover."""
    coverage = {}
    for gap in missing_skills:
        candidates = _find_courses_for_skill(gap["skill"], set())
        if candidates:
            # only tag the best match course, not all of them
            coverage[candidates[0]["id"]] = gap["skill"]
    return coverage


# ── quick test ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import json

    dummy_gap = {
        "missing_skills": [
            {"skill": "FastAPI", "importance": "must-have", "priority_score": 1.0, "reason": "..."},
            {"skill": "Docker", "importance": "must-have", "priority_score": 0.9, "reason": "..."},
            {"skill": "Redis", "importance": "nice-to-have", "priority_score": 0.4, "reason": "..."},
        ],
        "weak_skills": [
            {"skill": "PostgreSQL", "current_level": "beginner", "required_level": "mid", "importance": "must-have"}
        ],
        "matched_skills": ["Python", "Django"],
        "match_percentage": 40.0,
        "seniority_gap": "slight",
        "summary": "Moderate match."
    }

    dummy_parsed = {
        "candidate": {"experience_years": 2, "domain": "software engineering"},
        "job": {"role_title": "Backend Engineer", "seniority": "mid"}
    }

    pathway = build_pathway(dummy_gap, dummy_parsed)
    print(json.dumps(pathway, indent=2))
