#!/usr/bin/env python3
"""
Auto-updates zxj0302's Guofeng Anime GitHub Profile README & full-width
Neofetch + Live Bento Metrics terminal SVG based on Hong Kong / Beijing Time (UTC+8).

Schedule (UTC+8):
  - 06:00 - 17:59 : qionghua (Daylight · Celestial Jade & Moonlight)
  - 18:00 - 21:59 : zilan    (Twilight · Orchid Purple & Peach Blossom)
  - 22:00 - 05:59 : xuanye   (Midnight · Obsidian Indigo, Gold & Crimson)
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
USERNAME = os.environ.get("GH_USERNAME", "zxj0302")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
THEME_OVERRIDE = os.environ.get("THEME_OVERRIDE", "").strip().lower()

THEMES: dict[str, dict[str, Any]] = {
    "qionghua": {
        "id": "qionghua",
        "seal": "琼华",
        "en_name": "QIONGHUA",
        "edition": "DAYLIGHT",
        "window": "06:00–18:00 HKT",
        "tagline": "Cloud-sea jade & moonlight constellations",
        "badge_hex": "0F766E",
        "swatches": ["#134e4a", "#2dd4bf", "#7dd3fc", "#f8fafc"],
        "dark": {
            "bg": "#0a151b",
            "header_bg": "#0f2029",
            "card_bg": "#0e1d25",
            "border": "#1f5a5c",
            "divider": "#1c3f47",
            "fg": "#e6f4f1",
            "muted": "#8fb0b6",
            "primary": "#2dd4bf",
            "secondary": "#7dd3fc",
            "tertiary": "#ccfbf1",
            "pill_bg": "#113238",
            "lang_colors": ["#2dd4bf", "#38bdf8", "#a7f3d0", "#94a3b8"],
        },
        "light": {
            "bg": "#f6fcfb",
            "header_bg": "#e6f6f3",
            "card_bg": "#ffffff",
            "border": "#99d6ce",
            "divider": "#cceae5",
            "fg": "#0f292e",
            "muted": "#4b6b70",
            "primary": "#0f766e",
            "secondary": "#0284c7",
            "tertiary": "#115e59",
            "pill_bg": "#d8f3ee",
            "lang_colors": ["#0f766e", "#0284c7", "#14b8a6", "#64748b"],
        },
    },
    "zilan": {
        "id": "zilan",
        "seal": "紫兰",
        "en_name": "ZILAN",
        "edition": "TWILIGHT",
        "window": "18:00–22:00 HKT",
        "tagline": "Orchid pavilion & starlight scroll",
        "badge_hex": "7E22CE",
        "swatches": ["#2e1065", "#c084fc", "#f472b6", "#fbbf24"],
        "dark": {
            "bg": "#110d1f",
            "header_bg": "#1b1430",
            "card_bg": "#17112a",
            "border": "#4c2d7a",
            "divider": "#322254",
            "fg": "#f3ebff",
            "muted": "#a799c4",
            "primary": "#c084fc",
            "secondary": "#f472b6",
            "tertiary": "#fde68a",
            "pill_bg": "#2b1c4a",
            "lang_colors": ["#c084fc", "#f472b6", "#fbbf24", "#94a3b8"],
        },
        "light": {
            "bg": "#fcf8ff",
            "header_bg": "#f3e8ff",
            "card_bg": "#ffffff",
            "border": "#d8b4fe",
            "divider": "#e9d5ff",
            "fg": "#24113b",
            "muted": "#665080",
            "primary": "#7e22ce",
            "secondary": "#db2777",
            "tertiary": "#b45309",
            "pill_bg": "#efe2ff",
            "lang_colors": ["#7e22ce", "#db2777", "#d97706", "#64748b"],
        },
    },
    "xuanye": {
        "id": "xuanye",
        "seal": "玄夜",
        "en_name": "XUANYE",
        "edition": "MIDNIGHT",
        "window": "22:00–06:00 HKT",
        "tagline": "Obsidian palace night, gold & crimson",
        "badge_hex": "B45309",
        "swatches": ["#0f172a", "#eab308", "#dc2626", "#fef3c7"],
        "dark": {
            "bg": "#0b0f1b",
            "header_bg": "#13192b",
            "card_bg": "#111626",
            "border": "#6b4f1d",
            "divider": "#2c293d",
            "fg": "#f5efe6",
            "muted": "#9aa3b8",
            "primary": "#eab308",
            "secondary": "#f87171",
            "tertiary": "#fde68a",
            "pill_bg": "#2c2015",
            "lang_colors": ["#eab308", "#f87171", "#fb923c", "#94a3b8"],
        },
        "light": {
            "bg": "#fffdf7",
            "header_bg": "#fef3dc",
            "card_bg": "#ffffff",
            "border": "#e5c37a",
            "divider": "#f1dfb4",
            "fg": "#1e1b18",
            "muted": "#6b6257",
            "primary": "#b45309",
            "secondary": "#be123c",
            "tertiary": "#92400e",
            "pill_bg": "#fcebc9",
            "lang_colors": ["#b45309", "#be123c", "#d97706", "#64748b"],
        },
    },
}


def get_hkt_now() -> dt.datetime:
    hkt = dt.timezone(dt.timedelta(hours=8))
    return dt.datetime.now(dt.timezone.utc).astimezone(hkt)


def pick_theme(now_hkt: dt.datetime) -> dict[str, Any]:
    if THEME_OVERRIDE in THEMES:
        return THEMES[THEME_OVERRIDE]
    hour = now_hkt.hour
    if 6 <= hour < 18:
        return THEMES["qionghua"]
    if 18 <= hour < 22:
        return THEMES["zilan"]
    return THEMES["xuanye"]


def fetch_github_stats(username: str, token: str) -> dict[str, Any]:
    """Fetch live public GitHub metrics via GraphQL API with safe fallback."""
    fallback = {
        "contributions": 610,
        "public_repos": 15,
        "prs": 29,
        "stars": 4,
        "years": max(1, get_hkt_now().year - 2020),
        "languages": [
            ("Python", 48.0),
            ("TypeScript", 27.0),
            ("Jupyter", 15.0),
            ("C++ / JS", 10.0),
        ],
    }

    if not token:
        return fallback

    query = """
    query($login: String!) {
      user(login: $login) {
        createdAt
        allPublicRepos: repositories(privacy: PUBLIC, ownerAffiliations: OWNER) {
          totalCount
        }
        repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
          nodes {
            name
            stargazerCount
            languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
        contributionsCollection {
          contributionCalendar { totalContributions }
          totalPullRequestContributions
        }
      }
    }
    """

    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "zxj0302-profile-updater",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        user = data.get("data", {}).get("user")
        if not user:
            return fallback

        created_year = int(user["createdAt"][:4])
        years = max(1, get_hkt_now().year - created_year)

        public_repos = int(user["allPublicRepos"]["totalCount"])
        repos_data = user["repositories"]
        stars = sum(int(n["stargazerCount"]) for n in repos_data["nodes"])

        lang_bytes: dict[str, int] = {}
        ignored_langs = {"HTML", "CSS", "SCSS", "Makefile", "Shell", "Jupyter Notebook", "TeX"}
        ignored_repos = {"MLSC", "RWDataset", "zxj0302"}
        for repo in repos_data["nodes"]:
            if repo.get("name") in ignored_repos:
                continue
            for edge in repo["languages"]["edges"]:
                lname = edge["node"]["name"]
                if lname in ignored_langs:
                    continue
                lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge["size"])

        total_bytes = sum(lang_bytes.values())
        if total_bytes > 0:
            ranked = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
            top3 = ranked[:3]
            other_bytes = sum(v for _, v in ranked[3:])
            langs = [(k, round(v * 100.0 / total_bytes, 1)) for k, v in top3]
            if other_bytes > 0:
                rem = round(max(0.1, 100.0 - sum(pct for _, pct in langs)), 1)
                langs.append(("Other", rem))
        else:
            langs = fallback["languages"]

        cc = user["contributionsCollection"]
        contributions = int(cc["contributionCalendar"]["totalContributions"])
        prs = int(cc["totalPullRequestContributions"])

        return {
            "contributions": contributions,
            "public_repos": public_repos,
            "prs": prs,
            "stars": stars,
            "years": years,
            "languages": langs,
        }
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError):
        return fallback


def compute_rank(contributions: int) -> str:
    if contributions >= 1000:
        return "RANK S+"
    if contributions >= 500:
        return "RANK S"
    if contributions >= 250:
        return "RANK A+"
    return "RANK A"


def render_terminal_svg(
    theme: dict[str, Any],
    mode: str,
    stats: dict[str, Any],
    now_hkt: dt.datetime,
) -> str:
    p = theme[mode]
    swatches = theme["swatches"]
    lang_colors = p["lang_colors"]
    langs = stats["languages"]
    rank = compute_rank(stats["contributions"])
    sync_stamp = now_hkt.strftime("%Y-%m-%d %H:%M HKT")

    # Build segmented language bar (total width 324)
    bar_x = 648
    bar_y = 208
    bar_w = 324
    bar_h = 9
    seg_svg = []
    cur_x = float(bar_x)
    total_pct = sum(pct for _, pct in langs) or 100.0
    for idx, (lname, pct) in enumerate(langs):
        seg_w = (pct / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = max(2.0, (bar_x + bar_w) - cur_x)
        color = lang_colors[idx % len(lang_colors)]
        seg_svg.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{color}"/>'
        )
        cur_x += seg_w

    # Build 2x2 language legend
    legend_svg = []
    for idx, (lname, pct) in enumerate(langs[:4]):
        col = idx % 2
        row = idx // 2
        lx = 648 + col * 166
        ly = 234 + row * 19
        color = lang_colors[idx % len(lang_colors)]
        legend_svg.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="3.6" fill="{color}"/>'
            f'<text x="{lx + 14}" y="{ly}" class="mono muted" font-size="11.5">{html.escape(lname)}</text>'
            f'<text x="{lx + 154}" y="{ly}" text-anchor="end" class="mono fg" font-size="11.5">{pct:.1f}%</text>'
        )

    # Color swatches on left neofetch footer
    swatch_svg = []
    for idx, col_hex in enumerate(swatches):
        sx = 30 + idx * 24
        swatch_svg.append(
            f'<rect x="{sx}" y="220" width="18" height="10" rx="2.5" fill="{col_hex}" stroke="{p["divider"]}" stroke-width="0.6"/>'
        )

    pill_text = f'{theme["seal"]} · {theme["en_name"]} · {theme["edition"]}'
    pill_w = 190

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="464" viewBox="0 0 1000 290" role="img" aria-label="Xiangju Zhu Guofeng Terminal">
  <defs>
    <clipPath id="langBarClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5"/>
    </clipPath>
    <linearGradient id="accentLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{p["primary"]}" stop-opacity="0.95"/>
      <stop offset="65%" stop-color="{p["secondary"]}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{p["secondary"]}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .fg {{ fill: {p["fg"]}; }}
      .muted {{ fill: {p["muted"]}; }}
      .pri {{ fill: {p["primary"]}; }}
      .sec {{ fill: {p["secondary"]}; }}
      .ter {{ fill: {p["tertiary"]}; }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    </style>
  </defs>

  <!-- Outer Terminal Window (intrinsic 1600px width matches hero banner edge-to-edge) -->
  <rect x="1" y="1" width="998" height="288" rx="14" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1.5"/>

  <!-- Top Titlebar -->
  <path d="M15 1.75 H985 A13.25 13.25 0 0 1 998.25 15 V38 H1.75 V15 A13.25 13.25 0 0 1 15 1.75 Z" fill="{p["header_bg"]}"/>
  <line x1="1" y1="38" x2="999" y2="38" stroke="{p["divider"]}" stroke-width="1"/>

  <!-- Window Traffic Lights -->
  <circle cx="24" cy="20" r="5.5" fill="#fb7185"/>
  <circle cx="42" cy="20" r="5.5" fill="#fbbf24"/>
  <circle cx="60" cy="20" r="5.5" fill="#34d399"/>
  <text x="80" y="24" class="mono pri" font-size="12.5" font-weight="600">zxj0302@hku-cs:~</text>

  <!-- Right Titlebar Edition Pill -->
  <rect x="{982 - pill_w}" y="9" width="{pill_w}" height="21" rx="10.5" fill="{p["pill_bg"]}" stroke="{p["border"]}" stroke-width="0.9"/>
  <text x="{982 - pill_w / 2:.1f}" y="23.5" text-anchor="middle" class="mono pri" font-size="11" font-weight="600">{html.escape(pill_text)}</text>

  <!-- LEFT COLUMN: NEOFETCH TERMINAL (Zero-redundancy structured profile) -->
  <text x="30" y="66" class="mono" font-size="12.5">
    <tspan class="sec" font-weight="700">&#10095;</tspan>
    <tspan class="pri" font-weight="600"> neofetch</tspan>
    <tspan class="muted"> --realm {theme["id"]} --window {theme["window"]}</tspan>
  </text>

  <rect x="30" y="78" width="564" height="1.5" fill="url(#accentLine)"/>

  <text x="30" y="106" class="mono pri" font-size="12.5" font-weight="600">Advisor</text>
  <text x="104" y="106" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="118" y="106" class="mono fg" font-size="12.5">Prof. Reynold Cheng (Department of CS, HKU)</text>

  <text x="30" y="131" class="mono pri" font-size="12.5" font-weight="600">Lab</text>
  <text x="104" y="131" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="118" y="131" class="mono fg" font-size="12.5">AI Framework and Data Lab (Prof. Gao Cong)</text>

  <text x="30" y="156" class="mono pri" font-size="12.5" font-weight="600">Research</text>
  <text x="104" y="156" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="118" y="156" class="mono fg" font-size="12.5">Dense &amp; Signed Subgraph Discovery · Echo Chambers</text>

  <text x="30" y="181" class="mono pri" font-size="12.5" font-weight="600">Systems</text>
  <text x="104" y="181" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="118" y="181" class="mono fg" font-size="12.5">Agent Memory Compilers · Multi-Agent Swarm · Tools</text>

  <!-- Palette Swatches -->
  {"".join(swatch_svg)}
  <text x="136" y="229" class="mono muted" font-size="11.5">theme: {theme["id"]}-guofeng</text>

  <!-- Bottom Prompt Line -->
  <text x="30" y="264" class="mono" font-size="12.5">
    <tspan class="sec" font-weight="700">&#10095;</tspan>
    <tspan class="muted"> ls ~/projects/ </tspan>
    <tspan class="pri">agent-memory-audit/ Ludus/ dropguard/ PADS/</tspan>
  </text>
  <rect x="488" y="251" width="7.5" height="15" rx="1.5" fill="{p["primary"]}" class="cursor"/>

  <!-- VERTICAL DIVIDER -->
  <line x1="622" y1="54" x2="622" y2="274" stroke="{p["divider"]}" stroke-width="1" stroke-dasharray="3 3"/>

  <!-- RIGHT COLUMN: LIVE BENTO METRICS -->
  <text x="648" y="66" class="mono pri" font-size="12" font-weight="700">&#10022; LIVE METRICS</text>
  <rect x="900" y="52" width="72" height="20" rx="10" fill="{p["pill_bg"]}" stroke="{p["border"]}" stroke-width="0.8"/>
  <text x="936" y="65.5" text-anchor="middle" class="mono sec" font-size="11" font-weight="700">{rank}</text>

  <!-- 2x2 Stat Tiles -->
  <rect x="648" y="80" width="156" height="50" rx="9" fill="{p["card_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="660" y="98" class="sans muted" font-size="11">Public Repos</text>
  <text x="660" y="120" class="mono fg" font-size="17" font-weight="700">{stats["public_repos"]}</text>

  <rect x="816" y="80" width="156" height="50" rx="9" fill="{p["card_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="828" y="98" class="sans muted" font-size="11">Pull Requests (1Y)</text>
  <text x="828" y="120" class="mono fg" font-size="17" font-weight="700">{stats["prs"]}</text>

  <rect x="648" y="138" width="156" height="50" rx="9" fill="{p["card_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="660" y="156" class="sans muted" font-size="11">Contributions (1Y)</text>
  <text x="660" y="178" class="mono fg" font-size="17" font-weight="700">{stats["contributions"]:,}</text>

  <rect x="816" y="138" width="156" height="50" rx="9" fill="{p["card_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="828" y="156" class="sans muted" font-size="11">GitHub Tenure</text>
  <text x="828" y="178" class="mono pri" font-size="17" font-weight="700">{stats["years"]}+ yrs</text>

  <!-- Languages Distribution -->
  <text x="648" y="201" class="mono muted" font-size="11">Top Languages</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5" fill="{p["divider"]}"/>
  <g clip-path="url(#langBarClip)">
    {"".join(seg_svg)}
  </g>
  {"".join(legend_svg)}

  <!-- Sync Footer -->
  <text x="972" y="274" text-anchor="end" class="mono muted" font-size="10.5">Synced {sync_stamp}</text>
</svg>
'''


LINKEDIN_LOGO = (
    "data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0id2hpdGUiPjxwYXRoIGQ9Ik0xOSAzYTIgMiAwIDAgMSAyIDJ2MTRhMiAyIDAgMCAxLTIgMkg1YTIgMiAwIDAgMS0yLTJWNWEyIDIgMCAwIDEgMi0yaDE0bS0uNSAxNS41di01LjNhMy4yNiAzLjI2IDAgMCAwLTMuMjYtMy4yNmMtLjg1IDAtMS44NC41Mi0yLjI4IDEuM3YtMS4xMWgtMi43OXY4LjM3aDIuNzl2LTQuOTNjMC0uNzcuNjItMS40IDEuMzktMS40YTEuNCAxLjQgMCAwIDEgMS40IDEuNHY0LjkzaDIuNzVNNi44OCA4LjU2YTEuNjggMS42OCAwIDAgMCAxLjY4LTEuNjhjMC0uOTMtLjc1LTEuNjktMS42OC0xLjY5YTEuNjkgMS42OSAwIDAgMC0xLjY5IDEuNjljMCAuOTMuNzYgMS42OCAxLjY5IDEuNjhtMS4zOSA5Ljk0di04LjM3SDUuNXY4LjM3aDIuNzd6Ii8%2BPC9zdmc%2B"
)
PDF_LOGO = (
    "data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0id2hpdGUiPjxwYXRoIGQ9Ik0xNCAySDZhMiAyIDAgMCAwLTIgMnYxNmEyIDIgMCAwIDAgMiAyaDEyYTIgMiAwIDAgMCAyLTJWOGwtNi02em0tMSAybDUgNWgtNVY0ek04IDEzaDh2MS41SDhWMTN6bTAgM2g4djEuNUg4VjE2em0wLTZoM3YxLjVIOFYxMHoiLz48L3N2Zz4%3D"
)
DEVICON_BASE = "https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons"
SKILL_ICONS = [
    ("C++", f"{DEVICON_BASE}/cplusplus/cplusplus-original.svg"),
    ("C", f"{DEVICON_BASE}/c/c-original.svg"),
    ("Python", f"{DEVICON_BASE}/python/python-original.svg"),
    ("TypeScript", f"{DEVICON_BASE}/typescript/typescript-original.svg"),
    ("JavaScript", f"{DEVICON_BASE}/javascript/javascript-original.svg"),
    ("Go", f"{DEVICON_BASE}/go/go-original-wordmark.svg"),
    ("Java", f"{DEVICON_BASE}/java/java-original.svg"),
    ("PostgreSQL", f"{DEVICON_BASE}/postgresql/postgresql-original.svg"),
    ("PyTorch", f"{DEVICON_BASE}/pytorch/pytorch-original.svg"),
    ("React", f"{DEVICON_BASE}/react/react-original.svg"),
    ("Cloudflare", f"{DEVICON_BASE}/cloudflare/cloudflare-original.svg"),
    ("Docker", f"{DEVICON_BASE}/docker/docker-original.svg"),
    ("CMake", f"{DEVICON_BASE}/cmake/cmake-original.svg"),
    ("Git", f"{DEVICON_BASE}/git/git-original.svg"),
]


def render_readme(theme: dict[str, Any]) -> str:
    tid = theme["id"]
    badge = theme["badge_hex"]
    skills_html = "\n  ".join(
        f'<img src="{url}" alt="{name}" title="{name}" width="36" height="36" />&nbsp;&nbsp;'
        for name, url in SKILL_ICONS
    )
    return f'''<div align="center">

<!-- Guofeng Anime Hero Banner (Auto-rotates by HKT Time of Day) -->
<a href="https://xiangjuzhu.com/cv">
  <img src="./assets/banners/banner-{tid}.jpg" alt="Xiangju Zhu — {theme["en_name"]} {theme["edition"]} Edition" width="100%" />
</a>

<br/>

<!-- Full-Width Guofeng Neofetch + Live Bento Metrics Terminal -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/terminal-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/terminal-light.svg" />
  <img alt="zxj0302 Live Terminal &amp; Metrics" src="./assets/terminal-dark.svg" width="100%" />
</picture>

<br/><br/>

<!-- Quick Links (Color-synced to Active Guofeng Theme, Verified Logos) -->
<p>
  <a href="https://xiangjuzhu.com/cv">
    <img src="https://img.shields.io/badge/Homepage_%26_CV-xiangjuzhu.com-{badge}?style=for-the-badge&logo=safari&logoColor=white" alt="Homepage & CV" />
  </a>
  <a href="https://scholar.google.com/citations?hl=en&user=5hF0Dc8AAAAJ">
    <img src="https://img.shields.io/badge/Google_Scholar-Profile-{badge}?style=for-the-badge&logo=googlescholar&logoColor=white" alt="Google Scholar" />
  </a>
  <a href="https://www.linkedin.com/in/xiangju-zhu-027891307">
    <img src="https://img.shields.io/badge/LinkedIn-Xiangju_Zhu-{badge}?style=for-the-badge&logo={LINKEDIN_LOGO}" alt="LinkedIn" />
  </a>
  <a href="https://xiangjuzhu.com/Resume.pdf">
    <img src="https://img.shields.io/badge/Resume-PDF-{badge}?style=for-the-badge&logo={PDF_LOGO}" alt="Resume PDF" />
  </a>
  <a href="mailto:hi@xiangjuzhu.com">
    <img src="https://img.shields.io/badge/Email-hi%40xiangjuzhu.com-{badge}?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" />
  </a>
</p>

<!-- Plugin Recognition Badges -->
<p>
  <a href="https://github.com/biTQ-m/awesome-antigravity-plugins">
    <img src="https://img.shields.io/badge/Awesome-Antigravity%20Plugins-6366f1?style=flat-square&logo=google&logoColor=white" alt="Mentioned in Awesome Antigravity Plugins" />
  </a>
  <a href="https://hol.org/registry/plugins/zxj0302%2Fscratchpad-plugin?utm_source=hol_marketplace&utm_medium=plugins_badge&utm_campaign=plugins&utm_content=zxj0302%2Fscratchpad-plugin&ref=plugin-author-d6bfda13">
    <img src="https://img.shields.io/endpoint?style=flat-square&url=https%3A%2F%2Fhol.org%2Fapi%2Fregistry%2Fbadges%2Fplugin%3Fslug%3Dzxj0302%252Fscratchpad-plugin%26metric%3Drelease" alt="HOL Guard" />
  </a>
</p>

<!-- Tech Stack (ProfileMe-style Individual Colored Devicon SVGs) -->
<p>
  {skills_html}
</p>

<br/>

<!-- Theme-Matched Contribution Snake Animation -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/snakes/snake-{tid}-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/snakes/snake-{tid}-light.svg" />
  <img alt="Contribution Snake Animation" src="./assets/snakes/snake-{tid}-dark.svg" width="100%" />
</picture>

</div>

<details>
<summary><sub>✦ Currently displaying <b>{theme["en_name"]} · {theme["edition"]}</b> ({theme["window"]}) — expand to preview all three time-of-day Guofeng editions</sub></summary>

<br/>

| Edition | Active Hours (UTC+8 / HKT) | Palette | Preview |
| :--- | :--- | :--- | :---: |
| **Qionghua · Daylight** (`琼华`) | `06:00 – 18:00` | Celestial Jade · Moonlight Silver | <img src="./assets/banners/banner-qionghua.jpg" width="240" alt="Qionghua Daylight" /> |
| **Zilan · Twilight** (`紫兰`) | `18:00 – 22:00` | Orchid Purple · Peach Blossom | <img src="./assets/banners/banner-zilan.jpg" width="240" alt="Zilan Twilight" /> |
| **Xuanye · Midnight** (`玄夜`) | `22:00 – 06:00` | Obsidian Indigo · Antique Gold | <img src="./assets/banners/banner-xuanye.jpg" width="240" alt="Xuanye Midnight" /> |

</details>
'''


def main() -> None:
    now_hkt = get_hkt_now()
    theme = pick_theme(now_hkt)
    stats = fetch_github_stats(USERNAME, GITHUB_TOKEN)

    assets_dir = ROOT / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    (assets_dir / "terminal-dark.svg").write_text(
        render_terminal_svg(theme, "dark", stats, now_hkt), encoding="utf-8"
    )
    (assets_dir / "terminal-light.svg").write_text(
        render_terminal_svg(theme, "light", stats, now_hkt), encoding="utf-8"
    )
    (ROOT / "README.md").write_text(render_readme(theme), encoding="utf-8")

    print(
        f"Updated profile for {USERNAME}: theme={theme['id']} "
        f"({now_hkt.strftime('%Y-%m-%d %H:%M HKT')}), "
        f"contributions={stats['contributions']}, repos={stats['public_repos']}"
    )


if __name__ == "__main__":
    main()
