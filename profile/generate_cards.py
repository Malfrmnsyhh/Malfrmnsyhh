#!/usr/bin/env python3
"""Deterministic animated SVG tile generator for Muhammad Akmal Firmansyah's GitHub profile.

Design system:
- 900-unit row grid: full=884 (+16 gutter = 900), half=434 (450), third=284 (300).
- Even 16px visual gap between adjacent tiles with zero HTML whitespace.
- Concentric squircle radii: card 28 -> tile 14 -> chip 8.
- Controlled palette: deep ink anchors (hero, focus, footer), two deliberate
  signature accent cards (cobalt stats, lime activity), and WCAG-tuned
  light/dark neutral tiles for everything else.
- CSS-only subtle entrance animations played once, disabled completely under
  `prefers-reduced-motion: reduce`.
- Strict input validation: fails loudly if `profile/stats.json` is missing or
  incomplete instead of silently rendering stale hardcoded numbers.

Usage:
  python3 profile/generate_cards.py
  python3 profile/generate_cards.py --stats path/to/stats.json --out path/to/cards --no-readme
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STATS = Path(__file__).resolve().parent / "stats.json"
DEFAULT_OUT = Path(__file__).resolve().parent / "cards"
README_PATH = ROOT / "README.md"

GUTTER = 8
W = {"full": 884, "half": 434, "third": 284}
DISPLAY = "'Segoe UI', 'Inter', -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'SF Mono', 'Consolas', ui-monospace, monospace"

# Deliberate, restrained palette (WCAG AA+ contrast verified on every pair)
INK = {
    "bg": "#111317",
    "stroke": "#262B35",
    "tile": "#1B1F27",
    "tile_stroke": "#2D3341",
    "text": "#F5F4EE",
    "muted": "#C3C6CE",
    "faint": "#8F94A2",
    "accent": "#C8F056",
    "blue": "#7C9BFF",
    "ml": "#3DD6A3",
}

ACCENT_CARDS = {
    "cobalt": {
        "bg": "#213CE0",
        "stroke": "#1A31BA",
        "text": "#FFFFFF",
        "muted": "#DCE3FF",
        "peak": "#C8F056",
    },
    "lime": {
        "bg": "#C8F056",
        "stroke": "#B0D840",
        "text": "#111317",
        "muted": "#28340B",
        "track": "#A4CC39",
    },
}

THEMES = {
    "light": {
        "surface": "#F7F6F2",
        "stroke": "#E2DFD6",
        "tile": "#FFFFFF",
        "tile_stroke": "#E5E2D9",
        "text": "#121417",
        "muted": "#4A4D55",
        "faint": "#61656E",
        "track": "#E4E1D8",
        "accent": "#213CE0",
        "accent_soft": "#E9EEFF",
        "accent_text": "#1C34C2",
        "ml": "#0D7A5F",
        "ml_soft": "#E2F4EE",
        "ml_text": "#0B6650",
        "infra": "#B45309",
        "infra_soft": "#FDF1E0",
        "infra_text": "#9A4407",
        "langs": ["#213CE0", "#C95232", "#0F8A6A", "#C48412", "#A9A79F"],
    },
    "dark": {
        "surface": "#16181D",
        "stroke": "#282D37",
        "tile": "#1E222A",
        "tile_stroke": "#2F3542",
        "text": "#F3F2EC",
        "muted": "#B4B8C1",
        "faint": "#8F95A3",
        "track": "#2B303B",
        "accent": "#C8F056",
        "accent_soft": "#222B18",
        "accent_text": "#C8F056",
        "accent_blue": "#7C9BFF",
        "accent_blue_soft": "#1E2742",
        "accent_blue_text": "#97B0FF",
        "ml": "#3DD6A3",
        "ml_soft": "#152E27",
        "ml_text": "#5AE0B4",
        "infra": "#F3B046",
        "infra_soft": "#2E2415",
        "infra_text": "#F7C26B",
        "langs": ["#6F8EFF", "#F07B59", "#3DD6A3", "#F0B643", "#5A6173"],
    },
}

LANG_DOT_COLORS = {
    "light": {
        "TypeScript": "#213CE0",
        "JavaScript": "#C48412",
        "Python": "#0D7A5F",
        "Jupyter Notebook": "#B45309",
        "PHP": "#6D4AFF",
        "Java": "#C95232",
        "Go": "#0E7490",
    },
    "dark": {
        "TypeScript": "#7C9BFF",
        "JavaScript": "#F0B643",
        "Python": "#3DD6A3",
        "Jupyter Notebook": "#F3B046",
        "PHP": "#A78BFA",
        "Java": "#F07B59",
        "Go": "#38BDF8",
    },
}

MONTH_ABBR = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

CSS = """
.rise{animation:rise .65s cubic-bezier(.2,.8,.2,1) both}
.fade{animation:fade .7s ease-out both}
.pop{transform-box:fill-box;transform-origin:center;animation:pop .6s cubic-bezier(.25,1.2,.45,1) both}
.grow{transform-box:fill-box;transform-origin:bottom;animation:grow .7s cubic-bezier(.2,.8,.2,1) both}
.sweep{transform-box:fill-box;transform-origin:left;animation:sweep .8s cubic-bezier(.2,.8,.2,1) both}
.roll{animation:roll .85s cubic-bezier(.16,1,.3,1) both}
.draw{animation:draw .85s cubic-bezier(.45,0,.2,1) both}
.ring{animation:ring .85s cubic-bezier(.2,.8,.2,1) both}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.6s ease-out infinite}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleY(0)}to{transform:none}}
@keyframes sweep{from{transform:scaleX(0)}to{transform:none}}
@keyframes roll{from{transform:translateY(var(--from))}to{transform:none}}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes ring{from{stroke-dashoffset:var(--p)}to{stroke-dashoffset:0}}
@keyframes pulse{0%{opacity:.55;transform:scale(1)}70%,100%{opacity:0;transform:scale(2.4)}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
""".strip()

FEATURED_PROJECTS = [
    {
        "slug": "project-daydone",
        "repo": "DayDone",
        "title": "DayDone",
        "category": "FULL-STACK",
        "tone": "web",
        "desc": [
            "Open-source internship logbook:",
            "calendar, schedule, tags & export.",
        ],
        "stack": "TS · NestJS · Expo",
        "url": "https://github.com/Malfrmnsyhh/DayDone",
    },
    {
        "slug": "project-thermalguard",
        "repo": "thermalguard-dc-anomaly-detection",
        "title": "ThermalGuard",
        "category": "ML EXPERIMENT",
        "tone": "ml",
        "desc": [
            "DC cooling anomaly study on",
            "Marconi-A2: ASHRAE & IsoForest.",
        ],
        "stack": "Python · Research",
        "url": "https://github.com/Malfrmnsyhh/thermalguard-dc-anomaly-detection",
    },
    {
        "slug": "project-sipandu",
        "repo": "Si-Pandu",
        "title": "Si-Pandu",
        "category": "FULL-STACK",
        "tone": "web",
        "desc": [
            "Waste-bank & PKK cash-book app",
            "with Next.js 15, Prisma & RBAC.",
        ],
        "stack": "TypeScript · Next.js",
        "url": "https://github.com/Malfrmnsyhh/Si-Pandu",
    },
    {
        "slug": "project-ann",
        "repo": "ANN-Backpropagation-Beras-Jatim",
        "title": "Rice Price ANN",
        "category": "ML EXPERIMENT",
        "tone": "ml",
        "desc": [
            "East Java rice-price forecasting",
            "with MLP backprop & Streamlit.",
        ],
        "stack": "Python · Scikit-learn",
        "url": "https://github.com/Malfrmnsyhh/ANN-Backpropagation-Beras-Jatim",
    },
    {
        "slug": "project-portfolio",
        "repo": "Portfolio-Me",
        "title": "Portfolio-Me",
        "category": "FRONTEND",
        "tone": "web",
        "desc": [
            "Personal developer portfolio",
            "built and iterated in public.",
        ],
        "stack": "TypeScript · Next.js",
        "url": "https://github.com/Malfrmnsyhh/Portfolio-Me",
    },
    {
        "slug": "project-dcops",
        "repo": "MSDCFrontend-module-dc-ops",
        "title": "ERP DC Ops",
        "category": "FULL-STACK",
        "tone": "web",
        "desc": [
            "JTV Data Center Ops ERP module:",
            "racks, IPAM & cross-connects.",
        ],
        "stack": "TypeScript · Laravel",
        "url": "https://github.com/Malfrmnsyhh/MSDCFrontend-module-dc-ops",
    },
]

STACK_GROUPS = [
    (
        "Build",
        "web",
        ["TypeScript", "React", "Next.js", "React Native", "NestJS", "Node.js", "Laravel", "PHP"],
    ),
    (
        "Data & ML",
        "ml",
        ["Python", "NumPy", "Pandas", "Scikit-learn", "PyTorch", "Streamlit", "Jupyter"],
    ),
    (
        "Infra & Tools",
        "infra",
        ["Linux", "Docker", "PostgreSQL", "Supabase", "Prisma", "Nginx", "GitHub Actions", "Git"],
    ),
]

_step = 0
_uid = 0
_out_dir = DEFAULT_OUT


def validate_stats(stats: dict) -> dict:
    """Strictly validate required fields in stats.json; fail loudly on gaps."""
    errors: list[str] = []
    if not isinstance(stats, dict):
        raise ValueError("stats.json must contain a JSON object")

    int_fields = (
        "contributions",
        "last_year",
        "commits",
        "prs",
        "repos",
        "followers",
        "following",
        "streak",
        "longest_streak",
        "active_days",
        "calendar_days",
        "daily_start_weekday",
    )
    for key in int_fields:
        val = stats.get(key)
        if not isinstance(val, int) or isinstance(val, bool) or val < 0:
            errors.append(f"missing or invalid integer field: {key}")

    str_fields = ("as_of", "since", "calendar_range", "monthly_range", "lang_method")
    for key in str_fields:
        val = stats.get(key)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"missing or empty string field: {key}")

    monthly = stats.get("monthly")
    if not isinstance(monthly, list) or len(monthly) != 12:
        errors.append("monthly must be a list of exactly 12 rolling month objects")
    else:
        for i, item in enumerate(monthly):
            if not isinstance(item, dict) or not all(
                k in item for k in ("ym", "month", "label", "count")
            ):
                errors.append(f"monthly[{i}] missing required keys (ym, month, label, count)")
                break

    weekday = stats.get("weekday")
    if not isinstance(weekday, list) or len(weekday) != 7 or not all(
        isinstance(v, int) and v >= 0 for v in weekday
    ):
        errors.append("weekday must be a list of 7 non-negative integers")

    daily = stats.get("daily")
    if not isinstance(daily, list) or len(daily) < 350 or not all(
        isinstance(v, int) and v >= 0 for v in daily
    ):
        errors.append("daily must be a list of >= 350 non-negative integers")

    langs = stats.get("langs")
    if not isinstance(langs, list) or len(langs) < 2:
        errors.append("langs must contain at least 2 [name, pct] entries")
    else:
        total_pct = 0
        for item in langs:
            if (
                not isinstance(item, list)
                or len(item) != 2
                or not isinstance(item[0], str)
                or not isinstance(item[1], int)
                or item[1] <= 0
            ):
                errors.append(f"invalid langs entry: {item!r}")
                break
            total_pct += item[1]
        else:
            if total_pct != 100:
                errors.append(f"langs percentages must sum to 100, got {total_pct}")

    top_starred = stats.get("top_starred")
    if not isinstance(top_starred, list) or not top_starred:
        errors.append("top_starred must be a non-empty list")

    recent_repos = stats.get("recent_repos")
    if not isinstance(recent_repos, list) or len(recent_repos) < 6:
        errors.append("recent_repos must contain at least 6 repositories")
    else:
        for i, repo in enumerate(recent_repos[:6]):
            if not isinstance(repo, dict) or not all(
                k in repo for k in ("name", "url", "language", "stars", "pushed_at")
            ):
                errors.append(f"recent_repos[{i}] missing required keys")
                break

    featured_meta = stats.get("featured_meta")
    if not isinstance(featured_meta, dict):
        errors.append("featured_meta must be a JSON object")

    if errors:
        raise ValueError("Invalid stats.json:\n  - " + "\n  - ".join(errors))
    return stats


def load_stats(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(
            f"Required stats file not found: {path}. Run profile/fetch_stats.py first."
        )
    raw = json.loads(path.read_text(encoding="utf-8"))
    return validate_stats(raw)


def uid(prefix: str) -> str:
    global _uid
    _uid += 1
    return f"{prefix}{_uid}"


def tw(s: str, size: float, weight: int = 400, mono: bool = False, spacing: float = 0.0) -> float:
    """Conservative cross-platform text-width estimate in SVG user units."""
    txt = str(s)
    if not txt:
        return 0.0
    if mono:
        width = len(txt) * size * 0.625
    else:
        narrow = set("ilI1.,:;'|! ·j")
        semi = set("tfr()-/")
        wide = set("MWmw@%—–★")
        total = 0.0
        for ch in txt:
            if ch in narrow:
                total += 0.34
            elif ch in semi:
                total += 0.44
            elif ch in wide:
                total += 0.88
            elif ch.isupper():
                total += 0.72
            elif ch.isdigit():
                total += 0.60
            else:
                total += 0.58
        scale = 1.08 if weight >= 700 else 1.0
        width = total * size * scale
    if spacing and len(txt) > 1:
        width += (len(txt) - 1) * spacing
    return width


def fit_text(s: str, max_w: float, size: float, weight: int = 400,
             mono: bool = False, spacing: float = 0.0) -> str:
    """Truncate string cleanly with ellipsis only if it exceeds max_w."""
    txt = str(s)
    if tw(txt, size, weight, mono, spacing) <= max_w:
        return txt
    ell = "…"
    lo, hi = 1, len(txt)
    best = ell
    while lo <= hi:
        mid = (lo + hi) // 2
        cand = txt[:mid].rstrip(" -_·") + ell
        if tw(cand, size, weight, mono, spacing) <= max_w:
            best = cand
            lo = mid + 1
        else:
            hi = mid - 1
    return best


def fit_font_size(s: str, max_w: float, max_size: float, min_size: float,
                  weight: int = 700, mono: bool = False) -> tuple[str, float]:
    """Scale font size down within [min_size, max_size] to fit max_w; truncate if still wide."""
    size = max_size
    while size > min_size and tw(s, size, weight, mono) > max_w:
        size = round(size - 0.5, 1)
    fitted = fit_text(s, max_w, size, weight, mono)
    return fitted, size


def format_iso_date(iso_date: str) -> str:
    dt = datetime.date.fromisoformat(iso_date[:10])
    return f"{dt.day:02d} {MONTH_ABBR[dt.month - 1]} {dt.year}"


def text(x: float, y: float, s: str, size: float = 14, fill: str = "#121417",
         weight: int = 400, anchor: str = "start", mono: bool = False,
         spacing: float | None = None) -> str:
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    ta = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO if mono else DISPLAY}" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}"{ta}{ls}>'
        f"{escape(str(s))}</text>"
    )


def label(x: float, y: float, s: str, fill: str, size: float = 11,
          anchor: str = "start", spacing: float = 1.4) -> str:
    return text(x, y, str(s).upper(), size, fill, 700, anchor, mono=True, spacing=spacing)


def sq_path(x: float, y: float, w: float, h: float, r: float) -> str:
    if r >= min(w, h) / 2 - 0.01:
        c = min(w, h) / 2
        if w >= h:
            return (
                f"M{x+c:.1f} {y:.1f}H{x+w-c:.1f}A{c:.1f} {c:.1f} 0 0 1 {x+w-c:.1f} {y+h:.1f}"
                f"H{x+c:.1f}A{c:.1f} {c:.1f} 0 0 1 {x+c:.1f} {y:.1f}Z"
            )
        return (
            f"M{x:.1f} {y+c:.1f}A{c:.1f} {c:.1f} 0 0 1 {x+w:.1f} {y+c:.1f}"
            f"V{y+h-c:.1f}A{c:.1f} {c:.1f} 0 0 1 {x:.1f} {y+h-c:.1f}Z"
        )
    a = min(r * 1.25, w / 2, h / 2)
    k = a * 0.09
    x2, y2 = x + w, y + h
    return (
        f"M{x+a:.1f} {y:.1f}H{x2-a:.1f}C{x2-k:.1f} {y:.1f} {x2:.1f} {y+k:.1f} {x2:.1f} {y+a:.1f}"
        f"V{y2-a:.1f}C{x2:.1f} {y2-k:.1f} {x2-k:.1f} {y2:.1f} {x2-a:.1f} {y2:.1f}"
        f"H{x+a:.1f}C{x+k:.1f} {y2:.1f} {x:.1f} {y2-k:.1f} {x:.1f} {y2-a:.1f}"
        f"V{y+a:.1f}C{x:.1f} {y+k:.1f} {x+k:.1f} {y:.1f} {x+a:.1f} {y:.1f}Z"
    )


def sq(x: float, y: float, w: float, h: float, r: float = 14, fill: str = "none",
       stroke: str | None = None, opacity: float | None = None,
       stroke_opacity: float | None = None) -> str:
    st = f' stroke="{stroke}"' if stroke else ""
    sop = f' stroke-opacity="{stroke_opacity}"' if stroke_opacity is not None else ""
    op = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return f'<path d="{sq_path(x, y, w, h, r)}" fill="{fill}"{st}{sop}{op}/>'


def anim(content: str, kind: str = "rise", tx: float = 0, ty: float = 0,
         extra: float = 0) -> str:
    global _step
    d = _step * 0.05 + extra
    _step += 1
    inner = f'<g class="{kind}" style="animation-delay:{d:.2f}s">{content}</g>'
    return f'<g transform="translate({tx:.1f} {ty:.1f})">{inner}</g>' if tx or ty else inner


def delayed(content: str, kind: str, delay: float) -> str:
    return f'<g class="{kind}" style="animation-delay:{delay:.2f}s">{content}</g>'


def roll(x: float, y: float, s: str, size: float, fill: str,
         delay: float = 0.2) -> tuple[str, float]:
    """Odometer digit roll animation; returns (svg_markup, rendered_width)."""
    s = str(s)
    total = sum(size * (0.56 if c.isdigit() else 0.30) for c in s)
    line_h = size * 1.15
    cid = uid("dr")
    out = (
        f'<clipPath id="{cid}"><rect x="{x-size*0.08:.1f}" y="{y-size*0.86:.1f}" '
        f'width="{total+size*0.18:.1f}" height="{size*1.08:.1f}"/></clipPath>'
        f'<g clip-path="url(#{cid})">'
    )
    cx, di = x, 0
    for ch in s:
        cw = size * (0.56 if ch.isdigit() else 0.30)
        if ch.isdigit():
            digit = int(ch)
            strip = "".join(
                text(cx + cw / 2, y + (k - digit) * line_h, str(k), size, fill, 800, "middle")
                for k in range(10)
            )
            out += (
                f'<g class="roll" style="--from:{digit*line_h:.0f}px;'
                f'animation-delay:{delay+di*0.06:.2f}s">{strip}</g>'
            )
            di += 1
        else:
            out += text(cx, y, ch, size, fill, 800)
        cx += cw
    return out + "</g>", total


def ring(cx: float, cy: float, r: float, pct: float, color: str, track: str,
         sw: float = 9, delay: float = 0.4) -> str:
    pct_clamped = max(0.0, min(1.0, pct))
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" '
        f'stroke="{track}" stroke-width="{sw}"/>'
        f'<g transform="rotate(-90 {cx:.1f} {cy:.1f})">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" pathLength="1" '
        f'stroke-dasharray="{pct_clamped:.3f} 1" class="ring" '
        f'style="--p:{pct_clamped:.3f};animation-delay:{delay:.2f}s"/></g>'
    )


def pill(x: float, y: float, s: str, fill: str, color: str, size: float = 12,
         h: float = 30, mono: bool = False, upper: bool = False,
         stroke: str | None = None, pad_x: float = 14) -> tuple[str, float]:
    label_s = s.upper() if upper else s
    spacing = 1.0 if upper else 0.0
    w = tw(label_s, size, 700, mono, spacing) + pad_x * 2
    svg = sq(x, y, w, h, h / 2, fill, stroke=stroke) + text(
        x + pad_x,
        y + h / 2 + size * 0.35,
        label_s,
        size,
        color,
        700,
        mono=mono,
        spacing=spacing if spacing else None,
    )
    return svg, w


def arrow(x: float, y: float, fill: str, color: str, s: float = 28,
          stroke: str | None = None) -> str:
    c, a = s / 2, s * 0.18
    return (
        sq(x, y, s, s, s / 2, fill, stroke=stroke)
        + f'<path d="M{x+c-a:.1f} {y+c+a:.1f}L{x+c+a:.1f} {y+c-a:.1f}'
        f'M{x+c-a*0.55:.1f} {y+c-a:.1f}H{x+c+a:.1f}V{y+c+a*0.55:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
    )


def arch_grid(x0: float, y0: float, w: float, h: float, step: int,
              color: str, opacity: float = 0.05) -> str:
    """Subtle architectural precision hairline grid (no blur/glow/confetti)."""
    lines = []
    x = x0
    while x <= x0 + w:
        lines.append(f"M{x:.0f} {y0:.0f}V{y0+h:.0f}")
        x += step
    y = y0
    while y <= y0 + h:
        lines.append(f"M{x0:.0f} {y:.0f}H{x0+w:.0f}")
        y += step
    return (
        f'<path d="{"".join(lines)}" stroke="{color}" stroke-width="1" '
        f'stroke-opacity="{opacity}"/>'
    )


def hairline_arcs(cx: float, cy: float, r0: float, color: str, n: int = 3,
                  gap: int = 24, opacity: float = 0.10) -> str:
    return "".join(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r0+i*gap:.1f}" fill="none" '
        f'stroke="{color}" stroke-width="1" stroke-opacity="{opacity}"/>'
        for i in range(n)
    )


def card(name: str, w: int, h: int, body: str, title: str, bg: str,
         stroke: str | None = None, decor: str = "", r: float = 28) -> None:
    global _step, _uid
    wd, hd = w + GUTTER * 2, h + GUTTER * 2
    path = sq_path(0, 0, w, h, r)
    st = f' stroke="{stroke}"' if stroke else ""
    out = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{wd}" height="{hd}" '
        f'viewBox="0 0 {wd} {hd}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title><style>{CSS}</style>"
        f'<defs><clipPath id="card"><path d="{path}"/></clipPath></defs>'
        f'<g transform="translate({GUTTER} {GUTTER})">'
        f'<path d="{path}" fill="{bg}"{st}/>'
        f'<g clip-path="url(#card)">{decor}</g>{body}</g></svg>\n'
    )
    (_out_dir / name).write_text(out, encoding="utf-8", newline="\n")
    _step, _uid = 0, 0


def neutral(name: str, w: int, h: int, draw_fn, title: str, r: float = 28) -> None:
    for theme_name, t in THEMES.items():
        body, decor = draw_fn(t, theme_name)
        card(
            f"{name}-{theme_name}.svg",
            w,
            h,
            body,
            title,
            t["surface"],
            stroke=t["stroke"],
            decor=decor,
            r=r,
        )


# ================= 1. IDENTITY =================
def hero() -> None:
    w, h, p = W["full"], 376, 36
    b = anim(label(p, 50, "github.com/Malfrmnsyhh", INK["accent"], 11.5, spacing=1.6))

    # Top-right timely readiness badge (Jan 2, 2027 -> PT PAL starts Jan 25, 2027)
    badge_txt = "STARTING PT PAL · JAN 2027"
    badge_w = tw(badge_txt, 10.5, 700, mono=True, spacing=1.1) + 42
    bx = w - p - badge_w
    badge = (
        sq(0, 0, badge_w, 30, 15, INK["accent"])
        + f'<circle cx="16" cy="15" r="3.8" fill="{INK["bg"]}"/>'
        + f'<circle class="pulse" style="animation-delay:.9s" cx="16" cy="15" r="3.8" fill="{INK["bg"]}"/>'
        + label(28, 19, badge_txt, INK["bg"], 10.5, spacing=1.1)
    )
    b += anim(badge, "pop", bx, 32, 0.2)

    b += anim(text(p - 2, 130, "Muhammad Akmal", 68, INK["text"], 800))
    b += anim(text(p - 2, 198, "Firmansyah", 68, INK["accent"], 800))
    b += anim(text(p, 240, "Full-Stack Developer & Informatics Undergraduate", 20, INK["text"], 700))
    b += anim(
        text(
            p,
            266,
            "TypeScript, React/Next.js, NestJS, Laravel & Python — web/mobile apps, IT infra & applied ML.",
            14,
            INK["muted"],
        )
    )

    pills_spec = [
        ("Incoming IT Infra Intern @ PT PAL", "#1E2816", INK["accent"], "#384E20"),
        ("Ex-Full Stack Intern @ JTV", INK["tile"], INK["text"], INK["tile_stroke"]),
        ('Informatics @ UPNVJT', INK["tile"], INK["muted"], INK["tile_stroke"]),
    ]
    x = p
    for txt_s, bg_c, fg_c, st_c in pills_spec:
        el, pw = pill(0, 0, txt_s, bg_c, fg_c, 12, 30, stroke=st_c, pad_x=13)
        b += anim(el, "rise", x, 288)
        x += pw + 8

    meta = ["Surabaya, Indonesia", "malfrmnsyhh-portfolio.vercel.app"]
    mx = p
    for i, m in enumerate(meta):
        if i:
            b += anim(f'<circle cx="{mx+7:.1f}" cy="344" r="2" fill="{INK["accent"]}"/>', "fade")
            mx += 18
        b += anim(text(mx, 348, m, 12, INK["faint"], mono=True), "fade")
        mx += tw(m, 12, mono=True) + 6

    decor = (
        arch_grid(w - 280, 0, 280, h, 36, "#FFFFFF", 0.045)
        + hairline_arcs(w - 40, 88, 72, INK["accent"], 3, 44, 0.12)
    )
    card(
        "hero.svg",
        w,
        h,
        b,
        "Muhammad Akmal Firmansyah — Full-Stack Developer",
        INK["bg"],
        stroke=INK["stroke"],
        decor=decor,
    )


# ================= 2. ACTIVITY PROOF =================
def stats_card(stats: dict) -> None:
    c = ACCENT_CARDS["cobalt"]
    w, h, p = W["half"], 540, 28
    contrib_s = f"{stats['contributions']:,}"
    last_year_s = f"{stats['last_year']:,}"

    b = anim(label(p, 42, f"GitHub · since {stats['since']}", c["peak"]))
    rolled, _ = roll(p - 3, 132, contrib_s, 88, c["text"])
    b += anim(rolled)
    b += anim(text(p, 174, "contributions, all time", 20, c["text"], 700))
    sub = fit_text(
        f"+{last_year_s} in 12 months · {stats['monthly_range']}",
        w - p * 2,
        11.5,
        mono=True,
    )
    b += anim(text(p, 198, sub, 11.5, c["muted"], mono=True))

    # Rolling 12-month bar chart with dynamic month labels
    months = stats["monthly"]
    m_max = max((m["count"] for m in months), default=1) or 1
    cy0, ch_h = 236, 56
    bw = (w - p * 2 - 11 * 6) / 12
    peak_idx = max(range(len(months)), key=lambda i: months[i]["count"])
    for i, item in enumerate(months):
        v = item["count"]
        bh = max(4.0, (v / m_max) * ch_h) if v > 0 else 4.0
        is_peak = i == peak_idx and v > 0
        bx = p + i * (bw + 6)
        b += delayed(
            sq(
                bx,
                cy0 + ch_h - bh,
                bw,
                bh,
                5,
                c["peak"] if is_peak else c["text"],
                opacity=1.0 if is_peak else (0.34 if v > 0 else 0.14),
            ),
            "grow",
            0.35 + i * 0.035,
        )
        if is_peak:
            px = max(p + 16, min(w - p - 16, bx + bw / 2))
            b += delayed(
                text(px, cy0 - 7, f"{v:,}", 10.5, c["peak"], 700, "middle", mono=True),
                "fade",
                0.75,
            )
        b += text(
            bx + bw / 2,
            cy0 + ch_h + 16,
            item["label"],
            10.5,
            c["peak"] if is_peak else c["muted"],
            700 if is_peak else 500,
            "middle",
            mono=True,
        )

    items = [
        ("Commits", f"{stats['commits']:,}"),
        ("Pull requests", f"{stats['prs']:,}"),
        ("Public repos", f"{stats['repos']:,}"),
        ("Followers", f"{stats['followers']:,}"),
        ("Day streak", f"{stats['streak']:,}"),
        ("Following", f"{stats['following']:,}"),
    ]
    gap = 10
    twd = (w - p * 2 - gap * 2) / 3
    th = 84
    gy = h - p - th * 2 - gap
    for i, (lab, val) in enumerate(items):
        cx = p + (i % 3) * (twd + gap)
        cy = gy + (i // 3) * (th + gap)
        tile = sq(0, 0, twd, th, 14, c["text"], stroke=c["text"], opacity=0.11, stroke_opacity=0.16)
        tile += label(12, 24, lab, c["muted"], 10, spacing=0.9)
        val_sz = 26 if len(val) <= 5 else 22
        r_svg, _ = roll(12, 64, val, val_sz, c["text"], 0.45 + i * 0.05)
        tile += r_svg
        b += anim(tile, "rise", cx, cy)

    decor = hairline_arcs(w - 20, 32, 48, "#FFFFFF", 3, 28, 0.11)
    card(
        "stats.svg",
        w,
        h,
        b,
        f"GitHub stats: {contrib_s} contributions all time",
        c["bg"],
        stroke=c["stroke"],
        decor=decor,
    )


def activity_card(stats: dict) -> None:
    c = ACCENT_CARDS["lime"]
    w, h, p = W["half"], 540, 28
    streak_s = str(stats["streak"])
    longest = stats["longest_streak"]
    active_days = stats["active_days"]
    cal_days = max(1, stats["calendar_days"])
    active_pct = round(active_days / cal_days * 100)

    b = anim(label(p, 42, "Activity · current streak", c["muted"]))
    num_size = 112 if len(streak_s) <= 2 else 88
    r_svg, r_w = roll(p - 4, 148, streak_s, num_size, c["text"])
    b += anim(r_svg)
    nx = p - 4 + r_w + 12
    b += anim(text(nx, 110, "days", 26, c["text"], 800))
    b += anim(text(nx, 136, "in a row", 17, c["muted"], 700))
    b += anim(text(nx, 158, f"12m best: {longest}d", 11.5, c["muted"], mono=True), "fade")

    rx, ry = w - p - 44, 112
    b += anim(
        ring(rx, ry, 42, active_days / cal_days, c["text"], c["track"], 9, 0.4)
        + text(rx, ry + 7, f"{active_pct}%", 20, c["text"], 800, "middle")
        + label(rx, ry + 62, "days active", c["muted"], 10, "middle", spacing=1.0),
        "pop",
    )

    badge_txt = "Consistent Builder"
    badge_w = tw(badge_txt, 18, 800) + 32
    b += anim(
        sq(0, 0, badge_w, 40, 20, c["text"])
        + text(16, 26, badge_txt, 18, c["bg"], 800),
        "pop",
        p,
        196,
    )
    cx_note = p + badge_w + 14
    max_note_w = w - p - cx_note
    b += anim(label(cx_note, 211, "cadence", c["muted"], 10, spacing=1.1), "fade")
    cadence_s = fit_text(f"{active_days} of {cal_days} days active", max_note_w, 12.5, 700)
    b += anim(text(cx_note, 230, cadence_s, 12.5, c["text"], 700), "fade")

    # 53-week real contribution heatmap
    daily = stats["daily"]
    offset = stats["daily_start_weekday"]
    total_cols = max(53, (len(daily) + offset + 6) // 7)
    gap = 2.0
    hw = w - p * 2
    cs = (hw - (total_cols - 1) * gap) / total_cols
    dmax = max(daily) if daily and max(daily) > 0 else 1
    cells = []
    for i, v in enumerate(daily):
        col, row = (i + offset) // 7, (i + offset) % 7
        op = 0.11 if v == 0 else round(0.28 + 0.72 * min(1.0, (v / dmax) ** 0.5), 2)
        cells.append(
            delayed(
                sq(col * (cs + gap), row * (cs + gap), cs, cs, 1.8, c["text"], opacity=op),
                "pop",
                0.35 + (col + row) * 0.008,
            )
        )
    heat_y = 262
    heat_h = 7 * cs + 6 * gap
    b += f'<g transform="translate({p} {heat_y})">{"".join(cells)}</g>'
    cal_caption = fit_text(
        f"{stats['calendar_range']} · real daily contributions",
        hw,
        11.5,
        mono=True,
    )
    b += anim(text(p, heat_y + heat_h + 20, cal_caption, 11.5, c["muted"], mono=True), "fade")

    # Weekday rhythm (Sun-Sat)
    weekday = stats["weekday"]
    day_names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    best = weekday.index(max(weekday))
    w_max = max(weekday) or 1
    b += anim(
        label(p, 358, f"Weekday rhythm · peak {day_names[best]}", c["muted"], 10.5, spacing=1.1),
        "fade",
    )
    bw2 = (hw - 6 * 8) / 7
    by0, bh2 = 376, 110
    for i, v in enumerate(weekday):
        hh = max(4.0, v / w_max * bh2)
        bx = p + i * (bw2 + 8)
        b += delayed(
            sq(bx, by0 + bh2 - hh, bw2, hh, 6, c["text"], opacity=1.0 if i == best else 0.22),
            "grow",
            0.7 + i * 0.04,
        )
        b += text(
            bx + bw2 / 2,
            by0 + bh2 + 18,
            day_names[i],
            11,
            c["text"] if i == best else c["muted"],
            700 if i == best else 500,
            "middle",
            mono=True,
        )

    card(
        "activity.svg",
        w,
        h,
        b,
        f"GitHub activity: {streak_s}-day current streak and contribution heatmap",
        c["bg"],
        stroke=c["stroke"],
    )


def languages_card(stats: dict) -> None:
    langs = stats["langs"]
    top_name, top_pct = langs[0][0], langs[0][1]

    def draw(t: dict, theme: str) -> tuple[str, str]:
        w, h, p = W["full"], 224, 32
        accent = t["accent_text"] if theme == "light" else t["accent"]
        colors = t["langs"]
        total = sum(pct for _, pct in langs) or 100

        b = anim(label(p, 44, "Languages · by code bytes", accent))
        b += anim(
            text(w - p, 44, stats["lang_method"], 11.5, t["faint"], anchor="end", mono=True),
            "fade",
        )
        b += anim(text(p - 2, 114, top_name, 56, t["text"], 800))
        pct_x = p - 2 + tw(top_name, 56, 800) + 14
        b += anim(text(pct_x, 114, f"{top_pct}%", 32, colors[0], 800), "pop")

        by, bw, bh = 136, w - p * 2, 18
        cid = uid("lb")
        x = 0.0
        segs = []
        for i, (_, pct) in enumerate(langs):
            seg_w = pct / total * bw
            col = colors[min(i, len(colors) - 1)]
            gap_cut = 2.0 if i < len(langs) - 1 else 0.0
            segs.append(
                delayed(
                    f'<rect x="{x:.1f}" y="0" width="{max(seg_w-gap_cut, 0):.1f}" '
                    f'height="{bh}" fill="{col}"/>',
                    "sweep",
                    0.35 + i * 0.09,
                )
            )
            x += seg_w
        b += (
            f'<clipPath id="{cid}"><path d="{sq_path(0, 0, bw, bh, bh/2)}"/></clipPath>'
            f'<g transform="translate({p} {by})">{sq(0, 0, bw, bh, bh/2, t["track"])}'
            f'<g clip-path="url(#{cid})">{"".join(segs)}</g></g>'
        )

        lx = float(p)
        ly = 188
        for i, (name, pct) in enumerate(langs):
            col = colors[min(i, len(colors) - 1)]
            pct_s = f"{pct}%"
            item = (
                sq(0, -11, 11, 11, 3.5, col)
                + text(18, 0, name, 13.5, t["text"], 700)
                + text(18 + tw(name, 13.5, 700) + 6, 0, pct_s, 12, t["muted"], mono=True)
            )
            b += anim(item, "rise", lx, ly)
            lx += 18 + tw(name, 13.5, 700) + 6 + tw(pct_s, 12, mono=True) + 28
        return b, ""

    neutral(
        "languages",
        W["full"],
        224,
        draw,
        f"Top languages by code bytes: {top_name} ({top_pct}%)",
    )


def history_card(stats: dict) -> None:
    months = stats["monthly"]
    last_year = stats["last_year"]
    total_all = max(1, stats["contributions"])
    share = round(last_year / total_all * 100)

    def draw(t: dict, theme: str) -> tuple[str, str]:
        w, h, p = W["half"], 376, 28
        line_col = t["accent"]
        accent_txt = t["accent_text"] if theme == "light" else t["accent"]

        b = anim(label(p, 42, f"12-month trend · {stats['monthly_range']}", accent_txt, 10.5, spacing=1.2))
        rolled, _ = roll(p - 3, 122, f"{last_year:,}", 74, t["text"])
        b += anim(rolled)
        b += anim(text(p, 152, "contributions in 12 months", 17, t["text"], 700))
        sub = fit_text(
            f"{share}% of {stats['contributions']:,} all-time (since {stats['since']})",
            w - p * 2,
            12,
            mono=True,
        )
        b += anim(text(p, 176, sub, 12, t["muted"], mono=True))

        # Real cumulative 12-month curve from rolling monthly counts
        cum = []
        running = 0
        for m in months:
            running += m["count"]
            cum.append(running)
        cmax = max(cum) or 1

        gx0, gx1 = float(p), float(w - p)
        gy0, gy1 = 210.0, 326.0
        gw, gh = gx1 - gx0, gy1 - gy0

        # Subtle reference gridlines
        for frac in (0.0, 0.5, 1.0):
            yy = gy0 + gh * frac
            b += (
                f'<line x1="{gx0:.1f}" y1="{yy:.1f}" x2="{gx1:.1f}" y2="{yy:.1f}" '
                f'stroke="{t["track"]}" stroke-width="1" stroke-dasharray="3 4"/>'
            )

        pts = [
            (
                gx0 + (i / (len(cum) - 1)) * gw,
                gy1 - (val / cmax) * gh,
            )
            for i, val in enumerate(cum)
        ]

        # Smooth monotone-ish cubic path clamped to [gy0, gy1]
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        for i in range(1, len(pts)):
            x0, y0 = pts[i - 1]
            x1, y1 = pts[i]
            mx = (x0 + x1) / 2
            d += f"C{mx:.1f} {y0:.1f} {mx:.1f} {y1:.1f} {x1:.1f} {y1:.1f}"

        gid = uid("hist")
        b += (
            f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{line_col}" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="{line_col}" stop-opacity="0"/>'
            f"</linearGradient>"
        )
        b += delayed(
            f'<path d="{d}L{gx1:.1f} {gy1:.1f}L{gx0:.1f} {gy1:.1f}Z" fill="url(#{gid})"/>',
            "fade",
            0.75,
        )
        b += (
            f'<path d="{d}" fill="none" stroke="{line_col}" stroke-width="3" '
            f'stroke-linecap="round" pathLength="1" stroke-dasharray="1" '
            f'class="draw" style="animation-delay:.35s"/>'
        )
        for idx in (0, 5, 10, 11):
            px, py = pts[idx]
            is_end = idx == 11
            b += delayed(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{5.5 if is_end else 3.5}" '
                f'fill="{line_col if is_end else t["surface"]}" '
                f'stroke="{line_col}" stroke-width="2"/>',
                "pop",
                0.6 + idx * 0.03,
            )

        # Bottom axis dates
        b += text(gx0, 348, f"{months[0]['month']} {months[0]['ym'][:4]}", 11, t["faint"], mono=True)
        b += text(
            (gx0 + gx1) / 2,
            348,
            f"{months[5]['month']} {months[5]['ym'][:4]}",
            11,
            t["faint"],
            anchor="middle",
            mono=True,
        )
        b += text(
            gx1,
            348,
            f"{months[-1]['month']} {months[-1]['ym'][:4]}",
            11,
            t["faint"],
            anchor="end",
            mono=True,
        )
        return b, ""

    neutral(
        "history",
        W["half"],
        376,
        draw,
        f"Cumulative GitHub contributions over the last 12 months ({stats['monthly_range']})",
    )


def oss_card(stats: dict) -> None:
    top = stats["top_starred"][:5]

    def draw(t: dict, theme: str) -> tuple[str, str]:
        w, h, p = W["half"], 376, 28
        accent = t["accent_text"] if theme == "light" else t["accent"]
        bar_col = t["accent"]

        b = anim(label(p, 42, f"Public work · since {stats['since']}", accent))

        # 3 clean inline metric tiles
        metrics = [
            ("Public repos", f"{stats['repos']:,}"),
            ("Commits", f"{stats['commits']:,}"),
            ("Pull reqs", f"{stats['prs']:,}"),
        ]
        gap = 10
        mw = (w - p * 2 - gap * 2) / 3
        for i, (lab, val) in enumerate(metrics):
            tx = p + i * (mw + gap)
            tile = (
                sq(0, 0, mw, 68, 12, t["tile"], stroke=t["tile_stroke"])
                + label(12, 22, lab, t["faint"], 10, spacing=0.8)
                + text(12, 52, val, 24, t["text"], 800)
            )
            b += anim(tile, "rise", tx, 56)

        b += anim(label(p, 152, "Most starred · public non-fork", t["faint"], 10.5, spacing=1.1), "fade")
        max_stars = max((item["stars"] for item in top), default=1) or 1
        row_w = w - p * 2
        for i, item in enumerate(top):
            yy = 176 + i * 36
            star_txt = f"★ {item['stars']}"
            name_fitted = fit_text(item["name"], row_w - 54, 13.5, 700)
            row = (
                text(0, 0, name_fitted, 13.5, t["text"], 700)
                + text(row_w, 0, star_txt, 12, t["muted"], 700, "end", mono=True)
                + sq(0, 8, row_w, 5, 2.5, t["track"])
                + delayed(
                    sq(
                        0,
                        8,
                        max(8.0, row_w * (item["stars"] / max_stars)),
                        5,
                        2.5,
                        bar_col,
                        opacity=1.0 if i == 0 else 0.72,
                    ),
                    "sweep",
                    0.45 + i * 0.06,
                )
            )
            b += anim(row, "rise", p, yy)
        return b, ""

    neutral(
        "oss",
        W["half"],
        376,
        draw,
        "Public repositories, commits, pull requests, and most-starred repositories",
    )


# ================= 3. CURRENT FOCUS =================
def now_card() -> None:
    rows = [
        (
            "Next",
            "Incoming IT Infra Intern @ PT PAL",
            "IT Infrastructure Dept · starts 25 Jan 2027",
        ),
        (
            "Building",
            "DayDone — open-source logbook",
            "NestJS, React, Expo & Drive · calendar, tags, export",
        ),
        (
            "Learning",
            "Data analysis & applied ML",
            "Marconi-A2 cooling study & AI4I 2020 EDA",
        ),
    ]

    def draw(t: dict, theme: str) -> tuple[str, str]:
        w, h, p = W["half"], 328, 28
        accent = t["accent_text"] if theme == "light" else t["accent"]
        bar_col = t["accent"]
        x0 = p + 18
        max_w = w - p - x0

        b = anim(sq(p, p, 4, h - p * 2, 2, bar_col), "grow")
        b += anim(label(x0, 42, "Now · Jan 2027", accent))
        b += anim(text(x0, 72, "Current Snapshot", 22, t["text"], 800))

        for i, (k, head, detail) in enumerate(rows):
            y = 104 + i * 68
            c = (
                label(0, 0, k, t["faint"], 10.5, spacing=1.2)
                + text(0, 21, fit_text(head, max_w, 14, 700), 14, t["text"], 700)
                + text(0, 40, fit_text(detail, max_w, 12.5, 400), 12.5, t["muted"])
            )
            b += anim(c, "rise", x0, y)
        return b, ""

    neutral("now", W["half"], 328, draw, "Current snapshot as of January 2027")


def focus_card() -> None:
    w, h, p = W["half"], 328, 28
    b = anim(label(p, 42, "Core focus", INK["accent"]))
    b += anim(text(p, 72, "Three Active Tracks", 22, INK["text"], 800))
    b += anim(
        text(p, 96, "Shipping full-stack apps while growing in infra & data.", 12.5, INK["muted"]),
        "fade",
    )

    tracks = [
        (
            "Full-Stack Engineering",
            "DAILY",
            "TypeScript, React/Next.js, NestJS, Laravel & PHP",
            INK["blue"],
        ),
        (
            "IT Infrastructure",
            "JAN 2027",
            "Incoming @ PT PAL · Linux, Docker, Nginx & systems",
            INK["accent"],
        ),
        (
            "ML & Data Learning",
            "STUDY",
            "Python EDA, ASHRAE + IsoForest & time-series",
            INK["ml"],
        ),
    ]
    tw_box = w - p * 2
    for i, (title_s, tag_s, desc_s, dot_col) in enumerate(tracks):
        y = 114 + i * 64
        tile = (
            sq(0, 0, tw_box, 54, 12, INK["tile"], stroke=INK["tile_stroke"])
            + f'<circle cx="16" cy="21" r="4" fill="{dot_col}"/>'
            + text(28, 25, title_s, 14, INK["text"], 700)
            + label(tw_box - 14, 24, tag_s, dot_col, 10, "end", spacing=1.0)
            + text(28, 43, fit_text(desc_s, tw_box - 42, 12), 12, INK["muted"])
        )
        b += anim(tile, "rise", p, y)

    card(
        "focus.svg",
        w,
        h,
        b,
        "Core focus: Full-Stack Engineering, IT Infrastructure, and ML & Data Learning",
        INK["bg"],
        stroke=INK["stroke"],
    )


# ================= 4. EXPERIENCE & EDUCATION =================
def experience_card() -> None:
    def draw(t: dict, theme: str) -> tuple[str, str]:
        w, h, p = W["half"], 360, 28
        upcoming_col = t["infra_text"]
        b = anim(label(p, 42, "Experience", t["muted"]))
        b += anim(label(w - p, 42, "2026 — 2027", t["faint"], 10.5, "end", spacing=1.1), "fade")

        items = [
            (
                "Incoming IT Infrastructure Intern",
                "PT PAL Indonesia · Surabaya",
                "STARTING 25 JAN 2027 · JAN – JUN 2027",
                True,
                [
                    "IT Division / IT Infrastructure Department",
                    "Upcoming internship track — starts Jan 2027",
                ],
            ),
            (
                "Full Stack Developer Intern",
                "JTV (Jawa Pos Group) · Surabaya",
                "AUG – DEC 2026 · COMPLETED",
                False,
                [
                    "Enterprise ERP — Data Center Ops module",
                    "React/TypeScript frontend & Laravel API",
                ],
            ),
        ]

        tx = p + 26
        max_w = w - p - tx
        y = 84
        tops = []
        for role, org, period, upcoming, bullets in items:
            tops.append(y)
            c = (
                text(tx, 0, fit_text(role, max_w, 16.5, 800), 16.5, t["text"], 800)
                + text(tx, 21, fit_text(org, max_w, 13, 600), 13, t["muted"], 600)
                + label(
                    tx,
                    41,
                    period,
                    upcoming_col if upcoming else t["faint"],
                    10,
                    spacing=0.9,
                )
            )
            for j, line in enumerate(bullets):
                by = 62 + j * 21
                c += f'<circle cx="{tx+3}" cy="{by-4}" r="1.8" fill="{t["faint"]}"/>'
                c += text(tx + 12, by, fit_text(line, max_w - 12, 12.5), 12.5, t["muted"])
            b += anim(c, "rise", 0, y)
            y += 138

        line_x = p + 7
        b += (
            f'<path d="M{line_x} {tops[0]-5}V{tops[-1]-5}" stroke="{t["stroke"]}" '
            f'stroke-width="2" pathLength="1" stroke-dasharray="1" class="draw" '
            f'style="animation-delay:.25s"/>'
        )
        for i, ty in enumerate(tops):
            upcoming = i == 0
            b += delayed(
                f'<circle cx="{line_x}" cy="{ty-5}" r="{6.5 if upcoming else 5}" '
                f'fill="{t["surface"] if upcoming else t["faint"]}" '
                f'stroke="{upcoming_col if upcoming else t["faint"]}" stroke-width="2.2"/>',
                "pop",
                0.3 + i * 0.18,
            )
        return b, ""

    neutral(
        "experience",
        W["half"],
        360,
        draw,
        "Experience: Incoming IT Infrastructure Intern at PT PAL Indonesia and completed Full Stack Intern at JTV",
    )


def education_card() -> None:
    def draw(t: dict, theme: str) -> tuple[str, str]:
        w, h, p = W["half"], 360, 28
        accent = t["accent_text"] if theme == "light" else t["accent"]
        b = anim(label(p, 42, "Education", t["muted"]))
        b += anim(text(p, 96, "Informatics", 38, t["text"], 800))
        b += anim(text(p, 126, 'UPN "Veteran" Jawa Timur', 16, t["muted"], 700))
        b += anim(text(p, 150, "Surabaya, Indonesia · Undergraduate", 12, t["faint"], mono=True))

        chips = [
            "Full-Stack Web",
            "Applied ML",
            "Data Center Ops",
            "IT Infrastructure",
            "Mobile (Expo)",
            "Linux & Docker",
        ]
        x, y = float(p), 178.0
        for chip in chips:
            el, pw = pill(0, 0, chip, t["tile"], t["text"], 11.5, 30, stroke=t["tile_stroke"], pad_x=10)
            if x + pw > w - p + 1:
                x, y = float(p), y + 38
            b += anim(el, "pop", x, y)
            x += pw + 8

        b += f'<line x1="{p}" y1="286" x2="{w-p}" y2="286" stroke="{t["stroke"]}" stroke-width="1"/>'
        b += anim(text(p, 310, "BEM FASILKOM · HIMATIFA", 11.5, t["faint"], mono=True), "fade")
        b += anim(text(p, 332, "Keep learning, keep building.", 14, accent, 800), "fade")
        return b, ""

    neutral(
        "education",
        W["half"],
        360,
        draw,
        'Education: Informatics Undergraduate at UPN "Veteran" Jawa Timur',
    )


def more_pill(name: str, text_s: str, tone: str) -> None:
    def draw(t: dict, theme: str) -> tuple[str, str]:
        w = W["half"]
        if tone == "accent":
            fill_c = t["accent"]
            fg_c = "#FFFFFF" if theme == "light" else INK["bg"]
        else:
            fill_c = t["ml"]
            fg_c = "#FFFFFF" if theme == "light" else INK["bg"]
        twd = tw(text_s, 14, 700)
        x = (w - twd - 36) / 2
        b = anim(text(x, 33, text_s, 14, t["text"], 700))
        b += anim(arrow(x + twd + 10, 15, fill_c, fg_c, 26), "pop")
        return b, ""

    neutral(name, W["half"], 56, draw, text_s, r=28)


# ================= 5. PROJECTS & SHIPPED =================
def header_card(name: str, title: str, note: str, tone: str) -> None:
    def draw(t: dict, theme: str) -> tuple[str, str]:
        w, h, p = W["full"], 72, 32
        bar_col = t["accent"] if tone == "web" else (t["ml"] if tone == "ml" else t["infra"])
        b = anim(sq(p, 24, 6, 24, 3, bar_col), "grow")
        b += anim(text(p + 18, 45, title, 26, t["text"], 800))
        if note:
            b += anim(text(w - p, 42, note, 12, t["faint"], anchor="end", mono=True), "fade")
        return b, ""

    neutral(name, W["full"], 72, draw, title, r=22)


def project_tile(spec: dict, stars: int) -> None:
    def draw(t: dict, theme: str) -> tuple[str, str]:
        w, h, p = W["third"], 224, 20
        max_w = w - p * 2
        if spec["tone"] == "ml":
            pill_bg, pill_fg = t["ml_soft"], t["ml_text"]
        elif theme == "dark":
            pill_bg, pill_fg = t["accent_blue_soft"], t["accent_blue_text"]
        else:
            pill_bg, pill_fg = t["accent_soft"], t["accent_text"]

        cat_pill, _ = pill(0, 0, spec["category"], pill_bg, pill_fg, 10, 24, mono=True, upper=True, pad_x=10)
        b = anim(cat_pill, "fade", p, 20)
        b += anim(arrow(w - p - 28, 18, t["tile"], t["text"], 28, stroke=t["tile_stroke"]), "pop")

        title_s, title_sz = fit_font_size(spec["title"], max_w, 20, 16, 800)
        b += anim(text(p, 84, title_s, title_sz, t["text"], 800))

        for j, line in enumerate(spec["desc"]):
            b += anim(text(p, 112 + j * 21, fit_text(line, max_w, 13), 13, t["muted"]))

        b += f'<line x1="{p}" y1="168" x2="{w-p}" y2="168" stroke="{t["stroke"]}" stroke-width="1"/>'
        star_s = f"★ {stars}" if stars > 0 else ""
        stack_max = max_w - (tw(star_s, 11.5, 700, mono=True) + 12 if star_s else 0)
        b += anim(
            text(p, 196, fit_text(spec["stack"], stack_max, 11.5, mono=True), 11.5, t["faint"], mono=True),
            "fade",
        )
        if star_s:
            b += anim(text(w - p, 196, star_s, 11.5, t["text"], 700, "end", mono=True), "fade")
        return b, ""

    neutral(
        spec["slug"],
        W["third"],
        224,
        draw,
        f"{spec['title']}: {' '.join(spec['desc'])}",
        r=24,
    )


def shipped_tile(slot_idx: int, repo: dict) -> None:
    date_s = format_iso_date(repo["pushed_at"])
    lang = repo["language"]
    stars = int(repo["stars"])

    def draw(t: dict, theme: str) -> tuple[str, str]:
        w, h, p = W["third"], 114, 20
        max_w = w - p * 2
        dot_col = LANG_DOT_COLORS[theme].get(lang, t["ml"])

        b = anim(f'<circle cx="{p+4}" cy="24" r="4" fill="{dot_col}"/>', "pop")
        b += anim(label(p + 15, 28, date_s, t["faint"], 10.5, spacing=1.0), "fade")
        b += anim(arrow(w - p - 24, 14, t["tile"], t["text"], 24, stroke=t["tile_stroke"]), "pop")

        name_s, name_sz = fit_font_size(repo["name"], max_w, 17, 12.5, 800)
        b += anim(text(p, 64, name_s, name_sz, t["text"], 800))

        star_s = f"★ {stars}" if stars > 0 else ""
        lang_max = max_w - (tw(star_s, 11.5, 700, mono=True) + 10 if star_s else 0)
        b += anim(
            text(p, 92, fit_text(lang, lang_max, 11.5, 600, mono=True), 11.5, dot_col, 600, mono=True),
            "fade",
        )
        if star_s:
            b += anim(text(w - p, 92, star_s, 11.5, t["faint"], 700, "end", mono=True), "fade")
        return b, ""

    neutral(
        f"shipped-{slot_idx}",
        W["third"],
        114,
        draw,
        f"Recently shipped repository: {repo['name']} ({lang}, updated {date_s})",
        r=22,
    )


# ================= 6. TECH STACK =================
def stack_card() -> None:
    total_tools = sum(len(items) for _, _, items in STACK_GROUPS)

    def build_for_theme(t: dict, theme: str) -> tuple[str, str, int]:
        w, p = W["full"], 32
        b = anim(text(p, 52, "Tech stack", 26, t["text"], 800))
        b += anim(
            text(w - p, 50, f"{total_tools} tools · verified in active repos", 12, t["faint"], anchor="end", mono=True),
            "fade",
        )

        tone_colors = {
            "web": t["accent_blue"] if theme == "dark" else t["accent"],
            "ml": t["ml"],
            "infra": t["infra"],
        }

        y = 78
        idx = 0
        label_x = p
        chip_start_x = p + 114
        for gname, tone, items in STACK_GROUPS:
            col = tone_colors[tone]
            b += anim(label(label_x, y + 21, gname, col, 10.5, spacing=1.1))
            x = float(chip_start_x)
            row_start_y = y
            for item in items:
                chip_w = tw(item, 12, 700) + 28
                if x + chip_w > w - p + 1:
                    x = float(chip_start_x)
                    y += 42
                chip = (
                    sq(0, 0, chip_w, 34, 9, t["tile"], stroke=t["tile_stroke"])
                    + f'<circle cx="12" cy="17" r="3.6" fill="{col}"/>'
                    + text(22, 21.2, item, 12, t["text"], 700)
                )
                b += f'<g transform="translate({x:.1f} {y})">{delayed(chip, "pop", 0.18 + idx * 0.02)}</g>'
                x += chip_w + 7
                idx += 1
            y += 48 if y == row_start_y else 50

        h = y + 20
        return b, "", h

    for theme_name, t in THEMES.items():
        body, decor, h = build_for_theme(t, theme_name)
        card(
            f"stack-{theme_name}.svg",
            W["full"],
            h,
            body,
            "Tech stack: Build, Data & ML, and Infra & Tools",
            t["surface"],
            stroke=t["stroke"],
            decor=decor,
        )


# ================= 7. CONNECT & FOOTER =================
def social_card(name: str, title_s: str, handle: str, badge_ch: str) -> None:
    def draw(t: dict, _: str) -> tuple[str, str]:
        w, h, d = W["third"], 76, 36
        pad = 16
        b = anim(
            sq(pad, (h - d) / 2, d, d, 11, t["text"])
            + text(pad + d / 2, h / 2 + 5.5, badge_ch, 15, t["surface"], 800, "middle"),
            "pop",
        )
        tx = pad + d + 11
        max_w = w - tx - 14
        b += anim(text(tx, 34, title_s, 15.5, t["text"], 800))
        handle_s, handle_sz = fit_font_size(handle, max_w, 11.0, 10.0, 400, mono=True)
        b += anim(
            text(tx, 53, handle_s, handle_sz, t["faint"], mono=True),
            "fade",
        )
        return b, ""

    neutral(name, W["third"], 76, draw, f"{title_s}: {handle}", r=22)


def footer_card() -> None:
    w, h, p = W["full"], 248, 36
    b = anim(label(p, 48, "Let's connect", INK["accent"], 11.5, spacing=1.6))
    b += anim(text(p - 2, 114, "Let's build something", 52, INK["text"], 800))
    b += anim(text(p - 2, 166, "together.", 52, INK["accent"], 800))
    b += anim(
        text(p, 214, "malfrmnsyhh-portfolio.vercel.app · Surabaya, Indonesia", 12, INK["muted"], mono=True),
        "fade",
    )
    b += anim(
        text(w - p, 214, "Keep learning, keep building", 11.5, INK["faint"], anchor="end", mono=True),
        "fade",
    )
    decor = (
        arch_grid(w - 260, 0, 260, h, 36, "#FFFFFF", 0.045)
        + hairline_arcs(w - 36, 56, 56, INK["accent"], 3, 38, 0.12)
    )
    card(
        "footer.svg",
        w,
        h,
        b,
        "Let's build something together",
        INK["bg"],
        stroke=INK["stroke"],
        decor=decor,
    )


def sync_readme_shipped(readme_path: Path, recent_repos: list[dict]) -> bool:
    """Keep the dynamic Recently Shipped links in README.md aligned with shipped-1..6 SVGs."""
    if not readme_path.exists():
        return False
    content = readme_path.read_text(encoding="utf-8")
    start_marker = "<!-- SHIPPED:START -->"
    end_marker = "<!-- SHIPPED:END -->"
    if start_marker not in content or end_marker not in content:
        return False

    tiles = []
    for idx, repo in enumerate(recent_repos[:6], start=1):
        url = escape(repo["url"], quote=True)
        alt = escape(f"Recently shipped repository: {repo['name']}", quote=True)
        tiles.append(
            f'<a href="{url}"><picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="profile/cards/shipped-{idx}-dark.svg">'
            f'<img src="profile/cards/shipped-{idx}-light.svg" alt="{alt}" width="33.33%">'
            f"</picture></a>"
        )
    replacement = f"{start_marker}{''.join(tiles)}{end_marker}"
    updated = re.sub(
        rf"{re.escape(start_marker)}.*?{re.escape(end_marker)}",
        lambda _: replacement,
        content,
        flags=re.DOTALL,
    )
    if updated != content:
        readme_path.write_text(updated, encoding="utf-8", newline="\n")
        return True
    return False


def generate_all(stats_path: Path, out_dir: Path, update_readme: bool = True) -> list[str]:
    global _out_dir
    stats = load_stats(stats_path)
    _out_dir = out_dir
    _out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Identity
    hero()

    # 2. Activity proof
    stats_card(stats)
    activity_card(stats)
    languages_card(stats)
    history_card(stats)
    oss_card(stats)

    # 3. Current focus
    now_card()
    focus_card()

    # 4. Experience & education
    experience_card()
    education_card()
    more_pill("more-linkedin", "Full experience on LinkedIn", "accent")
    more_pill("more-portfolio", "Explore full portfolio", "ml")

    # 5. Featured projects & recently shipped
    header_card("h-projects", "Featured projects", "verified public repositories", "web")
    featured_meta = stats["featured_meta"]
    for spec in FEATURED_PROJECTS:
        meta = featured_meta.get(spec["repo"], {})
        stars = int(meta.get("stars", 0))
        project_tile(spec, stars)

    header_card("h-shipped", "Recently shipped", "latest public pushes · synced via GitHub API", "ml")
    for idx, repo in enumerate(stats["recent_repos"][:6], start=1):
        shipped_tile(idx, repo)

    # 6. Tech stack
    stack_card()

    # 7. Connect & footer
    header_card("h-connect", "Connect", "portfolio, linkedin & github", "web")
    social_card("social-website", "Portfolio", "malfrmnsyhh-portfolio.vercel.app", "P")
    social_card("social-linkedin", "LinkedIn", "in/akmal-firmansyah", "in")
    social_card("social-github", "GitHub", "@Malfrmnsyhh", "GH")
    footer_card()

    if update_readme:
        sync_readme_shipped(README_PATH, stats["recent_repos"])

    return sorted(p.name for p in _out_dir.glob("*.svg"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate GitHub profile SVG cards.")
    parser.add_argument("--stats", type=Path, default=DEFAULT_STATS, help="Path to stats.json")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output directory for SVGs")
    parser.add_argument("--no-readme", action="store_true", help="Do not sync README.md shipped block")
    args = parser.parse_args(argv)

    try:
        written = generate_all(args.stats, args.out, update_readme=not args.no_readme)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"generated {len(written)} cards in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
