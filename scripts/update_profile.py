#!/usr/bin/env python3
"""
Auto-updates zxj0302's 4-card Guofeng Bento GitHub Profile README & SVGs.

Adaptive Pairing:
  - GitHub Dark Mode  -> Midnight Gold & Crimson (assets/banners/banner-xuanye.jpg)
  - GitHub Light Mode -> Rotates by HKT (UTC+8):
      * 06:00 - 17:59 : Daylight Celestial Jade  (assets/banners/banner-qionghua.jpg)
      * 18:00 - 05:59 : Twilight Orchid & Peach  (assets/banners/banner-zilan.jpg)
"""

from __future__ import annotations

import base64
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
        "badge_hex": "B45309",
        "swatches": ["#0f172a", "#eab308", "#dc2626", "#fef3c7"],
        "palette": {
            "term_bg": "#0b0f1b",
            "term_header": "#121829",
            "card_bg": "#111624",
            "tile_bg": "#0c101b",
            "border": "#6b4f1d",
            "card_border": "#4a381b",
            "divider": "#262b3d",
            "fg": "#f5efe6",
            "muted": "#9aa3b8",
            "primary": "#eab308",
            "secondary": "#f87171",
            "tertiary": "#fde68a",
            "pill_bg": "#2a1f16",
            "lang_colors": ["#eab308", "#f87171", "#fb923c", "#94a3b8"],
            "grid": ["#181e2c", "#451a03", "#9a3412", "#d97706", "#facc15"],
            "snake_body": "#f59e0b",
            "snake_head": "#ef4444",
        },
    },
    "qionghua": {
        "id": "qionghua",
        "badge_hex": "0F766E",
        "swatches": ["#134e4a", "#0f766e", "#0284c7", "#99f6e4"],
        "palette": {
            "term_bg": "#0b1a20",
            "term_header": "#11262e",
            "card_bg": "#f5fdfc",
            "tile_bg": "#ffffff",
            "border": "#26827c",
            "card_border": "#96d6ce",
            "divider": "#cae9e4",
            "fg": "#0f292e",
            "muted": "#4b6b70",
            "term_fg": "#e6f6f3",
            "term_muted": "#8eb2b8",
            "term_primary": "#2dd4bf",
            "term_secondary": "#7dd3fc",
            "term_divider": "#1d3d46",
            "primary": "#0f766e",
            "secondary": "#0284c7",
            "tertiary": "#115e59",
            "pill_bg": "#d8f3ee",
            "lang_colors": ["#0f766e", "#0284c7", "#14b8a6", "#64748b"],
            "grid": ["#e6f2f0", "#99f6e4", "#2dd4bf", "#0d9488", "#0f766e"],
            "snake_body": "#14b8a6",
            "snake_head": "#0284c7",
        },
    },
    "zilan": {
        "id": "zilan",
        "badge_hex": "7E22CE",
        "swatches": ["#3b0764", "#7e22ce", "#db2777", "#d97706"],
        "palette": {
            "term_bg": "#150f26",
            "term_header": "#201738",
            "card_bg": "#fcf8ff",
            "tile_bg": "#ffffff",
            "border": "#7c45b8",
            "card_border": "#d6b4fc",
            "divider": "#e8d5fc",
            "fg": "#24113b",
            "muted": "#665080",
            "term_fg": "#f3ebff",
            "term_muted": "#a99ac7",
            "term_primary": "#c084fc",
            "term_secondary": "#f472b6",
            "term_divider": "#312352",
            "primary": "#7e22ce",
            "secondary": "#db2777",
            "tertiary": "#b45309",
            "pill_bg": "#efe2ff",
            "lang_colors": ["#7e22ce", "#db2777", "#d97706", "#64748b"],
            "grid": ["#f1e8fa", "#e9d5ff", "#c084fc", "#9333ea", "#db2777"],
            "snake_body": "#a855f7",
            "snake_head": "#d97706",
        },
    },
}

LINKEDIN_LOGO = (
    "data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0id2hpdGUiPjxwYXRoIGQ9Ik0xOSAzYTIgMiAwIDAgMSAyIDJ2MTRhMiAyIDAgMCAxLTIgMkg1YTIgMiAwIDAgMS0yLTJWNWEyIDIgMCAwIDEgMi0yaDE0bS0uNSAxNS41di01LjNhMy4yNiAzLjI2IDAgMCAwLTMuMjYtMy4yNmMtLjg1IDAtMS44NC41Mi0yLjI4IDEuM3YtMS4xMWgtMi43OXY4LjM3aDIuNzl2LTQuOTNjMC0uNzcuNjItMS40IDEuMzktMS40YTEuNCAxLjQgMCAwIDEgMS40IDEuNHY0LjkzaDIuNzVNNi44OCA4LjU2YTEuNjggMS42OCAwIDAgMCAxLjY4LTEuNjhjMC0uOTMtLjc1LTEuNjktMS42OC0xLjY5YTEuNjkgMS42OSAwIDAgMC0xLjY5IDEuNjljMCAuOTMuNzYgMS42OCAxLjY5IDEuNjhtMS4zOSA5Ljk0di04LjM3SDUuNXY4LjM3aDIuNzd6Ii8%2BPC9zdmc%2B"
)
PDF_LOGO = (
    "data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0id2hpdGUiPjxwYXRoIGQ9Ik0xNCAySDZhMiAyIDAgMCAwLTIgMnYxNmEyIDIgMCAwIDAgMiAyaDEyYTIgMiAwIDAgMCAyLTJWOGwtNi02em0tMSAybDUgNWgtNVY0ek04IDEzaDh2MS41SDhWMTN6bTAgM2g4djEuNUg4VjE2em0wLTZoM3YxLjVIOFYxMHoiLz48L3N2Zz4%3D"
)

BENTO_SKILLS = [
    ("cpp", "C++"),
    ("python", "Python"),
    ("typescript", "TypeScript"),
    ("go", "Go"),
    ("pytorch", "PyTorch"),
    ("react", "React"),
    ("cloudflare", "Cloudflare"),
    ("docker", "Docker"),
]

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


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
    """Fetch live public GitHub metrics and recent contribution calendar via GraphQL."""
    fallback_grid = [
        [0, 1, 2, 1, 0, 2, 3],
        [1, 2, 3, 2, 1, 0, 1],
        [0, 1, 4, 3, 2, 1, 0],
        [2, 3, 2, 1, 0, 1, 2],
    ] * 6
    fallback = {
        "contributions": 625,
        "public_repos": 16,
        "prs": 29,
        "years": max(1, get_hkt_now().year - 2020),
        "languages": [
            ("Python", 44.8),
            ("TypeScript", 33.6),
            ("C++", 8.8),
            ("Other", 12.8),
        ],
        "weeks": fallback_grid[-22:],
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
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionLevel
              }
            }
          }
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
        cal = cc["contributionCalendar"]
        contributions = int(cal["totalContributions"])
        prs = int(cc["totalPullRequestContributions"])

        raw_weeks = cal.get("weeks", [])
        weeks: list[list[int]] = []
        for wk in raw_weeks[-22:]:
            days = [LEVEL_MAP.get(d["contributionLevel"], 0) for d in wk.get("contributionDays", [])]
            while len(days) < 7:
                days.append(0)
            weeks.append(days[:7])
        while len(weeks) < 22:
            weeks.insert(0, [0] * 7)

        return {
            "contributions": contributions,
            "public_repos": public_repos,
            "prs": prs,
            "years": years,
            "languages": langs,
            "weeks": weeks,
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


def render_bento_top_svg(
    theme: dict[str, Any],
    stats: dict[str, Any],
    now_hkt: dt.datetime,
) -> str:
    """Render Row 1: Two separate rounded Bento cards (Neofetch Terminal + Profile Card)."""
    p = theme["palette"]
    swatches = theme["swatches"]
    langs = stats["languages"]
    lang_colors = p["lang_colors"]
    rank = compute_rank(stats["contributions"])

    t_fg = p.get("term_fg", p["fg"])
    t_muted = p.get("term_muted", p["muted"])
    t_pri = p.get("term_primary", p["primary"])
    t_sec = p.get("term_secondary", p["secondary"])
    t_div = p.get("term_divider", p["divider"])

    # Language bar in right Profile card (x=628..972, width=344)
    bar_x = 628
    bar_y = 204
    bar_w = 344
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

    legend_svg = []
    for idx, (lname, pct) in enumerate(langs[:4]):
        col = idx % 2
        row = idx // 2
        lx = 628 + col * 176
        ly = 230 + row * 19
        color = lang_colors[idx % len(lang_colors)]
        legend_svg.append(
            f'<circle cx="{lx + 4}" cy="{ly - 4}" r="3.6" fill="{color}"/>'
            f'<text x="{lx + 14}" y="{ly}" class="mono muted" font-size="11.5">{html.escape(lname)}</text>'
            f'<text x="{lx + 162}" y="{ly}" text-anchor="end" class="mono fg" font-size="11.5">{pct:.1f}%</text>'
        )

    swatch_svg = []
    for idx, col_hex in enumerate(swatches):
        sx = 26 + idx * 24
        swatch_svg.append(
            f'<rect x="{sx}" y="246" width="18" height="10" rx="2.5" fill="{col_hex}" stroke="{t_div}" stroke-width="0.6"/>'
        )

    top_langs_str = " / ".join(
        {"TypeScript": "TS", "JavaScript": "JS"}.get(k, k) for k, _ in langs[:3]
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="512" viewBox="0 0 1000 320" role="img" aria-label="Xiangju Zhu Bento Terminal &amp; Profile">
  <defs>
    <clipPath id="langBarClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5"/>
    </clipPath>
    <linearGradient id="termLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t_pri}" stop-opacity="0.9"/>
      <stop offset="70%" stop-color="{t_sec}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t_sec}" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif; }}
      .fg {{ fill: {p["fg"]}; }}
      .muted {{ fill: {p["muted"]}; }}
      .pri {{ fill: {p["primary"]}; }}
      .sec {{ fill: {p["secondary"]}; }}
      .tfg {{ fill: {t_fg}; }}
      .tmuted {{ fill: {t_muted}; }}
      .tpri {{ fill: {t_pri}; }}
      .tsec {{ fill: {t_sec}; }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    </style>
  </defs>

  <!-- ==================== LEFT BENTO CARD: NEOFETCH TERMINAL (x=1..585) ==================== -->
  <rect x="1" y="1" width="584" height="318" rx="14" fill="{p["term_bg"]}" stroke="{p["border"]}" stroke-width="1.5"/>
  <path d="M15 1.75 H571 A13.25 13.25 0 0 1 584.25 15 V38 H1.75 V15 A13.25 13.25 0 0 1 15 1.75 Z" fill="{p["term_header"]}"/>
  <line x1="1" y1="38" x2="585" y2="38" stroke="{t_div}" stroke-width="1"/>

  <circle cx="23" cy="20" r="5.5" fill="#fb7185"/>
  <circle cx="41" cy="20" r="5.5" fill="#fbbf24"/>
  <circle cx="59" cy="20" r="5.5" fill="#34d399"/>
  <text x="78" y="24" class="mono tpri" font-size="12.5" font-weight="600">zxj0302@hku-cs:~</text>
  <text x="564" y="24" text-anchor="end" class="mono tsec" font-size="11" font-weight="600">AUTO-SYNC · SVG</text>

  <text x="26" y="66" class="mono" font-size="12.5">
    <tspan class="tsec" font-weight="700">&#10095;</tspan>
    <tspan class="tpri" font-weight="600"> neofetch</tspan>
    <tspan class="tmuted"> --user zxj0302</tspan>
  </text>

  <text x="26" y="91" class="sans tfg" font-size="14" font-weight="700">Xiangju Zhu</text>
  <text x="122" y="91" class="mono tmuted" font-size="12">// HKU Department of Computer Science</text>
  <rect x="26" y="100" width="536" height="1.5" fill="url(#termLine)"/>

  <text x="26" y="125" class="mono tpri" font-size="12" font-weight="600">宗门 · Advisor</text>
  <text x="136" y="125" class="mono tpri" font-size="12" font-weight="600">:</text>
  <text x="150" y="125" class="mono tfg" font-size="12">Prof. Reynold Cheng (CS, HKU)</text>

  <text x="26" y="149" class="mono tpri" font-size="12" font-weight="600">历练 · Lab</text>
  <text x="136" y="149" class="mono tpri" font-size="12" font-weight="600">:</text>
  <text x="150" y="149" class="mono tfg" font-size="12">AI Framework and Data Lab (Prof. Gao Cong)</text>

  <text x="26" y="173" class="mono tpri" font-size="12" font-weight="600">主修 · Quest</text>
  <text x="136" y="173" class="mono tpri" font-size="12" font-weight="600">:</text>
  <text x="150" y="173" class="mono tfg" font-size="12">Dense &amp; Signed Subgraphs · Echo Chambers</text>

  <text x="26" y="197" class="mono tpri" font-size="12" font-weight="600">造物 · Craft</text>
  <text x="136" y="197" class="mono tpri" font-size="12" font-weight="600">:</text>
  <text x="150" y="197" class="mono tfg" font-size="12">Agent Memory Compilers · Multi-Agent Swarm</text>

  <text x="26" y="221" class="mono tpri" font-size="12" font-weight="600">战绩 · Stats</text>
  <text x="136" y="221" class="mono tpri" font-size="12" font-weight="600">:</text>
  <text x="150" y="221" class="mono tfg" font-size="12">{stats["contributions"]:,} commits/yr · {stats["public_repos"]} repos · {stats["prs"]} PRs</text>

  {"".join(swatch_svg)}
  <text x="132" y="255" class="mono tmuted" font-size="11.5">Hong Kong SAR · UTC+8</text>

  <text x="26" y="293" class="mono" font-size="12">
    <tspan class="tsec" font-weight="700">&#10095;</tspan>
    <tspan class="tmuted"> ls ~/projects/ </tspan>
    <tspan class="tpri">agent-memory-audit/ Ludus/ dropguard/ PADS/</tspan>
  </text>
  <rect x="466" y="281" width="7.5" height="14" rx="1.5" fill="{t_pri}" class="cursor"/>

  <!-- ==================== RIGHT BENTO CARD: 修行档案 · PROFILE (x=603..999) ==================== -->
  <rect x="603" y="1" width="396" height="318" rx="14" fill="{p["card_bg"]}" stroke="{p["card_border"]}" stroke-width="1.5"/>

  <text x="628" y="34" class="sans pri" font-size="13" font-weight="700">&#10022; 修行档案 · PROFILE</text>
  <rect x="898" y="18" width="74" height="22" rx="11" fill="{p["pill_bg"]}" stroke="{p["card_border"]}" stroke-width="0.9"/>
  <text x="935" y="33" text-anchor="middle" class="mono sec" font-size="11" font-weight="700">{rank}</text>

  <!-- 2 Big Stat Boxes -->
  <rect x="628" y="54" width="166" height="66" rx="10" fill="{p["tile_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="642" y="75" class="sans muted" font-size="11.5">年度贡献 · 1Y</text>
  <text x="642" y="106" class="mono fg" font-size="23" font-weight="700">{stats["contributions"]:,}</text>

  <rect x="806" y="54" width="166" height="66" rx="10" fill="{p["tile_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="820" y="75" class="sans muted" font-size="11.5">公开项目 · Repos</text>
  <text x="820" y="106" class="mono fg" font-size="23" font-weight="700">{stats["public_repos"]}</text>

  <!-- Second Mini Stat Strip -->
  <rect x="628" y="130" width="166" height="44" rx="9" fill="{p["tile_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="642" y="157" class="sans muted" font-size="11.5">PRs (1Y)</text>
  <text x="780" y="158" text-anchor="end" class="mono fg" font-size="15" font-weight="700">{stats["prs"]}</text>

  <rect x="806" y="130" width="166" height="44" rx="9" fill="{p["tile_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="820" y="157" class="sans muted" font-size="11.5">Tenure</text>
  <text x="958" y="158" text-anchor="end" class="mono pri" font-size="15" font-weight="700">{stats["years"]}+ yrs</text>

  <!-- Language Progress Bar -->
  <text x="628" y="196" class="sans muted" font-size="11.5">主力法诀 · Languages</text>
  <text x="972" y="196" text-anchor="end" class="mono pri" font-size="11.5" font-weight="600">{html.escape(top_langs_str)}</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4.5" fill="{p["divider"]}"/>
  <g clip-path="url(#langBarClip)">
    {"".join(seg_svg)}
  </g>
  {"".join(legend_svg)}

  <!-- Bottom Divider & Clean Status Tags -->
  <line x1="628" y1="268" x2="972" y2="268" stroke="{p["divider"]}" stroke-width="1"/>
  <rect x="628" y="279" width="128" height="25" rx="7" fill="{p["tile_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="692" y="296" text-anchor="middle" class="mono fg" font-size="11">xiangjuzhu.com</text>

  <rect x="766" y="279" width="96" height="25" rx="7" fill="{p["tile_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>
  <text x="814" y="296" text-anchor="middle" class="mono fg" font-size="11">HKU · CS</text>

  <rect x="872" y="279" width="100" height="25" rx="7" fill="{p["pill_bg"]}" stroke="{p["card_border"]}" stroke-width="1"/>
  <text x="922" y="296" text-anchor="middle" class="mono pri" font-size="11" font-weight="600">✦ Active</text>
</svg>
'''


def build_snake_loop(weeks: list[list[int]], cols: int = 22, rows: int = 7) -> list[tuple[int, int]]:
    """Build a smooth closed orthogonal path visiting active contribution cells."""
    # Collect active cells prioritizing higher-level contributions, spread cleanly across columns
    active = [
        (c, r)
        for c in range(cols)
        for r in range(rows)
        if weeks[c][r] > 0
    ]

    # Pick waypoints: sweep left->right across active cells (or scenic mid-band if sparse)
    waypoints: list[tuple[int, int]] = [(0, 2)]
    if active:
        # Sort by column then alternating row direction (boustrophedon) for smooth gliding
        by_col: dict[int, list[int]] = {}
        for c, r in active:
            by_col.setdefault(c, []).append(r)
        flip = False
        for c in sorted(by_col.keys()):
            rs = sorted(by_col[c], reverse=flip)
            # Take up to 2 points per column to keep loop brisk & snappy (~75-95 steps)
            chosen = rs if len(rs) <= 2 else [rs[0], rs[-1]]
            for r in chosen:
                waypoints.append((c, r))
            flip = not flip
    else:
        waypoints.extend([(5, 2), (10, 4), (16, 1), (20, 4), (12, 5), (4, 4)])

    # Add return waypoints along bottom/top edge so the loop closes smoothly without jumping
    waypoints.append((cols - 1, 0))
    waypoints.append((0, 0))
    waypoints.append((0, 2))

    # Connect consecutive waypoints via orthogonal 1-cell steps
    path: list[tuple[int, int]] = [waypoints[0]]
    for tc, tr in waypoints[1:]:
        cc, cr = path[-1]
        while cc != tc:
            cc += 1 if tc > cc else -1
            path.append((cc, cr))
        while cr != tr:
            cr += 1 if tr > cr else -1
            path.append((cc, cr))

    # Drop duplicate closing endpoint so path[0] is adjacent to path[-1]
    if len(path) > 1 and path[-1] == path[0]:
        path.pop()
    return path


def render_bento_bottom_svg(
    theme: dict[str, Any],
    stats: dict[str, Any],
    now_hkt: dt.datetime,
) -> str:
    """Render Row 2: Two separate rounded Bento cards (Tech Stack 4x2 + Animated Contribution Snake)."""
    p = theme["palette"]
    grid_palette = p["grid"]
    weeks = stats["weeks"]
    sync_stamp = now_hkt.strftime("%Y-%m-%d %H:%M HKT")

    # Build Left Card: 4x2 Official Colored Devicon Tech Stack Tiles (card x=1..415, inner x=24..392)
    icons_dir = ROOT / "assets" / "icons"
    tiles_svg = []
    for idx, (slug, label) in enumerate(BENTO_SKILLS):
        col = idx % 4
        row = idx // 4
        tx = 24 + col * 94
        ty = 56 + row * 94
        svg_bytes = (icons_dir / f"{slug}.svg").read_bytes()
        b64_uri = "data:image/svg+xml;base64," + base64.b64encode(svg_bytes).decode("ascii")
        tiles_svg.append(
            f'<rect x="{tx}" y="{ty}" width="84" height="84" rx="11" fill="{p["tile_bg"]}" stroke="{p["divider"]}" stroke-width="1"/>'
            f'<image href="{b64_uri}" x="{tx + 23}" y="{ty + 13}" width="38" height="38"/>'
            f'<text x="{tx + 42}" y="{ty + 71}" text-anchor="middle" class="sans muted" font-size="11">{html.escape(label)}</text>'
        )

    # Build Right Card: Real 22x7 Contribution Grid + Live CSS-Animated Crawling & Eating Snake
    gx0 = 462.0
    gy0 = 56.0
    pitch_x = 23.4
    pitch_y = 22.5
    cell = 16.5

    path = build_snake_loop(weeks, 22, 7)
    n_steps = max(1, len(path))
    duration_s = max(12.0, round(n_steps * 0.16, 1))

    # First step at which the snake head eats each visited cell
    eaten_at: dict[tuple[int, int], int] = {}
    for step_idx, coord in enumerate(path):
        if coord not in eaten_at:
            eaten_at[coord] = step_idx

    # Cell rects + CSS eat animations for active cells on the snake path
    eat_css_rules: list[str] = []
    cells_svg: list[str] = []
    for c in range(22):
        for r in range(7):
            x = gx0 + c * pitch_x
            y = gy0 + r * pitch_y
            lvl = weeks[c][r] if c < len(weeks) and r < len(weeks[c]) else 0
            fill = grid_palette[lvl]
            cls = ""
            if lvl > 0 and (c, r) in eaten_at:
                step = eaten_at[(c, r)]
                t_hit = (step / n_steps) * 100.0
                t_before = max(0.0, t_hit - 0.6)
                t_after = min(97.5, t_hit + 0.6)
                cname = f"ce_{c}_{r}"
                cls = f' class="{cname}"'
                eat_css_rules.append(
                    f".{cname}{{animation:k_{cname} {duration_s}s linear infinite;}}"
                    f"@keyframes k_{cname}{{"
                    f"0%,{t_before:.2f}%{{fill:{fill};}}"
                    f"{t_after:.2f}%,97.8%{{fill:{grid_palette[0]};}}"
                    f"100%{{fill:{fill};}}}}"
                )
            cells_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="4.5" fill="{fill}"{cls}/>'
            )

    # Build 7-segment gliding snake (s0 = head with eyes, s1..s6 = tapering glowing tail)
    snake_len = 7
    snake_css_rules: list[str] = []
    snake_svg: list[str] = []

    # Shared path keyframes using CSS animation-delay per segment so CSS stays super compact!
    kf_frames = []
    for i, (c, r) in enumerate(path):
        pct = (i / n_steps) * 100.0
        tx = gx0 + c * pitch_x
        ty = gy0 + r * pitch_y
        kf_frames.append(f"{pct:.2f}%{{transform:translate({tx:.1f}px,{ty:.1f}px)}}")
    c0, r0 = path[0]
    kf_frames.append(f"100%{{transform:translate({gx0 + c0 * pitch_x:.1f}px,{gy0 + r0 * pitch_y:.1f}px)}}")
    snake_css_rules.append(f"@keyframes snakeMove{{{''.join(kf_frames)}}}")

    step_time = duration_s / n_steps
    # Draw tail first so head always renders on top
    for seg in range(snake_len - 1, -1, -1):
        delay = -(duration_s - seg * step_time)
        init_c, init_r = path[(-seg) % n_steps]
        init_x = gx0 + init_c * pitch_x
        init_y = gy0 + init_r * pitch_y
        snake_css_rules.append(
            f".s{seg}{{animation:snakeMove {duration_s}s linear {delay:.3f}s infinite;}}"
        )
        if seg == 0:
            snake_svg.append(
                f'<g class="s0" transform="translate({init_x:.1f},{init_y:.1f})">'
                f'<rect x="0" y="0" width="{cell}" height="{cell}" rx="5" fill="{p["snake_head"]}"/>'
                f'<circle cx="11.5" cy="5.5" r="1.8" fill="#ffffff"/>'
                f'<circle cx="11.5" cy="11.0" r="1.8" fill="#ffffff"/>'
                f'</g>'
            )
        else:
            inset = min(2.4, seg * 0.36)
            size = cell - inset * 2
            opacity = max(0.38, 0.96 - seg * 0.09)
            fill = p["snake_body"] if seg <= 3 else grid_palette[4]
            snake_svg.append(
                f'<g class="s{seg}" transform="translate({init_x:.1f},{init_y:.1f})">'
                f'<rect x="{inset:.2f}" y="{inset:.2f}" width="{size:.2f}" height="{size:.2f}" rx="4.2" fill="{fill}" opacity="{opacity:.2f}"/>'
                f'</g>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="416" viewBox="0 0 1000 260" role="img" aria-label="Xiangju Zhu Tech Stack &amp; Animated Contribution Snake Bento">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif; }}
      .fg {{ fill: {p["fg"]}; }}
      .muted {{ fill: {p["muted"]}; }}
      .pri {{ fill: {p["primary"]}; }}
      .sec {{ fill: {p["secondary"]}; }}
      {"".join(eat_css_rules)}
      {"".join(snake_css_rules)}
    </style>
  </defs>

  <!-- ==================== LEFT BENTO CARD: 法器阁 · TECH STACK (x=1..415) ==================== -->
  <rect x="1" y="1" width="414" height="258" rx="14" fill="{p["card_bg"]}" stroke="{p["card_border"]}" stroke-width="1.5"/>
  <text x="24" y="34" class="sans pri" font-size="13" font-weight="700">&#9876; 法器阁 · TECH STACK</text>
  {"".join(tiles_svg)}

  <!-- ==================== RIGHT BENTO CARD: 灵蛇逐星 · CONTRIBUTION SNAKE (x=433..999) ==================== -->
  <rect x="433" y="1" width="566" height="258" rx="14" fill="{p["card_bg"]}" stroke="{p["card_border"]}" stroke-width="1.5"/>
  <text x="462" y="34" class="sans sec" font-size="13" font-weight="700">&#10022; 灵蛇逐星 · CONTRIBUTION SNAKE</text>
  <text x="974" y="34" text-anchor="end" class="mono muted" font-size="11">Live · Last 22 Weeks</text>

  {"".join(cells_svg)}
  {"".join(snake_svg)}

  <!-- Minimal Intensity Legend (Less -> More) -->
  <text x="462" y="238" class="mono muted" font-size="11">Less</text>
  <rect x="496" y="228" width="11" height="11" rx="2.5" fill="{grid_palette[0]}"/>
  <rect x="511" y="228" width="11" height="11" rx="2.5" fill="{grid_palette[1]}"/>
  <rect x="526" y="228" width="11" height="11" rx="2.5" fill="{grid_palette[2]}"/>
  <rect x="541" y="228" width="11" height="11" rx="2.5" fill="{grid_palette[3]}"/>
  <rect x="556" y="228" width="11" height="11" rx="2.5" fill="{grid_palette[4]}"/>
  <text x="574" y="238" class="mono muted" font-size="11">More</text>
  <text x="974" y="238" text-anchor="end" class="mono pri" font-size="11">Synced {sync_stamp}</text>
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


def render_readme(dark_theme: dict[str, Any], light_theme: dict[str, Any], cache_ver: str) -> str:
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

    return f'''<div align="center">

<!-- Adaptive Guofeng Hero Banner: Dark -> Midnight | Light -> Daylight / Twilight -->
<a href="https://xiangjuzhu.com/cv">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/banners/banner-{d_id}.jpg?v={cache_ver}" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/banners/banner-{l_id}.jpg?v={cache_ver}" />
    <img src="./assets/banners/banner-{d_id}.jpg?v={cache_ver}" alt="Xiangju Zhu — Guofeng Profile Banner" width="100%" />
  </picture>
</a>

<br/>

<!-- Bento Row 1: Neofetch Terminal + 修行档案 Profile -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/bento-top-dark.svg?v={cache_ver}" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/bento-top-light.svg?v={cache_ver}" />
  <img alt="Neofetch Terminal &amp; Profile Bento" src="./assets/bento-top-dark.svg?v={cache_ver}" width="100%" />
</picture>

<br/>

<!-- Bento Row 2: 法器阁 Tech Stack + 灵蛇逐星 Contribution Snake -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/bento-bottom-dark.svg?v={cache_ver}" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/bento-bottom-light.svg?v={cache_ver}" />
  <img alt="Tech Stack &amp; Contribution Snake Bento" src="./assets/bento-bottom-dark.svg?v={cache_ver}" width="100%" />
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

</div>

<details>
<summary><sub>✦ Preview all three adaptive banner editions (Dark · Daylight · Twilight)</sub></summary>

<br/>

| Mode | Schedule (HKT) | Preview |
| :--- | :--- | :---: |
| **Dark Mode** | Always active in GitHub Dark | <img src="./assets/banners/banner-xuanye.jpg?v={cache_ver}" width="240" alt="Dark Edition" /> |
| **Light · Daylight** | `06:00 – 18:00` | <img src="./assets/banners/banner-qionghua.jpg?v={cache_ver}" width="240" alt="Daylight Edition" /> |
| **Light · Twilight** | `18:00 – 06:00` | <img src="./assets/banners/banner-zilan.jpg?v={cache_ver}" width="240" alt="Twilight Edition" /> |

</details>
'''


def main() -> None:
    now_hkt = get_hkt_now()
    dark_theme = THEMES["xuanye"]
    light_theme = pick_light_theme(now_hkt)
    stats = fetch_github_stats(USERNAME, GITHUB_TOKEN)
    cache_ver = now_hkt.strftime("%Y%m%d%H%M")

    assets_dir = ROOT / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    (assets_dir / "bento-top-dark.svg").write_text(
        render_bento_top_svg(dark_theme, stats, now_hkt), encoding="utf-8"
    )
    (assets_dir / "bento-top-light.svg").write_text(
        render_bento_top_svg(light_theme, stats, now_hkt), encoding="utf-8"
    )
    (assets_dir / "bento-bottom-dark.svg").write_text(
        render_bento_bottom_svg(dark_theme, stats, now_hkt), encoding="utf-8"
    )
    (assets_dir / "bento-bottom-light.svg").write_text(
        render_bento_bottom_svg(light_theme, stats, now_hkt), encoding="utf-8"
    )
    (ROOT / "README.md").write_text(render_readme(dark_theme, light_theme, cache_ver), encoding="utf-8")

    print(
        f"Updated 4-card Bento profile for {USERNAME}: dark={dark_theme['id']}, light={light_theme['id']} "
        f"({now_hkt.strftime('%Y-%m-%d %H:%M HKT')}), "
        f"contributions={stats['contributions']}, repos={stats['public_repos']}"
    )


if __name__ == "__main__":
    main()
