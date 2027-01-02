#!/usr/bin/env python3
"""Fetch live GitHub stats for Malfrmnsyhh into profile/stats.json.

Runs daily in GitHub Actions with GH_TOKEN (the workflow's GITHUB_TOKEN is
enough for public data). Uses GraphQL for the contribution calendar and
repository language bytes, and REST search for authored commit/PR totals.

Language aggregation policy (audited Jan 2027):
- Source: GitHub Linguist byte totals across owned, public, non-fork,
  non-archived repositories.
- Excludes the profile repository itself (`Malfrmnsyhh`) so profile automation
  scripts do not skew language share.
- Excludes `Jupyter Notebook` because `.ipynb` JSON embeds multi-megabyte
  base64 plot outputs rather than source code.
- Shows the top 4 languages plus an explicit `Other` bucket, rounded via the
  largest-remainder method so displayed percentages always sum to 100%.
"""
from __future__ import annotations

import collections
import datetime
import json
import os
import pathlib
import sys
import urllib.request

USER = "Malfrmnsyhh"
TOKEN = os.environ.get("GH_TOKEN", "")
OUT = pathlib.Path(__file__).parent / "stats.json"

EXCLUDED_LANGS = frozenset({"Jupyter Notebook"})
FEATURED_REPOS = (
    "DayDone",
    "thermalguard-dc-anomaly-detection",
    "Si-Pandu",
    "ANN-Backpropagation-Beras-Jatim",
    "Portfolio-Me",
    "MSDCFrontend-module-dc-ops",
)
MONTH_ABBR = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def req(url: str, data: bytes | None = None) -> dict:
    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "malfrmnsyhh-profile",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as resp:
        return json.load(resp)


def graphql(query: str, variables: dict | None = None) -> dict:
    payload: dict = {"query": query}
    if variables:
        payload["variables"] = variables
    body = req("https://api.github.com/graphql", json.dumps(payload).encode("utf-8"))
    if body.get("errors"):
        raise RuntimeError(f"GraphQL errors: {body['errors']}")
    return body["data"]["user"]


def fetch_all_public_repos() -> tuple[int, list[dict]]:
    """Fetch all owned public repositories with language byte breakdowns."""
    repos: list[dict] = []
    total_count = 0
    cursor: str | None = None

    query = """
    query($login: String!, $cursor: String) {
      user(login: $login) {
        repositories(
          first: 100
          after: $cursor
          ownerAffiliations: OWNER
          privacy: PUBLIC
          orderBy: {field: PUSHED_AT, direction: DESC}
        ) {
          totalCount
          pageInfo { hasNextPage endCursor }
          nodes {
            name
            url
            isFork
            isArchived
            stargazerCount
            pushedAt
            primaryLanguage { name }
            languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name } }
            }
          }
        }
      }
    }
    """
    while True:
        user = graphql(query, {"login": USER, "cursor": cursor})
        conn = user["repositories"]
        total_count = conn["totalCount"]
        repos.extend(conn["nodes"])
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cursor = conn["pageInfo"]["endCursor"]

    return total_count, repos


def round_percentages(items: list[tuple[str, int]]) -> list[list]:
    """Round byte counts to integer percentages summing to exactly 100."""
    total = sum(v for _, v in items)
    if total <= 0:
        return []
    raw = [(name, val * 100.0 / total) for name, val in items]
    floors = [int(pct) for _, pct in raw]
    remainder = 100 - sum(floors)
    order = sorted(
        range(len(raw)),
        key=lambda i: (raw[i][1] - floors[i], raw[i][1]),
        reverse=True,
    )
    for idx in order[:remainder]:
        floors[idx] += 1
    return [[raw[i][0], floors[i]] for i in range(len(raw)) if floors[i] > 0]


def format_month_range(start_ym: tuple[int, int], end_ym: tuple[int, int]) -> str:
    sy, sm = start_ym
    ey, em = end_ym
    if sy == ey:
        return f"{MONTH_ABBR[sm - 1]} – {MONTH_ABBR[em - 1]} {ey}"
    return f"{MONTH_ABBR[sm - 1]} {sy} – {MONTH_ABBR[em - 1]} {ey}"


def compute_rolling_monthly(days: list[dict]) -> tuple[list[dict], str]:
    """Aggregate the rolling 12 calendar months ending with the latest day."""
    last_date = datetime.date.fromisoformat(days[-1]["date"])
    ym_keys: list[tuple[int, int]] = []
    y, m = last_date.year, last_date.month
    for _ in range(12):
        ym_keys.append((y, m))
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    ym_keys.reverse()

    by_ym: collections.Counter[tuple[int, int]] = collections.Counter()
    for d in days:
        dt = datetime.date.fromisoformat(d["date"])
        by_ym[(dt.year, dt.month)] += int(d["contributionCount"])

    monthly = [
        {
            "ym": f"{yr:04d}-{mo:02d}",
            "month": MONTH_ABBR[mo - 1],
            "label": MONTH_ABBR[mo - 1][0],
            "count": by_ym[(yr, mo)],
        }
        for yr, mo in ym_keys
    ]
    return monthly, format_month_range(ym_keys[0], ym_keys[-1])


def compute_streaks(daily: list[int]) -> tuple[int, int]:
    """Compute (current_streak, longest_streak_in_calendar)."""
    current = 0
    for idx, count in enumerate(reversed(daily)):
        if count == 0:
            # Today (index 0 in reversed list) may still be empty early in UTC.
            if idx == 0:
                continue
            break
        current += 1

    longest = 0
    run = 0
    for count in daily:
        if count > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0

    return current, longest


def compute_languages(repos: list[dict]) -> list[list]:
    """Byte-weighted language share across public, non-fork, non-profile repos."""
    totals: collections.Counter[str] = collections.Counter()
    for r in repos:
        if r["isFork"] or r["isArchived"] or r["name"].lower() == USER.lower():
            continue
        for edge in r["languages"]["edges"]:
            lang = edge["node"]["name"]
            if lang in EXCLUDED_LANGS:
                continue
            totals[lang] += int(edge["size"])

    if not totals:
        raise RuntimeError("No language bytes found across eligible public repositories.")

    top4 = totals.most_common(4)
    top_sum = sum(v for _, v in top4)
    other = sum(totals.values()) - top_sum
    buckets = list(top4)
    if other > 0:
        buckets.append(("Other", other))
    return round_percentages(buckets)


def main() -> int:
    strict = "--strict" in sys.argv
    if not TOKEN:
        msg = "GH_TOKEN missing; keeping previous stats.json"
        print(msg, file=sys.stderr if strict else sys.stdout)
        return 1 if strict else 0

    # Discover account creation year first so all-time contribution sum is exact.
    meta = graphql(
        'query($login: String!) { user(login: $login) { createdAt } }',
        {"login": USER},
    )
    since_year = int(meta["createdAt"][:4])
    today = datetime.date.today()
    years = range(since_year, today.year + 1)

    aliases = "\n".join(
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", '
        f'to: "{y}-12-31T23:59:59Z") {{ contributionCalendar {{ totalContributions }} }}'
        for y in years
    )
    data = graphql(
        f"""
        query($login: String!) {{
          user(login: $login) {{
            followers {{ totalCount }}
            following {{ totalCount }}
            recent: contributionsCollection {{
              contributionCalendar {{
                totalContributions
                weeks {{ contributionDays {{ date contributionCount weekday }} }}
              }}
            }}
            {aliases}
          }}
        }}
        """,
        {"login": USER},
    )

    days = [
        d
        for w in data["recent"]["contributionCalendar"]["weeks"]
        for d in w["contributionDays"]
    ]
    days.sort(key=lambda d: d["date"])
    if not days:
        raise RuntimeError("Empty contribution calendar returned by GitHub GraphQL.")

    daily = [int(d["contributionCount"]) for d in days]
    first_date = datetime.date.fromisoformat(days[0]["date"])
    last_date = datetime.date.fromisoformat(days[-1]["date"])
    calendar_range = format_month_range(
        (first_date.year, first_date.month),
        (last_date.year, last_date.month),
    )

    streak, longest_streak = compute_streaks(daily)
    monthly, monthly_range = compute_rolling_monthly(days)

    weekday = [0] * 7
    for d in days:
        weekday[int(d["weekday"])] += int(d["contributionCount"])

    def search_count(path: str) -> int:
        return int(req(f"https://api.github.com/search/{path}")["total_count"])

    repo_total, repos = fetch_all_public_repos()
    eligible = [
        r
        for r in repos
        if not r["isFork"] and not r["isArchived"] and r["name"].lower() != USER.lower()
    ]
    langs = compute_languages(repos)

    top_starred = [
        {"name": r["name"], "stars": int(r["stargazerCount"]), "url": r["url"]}
        for r in sorted(
            (r for r in eligible if r["stargazerCount"] > 0),
            key=lambda r: (int(r["stargazerCount"]), r["pushedAt"]),
            reverse=True,
        )[:5]
    ]

    recent_repos = []
    for r in sorted(eligible, key=lambda r: r["pushedAt"], reverse=True)[:6]:
        prim = r["primaryLanguage"]["name"] if r.get("primaryLanguage") else None
        if not prim and r["languages"]["edges"]:
            prim = r["languages"]["edges"][0]["node"]["name"]
        recent_repos.append(
            {
                "name": r["name"],
                "url": r["url"],
                "language": prim or "Code",
                "stars": int(r["stargazerCount"]),
                "pushed_at": r["pushedAt"][:10],
            }
        )

    by_name = {r["name"]: r for r in repos}
    featured_meta = {}
    for name in FEATURED_REPOS:
        if name in by_name:
            r = by_name[name]
            prim = r["primaryLanguage"]["name"] if r.get("primaryLanguage") else None
            featured_meta[name] = {
                "stars": int(r["stargazerCount"]),
                "language": prim or "Code",
                "pushed_at": r["pushedAt"][:10],
                "url": r["url"],
            }

    stats = {
        "as_of": days[-1]["date"],
        "since": str(since_year),
        "contributions": sum(
            int(data[f"y{y}"]["contributionCalendar"]["totalContributions"])
            for y in years
        ),
        "last_year": int(data["recent"]["contributionCalendar"]["totalContributions"]),
        "commits": search_count(f"commits?q=author%3A{USER}+is%3Apublic&per_page=1"),
        "prs": search_count(f"issues?q=author%3A{USER}+type%3Apr+is%3Apublic&per_page=1"),
        "repos": int(repo_total),
        "followers": int(data["followers"]["totalCount"]),
        "following": int(data["following"]["totalCount"]),
        "streak": streak,
        "longest_streak": longest_streak,
        "active_days": sum(1 for v in daily if v > 0),
        "calendar_days": len(daily),
        "calendar_range": calendar_range,
        "monthly": monthly,
        "monthly_range": monthly_range,
        "weekday": weekday,
        "daily": daily,
        "daily_start_weekday": (first_date.weekday() + 1) % 7,  # Sunday=0
        "langs": langs,
        "lang_method": "bytes · public non-fork repos (excl. profile & notebooks)",
        "top_starred": top_starred,
        "recent_repos": recent_repos,
        "featured_meta": featured_meta,
    }

    OUT.write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        "stats.json updated:",
        {
            k: stats[k]
            for k in (
                "as_of",
                "contributions",
                "last_year",
                "streak",
                "longest_streak",
                "active_days",
                "monthly_range",
            )
        },
    )
    return 0


if __name__ == "__main__":
    strict_mode = "--strict" in sys.argv
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"fetch failed ({exc}); keeping previous stats.json", file=sys.stderr)
        sys.exit(1 if strict_mode else 0)
