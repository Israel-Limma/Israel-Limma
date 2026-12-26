#!/usr/bin/env python3
"""Render a self-contained card from public GitHub profile statistics."""
import argparse
import json
import os
import re
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

def request_json(url, token):
    req = Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "IL-CYBER-public-profile-stats",
    })
    with urlopen(req, timeout=40) as response:
        return json.load(response)

def get_stats(calendar):
    login = os.environ["GITHUB_LOGIN"]
    token = os.environ["GH_TOKEN"]
    base = "https://api.github.com/users/" + quote(login, safe="")
    profile = request_json(base, token)
    stars = 0
    page = 1
    while True:
        repos = request_json(base + f"/repos?type=owner&per_page=100&page={page}", token)
        stars += sum(int(repo["stargazers_count"]) for repo in repos
                     if not repo["private"] and repo["owner"]["login"].casefold() == login.casefold())
        if len(repos) < 100:
            break
        page += 1
    # Reuse the contribution count reported by the same daily calendar update.
    count = re.search(r"([0-9,]+) contributions reported by GitHub", calendar.read_text())
    if not count:
        raise ValueError("The contribution calendar has no published total.")
    return {"repos": int(profile["public_repos"]), "stars": stars,
            "followers": int(profile["followers"]), "contributions": int(count[1].replace(",", ""))}

def render(stats):
    fields = [("PUBLIC REPOS", "repos"), ("STARS RECEIVED", "stars"),
              ("FOLLOWERS", "followers"), ("CONTRIBUTIONS", "contributions")]
    cards = []
    for i, (label, key) in enumerate(fields):
        x = 24 + i * 265
        value = int(stats[key])
        if value < 0:
            raise ValueError("Negative statistic")
        cards.append(f'''<rect x="{x}" y="70" width="257" height="91" rx="9" fill="#0b1c2c" stroke="#244a65"/>
<text x="{x+17}" y="94" fill="#76dfff" font-family="monospace" font-size="14" font-weight="bold">{label}</text>
<text x="{x+17}" y="139" fill="#e2f8ff" font-family="sans-serif" font-weight="bold" font-size="36">{value:,}</text>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="193" viewBox="0 0 1100 193" role="img" aria-labelledby="title description">
<title id="title">GitHub public profile statistics</title>
<desc id="description">Public repositories: {int(stats["repos"])}. Stars received: {int(stats["stars"])}. Followers: {int(stats["followers"])}. Contributions in the displayed calendar: {int(stats["contributions"])}.</desc>
<defs><linearGradient id="shell" x2="1" y2="1"><stop stop-color="#0c253a"/><stop offset="1" stop-color="#030a12"/></linearGradient>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" stroke="#2c5a72" stroke-width=".55" fill="none" opacity=".24"/></pattern></defs>
<rect width="1100" height="193" rx="14" fill="url(#shell)"/><rect x="1" y="1" width="1098" height="191" rx="13" fill="url(#grid)" stroke="#28516c"/>
<rect x="25" y="20" width="4" height="24" rx="2" fill="#4ce1ff"/><text x="39" y="39" fill="#69e2ff" font-family="monospace" font-size="20" font-weight="bold">GITHUB STATISTICS</text>
<text x="39" y="59" fill="#9fbdce" font-family="sans-serif" font-size="14">Public profile activity · Contributions reflect the displayed GitHub calendar</text>
{''.join(cards)}
<text x="28" y="180" fill="#86aabb" font-family="monospace" font-size="12">SOURCE: GITHUB · SCHEDULED DAILY UPDATE</text>
</svg>'''

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--calendar", type=Path, default=Path("assets/contribution-snake.svg"))
    parser.add_argument("--fixture", type=Path, help="Offline test input; never used by the workflow")
    args = parser.parse_args()
    stats = json.loads(args.fixture.read_text()) if args.fixture else get_stats(args.calendar)
    svg = render(stats)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    main()
