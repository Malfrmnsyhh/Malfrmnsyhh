#!/usr/bin/env python3
"""Generate original SVG cards for Muhammad Akmal Firmansyah's GitHub profile.
Edit the text below, then run: python3 profile/generate_cards.py
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "cards"
OUT.mkdir(parents=True, exist_ok=True)

BG, BORDER, TEXT, MUTED = "#0D1117", "#30363D", "#E6EDF3", "#8B949E"
ACCENT, LIME = "#A78BFA", "#CDF564"
FONT = "'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif"


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{BG}" stroke="{BORDER}"/>'
            f'{body}</svg>')


def text(x, y, s, size=28, fill=TEXT, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')


def pill(x, y, s):
    w = 26 + len(s) * 13
    return (f'<rect x="{x}" y="{y}" width="{w}" height="42" rx="21" fill="none" stroke="{ACCENT}"/>'
            + text(x + w / 2, y + 28, s, 20, ACCENT, 600, "middle")), w


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print("wrote", name)


# Hero
body = text(56, 82, "MUHAMMAD AKMAL FIRMANSYAH", 30, LIME, 700)
body += text(56, 152, "Full-Stack Developer", 64, TEXT, 800)
body += text(56, 208, "Building intelligent & scalable systems", 34, MUTED)
body += text(56, 262, "Informatics @ UPNVJT  ·  Full Stack Intern @ JTV  ·  Surabaya, Indonesia", 25, MUTED)
x = 56
for label in ["TypeScript", "React", "NestJS", "Python", "AI / ML"]:
    p, w = pill(x, 292, label)
    body += p
    x += w + 16
body += f'<circle cx="1085" cy="105" r="52" fill="none" stroke="{ACCENT}" stroke-width="3"/>'
body += text(1085, 122, "MA", 44, ACCENT, 800, "middle")
save("hero.svg", svg(1200, 380, body))


def section(name, title):
    save(name, svg(1200, 92, text(40, 60, title, 36, TEXT, 800)
                   + f'<rect x="40" y="72" width="90" height="5" rx="2" fill="{LIME}"/>'))


section("h-now.svg", "What I'm doing now")
section("h-projects.svg", "Featured projects")
section("h-stack.svg", "Tech stack")
section("h-connect.svg", "Connect")

# Now
lines = [
    ("Internship", "Full Stack Intern @ JTV — ERP DC Ops & CMS JCP"),
    ("Building", "DayDone — cross-platform logbook + AI generator"),
    ("Researching", "Real-time football analytics — YOLO, off-ball, xG"),
    ("Exploring", "AI agents (9Router, Hermes) & computer vision"),
]
body = ""
y = 72
for k, v in lines:
    body += text(48, y, k.upper(), 21, LIME, 700)
    body += text(300, y, v, 24, TEXT)
    y += 62
save("now.svg", svg(1200, 300, body))


def project(name, title, desc, stack):
    body = text(40, 66, title, 36, TEXT, 800)
    y = 118
    for line in desc:
        body += text(40, y, line, 25, MUTED)
        y += 38
    body += text(40, 238, stack, 22, ACCENT, 600)
    save(name, svg(590, 270, body))


project("project-daydone.svg", "DayDone",
        ["Internship logbook for web & mobile.", "Photos stay in each user's Google Drive;", "AI generates structured daily entries."],
        "NestJS · React · React Native · Prisma")
project("project-sipandu.svg", "Si-Pandu",
        ["Waste-bank, citizen savings & PKK", "cash-book system with 3-role RBAC,", "atomic accounting and Excel export."],
        "Next.js 15 · TypeScript · Prisma · Docker")
project("project-football.svg", "Football Analytics",
        ["Real-time computer-vision pipeline", "mapping player positions and analyzing", "off-the-ball movement vs. xG."],
        "YOLO · OpenCV · PyTorch · Python")
project("project-ann.svg", "Rice Price Prediction",
        ["Forecasting East Java medium rice", "price fluctuations with an ANN", "backpropagation model + dashboard."],
        "Python · scikit-learn · Streamlit")

# Stack
rows = [
    ("Languages", "TypeScript · JavaScript · Python · PHP · Java · Go · C/C++"),
    ("Frontend", "React · Next.js · Tailwind CSS · Bootstrap · Figma"),
    ("Backend", "NestJS · Node.js · Express · Laravel · FastAPI · Gin / Fiber"),
    ("Data & AI", "PostgreSQL · MySQL · Supabase · Redis · TensorFlow · PyTorch"),
    ("Infra", "Linux · Ubuntu Server · Nginx · Docker · Vercel · Railway · GCP"),
    ("Exploring", "AI Agents · Computer Vision · Flutter / Kotlin · Solidity"),
]
body = ""
y = 66
for k, v in rows:
    body += text(48, y, k.upper(), 21, LIME, 700)
    body += text(300, y, v, 24, TEXT)
    y += 56
save("stack.svg", svg(1200, 390, body))

# Footer
body = text(600, 84, "Keep learning, keep building!", 40, TEXT, 800, "middle")
body += text(600, 136, "Open to collaboration on full-stack, backend, and applied AI projects.", 26, MUTED, 400, "middle")
save("footer.svg", svg(1200, 180, body))
