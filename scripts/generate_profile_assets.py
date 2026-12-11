#!/usr/bin/env python3
"""Generate the 16-asset Midnight Aurora & Frosted Bento SVG suite for beenishkashifpk-cloud."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

USERNAME = "beenishkashifpk-cloud"
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

LANGUAGE_COLORS = {
    "TypeScript": "#3178C6",
    "Python": "#3572A5",
    "JavaScript": "#F1E05A",
    "CSS": "#8B5CF6",
    "HTML": "#E34C26",
    "Java": "#B07219",
    "C++": "#F34B7D",
    "C": "#64748B",
    "PHP": "#4F5D95",
}
FALLBACK_COLORS = ["#14B8A6", "#F97316", "#EC4899", "#38BDF8"]
NOISE_LANGUAGES = {"Mako", "Batchfile", "Dockerfile", "Makefile", "Procfile"}

FALLBACK_TELEMETRY = {
    "public_repos": 15,
    "deployed_apps": 12,
    "tests_count": "133+",
    "languages": {
        "TypeScript": 595000,
        "Python": 342000,
        "JavaScript": 191000,
        "CSS": 154000,
        "HTML": 130000,
    },
    "source": "baseline",
}

THEMES = {
    "dark": {
        "canvas_a": "#070B16",
        "canvas_b": "#0E162B",
        "canvas_c": "#14112C",
        "surface": "#0E1629",
        "surface_elevated": "#131E38",
        "code_bg": "#080D1B",
        "code_bar": "#0D1528",
        "border": "#263454",
        "border_soft": "#1D2946",
        "border_accent": "#4C3B8A",
        "divider": "#1E2B48",
        "grid": "#1B2640",
        "grid_opacity": "0.35",
        "glow_violet_op": "0.24",
        "glow_cyan_op": "0.17",
        "glow_rose_op": "0.12",
        "text_primary": "#F8FAFC",
        "text_secondary": "#CBD5E1",
        "text_muted": "#94A3B8",
        "pill_bg": "#15203B",
        "pill_border": "#2B3D66",
        "violet": "#A78BFA",
        "violet_soft": "#221B42",
        "cyan": "#38BDF8",
        "cyan_soft": "#122B40",
        "teal": "#2DD4BF",
        "teal_soft": "#102E34",
        "emerald": "#34D399",
        "emerald_soft": "#0F2E2A",
        "amber": "#FBBF24",
        "amber_soft": "#2F2312",
        "indigo": "#818CF8",
        "indigo_soft": "#1B2145",
        "track_bg": "#1B2640",
    },
    "light": {
        "canvas_a": "#FFFFFF",
        "canvas_b": "#F5F7FF",
        "canvas_c": "#F3EFFF",
        "surface": "#FFFFFF",
        "surface_elevated": "#F8FAFC",
        "code_bg": "#0B1120",
        "code_bar": "#111A2E",
        "border": "#CBD5E1",
        "border_soft": "#E2E8F0",
        "border_accent": "#C4B5FD",
        "divider": "#E2E8F0",
        "grid": "#CBD5E1",
        "grid_opacity": "0.45",
        "glow_violet_op": "0.14",
        "glow_cyan_op": "0.11",
        "glow_rose_op": "0.08",
        "text_primary": "#0F172A",
        "text_secondary": "#334155",
        "text_muted": "#64748B",
        "pill_bg": "#F1F5F9",
        "pill_border": "#CBD5E1",
        "violet": "#6D28D9",
        "violet_soft": "#EDE9FE",
        "cyan": "#0284C7",
        "cyan_soft": "#E0F2FE",
        "teal": "#0D9488",
        "teal_soft": "#CCFBF1",
        "emerald": "#059669",
        "emerald_soft": "#D1FAE5",
        "amber": "#D97706",
        "amber_soft": "#FEF3C7",
        "indigo": "#4F46E5",
        "indigo_soft": "#E0E7FF",
        "track_bg": "#E2E8F0",
    },
}


def github_get_json(url: str, token: str | None) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_telemetry() -> dict:
    token = os.environ.get("GITHUB_TOKEN", "").strip() or None
    try:
        user_data = github_get_json(f"https://api.github.com/users/{USERNAME}", token)
        repos_data = github_get_json(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner",
            token,
        )
        if not isinstance(user_data, dict) or not isinstance(repos_data, list):
            return dict(FALLBACK_TELEMETRY)

        lang_totals: dict[str, int] = {}
        live_homepages = 0
        for repo in repos_data:
            if not isinstance(repo, dict) or repo.get("fork"):
                continue
            homepage = (repo.get("homepage") or "").strip()
            if homepage.startswith("http"):
                live_homepages += 1
            repo_name = repo.get("name")
            if not repo_name:
                continue
            langs = github_get_json(
                f"https://api.github.com/repos/{USERNAME}/{repo_name}/languages",
                token,
            )
            if isinstance(langs, dict):
                for lang, byte_count in langs.items():
                    if isinstance(byte_count, int) and byte_count > 0:
                        lang_totals[lang] = lang_totals.get(lang, 0) + byte_count

        if not lang_totals:
            return dict(FALLBACK_TELEMETRY)

        public_repos = int(user_data.get("public_repos") or len(repos_data))
        return {
            "public_repos": public_repos,
            "deployed_apps": max(live_homepages, 4),
            "tests_count": "133+",
            "languages": lang_totals,
            "source": "github-api",
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return dict(FALLBACK_TELEMETRY)


def render_pill_rows(
    items: list[str],
    start_x: int,
    start_y: int,
    max_width: int,
    fill: str,
    stroke: str,
    text_color: str,
    font_size: float = 11.0,
    height: int = 23,
    gap_x: int = 7,
    row_gap: int = 29,
) -> str:
    """Lay out pill badges dynamically without overflowing or overlapping."""
    out: list[str] = []
    cx = start_x
    cy = start_y
    for label in items:
        w = max(46, int(len(label) * (font_size * 0.59) + 20))
        if cx > start_x and (cx + w) > (start_x + max_width):
            cx = start_x
            cy += row_gap
        rx = height / 2.0
        tx = cx + w / 2.0
        ty = cy + (height * 0.67)
        out.append(
            f'<rect x="{cx}" y="{cy}" width="{w}" height="{height}" rx="{rx:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="0.9" />'
            f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle" fill="{text_color}" '
            f'font-family="{FONT_SANS}" font-size="{font_size}" font-weight="600">{escape(label)}</text>'
        )
        cx += w + gap_x
    return "\n    ".join(out)


def render_hero_studio(theme_name: str, t: dict[str, str], telemetry: dict) -> str:
    public_repos = telemetry.get("public_repos", 15)
    deployed_apps = telemetry.get("deployed_apps", 12)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 320" width="960" height="320" role="img" aria-label="Beenish Kashif - Full-Stack Software Developer Studio">
  <defs>
    <linearGradient id="hs-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['canvas_a']}" />
      <stop offset="55%" stop-color="{t['canvas_b']}" />
      <stop offset="100%" stop-color="{t['canvas_c']}" />
    </linearGradient>
    <linearGradient id="hs-crest-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7C3AED" />
      <stop offset="55%" stop-color="#4F46E5" />
      <stop offset="100%" stop-color="#0EA5E9" />
    </linearGradient>
    <linearGradient id="hs-specular-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="0" />
      <stop offset="50%" stop-color="{t['violet']}" stop-opacity="0.7" />
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0" />
    </linearGradient>
    <radialGradient id="hs-glow-v-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="{t['glow_violet_op']}" />
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="hs-glow-c-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#0EA5E9" stop-opacity="{t['glow_cyan_op']}" />
      <stop offset="100%" stop-color="#0EA5E9" stop-opacity="0" />
    </radialGradient>
    <pattern id="hs-grid-{theme_name}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid']}" stroke-width="0.6" opacity="{t['grid_opacity']}" />
    </pattern>
    <clipPath id="hs-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="959" height="319" rx="18" />
    </clipPath>
    <clipPath id="hs-code-clip-{theme_name}">
      <rect x="546" y="26" width="380" height="268" rx="14" />
    </clipPath>
  </defs>
  <style>
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .hs-pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
    .hs-cursor {{ animation: blink 1.1s step-end infinite; }}
  </style>

  <g clip-path="url(#hs-clip-{theme_name})">
    <rect x="0" y="0" width="960" height="320" fill="url(#hs-bg-{theme_name})" />
    <rect x="0" y="0" width="960" height="320" fill="url(#hs-grid-{theme_name})" />
    <circle cx="800" cy="40" r="270" fill="url(#hs-glow-v-{theme_name})" />
    <circle cx="140" cy="295" r="240" fill="url(#hs-glow-c-{theme_name})" />

    <!-- Left Column: Identity & Manifesto -->
    <rect x="36" y="26" width="328" height="28" rx="14" fill="{t['emerald_soft']}" stroke="{t['emerald']}" stroke-width="0.8" />
    <circle class="hs-pulse" cx="53" cy="40" r="4" fill="{t['emerald']}" />
    <text x="65" y="44" fill="{t['emerald']}" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" letter-spacing="0.8">AVAILABLE FOR INTERNSHIPS &amp; COLLABORATION</text>

    <rect x="36" y="72" width="58" height="58" rx="15" fill="url(#hs-crest-{theme_name})" />
    <text x="65" y="110" text-anchor="middle" fill="#FFFFFF" font-family="{FONT_SANS}" font-size="24" font-weight="800" letter-spacing="0.8">BK</text>

    <text x="110" y="96" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="31" font-weight="800" letter-spacing="1">BEENISH KASHIF</text>
    <text x="110" y="122" fill="{t['violet']}" font-family="{FONT_SANS}" font-size="15" font-weight="600">Full-Stack Software Developer · CS Student</text>

    <text x="36" y="156" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="13.5" font-weight="400">Designing calm, accessible React &amp; TypeScript interfaces backed by</text>
    <text x="36" y="177" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="13.5" font-weight="400">security-hardened Python, FastAPI, and PostgreSQL architectures.</text>

    <!-- 3 Glass Stat Chips -->
    <rect x="36" y="200" width="152" height="54" rx="12" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
    <text x="50" y="225" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="20" font-weight="800">{public_repos}</text>
    <text x="50" y="244" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">Public Repositories</text>

    <rect x="198" y="200" width="152" height="54" rx="12" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
    <text x="212" y="225" fill="{t['violet']}" font-family="{FONT_SANS}" font-size="20" font-weight="800">133+</text>
    <text x="212" y="244" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">Automated CI Tests</text>

    <rect x="360" y="200" width="162" height="54" rx="12" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
    <text x="374" y="225" fill="{t['emerald']}" font-family="{FONT_SANS}" font-size="20" font-weight="800">{deployed_apps} Live</text>
    <text x="374" y="244" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="11" font-weight="500">Cloud Deployments</text>

    <text x="36" y="284" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="0.4">REACT 19 · TYPESCRIPT · FASTAPI · NEON POSTGRESQL · VERCEL</text>

    <!-- Right Column: Frosted Code Editor Window -->
    <g clip-path="url(#hs-code-clip-{theme_name})">
      <rect x="546" y="26" width="380" height="268" fill="{t['code_bg']}" />
      <rect x="546" y="26" width="380" height="34" fill="{t['code_bar']}" />
      <line x1="546" y1="60" x2="926" y2="60" stroke="#1E293B" stroke-width="1" />
      <circle cx="566" cy="43" r="5" fill="#F43F5E" />
      <circle cx="582" cy="43" r="5" fill="#F59E0B" />
      <circle cx="598" cy="43" r="5" fill="#10B981" />
      <text x="742" y="47" text-anchor="middle" fill="#94A3B8" font-family="{FONT_MONO}" font-size="11" font-weight="600">beenish.config.ts</text>

      <!-- Code Lines -->
      <text x="560" y="84" fill="#475569" font-family="{FONT_MONO}" font-size="11.5">01</text>
      <text x="586" y="84" font-family="{FONT_MONO}" font-size="11.5"><tspan fill="#C084FC">const</tspan><tspan fill="#E2E8F0"> engineer = {{</tspan></text>

      <text x="560" y="105" fill="#475569" font-family="{FONT_MONO}" font-size="11.5">02</text>
      <text x="586" y="105" font-family="{FONT_MONO}" font-size="11.5"><tspan fill="#38BDF8">  role</tspan><tspan fill="#94A3B8">: </tspan><tspan fill="#34D399">"Full-Stack Developer"</tspan><tspan fill="#94A3B8">,</tspan></text>

      <text x="560" y="126" fill="#475569" font-family="{FONT_MONO}" font-size="11.5">03</text>
      <text x="586" y="126" font-family="{FONT_MONO}" font-size="11.5"><tspan fill="#38BDF8">  ui</tspan><tspan fill="#94A3B8">: [</tspan><tspan fill="#FBBF24">"React 19"</tspan><tspan fill="#94A3B8">, </tspan><tspan fill="#FBBF24">"TypeScript"</tspan><tspan fill="#94A3B8">, </tspan><tspan fill="#FBBF24">"Next.js"</tspan><tspan fill="#94A3B8">],</tspan></text>

      <text x="560" y="147" fill="#475569" font-family="{FONT_MONO}" font-size="11.5">04</text>
      <text x="586" y="147" font-family="{FONT_MONO}" font-size="11.5"><tspan fill="#38BDF8">  api</tspan><tspan fill="#94A3B8">: [</tspan><tspan fill="#FBBF24">"Python 3.13"</tspan><tspan fill="#94A3B8">, </tspan><tspan fill="#FBBF24">"FastAPI"</tspan><tspan fill="#94A3B8">],</tspan></text>

      <text x="560" y="168" fill="#475569" font-family="{FONT_MONO}" font-size="11.5">05</text>
      <text x="586" y="168" font-family="{FONT_MONO}" font-size="11.5"><tspan fill="#38BDF8">  data</tspan><tspan fill="#94A3B8">: [</tspan><tspan fill="#FBBF24">"PostgreSQL"</tspan><tspan fill="#94A3B8">, </tspan><tspan fill="#FBBF24">"SQLAlchemy"</tspan><tspan fill="#94A3B8">],</tspan></text>

      <text x="560" y="189" fill="#475569" font-family="{FONT_MONO}" font-size="11.5">06</text>
      <text x="586" y="189" font-family="{FONT_MONO}" font-size="11.5"><tspan fill="#38BDF8">  sec</tspan><tspan fill="#94A3B8">: [</tspan><tspan fill="#34D399">"HttpOnly+CSRF"</tspan><tspan fill="#94A3B8">, </tspan><tspan fill="#34D399">"CSP"</tspan><tspan fill="#94A3B8">],</tspan></text>

      <text x="560" y="210" fill="#475569" font-family="{FONT_MONO}" font-size="11.5">07</text>
      <text x="586" y="210" font-family="{FONT_MONO}" font-size="11.5"><tspan fill="#38BDF8">  ship</tspan><tspan fill="#94A3B8">: </tspan><tspan fill="#34D399">"133/133 Tests Passing"</tspan></text>

      <text x="560" y="231" fill="#475569" font-family="{FONT_MONO}" font-size="11.5">08</text>
      <text x="586" y="231" fill="#E2E8F0" font-family="{FONT_MONO}" font-size="11.5">}};</text>
      <rect class="hs-cursor" x="610" y="219" width="7" height="14" rx="1.5" fill="#A78BFA" />

      <!-- Code Window Bottom Bar -->
      <rect x="546" y="256" width="380" height="38" fill="{t['code_bar']}" />
      <line x1="546" y1="256" x2="926" y2="256" stroke="#1E293B" stroke-width="1" />
      <circle class="hs-pulse" cx="566" cy="275" r="4" fill="#34D399" />
      <text x="578" y="279" fill="#34D399" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">PRODUCTION READY · 3 FLAGSHIP WEB APPS</text>
    </g>
    <rect x="546" y="26" width="380" height="268" rx="14" fill="none" stroke="#2D3D63" stroke-width="1.2" />
  </g>

  <rect x="80" y="0.5" width="800" height="1.5" fill="url(#hs-specular-{theme_name})" />
  <rect x="0.5" y="0.5" width="959" height="319" rx="18" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def render_tech_bento(theme_name: str, t: dict[str, str]) -> str:
    cards = [
        {
            "x": 28,
            "y": 50,
            "accent": t["cyan"],
            "soft": t["cyan_soft"],
            "title": "Frontend &amp; Interactive UI",
            "icon_path": "M8 10l-4 4 4 4M20 10l4 4-4 4M16 8l-4 12",
            "pills": ["React 19", "TypeScript", "Next.js", "Tailwind CSS", "Vite", "TanStack Query", "Recharts", "Leaflet", "Zod"],
        },
        {
            "x": 488,
            "y": 50,
            "accent": t["emerald"],
            "soft": t["emerald_soft"],
            "title": "Backend APIs &amp; Cloud Data",
            "icon_path": "M6 9c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zm0 5c0 1.7 3.6 3 8 3s8-1.3 8-3m-16-5v10c0 1.7 3.6 3 8 3s8-1.3 8-3V9",
            "pills": ["Python 3.13", "FastAPI", "PostgreSQL", "Neon Serverless", "SQLAlchemy", "Alembic", "Pydantic", "MySQL", "PHP"],
        },
        {
            "x": 28,
            "y": 182,
            "accent": t["violet"],
            "soft": t["violet_soft"],
            "title": "Security, Testing &amp; DevOps",
            "icon_path": "M14 5l7 3v5c0 4.5-3 8.2-7 9.5-4-1.3-7-5-7-9.5V8l7-3zm-2.5 9l1.8 1.8L17 12",
            "pills": ["HttpOnly + CSRF", "CSP Headers", "HMAC Rate Limit", "Pytest", "Vitest", "Ruff", "GitHub Actions", "Docker", "Vercel"],
        },
        {
            "x": 488,
            "y": 182,
            "accent": t["amber"],
            "soft": t["amber_soft"],
            "title": "CS Foundations &amp; Languages",
            "icon_path": "M7 7h14v10H7zM11 21h6M14 17v4",
            "pills": ["Data Structures", "Algorithms", "OOP", "System Design", "C", "C++", "Java", "JavaScript ES6+"],
        },
    ]

    cards_svg: list[str] = []
    for c in cards:
        cx, cy = c["x"], c["y"]
        pills_markup = render_pill_rows(
            c["pills"],
            start_x=cx + 18,
            start_y=cy + 56,
            max_width=408,
            fill=t["pill_bg"],
            stroke=t["pill_border"],
            text_color=t["text_secondary"],
            font_size=10.8,
            height=22,
            gap_x=6,
            row_gap=28,
        )
        cards_svg.append(
            f'<rect x="{cx}" y="{cy}" width="444" height="122" rx="14" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1.1" />\n'
            f'    <rect x="{cx + 18}" y="{cy}" width="64" height="3" rx="1.5" fill="{c["accent"]}" />\n'
            f'    <rect x="{cx + 18}" y="{cy + 14}" width="28" height="28" rx="8" fill="{c["soft"]}" />\n'
            f'    <g transform="translate({cx + 18}, {cy + 14})">'
            f'<path d="{c["icon_path"]}" fill="none" stroke="{c["accent"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />'
            f'</g>\n'
            f'    <text x="{cx + 55}" y="{cy + 33}" fill="{t["text_primary"]}" font-family="{FONT_SANS}" font-size="14" font-weight="700">{c["title"]}</text>\n'
            f'    {pills_markup}'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 322" width="960" height="322" role="img" aria-label="Technical Arsenal and Engineering Stack Bento">
  <defs>
    <linearGradient id="tb-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['canvas_a']}" />
      <stop offset="100%" stop-color="{t['canvas_b']}" />
    </linearGradient>
    <clipPath id="tb-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="959" height="321" rx="18" />
    </clipPath>
  </defs>

  <g clip-path="url(#tb-clip-{theme_name})">
    <rect x="0" y="0" width="960" height="322" fill="url(#tb-bg-{theme_name})" />
    <text x="28" y="33" fill="{t['violet']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">01 // ENGINEERING ARSENAL &amp; TECHNICAL STACK</text>
    <text x="932" y="33" text-anchor="end" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="11">4 CORE DOMAINS · FULL-STACK</text>

    {"".join(cards_svg)}
  </g>

  <rect x="0.5" y="0.5" width="959" height="321" rx="18" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def render_flagship_quietspace(theme_name: str, t: dict[str, str]) -> str:
    proof_pills = render_pill_rows(
        [
            "Zero-Drift Server Timer",
            "HttpOnly + CSRF + Origin Guard",
            "HMAC-SHA256 Rate Limit",
            "Enforced CSP Header",
            "Explore Live App ↗",
        ],
        start_x=32,
        start_y=260,
        max_width=896,
        fill=t["pill_bg"],
        stroke=t["pill_border"],
        text_color=t["text_secondary"],
        font_size=11.0,
        height=24,
        gap_x=8,
        row_gap=30,
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 340" width="960" height="340" role="img" aria-label="Flagship Case Study: QuietSpace Smart Workspace and Focus Platform">
  <defs>
    <linearGradient id="fq-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['canvas_a']}" />
      <stop offset="50%" stop-color="{t['canvas_b']}" />
      <stop offset="100%" stop-color="{t['canvas_c']}" />
    </linearGradient>
    <radialGradient id="fq-glow-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="{t['glow_violet_op']}" />
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0" />
    </radialGradient>
    <clipPath id="fq-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="959" height="339" rx="18" />
    </clipPath>
  </defs>
  <style>
    @keyframes streamFlow {{
      from {{ stroke-dashoffset: 22; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    .fq-stream {{ animation: streamFlow 1.2s linear infinite; }}
    .fq-pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#fq-clip-{theme_name})">
    <rect x="0" y="0" width="960" height="340" fill="url(#fq-bg-{theme_name})" />
    <circle cx="820" cy="70" r="260" fill="url(#fq-glow-{theme_name})" />
    <rect x="32" y="0" width="110" height="3.5" rx="1.75" fill="{t['violet']}" />

    <!-- Header -->
    <text x="32" y="32" fill="{t['violet']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">02 // FLAGSHIP PRODUCTION CASE STUDY</text>
    <rect x="652" y="14" width="276" height="26" rx="13" fill="{t['emerald_soft']}" stroke="{t['emerald']}" stroke-width="0.8" />
    <circle class="fq-pulse" cx="669" cy="27" r="4" fill="{t['emerald']}" />
    <text x="681" y="31" fill="{t['emerald']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700">LIVE · quietspace-jet.vercel.app</text>

    <text x="32" y="64" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="22" font-weight="800">QuietSpace — Calm Workspace &amp; Zero-Drift Focus Platform</text>
    <text x="32" y="88" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="13">Structured task horizons, PostgreSQL-anchored Pomodoro sessions, distraction tracking, recurring goals &amp; IANA analytics.</text>

    <!-- Tier 1: Frontend -->
    <rect x="32" y="110" width="256" height="124" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2" />
    <rect x="48" y="110" width="54" height="3" rx="1.5" fill="{t['cyan']}" />
    <text x="48" y="136" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="14" font-weight="700">Frontend SPA · Vercel</text>
    <text x="48" y="160" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">React 19 · TypeScript · Vite</text>
    <text x="48" y="180" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">Tailwind CSS · TanStack Query</text>
    <rect x="48" y="196" width="212" height="24" rx="6" fill="{t['cyan_soft']}" />
    <text x="58" y="212" fill="{t['cyan']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">Enforced CSP · 66 Vitest Tests</text>

    <!-- Animated Stream 1 -->
    <text x="320" y="156" text-anchor="middle" fill="{t['text_secondary']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">/api/* Proxy</text>
    <line class="fq-stream" x1="292" y1="172" x2="342" y2="172" stroke="{t['violet']}" stroke-width="2.2" stroke-dasharray="6 5" />
    <polygon points="348,172 339,167 339,177" fill="{t['violet']}" />
    <text x="320" y="191" text-anchor="middle" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="10">HttpOnly + CSRF</text>

    <!-- Tier 2: Backend -->
    <rect x="352" y="110" width="256" height="124" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2" />
    <rect x="368" y="110" width="54" height="3" rx="1.5" fill="{t['violet']}" />
    <text x="368" y="136" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="14" font-weight="700">Serverless API · Python 3.13</text>
    <text x="368" y="160" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">FastAPI · SQLAlchemy · Pydantic</text>
    <text x="368" y="180" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">HMAC-SHA256 Atomic Rate Limit</text>
    <rect x="368" y="196" width="224" height="24" rx="6" fill="{t['violet_soft']}" />
    <text x="378" y="212" fill="{t['violet']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">Zero-Drift · 67 Pytest Tests</text>

    <!-- Animated Stream 2 -->
    <text x="640" y="156" text-anchor="middle" fill="{t['text_secondary']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">TLS SQL</text>
    <line class="fq-stream" x1="612" y1="172" x2="662" y2="172" stroke="{t['emerald']}" stroke-width="2.2" stroke-dasharray="6 5" />
    <polygon points="668,172 659,167 659,177" fill="{t['emerald']}" />
    <text x="640" y="191" text-anchor="middle" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="10">Alembic Guard</text>

    <!-- Tier 3: Database -->
    <rect x="672" y="110" width="256" height="124" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.2" />
    <rect x="688" y="110" width="54" height="3" rx="1.5" fill="{t['emerald']}" />
    <text x="688" y="136" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="14" font-weight="700">Neon PostgreSQL 16</text>
    <text x="688" y="160" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">Users · Sessions · Tasks · Goals</text>
    <text x="688" y="180" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">Focus &amp; IANA Timezone Analytics</text>
    <rect x="688" y="196" width="224" height="24" rx="6" fill="{t['emerald_soft']}" />
    <text x="698" y="212" fill="{t['emerald']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">PITR · Preview Branch Isolation</text>

    <!-- Footer Capsules -->
    <line x1="32" y1="248" x2="928" y2="248" stroke="{t['divider']}" stroke-width="1" />
    {proof_pills}
    <text x="32" y="316" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="11">CI/CD VERIFIED: Ruff Lint · Alembic Check · 67 Pytest · 66 Vitest · TypeScript Production Build</text>
  </g>

  <rect x="0.5" y="0.5" width="959" height="339" rx="18" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def render_project_card(
    theme_name: str,
    t: dict[str, str],
    card_id: str,
    num: str,
    status_label: str,
    pulsing: bool,
    accent_key: str,
    soft_key: str,
    title: str,
    subtitle: str,
    bullets: list[str],
    pills: list[str],
) -> str:
    accent = t[accent_key]
    soft = t[soft_key]
    pills_markup = render_pill_rows(
        pills,
        start_x=26,
        start_y=196,
        max_width=418,
        fill=t["pill_bg"],
        stroke=t["pill_border"],
        text_color=t["text_secondary"],
        font_size=10.8,
        height=23,
        gap_x=6,
        row_gap=28,
    )
    dot_cls = ' class="pc-pulse"' if pulsing else ""
    bullet_lines = []
    for idx, b in enumerate(bullets[:3]):
        by = 134 + idx * 21
        bullet_lines.append(
            f'<circle cx="31" cy="{by - 4}" r="2.5" fill="{accent}" />'
            f'<text x="42" y="{by}" fill="{t["text_secondary"]}" font-family="{FONT_SANS}" font-size="12.2">{escape(b)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 470 264" width="470" height="264" role="img" aria-label="{escape(title)}">
  <defs>
    <linearGradient id="pc-bg-{card_id}-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['canvas_a']}" />
      <stop offset="100%" stop-color="{t['canvas_b']}" />
    </linearGradient>
    <radialGradient id="pc-glow-{card_id}-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.18" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0" />
    </radialGradient>
    <clipPath id="pc-clip-{card_id}-{theme_name}">
      <rect x="0.5" y="0.5" width="469" height="263" rx="16" />
    </clipPath>
  </defs>
  <style>
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .pc-pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#pc-clip-{card_id}-{theme_name})">
    <rect x="0" y="0" width="470" height="264" fill="url(#pc-bg-{card_id}-{theme_name})" />
    <circle cx="420" cy="30" r="170" fill="url(#pc-glow-{card_id}-{theme_name})" />
    <rect x="26" y="0" width="76" height="3.5" rx="1.75" fill="{accent}" />

    <rect x="26" y="22" width="144" height="24" rx="12" fill="{soft}" stroke="{accent}" stroke-width="0.7" />
    <circle{dot_cls} cx="41" cy="34" r="3.5" fill="{accent}" />
    <text x="52" y="38" fill="{accent}" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.6">{escape(status_label)}</text>
    <text x="444" y="38" text-anchor="end" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="12" font-weight="700">#{escape(num)}</text>

    <text x="26" y="76" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="19.5" font-weight="800">{escape(title)}</text>
    <text x="26" y="100" fill="{accent}" font-family="{FONT_SANS}" font-size="12.8" font-weight="600">{escape(subtitle)}</text>

    <line x1="26" y1="112" x2="444" y2="112" stroke="{t['divider']}" stroke-width="1" />
    {"".join(bullet_lines)}

    {pills_markup}
  </g>

  <rect x="0.5" y="0.5" width="469" height="263" rx="16" fill="none" stroke="{t['border']}" stroke-width="1.1" />
</svg>
"""


def render_audittrail_strip(theme_name: str, t: dict[str, str]) -> str:
    pills_markup = render_pill_rows(
        ["Next.js", "TypeScript", "React", "Vercel Preview", "View Repo ↗"],
        start_x=612,
        start_y=34,
        max_width=318,
        fill=t["pill_bg"],
        stroke=t["pill_border"],
        text_color=t["text_secondary"],
        font_size=11.0,
        height=24,
        gap_x=7,
        row_gap=30,
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 128" width="960" height="128" role="img" aria-label="04 AuditTrail - Currently Building in Next.js and TypeScript">
  <defs>
    <linearGradient id="at-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['canvas_a']}" />
      <stop offset="100%" stop-color="{t['canvas_b']}" />
    </linearGradient>
    <clipPath id="at-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="959" height="127" rx="16" />
    </clipPath>
  </defs>
  <style>
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .at-pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#at-clip-{theme_name})">
    <rect x="0" y="0" width="960" height="128" fill="url(#at-bg-{theme_name})" />
    <rect x="0" y="20" width="4" height="88" rx="2" fill="{t['indigo']}" />

    <rect x="32" y="20" width="184" height="23" rx="11.5" fill="{t['amber_soft']}" stroke="{t['amber']}" stroke-width="0.7" />
    <circle class="at-pulse" cx="46" cy="31.5" r="3.5" fill="{t['amber']}" />
    <text x="56" y="35.5" fill="{t['amber']}" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.6">IN ACTIVE DEVELOPMENT</text>
    <text x="228" y="35.5" fill="{t['indigo']}" font-family="{FONT_MONO}" font-size="11" font-weight="700">04 // ENGINEERING LABS</text>

    <text x="32" y="70" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="18.5" font-weight="800">AuditTrail — Traceable Workflow &amp; Audit Application</text>
    <text x="32" y="96" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12.8">Modular Next.js &amp; TypeScript architecture exploring typed routes, structured records, and clean UI patterns.</text>

    {pills_markup}
  </g>

  <rect x="0.5" y="0.5" width="959" height="127" rx="16" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def render_telemetry_dashboard(theme_name: str, t: dict[str, str], telemetry: dict) -> str:
    raw_langs: dict[str, int] = telemetry.get("languages") or FALLBACK_TELEMETRY["languages"]
    filtered = {k: v for k, v in raw_langs.items() if k not in NOISE_LANGUAGES and v > 0}
    raw_total = sum(filtered.values()) or 1
    major_langs = [(k, v) for k, v in filtered.items() if (v / raw_total) >= 0.005]
    if not major_langs:
        major_langs = list(FALLBACK_TELEMETRY["languages"].items())

    major_langs.sort(key=lambda kv: kv[1], reverse=True)
    top_langs = major_langs[:5]
    display_total = sum(v for _, v in top_langs) or 1

    bar_x = 510
    bar_y = 96
    bar_width = 396.0
    bar_height = 12

    segments_svg: list[str] = []
    bars_svg: list[str] = []

    cursor_x = float(bar_x)
    for idx, (lang, byte_count) in enumerate(top_langs):
        color = LANGUAGE_COLORS.get(lang, FALLBACK_COLORS[idx % len(FALLBACK_COLORS)])
        pct = (byte_count / display_total) * 100.0
        if idx == len(top_langs) - 1:
            seg_w = max(0.0, (bar_x + bar_width) - cursor_x)
        else:
            seg_w = max(6.0, (byte_count / display_total) * bar_width)
        segments_svg.append(
            f'<rect x="{cursor_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_height}" fill="{color}" />'
        )
        cursor_x += seg_w

        row_y = 134 + idx * 27
        track_x = 626
        track_w = 220.0
        fill_w = max(8.0, (byte_count / display_total) * track_w)
        bars_svg.append(
            f'<circle cx="515" cy="{row_y - 4}" r="4.5" fill="{color}" />'
            f'<text x="528" y="{row_y}" fill="{t["text_primary"]}" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">{escape(lang)}</text>'
            f'<rect x="{track_x}" y="{row_y - 9}" width="{int(track_w)}" height="8" rx="4" fill="{t["track_bg"]}" />'
            f'<rect x="{track_x}" y="{row_y - 9}" width="{fill_w:.1f}" height="8" rx="4" fill="{color}" />'
            f'<text x="906" y="{row_y}" text-anchor="end" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600">{pct:.1f}%</text>'
        )

    public_repos = telemetry.get("public_repos", 15)
    deployed_apps = telemetry.get("deployed_apps", 12)
    tests_count = escape(str(telemetry.get("tests_count", "133+")))
    core_langs_count = len(top_langs)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 288" width="960" height="288" role="img" aria-label="Beenish Kashif Engineering Telemetry and Language Distribution">
  <defs>
    <linearGradient id="tel-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['canvas_a']}" />
      <stop offset="100%" stop-color="{t['canvas_b']}" />
    </linearGradient>
    <clipPath id="tel-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="959" height="287" rx="18" />
    </clipPath>
    <clipPath id="bar-clip-{theme_name}">
      <rect x="{bar_x}" y="{bar_y}" width="{int(bar_width)}" height="{bar_height}" rx="6" />
    </clipPath>
  </defs>

  <g clip-path="url(#tel-clip-{theme_name})">
    <rect x="0" y="0" width="960" height="288" fill="url(#tel-bg-{theme_name})" />

    <text x="32" y="34" fill="{t['violet']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.1">04 // LIVE ENGINEERING TELEMETRY &amp; LANGUAGE SPECTRUM</text>
    <text x="928" y="34" text-anchor="end" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="11">Auto-synced via GitHub Actions</text>

    <!-- Left 2x2 KPI Bento Tiles -->
    <rect x="32" y="54" width="206" height="96" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.1" />
    <rect x="48" y="54" width="46" height="3" rx="1.5" fill="{t['cyan']}" />
    <text x="50" y="100" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="28" font-weight="800">{public_repos}</text>
    <text x="50" y="128" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Public Repositories</text>

    <rect x="250" y="54" width="206" height="96" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.1" />
    <rect x="266" y="54" width="46" height="3" rx="1.5" fill="{t['emerald']}" />
    <text x="268" y="100" fill="{t['emerald']}" font-family="{FONT_SANS}" font-size="28" font-weight="800">{deployed_apps} Live</text>
    <text x="268" y="128" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Cloud Web Deployments</text>

    <rect x="32" y="164" width="206" height="96" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.1" />
    <rect x="48" y="164" width="46" height="3" rx="1.5" fill="{t['violet']}" />
    <text x="50" y="210" fill="{t['violet']}" font-family="{FONT_SANS}" font-size="28" font-weight="800">{tests_count}</text>
    <text x="50" y="238" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Automated Tests (CI)</text>

    <rect x="250" y="164" width="206" height="96" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.1" />
    <rect x="266" y="164" width="46" height="3" rx="1.5" fill="{t['amber']}" />
    <text x="268" y="210" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="28" font-weight="800">{core_langs_count} Core</text>
    <text x="268" y="238" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Primary Stack Languages</text>

    <!-- Right Language Spectrum Card -->
    <rect x="488" y="54" width="440" height="206" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1.1" />
    <rect x="510" y="54" width="64" height="3" rx="1.5" fill="{t['violet']}" />
    <text x="510" y="81" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="14" font-weight="700">Language Distribution Across Repositories</text>

    <rect x="{bar_x}" y="{bar_y}" width="{int(bar_width)}" height="{bar_height}" rx="6" fill="{t['track_bg']}" />
    <g clip-path="url(#bar-clip-{theme_name})">
      {"".join(segments_svg)}
    </g>

    {"".join(bars_svg)}
  </g>

  <rect x="0.5" y="0.5" width="959" height="287" rx="18" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def render_footer_banner(theme_name: str, t: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 116" width="960" height="116" role="img" aria-label="Connect with Beenish Kashif">
  <defs>
    <linearGradient id="fb-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['canvas_a']}" />
      <stop offset="50%" stop-color="{t['canvas_b']}" />
      <stop offset="100%" stop-color="{t['canvas_c']}" />
    </linearGradient>
    <linearGradient id="fb-line-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="0" />
      <stop offset="50%" stop-color="{t['violet']}" stop-opacity="0.7" />
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0" />
    </linearGradient>
    <radialGradient id="fb-glow-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="{t['glow_violet_op']}" />
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0" />
    </radialGradient>
    <clipPath id="fb-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="959" height="115" rx="16" />
    </clipPath>
  </defs>

  <g clip-path="url(#fb-clip-{theme_name})">
    <rect x="0" y="0" width="960" height="116" fill="url(#fb-bg-{theme_name})" />
    <circle cx="480" cy="58" r="240" fill="url(#fb-glow-{theme_name})" />
    <text x="480" y="50" text-anchor="middle" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="20" font-weight="800">Let's build thoughtful, resilient software together.</text>
    <text x="480" y="78" text-anchor="middle" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="0.9">BEENISH KASHIF  ·  FULL-STACK SOFTWARE DEVELOPER  ·  OPEN TO INTERNSHIPS &amp; COLLABORATION</text>
  </g>

  <rect x="140" y="0.5" width="680" height="1.5" fill="url(#fb-line-{theme_name})" />
  <rect x="0.5" y="0.5" width="959" height="115" rx="16" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets_dir = root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    telemetry = fetch_telemetry()

    outputs: dict[Path, str] = {}
    for theme_name, palette in THEMES.items():
        outputs[assets_dir / f"hero-studio-{theme_name}.svg"] = render_hero_studio(theme_name, palette, telemetry)
        outputs[assets_dir / f"tech-bento-{theme_name}.svg"] = render_tech_bento(theme_name, palette)
        outputs[assets_dir / f"flagship-quietspace-{theme_name}.svg"] = render_flagship_quietspace(theme_name, palette)
        outputs[assets_dir / f"project-nordic-{theme_name}.svg"] = render_project_card(
            theme_name,
            palette,
            card_id="nordic",
            num="02",
            status_label="LIVE TELEMETRY",
            pulsing=True,
            accent_key="teal",
            soft_key="teal_soft",
            title="Live Nordic Rail & Maritime",
            subtitle="Real-time transport intelligence dashboard",
            bullets=[
                "Live train & vessel positions on Leaflet maps",
                "Polling health & data freshness telemetry",
                "Rail & maritime analytics via Recharts",
            ],
            pills=["React", "Vite", "Leaflet", "Recharts", "Digitraffic API"],
        )
        outputs[assets_dir / f"project-beancraft-{theme_name}.svg"] = render_project_card(
            theme_name,
            palette,
            card_id="beancraft",
            num="03",
            status_label="LIVE DEPLOYMENT",
            pulsing=False,
            accent_key="amber",
            soft_key="amber_soft",
            title="BeanCraft Coffee",
            subtitle="Editorial artisan brand & ordering website",
            bullets=[
                "Warm coffee-inspired editorial visual system",
                "Responsive multi-page showcase & menu",
                "Validated order workflow deployed on Vercel",
            ],
            pills=["HTML5", "CSS3", "JavaScript", "Responsive UI", "Vercel"],
        )
        outputs[assets_dir / f"project-audittrail-{theme_name}.svg"] = render_audittrail_strip(theme_name, palette)
        outputs[assets_dir / f"telemetry-{theme_name}.svg"] = render_telemetry_dashboard(theme_name, palette, telemetry)
        outputs[assets_dir / f"footer-banner-{theme_name}.svg"] = render_footer_banner(theme_name, palette)

    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
        ET.parse(path)

    print(f"Generated and XML-validated {len(outputs)} Bento SVG assets (telemetry source={telemetry['source']}).")


if __name__ == "__main__":
    main()
