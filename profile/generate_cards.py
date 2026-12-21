#!/usr/bin/env python3
"""Animated SVG tile system for Muhammad Akmal Firmansyah's GitHub profile.

Design language (studied from ilramdhan/ilramdhan, implemented from scratch):
- 900-unit row: full=900, half=450, third=300, quarter=225.
- Every tile carries 8px transparent gutter, so adjacent tiles get an even
  16px gap with no HTML spacing (widths: 100 / 50 / 33.33 / 25 %).
- Concentric radii: card 36 -> tile 16 -> chip 6, drawn as squircles.
- Loud saturated cards (same in both themes) alternate with calm neutral
  cards that ship light+dark variants and follow the GitHub theme.
- Motion is CSS-only, played once, disabled by prefers-reduced-motion:
  staggered rise/fade/pop/spin/drift, odometer digit rolls, bar grow,
  segment sweep, ring/line draw, heatmap cascade, pulsing status dot,
  name shimmer, gentle float on hero shapes.
Stats snapshot: 2026-12-21. Edit DATA, run: python3 profile/generate_cards.py
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "cards"
OUT.mkdir(parents=True, exist_ok=True)

PAL = dict(ink="#121212", paper="#F4F1EA", blue="#4100F5", lime="#CDF564",
           pink="#F573A0", orange="#FF6B3D", violet="#6D3BFF",
           lavender="#C9B8FF", teal="#2DD4BF")
THEMES = {
    "light": dict(surface="#F5F4F0", stroke="#E6E3DC", tile="#FFFFFF",
                  text="#121212", muted="#55534E", faint="#8A877F", track="#E6E3DC"),
    "dark": dict(surface="#161616", stroke="#2A2A2A", tile="#1F1F1F",
                 text="#F4F1EA", muted="#A8A59E", faint="#77746E", track="#2E2E2E"),
}
CYCLE = [PAL["lime"], PAL["blue"], PAL["pink"], PAL["orange"], PAL["violet"], PAL["teal"]]
GUTTER = 8
W = dict(full=884, half=434, third=284, quarter=209)
DISPLAY = "'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif"
MONO = "'Consolas', 'SF Mono', monospace"

DATA = dict(contributions="1,858", last_year="1,838", commits="964", prs="18",
            repos="33", followers="12", following="6", streak=66, since="2024")

# Real daily contributions, 2025-12-31..2026-12-21 (356 days, sum 1,838)
DAILY = [0, 0, 0, 0, 0, 0, 5, 0, 8, 0, 2, 2, 0, 0, 0, 3, 0, 3, 0, 6, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 2, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 12, 2, 6, 3, 0, 0, 0, 0, 0, 2, 0, 4, 0, 0, 1, 0, 1, 7, 6, 0, 0, 0, 2, 2, 1, 5, 20, 14, 2, 1, 0, 0, 0, 0, 2, 4, 3, 0, 2, 4, 3, 15, 8, 2, 0, 0, 1, 0, 0, 10, 1, 3, 2, 11, 13, 9, 3, 2, 6, 1, 1, 2, 4, 2, 3, 0, 6, 5, 10, 5, 7, 2, 1, 1, 0, 4, 5, 8, 2, 4, 2, 0, 4, 8, 2, 0, 0, 1, 0, 0, 0, 0, 0, 0, 3, 2, 6, 2, 3, 2, 1, 1, 2, 2, 3, 3, 4, 0, 7, 3, 4, 3, 2, 1, 0, 5, 8, 9, 11, 6, 7, 3, 7, 2, 1, 0, 3, 0, 0, 6, 5, 2, 6, 2, 8, 9, 3, 0, 7, 7, 6, 9, 5, 0, 22, 2, 5, 5, 0, 0, 16, 20, 8, 15, 6, 3, 19, 0, 12, 6, 39, 5, 4, 11, 6, 9, 19, 27, 16, 38, 2, 1, 1, 2, 21, 39, 12, 16, 5, 1, 1, 22, 63, 13, 1, 1, 26, 1, 74, 32, 45, 7, 11, 18, 16, 15, 5, 27, 6, 1, 38, 1, 16, 7, 19, 22, 6, 73, 32, 40, 21, 32, 9, 3, 30, 22, 20, 11, 13, 4, 4, 3, 25, 72]

CSS = """
.rise{animation:rise .7s cubic-bezier(.2,.8,.2,1) both}
.fade{animation:fade .8s ease-out both}
.pop{transform-box:fill-box;transform-origin:center;animation:pop .7s cubic-bezier(.3,1.35,.5,1) both}
.spin{transform-box:fill-box;transform-origin:center;animation:spin .9s cubic-bezier(.2,.8,.2,1) both}
.drift{animation:drift .9s cubic-bezier(.2,.8,.2,1) both}
.grow{transform-box:fill-box;transform-origin:bottom;animation:grow .75s cubic-bezier(.2,.8,.2,1) both}
.sweep{transform-box:fill-box;transform-origin:left;animation:sweep .9s cubic-bezier(.2,.8,.2,1) both}
.roll{animation:roll .9s cubic-bezier(.16,1,.3,1) both}
.draw{animation:draw .9s cubic-bezier(.45,0,.2,1) both}
.ring{animation:ring .9s cubic-bezier(.2,.8,.2,1) both}
.float{animation:float 7s ease-in-out infinite alternate}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-out infinite}
.shine{animation:shine 1.1s cubic-bezier(.4,0,.2,1) both}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes pop{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:none}}
@keyframes spin{from{opacity:0;transform:rotate(-40deg) scale(.6)}to{opacity:1;transform:none}}
@keyframes drift{from{opacity:0;transform:translate(24px,-16px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleY(0)}to{transform:none}}
@keyframes sweep{from{transform:scaleX(0)}to{transform:none}}
@keyframes roll{from{transform:translateY(var(--from))}to{transform:none}}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes ring{from{stroke-dashoffset:var(--p)}to{stroke-dashoffset:0}}
@keyframes float{from{transform:translate(0,0)}to{transform:translate(6px,-8px)}}
@keyframes pulse{0%{opacity:.6;transform:scale(1)}70%,100%{opacity:0;transform:scale(2.6)}}
@keyframes shine{from{transform:translateX(0)}to{transform:translateX(var(--to))}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

_step = 0
_uid = 0


def uid(p):
    global _uid
    _uid += 1
    return f"{p}{_uid}"


def tw(s, size, weight=400, mono=False):
    f = 0.60 if mono else (0.60 if weight >= 700 else 0.53)
    return len(str(s)) * size * f


def text(x, y, s, size=14, fill="#121212", weight=400, anchor="start", mono=False, spacing=None):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    ta = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO if mono else DISPLAY}" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}"{ta}{ls}>{escape(str(s))}</text>')


def label(x, y, s, fill, size=11, anchor="start"):
    return text(x, y, str(s).upper(), size, fill, 700, anchor, mono=True, spacing=1.6)


def sq_path(x, y, w, h, r):
    if r >= min(w, h) / 2 - 0.01:
        c = min(w, h) / 2
        if w >= h:
            return (f"M{x+c:.1f} {y:.1f}H{x+w-c:.1f}A{c:.1f} {c:.1f} 0 0 1 {x+w-c:.1f} {y+h:.1f}"
                    f"H{x+c:.1f}A{c:.1f} {c:.1f} 0 0 1 {x+c:.1f} {y:.1f}Z")
        return (f"M{x:.1f} {y+c:.1f}A{c:.1f} {c:.1f} 0 0 1 {x+w:.1f} {y+c:.1f}"
                f"V{y+h-c:.1f}A{c:.1f} {c:.1f} 0 0 1 {x:.1f} {y+h-c:.1f}Z")
    a = min(r * 1.25, w / 2, h / 2)
    k = a * 0.09
    X, Y = x + w, y + h
    return (f"M{x+a:.1f} {y:.1f}H{X-a:.1f}C{X-k:.1f} {y:.1f} {X:.1f} {y+k:.1f} {X:.1f} {y+a:.1f}"
            f"V{Y-a:.1f}C{X:.1f} {Y-k:.1f} {X-k:.1f} {Y:.1f} {X-a:.1f} {Y:.1f}"
            f"H{x+a:.1f}C{x+k:.1f} {Y:.1f} {x:.1f} {Y-k:.1f} {x:.1f} {Y-a:.1f}"
            f"V{y+a:.1f}C{x:.1f} {y+k:.1f} {x+k:.1f} {y:.1f} {x+a:.1f} {y:.1f}Z")


def sq(x, y, w, h, r=16, fill="none", stroke=None, opacity=None):
    st = f' stroke="{stroke}"' if stroke else ""
    op = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return f'<path d="{sq_path(x, y, w, h, r)}" fill="{fill}"{st}{op}/>'


def anim(content, kind="rise", tx=0, ty=0, extra=0):
    global _step
    d = _step * 0.06 + extra
    _step += 1
    inner = f'<g class="{kind}" style="animation-delay:{d:.2f}s">{content}</g>'
    return f'<g transform="translate({tx:.1f} {ty:.1f})">{inner}</g>' if tx or ty else inner


def delayed(content, kind, delay):
    return f'<g class="{kind}" style="animation-delay:{delay:.2f}s">{content}</g>'


def deco(content, kind="pop", delay=0, float_=False):
    inner = f'<g class="float" style="animation-delay:{delay+1:.2f}s">{content}</g>' if float_ else content
    return delayed(inner, kind, delay)


def roll(x, y, s, size, fill, delay=0.25):
    s = str(s)
    total = sum(size * (0.556 if c.isdigit() else 0.32) for c in s)
    L = size * 1.15
    cid = uid("dr")
    out = (f'<clipPath id="{cid}"><rect x="{x-size*0.1:.1f}" y="{y-size*0.86:.1f}" '
           f'width="{total+size*0.2:.1f}" height="{size*1.06:.1f}"/></clipPath>'
           f'<g clip-path="url(#{cid})">')
    cx, di = x, 0
    for ch in s:
        cw = size * (0.556 if ch.isdigit() else 0.32)
        if ch.isdigit():
            d = int(ch)
            strip = "".join(text(cx + cw / 2, y + (k - d) * L, k, size, fill, 800, "middle")
                            for k in range(10))
            out += (f'<g class="roll" style="--from:{d*L:.0f}px;'
                    f'animation-delay:{delay+di*0.07:.2f}s">{strip}</g>')
            di += 1
        else:
            out += text(cx, y, ch, size, fill, 800)
        cx += cw
    return out + "</g>"


def ring(cx, cy, r, pct, color, track, sw=10, delay=0.45):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{track}" stroke-width="{sw}"/>'
            f'<g transform="rotate(-90 {cx} {cy})"><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" pathLength="1" '
            f'stroke-dasharray="{pct:.2f} 1" class="ring" '
            f'style="--p:{pct:.2f};animation-delay:{delay:.2f}s"/></g>')


def pill(x, y, s, fill, color, size=12.5, h=30, mono=False, upper=False):
    label_s = s.upper() if upper else s
    w = tw(label_s, size, 700, mono) + 28
    return sq(x, y, w, h, h / 2, fill) + text(x + 14, y + h / 2 + size * 0.36,
                                               label_s, size, color, 700, mono=mono), w


def arrow(x, y, fill, color, s=28):
    c, a = s / 2, s * 0.18
    return (sq(x, y, s, s, s / 2, fill) +
            f'<path d="M{x+c-a:.1f} {y+c+a:.1f}L{x+c+a:.1f} {y+c-a:.1f}'
            f'M{x+c-a*0.6:.1f} {y+c-a:.1f}H{x+c+a:.1f}V{y+c+a*0.6:.1f}" fill="none" '
            f'stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')


# --- decorative shapes ---
def blob(cx, cy, r, color, opacity=0.55):
    fid = uid("bl")
    return (f'<filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%">'
            f'<feGaussianBlur stdDeviation="{r*0.45:.0f}"/></filter>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" fill-opacity="{opacity}" filter="url(#{fid})"/>')


def grain(w, h, o=0.06):
    fid = uid("gr")
    return (f'<filter id="{fid}"><feTurbulence type="fractalNoise" baseFrequency=".9" '
            f'numOctaves="2" seed="3" stitchTiles="stitch"/>'
            f'<feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1.2 -0.25"/></filter>'
            f'<rect width="{w}" height="{h}" filter="url(#{fid})" opacity="{o}"/>')


def sparkle(cx, cy, r, color):
    k = r * 0.22
    return (f'<path d="M{cx} {cy-r}C{cx+k:.1f} {cy-k:.1f} {cx+k:.1f} {cy-k:.1f} {cx+r} {cy}'
            f'C{cx+k:.1f} {cy+k:.1f} {cx+k:.1f} {cy+k:.1f} {cx} {cy+r}'
            f'C{cx-k:.1f} {cy+k:.1f} {cx-k:.1f} {cy+k:.1f} {cx-r} {cy}'
            f'C{cx-k:.1f} {cy-k:.1f} {cx-k:.1f} {cy-k:.1f} {cx} {cy-r}Z" fill="{color}"/>')


def rings(cx, cy, r, color, n=3, gap=16, sw=1.2, o=0.18):
    return "".join(f'<circle cx="{cx}" cy="{cy}" r="{r+i*gap}" fill="none" stroke="{color}" '
                   f'stroke-width="{sw}" stroke-opacity="{o}"/>' for i in range(n))


def squiggle(x, y, w, amp, color, waves=5, sw=5, o=1):
    step = w / (waves * 2)
    d = f"M{x} {y}" + "".join(f"q{step/2:.1f} {amp if i % 2 else -amp} {step:.1f} 0"
                               for i in range(waves * 2))
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-opacity="{o}"/>')


def dots(x, y, cols, rows, gap, color, r=2, o=0.4):
    d = "".join(f"M{x+i*gap} {y+j*gap}h0" for i in range(cols) for j in range(rows))
    return (f'<path d="{d}" stroke="{color}" stroke-width="{r*2}" '
            f'stroke-linecap="round" stroke-opacity="{o}"/>')


def wedge(cx, cy, r, color):
    return f'<path d="M{cx} {cy}L{cx-r} {cy}A{r} {r} 0 0 1 {cx} {cy-r}Z" fill="{color}"/>'


def capsule(cx, cy, w, h, angle, color):
    return f'<g transform="rotate({angle} {cx} {cy})">{sq(cx-w/2, cy-h/2, w, h, h/2, color)}</g>'


def block(cx, cy, s, angle, color):
    return f'<g transform="rotate({angle} {cx} {cy})">{sq(cx-s/2, cy-s/2, s, s, 24, color)}</g>'


def card(name, w, h, body, title, bg, stroke=None, decor="", r=36):
    global _step, _uid
    Wd, Hd = w + GUTTER * 2, h + GUTTER * 2
    path = sq_path(0, 0, w, h, r)
    st = f' stroke="{stroke}"' if stroke else ""
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" '
           f'viewBox="0 0 {Wd} {Hd}" role="img" aria-label="{escape(title)}">'
           f'<title>{escape(title)}</title><style>{CSS}</style>'
           f'<defs><clipPath id="card"><path d="{path}"/></clipPath></defs>'
           f'<g transform="translate({GUTTER} {GUTTER})">'
           f'<path d="{path}" fill="{bg}"{st}/>'
           f'<g clip-path="url(#card)">{decor}</g>{body}</g></svg>')
    (OUT / name).write_text(out, encoding="utf-8")
    print("wrote", name)
    _step, _uid = 0, 0


# ================= LOUD CARDS =================
def hero():
    w, h, P = W["full"], 420, 40
    b = anim(label(P, P + 12, "github.com/Malfrmnsyhh", PAL["lime"]))
    b += anim(text(P - 3, 150, "Muhammad Akmal", 84, PAL["paper"], 800))
    last = text(P - 3, 228, "Firmansyah", 84, PAL["lime"], 800)
    cid = uid("nm")
    b += anim(last + f'<linearGradient id="{cid}g" x1="0" x2="1">'
              '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
              '<stop offset=".5" stop-color="#fff" stop-opacity=".85"/>'
              '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
              f'<clipPath id="{cid}">{last}</clipPath><g clip-path="url(#{cid})">'
              f'<rect class="shine" style="--to:640px;animation-delay:.9s" x="-140" y="150" '
              f'width="140" height="100" fill="url(#{cid}g)" transform="skewX(-18)"/></g>')
    b += anim(text(P, 272, "Full-Stack Developer", 24, PAL["paper"], 700))
    b += anim(text(P, 298, "TypeScript backends, React frontends, and applied AI.", 15, "#C9C6BF"))
    x = P
    for role in ["Full Stack Intern @ JTV", "Informatics @ UPNVJT"]:
        p, pw = pill(0, 0, role, "#242424", PAL["paper"])
        b += anim(p, "rise", x, 320)
        x += pw + 8
    meta = ["Surabaya, Indonesia", "malfrmnsyhh-portfolio.vercel.app"]
    x = P
    for i, m in enumerate(meta):
        if i:
            b += anim(f'<circle cx="{x+7}" cy="380" r="2" fill="{PAL["lime"]}"/>', "fade")
            x += 22
        b += anim(text(x, 384, m, 12, "#C9C6BF", mono=True), "fade")
        x += tw(m, 12, mono=True) + 6
    av = (sq(0, 0, 196, 28, 14, PAL["lime"]) +
          f'<circle cx="16" cy="14" r="4" fill="{PAL["ink"]}"/>'
          f'<circle class="pulse" style="animation-delay:1.2s" cx="16" cy="14" r="4" fill="{PAL["ink"]}"/>'
          + label(28, 18, "Open to collaboration", PAL["ink"], 10.5))
    b += anim(av, "pop", w - P - 196, P - 4, 0.3)
    decor = (deco(blob(w - 140, 120, 150, PAL["blue"], 0.55), "fade", 0) +
             deco(f'<circle cx="{w-150}" cy="205" r="118" fill="{PAL["lime"]}"/>', "pop", 0.1, True) +
             deco(block(w - 300, 300, 112, -14, PAL["blue"]), "spin", 0.25) +
             deco(wedge(w, h, 170, PAL["pink"]), "drift", 0.35) +
             deco(sparkle(w - 70, 300, 30, PAL["paper"]), "spin", 0.55, True) +
             deco(rings(w - 150, 205, 140, PAL["paper"]), "fade", 0.5) +
             grain(w, h))
    card("hero.svg", w, h, b, "Muhammad Akmal Firmansyah, Full-Stack Developer", PAL["ink"], decor=decor)


def stats():
    w, h, P = W["half"], 540, 28
    b = anim(label(P, P + 14, f"GitHub · since {DATA['since']}", PAL["lime"]))
    b += anim(roll(P - 4, 168, DATA["contributions"], 112, PAL["paper"]))
    b += anim(text(P, 202, "contributions, all time", 22, PAL["paper"], 700))
    b += anim(text(P, 226, f"+{DATA['last_year']} in the last 12 months", 12, "#DCD6FF", mono=True))
    # monthly contributions, Jan-Dec 2026 (real calendar data): bars grow in sequence
    months = [23, 0, 0, 3, 44, 101, 125, 66, 135, 322, 536, 467]
    m_max = max(months)
    cy0, ch_h = 244, 56
    bw = (w - P * 2 - 11 * 6) / 12
    for i, v in enumerate(months):
        bh = max(4, v / m_max * ch_h)
        is_max = v == m_max
        b += delayed(sq(P + i * (bw + 6), cy0 + ch_h - bh, bw, bh, 6,
                        PAL["lime"] if is_max else PAL["paper"],
                        opacity=1 if is_max else 0.28), "grow", 0.55 + i * 0.04)
        b += text(P + i * (bw + 6) + bw / 2, cy0 + ch_h + 15, "JFMAMJJASOND"[i],
                  9, PAL["lime"] if is_max else "#DCD6FF", mono=True, anchor="middle")
    items = [("Commits", DATA["commits"]), ("Pull requests", DATA["prs"]), ("Public repos", DATA["repos"]),
             ("Followers", DATA["followers"]), ("Day streak", str(DATA["streak"])), ("Following", DATA["following"])]
    G, twd, th = 10, (w - 40 - 20) / 3, 92
    gy = h - 20 - th * 2 - G
    for i, (lab, v) in enumerate(items):
        cx, cy = 20 + (i % 3) * (twd + G), gy + (i // 3) * (th + G)
        c = sq(0, 0, twd, th, 16, PAL["paper"], opacity=0.12)
        c += label(14, 26, lab, "#DCD6FF", 9.5)
        c += roll(13, 70, v, 32, PAL["paper"], 0.5 + i * 0.06)
        b += anim(c, "rise", cx, cy)
    decor = (deco(blob(w - 40, 60, 120, PAL["violet"], 0.9), "fade", 0) +
             deco(rings(w - 30, 40, 40, PAL["paper"], 5, 18, 1.3, 0.22), "spin", 0.15) +
             deco(sparkle(w - 70, 196, 20, PAL["lime"]), "spin", 0.5, True) + grain(w, h, 0.07))
    card("stats.svg", w, h, b, "GitHub stats: 1,845 contributions all time", PAL["blue"], decor=decor)


def activity():
    w, h, P = W["half"], 540, 28
    b = anim(label(P, P + 14, "Streak · current", "#2E3A12"))
    b += anim(roll(P - 6, 175, str(DATA["streak"]), 150, PAL["ink"]))
    nx = P - 6 + 2 * 150 * 0.556 + 10
    b += anim(text(nx, 118, "days", 30, PAL["ink"], 800))
    b += anim(text(nx, 146, "in a row.", 20, "#2E3A12", 700))
    b += anim(ring(w - P - 50, 120, 46, 194 / 365, PAL["ink"], "#A9C94E") +
              text(w - P - 50, 127, "53%", 22, PAL["ink"], 800, "middle") +
              label(w - P - 50, 192, "days active", "#2E3A12", 9.5, "middle"), "pop")
    pw = tw("Always Building", 26, 800) + 36
    b += anim(sq(0, 0, pw, 48, 24, PAL["ink"]) +
              text(18, 33, "Always Building", 26, PAL["lime"], 800), "spin", P, 205)
    b += anim(label(P + pw + 14, 221, "coding personality", "#2E3A12", 9.5), "fade")
    b += anim(text(P + pw + 14, 241, "active on 194 of the", 12, PAL["ink"], 700), "fade")
    b += anim(text(P + pw + 14, 257, "last 365 days", 12, PAL["ink"], 700), "fade")
    # real contribution calendar: 53 weeks x 7 days, diagonal cascade
    cols, gap = 53, 2
    hw = w - P * 2
    cs = (hw - (cols - 1) * gap) / cols
    dmax = max(DAILY)
    cells = ""
    for i, v in enumerate(DAILY):
        col, row = (i + 3) // 7, (i + 3) % 7  # series starts Wed 2025-12-31
        op = 0.1 if v == 0 else 0.3 + 0.7 * min(1, (v / dmax) ** 0.5)
        cells += delayed(sq(col * (cs + gap), row * (cs + gap), cs, cs, 2,
                            PAL["ink"], opacity=round(op, 2)),
                         "pop", 0.5 + (col + row) * 0.012)
    b += f'<g transform="translate({P} 282)">{cells}</g>'
    b += anim(text(P, 352, "Dec 2025 — Dec 2026 · every cell is a real day",
                   11, "#2E3A12", mono=True), "fade")
    # weekday rhythm (real totals, Sun-Sat): Monday is the peak
    weekday = [226, 472, 295, 262, 142, 121, 319]
    days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    best = weekday.index(max(weekday))
    hw = w - P * 2
    bw2 = (hw - 6 * 8) / 7
    by0, bh2 = 376, 118
    for i, v in enumerate(weekday):
        hh = max(4, v / max(weekday) * bh2)
        b += delayed(sq(P + i * (bw2 + 8), by0 + bh2 - hh, bw2, hh, 6, PAL["ink"],
                        opacity=1 if i == best else 0.22), "grow", 0.9 + i * 0.05)
        b += text(P + i * (bw2 + 8) + bw2 / 2, by0 + bh2 + 16, days[i], 9.5,
                  PAL["ink"] if i == best else "#2E3A12", mono=True, anchor="middle")
    decor = (deco(blob(w - 30, h - 60, 110, "#FFFFFF", 0.55), "fade", 0) +
             deco(squiggle(w - 170, 28, 150, 7, PAL["ink"], 5, 3, 0.16), "fade", 0.3) +
             grain(w, h))
    card("activity.svg", w, h, b, "66-day longest streak, Always Building", PAL["lime"], decor=decor)


def languages():
    w, h, P = W["full"], 250, 32
    # share of top-4 language repos (7/5/2/2 of 16)
    langs = [("TypeScript", 44, PAL["lime"]), ("PHP", 31, PAL["pink"]),
             ("Python", 13, PAL["orange"]), ("Java", 12, PAL["teal"])]
    total = sum(n for _, n, _ in langs)
    b = anim(label(P, P + 14, "Top language · by public repos", PAL["lime"]))
    b += anim(text(P - 4, 140, "TypeScript", 88, PAL["paper"], 800))
    b += anim(text(P + tw("TypeScript", 88, 800) + 14, 140, "44%", 40, PAL["lime"], 800), "pop")
    by, bw, bh = h - 92, w - P * 2, 22
    cid = uid("lb")
    x, segs = 0, ""
    for i, (_, n, col) in enumerate(langs):
        sw = n / total * bw
        segs += delayed(f'<rect x="{x:.1f}" y="0" width="{max(sw-3,0):.1f}" height="{bh}" fill="{col}"/>',
                        "sweep", 0.45 + i * 0.12)
        x += sw
    b += (f'<clipPath id="{cid}"><path d="{sq_path(0, 0, bw, bh, bh/2)}"/></clipPath>'
          f'<g transform="translate({P} {by})">{sq(0, 0, bw, bh, bh/2, PAL["paper"], opacity=0.12)}'
          f'<g clip-path="url(#{cid})">{segs}</g></g>')
    lx = P
    for name, n, col in langs:
        c = sq(0, -12, 12, 12, 4, col) + text(20, 0, name, 14, PAL["paper"], 700)
        c += text(20 + tw(name, 14, 700) + 6, 0, f"{n}%", 11.5, "#F1ECFF", mono=True)
        b += anim(c, "rise", lx, by + bh + 34)
        lx += 20 + tw(name, 14, 700) + 6 + tw(f"{n}%", 11.5, mono=True) + 30
    decor = (deco(blob(w - 120, 40, 170, PAL["blue"], 0.8), "fade", 0) +
             deco(f'<circle cx="{w-90}" cy="20" r="84" fill="{PAL["pink"]}"/>', "pop", 0.2, True) +
             deco(capsule(w - 150, 62, 110, 34, -24, PAL["lime"]), "spin", 0.35) +
             deco(dots(w - 340, 30, 6, 3, 14, PAL["paper"], 2, 0.4), "fade", 0.4) +
             grain(w, h, 0.07))
    card("languages.svg", w, h, b, "Top language: TypeScript", PAL["violet"], decor=decor)


def history():
    w, h, P = W["half"], 380, 28
    b = anim(label(P, P + 14, "The last 12 months", "#3D0F21"))
    b += anim(roll(P - 5, 160, DATA["last_year"], 104, PAL["ink"]))
    b += anim(text(P, 196, "contributions in a year", 24, PAL["ink"], 800))
    b += anim(text(P, 222, "of 1,858 all time — the breakout year", 12, "#3D0F21", mono=True))
    # area chart: cumulative feel, line draws, area fades, points pop
    pts = [(P, 330), (140, 322), (230, 300), (320, 268), (w - P, 252)]
    d = f"M{pts[0][0]} {pts[0][1]}" + "".join(
        f"C{(pts[i-1][0]+pts[i][0])/2:.0f} {pts[i-1][1]} {(pts[i-1][0]+pts[i][0])/2:.0f} "
        f"{pts[i][1]} {pts[i][0]} {pts[i][1]}" for i in range(1, len(pts)))
    gid = uid("ar")
    b += (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
          f'<stop offset="0" stop-color="{PAL["ink"]}" stop-opacity=".35"/>'
          f'<stop offset="1" stop-color="{PAL["ink"]}" stop-opacity="0"/></linearGradient>')
    b += delayed(f'<path d="{d}L{w-P} 348L{P} 348Z" fill="url(#{gid})"/>', "fade", 1.1)
    b += (f'<path d="{d}" fill="none" stroke="{PAL["ink"]}" stroke-width="3.5" '
          f'stroke-linecap="round" pathLength="1" stroke-dasharray="1" class="draw" '
          f'style="animation-delay:.45s"/>')
    for i, (x, y) in enumerate(pts):
        last = i == len(pts) - 1
        b += delayed(f'<circle cx="{x}" cy="{y}" r="{7 if last else 4.5}" '
                     f'fill="{PAL["blue"] if last else PAL["ink"]}" stroke="{PAL["pink"]}" stroke-width="2"/>',
                     "pop", 0.5 + i * 0.22)
    decor = (deco(blob(w - 40, 60, 120, PAL["orange"], 0.7), "fade", 0) +
             deco(sparkle(w - 52, 58, 28, PAL["blue"]), "spin", 0.3, True) + grain(w, h, 0.07))
    card("history.svg", w, h, b, "1,838 contributions in the last 12 months", PAL["pink"], decor=decor)


def focus():
    w, h, P = W["half"], 380, 28
    b = anim(label(P, P + 14, "Currently building", "#3A1408"))
    b += anim(text(P - 3, 140, "DayDone", 84, PAL["ink"], 800))
    b += anim(text(P, 178, "internship logbook, web + mobile", 17, PAL["ink"], 700))
    b += anim(text(P, 204, "AI writes the daily entry from a photo", 13, "#3A1408"))
    rows = [("NestJS API", "backend"), ("React dashboard", "web"),
            ("React Native", "mobile"), ("Google Drive", "storage")]
    y = 238
    for i, (k, v) in enumerate(rows):
        c = sq(0, 0, w - P * 2, 30, 10, PAL["paper"], opacity=0.35)
        c += text(14, 20, k, 13, PAL["ink"], 700)
        c += text(w - P * 2 - 14, 20, v, 11, "#3A1408", mono=True, anchor="end")
        b += anim(c, "rise", P, y)
        y += 38
    decor = (deco(blob(w - 30, 40, 110, PAL["pink"], 0.65), "fade", 0) +
             deco(sparkle(w - 56, 120, 22, PAL["paper"]), "spin", 0.4, True) + grain(w, h, 0.07))
    card("focus.svg", w, h, b, "Currently building DayDone", PAL["orange"], decor=decor)


def oss():
    w, h, P = W["full"], 300, 32
    b = anim(label(P, P + 14, "Public work · open by default", "#0B3A33"))
    b += anim(ring(P + 80, 168, 74, 33 / 40, PAL["ink"], "rgba(18,18,18,.15)", 16, 0.35) +
              text(P + 80, 178, "33", 38, PAL["ink"], 800, "middle") +
              label(P + 80, 200, "repos", "#0B3A33", 9.5, "middle"), "pop")
    mx = P + 210
    b += anim(roll(mx - 3, 140, DATA["commits"], 90, PAL["ink"]))
    b += anim(text(mx, 172, "public commits", 24, PAL["ink"], 800))
    b += anim(text(mx, 196, "18 pull requests · since 2024", 12, "#0B3A33", mono=True))
    x = mx
    for chip in ["@Malfrmnsyhh", "Surabaya", "UPNVJT"]:
        p, pw = pill(0, 0, chip, PAL["ink"], PAL["teal"], 12, 28)
        b += anim(p, "pop", x, h - 56)
        x += pw + 8
    lx, lw = 590, w - 590 - 20
    c = sq(0, 0, lw, h - 60, 16, PAL["ink"], opacity=0.1)
    c += label(16, 26, "Most starred", "#0B3A33", 9.5)
    top = [("Laporan-Akhir", 4), ("DayDone", 3), ("Kios-sehat", 3),
           ("Malfrmnsyhh", 3), ("GUI-java-Seles-system", 2)]
    for i, (name, stars) in enumerate(top):
        yy = 52 + i * 38
        c += text(16, yy + 4, name, 13, PAL["ink"], 700)
        c += text(lw - 16, yy + 4, f"★ {stars}", 11, "#0B3A33", mono=True, anchor="end")
        c += sq(16, yy + 12, lw - 32, 4, 2, PAL["ink"], opacity=0.12)
        c += delayed(sq(16, yy + 12, max(4, (lw - 32) * stars / 4), 4, 2, PAL["ink"]),
                     "sweep", 0.7 + i * 0.07)
    b += anim(c, "rise", lx, 40)
    decor = (deco(blob(lx - 40, h, 140, PAL["blue"], 0.35), "fade", 0) +
             deco(wedge(w, h, 44, PAL["lime"]), "drift", 0.35) + grain(w, h))
    card("oss.svg", w, h, b, "Public work: 33 repos, 964 commits", PAL["teal"], decor=decor)


def footer():
    w, h, P = W["full"], 300, 40
    b = anim(label(P, P + 12, "Let's talk", PAL["lime"]))
    b += anim(text(P - 4, 140, "Let's build something", 72, PAL["paper"], 800))
    b += anim(text(P - 4, 212, "together.", 72, PAL["lime"], 800))
    b += anim(text(P, h - P + 4, "malfrmnsyhh-portfolio.vercel.app · Surabaya, Indonesia",
                   12.5, "#C9C6BF", mono=True), "fade")
    b += anim(text(w - P, h - P + 4, "Keep learning, keep building", 10.5, "#8C8A84",
                   mono=True, anchor="end"), "fade")
    decor = (deco(blob(w - 130, 110, 160, PAL["blue"], 0.65), "fade", 0) +
             deco(f'<circle cx="{w-120}" cy="120" r="84" fill="{PAL["lime"]}"/>', "pop", 0.2, True) +
             deco(capsule(w - 230, 200, 140, 44, 28, PAL["pink"]), "spin", 0.35) +
             deco(sparkle(w - 54, 46, 24, PAL["paper"]), "spin", 0.5, True) +
             deco(squiggle(w - 300, 60, 120, 7, PAL["orange"], 4, 5), "fade", 0.45) +
             grain(w, h))
    card("footer.svg", w, h, b, "Let's build something together", PAL["ink"], decor=decor)


def cta(name, text_s, primary):
    w, h = W["third"], 60
    fill = PAL["lime"] if primary else PAL["ink"]
    fg = PAL["ink"] if primary else PAL["paper"]
    b = anim(text(24, 37, text_s, 17, fg, 800))
    b += anim(arrow(w - 46, 15, PAL["ink"] if primary else PAL["lime"],
                    PAL["lime"] if primary else PAL["ink"], 30), "pop")
    card(name + ".svg", w, h, b, text_s, fill, r=30)


# ================= NEUTRAL CARDS (light + dark) =================
def neutral(name, w, h, draw, title):
    for theme_name, t in THEMES.items():
        body, decor = draw(t, theme_name)
        card(f"{name}-{theme_name}.svg", w, h, body, title, t["surface"],
             stroke=t["stroke"], decor=decor)


def header(name, title, note, shape):
    def draw(t, _):
        w, P = W["full"], 32
        b = anim(sparkle(P + 10, 42, 11, shape), "spin")
        b += anim(text(P + 30, 52, title, 30, t["text"], 800))
        if note:
            b += anim(text(w - P, 50, note, 11.5, t["faint"], mono=True, anchor="end"), "fade")
        return b, ""
    neutral(name, W["full"], 84, draw, title)


def now_card():
    rows = [("Focus", "Full-stack systems + applied AI at JTV"),
            ("Building", "DayDone — logbook with AI activity generator"),
            ("Researching", "Real-time football analytics: YOLO, off-ball, xG")]
    def draw(t, theme):
        w, h, P = W["full"], 176, 32
        acc = PAL["blue"] if theme == "light" else PAL["lime"]
        b = anim(label(P + 22, P + 14, "Now", acc))
        b += anim(text(P + 66, P + 14, "currently", 15, t["muted"], 800))
        for i, (k, v) in enumerate(rows):
            y = P + 50 + i * 34
            c = label(0, 0, k, t["faint"], 10) + text(120, 0, v, 15, t["text"], 700)
            b += anim(c, "rise", P + 22, y)
        b += anim(sq(P, P, 6, h - P * 2, 3, PAL["lime"]), "grow")
        return b, deco(rings(w + 10, -10, 40, PAL["lime"], 4, 16, 1.5, 0.5), "spin", 0.3)
    neutral("now", W["full"], 176, draw, "Now: current focus")


def experience():
    def draw(t, theme):
        w, h, P = W["half"], 380, 28
        acc = PAL["blue"] if theme == "light" else PAL["lime"]
        b = anim(label(P, P + 14, "Experience", t["muted"]))
        b += anim(text(w - P, P + 52, "JTV", 52, acc, 800, "end"), "pop")
        b += anim(label(w - P, P + 70, "Jawa Pos Group", t["faint"], 9.5, "end"), "fade")
        items = [
            ("Full Stack Intern Developer", "JTV (Jawa Pos Group), Surabaya", "AUG 2026 — NOW", True,
             ["Enterprise ERP — Data Center Ops module", "CMS JCP: CRUD + role-based access"]),
            ("Informatics Undergraduate", 'UPN "Veteran" Jawa Timur', "STUDENT", False,
             ["BEM FASILKOM & HIMATIFA committees", "Certifications: Google, Dicoding, CODEPOLITAN"]),
        ]
        y, tops = P + 92, []
        for role, company, when, cur, hl in items:
            tops.append(y)
            tx = P + 28
            c = text(tx, 0, role, 19, t["text"], 800)
            c += text(tx, 22, company, 13, t["muted"])
            c += label(tx, 42, when, acc if cur else t["faint"], 10)
            for j, s in enumerate(hl):
                c += f'<circle cx="{tx+3}" cy="{60+j*21}" r="1.6" fill="{t["faint"]}"/>'
                c += text(tx + 12, 64 + j * 21, s, 12.5, t["muted"])
            b += anim(c, "rise", 0, y)
            y += 128
        line_x = P + 6
        b += (f'<path d="M{line_x} {tops[0]-4}V{tops[-1]-4}" stroke="{t["stroke"]}" '
              f'stroke-width="2" pathLength="1" stroke-dasharray="1" class="draw" '
              f'style="animation-delay:.3s"/>')
        for i, ty in enumerate(tops):
            cur = i == 0
            b += delayed(f'<circle cx="{line_x}" cy="{ty-5}" r="{7 if cur else 5}" '
                         f'fill="{PAL["blue"] if cur else t["surface"]}" '
                         f'stroke="{PAL["blue"] if cur else t["faint"]}" stroke-width="1.5"/>',
                         "pop", 0.35 + i * 0.22)
        return b, deco(wedge(w, h, 90, PAL["blue"]), "drift", 0.4)
    neutral("experience", W["half"], 380, draw, "Experience: Full Stack Intern at JTV")


def education():
    def draw(t, theme):
        w, h, P = W["half"], 380, 28
        acc = PAL["violet"] if theme == "light" else PAL["lavender"]
        b = anim(label(P, P + 14, "Education", t["muted"]))
        b += anim(text(P, 108, "Informatics", 44, t["text"], 800))
        b += anim(text(P, 140, 'UPN "Veteran" Jawa Timur', 16, t["muted"], 700))
        b += anim(text(P, 166, "Surabaya, Indonesia", 12.5, t["faint"], mono=True))
        chips = ["Backend systems", "Linux servers", "Redis queues",
                 "Computer vision", "AI agents", "Mobile", "Web3"]
        x, y = P, 196
        for chip in chips:
            p, pw = pill(0, 0, chip, t["tile"], t["text"], 12, 28)
            if x + pw > w - P:
                x, y = P, y + 38
            b += anim(p, "pop", x, y)
            x += pw + 8
        b += anim(text(P, h - 28, "Keep learning, keep building!", 15, acc, 800))
        decor = deco(f'<circle cx="{w-40}" cy="70" r="64" fill="{PAL["lavender"]}" fill-opacity="0.55"/>',
                     "pop", 0.2, True)
        return b, decor
    neutral("education", W["half"], 380, draw, "Education: Informatics at UPN Veteran Jawa Timur")


def more_pill(name, s, shape):
    def draw(t, theme):
        w = W["half"]
        acc = shape
        twd = tw(s, 14, 700)
        x = (w - twd - 34) / 2
        b = anim(text(x, 34, s, 14, t["text"], 700))
        b += anim(arrow(x + twd + 10, 16, acc, t["surface"], 24), "pop")
        return b, ""
    for theme_name, t in THEMES.items():
        body, decor = draw(t, theme_name)
        card(f"{name}-{theme_name}.svg", W["half"], 56, body, s, t["surface"],
             stroke=t["stroke"], r=28)


def project_tile(name, title, desc, lang, stars, i):
    color = CYCLE[i % len(CYCLE)]
    dark_ink = color in (PAL["lime"], PAL["pink"], PAL["orange"], PAL["teal"])
    def draw(t, _):
        w, h, P = W["third"], 236, 20
        b = anim(sq(10, 10, w - 20, 92, 26, color), "fade")
        deco_ = [f'<circle cx="{w-40}" cy="30" r="46" fill="{PAL["paper"]}" fill-opacity="0.22"/>',
                 rings(w - 30, 100, 30, PAL["ink"] if dark_ink else PAL["paper"], 3, 12, 1.4, 0.3),
                 squiggle(w - 140, 82, 110, 6, PAL["ink"] if dark_ink else PAL["paper"], 4, 3, 0.35),
                 dots(w - 120, 28, 6, 3, 12, PAL["ink"] if dark_ink else PAL["paper"], 1.8, 0.35)][i % 4]
        cid = uid("band")
        b += (f'<clipPath id="{cid}"><path d="{sq_path(10, 10, w-20, 92, 26)}"/></clipPath>'
              f'<g clip-path="url(#{cid})">{deco(deco_, "pop", 0.2)}</g>')
        b += anim(text(28, 88, title[0].upper(), 64, PAL["ink"] if dark_ink else PAL["paper"], 800))
        b += anim(arrow(w - 52, 24, PAL["ink"] if dark_ink else PAL["paper"],
                        color if dark_ink else PAL["ink"]), "pop")
        b += anim(text(P + 2, 136, title, 20, t["text"], 800))
        for j, line in enumerate(desc):
            b += anim(text(P + 2, 160 + j * 18, line, 12.5, t["muted"]))
        meta = (f"★ {stars}   " if stars else "") + lang
        b += anim(text(P + 2, h - P - 2, meta, 10.5, t["faint"], mono=True), "fade")
        return b, ""
    neutral(name, W["third"], 236, draw, f"{title}: {' '.join(desc)}")


def repo_tile(name, repo, meta, date):
    def draw(t, theme):
        w, h, P = W["third"], 108, 20
        acc = "#0F766E" if theme == "light" else PAL["teal"]
        b = anim(sq(P, P, 8, 8, 4, PAL["teal"]), "pop")
        b += anim(label(P + 16, P + 8, date, t["faint"], 9.5), "fade")
        b += anim(arrow(w - P - 24, P - 6, t["tile"], t["text"], 24), "pop")
        b += anim(text(P, 64, repo, 18, t["text"], 800))
        b += anim(text(P, 88, meta, 10.5, acc, mono=True), "fade")
        return b, ""
    neutral(name, W["third"], 108, draw, repo)


def stack():
    groups = [("Build", ["TypeScript", "React", "Next.js", "NestJS", "Node.js", "Laravel", "FastAPI"]),
              ("Ship & run", ["Linux", "Nginx", "Docker", "PostgreSQL", "Redis", "Supabase", "Vercel"]),
              ("AI & more", ["Python", "PyTorch", "YOLO", "OpenCV", "Flutter", "Kotlin", "Solidity"])]
    def draw(t, theme):
        w, P = W["full"], 32
        acc = "#C2410C" if theme == "light" else PAL["orange"]
        b = anim(text(P, P + 30, "Tech stack", 30, t["text"], 800))
        b += anim(text(w - P, P + 28, "21 tools, daily drivers", 11.5, t["faint"],
                       mono=True, anchor="end"), "fade")
        y, k = P + 58, 0
        for gname, items in groups:
            b += anim(label(P, y + 24, gname, acc, 10.5))
            x = P + 130
            for item in items:
                chip_w = tw(item, 13, 700) + 26
                if x + chip_w > w - P:
                    x, y = P + 130, y + 46
                c = sq(0, 0, chip_w, 38, 12, t["tile"], stroke=t["stroke"])
                c += f'<circle cx="16" cy="19" r="5" fill="{CYCLE[k % len(CYCLE)]}"/>'
                c += text(28, 24, item, 13, t["text"], 700)
                b += delayed(c, "pop", 0.25 + k * 0.025)
                # position via wrapper
                b = b  # chips positioned below by transform injection
                x += chip_w + 10
                k += 1
            y += 56
        return b, ""
    # chips need absolute positions: rebuild with transforms
    def draw2(t, theme):
        w, P = W["full"], 32
        acc = "#C2410C" if theme == "light" else PAL["orange"]
        b = anim(text(P, P + 30, "Tech stack", 30, t["text"], 800))
        b += anim(text(w - P, P + 28, "21 tools, daily drivers", 11.5, t["faint"],
                       mono=True, anchor="end"), "fade")
        y, k = P + 58, 0
        for gname, items in groups:
            b += anim(label(P, y + 24, gname, acc, 10.5))
            x = P + 130
            for item in items:
                chip_w = tw(item, 13, 700) + 26
                if x + chip_w > w - P:
                    x, y = P + 130, y + 46
                c = sq(0, 0, chip_w, 38, 12, t["tile"], stroke=t["stroke"])
                c += f'<circle cx="16" cy="19" r="5" fill="{CYCLE[k % len(CYCLE)]}"/>'
                c += text(28, 24, item, 13, t["text"], 700)
                b += f'<g transform="translate({x:.0f} {y})">{delayed(c, "pop", 0.25 + k * 0.025)}</g>'
                x += chip_w + 10
                k += 1
            y += 56
        h = y + P - 24
        decor = deco(f'<circle cx="{w-20}" cy="{h+10}" r="90" fill="{PAL["orange"]}" fill-opacity="0.9"/>',
                     "pop", 0.3)
        return b, decor, h
    for theme_name, t in THEMES.items():
        body, decor, h = draw2(t, theme_name)
        card(f"stack-{theme_name}.svg", W["full"], h, body, "Tech stack", t["surface"],
             stroke=t["stroke"], decor=decor)


def social(name, label_s, handle):
    def draw(t, _):
        w, h, D = W["third"], 72, 40
        I = (h - D) / 2
        b = anim(sq(I, I, D, D, D / 2, t["text"]) +
                 text(I + D / 2, I + 27, label_s[0], 18, t["surface"], 800, "middle"), "pop")
        b += anim(text(I + D + 12, h / 2 - 2, label_s, 16, t["text"], 800))
        b += anim(text(I + D + 12, h / 2 + 14, handle, 10, t["faint"], mono=True), "fade")
        return b, ""
    for theme_name, t in THEMES.items():
        body, decor = draw(t, theme_name)
        card(f"{name}-{theme_name}.svg", W["third"], 72, body, label_s, t["surface"],
             stroke=t["stroke"], r=36)


if __name__ == "__main__":
    hero(); stats(); activity(); languages(); history(); focus(); oss()
    now_card(); experience(); education()
    more_pill("more-linkedin", "Full experience on LinkedIn", PAL["violet"])
    more_pill("more-portfolio", "See the portfolio", PAL["blue"])
    header("h-projects", "Featured projects", "things I built end to end", PAL["lime"])
    projects = [
        ("project-daydone", "DayDone", ["Internship logbook for web & mobile.", "AI writes the daily entry."], "TypeScript", 3),
        ("project-sipandu", "Si-Pandu", ["Waste-bank & PKK cash-book system", "with 3-role RBAC."], "TypeScript", 1),
        ("project-football", "Football Analytics", ["Real-time CV: player tracking,", "off-the-ball movement, xG."], "Python · YOLO", 0),
        ("project-ann", "Rice Price ANN", ["East Java rice-price forecasting", "with backpropagation."], "Python", 0),
        ("project-portfolio", "Portfolio-Me", ["Personal portfolio site,", "shipped and iterated in public."], "TypeScript", 0),
        ("project-dcops", "ERP DC Ops", ["Data Center Operations module", "for JTV's internal ERP."], "TypeScript", 0),
    ]
    for i, (name, title, desc, lang, stars) in enumerate(projects):
        project_tile(name, title, desc, lang, stars, i)
    header("h-shipped", "Recently shipped", "latest pushes", PAL["teal"])
    shipped = [
        ("repo-laporan", "Laporan-Akhir", "Python · ★ 4", "21 Dec 2026"),
        ("repo-portfolio", "Portfolio-Me", "TypeScript", "21 Dec 2026"),
        ("repo-sipandu", "Si-Pandu", "TypeScript · ★ 1", "Dec 2026"),
        ("repo-daydone", "DayDone", "TypeScript · ★ 3", "11 Dec 2026"),
        ("repo-msdc-fe", "MSDCFrontend-dc-ops", "TypeScript", "2026"),
        ("repo-msdc-be", "MSDCBackend-dc-ops", "TypeScript", "2026"),
    ]
    for name, repo, meta, date in shipped:
        repo_tile(name, repo, meta, date)
    stack()
    header("h-connect", "Connect", "say hello", PAL["blue"])
    social("social-website", "Website", "malfrmnsyhh-portfolio.vercel.app")
    social("social-linkedin", "LinkedIn", "in/akmal-firmansyah")
    social("social-github", "GitHub", "@Malfrmnsyhh")
    footer()
    cta("cta-website", "Website", True)
    cta("cta-linkedin", "LinkedIn", False)
    cta("cta-github", "GitHub", False)
    print("done")
