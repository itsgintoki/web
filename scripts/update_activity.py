#!/usr/bin/env python3
"""Refresh activity.json from the GitHub GraphQL API (token supplied via GITHUB_TOKEN)."""
from __future__ import annotations
import json, math, os, re, sys, urllib.error, urllib.request
from pathlib import Path

API_URL = "https://api.github.com/graphql"
USER_AGENT = "itsgintoki-portfolio-activity/1.0"
OUTPUT = Path(__file__).resolve().parent.parent / "activity.json"
METRICS = ("Commits", "Pull requests", "Code review", "Issues")
REPO_SEL = "repository { nameWithOwner owner { __typename login avatarUrl } } contributions { totalCount }"
QUERY = f"""query PortfolioActivity($login: String!) {{
  user(login: $login) {{
    contributionsCollection {{
      totalCommitContributions totalIssueContributions totalPullRequestContributions totalPullRequestReviewContributions
      contributionCalendar {{ totalContributions weeks {{ contributionDays {{ date contributionCount }} }} }}
      commitContributionsByRepository(maxRepositories: 100) {{ {REPO_SEL} }}
      issueContributionsByRepository(maxRepositories: 100) {{ {REPO_SEL} }}
      pullRequestContributionsByRepository(maxRepositories: 100) {{ {REPO_SEL} }}
      pullRequestReviewContributionsByRepository(maxRepositories: 100) {{ {REPO_SEL} }}
    }}
    repositoriesContributedTo(first: 10, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, PULL_REQUEST_REVIEW], includeUserRepositories: true) {{
      totalCount nodes {{ nameWithOwner owner {{ __typename login avatarUrl }} }}
    }}
  }}
}}"""

def fail(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)

def fetch_activity(login: str) -> dict:
    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
    if not token: fail("set GITHUB_TOKEN (or GH_TOKEN) to a GitHub API token")
    req = urllib.request.Request(
        API_URL, data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "Accept": "application/vnd.github+json", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp: body = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        fail(f"GitHub API returned HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:600]}")
    except Exception as exc:
        fail(f"could not query the GitHub API: {exc}")
    try: result = json.loads(body)
    except json.JSONDecodeError as exc: fail(f"could not parse the GitHub API response: {exc}")
    if result.get("errors"): fail("GitHub API error: " + "; ".join(str(e.get("message", "unknown error")) for e in result["errors"]))
    user = result.get("data", {}).get("user")
    if not isinstance(user, dict): fail(f"GitHub user {login!r} was not found")
    return user

def percentage_mix(counts: dict[str, int]) -> dict[str, int]:
    """Exact integer largest-remainder rounding so percentages sum to 100 when total > 0."""
    total = sum(counts.values())
    if total <= 0: return {m: 0 for m in METRICS}
    rounded, rem = {}, {}
    for m in METRICS: rounded[m], rem[m] = divmod(counts[m] * 100, total)
    ranked = sorted(METRICS, key=lambda m: (rem[m], -METRICS.index(m)), reverse=True)
    for m in ranked[:100 - sum(rounded.values())]: rounded[m] += 1
    return rounded

def _repo_rec(name: str, owner: dict) -> dict:
    return {"name": name, "count": 0, "owner": {"type": owner.get("__typename"), "login": owner.get("login"), "avatar": owner.get("avatarUrl")}}

def collect_repositories(collection: dict) -> dict[str, dict]:
    repos: dict[str, dict] = {}
    for g in ("commitContributionsByRepository", "issueContributionsByRepository", "pullRequestContributionsByRepository", "pullRequestReviewContributionsByRepository"):
        for entry in collection.get(g) or []:
            repo = entry.get("repository") or {}
            name = repo.get("nameWithOwner")
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name): continue
            c = entry.get("contributions", {}).get("totalCount", 0)
            repos.setdefault(name, _repo_rec(name, repo.get("owner") or {}))["count"] += (c if isinstance(c, int) and c >= 0 else 0)
    return repos

def fallback_repositories(connection: dict) -> dict[str, dict]:
    return {
        node["nameWithOwner"]: _repo_rec(node["nameWithOwner"], node.get("owner") or {})
        for node in (connection.get("nodes") or [])
        if isinstance(node.get("nameWithOwner"), str) and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", node["nameWithOwner"])
    }

def build_snapshot(login: str, user: dict) -> dict:
    col = user.get("contributionsCollection")
    if not isinstance(col, dict): fail("GitHub API response did not include a contributions collection")
    counts = {"Commits": col.get("totalCommitContributions", 0), "Pull requests": col.get("totalPullRequestContributions", 0), "Code review": col.get("totalPullRequestReviewContributions", 0), "Issues": col.get("totalIssueContributions", 0)}
    for m, v in counts.items():
        if not isinstance(v, int) or v < 0: fail(f"invalid {m} contribution count from the GitHub API")
    cal = col.get("contributionCalendar") or {}
    total_contributions = cal.get("totalContributions")
    if not isinstance(total_contributions, int) or total_contributions < 0: fail("invalid contribution calendar total from the GitHub API")
    days = [
        {"date": d.get("date"), "count": d.get("contributionCount")}
        for w in (cal.get("weeks") or []) for d in (w.get("contributionDays") or [])
        if isinstance(d.get("date"), str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d["date"]) and isinstance(d.get("contributionCount"), int) and d["contributionCount"] >= 0
    ]
    if not days: fail("GitHub API response did not include contribution calendar days")
    days.sort(key=lambda d: d["date"])
    max_c = max(int(d["count"]) for d in days)
    for d in days: d["level"] = 0 if max_c == 0 else min(4, math.ceil(int(d["count"]) / max_c * 4))

    conn = user.get("repositoriesContributedTo") or {}
    repos = collect_repositories(col) or fallback_repositories(conn)
    ordered = sorted(repos.values(), key=lambda r: (-r["count"], r["name"].lower()))
    top = [r["name"] for r in ordered[:3]]
    tot_r = conn.get("totalCount")
    other = max(0, (tot_r if isinstance(tot_r, int) and tot_r >= 0 else len(repos)) - len(top))
    orgs, seen = [], set()
    for r in ordered:
        o = r["owner"]; lg, av = o.get("login"), o.get("avatar")
        if o.get("type") == "Organization" and isinstance(lg, str) and re.fullmatch(r"[A-Za-z0-9_.-]+", lg) and lg not in seen and isinstance(av, str) and av.startswith("https://"):
            seen.add(lg); orgs.append({"login": lg, "avatar": av})
            if len(orgs) == 3: break
    return {"percentages": percentage_mix(counts), "contributedTo": top, "otherRepositories": other, "organizations": orgs, "totalContributions": total_contributions, "contributions": days}

def main() -> None:
    login = (os.environ.get("GITHUB_LOGIN") or "itsgintoki").strip()
    if not re.fullmatch(r"[A-Za-z0-9-]+", login): fail("GITHUB_LOGIN must be a valid GitHub username")
    snap = build_snapshot(login, fetch_activity(login))
    OUTPUT.write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT}: {snap['totalContributions']} contributions, {snap['percentages']}")

if __name__ == "__main__":
    main()
