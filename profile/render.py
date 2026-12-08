#!/usr/bin/env python3
"""Generate animated GitHub profile README SVG cards for VrushtiSomaiya."""

from __future__ import annotations

import base64
import html
import io
import json
import math
import os
import random
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fontTools import subset as ft_subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

# ---------------------------------------------------------------------------
# Paths & Environment
# ---------------------------------------------------------------------------

PROFILE_DIR = Path(__file__).resolve().parent
FONTS_DIR = PROFILE_DIR / "fonts"
CARDS_DIR = PROFILE_DIR / "cards"
ICONS_PATH = PROFILE_DIR / "icons.json"
DATA_OUT_PATH = PROFILE_DIR / "data.json"

STATIC_MODE = os.environ.get("STATIC", "0") == "1"

# ---------------------------------------------------------------------------
# Palette (charcoal, cream, tangerine, butter, sage, blush — no purple/cyan neon)
# ---------------------------------------------------------------------------

BG_CARD = "#0F1012"
BG_ELEVATED = "#16181D"
BORDER = "#26292E"
TEXT = "#F3EEE6"
MUTED = "#A29C94"

TANGERINE = "#FF8A3D"
BUTTER = "#FFD45C"
SAGE = "#8FD694"
BLUSH = "#FF9EB1"

HEAT_SCALE = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]

# ---------------------------------------------------------------------------
# Profile Configuration (verified from Resume, Portfolio & GitHub)
# ---------------------------------------------------------------------------

PROFILE = {
    "username": "VrushtiSomaiya",
    "name": "Vrushti Somaiya",
    "roles": [
        "AI Software Engineer",
        "LLMs & AI Agents Builder",
        "Backend & AI Integrations",
        "Full-Stack & QA Automation",
    ],
    "location": "Gujarat, India",
    "college": "B.E. Computer Engg · Darshan University (2020–2024 · 8.9 CGPA)",
    "learning": "AI Agents, LLM Evals & Production RAG Pipelines",
    "email": "vrushtisomaiya022@gmail.com",
    "linkedin_url": "https://www.linkedin.com/in/vrushti-somaiya",
    "portfolio_url": "https://vrushti.vercel.app/",
    "terminal_lines": [
        {
            "tag": "MINDING HEALTH · 2025–26",
            "color": TANGERINE,
            "text": "Built clinical analytics across 2,700+ assessments & 1,000+ patients (130+ Plotly widgets); cut memory 30x & recomputations 400+ -> 24.",
        },
        {
            "tag": "AI & COMPUTER VISION",
            "color": BUTTER,
            "text": "Shipped LDA (k=25,50,100), BERTopic & embedding pipelines (32 figures) plus browser MediaPipe 33-point Pose + WebRTC for a 3-arm study.",
        },
        {
            "tag": "OCTOWEB · LEAD DEV · 2024–25",
            "color": SAGE,
            "text": "Led 4 devs delivering an 18,000+ SKU ERP (RBAC, SQL optimization, React) and Playwright + TypeScript POM E2E CI/CD for Intuit.",
        },
        {
            "tag": "SATVA & GDSC · 2022–24",
            "color": BLUSH,
            "text": "Full-stack features in React, .NET, MongoDB & SQL at Satva Solutions; mentored 200+ student developers as GDSC Co-Lead.",
        },
        {
            "tag": "STATUS · OPEN TO ROLES",
            "color": SAGE,
            "text": "Actively job hunting for AI Software Engineer, Backend & Full-Stack roles (Python · TypeScript · LLMs · Data Pipelines).",
        },
    ],
    "tech_groups": [
        {
            "code": "01",
            "title": "AI, LLMs & DATA ANALYTICS",
            "color": TANGERINE,
            "items": [
                ("python", "Python"),
                ("pytorch", "PyTorch"),
                ("tensorflow", "TensorFlow"),
                ("scikitlearn", "Scikit-learn"),
                ("ollama", "Ollama"),
                ("huggingface", "Embeddings"),
                ("langchain", "AI Agents"),
                ("numpy", "NumPy"),
                ("pandas", "Pandas"),
                ("r", "R / Shiny"),
                ("plotly", "Plotly"),
                ("opencv", "MediaPipe CV"),
            ],
        },
        {
            "code": "02",
            "title": "BACKEND & DATABASES",
            "color": BUTTER,
            "items": [
                ("fastapi", "FastAPI"),
                ("django", "Django REST"),
                ("nodedotjs", "Node.js"),
                ("express", "Express.js"),
                ("dotnet", ".NET"),
                ("postgresql", "PostgreSQL"),
                ("mysql", "MySQL"),
                ("mongodb", "MongoDB"),
                (None, "SQL Server"),
                (None, "REST APIs"),
            ],
        },
        {
            "code": "03",
            "title": "FRONTEND & UI",
            "color": SAGE,
            "items": [
                ("typescript", "TypeScript"),
                ("javascript", "JavaScript"),
                ("react", "React.js"),
                ("nextdotjs", "Next.js"),
                ("tailwindcss", "Tailwind"),
                ("bootstrap", "Bootstrap"),
                ("html5", "HTML5"),
                ("css", "CSS3"),
            ],
        },
        {
            "code": "04",
            "title": "TESTING, QA & DEVOPS",
            "color": BLUSH,
            "items": [
                ("playwright", "Playwright"),
                ("pytest", "PyTest"),
                ("jest", "Jest"),
                ("postman", "Postman"),
                ("docker", "Docker"),
                ("githubactions", "GH Actions"),
                ("jenkins", "Jenkins"),
                ("git", "Git"),
                ("vercel", "Vercel"),
                (None, "CI/CD"),
            ],
        },
    ],
    "credentials": [
        {
            "name": "Coding Ninjas",
            "icon": None,
            "color": TANGERINE,
            "handle": "CodeKaze · Round 2",
            "metric": "AIR 3501",
            "sub": "June 2023 · Verified Cert",
            "progress": 0.86,
        },
        {
            "name": "HackerRank",
            "icon": "hackerrank",
            "color": BUTTER,
            "handle": "@vrushtisomaiya01",
            "metric": "Verified",
            "sub": "Python · SQL · Problem Solving",
            "progress": 0.80,
        },
        {
            "name": "GeeksforGeeks",
            "icon": "geeksforgeeks",
            "color": SAGE,
            "handle": "DSA & Core CS",
            "metric": "Active",
            "sub": "Algorithms · Data Structures",
            "progress": 0.72,
        },
        {
            "name": "Stack Overflow",
            "icon": "stackoverflow",
            "color": BLUSH,
            "handle": "user/22290403",
            "metric": "Active",
            "sub": "Engineering Q&A · Community",
            "progress": 0.68,
        },
    ],
    "projects": [
        {
            "slug": "uniblox-assignment",
            "badge": "Public",
            "color": TANGERINE,
            "desc": "Full-stack e-commerce API & storefront with React, TypeScript, Express.js, nth-order coupons & order analytics.",
            "lang": "TypeScript",
            "chips": ["react", "typescript", "express", "nodedotjs", "bootstrap"],
            "url": "https://github.com/VrushtiSomaiya/uniblox-assignment",
        },
        {
            "slug": "Salary-management",
            "badge": "Public",
            "color": BLUSH,
            "desc": "Full-stack TypeScript & Python payroll and salary workflow platform with automated API processing & reporting.",
            "lang": "TypeScript · Python",
            "chips": ["typescript", "python", "css", "html5"],
            "url": "https://github.com/VrushtiSomaiya/Salary-management",
        },
        {
            "slug": "ollama-local-chatbot",
            "badge": "AI / LLM",
            "color": SAGE,
            "desc": "Conversational AI assistant running local LLMs via Python & Ollama with structured prompt workflows & zero external calls.",
            "lang": "Python",
            "chips": ["python", "ollama", "huggingface", "langchain"],
            "url": "https://vrushti.vercel.app/projects",
        },
        {
            "slug": "road-safety-tool",
            "badge": "5th / 40+ Teams",
            "color": BUTTER,
            "desc": "Real-time accident reporting platform with GPS tracking & emergency alert routing (Gateway Group Hackathon).",
            "lang": "React · .NET",
            "chips": ["react", "dotnet", "mysql", "googlemaps"],
            "url": "https://vrushti.vercel.app/projects",
        },
    ],
    "links": [
        {"id": "email", "label": "Email", "icon": "gmail", "color": TANGERINE, "url": "mailto:vrushtisomaiya022@gmail.com"},
        {"id": "linkedin", "label": "LinkedIn", "icon": "linkedin", "color": BUTTER, "url": "https://www.linkedin.com/in/vrushti-somaiya"},
        {"id": "github", "label": "GitHub", "icon": "github", "color": SAGE, "url": "https://github.com/VrushtiSomaiya"},
        {"id": "portfolio", "label": "Portfolio", "icon": "vercel", "color": BLUSH, "url": "https://vrushti.vercel.app/"},
        {"id": "hackerrank", "label": "HackerRank", "icon": "hackerrank", "color": TANGERINE, "url": "https://www.hackerrank.com/profile/vrushtisomaiya01"},
        {"id": "gfg", "label": "GFG", "icon": "geeksforgeeks", "color": BUTTER, "url": "https://www.geeksforgeeks.org/"},
        {"id": "stackoverflow", "label": "StackOF", "icon": "stackoverflow", "color": SAGE, "url": "https://stackoverflow.com/users/22290403/vrushti-somaiya"},
    ],
}

# ---------------------------------------------------------------------------
# XML / Color Utilities
# ---------------------------------------------------------------------------

def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    hx = hx.lstrip("#")
    if len(hx) == 3:
        hx = "".join(c * 2 for c in hx)
    return int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02X}{max(0, min(255, g)):02X}{max(0, min(255, b)):02X}"


def rel_luminance(hx: str) -> float:
    r, g, b = hex_to_rgb(hx)
    def lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def darken_hex(hx: str, factor: float) -> str:
    r, g, b = hex_to_rgb(hx)
    return rgb_to_hex(int(r * factor), int(g * factor), int(b * factor))


def color_for_dark_bg(hx: str) -> str:
    if rel_luminance(hx) < 0.05:
        return TEXT
    return hx


# ---------------------------------------------------------------------------
# Font Measurement & Subsetting via fontTools
# ---------------------------------------------------------------------------

FONT_SPECS = {
    "bricolage-500": ("Bricolage Grotesque", 500, FONTS_DIR / "bricolage-grotesque-latin-500-normal.woff"),
    "bricolage-700": ("Bricolage Grotesque", 700, FONTS_DIR / "bricolage-grotesque-latin-700-normal.woff"),
    "bricolage-800": ("Bricolage Grotesque", 800, FONTS_DIR / "bricolage-grotesque-latin-800-normal.woff"),
    "mono-400": ("Fragment Mono", 400, FONTS_DIR / "fragment-mono-latin-400-normal.woff"),
}


class FontManager:
    def __init__(self) -> None:
        self._fonts: dict[str, TTFont] = {}
        self._cmaps: dict[str, dict[int, str]] = {}
        self._hmtx: dict[str, Any] = {}
        self._upm: dict[str, int] = {}
        for key, (_, _, path) in FONT_SPECS.items():
            tt = TTFont(str(path))
            self._fonts[key] = tt
            self._cmaps[key] = tt.getBestCmap() or {}
            self._hmtx[key] = tt["hmtx"]
            self._upm[key] = int(tt["head"].unitsPerEm)

    def measure_text(self, text: str, font_key: str, size: float) -> float:
        cmap = self._cmaps[font_key]
        hmtx = self._hmtx[font_key]
        upm = self._upm[font_key]
        fallback_glyph = cmap.get(ord(" "), ".notdef")
        total = 0
        for ch in text:
            gname = cmap.get(ord(ch), fallback_glyph)
            total += hmtx.metrics[gname][0] if gname in hmtx.metrics else int(upm * 0.55)
        return (total / upm) * size

    def wrap_text(self, text: str, font_key: str, size: float, max_width: float) -> list[str]:
        words = text.split(" ")
        lines: list[str] = []
        cur = ""
        for w in words:
            cand = w if not cur else f"{cur} {w}"
            if self.measure_text(cand, font_key, size) <= max_width or not cur:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def subset_woff_b64(self, font_key: str, chars: set[str]) -> str:
        _, _, path = FONT_SPECS[font_key]
        text = "".join(sorted(chars | {" "}))
        opts = ft_subset.Options()
        opts.flavor = "woff"
        opts.layout_features = ["*"]
        opts.drop_tables += ["DSIG"]
        font = ft_subset.load_font(str(path), opts)
        subsetter = ft_subset.Subsetter(opts)
        subsetter.populate(text=text)
        subsetter.subset(font)
        buf = io.BytesIO()
        font.save(buf)
        return base64.b64encode(buf.getvalue()).decode("ascii")

    def build_font_face_css(self, used_chars: dict[str, set[str]]) -> str:
        blocks: list[str] = []
        for font_key, chars in used_chars.items():
            if not chars:
                continue
            family, weight, _ = FONT_SPECS[font_key]
            b64 = self.subset_woff_b64(font_key, chars)
            blocks.append(
                f"@font-face {{ font-family: '{family}'; font-weight: {weight}; font-style: normal; "
                f"src: url('data:font/woff;base64,{b64}') format('woff'); }}"
            )
        return "\n    ".join(blocks)


class IconStore:
    def __init__(self, path: Path) -> None:
        self.icons: dict[str, dict[str, str]] = json.loads(path.read_text("utf-8"))

    def get(self, slug: str) -> dict[str, str]:
        if slug in self.icons:
            return self.icons[slug]
        return {
            "title": slug.title(),
            "hex": TANGERINE,
            "path": "M12 2L2 7l10 5 10-5-10-5zm0 7l-10 5 10 5 10-5-10-5zm0 7l-10 5 10 5 10-5-10-5z",
        }


# ---------------------------------------------------------------------------
# GitHub Data Fetcher + Avatar Processor + Achievements Scraper
# ---------------------------------------------------------------------------

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    avatarUrl
    createdAt
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        url
        stargazerCount
        forkCount
        pushedAt
        primaryLanguage { name }
      }
    }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            weekday
          }
        }
      }
    }
  }
}
"""


def _http_get(url: str, timeout: int = 12) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "VrushtiSomaiya-Profile-Card-Generator/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _http_graphql(query: str, variables: dict[str, Any], token: str) -> dict[str, Any]:
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "VrushtiSomaiya-Profile-Card-Generator/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _scrape_public_contributions(username: str) -> int:
    raw = _http_get(f"https://github.com/users/{username}/contributions").decode("utf-8", "ignore")
    total_m = re.search(r"([0-9,]+)\s+contributions?\s+in the last year", raw)
    return int(total_m.group(1).replace(",", "")) if total_m else 0


def _scrape_achievements(username: str) -> list[dict[str, Any]]:
    try:
        raw = _http_get(f"https://github.com/{username}?tab=achievements").decode("utf-8", "ignore")
    except Exception:
        return []
    found: dict[str, int] = {}
    for blk in re.split(r'data-hovercard-type="achievement"', raw)[1:]:
        name_m = re.search(r'alt="Achievement:\s*([^"]+)"', blk[:900])
        if not name_m:
            continue
        name = html.unescape(name_m.group(1).strip())
        tier_m = re.search(r'achievement-tier-label[^>]*>\s*x(\d+)\s*<', blk[:1200]) or re.search(r'>\s*x(\d+)\s*<', blk[:1200])
        tier = int(tier_m.group(1)) if tier_m else 1
        if name not in found or tier > found[name]:
            found[name] = tier
    return [{"name": k, "tier": v} for k, v in found.items()]


def _generate_fallback_avatar() -> Image.Image:
    img = Image.new("RGB", (240, 240), (20, 22, 26))
    draw = ImageDraw.Draw(img)
    draw.ellipse([16, 16, 224, 224], fill=(32, 34, 40), outline=(255, 138, 61), width=6)
    draw.ellipse([54, 48, 186, 180], fill=(255, 138, 61))
    draw.ellipse([80, 74, 160, 154], fill=(255, 212, 92))
    return img


def _process_avatar(avatar_url: str) -> tuple[str, list[dict[str, Any]], bool]:
    is_sample = False
    try:
        raw = _http_get(avatar_url, timeout=12)
        img = Image.open(io.BytesIO(raw)).convert("RGB")
    except Exception:
        img = _generate_fallback_avatar()
        is_sample = True

    img = img.resize((240, 240), Image.Resampling.LANCZOS)
    circ = img.copy().convert("RGBA")
    mask = Image.new("L", (240, 240), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 239, 239), fill=255)
    circ.putalpha(mask)
    buf = io.BytesIO()
    circ.save(buf, format="PNG", optimize=True)
    b64_uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    grid_n = 24
    rng = random.Random(42)
    tiles: list[dict[str, Any]] = []
    step = 240.0 / grid_n
    for gy in range(grid_n):
        for gx in range(grid_n):
            cx = (gx + 0.5) * step
            cy = (gy + 0.5) * step
            dist = math.hypot(cx - 120.0, cy - 120.0)
            if dist > 118.0:
                continue
            x0, y0 = int(gx * step), int(gy * step)
            x1, y1 = min(240, int((gx + 1) * step)), min(240, int((gy + 1) * step))
            crop = img.crop((x0, y0, x1, y1))
            pixels = list(crop.get_flattened_data() if hasattr(crop, "get_flattened_data") else crop.getdata())
            r = sum(p[0] for p in pixels) // len(pixels)
            g = sum(p[1] for p in pixels) // len(pixels)
            b = sum(p[2] for p in pixels) // len(pixels)
            angle = math.atan2(cy - 120.0, cx - 120.0) + rng.uniform(-0.6, 0.6)
            mag = rng.uniform(55.0, 145.0)
            tiles.append({
                "gx": gx,
                "gy": gy,
                "color": rgb_to_hex(r, g, b),
                "dx": round(math.cos(angle) * mag, 1),
                "dy": round(math.sin(angle) * mag, 1),
                "rot": round(rng.uniform(-160.0, 160.0), 1),
                "delay": round((dist / 120.0) * 0.55 + rng.uniform(0.0, 0.35), 2),
            })

    return b64_uri, tiles, is_sample


def _compute_rank(commits: int, prs: int, issues: int, stars: int, followers: int, repos: int) -> tuple[str, int]:
    score = commits * 1.2 + prs * 4.5 + issues * 2.5 + stars * 3.0 + followers * 2.0 + repos * 1.5
    if score >= 1200:
        return "S", 98
    if score >= 650:
        return "A+", 92
    if score >= 350:
        return "A", 85
    if score >= 180:
        return "A-", 76
    if score >= 80:
        return "B+", 64
    return "B", 50


def fetch_github_data(username: str) -> dict[str, Any]:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    is_sample = False
    source = "graphql"

    commits = 0
    prs = 0
    issues = 0
    stars = 0
    followers = 0
    repos_count = 0
    total_contribs = 0
    repo_list: list[dict[str, Any]] = []
    avatar_url = f"https://avatars.githubusercontent.com/{username}?size=240"

    if token:
        try:
            res = _http_graphql(GRAPHQL_QUERY, {"login": username}, token)
            u = res["data"]["user"]
            avatar_url = u.get("avatarUrl") or avatar_url
            followers = u["followers"]["totalCount"]
            repos_node = u["repositories"]
            repos_count = repos_node["totalCount"]
            prs = u["pullRequests"]["totalCount"]
            issues = u["issues"]["totalCount"]
            cc = u["contributionsCollection"]
            commits = cc["totalCommitContributions"] + cc.get("restrictedContributionsCount", 0)
            total_contribs = cc["contributionCalendar"]["totalContributions"]
            for repo in repos_node["nodes"]:
                stars += repo.get("stargazerCount", 0)
                if repo["name"].lower() != username.lower():
                    repo_list.append({
                        "name": repo["name"],
                        "desc": repo.get("description") or "",
                        "lang": (repo.get("primaryLanguage") or {}).get("name") or "Code",
                        "stars": repo.get("stargazerCount", 0),
                        "pushed": (repo.get("pushedAt") or "")[:10],
                        "url": repo.get("url") or f"https://github.com/{username}/{repo['name']}",
                    })
        except Exception:
            token = ""

    if not token:
        source = "public_rest"
        try:
            user_json = json.loads(_http_get(f"https://api.github.com/users/{username}").decode("utf-8"))
            avatar_url = user_json.get("avatar_url") or avatar_url
            followers = int(user_json.get("followers", 0))
            repos_count = int(user_json.get("public_repos", 0))

            repos_json = json.loads(
                _http_get(f"https://api.github.com/users/{username}/repos?per_page=100&sort=pushed").decode("utf-8")
            )
            for repo in repos_json:
                if repo.get("fork"):
                    continue
                stars += int(repo.get("stargazers_count", 0))
                if repo["name"].lower() != username.lower():
                    repo_list.append({
                        "name": repo["name"],
                        "desc": repo.get("description") or "",
                        "lang": repo.get("language") or "Code",
                        "stars": int(repo.get("stargazers_count", 0)),
                        "pushed": (repo.get("pushed_at") or "")[:10],
                        "url": repo.get("html_url") or "",
                    })

            total_contribs = _scrape_public_contributions(username)
            commits = total_contribs
            try:
                pr_search = json.loads(_http_get(f"https://api.github.com/search/issues?q=author:{username}+type:pr").decode("utf-8"))
                prs = int(pr_search.get("total_count", 0))
                iss_search = json.loads(_http_get(f"https://api.github.com/search/issues?q=author:{username}+type:issue").decode("utf-8"))
                issues = int(iss_search.get("total_count", 0))
            except Exception:
                prs = 0
                issues = 0
        except Exception:
            source = "sample"
            is_sample = True
            total_contribs = 33
            commits = 33
            prs = 3
            issues = 0
            stars = 0
            followers = 1
            repos_count = 9
            repo_list = [
                {"name": "automated-store", "desc": "Full-stack automated store workflow", "lang": "TypeScript", "stars": 0, "pushed": "2026-07-23", "url": ""},
                {"name": "Salary-management", "desc": "TypeScript & Python payroll management", "lang": "TypeScript", "stars": 0, "pushed": "2026-07-22", "url": ""},
                {"name": "uniblox-assignment", "desc": "Express + TypeScript & React storefront", "lang": "TypeScript", "stars": 0, "pushed": "2026-07-10", "url": ""},
                {"name": "jovian-tech-labs", "desc": "Web engineering project", "lang": "JavaScript", "stars": 0, "pushed": "2026-06-15", "url": ""},
                {"name": "Cyborg-music-website", "desc": "Music streaming frontend", "lang": "HTML", "stars": 0, "pushed": "2025-11-10", "url": ""},
                {"name": "emi-calculator", "desc": "Modern Software Dev Workflows EMI app", "lang": "JavaScript", "stars": 0, "pushed": "2024-08-01", "url": ""},
            ]

    achievements = _scrape_achievements(username)
    rank_grade, rank_pct = _compute_rank(commits, prs, issues, stars, followers, repos_count)
    avatar_uri, avatar_tiles, _ = _process_avatar(avatar_url)

    return {
        "source": source,
        "is_sample": is_sample,
        "username": username,
        "followers": followers,
        "stars": stars,
        "repos": repos_count,
        "commits": commits,
        "prs": prs,
        "issues": issues,
        "total_contribs": total_contribs,
        "repo_list": repo_list[:6],
        "rank": rank_grade,
        "rank_pct": rank_pct,
        "achievements": achievements,
        "avatar_uri": avatar_uri,
        "avatar_tiles": avatar_tiles,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


# ---------------------------------------------------------------------------
# SVG Card Builder
# ---------------------------------------------------------------------------

class SvgCard:
    def __init__(self, width: int, height: int, fonts: FontManager) -> None:
        self.w = width
        self.h = height
        self.fonts = fonts
        self.defs: list[str] = []
        self.styles: list[str] = []
        self.body: list[str] = []
        self.used_chars: dict[str, set[str]] = {k: set() for k in FONT_SPECS}

    def track(self, font_key: str, text: str) -> str:
        self.used_chars[font_key].update(text)
        return esc(text)

    def add_def(self, xml: str) -> None:
        self.defs.append(xml)

    def add_css(self, css: str) -> None:
        self.styles.append(css)

    def add(self, xml: str) -> None:
        self.body.append(xml)

    def text(
        self,
        x: float,
        y: float,
        content: str,
        font_key: str,
        size: float,
        fill: str = TEXT,
        anchor: str = "start",
        extra: str = "",
    ) -> str:
        family, weight, _ = FONT_SPECS[font_key]
        safe = self.track(font_key, content)
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" text-anchor="{anchor}" '
            f'font-family="\'{family}\', sans-serif" font-weight="{weight}" '
            f'font-size="{size}" {extra}>{safe}</text>'
        )

    def render(self, with_shell: bool = True) -> str:
        font_css = self.fonts.build_font_face_css(self.used_chars)
        reduced_css = (
            "@media (prefers-reduced-motion: reduce) {"
            " *, *::before, *::after { animation: none !important; transition: none !important; }"
            " }"
        )
        all_css = "\n    ".join([font_css, reduced_css, *self.styles])
        shell = ""
        if with_shell:
            shell = (
                f'<rect x="0.75" y="0.75" width="{self.w - 1.5:.2f}" height="{self.h - 1.5:.2f}" '
                f'rx="18" fill="{BG_CARD}" stroke="{BORDER}" stroke-width="1.5"/>'
            )
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img">\n'
            f'  <defs>\n    ' + "\n    ".join(self.defs) + f'\n  </defs>\n'
            f'  <style>\n    {all_css}\n  </style>\n'
            f'  {shell}\n'
            + "\n".join(f"  {b}" for b in self.body)
            + "\n</svg>\n"
        )
        ET.fromstring(svg.encode("utf-8"))
        return svg


# ---------------------------------------------------------------------------
# Card 1: Header (1280 x 430) — Clean Architectural Portrait Frame (NO celestial orbit)
# ---------------------------------------------------------------------------

def render_header(data: dict[str, Any], fonts: FontManager) -> str:
    c = SvgCard(1280, 430, fonts)
    cx, cy = 225.0, 195.0

    c.add_def(
        f'<linearGradient id="hdrRingGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/>'
        f'<stop offset="50%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="{SAGE}"/>'
        f'</linearGradient>'
    )
    c.add_def(f'<clipPath id="hdrAvatarClip"><circle cx="{cx}" cy="{cy}" r="110"/></clipPath>')
    c.add_def(
        '<linearGradient id="hdrScanGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFD45C" stop-opacity="0.45"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '</linearGradient>'
    )

    # Clean technical viewfinder frame + subtle corner reticles (no planets/orbits)
    frame_x0, frame_y0, frame_sz = cx - 144.0, cy - 144.0, 288.0
    c.add(
        f'<rect x="{frame_x0:.1f}" y="{frame_y0:.1f}" width="{frame_sz}" height="{frame_sz}" rx="28" fill="#121418" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<path d="M{frame_x0 + 22},{frame_y0 + 14} h-10 v10 M{frame_x0 + frame_sz - 22},{frame_y0 + 14} h10 v10 '
        f'M{frame_x0 + 22},{frame_y0 + frame_sz - 14} h-10 v-10 M{frame_x0 + frame_sz - 22},{frame_y0 + frame_sz - 14} h10 v-10" '
        f'fill="none" stroke="{TANGERINE}" stroke-width="1.8" stroke-linecap="round"/>'
    )

    # Spinning tangerine-butter-sage gradient ring around avatar
    ring_anim = (
        ""
        if STATIC_MODE
        else f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="12s" repeatCount="indefinite"/>'
    )
    c.add(
        f'<circle cx="{cx}" cy="{cy}" r="122" fill="none" stroke="{BORDER}" stroke-width="1"/>'
        f'<circle cx="{cx}" cy="{cy}" r="117" fill="none" stroke="url(#hdrRingGrad)" stroke-width="4">{ring_anim}</circle>'
    )

    # Avatar mosaic (440 tiles) + real photo crossfade + diagonal light scan sweep
    if not STATIC_MODE:
        c.add_css("""
        @keyframes tileAssemble {
          0%   { transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.35); opacity: 0; }
          18%  { transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 1; }
          80%  { transform: translate(0px, 0px) rotate(0deg) scale(1); opacity: 1; }
          94%  { transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.35); opacity: 0; }
          100% { transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.35); opacity: 0; }
        }
        @keyframes photoFade {
          0%, 20% { opacity: 0; }
          30%, 74% { opacity: 1; }
          84%, 100% { opacity: 0; }
        }
        @keyframes scanSweep {
          0%, 31% { transform: translateX(-180px); opacity: 0; }
          34% { opacity: 1; }
          46% { transform: translateX(280px); opacity: 0.9; }
          50%, 100% { transform: translateX(280px); opacity: 0; }
        }
        .av-tile { transform-box: fill-box; transform-origin: center; animation: tileAssemble 14s cubic-bezier(0.22,1,0.36,1) infinite; }
        .av-photo { animation: photoFade 14s ease-in-out infinite; }
        .av-scan { animation: scanSweep 14s ease-in-out infinite; }
        """)
        tile_elems = []
        ax0, ay0 = cx - 112.0, cy - 112.0
        tile_sz = 224.0 / 24.0
        for t in data["avatar_tiles"]:
            tx = ax0 + t["gx"] * tile_sz
            ty = ay0 + t["gy"] * tile_sz
            tile_elems.append(
                f'<rect class="av-tile" x="{tx:.1f}" y="{ty:.1f}" width="{tile_sz + 0.6:.1f}" height="{tile_sz + 0.6:.1f}" '
                f'rx="1.5" fill="{t["color"]}" style="--dx:{t["dx"]}px;--dy:{t["dy"]}px;--r:{t["rot"]}deg;animation-delay:{t["delay"]}s"/>'
            )
        c.add(
            f'<g clip-path="url(#hdrAvatarClip)">'
            f'<circle cx="{cx}" cy="{cy}" r="110" fill="{BG_ELEVATED}"/>'
            + "".join(tile_elems)
            + f'<image class="av-photo" href="{data["avatar_uri"]}" x="{cx - 110}" y="{cy - 110}" width="220" height="220"/>'
            + f'<rect class="av-scan" x="{cx - 110}" y="{cy - 120}" width="58" height="240" fill="url(#hdrScanGrad)" transform="rotate(18 {cx} {cy})"/>'
            + '</g>'
        )
    else:
        c.add(
            f'<g clip-path="url(#hdrAvatarClip)">'
            f'<image href="{data["avatar_uri"]}" x="{cx - 110}" y="{cy - 110}" width="220" height="220"/>'
            f'</g>'
        )

    # Status bubble cleanly below frame
    status_txt = "Actively job hunting"
    st_w = fonts.measure_text(status_txt, "mono-400", 12) + 38
    st_x = cx - st_w / 2
    st_y = 368.0
    pulse = "" if STATIC_MODE else '<animate attributeName="r" values="3.5;5.5;3.5" dur="2s" repeatCount="indefinite"/>'
    c.add(
        f'<rect x="{st_x:.1f}" y="{st_y}" width="{st_w:.1f}" height="28" rx="14" fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<circle cx="{st_x + 15:.1f}" cy="{st_y + 14}" r="4" fill="{SAGE}">{pulse}</circle>'
        + c.text(st_x + 26, st_y + 18, status_txt, "mono-400", 12, TEXT)
    )

    # Right column
    rx = 438.0
    c.add(
        c.text(rx, 64, "~/github", "mono-400", 15, TANGERINE)
        + c.text(rx + fonts.measure_text("~/github ", "mono-400", 15), 64, "$ whoami", "mono-400", 15, MUTED)
    )
    if data["is_sample"]:
        c.add(
            f'<rect x="1136" y="44" width="102" height="24" rx="12" fill="{BG_ELEVATED}" stroke="{BUTTER}" stroke-width="1"/>'
            + c.text(1187, 60, "SAMPLE DATA", "mono-400", 10.5, BUTTER, anchor="middle")
        )

    # Name in Bricolage 800 at 70px
    c.add(c.text(rx, 136, PROFILE["name"], "bricolage-800", 70, TEXT))

    # Monospace Typewriter cycling 4 roles with lockstep cursor
    roles = PROFILE["roles"]
    ty_y = 182.0
    if STATIC_MODE:
        rw = fonts.measure_text(roles[0], "mono-400", 20)
        c.add(
            c.text(rx, ty_y, roles[0], "mono-400", 20, BUTTER)
            + f'<rect x="{rx + rw + 4:.1f}" y="{ty_y - 17}" width="11" height="21" rx="2" fill="{TANGERINE}"/>'
        )
    else:
        c.add_css("""
        @keyframes cursorBlink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0.15; } }
        .hdr-cursor { animation: cursorBlink 0.9s steps(1) infinite; }
        """)
        for idx, role in enumerate(roles):
            rw = fonts.measure_text(role, "mono-400", 20)
            s_pct = idx * 25.0
            in_pct = s_pct + 7.0
            hold_pct = s_pct + 20.0
            out_pct = s_pct + 24.2
            end_pct = min(99.9, s_pct + 24.9)
            c.add_css(f"""
            @keyframes roleClip{idx} {{
              0%, {s_pct:.2f}% {{ clip-path: inset(0 100% 0 0); opacity: 0; }}
              {s_pct + 0.15:.2f}% {{ clip-path: inset(0 100% 0 0); opacity: 1; }}
              {in_pct:.2f}%, {hold_pct:.2f}% {{ clip-path: inset(0 0% 0 0); opacity: 1; }}
              {out_pct:.2f}% {{ clip-path: inset(0 100% 0 0); opacity: 1; }}
              {end_pct:.2f}%, 100% {{ clip-path: inset(0 100% 0 0); opacity: 0; }}
            }}
            @keyframes curMove{idx} {{
              0%, {s_pct:.2f}% {{ transform: translateX(0px); opacity: 0; }}
              {s_pct + 0.15:.2f}% {{ transform: translateX(0px); opacity: 1; }}
              {in_pct:.2f}%, {hold_pct:.2f}% {{ transform: translateX({rw + 4:.1f}px); opacity: 1; }}
              {out_pct:.2f}% {{ transform: translateX(0px); opacity: 1; }}
              {end_pct:.2f}%, 100% {{ transform: translateX(0px); opacity: 0; }}
            }}
            .role-t-{idx} {{ animation: roleClip{idx} 16s linear infinite; }}
            .role-c-{idx} {{ animation: curMove{idx} 16s linear infinite; }}
            """)
            c.add(
                c.text(rx, ty_y, role, "mono-400", 20, BUTTER, extra=f'class="role-t-{idx}"')
                + f'<g class="role-c-{idx}"><rect class="hdr-cursor" x="{rx:.1f}" y="{ty_y - 17}" width="11" height="21" rx="2" fill="{TANGERINE}"/></g>'
            )

    # 3 info lines with small drawn SVG icons
    info_rows = [
        (228, TANGERINE, '<path d="M8 1.5a4.5 4.5 0 0 0-4.5 4.5c0 3.3 4.5 8.5 4.5 8.5s4.5-5.2 4.5-8.5A4.5 4.5 0 0 0 8 1.5zm0 6.1a1.6 1.6 0 1 1 0-3.2 1.6 1.6 0 0 1 0 3.2z" fill="none" stroke="currentColor" stroke-width="1.5"/>', PROFILE["location"]),
        (260, BUTTER, '<path d="M1 6l7-3.5L15 6 8 9.5 1 6zm2.5 1.8v4.2c0 1.3 2 2.5 4.5 2.5s4.5-1.2 4.5-2.5V7.8" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>', PROFILE["college"]),
        (292, SAGE, '<path d="M8 1.5l1.6 4.1 4.4.4-3.3 2.9 1 4.3L8 11l-3.7 2.2 1-4.3L2 6l4.4-.4L8 1.5z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>', f'Focus: {PROFILE["learning"]}'),
    ]
    for iy, col, ipath, itext in info_rows:
        c.add(
            f'<g transform="translate({rx},{iy - 13})" color="{col}">{ipath}</g>'
            + c.text(rx + 26, iy, itext, "bricolage-500", 15, TEXT if iy == 228 else MUTED)
        )

    # 4 stat pills
    stat_items = [
        ("Followers", str(data["followers"]), TANGERINE),
        ("Stars", str(data["stars"]), BUTTER),
        ("Repos", str(data["repos"]), SAGE),
        ("Yearly Contribs", str(data["total_contribs"]), BLUSH),
    ]
    pill_w, pill_h, gap = 188.0, 68.0, 14.0
    for i, (lbl, val, col) in enumerate(stat_items):
        px = rx + i * (pill_w + gap)
        py = 330.0
        c.add(
            f'<rect x="{px:.1f}" y="{py}" width="{pill_w}" height="{pill_h}" rx="12" fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1.2"/>'
            f'<circle cx="{px + 18:.1f}" cy="{py + 21}" r="4" fill="{col}"/>'
            + c.text(px + 29, py + 25, lbl, "mono-400", 11.5, MUTED)
            + c.text(px + 18, py + 53, val, "bricolage-800", 24, TEXT)
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 2: Terminal Career & Impact Log (1280 x 470) — Replaces chat Q&A
# ---------------------------------------------------------------------------

def render_about_terminal(fonts: FontManager) -> str:
    entries = PROFILE["terminal_lines"]
    # Measure exact wrapped lines per entry with hmtx
    tag_x = 58.0
    text_x = 58.0
    max_w = 1178.0
    font_sz = 14.0
    line_h = 20.0

    rows: list[dict[str, Any]] = []
    cur_y = 122.0
    for idx, ent in enumerate(entries):
        wrapped = fonts.wrap_text(ent["text"], "bricolage-500", font_sz, max_w)
        rows.append({
            "idx": idx,
            "tag": ent["tag"],
            "color": ent["color"],
            "lines": wrapped,
            "y": cur_y,
        })
        cur_y += 24.0 + len(wrapped) * line_h + 14.0

    total_h = max(470, int(cur_y + 22))
    c = SvgCard(1280, total_h, fonts)

    # Terminal chrome bar
    c.add(
        f'<path d="M18 1 H1262 A17 17 0 0 1 1279 18 V54 H1 V18 A17 17 0 0 1 18 1 Z" fill="{BG_ELEVATED}"/>'
        f'<line x1="1" y1="54" x2="1279" y2="54" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<circle cx="32" cy="28" r="5.5" fill="{TANGERINE}"/>'
        f'<circle cx="52" cy="28" r="5.5" fill="{BUTTER}"/>'
        f'<circle cx="72" cy="28" r="5.5" fill="{SAGE}"/>'
        + c.text(102, 33, "vrushti@dev:~/career-impact — zsh", "mono-400", 12.5, MUTED)
        + c.text(1244, 33, "3+ YOE · PYTHON · TYPESCRIPT · LLMs", "mono-400", 11.5, SAGE, anchor="end")
    )

    # Single command prompt at top
    prompt_user = "vrushti@dev"
    prompt_rest = ":~$ cat impact.log"
    ux = fonts.measure_text(prompt_user, "mono-400", 14.5)
    c.add(
        c.text(36, 90, prompt_user, "mono-400", 14.5, SAGE)
        + c.text(36 + ux, 90, prompt_rest, "mono-400", 14.5, TEXT)
    )

    if not STATIC_MODE:
        c.add_css("""
        @keyframes termLineIn {
          0% { opacity: 0; transform: translateX(-8px); }
          100% { opacity: 1; transform: translateX(0px); }
        }
        .term-row { animation: termLineIn 0.45s cubic-bezier(0.22,1,0.36,1) both; }
        """)

    for r in rows:
        idx = r["idx"]
        ry = r["y"]
        col = r["color"]
        cls = "" if STATIC_MODE else f'class="term-row" style="animation-delay:{0.15 + idx * 0.22:.2f}s"'
        tag_w = fonts.measure_text(r["tag"], "mono-400", 11) + 18.0
        line_elems = [
            f'<line x1="40" y1="{ry - 10:.1f}" x2="40" y2="{ry + 14 + (len(r["lines"]) - 1) * line_h:.1f}" stroke="{col}" stroke-width="2.5" stroke-linecap="round"/>',
            f'<rect x="{tag_x:.1f}" y="{ry - 14:.1f}" width="{tag_w:.1f}" height="20" rx="6" fill="{BG_ELEVATED}" stroke="{col}" stroke-opacity="0.55" stroke-width="1"/>',
            c.text(tag_x + 9, ry, r["tag"], "mono-400", 11, col),
        ]
        for li, ln in enumerate(r["lines"]):
            ly = ry + 24.0 + li * line_h
            line_elems.append(c.text(text_x, ly, ln, "bricolage-500", font_sz, TEXT))
        c.add(f"<g {cls}>" + "".join(line_elems) + "</g>")

    return c.render()


# ---------------------------------------------------------------------------
# Card 3: Tech Stack — Architectural 4-Module Matrix (1280 x 470, NO orbital)
# ---------------------------------------------------------------------------

def render_tech_stack(fonts: FontManager, icons: IconStore) -> str:
    c = SvgCard(1280, 470, fonts)

    c.add(
        c.text(36, 46, "TECHNICAL STACK", "bricolage-800", 24, TEXT)
        + c.text(280, 45, "· PRODUCTION ARCHITECTURE & TOOLING", "mono-400", 12.5, MUTED)
    )

    c.add_def(
        '<linearGradient id="stkSweepGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FF8A3D" stop-opacity="0.08"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '</linearGradient>'
    )
    if not STATIC_MODE:
        c.add_css("""
        @keyframes modSweep {
          0%, 55% { transform: translateX(-200px); opacity: 0; }
          70% { opacity: 1; }
          95%, 100% { transform: translateX(650px); opacity: 0; }
        }
        .mod-sweep { animation: modSweep 7s ease-in-out infinite; }
        """)

    # 2x2 architectural grid
    positions = [
        (32.0, 74.0, 598.0, 182.0),
        (650.0, 74.0, 598.0, 182.0),
        (32.0, 272.0, 598.0, 172.0),
        (650.0, 272.0, 598.0, 172.0),
    ]

    for g_idx, grp in enumerate(PROFILE["tech_groups"]):
        gx, gy, gw, gh = positions[g_idx]
        col = grp["color"]
        clip_id = f"stkClip{g_idx}"
        c.add_def(f'<clipPath id="{clip_id}"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="14"/></clipPath>')

        sweep_el = (
            ""
            if STATIC_MODE
            else f'<rect class="mod-sweep" x="{gx}" y="{gy}" width="160" height="{gh}" fill="url(#stkSweepGrad)" style="animation-delay:{g_idx * 1.1:.1f}s"/>'
        )
        c.add(
            f'<g clip-path="url(#{clip_id})">'
            f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="14" fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1.2"/>'
            f'<rect x="{gx}" y="{gy}" width="4" height="{gh}" fill="{col}"/>'
            + sweep_el
            + c.text(gx + 22, gy + 30, f'[{grp["code"]}] {grp["title"]}', "mono-400", 12.5, col)
            + f'<line x1="{gx + 20}" y1="{gy + 42}" x2="{gx + gw - 20}" y2="{gy + 42}" stroke="{BORDER}" stroke-width="1"/>'
        )

        # Flow tech chips cleanly inside each module using hmtx width
        px = gx + 20.0
        py = gy + 58.0
        row_h = 38.0
        for slug, label in grp["items"]:
            lbl_w = fonts.measure_text(label, "bricolage-500", 13)
            has_icon = slug is not None
            chip_w = lbl_w + (40.0 if has_icon else 24.0)
            if px + chip_w > gx + gw - 18.0:
                px = gx + 20.0
                py += row_h
            chip_parts = [
                f'<rect x="{px:.1f}" y="{py:.1f}" width="{chip_w:.1f}" height="30" rx="8" fill="#1E2128" stroke="{BORDER}" stroke-width="1"/>'
            ]
            if has_icon:
                ic = icons.get(slug)
                icol = color_for_dark_bg(ic["hex"])
                chip_parts.append(
                    f'<g transform="translate({px + 10:.1f},{py + 7:.1f}) scale(0.667)">'
                    f'<path d="{esc(ic["path"])}" fill="{icol}"/>'
                    f'</g>'
                )
                chip_parts.append(c.text(px + 31.0, py + 20.0, label, "bricolage-500", 13, TEXT))
            else:
                chip_parts.append(c.text(px + 12.0, py + 20.0, label, "bricolage-500", 13, TEXT))
            c.add("".join(chip_parts))
            px += chip_w + 8.0

        c.add("</g>")

    return c.render()


# ---------------------------------------------------------------------------
# Card 4a: GitHub Stats (630 x 380)
# ---------------------------------------------------------------------------

def _iso_bar_faces(cx: float, base_y: float, h: float, rx: float = 20.0, ry: float = 10.0) -> tuple[str, str, str]:
    top_y = base_y - h
    top = f"M{cx},{top_y - ry} L{cx + rx},{top_y} L{cx},{top_y + ry} L{cx - rx},{top_y} Z"
    left = f"M{cx - rx},{top_y} L{cx},{top_y + ry} L{cx},{base_y + ry} L{cx - rx},{base_y} Z"
    right = f"M{cx},{top_y + ry} L{cx + rx},{top_y} L{cx + rx},{base_y} L{cx},{base_y + ry} Z"
    return top, left, right


def render_github_stats(data: dict[str, Any], fonts: FontManager) -> str:
    c = SvgCard(630, 380, fonts)
    c.add(
        c.text(28, 42, "GITHUB STATS", "bricolage-800", 22, TEXT)
        + c.text(28, 62, "ISOMETRIC ACTIVITY METRICS", "mono-400", 11, MUTED)
    )
    if data["is_sample"]:
        c.add(c.text(602, 40, "SAMPLE", "mono-400", 11, BUTTER, anchor="end"))

    c.add(
        f'<polygon points="48,290 220,232 392,290 220,348" fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1.2"/>'
        f'<line x1="105" y1="271" x2="277" y2="329" stroke="{BORDER}" stroke-width="0.8"/>'
        f'<line x1="162" y1="252" x2="334" y2="310" stroke="{BORDER}" stroke-width="0.8"/>'
    )

    metrics = [
        ("Commits", data["commits"], TANGERINE),
        ("PRs", data["prs"], BUTTER),
        ("Issues", data["issues"], SAGE),
        ("Stars", data["stars"], BLUSH),
        ("Repos", data["repos"], TANGERINE),
    ]
    max_log = max(math.log10(max(1, v) + 1) for _, v, _ in metrics) or 1.0
    max_h = 155.0

    if not STATIC_MODE:
        c.add_css("""
        @keyframes valPop {
          0% { opacity: 0; transform: translateY(6px); }
          100% { opacity: 1; transform: translateY(0px); }
        }
        .bar-val { animation: valPop 0.4s ease-out both; }
        """)

    for i, (lbl, val, col) in enumerate(metrics):
        bx = 78.0 + i * 66.0
        by = 304.0 - (i % 2) * 8.0
        bar_h = max(18.0, (math.log10(max(0, val) + 1) / max_log) * max_h)
        top_0, left_0, right_0 = _iso_bar_faces(bx, by, 4.0)
        top_1, left_1, right_1 = _iso_bar_faces(bx, by, bar_h)

        col_left = darken_hex(col, 0.72)
        col_right = darken_hex(col, 0.52)
        delay = 0.15 + i * 0.14

        if STATIC_MODE:
            c.add(
                f'<path d="{left_1}" fill="{col_left}"/>'
                f'<path d="{right_1}" fill="{col_right}"/>'
                f'<path d="{top_1}" fill="{col}"/>'
                + c.text(bx, by - bar_h - 17, str(val), "bricolage-700", 14, TEXT, anchor="middle")
                + c.text(bx, by + 28, lbl, "mono-400", 11, MUTED, anchor="middle")
            )
        else:
            c.add(
                f'<path d="{left_1}" fill="{col_left}">'
                f'<animate attributeName="d" values="{left_0};{left_1}" dur="0.85s" begin="{delay:.2f}s" fill="freeze"/>'
                f'</path>'
                f'<path d="{right_1}" fill="{col_right}">'
                f'<animate attributeName="d" values="{right_0};{right_1}" dur="0.85s" begin="{delay:.2f}s" fill="freeze"/>'
                f'</path>'
                f'<path d="{top_1}" fill="{col}">'
                f'<animate attributeName="d" values="{top_0};{top_1}" dur="0.85s" begin="{delay:.2f}s" fill="freeze"/>'
                f'</path>'
                + c.text(bx, by - bar_h - 17, str(val), "bricolage-700", 14, TEXT, anchor="middle",
                         extra=f'class="bar-val" style="animation-delay:{delay + 0.55:.2f}s"')
                + c.text(bx, by + 28, lbl, "mono-400", 11, MUTED, anchor="middle")
            )

    coin_cx, coin_cy = 510.0, 196.0
    c.add_def(
        '<linearGradient id="goldCoinGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#FFF5CC"/>'
        '<stop offset="45%" stop-color="#FFD45C"/>'
        '<stop offset="100%" stop-color="#B97A12"/>'
        '</linearGradient>'
    )
    c.add_def(
        '<radialGradient id="goldFaceGrad" cx="35%" cy="30%" r="70%">'
        '<stop offset="0%" stop-color="#FFEFA8"/>'
        '<stop offset="60%" stop-color="#FFD45C"/>'
        '<stop offset="100%" stop-color="#CC8A18"/>'
        '</radialGradient>'
    )
    if not STATIC_MODE:
        c.add_css("""
        @keyframes coinFlip {
          0%, 78%  { transform: scaleX(1); }
          88%      { transform: scaleX(0.08); }
          100%     { transform: scaleX(1); }
        }
        .rank-coin { transform-box: fill-box; transform-origin: center; animation: coinFlip 6s ease-in-out infinite; }
        """)
    coin_cls = "" if STATIC_MODE else 'class="rank-coin"'
    c.add(
        f'<ellipse cx="{coin_cx}" cy="{coin_cy + 80}" rx="48" ry="10" fill="#000000" opacity="0.45"/>'
        f'<g {coin_cls}>'
        f'<circle cx="{coin_cx}" cy="{coin_cy}" r="66" fill="url(#goldCoinGrad)" stroke="#FFE89E" stroke-width="2"/>'
        f'<circle cx="{coin_cx}" cy="{coin_cy}" r="56" fill="url(#goldFaceGrad)" stroke="#9C650D" stroke-width="1.5"/>'
        f'<circle cx="{coin_cx}" cy="{coin_cy}" r="49" fill="none" stroke="#FFF3C4" stroke-opacity="0.5" stroke-dasharray="3 4"/>'
        + c.text(coin_cx, coin_cy + 16, data["rank"], "bricolage-800", 46, "#1E1505", anchor="middle")
        + '</g>'
        + c.text(coin_cx, coin_cy + 108, f'RANK · TOP {100 - data["rank_pct"]}%', "mono-400", 11.5, BUTTER, anchor="middle")
    )

    return c.render()


# ---------------------------------------------------------------------------
# Card 4b: Public Repositories List (630 x 380) — Replaces unwanted languages chart
# ---------------------------------------------------------------------------

def render_repositories(data: dict[str, Any], fonts: FontManager, icons: IconStore) -> str:
    c = SvgCard(630, 380, fonts)
    gh_ic = icons.get("github")

    c.add(
        c.text(28, 42, "REPOSITORIES", "bricolage-800", 22, TEXT)
        + c.text(28, 62, f'RECENT PUBLIC REPOS · {data["repos"]} TOTAL', "mono-400", 11, MUTED)
    )

    lang_colors = {
        "TypeScript": TANGERINE,
        "Python": BUTTER,
        "JavaScript": SAGE,
        "HTML": BLUSH,
        "CSS": MUTED,
    }

    if not STATIC_MODE:
        c.add_css("""
        @keyframes repoRowIn {
          0% { opacity: 0; transform: translateY(6px); }
          100% { opacity: 1; transform: translateY(0px); }
        }
        .repo-row { animation: repoRowIn 0.45s ease-out both; }
        """)

    repos = data["repo_list"][:6]
    y0 = 84.0
    row_h = 44.0
    gap = 4.0

    for idx, rp in enumerate(repos):
        ry = y0 + idx * (row_h + gap)
        l_col = lang_colors.get(rp["lang"], MUTED)
        cls = "" if STATIC_MODE else f'class="repo-row" style="animation-delay:{idx * 0.1:.2f}s"'
        lang_w = fonts.measure_text(rp["lang"], "mono-400", 11) + 22.0
        desc_txt = rp["desc"] or (f'Updated {rp["pushed"]}' if rp.get("pushed") else "Public repository")
        if fonts.measure_text(desc_txt, "mono-400", 11) > 250.0:
            while len(desc_txt) > 10 and fonts.measure_text(desc_txt + "...", "mono-400", 11) > 250.0:
                desc_txt = desc_txt[:-1]
            desc_txt = desc_txt.rstrip() + "..."

        c.add(
            f'<g {cls}>'
            f'<rect x="28" y="{ry:.1f}" width="574" height="{row_h}" rx="10" fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1"/>'
            f'<g transform="translate(42,{ry + 14:.1f}) scale(0.667)"><path d="{esc(gh_ic["path"])}" fill="{MUTED}"/></g>'
            + c.text(66, ry + 26, rp["name"], "bricolage-700", 14.5, TEXT)
            + c.text(262, ry + 26, desc_txt, "mono-400", 11, MUTED)
            + f'<rect x="{586 - lang_w:.1f}" y="{ry + 11:.1f}" width="{lang_w:.1f}" height="22" rx="11" fill="#1F222A"/>'
            + f'<circle cx="{586 - lang_w + 11:.1f}" cy="{ry + 22:.1f}" r="3.5" fill="{l_col}"/>'
            + c.text(586 - lang_w + 19, ry + 26, rp["lang"], "mono-400", 11, TEXT)
            + "</g>"
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 5: Coding Platforms & Verified Credentials (1280 x 236)
# ---------------------------------------------------------------------------

def render_coding_credentials(fonts: FontManager, icons: IconStore) -> str:
    c = SvgCard(1280, 236, fonts)

    c.add_def(
        '<linearGradient id="cpShineGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.30"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '</linearGradient>'
    )
    if not STATIC_MODE:
        c.add_css("""
        @keyframes cpFloat { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
        @keyframes cpShine {
          0%, 60% { transform: translateX(-120px) skewX(-20deg); opacity: 0; }
          75% { opacity: 1; }
          95%, 100% { transform: translateX(360px) skewX(-20deg); opacity: 0; }
        }
        .cp-card { animation: cpFloat 4.4s ease-in-out infinite; }
        .cp-shine { animation: cpShine 5.5s ease-in-out infinite; }
        """)

    card_w, card_h, gap = 298.0, 198.0, 16.0
    x0, y0 = 20.0, 19.0

    for i, plat in enumerate(PROFILE["credentials"]):
        px = x0 + i * (card_w + gap)
        clip_id = f"cpClip{i}"
        c.add_def(f'<clipPath id="{clip_id}"><rect x="{px:.1f}" y="{y0}" width="{card_w}" height="{card_h}" rx="16"/></clipPath>')

        if plat["icon"]:
            ic_path = icons.get(plat["icon"])["path"]
        else:
            # Custom trophy/medal glyph for Coding Ninjas CodeKaze
            ic_path = "M7 2h10v3h3a1 1 0 0 1 1 1v2c0 2.5-1.8 4.6-4.2 4.9A5.99 5.99 0 0 1 13 15.9V19h4v2H7v-2h4v-3.1A5.99 5.99 0 0 1 7.2 12.9C4.8 12.6 3 10.5 3 8V6a1 1 0 0 1 1-1h3V2zm0 5H5v1c0 1.4 1 2.6 2.3 2.9-.2-.9-.3-1.9-.3-2.9V7zm10 0v1c0 1-.1 2-.3 2.9C18 10.6 19 9.4 19 8V7h-2z"

        cls = "" if STATIC_MODE else f'class="cp-card" style="animation-delay:{i * 0.35:.2f}s"'
        shine_el = "" if STATIC_MODE else f'<rect class="cp-shine" x="{px}" y="{y0 - 10}" width="80" height="{card_h + 20}" fill="url(#cpShineGrad)" style="animation-delay:{i * 0.6:.1f}s"/>'

        bar_w = card_w - 40.0
        c.add(
            f'<g {cls} clip-path="url(#{clip_id})">'
            f'<rect x="{px:.1f}" y="{y0}" width="{card_w}" height="{card_h}" rx="16" fill="{plat["color"]}"/>'
            f'<g transform="translate({px + card_w - 115:.1f},{y0 + 76}) scale(4.8)" opacity="0.10">'
            f'<path d="{esc(ic_path)}" fill="#0F1012"/>'
            f'</g>'
            + shine_el
            + f'<g transform="translate({px + 20:.1f},{y0 + 20}) scale(0.9)">'
            + f'<path d="{esc(ic_path)}" fill="#0F1012"/>'
            + '</g>'
            + c.text(px + 50, y0 + 36, plat["name"], "bricolage-800", 19, "#0F1012")
            + c.text(px + 20, y0 + 60, plat["handle"], "mono-400", 11.5, "#23252A")
            + c.text(px + 20, y0 + 114, plat["metric"], "bricolage-800", 36, "#0F1012")
            + c.text(px + 20, y0 + 142, plat["sub"], "bricolage-700", 12.5, "#1E2025")
            + f'<rect x="{px + 20:.1f}" y="{y0 + 162}" width="{bar_w}" height="8" rx="4" fill="#0F1012" fill-opacity="0.20"/>'
            + f'<rect x="{px + 20:.1f}" y="{y0 + 162}" width="{bar_w * plat["progress"]:.1f}" height="8" rx="4" fill="#0F1012"/>'
            + "</g>"
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 6 (4 Half-Cards): Pinned-Repo Style Project Cards (630 x 256)
# ---------------------------------------------------------------------------

def render_project_card(proj: dict[str, Any], idx: int, fonts: FontManager, icons: IconStore) -> str:
    c = SvgCard(630, 256, fonts)
    c.add_def(
        '<linearGradient id="prjShine" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.25"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '</linearGradient>'
    )
    c.add_def('<clipPath id="prjClip"><rect x="0.75" y="0.75" width="628.5" height="254.5" rx="18"/></clipPath>')

    if not STATIC_MODE:
        c.add_css("""
        @keyframes prjSweep {
          0%, 65% { transform: translateX(-160px) skewX(-20deg); opacity: 0; }
          80% { opacity: 1; }
          98%, 100% { transform: translateX(720px) skewX(-20deg); opacity: 0; }
        }
        .prj-sweep { animation: prjSweep 6.5s ease-in-out infinite; }
        """)

    col = proj["color"]
    gh_ic = icons.get("github")
    shine = "" if STATIC_MODE else f'<rect class="prj-sweep" x="0" y="-10" width="90" height="280" fill="url(#prjShine)" style="animation-delay:{idx * 0.8:.1f}s"/>'

    lines = fonts.wrap_text(proj["desc"], "bricolage-500", 15, 566.0)[:2]
    badge_w = fonts.measure_text(proj["badge"], "mono-400", 11.5) + 22.0
    lang_w = fonts.measure_text(proj["lang"], "mono-400", 12) + 28.0

    chip_elems = []
    chip_x = 32.0 + lang_w + 14.0
    for slug in proj["chips"]:
        ic = icons.get(slug)
        chip_elems.append(
            f'<circle cx="{chip_x + 15:.1f}" cy="208" r="15" fill="#0F1012"/>'
            f'<g transform="translate({chip_x + 7:.1f},200) scale(0.667)">'
            f'<path d="{esc(ic["path"])}" fill="{TEXT}"/>'
            f'</g>'
        )
        chip_x += 36.0

    c.add(
        f'<g clip-path="url(#prjClip)">'
        f'<rect x="0.75" y="0.75" width="628.5" height="254.5" rx="18" fill="{col}" stroke="#0F1012" stroke-opacity="0.15" stroke-width="1.5"/>'
        f'<g transform="translate(475,110) scale(6.5)" opacity="0.09"><path d="{esc(gh_ic["path"])}" fill="#0F1012"/></g>'
        + shine
        + f'<g transform="translate(30,28) scale(0.95)"><path d="{esc(gh_ic["path"])}" fill="#0F1012"/></g>'
        + c.text(62, 46, proj["slug"], "bricolage-800", 22, "#0F1012")
        + f'<rect x="{598 - badge_w:.1f}" y="26" width="{badge_w:.1f}" height="26" rx="13" fill="#0F1012" fill-opacity="0.14" stroke="#0F1012" stroke-opacity="0.35"/>'
        + c.text(598 - badge_w / 2.0, 43, proj["badge"], "mono-400", 11.5, "#0F1012", anchor="middle")
        + "".join(c.text(32, 98 + li * 25, ln, "bricolage-500", 15, "#191B20") for li, ln in enumerate(lines))
        + f'<rect x="32" y="193" width="{lang_w:.1f}" height="30" rx="15" fill="#0F1012"/>'
        + f'<circle cx="46" cy="208" r="4" fill="{col}"/>'
        + c.text(56, 212, proj["lang"], "mono-400", 12, TEXT)
        + "".join(chip_elems)
        + c.text(598, 212, "↗", "bricolage-800", 20, "#0F1012", anchor="end")
        + "</g>"
    )

    return c.render(with_shell=False)


# ---------------------------------------------------------------------------
# Card 7: 7 Link Buttons (172 x 64) + Card 8: Monospace Footer (1280 x 84)
# ---------------------------------------------------------------------------

def render_link_button(link: dict[str, Any], idx: int, fonts: FontManager, icons: IconStore) -> str:
    c = SvgCard(172, 64, fonts)
    ic = icons.get(link["icon"])
    col = link["color"]
    c.add_def(
        f'<linearGradient id="btnGlow{idx}" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{col}" stop-opacity="0.15"/>'
        f'<stop offset="50%" stop-color="{col}" stop-opacity="1"/>'
        f'<stop offset="100%" stop-color="{col}" stop-opacity="0.15"/>'
        f'</linearGradient>'
    )
    if not STATIC_MODE:
        c.add_css("""
        @keyframes glowPulse { 0%, 100% { opacity: 0.65; } 50% { opacity: 1; } }
        .btn-glow { animation: glowPulse 2.8s ease-in-out infinite; }
        """)
    g_cls = "" if STATIC_MODE else f'class="btn-glow" style="animation-delay:{idx * 0.25:.2f}s"'

    lbl_w = fonts.measure_text(link["label"], "bricolage-700", 14.5)
    total_w = 22.0 + 9.0 + lbl_w
    start_x = (172.0 - total_w) / 2.0

    c.add(
        f'<g transform="translate({start_x:.1f},20) scale(0.88)">'
        f'<path d="{esc(ic["path"])}" fill="{col}"/>'
        f'</g>'
        + c.text(start_x + 30.0, 36, link["label"], "bricolage-700", 14.5, TEXT)
        + f'<rect {g_cls} x="22" y="54" width="128" height="3.5" rx="1.75" fill="url(#btnGlow{idx})"/>'
    )
    return c.render()


def render_footer(fonts: FontManager) -> str:
    c = SvgCard(1280, 84, fonts)
    msg = "Thanks for stopping by — let's build something that scales."
    tw = fonts.measure_text(msg, "mono-400", 16)
    sx = (1280.0 - tw) / 2.0 - 8.0

    if STATIC_MODE:
        c.add(
            c.text(sx, 48, msg, "mono-400", 16, MUTED)
            + f'<rect x="{sx + tw + 6:.1f}" y="33" width="10" height="18" rx="2" fill="{TANGERINE}"/>'
        )
    else:
        c.add_css(f"""
        @keyframes ftrType {{
          0% {{ clip-path: inset(0 100% 0 0); }}
          45%, 88% {{ clip-path: inset(0 0% 0 0); }}
          96%, 100% {{ clip-path: inset(0 100% 0 0); }}
        }}
        @keyframes ftrCursorMove {{
          0% {{ transform: translateX(0px); }}
          45%, 88% {{ transform: translateX({tw + 6:.1f}px); }}
          96%, 100% {{ transform: translateX(0px); }}
        }}
        @keyframes ftrBlink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.15; }} }}
        .ftr-txt {{ animation: ftrType 10s linear infinite; }}
        .ftr-cur-wrap {{ animation: ftrCursorMove 10s linear infinite; }}
        .ftr-cur {{ animation: ftrBlink 0.9s steps(1) infinite; }}
        """)
        c.add(
            c.text(sx, 48, msg, "mono-400", 16, MUTED, extra='class="ftr-txt"')
            + f'<g class="ftr-cur-wrap"><rect class="ftr-cur" x="{sx:.1f}" y="33" width="10" height="18" rx="2" fill="{TANGERINE}"/></g>'
        )
    return c.render()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any stale SVG files from previous layouts
    for old_svg in CARDS_DIR.glob("*.svg"):
        old_svg.unlink()

    fonts = FontManager()
    icons = IconStore(ICONS_PATH)

    print(f"Fetching GitHub profile data for {PROFILE['username']} (STATIC={int(STATIC_MODE)})...")
    data = fetch_github_data(PROFILE["username"])
    print(
        f"Data source={data['source']}, sample={data['is_sample']}, "
        f"contribs={data['total_contribs']}, repos={data['repos']}, "
        f"listed_repos={len(data['repo_list'])}, tiles={len(data['avatar_tiles'])}"
    )

    outputs: dict[str, str] = {
        "01-header.svg": render_header(data, fonts),
        "02-about-terminal.svg": render_about_terminal(fonts),
        "03-tech-stack.svg": render_tech_stack(fonts, icons),
        "04a-github-stats.svg": render_github_stats(data, fonts),
        "04b-repositories.svg": render_repositories(data, fonts, icons),
        "05-coding-credentials.svg": render_coding_credentials(fonts, icons),
        "08-footer.svg": render_footer(fonts),
    }

    for idx, proj in enumerate(PROFILE["projects"]):
        outputs[f"06{chr(97 + idx)}-project-{idx + 1}.svg"] = render_project_card(proj, idx, fonts, icons)

    for idx, link in enumerate(PROFILE["links"]):
        outputs[f"07{chr(97 + idx)}-btn-{link['id']}.svg"] = render_link_button(link, idx, fonts, icons)

    for fname, svg in outputs.items():
        (CARDS_DIR / fname).write_text(svg, encoding="utf-8")

    summary = {
        "username": data["username"],
        "updated_at": data["updated_at"],
        "source": data["source"],
        "is_sample": data["is_sample"],
        "followers": data["followers"],
        "stars": data["stars"],
        "repos": data["repos"],
        "commits": data["commits"],
        "prs": data["prs"],
        "issues": data["issues"],
        "total_contribs": data["total_contribs"],
        "rank": data["rank"],
        "repo_list": data["repo_list"],
        "achievements": data["achievements"],
    }
    DATA_OUT_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Generated {len(outputs)} SVG cards into {CARDS_DIR}")


if __name__ == "__main__":
    main()
