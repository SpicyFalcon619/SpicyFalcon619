"""Draws the coding week as a system monitor. The numbers are the ones WakaTime writes into README.md every night.

    python scripts/week.py --out dist/week.svg
"""

import argparse
import html
import os
import re

BG, LINE, MUTED, TEXT = "#0A0D12", "#1B2540", "#6F80A6", "#DCE6F7"
COLOURS = ["#38BDF8", "#4D8DFF", "#7C9BFF", "#FFB454", "#5FD3C4", "#93A5CF"]
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
W, CELLS, CELL = 860, 50, 8


def read(text: str) -> tuple:
    block = re.search(r"<!--START_SECTION:waka-->(.*?)<!--END_SECTION:waka-->", text, re.S)
    block = block.group(1) if block else ""
    total = re.search(r"Total Time: (.+)", block)
    rows = re.findall(r"^(\S.*?)\s{2,}((?:\d+ (?:hrs?|mins?|secs?) ?)+)\s+\S+\s+([\d.]+) %", block, re.M)
    return (total.group(1).strip() if total else ""), [(n, t.strip(), float(p)) for n, t, p in rows]


def render(total: str, rows: list) -> str:
    h = 74 + max(1, len(rows)) * 30 + 14
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="This week: {html.escape(total or "nothing yet")} of coding">',
         f"<style>text{{font:13.500px {MONO}}}.r{{clip-path:inset(0 100% 0 0);animation:go .9s steps({CELLS // 2},end) var(--t) forwards}}@keyframes go{{to{{clip-path:inset(0)}}}}"
         "@media (prefers-reduced-motion:reduce){.r{clip-path:none;animation:none}}</style>",
         f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="8" fill="{BG}" stroke="{LINE}"/>',
         f'<rect x="16.500" y="24.500" width="{W - 33}" height="{h - 41}" rx="5" fill="none" stroke="{LINE}"/>',
         f'<rect x="32" y="14" width="64" height="20" fill="{BG}"/><text x="40" y="29" fill="{COLOURS[0]}">coding</text>']
    side = f"{total} in seven days" if total else "nothing measured yet"
    o.append(f'<rect x="{W - 48 - len(side) * 8.200}" y="14" width="{len(side) * 8.200 + 16}" height="20" fill="{BG}"/><text x="{W - 40}" y="29" fill="{TEXT}" text-anchor="end">{html.escape(side)}</text>')
    best = max([p for _, _, p in rows] + [1])
    for i, (name, time, share) in enumerate(rows):
        y = 62 + i * 30
        c = COLOURS[i % len(COLOURS)]
        lit = max(1, round(share / best * CELLS))
        o.append(f'<text x="40" y="{y + 11}" fill="{TEXT}">{html.escape(name)}</text>')
        o.append("".join(f'<rect x="{170 + k * CELL}" y="{y}" width="{CELL - 2}" height="13" fill="#131A2A"/>' for k in range(lit, CELLS)))
        o.append(f'<g class="r" style="--t:{i * 0.12:.2f}s">' + "".join(f'<rect x="{170 + k * CELL}" y="{y}" width="{CELL - 2}" height="13" fill="{c}" opacity="{0.45 + 0.55 * (k + 1) / lit:.2f}"/>' for k in range(lit)) + "</g>")
        o.append(f'<text x="{W - 116}" y="{y + 11}" fill="{MUTED}" text-anchor="end">{html.escape(time)}</text><text x="{W - 40}" y="{y + 11}" fill="{TEXT}" text-anchor="end">{share:.1f}%</text>')
    o.append("</svg>")
    return "".join(o)


def main() -> None:
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    ap = argparse.ArgumentParser()
    ap.add_argument("--readme", default=os.path.join(root, "README.md"))
    ap.add_argument("--out", default="dist/week.svg")
    a = ap.parse_args()
    with open(a.readme, encoding="utf-8") as f:
        total, rows = read(f.read())
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(render(total, rows))
    print(f"wrote {a.out}: {len(rows)} languages")


if __name__ == "__main__":
    main()
