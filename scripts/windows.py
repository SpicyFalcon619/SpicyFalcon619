"""Draws the still parts of the profile: one tiled window per project, and the bar above each section.

What the windows say lives in work.json, their pictures in assets/shots. Run it after changing either one:

    python scripts/windows.py
"""

import base64
import html
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# The same night as the terminal card and the skyline.
BG, LINE, MUTED, TEXT, SOFT = "#0A0D12", "#1B2540", "#6F80A6", "#E6EDF7", "#A9B6D0"
SKY, BLUE, AMBER = "#38BDF8", "#4D8DFF", "#FFB454"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"

W, H, BAR, SHOT = 416, 352, 28, 224
SECTIONS = [("work", "Selected work"), ("stack", "Stack"), ("week", "This week")]
esc = html.escape


def window(p: dict) -> str:
    with open(os.path.join(ROOT, "assets", "shots", p["id"] + ".webp"), "rb") as f:
        shot = base64.b64encode(f.read()).decode()
    y = BAR + SHOT
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(p["title"])}">',
         f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{SKY}"/><stop offset=".45" stop-color="{BLUE}"/><stop offset="1" stop-color="{LINE}"/></linearGradient>'
         f'<clipPath id="c"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="7"/></clipPath></defs>',
         f"<style>text{{font-family:{MONO};white-space:pre}}</style>",
         f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/>',
         f'<text x="13" y="19" font-size="11.500" fill="{MUTED}">{esc(p["path"])}</text>',
         f'<text x="{W - 13}" y="19" font-size="11.500" fill="{AMBER}" text-anchor="end">{esc(p["mark"])}</text>',
         f'<image href="data:image/webp;base64,{shot}" x="0" y="{BAR}" width="{W}" height="{SHOT}" preserveAspectRatio="xMidYMin slice"/>',
         f'<path d="M0 {BAR}.5H{W}M0 {y}.5H{W}" stroke="{LINE}"/>',
         f'<text x="14" y="{y + 30}" font-size="17" font-weight="700" fill="{TEXT}">{esc(p["title"])}</text>',
         f'<text x="{W - 13}" y="{y + 29}" font-size="11.500" fill="{MUTED}" text-anchor="end">{esc(p["with"])}</text>']
    for i, line in enumerate(p["text"]):
        o.append(f'<text x="14" y="{y + 56 + i * 19}" font-size="12.400" fill="{SOFT}">{esc(line)}</text>')
    o.append(f'</g><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="7" fill="none" stroke="url(#g)" stroke-width="1.500"/></svg>')
    return "".join(o)


def bar(now: int, note: str) -> str:
    """The strip on top of a tiling desktop: one number for each workspace, the open one lit."""
    w, h = 860, 38
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(SECTIONS[now][1])}">',
         f"<style>text{{font-family:{MONO};font-size:13px}}</style>",
         f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7" fill="{BG}" stroke="{LINE}"/>']
    for i in range(len(SECTIONS)):
        x = 9 + i * 30
        if i == now:
            o.append(f'<rect x="{x}" y="8" width="26" height="22" rx="4" fill="{SKY}"/>')
        o.append(f'<text x="{x + 13}" y="23.500" text-anchor="middle" fill="{BG if i == now else MUTED}" font-weight="{700 if i == now else 400}">{i + 1}</text>')
    o.append(f'<text x="{w / 2}" y="23.500" text-anchor="middle" fill="{TEXT}" font-weight="700">{esc(SECTIONS[now][1])}</text>')
    o.append(f'<text x="{w - 16}" y="23.500" text-anchor="end" fill="{MUTED}">{esc(note)}</text></svg>')
    return "".join(o)


def write(name: str, svg: str) -> None:
    path = os.path.join(ROOT, "assets", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"wrote assets/{name}, {len(svg) // 1024} KB")


def main() -> None:
    with open(os.path.join(ROOT, "work.json"), encoding="utf-8") as f:
        work = json.load(f)
    for p in work:
        write(f"work/{p['id']}.svg", window(p))
    for i, note in enumerate([f"{len(work)} windows open", "what I build with", "from WakaTime, every night"]):
        write(f"bar-{SECTIONS[i][0]}.svg", bar(i, note))


if __name__ == "__main__":
    main()
