#!/usr/bin/env python3
"""Generate a self-contained, animated SVG of a GitHub contribution calendar."""
import argparse
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { weekday date contributionCount } }
      }
    }
  }
}
"""

def get_calendar():
    token = os.environ.get("GH_TOKEN")
    login = os.environ.get("GITHUB_LOGIN")
    if not token or not login:
        raise RuntimeError("GH_TOKEN and GITHUB_LOGIN must be set by the workflow.")
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
        "User-Agent": "IL-CYBER-contribution-generator",
    }, method="POST")
    with urlopen(request, timeout=40) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError("GitHub GraphQL query failed: " + json.dumps(payload["errors"]))
    user = payload.get("data", {}).get("user")
    if not user:
        raise RuntimeError("GitHub user was not found.")
    return user["contributionsCollection"]["contributionCalendar"]

def render(calendar):
    weeks = calendar["weeks"]
    if not 1 <= len(weeks) <= 54:
        raise ValueError("Unexpected number of contribution weeks.")
    total = int(calendar["totalContributions"])
    cols = len(weeks)
    step = min(16, 940 / max(cols, 1))
    size = step-3
    x0 = (1100-(cols-1)*step-size)/2
    y0 = 88
    cells = []
    counts = [int(d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    maximum = max(counts, default=0)
    colors = ["#112a3a", "#075675", "#078ab5", "#27bfe3", "#9bf9ff"]
    for i, week in enumerate(weeks):
        for day in week["contributionDays"]:
            r = int(day["weekday"])
            count = int(day["contributionCount"])
            if not 0 <= r <= 6 or count < 0:
                raise ValueError("Invalid contribution day.")
            level = 0 if count == 0 else min(4, 1 + (count * 4 - 1) // max(1, maximum))
            cells.append(f'<rect x="{x0+i*step:.2f}" y="{y0+r*step:.2f}" width="{size:.2f}" height="{size:.2f}" rx="2" fill="{colors[level]}"><title>{escape(day["date"])}: {count} contributions</title></rect>')
    points = []
    for row in range(7):
        indices = range(cols) if row%2==0 else range(cols-1,-1,-1)
        for i in indices:
            points.append(f"{x0+i*step+size/2:.2f},{y0+row*step+size/2:.2f}")
    route = "M" + " L".join(points)
    route_length = step * (7 * (cols - 1) + 6)
    trail = min(7 * step, route_length / 3)
    # The head and trailing dash follow the actual calendar's layout.
    # A closed-loop reset is intentional; the calendar itself is never altered.
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="242" viewBox="0 0 1100 242" role="img" aria-labelledby="title desc">
<title id="title">GitHub contribution activity</title>
<desc id="desc">GitHub returned {total} contributions across the displayed calendar. A cyan animated snake moves across the contribution squares.</desc>
<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#071828"/><stop offset="1" stop-color="#030912"/></linearGradient><filter id="glow" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<rect width="1100" height="242" rx="14" fill="url(#bg)"/>
<rect x="1" y="1" width="1098" height="240" rx="13" stroke="#22536c" fill="none"/>
<text x="28" y="33" fill="#74e4ff" font-family="monospace" font-size="16" letter-spacing="2">CONTRIBUTION ACTIVITY</text>
<text x="28" y="59" fill="#e2f8ff" font-family="sans-serif" font-size="19" font-weight="bold">{total:,} contributions reported by GitHub</text>
{''.join(cells)}
<path d="{route}" fill="none" stroke="#36edff" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{trail:.2f} {route_length+trail:.2f}" stroke-dashoffset="{trail:.2f}" filter="url(#glow)"><animate attributeName="stroke-dashoffset" values="{trail:.2f};{trail-route_length:.2f}" dur="30s" repeatCount="indefinite"/></path>
<circle r="4.5" fill="#e3ffff" filter="url(#glow)"><animateMotion path="{route}" dur="30s" calcMode="paced" repeatCount="indefinite"/></circle>
<text x="28" y="221" fill="#86aabb" font-family="monospace" font-size="12">CALENDAR DATA FROM GITHUB</text>
<text x="929" y="221" fill="#86aabb" font-family="monospace" font-size="12">LESS</text>
{''.join(f'<rect x="{969+13*j}" y="211" width="10" height="10" rx="2" fill="{c}"/>' for j,c in enumerate(colors))}
<text x="1038" y="221" fill="#86aabb" font-family="monospace" font-size="12">MORE</text>
</svg>'''

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--fixture", type=Path, help="Calendar JSON for offline testing only")
    args = parser.parse_args()
    calendar = json.loads(args.fixture.read_text()) if args.fixture else get_calendar()
    svg = render(calendar)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    main()
