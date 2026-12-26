#!/usr/bin/env python3
"""Refresh public credential and opt-in project cards; no third-party dependencies."""
import argparse
import datetime
import html
import json
import os
import re
import sys
import textwrap
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

KNOWN = {
    "6f72fc01-a804-45b5-a914-af1c210b3244": "achievement-aws-cloud.svg",
    "439dbdde-2a80-4e2b-89d8-3d7ca6b8c4e5": "achievement-redhat-rh124.svg",
    "9299676f-6615-4818-a15b-df44b957e670": "achievement-aws-data.svg",
    "f763de6d-d94e-4545-8f31-239f0129561c": "achievement-redhat-rh134.svg",
    "9d199b4d-85a9-4e97-8b1f-cdc2241ae2b2": "achievement-aws-ml.svg",
    "872be29e-7bf6-472b-8b7f-f16e3b28be07": "achievement-redhat-do180.svg",
}
ORDER = {key: index for index, key in enumerate(KNOWN)}
TOPIC = "il-cyber-featured"

def clean(value):
    # Strip control characters that cannot appear in XML 1.0.
    return " ".join(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", "", str(value or "")).split())

def esc(value):
    return html.escape(clean(value), quote=True)

class SameOriginRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old, new = map(urllib.parse.urlsplit, (req.full_url, newurl))
        if new.scheme != "https" or new.netloc != old.netloc:
            raise ValueError("Unexpected cross-origin redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def fetch(url, github=False):
    headers = {"User-Agent": "IL-CYBER-profile-refresh", "Accept": "application/json"}
    if github:
        headers["Accept"] = "application/vnd.github+json"
        if os.environ.get("GH_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    opener = urllib.request.build_opener(SameOriginRedirect())
    with opener.open(urllib.request.Request(url, headers=headers), timeout=25) as response:
        return json.load(response)

def credly_feed(user):
    base = f"https://www.credly.com/users/{user}/badges.json"
    url, all_badges, visited = base, [], set()
    for _ in range(100):
        if not url:
            return all_badges
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != "https" or parsed.netloc != "www.credly.com" or parsed.path != f"/users/{user}/badges.json" or url in visited:
            raise ValueError("Unexpected Credly pagination link")
        visited.add(url)
        payload = fetch(url)
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
            raise ValueError("Unexpected Credly response; preserving previous snapshot")
        all_badges.extend(payload["data"])
        meta = payload.get("metadata") or {}
        nxt = meta.get("next_page_url")
        if not nxt and isinstance(meta.get("total_count"), int) and len(all_badges) < meta["total_count"]:
            # Some feed versions provide a total but no next link.
            nxt = f"{base}?page={len(visited)+1}"
        url = urllib.parse.urljoin(base, nxt) if nxt else None
    raise ValueError("Credly pagination limit reached")

def github_feed(login):
    result = []
    for page in range(1, 101):
        data = fetch(f"https://api.github.com/users/{login}/repos?type=owner&per_page=100&page={page}", github=True)
        if not isinstance(data, list):
            raise ValueError("Unexpected GitHub response")
        result.extend(data)
        if len(data) < 100:
            return result
    raise ValueError("GitHub pagination limit reached")

def issue_date(item):
    value = item.get("issued_at_date") or item.get("issued_at") or item.get("earned_at")
    try:
        return datetime.date.fromisoformat(str(value)[:10]).isoformat()
    except (ValueError, TypeError):
        return ""

def date_label(date):
    return date or "Date not supplied"

def badge_records(data):
    if not isinstance(data, list):
        raise ValueError("Expected a list of badge records")
    records = []
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Invalid badge record")
        if item.get("public") is False or clean(item.get("state")).casefold() not in ("", "accepted"):
            continue
        try:
            badge_id = str(uuid.UUID(item["id"]))
        except (KeyError, ValueError, TypeError, AttributeError):
            raise ValueError("Badge missing valid public ID")
        template = item.get("badge_template") or {}
        issuer = item.get("issuer") or template.get("issuer") or {}
        entities = issuer.get("entities") or [] if isinstance(issuer, dict) else []
        names = [clean((entry.get("entity") or {}).get("name")) for entry in entities if isinstance(entry, dict)]
        issuer_name = next((n for n in names if n), "") or (clean(issuer.get("name")) if isinstance(issuer, dict) else clean(issuer))
        title = clean(template.get("name") or item.get("name"))
        if not title:
            raise ValueError("Badge missing title; preserving previous snapshot")
        records.append({"id": badge_id, "title": title, "issuer": issuer_name or "Credly issuer", "date": issue_date(item)})
    records.sort(key=lambda r: (ORDER.get(r["id"], len(ORDER)), r["date"], r["id"]))
    unique = {}
    for r in records:
        key = (r["title"].casefold(), r["issuer"].casefold(), r["date"])
        unique.setdefault(key, r)
    return list(unique.values())

def project_records(data, login):
    if not isinstance(data, list):
        raise ValueError("Expected a list of repositories")
    selected = []
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Invalid repository record")
        if item.get("private") is not False or item.get("visibility", "public") != "public" or (item.get("owner") or {}).get("login", "").casefold() != login.casefold():
            continue
        name = clean(item.get("name"))
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            continue
        if name.casefold() == login.casefold():
            continue
        topics = item.get("topics")
        if topics is None and item.get("id") is not None:
            topics = fetch(f"https://api.github.com/repos/{login}/{name}/topics", github=True).get("names")
        if not isinstance(topics, list):
            raise ValueError("Missing repository topics; preserving previous showcase")
        if TOPIC not in topics:
            continue
        selected.append({"name": name, "description": clean(item.get("description")) or "Public GitHub repository", "language": clean(item.get("language")) or "Repository", "id": int(item["id"])})
    return sorted(selected, key=lambda r: (r["name"].casefold(), r["id"]))

def wrap(value, width, max_lines):
    lines = textwrap.wrap(clean(value), width=width, break_long_words=True, break_on_hyphens=False)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][:width-1].rstrip() + "…"
    return lines

def card_svg(width, height, title, desc, content):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">
<title id="title">{esc(title)}</title><desc id="description">{esc(desc)}</desc>
<defs><linearGradient id="shell" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0c253a"/><stop offset=".6" stop-color="#081521"/><stop offset="1" stop-color="#030a12"/></linearGradient><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" stroke="#2c5a72" stroke-width=".55" fill="none" opacity=".24"/></pattern></defs>
<rect width="{width}" height="{height}" rx="12" fill="url(#shell)"/><rect x="1" y="1" width="{width-2}" height="{height-2}" rx="11" fill="url(#grid)" stroke="#28516c"/>
{content}</svg>
'''
    ET.fromstring(svg)
    return svg

def line(x, y, value, size=16, color="#e3f7ff", mono=False, weight="normal", anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="{"monospace" if mono else "sans-serif"}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{esc(value)}</text>'

def badge_svg(r):
    body = '<g fill="none" stroke="#69e2ff" stroke-width="2"><path d="M49 25l24 14v28L49 81 25 67V39z"/><path d="M39 53l7 7 14-15M39 76v21l10-6 10 6V76"/></g>'
    body += line(90, 27, wrap(r["issuer"].upper(), 45, 1)[0], 12, "#69e2ff", True, "bold")
    for i, value in enumerate(wrap(r["title"], 40, 3)):
        body += line(90, 52+i*20, value, 17, weight="bold")
    body += '<path d="M23 109H517" stroke="#28516c"/>'
    body += line(24, 128, date_label(r["date"]), 12, "#9fbdce", True)
    body += line(515, 128, "VIEW BADGE ↗", 12, "#69e2ff", True, "bold", "end")
    return card_svg(540, 139, r["title"], f'{r["issuer"]} — {date_label(r["date"])}', body)

def project_svg(r):
    body = '<rect x="17" y="15" width="150" height="106" rx="9" fill="#04121e" stroke="#245168"/><g fill="none" stroke="#69e2ff" stroke-width="3" stroke-linejoin="round"><path d="M48 47l34-15 34 15v38l-34 15-34-15zM48 47l34 15 34-15M82 62v38"/><path d="M61 44l34 15"/></g>'
    body += line(190, 28, "FEATURED PUBLIC PROJECT", 12, "#69e2ff", True, "bold")
    body += line(190, 56, wrap(r["name"], 56, 1)[0], 23, weight="bold")
    for i, value in enumerate(wrap(r["description"], 83, 2)):
        body += line(190, 79+17*i, value, 15, "#9fbdce")
    body += line(190, 119, wrap(r["language"].upper(), 60, 1)[0], 12, "#69e2ff", True)
    body += line(1070, 119, "VIEW REPOSITORY ↗", 13, "#69e2ff", True, "bold", "end")
    return card_svg(1100, 136, r["name"], r["description"], body)

def image_link(url, path, alt, width):
    return f'<a href="{esc(url)}"><img src="{esc(path)}" alt="{esc(alt)}" width="{width}"></a>'

def replace_block(readme, key, lines):
    start, end = f"<!-- IL-CYBER:START:{key} -->", f"<!-- IL-CYBER:END:{key} -->"
    if readme.count(start) != 1 or readme.count(end) != 1:
        raise ValueError(f"Missing or duplicate {key} block markers")
    left, rest = readme.split(start)
    _, right = rest.split(end)
    return left + start + "\n" + "\n".join(lines) + "\n" + end + right

def write_atomic(path, content):
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)

def sync(root, mode, data, login):
    readme = root / "README.md"
    original = readme.read_text(encoding="utf-8")
    generated = {}
    if mode == "badges":
        records = badge_records(data)
        # An unexpectedly empty wallet is ambiguous: avoid deleting the verified
        # existing snapshot due to a temporary public-feed visibility issue.
        if not records:
            raise ValueError("No public badge records returned; retaining last verified snapshot")
        lines = ['<img src="assets/achievements-header.svg" alt="Earned credentials and achievements — public Credly badges" width="100%">']
        for r in records:
            path = "assets/" + KNOWN[r["id"]] if r["id"] in KNOWN else f'assets/synced-badges/{r["id"]}.svg'
            if r["id"] not in KNOWN:
                generated[path] = badge_svg(r)
            lines.append(image_link(f'https://www.credly.com/badges/{r["id"]}', path, f'{r["title"]} — {date_label(r["date"])}. View public Credly badge.', "49%"))
        directory, key = "synced-badges", "BADGES"
        count = len(records)
    else:
        records = project_records(data, login)
        lines = ['<img src="assets/project-showcase-header.svg" alt="Featured public projects" width="100%">',
                 image_link(f"https://github.com/{login}/{login}", "assets/project-ilcyber.svg", "IL-CYBER live profile project, animated cybersecurity command center, SVG, Python, GitHub Actions", "100%")]
        for r in records:
            path = f'assets/synced-projects/{r["id"]}.svg'
            generated[path] = project_svg(r)
            lines.append(image_link(f'https://github.com/{login}/{r["name"]}', path, f'{r["name"]} — {r["description"]}', "100%"))
        directory, key = "synced-projects", "PROJECTS"
        count = len(records) + 1
    updated = replace_block(original, key, lines)
    for path, content in generated.items():
        write_atomic(root / path, content)
    write_atomic(readme, updated)
    for path in (root / "assets" / directory).glob("*.svg"):
        if path.relative_to(root).as_posix() not in generated:
            path.unlink()
    print(f"Synced {count} public {mode}.")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("badges", "projects"))
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--fixture", type=Path, help="Use offline JSON fixture instead of fetching")
    args = p.parse_args()
    user = os.environ.get("CREDLY_USER", "israel-limma")
    login = os.environ.get("GITHUB_LOGIN", "Israel-Limma")
    if not re.fullmatch(r"[A-Za-z0-9-]+", user) or not re.fullmatch(r"[A-Za-z0-9-]+", login):
        raise ValueError("Invalid account name")
    if args.fixture:
        data = json.loads(args.fixture.read_text(encoding="utf-8"))
    else:
        data = credly_feed(user) if args.mode == "badges" else github_feed(login)
    sync(args.root, args.mode, data, login)

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Profile sync stopped: {error}", file=sys.stderr)
        sys.exit(1)
