"""Draw one cherry blossom per active week, oldest on the left."""
import json
import math
from html import escape
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render(data, dark):
    paper, ink, leaf = ("#142d34", "#f3dbb5", "#7fa6a0") if dark else (
        "#fae8cb", "#30251e", "#25505b"
    )
    weeks = data["weeks"]
    counts = [sum(day["count"] for day in week) for week in weeks]
    peak = max(counts, default=0)
    start = date.fromisoformat(weeks[0][0]["date"])
    end = date.fromisoformat(weeks[-1][-1]["date"])
    petals = "".join(f'<use href="#petal" transform="rotate({a})"/>' for a in range(0, 360, 72))
    parts = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 182" width="900" height="182">
<title>{sum(counts)} contributions across {sum(c > 0 for c in counts)} active weeks</title>
<style>
  .drift {{ opacity: 0 }}
  @media (prefers-reduced-motion: no-preference) {{
    .drift {{ animation: fall 7s ease-in-out infinite }}
    @keyframes fall {{
      15% {{ opacity: .85 }}
      55% {{ transform: translate(-17px, 24px) rotate(95deg); opacity: .75 }}
      100% {{ transform: translate(-12px, 49px) rotate(170deg); opacity: 0 }}
    }}
  }}
</style>
<defs>
  <g id="petal">
    <path d="M0 1C-10 -5 -10 -16 -3 -16L0 -13L3 -16C10 -16 10 -5 0 1" stroke="#84291e" stroke-width=".6"/>
    <path d="M0 0L-2 -8M0 0L2 -6" stroke="#ffdc99" stroke-width=".75"/>
    <circle cx="-2" cy="-8" r="1" fill="#ffe8b4"/>
  </g>
  <g id="flower">{petals}<circle r="2.3" fill="#ffdc99"/></g>
  <g id="leaf">
    <path d="M0 0Q10 -16 29 -8Q16 7 0 0" fill="{leaf}"/>
    <path d="M0 0L24 -7" stroke="{paper}" stroke-width=".7"/>
  </g>
</defs>
<rect width="900" height="182" fill="{paper}"/>
<g fill="{ink}" font-family="Georgia,serif" font-size="26">
  <text x="24" y="36">{sum(counts):,} contributions</text>
  <text x="876" y="36" text-anchor="end" font-style="italic">{data['active_days']} active days</text>
</g>"""]
    flowers = []
    falling = []
    points = []
    for i, count in enumerate(counts):
        x = round(28 + 844 * i / max(1, len(counts) - 1))
        y = round(98 + 8 * math.sin(i / 4) + 3 * math.sin(i))
        points.append(f"{x},{y}")
        side = 1 if i % 2 else -1
        if count:
            offset = side * (21 + (i * 7) % 9)
            size = 0.45 + 0.52 * math.sqrt(count / peak)
            color = "#cf3826" if count * 3 >= peak else "#ed8661"
            if count >= peak * 0.5 and len(falling) < 4:
                delay = len(falling) * 1.9
                falling.append(
                    f'<g transform="translate({x} {y+offset})">'
                    f'<g class="drift" style="animation-delay:-{delay:.1f}s">'
                    f'<use href="#petal" fill="{color}" transform="scale(.56)"/></g></g>'
                )
            parts.append(f'<path d="M{x-10} {y}q10 0 10 {offset}" fill="none" stroke="{ink}" stroke-width="1.4"/>')
            flowers.append(f'<use href="#flower" fill="{color}" transform="translate({x} {y+offset}) rotate({i*37}) scale({size:.3f})"/>')
        elif i % 3 == 0:
            parts.append(f'<use href="#leaf" transform="translate({x} {y}) rotate({side * (22 + i % 35)})"/>')

    branch = " ".join(points)
    parts.append(f'<polyline points="0,102 {branch} 900,96" stroke="{ink}" stroke-width="3" fill="none"/>')
    parts.extend(flowers)
    parts.extend(falling)
    parts.append(f"""<g font-family="Georgia,serif" font-size="16" fill="{ink}">
  <text x="24" y="168">{start:%b %Y}</text>
  <text x="876" y="168" text-anchor="end">{end:%b %Y}</text>
</g>
</svg>""")
    return "\n".join(parts) + "\n"


def update_languages(languages):
    readme = ROOT / "README.md"
    before, rest = readme.read_text(encoding="utf-8").split("<!-- languages -->")
    _, after = rest.split("<!-- /languages -->")
    shares = " · ".join(
        f"{escape(item['name'])} **{item['pct']:.1f}%**" for item in languages
    )
    readme.write_text(
        f"{before}<!-- languages -->\nShare of code by bytes across my public projects\n\n"
        f"{shares}\n<!-- /languages -->{after}", encoding="utf-8"
    )


if __name__ == "__main__":
    data = json.loads((ROOT / "data/github_data.json").read_text(encoding="utf-8"))
    update_languages(data["languages"])
    for theme in ("light", "dark"):
        output = ROOT / "assets" / f"cherry-{theme}.svg"
        output.write_text(render(data, theme == "dark"), encoding="utf-8")
