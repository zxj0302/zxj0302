#!/usr/bin/env python3
"""
Auto-updates zxj0302's Guofeng Anime GitHub Profile README & pure full-width
Guofeng Neofetch terminal SVGs.

Theme Pairing:
  - GitHub Dark Mode  -> Always Xuanye (玄夜鎏金: Obsidian Indigo, Antique Gold & Crimson)
  - GitHub Light Mode -> Rotates by HKT (UTC+8):
      * 06:00 - 17:59 : Qionghua (琼华玉青: Celestial Jade & Moonlight)
      * 18:00 - 05:59 : Zilan    (紫兰星阁: Orchid Purple & Peach Blossom)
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
LIGHT_THEME_OVERRIDE = os.environ.get("LIGHT_THEME_OVERRIDE", "").strip().lower()

THEMES: dict[str, dict[str, Any]] = {
    "xuanye": {
        "id": "xuanye",
        "seal": "玄夜",
        "en_name": "XUANYE",
        "edition": "MIDNIGHT · DARK",
        "badge_hex": "B45309",
        "swatches": ["#0f172a", "#eab308", "#dc2626", "#fef3c7"],
        "palette": {
            "bg": "#0b0f1b",
            "header_bg": "#13192b",
            "border": "#6b4f1d",
            "divider": "#2c293d",
            "fg": "#f5efe6",
            "muted": "#9aa3b8",
            "primary": "#eab308",
            "secondary": "#f87171",
            "tertiary": "#fde68a",
            "pill_bg": "#2c2015",
            "seal_bg": "#5c1129",
            "lang_colors": ["#eab308", "#f87171", "#fb923c", "#94a3b8"],
        },
    },
    "qionghua": {
        "id": "qionghua",
        "seal": "琼华",
        "en_name": "QIONGHUA",
        "edition": "DAYLIGHT · LIGHT",
        "badge_hex": "0F766E",
        "swatches": ["#134e4a", "#0f766e", "#0284c7", "#99f6e4"],
        "palette": {
            "bg": "#f6fcfb",
            "header_bg": "#e4f5f2",
            "border": "#7ac8be",
            "divider": "#c2e6e0",
            "fg": "#0f292e",
            "muted": "#4b6b70",
            "primary": "#0f766e",
            "secondary": "#0284c7",
            "tertiary": "#115e59",
            "pill_bg": "#d6f2ed",
            "seal_bg": "#0f766e",
            "lang_colors": ["#0f766e", "#0284c7", "#14b8a6", "#64748b"],
        },
    },
    "zilan": {
        "id": "zilan",
        "seal": "紫兰",
        "en_name": "ZILAN",
        "edition": "TWILIGHT · LIGHT",
        "badge_hex": "7E22CE",
        "swatches": ["#3b0764", "#7e22ce", "#db2777", "#d97706"],
        "palette": {
            "bg": "#fcf8ff",
            "header_bg": "#f2e6ff",
            "border": "#c99cf5",
            "divider": "#e5d0fb",
            "fg": "#24113b",
            "muted": "#665080",
            "primary": "#7e22ce",
            "secondary": "#db2777",
            "tertiary": "#b45309",
            "pill_bg": "#ede0ff",
            "seal_bg": "#7e22ce",
            "lang_colors": ["#7e22ce", "#db2777", "#d97706", "#64748b"],
        },
    },
}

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


def get_hkt_now() -> dt.datetime:
    hkt = dt.timezone(dt.timedelta(hours=8))
    return dt.datetime.now(dt.timezone.utc).astimezone(hkt)


def pick_light_theme(now_hkt: dt.datetime) -> dict[str, Any]:
    if LIGHT_THEME_OVERRIDE in {"qionghua", "zilan"}:
        return THEMES[LIGHT_THEME_OVERRIDE]
    if 6 <= now_hkt.hour < 18:
        return THEMES["qionghua"]
    return THEMES["zilan"]


def fetch_github_stats(username: str, token: str) -> dict[str, Any]:
    """Fetch live public GitHub metrics via GraphQL API with safe fallback."""
    fallback = {
        "contributions": 620,
        "public_repos": 16,
        "prs": 29,
        "years": max(1, get_hkt_now().year - 2020),
        "languages": [
            ("Python", 44.8),
            ("TypeScript", 33.6),
            ("C++", 8.8),
            ("Other", 12.8),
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

        lang_bytes: dict[str, int] = {}
        ignored_langs = {"HTML", "CSS", "SCSS", "Makefile", "Shell", "Jupyter Notebook", "TeX"}
        ignored_repos = {"MLSC", "RWDataset", "zxj0302"}
        for repo in user["repositories"]["nodes"]:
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
            "years": years,
            "languages": langs,
        }
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError):
        return fallback


def short_lang(name: str) -> str:
    return {"TypeScript": "TS", "JavaScript": "JS"}.get(name, name)


def render_terminal_svg(
    theme: dict[str, Any],
    stats: dict[str, Any],
    now_hkt: dt.datetime,
) -> str:
    p = theme["palette"]
    swatches = theme["swatches"]
    lang_colors = p["lang_colors"]
    langs = stats["languages"]
    sync_stamp = now_hkt.strftime("%Y-%m-%d %H:%M HKT")

    # Pure terminal ASCII block progress bar (32 block chars total across top languages)
    total_blocks = 30
    total_pct = sum(pct for _, pct in langs) or 100.0
    block_counts = [max(1, round((pct / total_pct) * total_blocks)) for _, pct in langs]
    diff = total_blocks - sum(block_counts)
    block_counts[0] = max(1, block_counts[0] + diff)

    bar_tspans = []
    legend_tspans = []
    for idx, ((lname, pct), count) in enumerate(zip(langs, block_counts)):
        color = lang_colors[idx % len(lang_colors)]
        bar_tspans.append(f'<tspan fill="{color}">{"█" * count}</tspan>')
        dot_dx = ' dx="12"' if idx > 0 else ""
        legend_tspans.append(
            f'<tspan fill="{color}"{dot_dx}>●</tspan>'
            f'<tspan fill="{p["fg"]}" dx="4">{html.escape(short_lang(lname))}</tspan>'
            f'<tspan fill="{p["muted"]}" dx="4">{pct:.0f}%</tspan>'
        )

    swatch_svg = []
    for idx, col_hex in enumerate(swatches):
        sx = 318 + idx * 24
        swatch_svg.append(
            f'<rect x="{sx}" y="232" width="18" height="10" rx="2.5" fill="{col_hex}" stroke="{p["divider"]}" stroke-width="0.6"/>'
        )

    pill_text = f'{theme["seal"]} · {theme["en_name"]} · {theme["edition"]}'
    pill_w = 224

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="464" viewBox="0 0 1000 290" role="img" aria-label="Xiangju Zhu Pure Guofeng Neofetch Terminal">
  <defs>
    <linearGradient id="accentLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{p["primary"]}" stop-opacity="0.95"/>
      <stop offset="72%" stop-color="{p["secondary"]}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{p["secondary"]}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace; }}
      .serif {{ font-family: "Songti SC", "STSong", "Noto Serif CJK SC", Georgia, serif; }}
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

  <!-- Outer Pure Full-Width Terminal Window (intrinsic 1600px matches banner width) -->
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

  <!-- LEFT COLUMN: GUOFENG CONSTELLATION & SEAL ASCII EMBLEM -->
  <g>
    <!-- Subtle outer octagonal Guofeng lattice + graph constellation lines -->
    <polygon points="154,58 232,96 246,164 198,218 110,218 62,164 76,96" fill="none" stroke="{p["divider"]}" stroke-width="1" stroke-dasharray="4 3"/>
    <!-- Constellation graph edges -->
    <g stroke="{p["primary"]}" stroke-width="1" opacity="0.55">
      <line x1="68" y1="84" x2="112" y2="72"/>
      <line x1="112" y1="72" x2="154" y2="58"/>
      <line x1="154" y1="58" x2="206" y2="76"/>
      <line x1="206" y1="76" x2="242" y2="108"/>
      <line x1="62" y1="164" x2="98" y2="204"/>
      <line x1="98" y1="204" x2="154" y2="226"/>
      <line x1="154" y1="226" x2="210" y2="204"/>
      <line x1="210" y1="204" x2="246" y2="164"/>
    </g>
    <!-- Graph constellation nodes -->
    <circle cx="68" cy="84" r="2.6" fill="{p["secondary"]}"/>
    <circle cx="112" cy="72" r="2.2" fill="{p["primary"]}"/>
    <circle cx="154" cy="58" r="3" fill="{p["primary"]}"/>
    <circle cx="206" cy="76" r="2.2" fill="{p["secondary"]}"/>
    <circle cx="242" cy="108" r="2.6" fill="{p["primary"]}"/>
    <circle cx="62" cy="164" r="2.4" fill="{p["primary"]}"/>
    <circle cx="98" cy="204" r="2.6" fill="{p["secondary"]}"/>
    <circle cx="154" cy="226" r="3" fill="{p["primary"]}"/>
    <circle cx="210" cy="204" r="2.6" fill="{p["secondary"]}"/>
    <circle cx="246" cy="164" r="2.4" fill="{p["primary"]}"/>

    <!-- ASCII Decorative Frame Around Central Seal -->
    <text x="154" y="96" text-anchor="middle" class="mono pri" font-size="12" opacity="0.85">✦  ╭───────────╮  ✧</text>
    <text x="154" y="114" text-anchor="middle" class="mono muted" font-size="12">╭──┤  ┌─────┐  ├──╮</text>
    <text x="154" y="176" text-anchor="middle" class="mono muted" font-size="12">╰──┤  └─────┘  ├──╯</text>
    <text x="154" y="194" text-anchor="middle" class="mono sec" font-size="12" opacity="0.85">✧  ╰───────────╯  ✦</text>

    <!-- Central Carved Guofeng Seal -->
    <rect x="122" y="119" width="64" height="44" rx="7" fill="{p["seal_bg"]}" stroke="{p["primary"]}" stroke-width="1.5"/>
    <text x="154" y="149" text-anchor="middle" class="serif" font-size="22" font-weight="700" fill="#fffaf0">{theme["seal"]}</text>

    <!-- Bottom ASCII Caption -->
    <text x="154" y="252" text-anchor="middle" class="mono pri" font-size="11.5" letter-spacing="2">GRAPH · MEMORY</text>
    <text x="154" y="269" text-anchor="middle" class="mono muted" font-size="10.5">HKU · CS · {theme["en_name"]}</text>
  </g>

  <!-- SUBTLE TERMINAL DIVIDER -->
  <line x1="292" y1="54" x2="292" y2="274" stroke="{p["divider"]}" stroke-width="1" stroke-dasharray="3 3"/>

  <!-- RIGHT COLUMN: 100% PURE NEOFETCH TERMINAL OUTPUT -->
  <text x="318" y="66" class="mono" font-size="13">
    <tspan class="sec" font-weight="700">&#10095;</tspan>
    <tspan class="pri" font-weight="600"> neofetch</tspan>
    <tspan class="muted"> --realm {theme["id"]} --sync live</tspan>
  </text>

  <rect x="318" y="77" width="652" height="1.5" fill="url(#accentLine)"/>

  <text x="318" y="102" class="mono pri" font-size="12.5" font-weight="600">Advisor</text>
  <text x="400" y="102" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="415" y="102" class="mono fg" font-size="12.5">Prof. Reynold Cheng (Department of Computer Science, HKU)</text>

  <text x="318" y="124" class="mono pri" font-size="12.5" font-weight="600">Lab</text>
  <text x="400" y="124" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="415" y="124" class="mono fg" font-size="12.5">AI Framework and Data Lab (Supervisor: Prof. Gao Cong)</text>

  <text x="318" y="146" class="mono pri" font-size="12.5" font-weight="600">Research</text>
  <text x="400" y="146" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="415" y="146" class="mono fg" font-size="12.5">Dense &amp; Signed Subgraph Discovery · Social Echo Chambers</text>

  <text x="318" y="168" class="mono pri" font-size="12.5" font-weight="600">Systems</text>
  <text x="400" y="168" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="415" y="168" class="mono fg" font-size="12.5">Agent Memory Compilers · Multi-Agent Swarm · Developer Tools</text>

  <text x="318" y="190" class="mono pri" font-size="12.5" font-weight="600">Stats</text>
  <text x="400" y="190" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="415" y="190" class="mono fg" font-size="12.5">{stats["public_repos"]} public repos · {stats["prs"]} PRs (1Y) · {stats["contributions"]:,} contributions · {stats["years"]}+ yrs</text>

  <text x="318" y="212" class="mono pri" font-size="12.5" font-weight="600">Langs</text>
  <text x="400" y="212" class="mono pri" font-size="12.5" font-weight="600">:</text>
  <text x="415" y="212" class="mono" font-size="12">{"".join(bar_tspans)}</text>
  <text x="646" y="212" class="mono" font-size="11.5">{"".join(legend_tspans)}</text>

  <!-- Palette Swatches & Sync Timestamp -->
  {"".join(swatch_svg)}
  <text x="424" y="241" class="mono muted" font-size="11.5">theme: {theme["id"]}-guofeng</text>
  <text x="970" y="241" text-anchor="end" class="mono muted" font-size="11">synced {sync_stamp}</text>

  <!-- Bottom Prompt Line -->
  <text x="318" y="269" class="mono" font-size="12.5">
    <tspan class="sec" font-weight="700">&#10095;</tspan>
    <tspan class="muted"> ls ~/projects/ </tspan>
    <tspan class="pri">agent-memory-audit/  Ludus/  dropguard/  PADS/  NDS/</tspan>
  </text>
  <rect x="810" y="256" width="7.5" height="15" rx="1.5" fill="{p["primary"]}" class="cursor"/>
</svg>
'''


def adaptive_badge(href: str, alt: str, label: str, message: str, logo_param: str, dark_hex: str, light_hex: str) -> str:
    dark_url = f"https://img.shields.io/badge/{label}-{message}-{dark_hex}?style=for-the-badge&{logo_param}"
    light_url = f"https://img.shields.io/badge/{label}-{message}-{light_hex}?style=for-the-badge&{logo_param}"
    return (
        f'  <a href="{href}">\n'
        f'    <picture>\n'
        f'      <source media="(prefers-color-scheme: dark)" srcset="{dark_url}" />\n'
        f'      <source media="(prefers-color-scheme: light)" srcset="{light_url}" />\n'
        f'      <img src="{dark_url}" alt="{alt}" />\n'
        f'    </picture>\n'
        f'  </a>'
    )


def render_readme(dark_theme: dict[str, Any], light_theme: dict[str, Any]) -> str:
    d_id = dark_theme["id"]
    l_id = light_theme["id"]
    d_hex = dark_theme["badge_hex"]
    l_hex = light_theme["badge_hex"]

    badges_html = "\n".join([
        adaptive_badge("https://xiangjuzhu.com/cv", "Homepage & CV", "Homepage_%26_CV", "xiangjuzhu.com", "logo=safari&logoColor=white", d_hex, l_hex),
        adaptive_badge("https://scholar.google.com/citations?hl=en&user=5hF0Dc8AAAAJ", "Google Scholar", "Google_Scholar", "Profile", "logo=googlescholar&logoColor=white", d_hex, l_hex),
        adaptive_badge("https://www.linkedin.com/in/xiangju-zhu-027891307", "LinkedIn", "LinkedIn", "Xiangju_Zhu", f"logo={LINKEDIN_LOGO}", d_hex, l_hex),
        adaptive_badge("https://xiangjuzhu.com/Resume.pdf", "Resume PDF", "Resume", "PDF", f"logo={PDF_LOGO}", d_hex, l_hex),
        adaptive_badge("mailto:hi@xiangjuzhu.com", "Email", "Email", "hi%40xiangjuzhu.com", "logo=gmail&logoColor=white", d_hex, l_hex),
    ])

    skills_html = "\n  ".join(
        f'<img src="{url}" alt="{name}" title="{name}" width="36" height="36" />&nbsp;&nbsp;'
        for name, url in SKILL_ICONS
    )

    return f'''<div align="center">

<!-- Adaptive Guofeng Hero Banner: Dark -> Xuanye | Light -> Qionghua (Day) / Zilan (Evening) -->
<a href="https://xiangjuzhu.com/cv">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/banners/banner-{d_id}.jpg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/banners/banner-{l_id}.jpg" />
    <img src="./assets/banners/banner-{d_id}.jpg" alt="Xiangju Zhu — Guofeng Profile Banner" width="100%" />
  </picture>
</a>

<br/>

<!-- Pure 100% Full-Width Guofeng Neofetch Terminal (Synced to Dark/Light Edition) -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/terminal-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/terminal-light.svg" />
  <img alt="zxj0302 Pure Guofeng Neofetch Terminal" src="./assets/terminal-dark.svg" width="100%" />
</picture>

<br/><br/>

<!-- Quick Links (Color-synced to Active Dark/Light Guofeng Theme) -->
<p>
{badges_html}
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
  <source media="(prefers-color-scheme: dark)" srcset="./assets/snakes/snake-{d_id}-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/snakes/snake-{l_id}-light.svg" />
  <img alt="Contribution Snake Animation" src="./assets/snakes/snake-{d_id}-dark.svg" width="100%" />
</picture>

</div>

<details>
<summary><sub>✦ Adaptive Guofeng Editions — <b>Dark: Xuanye (`玄夜`)</b> · <b>Light ({light_theme["en_name"]} `{light_theme["seal"]}`)</b> · expand to view all three</sub></summary>

<br/>

| Edition | Mode &amp; Schedule (HKT) | Palette | Preview |
| :--- | :--- | :--- | :---: |
| **Xuanye · Midnight** (`玄夜`) | GitHub **Dark** Mode | Obsidian Indigo · Antique Gold | <img src="./assets/banners/banner-xuanye.jpg" width="240" alt="Xuanye Midnight" /> |
| **Qionghua · Daylight** (`琼华`) | GitHub **Light** (`06:00–18:00`) | Celestial Jade · Moonlight Silver | <img src="./assets/banners/banner-qionghua.jpg" width="240" alt="Qionghua Daylight" /> |
| **Zilan · Twilight** (`紫兰`) | GitHub **Light** (`18:00–06:00`) | Orchid Purple · Peach Blossom | <img src="./assets/banners/banner-zilan.jpg" width="240" alt="Zilan Twilight" /> |

</details>
'''


def main() -> None:
    now_hkt = get_hkt_now()
    dark_theme = THEMES["xuanye"]
    light_theme = pick_light_theme(now_hkt)
    stats = fetch_github_stats(USERNAME, GITHUB_TOKEN)

    assets_dir = ROOT / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    (assets_dir / "terminal-dark.svg").write_text(
        render_terminal_svg(dark_theme, stats, now_hkt), encoding="utf-8"
    )
    (assets_dir / "terminal-light.svg").write_text(
        render_terminal_svg(light_theme, stats, now_hkt), encoding="utf-8"
    )
    (ROOT / "README.md").write_text(render_readme(dark_theme, light_theme), encoding="utf-8")

    print(
        f"Updated profile for {USERNAME}: dark={dark_theme['id']}, light={light_theme['id']} "
        f"({now_hkt.strftime('%Y-%m-%d %H:%M HKT')}), "
        f"contributions={stats['contributions']}, repos={stats['public_repos']}"
    )


if __name__ == "__main__":
    main()
