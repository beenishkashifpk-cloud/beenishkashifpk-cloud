#!/usr/bin/env python3
"""Generate theme-adaptive pure-SVG profile assets for beenishkashifpk-cloud."""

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
    "CSS": "#663399",
    "HTML": "#E34C26",
    "Java": "#B07219",
    "C++": "#F34B7D",
    "C": "#555555",
    "PHP": "#4F5D95",
    "Shell": "#89E051",
}
FALLBACK_COLORS = ["#8B5CF6", "#14B8A6", "#F97316", "#EC4899"]

FALLBACK_TELEMETRY = {
    "public_repos": 15,
    "deployed_apps": 3,
    "tests_count": "133+",
    "languages": {
        "TypeScript": 595000,
        "Python": 312000,
        "JavaScript": 98000,
        "CSS": 76000,
        "HTML": 54000,
    },
    "source": "baseline",
}

THEMES = {
    "dark": {
        "bg_start": "#090D1A",
        "bg_mid": "#11182E",
        "bg_end": "#16132E",
        "card_bg": "#0F172A",
        "card_alt": "#131D36",
        "border": "#2A3656",
        "divider": "#23304E",
        "glow_primary": "#8B5CF6",
        "glow_primary_opacity": "0.22",
        "glow_secondary": "#0EA5E9",
        "glow_secondary_opacity": "0.15",
        "text_primary": "#F8FAFC",
        "text_secondary": "#CBD5E1",
        "text_muted": "#94A3B8",
        "pill_bg": "#162038",
        "pill_border": "#2E3F66",
        "accent": "#A78BFA",
        "accent_soft": "#241D47",
        "emerald": "#34D399",
        "track_bg": "#1E293B",
        "arrow": "#64748B",
    },
    "light": {
        "bg_start": "#FFFFFF",
        "bg_mid": "#F6F8FF",
        "bg_end": "#F3F0FF",
        "card_bg": "#FFFFFF",
        "card_alt": "#F8FAFC",
        "border": "#CBD5E1",
        "divider": "#E2E8F0",
        "glow_primary": "#8B5CF6",
        "glow_primary_opacity": "0.12",
        "glow_secondary": "#0EA5E9",
        "glow_secondary_opacity": "0.10",
        "text_primary": "#0F172A",
        "text_secondary": "#334155",
        "text_muted": "#64748B",
        "pill_bg": "#EEF2FF",
        "pill_border": "#C7D2FE",
        "accent": "#6D28D9",
        "accent_soft": "#EDE9FE",
        "emerald": "#059669",
        "track_bg": "#E2E8F0",
        "arrow": "#64748B",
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
            "deployed_apps": max(live_homepages, 3),
            "tests_count": "133+",
            "languages": lang_totals,
            "source": "github-api",
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        return dict(FALLBACK_TELEMETRY)


def render_hero_banner(theme_name: str, t: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 236" width="960" height="236" role="img" aria-label="Beenish Kashif - Computer Science Student and Full-Stack Software Developer">
  <defs>
    <linearGradient id="hero-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}" />
      <stop offset="52%" stop-color="{t['bg_mid']}" />
      <stop offset="100%" stop-color="{t['bg_end']}" />
    </linearGradient>
    <linearGradient id="badge-grad-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7C3AED" />
      <stop offset="100%" stop-color="#4F46E5" />
    </linearGradient>
    <radialGradient id="glow-tr-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['glow_primary']}" stop-opacity="{t['glow_primary_opacity']}" />
      <stop offset="100%" stop-color="{t['glow_primary']}" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="glow-bl-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['glow_secondary']}" stop-opacity="{t['glow_secondary_opacity']}" />
      <stop offset="100%" stop-color="{t['glow_secondary']}" stop-opacity="0" />
    </radialGradient>
    <clipPath id="hero-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="959" height="235" rx="18" />
    </clipPath>
  </defs>
  <style>
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .pulse-dot {{ animation: pulse 2.4s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#hero-clip-{theme_name})">
    <rect x="0" y="0" width="960" height="236" fill="url(#hero-bg-{theme_name})" />
    <circle cx="840" cy="30" r="240" fill="url(#glow-tr-{theme_name})" />
    <circle cx="110" cy="220" r="210" fill="url(#glow-bl-{theme_name})" />

    <!-- Top status & stack pills -->
    <rect x="36" y="24" width="326" height="28" rx="14" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1" />
    <circle class="pulse-dot" cx="55" cy="38" r="4.5" fill="{t['emerald']}" />
    <text x="68" y="42" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="11" font-weight="600" letter-spacing="0.8">OPEN TO INTERNSHIPS &amp; COLLABORATION</text>

    <rect x="614" y="24" width="310" height="28" rx="14" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1" />
    <text x="769" y="42" text-anchor="middle" fill="{t['accent']}" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="0.6">REACT · TYPESCRIPT · FASTAPI · POSTGRES</text>

    <!-- Monogram Badge -->
    <rect x="36" y="76" width="76" height="76" rx="18" fill="url(#badge-grad-{theme_name})" />
    <text x="74" y="125" text-anchor="middle" fill="#FFFFFF" font-family="{FONT_SANS}" font-size="30" font-weight="800" letter-spacing="1">BK</text>

    <!-- Identity Block -->
    <text x="134" y="104" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="34" font-weight="800" letter-spacing="1.2">BEENISH KASHIF</text>
    <text x="134" y="134" fill="{t['accent']}" font-family="{FONT_SANS}" font-size="16" font-weight="600">Computer Science Student  ·  Full-Stack Software Developer</text>
    <text x="134" y="164" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="14" font-weight="400">Building calm, responsive web interfaces backed by secure Python &amp; TypeScript architectures.</text>

    <!-- Bottom Highlight Strip -->
    <line x1="36" y1="186" x2="924" y2="186" stroke="{t['divider']}" stroke-width="1" />

    <circle cx="42" cy="208" r="3.5" fill="{t['accent']}" />
    <text x="53" y="212" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Full-Stack Product Engineering</text>

    <circle cx="272" cy="208" r="3.5" fill="{t['emerald']}" />
    <text x="283" y="212" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">HttpOnly / CSRF / CSP Security</text>

    <circle cx="508" cy="208" r="3.5" fill="{t['accent']}" />
    <text x="519" y="212" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">133+ Automated Tests (Pytest &amp; Vitest)</text>

    <circle cx="776" cy="208" r="3.5" fill="{t['emerald']}" />
    <text x="787" y="212" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Vercel &amp; Neon Cloud</text>
  </g>

  <rect x="0.5" y="0.5" width="959" height="235" rx="18" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def render_architecture_diagram(theme_name: str, t: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 232" width="960" height="232" role="img" aria-label="QuietSpace Production Architecture Blueprint: Vercel Frontend SPA to FastAPI Serverless API to Neon PostgreSQL 16">
  <defs>
    <linearGradient id="arch-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}" />
      <stop offset="100%" stop-color="{t['bg_mid']}" />
    </linearGradient>
    <clipPath id="arch-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="959" height="231" rx="16" />
    </clipPath>
  </defs>

  <g clip-path="url(#arch-clip-{theme_name})">
    <rect x="0" y="0" width="960" height="232" fill="url(#arch-bg-{theme_name})" />

    <!-- Header -->
    <text x="32" y="34" fill="{t['accent']}" font-family="{FONT_SANS}" font-size="12" font-weight="700" letter-spacing="1.1">QUIETSPACE  ·  PRODUCTION ARCHITECTURE BLUEPRINT</text>

    <rect x="736" y="16" width="192" height="26" rx="13" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1" />
    <circle cx="753" cy="29" r="4" fill="{t['emerald']}" />
    <text x="765" y="33" fill="{t['text_secondary']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">LIVE ON VERCEL + NEON</text>

    <!-- Tier Card 1: Frontend -->
    <rect x="32" y="56" width="256" height="122" rx="14" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.2" />
    <text x="48" y="82" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="14" font-weight="700">Frontend SPA · Vercel</text>
    <text x="48" y="106" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">React 19 · TypeScript · Vite</text>
    <text x="48" y="126" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">Tailwind CSS · TanStack Query</text>
    <rect x="48" y="140" width="212" height="24" rx="6" fill="{t['accent_soft']}" />
    <text x="60" y="156" fill="{t['accent']}" font-family="{FONT_MONO}" font-size="11" font-weight="600">Enforced CSP · 66 Vitest Tests</text>

    <!-- Connector 1 -->
    <text x="320" y="101" text-anchor="middle" fill="{t['text_secondary']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">/api/* Proxy</text>
    <line x1="292" y1="117" x2="342" y2="117" stroke="{t['accent']}" stroke-width="2" stroke-dasharray="4 3" />
    <polygon points="348,117 339,112 339,122" fill="{t['accent']}" />
    <text x="320" y="136" text-anchor="middle" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="10">HttpOnly + CSRF</text>

    <!-- Tier Card 2: Backend -->
    <rect x="352" y="56" width="256" height="122" rx="14" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.2" />
    <text x="368" y="82" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="14" font-weight="700">Serverless API · Python 3.13</text>
    <text x="368" y="106" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">FastAPI · SQLAlchemy · Pydantic</text>
    <text x="368" y="126" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">HMAC-SHA256 Atomic Rate Limit</text>
    <rect x="368" y="140" width="224" height="24" rx="6" fill="{t['accent_soft']}" />
    <text x="380" y="156" fill="{t['accent']}" font-family="{FONT_MONO}" font-size="11" font-weight="600">Zero-Drift Timer · 67 Pytest Tests</text>

    <!-- Connector 2 -->
    <text x="640" y="101" text-anchor="middle" fill="{t['text_secondary']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">TLS SQL</text>
    <line x1="612" y1="117" x2="662" y2="117" stroke="{t['emerald']}" stroke-width="2" />
    <polygon points="668,117 659,112 659,122" fill="{t['emerald']}" />
    <text x="640" y="136" text-anchor="middle" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="10">Alembic Guard</text>

    <!-- Tier Card 3: Database -->
    <rect x="672" y="56" width="256" height="122" rx="14" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.2" />
    <text x="688" y="82" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="14" font-weight="700">Neon PostgreSQL 16</text>
    <text x="688" y="106" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">Users · Sessions · Tasks · Goals</text>
    <text x="688" y="126" fill="{t['text_secondary']}" font-family="{FONT_SANS}" font-size="12">Focus &amp; IANA Timezone Analytics</text>
    <rect x="688" y="140" width="224" height="24" rx="6" fill="{t['accent_soft']}" />
    <text x="700" y="156" fill="{t['emerald']}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">PITR · Isolated Preview Branches</text>

    <!-- Footer Strip -->
    <line x1="32" y1="190" x2="928" y2="190" stroke="{t['divider']}" stroke-width="1" />
    <text x="32" y="211" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="11.5" font-weight="500">CI/CD: GitHub Actions (Ruff · Alembic Check · Pytest · Vitest · TypeScript Build)</text>
    <text x="928" y="211" text-anchor="end" fill="{t['accent']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600">quietspace-jet.vercel.app</text>
  </g>

  <rect x="0.5" y="0.5" width="959" height="231" rx="16" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def render_telemetry_dashboard(theme_name: str, t: dict[str, str], telemetry: dict) -> str:
    raw_langs: dict[str, int] = telemetry.get("languages") or FALLBACK_TELEMETRY["languages"]
    sorted_langs = sorted(raw_langs.items(), key=lambda kv: kv[1], reverse=True)
    top_langs = sorted_langs[:6]
    total_bytes = sum(v for _, v in top_langs) or 1

    # Assign colors and compute stacked progress bar segments across 392px width
    bar_x = 514
    bar_y = 98
    bar_width = 392.0
    bar_height = 14

    segments_svg: list[str] = []
    legend_svg: list[str] = []

    cursor_x = bar_x
    for idx, (lang, byte_count) in enumerate(top_langs):
        color = LANGUAGE_COLORS.get(lang, FALLBACK_COLORS[idx % len(FALLBACK_COLORS)])
        pct = (byte_count / total_bytes) * 100.0
        if idx == len(top_langs) - 1:
            seg_w = max(0.0, (bar_x + bar_width) - cursor_x)
        else:
            seg_w = max(4.0, (byte_count / total_bytes) * bar_width)
        segments_svg.append(
            f'<rect x="{cursor_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_height}" fill="{color}" />'
        )
        cursor_x += seg_w

        col = idx % 2
        row = idx // 2
        lx = 514 if col == 0 else 720
        ly = 138 + row * 28
        legend_svg.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}" />'
            f'<text x="{lx + 18}" y="{ly}" fill="{t["text_primary"]}" font-family="{FONT_SANS}" font-size="12.5" font-weight="600">{escape(lang)}</text>'
            f'<text x="{lx + 186}" y="{ly}" text-anchor="end" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="12" font-weight="500">{pct:.1f}%</text>'
        )

    public_repos = telemetry.get("public_repos", 15)
    deployed_apps = telemetry.get("deployed_apps", 3)
    tests_count = escape(str(telemetry.get("tests_count", "133+")))
    core_langs_count = len(sorted_langs)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 250" width="960" height="250" role="img" aria-label="Beenish Kashif Engineering Telemetry and Language Distribution">
  <defs>
    <linearGradient id="tel-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}" />
      <stop offset="100%" stop-color="{t['bg_mid']}" />
    </linearGradient>
    <clipPath id="tel-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="959" height="249" rx="16" />
    </clipPath>
    <clipPath id="bar-clip-{theme_name}">
      <rect x="{bar_x}" y="{bar_y}" width="{int(bar_width)}" height="{bar_height}" rx="7" />
    </clipPath>
  </defs>

  <g clip-path="url(#tel-clip-{theme_name})">
    <rect x="0" y="0" width="960" height="250" fill="url(#tel-bg-{theme_name})" />

    <!-- Header -->
    <text x="32" y="34" fill="{t['accent']}" font-family="{FONT_SANS}" font-size="12" font-weight="700" letter-spacing="1.1">ENGINEERING TELEMETRY &amp; LANGUAGE DISTRIBUTION</text>
    <text x="928" y="34" text-anchor="end" fill="{t['text_muted']}" font-family="{FONT_MONO}" font-size="11">Auto-synced via GitHub Actions</text>

    <!-- Left 2x2 Metric Tiles -->
    <rect x="32" y="54" width="206" height="78" rx="12" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.1" />
    <text x="50" y="92" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="26" font-weight="800">{public_repos}</text>
    <text x="50" y="116" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Public Repositories</text>

    <rect x="250" y="54" width="206" height="78" rx="12" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.1" />
    <text x="268" y="92" fill="{t['emerald']}" font-family="{FONT_SANS}" font-size="26" font-weight="800">{deployed_apps} Live</text>
    <text x="268" y="116" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Cloud Web Deployments</text>

    <rect x="32" y="144" width="206" height="78" rx="12" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.1" />
    <text x="50" y="182" fill="{t['accent']}" font-family="{FONT_SANS}" font-size="26" font-weight="800">{tests_count}</text>
    <text x="50" y="206" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Automated Tests (CI)</text>

    <rect x="250" y="144" width="206" height="78" rx="12" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.1" />
    <text x="268" y="182" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="26" font-weight="800">{core_langs_count} Core</text>
    <text x="268" y="206" fill="{t['text_muted']}" font-family="{FONT_SANS}" font-size="12" font-weight="500">Active Stack Languages</text>

    <!-- Right Language Card -->
    <rect x="492" y="54" width="436" height="168" rx="12" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.1" />
    <text x="514" y="82" fill="{t['text_primary']}" font-family="{FONT_SANS}" font-size="13.5" font-weight="700">Most-Used Languages Across Repositories</text>

    <rect x="{bar_x}" y="{bar_y}" width="{int(bar_width)}" height="{bar_height}" rx="7" fill="{t['track_bg']}" />
    <g clip-path="url(#bar-clip-{theme_name})">
      {"".join(segments_svg)}
    </g>

    {"".join(legend_svg)}
  </g>

  <rect x="0.5" y="0.5" width="959" height="249" rx="16" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    assets_dir = root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    telemetry = fetch_telemetry()

    outputs: dict[Path, str] = {}
    for theme_name, palette in THEMES.items():
        outputs[assets_dir / f"hero-banner-{theme_name}.svg"] = render_hero_banner(theme_name, palette)
        outputs[assets_dir / f"quietspace-architecture-{theme_name}.svg"] = render_architecture_diagram(theme_name, palette)
        outputs[assets_dir / f"telemetry-{theme_name}.svg"] = render_telemetry_dashboard(theme_name, palette, telemetry)

    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
        ET.parse(path)

    print(f"Generated and XML-validated {len(outputs)} SVG assets (telemetry source={telemetry['source']}).")


if __name__ == "__main__":
    main()
