#!/usr/bin/env python3
"""Fetch live GitHub stats for Malfrmnsyhh into profile/stats.json.

Runs in GitHub Actions with GH_TOKEN (the workflow's GITHUB_TOKEN is enough
for public data). Uses GraphQL for the contribution calendar and REST for
repos/followers/search counts. Any failure leaves the previous stats.json
untouched so the profile never breaks.
"""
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


def req(url, data=None):
    r = urllib.request.Request(url, data=data, headers={
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "malfrmnsyhh-profile",
    })
    with urllib.request.urlopen(r, timeout=30) as resp:
        return json.load(resp)


def graphql(query):
    return req("https://api.github.com/graphql",
               json.dumps({"query": query}).encode())["data"]["user"]


def main():
    if not TOKEN:
        print("GH_TOKEN missing; keeping previous stats.json")
        return 0
    today = datetime.date.today()
    years = range(2024, today.year + 1)
    aliases = "\n".join(
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", '
        f'to: "{y}-12-31T23:59:59Z") {{ contributionCalendar {{ totalContributions }} }}'
        for y in years)
    data = graphql(f'''query {{ user(login: "{USER}") {{
        followers {{ totalCount }} following {{ totalCount }}
        repositories(ownerAffiliations: OWNER, privacy: PUBLIC) {{ totalCount }}
        recent: contributionsCollection {{ contributionCalendar {{
            totalContributions
            weeks {{ contributionDays {{ date contributionCount weekday }} }} }} }}
        {aliases}
    }} }}''')

    days = [d for w in data["recent"]["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    daily = [d["contributionCount"] for d in days]
    first = datetime.date.fromisoformat(days[0]["date"])

    streak = 0
    for v in reversed(daily):
        if v == 0:
            # today may still be empty early in the day; don't break the streak
            if streak == 0 and v == daily[-1]:
                continue
            break
        streak += 1

    monthly = [0] * 12
    weekday = [0] * 7
    for d in days:
        date = datetime.date.fromisoformat(d["date"])
        if date.year == today.year:
            monthly[date.month - 1] += d["contributionCount"]
        weekday[d["weekday"]] += d["contributionCount"]

    def search_count(path):
        return req(f"https://api.github.com/search/{path}")["total_count"]

    repos = req(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    lang_counts = collections.Counter(r["language"] for r in repos if r["language"])
    top = lang_counts.most_common(4)
    total_top = sum(n for _, n in top) or 1
    langs = [[name, round(n / total_top * 100)] for name, n in top]

    stats = {
        "contributions": sum(data[f"y{y}"]["contributionCalendar"]["totalContributions"]
                             for y in years),
        "last_year": data["recent"]["contributionCalendar"]["totalContributions"],
        "commits": search_count(f"commits?q=author%3A{USER}&per_page=1"),
        "prs": search_count(f"issues?q=author%3A{USER}+type%3Apr&per_page=1"),
        "repos": data["repositories"]["totalCount"],
        "followers": data["followers"]["totalCount"],
        "following": data["following"]["totalCount"],
        "streak": streak,
        "active_days": sum(1 for v in daily if v > 0),
        "monthly": monthly,
        "weekday": weekday,
        "daily": daily,
        "daily_start_weekday": (first.weekday() + 1) % 7,  # Sunday=0
        "langs": langs,
    }
    OUT.write_text(json.dumps(stats), encoding="utf-8")
    print("stats.json updated:", {k: stats[k] for k in
          ("contributions", "last_year", "streak", "active_days")})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # keep previous snapshot on any failure
        print(f"fetch failed ({e}); keeping previous stats.json")
        sys.exit(0)
