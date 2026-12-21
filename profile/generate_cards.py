#!/usr/bin/env python3
"""Generate bold SVG profile cards for Muhammad Akmal Firmansyah (Malfrmnsyhh).

Stats snapshot: 2026-12-21 (GitHub API + streak-stats).
Edit the numbers/text below, then run: python3 profile/generate_cards.py
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "cards"
OUT.mkdir(parents=True, exist_ok=True)

BLACK, WHITE, LIME, PURPLE, PINK = "#0A0A0A", "#FFFFFF", "#CDF564", "#4100F5", "#FF8FAB"
FONT = "'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif"
MONO = "'Consolas', 'SF Mono', monospace"

STATS = {
    "contributions": "1,845", "commits": "964", "prs": "18",
    "repos": "33", "followers": "12", "streak": "66", "since": "2024",
}


def svg(w, h, body, bg=BLACK):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">'
            f'<clipPath id="r"><rect width="{w}" height="{h}" rx="28"/></clipPath>'
            f'<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</g></svg>')


def text(x, y, s, size=28, fill=WHITE, weight=400, anchor="start", font=FONT, spacing=None):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{ls}>{escape(s)}</text>')


def pill(x, y, s, bg, fg, size=21):
    w = 44 + len(s) * (size * 0.58)
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="46" rx="23" fill="{bg}"/>'
            + text(x + w / 2, y + 31, s, size, fg, 700, "middle")), w


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print("wrote", name)


# ---------- HERO ----------
b = f'<circle cx="1010" cy="215" r="165" fill="{LIME}"/>'
b += f'<circle cx="1010" cy="215" r="215" fill="none" stroke="{PURPLE}" stroke-width="2" opacity="0.7"/>'
b += f'<circle cx="1010" cy="215" r="262" fill="none" stroke="{PURPLE}" stroke-width="2" opacity="0.45"/>'
b += f'<rect x="790" y="330" width="150" height="150" rx="26" fill="{PURPLE}" transform="rotate(-8 865 405)"/>'
b += f'<path d="M1200 520 L1200 330 Q1040 330 1010 520 Z" fill="{PINK}"/>'
b += text(1085, 455, "✦", 64, WHITE, 400, "middle")
p, _ = pill(880, 42, "● OPEN TO COLLABORATION", LIME, BLACK, 19)
b += p
b += text(56, 84, "GITHUB.COM/MALFRMNSYHH", 22, LIME, 700, font=MONO, spacing=3)
b += text(52, 196, "Muhammad Akmal", 96, WHITE, 800)
b += text(52, 296, "Firmansyah", 96, LIME, 800)
b += text(56, 356, "Full-Stack Developer", 36, WHITE, 700)
b += text(56, 398, "TypeScript backends, React frontends, and applied AI.", 27, "#C9C9C9")
x = 56
for label in ["Full Stack Intern @ JTV", "Informatics @ UPNVJT"]:
    p, w = pill(x, 428, label, "#1E1E1E", WHITE)
    b += p
    x += w + 14
b += text(56, 532, "Surabaya, Indonesia  ·  malfrmnsyhh-portfolio.vercel.app", 22, "#C9C9C9", font=MONO)
save("hero.svg", svg(1200, 580, b))

# ---------- STATS (purple) ----------
b = text(48, 70, f"GITHUB · SINCE {STATS['since']}", 21, LIME, 700, font=MONO, spacing=3)
b += text(44, 215, STATS["contributions"], 150, WHITE, 800)
b += text(50, 268, "contributions, all time", 34, WHITE, 600)
b += text(50, 312, "and counting — shipping almost every day.", 24, "#D6C9FF")
b += text(505, 150, "✦", 54, LIME, 400, "middle")
tiles = [("COMMITS", STATS["commits"]), ("PULL REQUESTS", STATS["prs"]),
         ("PUBLIC REPOS", STATS["repos"]), ("FOLLOWERS", STATS["followers"])]
for i, (k, v) in enumerate(tiles):
    tx, ty = 48 + (i % 2) * 258, 356 + (i // 2) * 158
    b += f'<rect x="{tx}" y="{ty}" width="242" height="142" rx="20" fill="#FFFFFF" opacity="0.14"/>'
    b += text(tx + 26, ty + 52, k, 19, "#D6C9FF", 700, font=MONO, spacing=2)
    b += text(tx + 24, ty + 116, v, 58, WHITE, 800)
save("stats.svg", svg(590, 720, b, PURPLE))

# ---------- STREAK (lime) ----------
b = text(48, 70, "STREAK · CURRENT", 21, BLACK, 700, font=MONO, spacing=3)
b += text(44, 225, STATS["streak"], 170, BLACK, 800)
b += text(268, 160, "days", 44, BLACK, 800)
b += text(268, 208, "in a row.", 36, BLACK, 600)
b += f'<circle cx="492" cy="150" r="62" fill="none" stroke="{BLACK}" stroke-width="14" stroke-dasharray="340 390" transform="rotate(-90 492 150)"/>'
b += text(492, 162, "66", 40, BLACK, 800, "middle")
b += text(492, 245, "LONGEST TOO", 17, BLACK, 700, "middle", MONO, 2)
p, _ = pill(48, 268, "Always Building", BLACK, LIME, 30)
b += p
b += text(48, 372, "CODING PERSONALITY", 19, BLACK, 700, font=MONO, spacing=2)
b += text(48, 410, "Oct 17 – Dec 21, 2026 · still going", 26, BLACK, 600)
for i in range(66):
    cx, cy = 58 + (i % 15) * 34, 462 + (i // 15) * 34
    b += f'<circle cx="{cx}" cy="{cy}" r="9" fill="{BLACK}"/>'
b += text(48, 680, "one dot per day of the streak", 20, BLACK, 400, font=MONO)
save("streak.svg", svg(590, 720, b, LIME))


def section(name, title):
    save(name, svg(1200, 104, text(44, 68, title, 42, WHITE, 800)
                   + f'<rect x="46" y="82" width="110" height="7" rx="3" fill="{LIME}"/>'
                   + text(1156, 68, "✦", 40, PINK, 400, "end")))


section("h-now.svg", "What I'm doing now")
section("h-projects.svg", "Featured projects")
section("h-stack.svg", "Tech stack")
section("h-connect.svg", "Connect")

# ---------- NOW ----------
lines = [
    ("INTERNSHIP", "Full Stack Intern @ JTV — ERP Data Center Ops & CMS JCP"),
    ("BUILDING", "DayDone — cross-platform internship logbook + AI generator"),
    ("RESEARCHING", "Real-time football analytics — YOLO tracking, off-ball, xG"),
    ("EXPLORING", "AI agents (9Router, Hermes) & computer vision"),
]
b, y = "", 84
for k, v in lines:
    b += text(52, y, k, 21, LIME, 700, font=MONO, spacing=2)
    b += text(320, y, v, 27, WHITE, 600)
    y += 68
save("now.svg", svg(1200, 340, b))

# ---------- PROJECTS ----------
def project(name, title, desc, stack, bg, fg, sub):
    b = text(44, 80, title, 44, fg, 800)
    b += text(546, 76, "↗", 40, fg, 700, "end")
    y = 138
    for line in desc:
        b += text(44, y, line, 27, sub, 500)
        y += 40
    p, _ = pill(44, 252, stack, BLACK if bg != BLACK else LIME,
                LIME if bg != BLACK else BLACK, 19)
    save(name, svg(590, 340, b + p, bg))


project("project-daydone.svg", "DayDone",
        ["Internship logbook for web & mobile.", "Photos stay in each user's Google Drive;", "AI writes the structured daily entry."],
        "NestJS · React · React Native", PURPLE, WHITE, "#E4DBFF")
project("project-sipandu.svg", "Si-Pandu",
        ["Waste-bank, citizen savings & PKK", "cash-book system: 3-role RBAC, atomic", "accounting, Excel export."],
        "Next.js 15 · Prisma · Docker", LIME, BLACK, "#2A3305")
project("project-football.svg", "Football Analytics",
        ["Real-time computer-vision pipeline", "mapping player positions, analyzing", "off-the-ball movement vs. xG."],
        "YOLO · OpenCV · PyTorch", BLACK, WHITE, "#C9C9C9")
project("project-ann.svg", "Rice Price Prediction",
        ["Forecasting East Java medium rice", "prices with an ANN backpropagation", "model and an interactive dashboard."],
        "Python · scikit-learn · Streamlit", PINK, BLACK, "#4A1220")

# ---------- STACK ----------
rows = [
    ("LANGUAGES", "TypeScript · JavaScript · Python · PHP · Java · Go"),
    ("FRONTEND", "React · Next.js · Tailwind CSS · Bootstrap · Figma"),
    ("BACKEND", "NestJS · Node.js · Express · Laravel · FastAPI"),
    ("DATA & AI", "PostgreSQL · MySQL · Supabase · Redis · PyTorch"),
    ("INFRA", "Linux · Ubuntu Server · Nginx · Docker · Vercel · GCP"),
    ("EXPLORING", "AI Agents · Computer Vision · Flutter · Solidity"),
]
b, y = "", 78
for k, v in rows:
    b += text(52, y, k, 21, LIME, 700, font=MONO, spacing=2)
    b += text(320, y, v, 27, WHITE, 600)
    y += 62
save("stack.svg", svg(1200, 430, b))

# ---------- FOOTER ----------
b = f'<circle cx="110" cy="105" r="72" fill="{PURPLE}"/>'
b += f'<path d="M1200 210 L1200 90 Q1090 90 1070 210 Z" fill="{PINK}"/>'
b += text(600, 102, "Keep learning, keep building!", 46, WHITE, 800, "middle")
b += text(600, 156, "Open to collaboration on full-stack, backend & applied AI.", 26, "#C9C9C9", 400, "middle")
save("footer.svg", svg(1200, 210, b))
