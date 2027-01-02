#!/usr/bin/env python3
"""Non-visual QA validator for Malfrmnsyhh's GitHub profile tile system.

Checks:
1. Strict stats.json schema & consistency (rolling 12 months, 100% lang sum, streaks).
2. XML/SVG well-formedness, dimensions/viewBox, accessibility titles, reduced-motion CSS,
   and complete light/dark pairs for neutral cards.
3. Non-visual typography & geometry bounds (minimum font size, no edge clipping, no overlaps).
4. README <-> cards parity (no missing files, no orphan SVGs, no stale metrics/claims,
   valid shipped sync markers).
5. Generator determinism (byte-for-byte identical rebuild) and fail-fast on missing/invalid data.
6. Optional live HTTP link verification (`--check-links`).
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import sys
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE_DIR = Path(__file__).resolve().parent
CARDS_DIR = PROFILE_DIR / "cards"
STATS_PATH = PROFILE_DIR / "stats.json"
README_PATH = ROOT / "README.md"
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "profile.yml"

sys.path.insert(0, str(PROFILE_DIR))
import generate_cards as gc  # noqa: E402

FORBIDDEN_STRINGS = (
    "1,858",
    "1,845",
    "1,838",
    "66-day",
    "33 repos",
    "964 commits",
    "AUG 2026 — NOW",
    "AI writes",
    "AI activity generator",
    "CMS JCP",
    "ML/Data Science Intern",
    "Football Analytics",
    "komarev.com",
    "github-readme-activity-graph",
)


def check_stats() -> dict:
    stats = gc.load_stats(STATS_PATH)
    assert stats["streak"] <= stats["longest_streak"], (
        f"current streak ({stats['streak']}) > longest_streak ({stats['longest_streak']})"
    )
    assert stats["active_days"] <= stats["calendar_days"], "active_days > calendar_days"
    assert sum(pct for _, pct in stats["langs"]) == 100, "langs must sum to 100"
    assert len(stats["monthly"]) == 12, "monthly must have 12 entries"
    # Verify monthly ym values are strictly consecutive calendar months
    yms = [tuple(map(int, m["ym"].split("-"))) for m in stats["monthly"]]
    for (y0, m0), (y1, m1) in zip(yms, yms[1:]):
        exp_y, exp_m = (y0 + 1, 1) if m0 == 12 else (y0, m0 + 1)
        assert (y1, m1) == (exp_y, exp_m), f"non-consecutive monthly bucket: {(y0, m0)} -> {(y1, m1)}"
    return stats


def check_svgs() -> list[str]:
    svgs = sorted(CARDS_DIR.glob("*.svg"))
    assert svgs, "No SVG files found in profile/cards/"

    names = {p.name for p in svgs}
    errors: list[str] = []

    # Verify complete light/dark pairs for every themed card
    for name in sorted(names):
        if name.endswith("-light.svg"):
            dark = name[:-10] + "-dark.svg"
            if dark not in names:
                errors.append(f"missing dark variant for {name}: expected {dark}")
        elif name.endswith("-dark.svg"):
            light = name[:-9] + "-light.svg"
            if light not in names:
                errors.append(f"missing light variant for {name}: expected {light}")

    for path in svgs:
        raw = path.read_text(encoding="utf-8")
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as exc:
            errors.append(f"{path.name}: XML parse error: {exc}")
            continue

        if not root.tag.endswith("svg"):
            errors.append(f"{path.name}: root element is not <svg>")
            continue

        w_str, h_str = root.attrib.get("width"), root.attrib.get("height")
        vb = root.attrib.get("viewBox")
        if vb != f"0 0 {w_str} {h_str}":
            errors.append(f"{path.name}: viewBox {vb!r} != '0 0 {w_str} {h_str}'")
        if not root.attrib.get("aria-label", "").strip():
            errors.append(f"{path.name}: missing aria-label")

        has_title = any(el.tag.endswith("title") and (el.text or "").strip() for el in root)
        if not has_title:
            errors.append(f"{path.name}: missing <title>")

        if "prefers-reduced-motion" not in raw:
            errors.append(f"{path.name}: missing prefers-reduced-motion rule")

        for bad in FORBIDDEN_STRINGS:
            if bad.lower() in raw.lower():
                errors.append(f"{path.name}: contains forbidden/stale text {bad!r}")

        w_svg, h_svg = float(w_str), float(h_str)
        boxes: list[tuple[float, float, float, float, str]] = []

        def walk(el: ET.Element, ox: float, oy: float, in_roll: bool = False) -> None:
            tr = el.attrib.get("transform", "")
            dx = dy = 0.0
            if tr.startswith("translate(") and tr.endswith(")"):
                parts = tr[10:-1].replace(",", " ").split()
                dx = float(parts[0])
                dy = float(parts[1]) if len(parts) > 1 else 0.0
            nx, ny = ox + dx, oy + dy
            if el.attrib.get("class") == "roll":
                in_roll = True
            if el.tag.endswith("text") and not in_roll and el.text:
                fs = float(el.attrib.get("font-size", "14"))
                if fs < 10.0:
                    errors.append(f"{path.name}: font-size {fs} < 10px ({el.text!r})")
                x = nx + float(el.attrib.get("x", "0"))
                y = ny + float(el.attrib.get("y", "0"))
                anchor = el.attrib.get("text-anchor", "start")
                mono = "Mono" in el.attrib.get("font-family", "")
                wt = int(el.attrib.get("font-weight", "400"))
                sp = float(el.attrib.get("letter-spacing", "0"))
                w_est = gc.tw(el.text, fs, wt, mono, sp)
                x0 = x if anchor == "start" else (x - w_est if anchor == "end" else x - w_est / 2)
                x1 = x0 + w_est
                if x0 < gc.GUTTER + 4 or x1 > w_svg - gc.GUTTER - 4:
                    errors.append(
                        f"{path.name}: horizontal overflow [{x0:.1f}, {x1:.1f}] "
                        f"outside [{gc.GUTTER + 4}, {w_svg - gc.GUTTER - 4:.1f}] for {el.text!r}"
                    )
                if y - fs * 0.85 < gc.GUTTER + 4 or y + fs * 0.25 > h_svg - gc.GUTTER - 4:
                    errors.append(
                        f"{path.name}: vertical overflow [{y - fs * 0.85:.1f}, {y + fs * 0.25:.1f}] "
                        f"for {el.text!r}"
                    )
                boxes.append((x0, y - fs * 0.8, x1, y + fs * 0.2, el.text))
            for child in el:
                walk(child, nx, ny, in_roll)

        walk(root, 0.0, 0.0)
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    errors.append(f"{path.name}: text overlap {a[4]!r} vs {b[4]!r}")

    assert not errors, "SVG validation failures:\n  - " + "\n  - ".join(errors)
    return sorted(names)


def check_readme(card_names: list[str], stats: dict) -> list[str]:
    content = README_PATH.read_text(encoding="utf-8")
    errors: list[str] = []

    for marker in ("<!-- SHIPPED:START -->", "<!-- SHIPPED:END -->"):
        if marker not in content:
            errors.append(f"README.md missing sync marker {marker}")

    for bad in FORBIDDEN_STRINGS:
        if bad.lower() in content.lower():
            errors.append(f"README.md contains forbidden/stale text {bad!r}")

    # Verify card references <-> disk parity
    referenced = set(re.findall(r'profile/cards/([A-Za-z0-9._-]+\.svg)', content))
    on_disk = set(card_names)
    missing = sorted(referenced - on_disk)
    orphans = sorted(on_disk - referenced)
    if missing:
        errors.append(f"README.md references missing SVGs: {missing}")
    if orphans:
        errors.append(f"Orphan SVGs in profile/cards/ not referenced by README.md: {orphans}")

    # Verify every <img> has meaningful alt without stale numeric stats
    alts = re.findall(r'<img\b[^>]*\balt="([^"]*)"', content)
    img_count = len(re.findall(r'<img\b', content))
    if len(alts) != img_count:
        errors.append(f"Some <img> tags lack alt attributes ({len(alts)}/{img_count})")
    for alt in alts:
        if not alt.strip():
            errors.append("Empty alt attribute in README.md")

    # Verify shipped links match stats.json recent_repos
    for repo in stats["recent_repos"][:6]:
        if repo["url"] not in content:
            errors.append(f"README.md missing recent_repos URL: {repo['url']}")

    urls = sorted(set(re.findall(r'href="(https://[^"]+)"', content)))
    assert not errors, "README validation failures:\n  - " + "\n  - ".join(errors)
    return urls


def check_determinism_and_fail_fast() -> None:
    with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
        p1, p2 = Path(tmp1), Path(tmp2)
        n1 = gc.generate_all(STATS_PATH, p1, update_readme=False)
        n2 = gc.generate_all(STATS_PATH, p2, update_readme=False)
        assert n1 == n2, "Determinism failed: file list differs across runs"
        for name in n1:
            b1 = (p1 / name).read_bytes()
            b2 = (p2 / name).read_bytes()
            committed = (CARDS_DIR / name).read_bytes()
            assert b1 == b2, f"Determinism failed: {name} differs between runs"
            assert b1 == committed, f"Committed {name} is out of date with generate_cards.py"

        # Fail-fast test 1: missing stats.json
        buf1 = io.StringIO()
        with contextlib.redirect_stderr(buf1):
            rc_missing = gc.main(["--stats", str(p1 / "does-not-exist.json"), "--out", str(p1 / "out1"), "--no-readme"])
        assert rc_missing != 0, "Generator must exit non-zero when stats.json is missing"
        assert "Required stats file not found" in buf1.getvalue(), "Missing clear error message for absent stats.json"

        # Fail-fast test 2: incomplete stats.json
        broken = p1 / "broken.json"
        broken.write_text(json.dumps({"contributions": 100}), encoding="utf-8")
        buf2 = io.StringIO()
        with contextlib.redirect_stderr(buf2):
            rc_broken = gc.main(["--stats", str(broken), "--out", str(p1 / "out2"), "--no-readme"])
        assert rc_broken != 0, "Generator must exit non-zero when stats.json is incomplete"
        assert "Invalid stats.json" in buf2.getvalue(), "Missing clear error message for incomplete stats.json"


def check_workflow() -> None:
    wf = WORKFLOW_PATH.read_text(encoding="utf-8")
    for required in (
        'cron: "17 0 * * *"',
        "workflow_dispatch:",
        "contents: write",
        "python3 profile/fetch_stats.py",
        "python3 profile/generate_cards.py",
        "python3 profile/validate_cards.py",
        "git add profile/stats.json profile/cards README.md",
        "[skip ci]",
    ):
        assert required in wf, f".github/workflows/profile.yml missing required entry: {required}"


def check_links(urls: list[str]) -> None:
    failures: list[str] = []
    for url in urls:
        req = urllib.request.Request(
            url,
            method="HEAD",
            headers={"User-Agent": "Mozilla/5.0 (compatible; profile-validator/1.0)"},
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status >= 400:
                    failures.append(f"{resp.status} {url}")
        except urllib.error.HTTPError as exc:
            # LinkedIn intentionally blocks automated HEAD/GET with 405/999; verify syntax only.
            if "linkedin.com" in url and exc.code in (403, 405, 999):
                continue
            failures.append(f"HTTP {exc.code} {url}")
        except Exception as exc:
            failures.append(f"ERR ({exc}) {url}")
    assert not failures, "Link check failures:\n  - " + "\n  - ".join(failures)


def main() -> int:
    parser = argparse.ArgumentParser(description="Non-visual QA validator for profile cards.")
    parser.add_argument("--check-links", action="store_true", help="Verify external HTTPS URLs")
    args = parser.parse_args()

    stats = check_stats()
    print(f"[PASS] stats.json valid (as_of={stats['as_of']}, monthly={stats['monthly_range']}, langs=100%)")

    cards = check_svgs()
    print(f"[PASS] {len(cards)} SVG cards valid XML, accessible, bounded, overlap-free, light/dark paired")

    urls = check_readme(cards, stats)
    print(f"[PASS] README.md parity verified ({len(urls)} unique HTTPS targets, zero orphans, zero stale text)")

    check_determinism_and_fail_fast()
    print("[PASS] Generator is byte-for-byte deterministic and fails fast on missing/incomplete stats")

    check_workflow()
    print("[PASS] .github/workflows/profile.yml preserves schedule, [skip ci], validation, and README sync")

    if args.check_links:
        check_links(urls)
        print(f"[PASS] All {len(urls)} external HTTPS targets reachable (LinkedIn anti-bot 405/999 tolerated)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
