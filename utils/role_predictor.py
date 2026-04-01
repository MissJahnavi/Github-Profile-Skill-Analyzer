import json
import os
from datetime import datetime, timezone


# ── Load mappings ───────────────────────────────────────────────────────────
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "skill_role_mapping.json")

with open(DATA_PATH, "r") as f:
    MAPPING = json.load(f)

ROLE_DEFINITIONS: dict = MAPPING["roles"]


# ── Experience level prediction ─────────────────────────────────────────────

def predict_experience_level(profile: dict,repos: list,total_stars: int) -> dict:
    score = 0

    created_at = profile.get("created_at", "")
    if created_at:
        try:
            created = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
            age_years = (datetime.now(timezone.utc) - created).days / 365
            age_score = min(20, age_years * 5)
            score += age_score
        except Exception:
            pass

    original_repos = [r for r in repos if not r.get("fork", False)]
    n_repos = len(original_repos)
    if n_repos >= 50:
        score += 25
    elif n_repos >= 30:
        score += 20
    elif n_repos >= 15:
        score += 15
    elif n_repos >= 8:
        score += 10
    elif n_repos >= 3:
        score += 5

    if total_stars >= 500:
        score += 25
    elif total_stars >= 100:
        score += 20
    elif total_stars >= 30:
        score += 15
    elif total_stars >= 10:
        score += 10
    elif total_stars >= 1:
        score += 5

    followers = profile.get("followers", 0)
    if followers >= 500:
        score += 15
    elif followers >= 100:
        score += 12
    elif followers >= 30:
        score += 8
    elif followers >= 10:
        score += 4

    repos_with_desc = sum(1 for r in original_repos if r.get("description"))
    repos_with_topics = sum(1 for r in original_repos if r.get("topics"))
    repos_with_license = sum(1 for r in original_repos if r.get("license"))

    quality_bonus = 0
    if n_repos > 0:
        quality_bonus += (repos_with_desc / n_repos) * 5
        quality_bonus += (repos_with_topics / n_repos) * 5
        quality_bonus += (repos_with_license / n_repos) * 5
    score += quality_bonus

    score = min(round(score), 100)

    if score >= 75:
        level = "Expert"
        explanation = (
            f"With {n_repos} repositories, {total_stars} stars, and {followers} followers, "
            "you demonstrate a mature, prolific GitHub presence. Your work clearly impacts others."
        )
    elif score >= 50:
        level = "Advanced"
        explanation = (
            f"Your portfolio of {n_repos} repos and {total_stars} stars shows strong technical depth. "
            "You're producing quality work with growing community recognition."
        )
    elif score >= 25:
        level = "Intermediate"
        explanation = (
            f"You have {n_repos} repositories and are building momentum. "
            "Focus on documentation, testing, and promoting standout projects."
        )
    else:
        level = "Beginner"
        explanation = (
            f"You're just getting started with {n_repos} repositories. "
            "Keep building — every project is a learning opportunity!"
        )

    return {"level": level, "score": score, "explanation": explanation}


def recommend_roles(skills: list[str], top_n: int = 5) -> list[dict]:
    skill_set = set(s.lower() for s in skills)
    results = []

    for role_name, role_data in ROLE_DEFINITIONS.items():
        role_skills = role_data["skills"]
        role_skills_lower = [s.lower() for s in role_skills]

        matched = [s for s in role_skills if s.lower() in skill_set]
        missing = [s for s in role_skills if s.lower() not in skill_set]

        if not role_skills:
            continue

        match_pct = round(len(matched) / len(role_skills) * 100, 1)

        if match_pct > 0:
            results.append({
                "role":           role_name,
                "match_pct":      match_pct,
                "matched_skills": matched,
                "missing_skills": missing[:5],  # Top 5 gaps
            })

    results.sort(key=lambda x: x["match_pct"], reverse=True)
    return results[:top_n]

def get_tech_stack_summary(skills: list[str], categorized: dict) -> dict:
    
    langs = categorized.get("Programming Languages", [])
    ml_skills = categorized.get("ML / AI", [])
    backend_skills = categorized.get("Backend", [])
    frontend_skills = categorized.get("Frontend", [])
    devops_skills = categorized.get("Cloud / DevOps", [])

    primary_lang = langs[0] if langs else "Not detected"

    # Determine specialization
    if len(ml_skills) >= 3:
        specialization = "Machine Learning / AI"
        stack_type = "ML-focused"
    elif len(backend_skills) >= 3 and len(frontend_skills) >= 3:
        specialization = "Full Stack Web Development"
        stack_type = "Full Stack"
    elif len(backend_skills) >= 3:
        specialization = "Backend Development"
        stack_type = "Backend"
    elif len(frontend_skills) >= 3:
        specialization = "Frontend Development"
        stack_type = "Frontend"
    elif len(devops_skills) >= 3:
        specialization = "DevOps / Cloud Engineering"
        stack_type = "DevOps"
    elif langs:
        specialization = f"{primary_lang} Development"
        stack_type = "General"
    else:
        specialization = "Exploring Technologies"
        stack_type = "Exploratory"

    return {
        "primary_language": primary_lang,
        "specialization": specialization,
        "stack_type": stack_type,
    }
