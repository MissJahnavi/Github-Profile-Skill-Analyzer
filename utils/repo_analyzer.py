from datetime import datetime, timezone
from typing import Optional


WEIGHTS = {
    "stars":           0.25,
    "forks":           0.15,
    "recency":         0.20,
    "has_description": 0.10,
    "has_topics":      0.10,
    "has_license":     0.08,
    "not_archived":    0.07,
    "size":            0.05,
}


def score_repository(repo: dict) -> float:
    score = 0.0

    stars = repo.get("stars", 0)
    if stars > 0:
        import math
        star_score = min(100, math.log10(stars + 1) * 50)
    else:
        star_score = 0
    score += WEIGHTS["stars"] * star_score

    forks = repo.get("forks", 0)
    if forks > 0:
        import math
        fork_score = min(100, math.log10(forks + 1) * 50)
    else:
        fork_score = 0
    score += WEIGHTS["forks"] * fork_score

    recency_score = _compute_recency_score(repo.get("pushed_at", "") or repo.get("updated_at", ""))
    score += WEIGHTS["recency"] * recency_score

    score += WEIGHTS["has_description"] * (100 if repo.get("description") else 0)

    score += WEIGHTS["has_topics"] * (100 if repo.get("topics") else 0)

    score += WEIGHTS["has_license"] * (100 if repo.get("license") else 0)

    score += WEIGHTS["not_archived"] * (100 if not repo.get("archived", False) else 0)

    size_kb = repo.get("size", 0)
    size_score = min(100, (size_kb / 500) * 100) if size_kb > 0 else 0
    score += WEIGHTS["size"] * size_score

    return round(min(score, 100), 1)


def analyze_repos(repos: list) -> list[dict]:
    scored = []
    for repo in repos:
        if repo.get("fork", False):
            continue
        repo_copy = dict(repo)
        repo_copy["quality_score"] = score_repository(repo)
        scored.append(repo_copy)

    return sorted(scored, key=lambda r: r["quality_score"], reverse=True)


def compute_portfolio_metrics(repos: list, skills: list) -> dict:
   
    original = [r for r in repos if not r.get("fork", False)]
    scored_repos = analyze_repos(repos)

    total_stars = sum(r.get("stars", 0) for r in original)
    total_forks = sum(r.get("forks", 0) for r in original)
    avg_score = (
        sum(r["quality_score"] for r in scored_repos) / len(scored_repos)
        if scored_repos else 0
    )
    top_repo = scored_repos[0] if scored_repos else None

    import math

    qty_score = min(40, math.log10(max(len(original), 1) + 1) * 25)

    quality_score = avg_score * 0.30

    diversity_score = min(20, len(skills) * 1.2)

    community_score = min(10, math.log10(max(total_stars + total_forks, 1) + 1) * 4)

    portfolio_score = round(qty_score + quality_score + diversity_score + community_score, 1)

    strengths, weaknesses = _analyze_strengths_weaknesses(
        repos=original,
        skills=skills,
        total_stars=total_stars,
        avg_score=avg_score,
    )

    return {
        "portfolio_score": portfolio_score,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "original_repos": len(original),
        "avg_repo_score": round(avg_score, 1),
        "top_repo": top_repo,
        "skill_diversity": len(skills),
        "strengths": strengths,
        "weaknesses": weaknesses,
    }


def get_language_breakdown(repos: list) -> dict[str, int]:
    from collections import Counter
    counter = Counter()
    for r in repos:
        if not r.get("fork") and r.get("language"):
            counter[r["language"]] += 1
    return dict(counter.most_common())


def get_activity_timeline(repos: list) -> list[dict]:
    dated = []
    for r in repos:
        if r.get("pushed_at"):
            dated.append({
                "name": r["name"],
                "pushed_at": r["pushed_at"],
                "stars": r.get("stars", 0),
            })
    return sorted(dated, key=lambda x: x["pushed_at"], reverse=True)



def _compute_recency_score(date_str: str) -> float:
    if not date_str:
        return 0
    try:
        pushed = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        days_old = max((now - pushed).days, 0)

        if days_old <= 30:
            return 100
        elif days_old <= 90:
            return 80
        elif days_old <= 180:
            return 60
        elif days_old <= 365:
            return 40
        elif days_old <= 730:
            return 20
        else:
            return 5
    except Exception:
        return 0


def _analyze_strengths_weaknesses(
    repos: list, skills: list, total_stars: int, avg_score: float
) -> tuple[list[str], list[str]]:
    strengths = []
    weaknesses = []

    n = len(repos)

    
    if n >= 20:
        strengths.append(f"Active contributor with {n} original repositories")
    elif n >= 8:
        strengths.append(f"Good portfolio size with {n} repositories")
    else:
        weaknesses.append("Portfolio has fewer than 8 original repositories — build more!")

   
    if total_stars >= 100:
        strengths.append(f"Strong community recognition ({total_stars} total stars)")
    elif total_stars >= 20:
        strengths.append(f"Growing community interest ({total_stars} stars)")
    elif total_stars == 0:
        weaknesses.append("No stars yet — promote your work to grow visibility")

    
    if len(skills) >= 15:
        strengths.append("Broad, versatile skill set across multiple domains")
    elif len(skills) >= 8:
        strengths.append("Healthy skill diversity across technologies")
    else:
        weaknesses.append("Limited skill breadth detected — explore new technologies")

    
    if avg_score >= 65:
        strengths.append("High-quality repositories with good documentation")
    elif avg_score >= 40:
        strengths.append("Decent repository quality overall")
    else:
        weaknesses.append("Repository quality is low — add descriptions, topics, and licenses")

    
    repos_with_desc = sum(1 for r in repos if r.get("description"))
    desc_pct = (repos_with_desc / n * 100) if n > 0 else 0
    if desc_pct >= 70:
        strengths.append("Most repositories are well-documented")
    elif desc_pct < 40:
        weaknesses.append("Many repositories lack descriptions — add them for better discoverability")

    
    repos_with_topics = sum(1 for r in repos if r.get("topics"))
    topic_pct = (repos_with_topics / n * 100) if n > 0 else 0
    if topic_pct < 30:
        weaknesses.append("Few repositories have topic tags — tagging improves searchability")

    return strengths[:4], weaknesses[:4]
