#!/usr/bin/env python3
"""Fetch live GitHub profile telemetry for Beaner67 into data/github_data.json."""
import datetime
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

USERNAME = "Beaner67"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_PATH = os.path.join(ROOT, "data", "github_data.json")

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    login
    repositories(first: 50, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        url
        homepageUrl
        stargazerCount
        isFork
        pushedAt
        primaryLanguage { name }
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
            weekday
          }
        }
      }
    }
  }
}
"""


def get_token():
    for key in ("PROFILE_TOKEN", "GITHUB_TOKEN", "GH_TOKEN"):
        val = os.environ.get(key, "").strip()
        if val:
            return val
    try:
        res = subprocess.run(
            ["gh", "auth", "token"],
            capture_output=True,
            text=True,
            check=True,
        )
        tok = res.stdout.strip()
        if tok:
            return tok
    except Exception:
        pass
    return ""


def fetch_graphql(token):
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Beaner67-Profile-Renderer",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request("https://api.github.com/graphql", data=payload, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL errors: {body['errors']}")
    return body["data"]["user"]


def normalize(user):
    repos = user["repositories"]["nodes"]
    lang_bytes = {}
    repo_stars = {}
    for r in repos:
        repo_stars[r["name"]] = r["stargazerCount"]
        if r["name"] == USERNAME:
            continue
        for edge in r["languages"]["edges"]:
            lname = edge["node"]["name"]
            # Group tiny batch/shell config scripts under Shell/Other later, keep real code totals
            lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge["size"])

    total_bytes = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    # Keep top 4 named languages + collapse remainder into Other
    top_langs = []
    other_bytes = 0
    for idx, (name, b) in enumerate(sorted_langs):
        if idx < 4:
            top_langs.append({"name": name, "bytes": b, "pct": round((b / total_bytes) * 100.0, 1)})
        else:
            other_bytes += b
    if other_bytes > 0:
        top_langs.append({"name": "Other", "bytes": other_bytes, "pct": round((other_bytes / total_bytes) * 100.0, 1)})

    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    active_days = 0
    max_day = 0
    norm_weeks = []
    for w in weeks:
        days = []
        for d in w["contributionDays"]:
            c = int(d["contributionCount"])
            if c > 0:
                active_days += 1
            if c > max_day:
                max_day = c
            days.append({"date": d["date"], "count": c, "weekday": int(d["weekday"])})
        norm_weeks.append(days)

    return {
        "username": user["login"],
        "updated_at": datetime.date.today().isoformat(),
        "total_contributions": int(cal["totalContributions"]),
        "total_commits": int(user["contributionsCollection"]["totalCommitContributions"]),
        "active_days": active_days,
        "max_day_count": max_day,
        "original_repos_count": len([r for r in repos if r["name"] != USERNAME]),
        "repo_stars": repo_stars,
        "languages": top_langs,
        "weeks": norm_weeks,
    }


def main():
    token = get_token()
    if not token:
        print("No GitHub token found; keeping existing data/github_data.json if present.", file=sys.stderr)
        if os.path.exists(OUT_PATH):
            return 0
        sys.exit(1)

    user = fetch_graphql(token)
    data = normalize(user)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(
        f"Updated {OUT_PATH}: contribs={data['total_contributions']}, "
        f"commits={data['total_commits']}, active_days={data['active_days']}, "
        f"repos={data['original_repos_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
