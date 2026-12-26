#!/usr/bin/env python3
"""
Render GitHub's Activity Overview crosshair/radar chart as a self-contained
animated terminal-style SVG (activity-overview.svg).
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "activity-overview.svg")

# Percentages matching GitHub's Activity overview
COMMITS = int(os.environ.get("ACT_COMMITS", 85))
PRS = int(os.environ.get("ACT_PRS", 9))
ISSUES = int(os.environ.get("ACT_ISSUES", 6))
REVIEWS = int(os.environ.get("ACT_REVIEWS", 0))
USER = os.environ.get("GH_PROFILE_USER", "AshkanTheFirst")

W, H = 860, 340
TITLEBAR_H = 30
PAD = 22

BG = "#0a0e14"
BG2 = "#0d1420"
FRAME = "#1f6feb"
MUTED = "#7d8590"
TEXT = "#e6edf3"
GREEN = "#39d353"
GREEN_FILL = "rgba(57, 211, 83, 0.25)"

CX, CY = W / 2, TITLEBAR_H + (H - TITLEBAR_H) / 2
ARM = 112  # half-length of each axis

def clamp_pct(p):
    return max(0.0, min(100.0, float(p))) / 100.0

# Coordinates for the 4 vertices along the axes
# Give a tiny minimum radius of 3px for 0% only on the polygon center so the line stays clean
top_y = CY - ARM * clamp_pct(REVIEWS)
right_x = CX + ARM * clamp_pct(ISSUES)
bottom_y = CY + ARM * clamp_pct(PRS)
left_x = CX - ARM * clamp_pct(COMMITS)

poly_pts = f"{CX:.1f},{top_y:.1f} {right_x:.1f},{CY:.1f} {CX:.1f},{bottom_y:.1f} {left_x:.1f},{CY:.1f}"

css = """
@keyframes fadeIn {
  from { opacity: 0; }
  to   { opacity: 1; }
}
@keyframes popIn {
  from { opacity: 0; transform: scale(0.85); }
  to   { opacity: 1; transform: scale(1); }
}
.poly { opacity: 0; transform-origin: 430px 185px; animation: popIn 0.7s cubic-bezier(.2,.8,.2,1) 0.25s forwards; }
.dot  { opacity: 0; animation: fadeIn 0.4s ease 0.55s forwards; }
.lbl  { opacity: 0; animation: fadeIn 0.5s ease 0.15s forwards; }
""".strip()

parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
    f'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">',
    f'<style>{css}</style>',
    '<defs>'
    f'<linearGradient id="abg" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>'
    '</defs>',
    f'<rect width="{W}" height="{H}" rx="12" fill="url(#abg)"/>',
    f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" '
    f'fill="none" stroke="{FRAME}" stroke-width="1" stroke-opacity="0.55"/>',
    f'<line x1="0" y1="{TITLEBAR_H}" x2="{W}" y2="{TITLEBAR_H}" stroke="{FRAME}" stroke-opacity="0.35"/>',
]

for i, dotcol in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
    parts.append(f'<circle cx="{PAD + i*16}" cy="{TITLEBAR_H/2}" r="5" fill="{dotcol}"/>')

parts.append(
    f'<text x="{W/2}" y="{TITLEBAR_H/2 + 4}" fill="{MUTED}" font-size="12" '
    f'text-anchor="middle">{USER}@github: ~/activity --overview</text>'
)

# Axes
parts.append(f'<line x1="{CX:.1f}" y1="{CY - ARM:.1f}" x2="{CX:.1f}" y2="{CY + ARM:.1f}" stroke="{GREEN}" stroke-width="2" stroke-linecap="round"/>')
parts.append(f'<line x1="{CX - ARM:.1f}" y1="{CY:.1f}" x2="{CX + ARM:.1f}" y2="{CY:.1f}" stroke="{GREEN}" stroke-width="2" stroke-linecap="round"/>')

# Filled radar polygon
parts.append(f'<polygon class="poly" points="{poly_pts}" fill="{GREEN_FILL}" stroke="{GREEN}" stroke-width="2" stroke-linejoin="round"/>')

# Vertex dots (only show dots for > 0%, just like GitHub)
for (px, py, val) in [(CX, top_y, REVIEWS), (right_x, CY, ISSUES), (CX, bottom_y, PRS), (left_x, CY, COMMITS)]:
    if val > 0:
        parts.append(f'<circle class="dot" cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{TEXT}" stroke="{GREEN}" stroke-width="2.5"/>')

# Labels
# Top: Code review
parts.append(f'<text class="lbl" x="{CX:.1f}" y="{CY - ARM - 14:.1f}" fill="{MUTED}" font-size="13" text-anchor="middle">Code review</text>')
# Bottom: Pull requests
parts.append(f'<text class="lbl" x="{CX:.1f}" y="{CY + ARM + 20:.1f}" fill="{TEXT}" font-size="13" font-weight="700" text-anchor="middle">{PRS}%</text>')
parts.append(f'<text class="lbl" x="{CX:.1f}" y="{CY + ARM + 37:.1f}" fill="{MUTED}" font-size="13" text-anchor="middle">Pull requests</text>')
# Left: Commits
parts.append(f'<text class="lbl" x="{CX - ARM - 18:.1f}" y="{CY - 4:.1f}" fill="{TEXT}" font-size="13" font-weight="700" text-anchor="end">{COMMITS}%</text>')
parts.append(f'<text class="lbl" x="{CX - ARM - 18:.1f}" y="{CY + 14:.1f}" fill="{MUTED}" font-size="13" text-anchor="end">Commits</text>')
# Right: Issues
parts.append(f'<text class="lbl" x="{CX + ARM + 18:.1f}" y="{CY - 4:.1f}" fill="{TEXT}" font-size="13" font-weight="700" text-anchor="start">{ISSUES}%</text>')
parts.append(f'<text class="lbl" x="{CX + ARM + 18:.1f}" y="{CY + 14:.1f}" fill="{MUTED}" font-size="13" text-anchor="start">Issues</text>')

parts.append("</svg>")

svg = "".join(parts)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print(f"wrote {OUT} ({len(svg)} bytes)")
