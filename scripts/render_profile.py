#!/usr/bin/env python3
"""Render light and dark Swiss-editorial + pixel-craft SVG plates into assets/."""
import base64
import datetime
import json
import math
import os
import sys
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA_PATH = os.path.join(ROOT, "data", "github_data.json")
FONTS_DIR = os.path.join(ROOT, "fonts")
OUT_DIR = os.path.join(ROOT, "assets")

sys.path.insert(0, HERE)
from hero_paths import HERO_PATHS  # noqa: E402

W = 880

THEMES = {
    "light": {
        "bg": "#F3EFE7",
        "surface": "#EAE4D8",
        "surface_alt": "#DFD8CA",
        "ink": "#161614",
        "ink_soft": "#4A463F",
        "muted": "#7A7469",
        "rule": "#CBC3B4",
        "frame": "#1B1B18",
        "accent": "#C43827",
        "accent_alt": "#1E4AA8",
        "heat": ["#E6E0D4", "#B9B1A2", "#7E776B", "#2C2B27", "#C43827"],
        "langs": ["#161614", "#C43827", "#1E4AA8", "#6B655B", "#B3AB9C"],
    },
    "dark": {
        "bg": "#0E1116",
        "surface": "#151A22",
        "surface_alt": "#1D2430",
        "ink": "#ECE8DF",
        "ink_soft": "#B0A99D",
        "muted": "#7A756C",
        "rule": "#28303C",
        "frame": "#3A4354",
        "accent": "#DC4F3C",
        "accent_alt": "#5A86DE",
        "heat": ["#181E27", "#313B49", "#6A7382", "#D4CFC5", "#DC4F3C"],
        "langs": ["#ECE8DF", "#DC4F3C", "#5A86DE", "#8B8478", "#3B4454"],
    },
}

FONT_SPECS = {
    "serif": ("Instrument Serif", "normal", 400, "instrument-serif-400.woff"),
    "serif-i": ("Instrument Serif", "italic", 400, "instrument-serif-400-italic.woff"),
    "mono-400": ("IBM Plex Mono", "normal", 400, "ibm-plex-mono-400.woff"),
    "mono-500": ("IBM Plex Mono", "normal", 500, "ibm-plex-mono-500.woff"),
    "mono-600": ("IBM Plex Mono", "normal", 600, "ibm-plex-mono-600.woff"),
    "sans-400": ("IBM Plex Sans", "normal", 400, "ibm-plex-sans-400.woff"),
    "sans-500": ("IBM Plex Sans", "normal", 500, "ibm-plex-sans-500.woff"),
    "sans-600": ("IBM Plex Sans", "normal", 600, "ibm-plex-sans-600.woff"),
}

SERIF = "'Instrument Serif', Georgia, serif"
MONO = "'IBM Plex Mono', Consolas, ui-monospace, monospace"
SANS = "'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
PIXEL = MONO

_FONT_CACHE = {}


def font_face_css(keys):
    rules = []
    for key in keys:
        if key not in _FONT_CACHE:
            family, style, weight, filename = FONT_SPECS[key]
            path = os.path.join(FONTS_DIR, filename)
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            _FONT_CACHE[key] = (
                f"@font-face{{font-family:'{family}';font-style:{style};"
                f"font-weight:{weight};src:url('data:font/woff;base64,{b64}') format('woff');}}"
            )
        rules.append(_FONT_CACHE[key])
    return "".join(rules)


def wrap_svg(width, height, style_css, body, label="Profile graphic"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{escape(label)}">\n'
        f"<style>\n{style_css}\n</style>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def render_glyph_group(key, x, y, fill):
    info = HERO_PATHS[key]
    scale = info["scale"]
    parts = [f'<g transform="translate({x}, {y})" fill="{fill}">']
    for gx, d in info["glyphs"]:
        parts.append(f'<path d="{d}" transform="translate({gx}, 0) scale({scale}, {-scale})"/>')
    parts.append("</g>")
    return "".join(parts)


def render_hero(theme_name, t, data):
    css = (
        font_face_css(["mono-400", "mono-500", "mono-600", "sans-400"])
        + """
        @keyframes pulseSq { 0%, 100% { opacity: 1; } 50% { opacity: 0.28; } }
        @keyframes cloudDriftA { 0% { transform: translateX(-52px); } 100% { transform: translateX(356px); } }
        @keyframes cloudDriftB { 0% { transform: translateX(350px); } 100% { transform: translateX(-64px); } }
        @keyframes voxelFloat { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
        @keyframes boatGlide { 0% { transform: translateX(-28px); } 100% { transform: translateX(352px); } }
        @keyframes rippleShift { 0%, 100% { transform: translateX(0px); } 50% { transform: translateX(6px); } }
        @keyframes waveBar { 0%, 100% { transform: scaleY(0.28); } 50% { transform: scaleY(1); } }
        .pulse-sq { animation: pulseSq 3.2s steps(2, end) infinite; }
        .cloud-a { animation: cloudDriftA 42s linear infinite; }
        .cloud-b { animation: cloudDriftB 56s linear infinite; }
        .voxel-bob { animation: voxelFloat 6.5s ease-in-out infinite; }
        .boat { animation: boatGlide 34s linear infinite; }
        .ripple { animation: rippleShift 7s ease-in-out infinite; }
        """
    )

    # Isometric voxel cube geometry centered at (606, 114), radius r=20
    cx, cy, r = 606, 114, 21
    dx = round(r * math.cos(math.radians(30)), 2)  # ~18.19
    dy = round(r * math.sin(math.radians(30)), 2)  # 10.5
    top_pts = f"{cx},{cy - r} {cx + dx},{cy - dy} {cx},{cy} {cx - dx},{cy - dy}"
    left_pts = f"{cx - dx},{cy - dy} {cx},{cy} {cx},{cy + r} {cx - dx},{cy + dy}"
    right_pts = f"{cx},{cy} {cx + dx},{cy - dy} {cx + dx},{cy + dy} {cx},{cy + r}"

    # 36 acoustic harmonic bars inside right scene (x=542..846, baseline y=296)
    wave_bars = []
    num_bars = 36
    heights = [
        7, 10, 14, 9, 18, 22, 13, 8, 16, 24, 27, 19,
        12, 21, 28, 23, 15, 11, 20, 26, 22, 14, 9, 17,
        24, 18, 11, 15, 22, 16, 9, 13, 18, 12, 8, 6,
    ]
    for i in range(num_bars):
        bx = 544 + i * 8.4
        bh = heights[i]
        by = 298 - bh
        dur = 1.6 + (i % 7) * 0.22
        delay = -round((i * 0.17) % 2.4, 2)
        bar_fill = t["accent"] if i in (14, 15) else (t["accent_alt"] if i in (9, 10, 24) else t["ink_soft"])
        wave_bars.append(
            f'<rect x="{bx:.1f}" y="{by}" width="3.5" height="{bh}" fill="{bar_fill}" '
            f'style="transform-origin:{bx:.1f}px 298px;animation:waveBar {dur:.2f}s ease-in-out {delay}s infinite"/>'
        )
    wave_svg = "".join(wave_bars)

    # Woodcut horizontal hatch lines across the main mountain slope
    hatch_lines = []
    for hy in range(166, 224, 4):
        frac = (hy - 166) / 58.0
        hx1 = 708 - frac * 22
        hx2 = 744 + frac * 46
        hatch_lines.append(f'<line x1="{hx1:.1f}" y1="{hy}" x2="{hx2:.1f}" y2="{hy}" stroke="{t["bg"]}" stroke-width="1" opacity="0.55"/>')
    hatch_svg = "".join(hatch_lines)

    # Drafting elevation lines inside sky
    sky_grid = "".join(
        f'<line x1="524" y1="{gy}" x2="864" y2="{gy}" stroke="{t["rule"]}" stroke-width="0.75" opacity="0.55"/>'
        for gy in (84, 118, 152, 186)
    )

    repos_n = data.get("original_repos_count", 12)

    body = f"""
  <rect x="0" y="0" width="{W}" height="356" fill="{t['bg']}"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="355" fill="none" stroke="{t['frame']}" stroke-width="1"/>

  <!-- Top Swiss Index Bar -->
  <line x1="0" y1="36" x2="{W}" y2="36" stroke="{t['rule']}" stroke-width="1"/>
  <text x="24" y="22" font-family="{MONO}" font-size="10.5" font-weight="500" letter-spacing="1.8" fill="{t['muted']}">01 / BEANER67</text>
  <text x="244" y="22" font-family="{MONO}" font-size="10.5" font-weight="400" letter-spacing="1.4" fill="{t['muted']}">CHUMOUKEDIMA · MANIPUR · IN</text>
  <rect x="614" y="15" width="6" height="6" fill="{t['accent']}" class="pulse-sq"/>
  <text x="856" y="22" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="500" letter-spacing="1.4" fill="{t['ink_soft']}">B.TECH CSE '27 · LARP LABS AI</text>

  <!-- Vertical Split -->
  <line x1="508" y1="36" x2="508" y2="356" stroke="{t['rule']}" stroke-width="1"/>

  <!-- Left Masthead -->
  <text x="24" y="66" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="2.0" fill="{t['accent']}">YOIHENBA MONGJAM</text>
  {render_glyph_group('yoihenba', 22, 143, t['ink'])}
  {render_glyph_group('mongjam', 26, 222, t['ink'])}

  <line x1="24" y1="244" x2="484" y2="244" stroke="{t['rule']}" stroke-width="1"/>
  <text x="24" y="266" font-family="{MONO}" font-size="11" font-weight="600" letter-spacing="1.5" fill="{t['ink']}">CREATIVE TECHNOLOGIST &amp; AI ENGINEER</text>
  <text x="24" y="288" font-family="{SANS}" font-size="13.2" font-weight="400" fill="{t['ink_soft']}">Building at the seam between code and play:</text>
  <text x="24" y="307" font-family="{SANS}" font-size="13.2" font-weight="400" fill="{t['ink_soft']}">hand-tracked instruments, CV systems, game mods, and retro tools.</text>

  <!-- Bottom Left Spec Strip -->
  <line x1="0" y1="322" x2="508" y2="322" stroke="{t['rule']}" stroke-width="1"/>
  <line x1="172" y1="322" x2="172" y2="356" stroke="{t['rule']}" stroke-width="1"/>
  <line x1="340" y1="322" x2="340" y2="356" stroke="{t['rule']}" stroke-width="1"/>
  <text x="24" y="343" font-family="{MONO}" font-size="9.5" font-weight="500" letter-spacing="1.1" fill="{t['muted']}">ORIGIN <tspan fill="{t['ink']}">MANIPUR</tspan></text>
  <text x="190" y="343" font-family="{MONO}" font-size="9.5" font-weight="500" letter-spacing="1.1" fill="{t['muted']}">BUILDS <tspan fill="{t['ink']}">{repos_n} REPOS</tspan></text>
  <text x="358" y="343" font-family="{MONO}" font-size="9.5" font-weight="500" letter-spacing="1.1" fill="{t['muted']}">WEB <tspan fill="{t['accent_alt']}">PORTFOLIO XP</tspan></text>

  <!-- Right Visual Plate: Animated Woodblock, Voxel & Waveform Study -->
  <defs>
    <clipPath id="scene-clip-{theme_name}">
      <rect x="524" y="52" width="340" height="256"/>
    </clipPath>
  </defs>
  <rect x="524" y="52" width="340" height="256" fill="{t['surface']}"/>
  <g clip-path="url(#scene-clip-{theme_name})">
    {sky_grid}

    <!-- Woodblock Cinnabar Sun / Moon Disc -->
    <circle cx="804" cy="100" r="24" fill="{t['accent']}"/>
    <rect x="774" y="111" width="60" height="2" fill="{t['surface']}"/>
    <rect x="774" y="117" width="60" height="2" fill="{t['surface']}"/>

    <!-- Drifting 1-bit Pixel Clouds -->
    <g class="cloud-a">
      <rect x="524" y="76" width="36" height="4" fill="{t['bg']}"/>
      <rect x="530" y="72" width="22" height="4" fill="{t['bg']}"/>
      <rect x="524" y="80" width="36" height="1" fill="{t['rule']}"/>
    </g>
    <g class="cloud-b">
      <rect x="524" y="132" width="46" height="4" fill="{t['bg']}"/>
      <rect x="534" y="128" width="24" height="4" fill="{t['bg']}"/>
      <rect x="524" y="136" width="46" height="1" fill="{t['rule']}"/>
    </g>

    <!-- Floating Isometric Voxel Cube (Minecraft / 3D Shaders) -->
    <g class="voxel-bob">
      <polygon points="{top_pts}" fill="{t['bg']}" stroke="{t['ink']}" stroke-width="1.2" stroke-linejoin="miter"/>
      <polygon points="{left_pts}" fill="{t['surface_alt']}" stroke="{t['ink']}" stroke-width="1.2" stroke-linejoin="miter"/>
      <polygon points="{right_pts}" fill="{t['ink']}" stroke="{t['ink']}" stroke-width="1.2" stroke-linejoin="miter"/>
      <line x1="{cx + 6}" y1="{cy - 2}" x2="{cx + 6}" y2="{cy + 16}" stroke="{t['bg']}" stroke-width="1"/>
      <line x1="{cx + 12}" y1="{cy - 5}" x2="{cx + 12}" y2="{cy + 13}" stroke="{t['bg']}" stroke-width="1"/>
      <rect x="{cx - 2}" y="{cy - r - 2}" width="4" height="4" fill="{t['accent']}"/>
    </g>

    <!-- Distant Stepped Manipur Ridge -->
    <polygon points="524,224 524,194 548,194 556,184 584,184 596,174 624,174 644,192 678,192 692,224" fill="{t['surface_alt']}"/>
    <!-- Main Woodblock Mountain -->
    <polygon points="622,224 662,188 678,188 708,158 728,158 762,186 792,186 824,206 864,206 864,224" fill="{t['ink_soft']}"/>
    {hatch_svg}
    <!-- Foreground Promontory + Pixel Pines -->
    <polygon points="758,224 786,204 812,204 832,192 864,192 864,224" fill="{t['ink']}"/>
    <rect x="836" y="180" width="4" height="12" fill="{t['ink']}"/>
    <rect x="834" y="184" width="8" height="4" fill="{t['ink']}"/>
    <rect x="848" y="176" width="4" height="16" fill="{t['ink']}"/>
    <rect x="846" y="180" width="8" height="4" fill="{t['ink']}"/>
    <rect x="844" y="185" width="12" height="3" fill="{t['ink']}"/>

    <!-- Loktak Waterline & Gliding Pixel Boat -->
    <rect x="524" y="224" width="340" height="42" fill="{t['bg']}"/>
    <line x1="524" y1="224" x2="864" y2="224" stroke="{t['ink']}" stroke-width="1.5"/>
    <g class="ripple" opacity="0.45">
      <line x1="548" y1="234" x2="602" y2="234" stroke="{t['muted']}" stroke-width="1"/>
      <line x1="654" y1="242" x2="734" y2="242" stroke="{t['muted']}" stroke-width="1"/>
      <line x1="762" y1="234" x2="830" y2="234" stroke="{t['muted']}" stroke-width="1"/>
      <line x1="576" y1="252" x2="644" y2="252" stroke="{t['muted']}" stroke-width="1"/>
      <line x1="712" y1="254" x2="788" y2="254" stroke="{t['muted']}" stroke-width="1"/>
    </g>
    <g class="boat">
      <rect x="524" y="220" width="22" height="3" fill="{t['ink']}"/>
      <rect x="528" y="223" width="14" height="1" fill="{t['ink']}"/>
      <rect x="532" y="216" width="4" height="4" fill="{t['ink']}"/>
      <rect x="542" y="218" width="2" height="2" fill="{t['accent']}"/>
    </g>

    <!-- WAVEform Acoustic Harmonic Strip -->
    <line x1="524" y1="266" x2="864" y2="266" stroke="{t['rule']}" stroke-width="1"/>
    {wave_svg}
  </g>
  <rect x="524.5" y="52.5" width="339" height="255" fill="none" stroke="{t['frame']}" stroke-width="1"/>

  <!-- Bottom Right Figure Caption -->
  <text x="524" y="339" font-family="{MONO}" font-size="9.5" font-weight="500" letter-spacing="1.1" fill="{t['muted']}">FIG. 01 / LOKTAK · VOXEL · WAVEFORM</text>
  <text x="864" y="339" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{t['muted']}">[+]</text>
"""
    return wrap_svg(W, 356, css, body, "Yoihenba Mongjam — Creative Technologist and AI Engineer")


def render_nav_tab(theme_name, t, idx_str, label, pip_color_key):
    css = font_face_css(["mono-500", "mono-600"])
    pip_color = t[pip_color_key]
    w, h = 220, 38
    body = f"""
  <rect x="3.5" y="0.5" width="{w - 7}" height="{h - 1}" fill="{t['bg']}" stroke="{t['frame']}" stroke-width="1"/>
  <rect x="16" y="15.5" width="7" height="7" fill="{pip_color}"/>
  <text x="32" y="23" font-family="{MONO}" font-size="10" font-weight="500" fill="{t['muted']}">{escape(idx_str)}</text>
  <text x="54" y="23" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.1" fill="{t['ink']}">{escape(label)}</text>
"""
    return wrap_svg(w, h, css, body, f"{idx_str} {label}")


def render_ledger(theme_name, t, data):
    css = (
        font_face_css(["serif", "mono-400", "mono-500", "mono-600"])
        + """
        @keyframes colReveal { from { opacity: 0.15; } to { opacity: 1; } }
        """
    )

    weeks = data.get("weeks", [])[-53:]
    max_day = max(data.get("max_day_count", 1), 1)

    def bucket(count):
        if count <= 0:
            return 0
        if count == 1:
            return 1
        if count <= 3:
            return 2
        if count <= max(5, int(max_day * 0.65)):
            return 3
        return 4

    # Grid geometry: x=42..598 (53 cols * 10.4px), y=72..145
    cell = 8.2
    step = 10.4
    ox, oy = 44, 72
    months = ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    month_labels = []
    last_month = None
    last_label_x = -999
    cols_svg = []

    for wi, week in enumerate(weeks):
        wx = ox + wi * step
        if week:
            # Find first day in week whose month changed
            for d in week:
                m_num = int(d["date"].split("-")[1])
                if m_num != last_month:
                    last_month = m_num
                    day_num = int(d["date"].split("-")[2])
                    if wi == 0 and day_num > 7:
                        break
                    if wx - last_label_x >= 22 and wx <= 575:
                        month_labels.append(
                            f'<text x="{wx:.1f}" y="61" font-family="{MONO}" font-size="8.5" '
                            f'font-weight="500" letter-spacing="0.8" fill="{t["muted"]}">{months[m_num]}</text>'
                        )
                        last_label_x = wx
                    break
        delay = round(wi * 0.015, 3)
        cells = []
        for d in week:
            wd = int(d["weekday"])
            cy = oy + wd * step
            b = bucket(int(d["count"]))
            cells.append(f'<rect x="{wx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" fill="{t["heat"][b]}"/>')
        cols_svg.append(f'<g style="animation:colReveal 0.6s ease-out {delay}s both">{"".join(cells)}</g>')

    # Intensity legend on right under matrix
    legend_cells = "".join(
        f'<rect x="{510 + i * 11}" y="152" width="8" height="8" fill="{t["heat"][i]}"/>'
        for i in range(5)
    )

    # Language ruler
    langs = data.get("languages", [])
    bar_x, bar_y, bar_w, bar_h = 24, 198, 568, 8
    lang_rects = []
    lang_legends = []
    cur_x = float(bar_x)
    total_pct = sum(float(l["pct"]) for l in langs) or 100.0
    leg_x = float(bar_x)

    for idx, l in enumerate(langs):
        col = t["langs"][idx % len(t["langs"])]
        pct = float(l["pct"])
        seg_w = (pct / total_pct) * bar_w
        if idx == len(langs) - 1:
            seg_w = (bar_x + bar_w) - cur_x
        lang_rects.append(f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{max(seg_w, 1.0):.2f}" height="{bar_h}" fill="{col}"/>')
        cur_x += seg_w

        short_name = "Jupyter" if l["name"] == "Jupyter Notebook" else l["name"]
        label_txt = f"{short_name} {pct:.1f}%"
        lang_legends.append(
            f'<rect x="{leg_x:.1f}" y="216" width="6" height="6" fill="{col}"/>'
            f'<text x="{leg_x + 10:.1f}" y="222" font-family="{MONO}" font-size="9.5" fill="{t["ink_soft"]}">{escape(label_txt)}</text>'
        )
        leg_x += 10 + len(label_txt) * 5.9 + 16

    contribs = data.get("total_contributions", 0)
    commits = data.get("total_commits", 0)
    repos = data.get("original_repos_count", 0)
    active = data.get("active_days", 0)
    updated = data.get("updated_at", "")

    body = f"""
  <rect x="0" y="0" width="{W}" height="236" fill="{t['bg']}"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="235" fill="none" stroke="{t['frame']}" stroke-width="1"/>

  <!-- Top Bar -->
  <line x1="0" y1="36" x2="{W}" y2="36" stroke="{t['rule']}" stroke-width="1"/>
  <text x="24" y="22" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.6" fill="{t['ink']}">02 / COMMIT LEDGER &amp; SIGNAL</text>
  <text x="856" y="22" text-anchor="end" font-family="{MONO}" font-size="9.8" font-weight="400" letter-spacing="1.1" fill="{t['muted']}">GITHUB GRAPHQL · UPDATED {escape(updated)}</text>

  <!-- Vertical Split -->
  <line x1="616" y1="36" x2="616" y2="236" stroke="{t['rule']}" stroke-width="1"/>

  <!-- Contribution Matrix -->
  {"".join(month_labels)}
  <text x="24" y="91" font-family="{MONO}" font-size="8.5" fill="{t['muted']}">M</text>
  <text x="24" y="112" font-family="{MONO}" font-size="8.5" fill="{t['muted']}">W</text>
  <text x="24" y="133" font-family="{MONO}" font-size="8.5" fill="{t['muted']}">F</text>
  {"".join(cols_svg)}

  <text x="24" y="159" font-family="{MONO}" font-size="8.8" fill="{t['muted']}">53-WEEK ACTIVITY MATRIX</text>
  <text x="503" y="159" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="{t['muted']}">LESS</text>
  {legend_cells}
  <text x="568" y="159" font-family="{MONO}" font-size="8.5" fill="{t['muted']}">MORE</text>

  <!-- Language Weight Ruler -->
  <line x1="0" y1="172" x2="616" y2="172" stroke="{t['rule']}" stroke-width="1"/>
  <text x="24" y="190" font-family="{MONO}" font-size="9.2" font-weight="500" letter-spacing="1.2" fill="{t['muted']}">ORIGINAL REPOSITORY WEIGHT</text>
  {"".join(lang_rects)}
  {"".join(lang_legends)}

  <!-- Right 2x2 Tabular Metrics -->
  <line x1="616" y1="136" x2="{W}" y2="136" stroke="{t['rule']}" stroke-width="1"/>
  <line x1="748" y1="36" x2="748" y2="236" stroke="{t['rule']}" stroke-width="1"/>

  <text x="634" y="59" font-family="{MONO}" font-size="9" font-weight="500" letter-spacing="1.1" fill="{t['muted']}">CONTRIBUTIONS</text>
  <text x="634" y="106" font-family="{SERIF}" font-size="42" fill="{t['ink']}">{contribs}</text>
  <text x="634" y="124" font-family="{MONO}" font-size="8.8" fill="{t['accent']}">PAST 53 WEEKS</text>

  <text x="766" y="59" font-family="{MONO}" font-size="9" font-weight="500" letter-spacing="1.1" fill="{t['muted']}">COMMITS</text>
  <text x="766" y="106" font-family="{SERIF}" font-size="42" fill="{t['ink']}">{commits}</text>
  <text x="766" y="124" font-family="{MONO}" font-size="8.8" fill="{t['muted']}">DEFAULT BRANCH</text>

  <text x="634" y="159" font-family="{MONO}" font-size="9" font-weight="500" letter-spacing="1.1" fill="{t['muted']}">ORIGINAL REPOS</text>
  <text x="634" y="206" font-family="{SERIF}" font-size="42" fill="{t['ink']}">{repos}</text>
  <text x="634" y="224" font-family="{MONO}" font-size="8.8" fill="{t['muted']}">PUBLIC NON-FORK</text>

  <text x="766" y="159" font-family="{MONO}" font-size="9" font-weight="500" letter-spacing="1.1" fill="{t['muted']}">ACTIVE DAYS</text>
  <text x="766" y="206" font-family="{SERIF}" font-size="42" fill="{t['ink']}">{active}</text>
  <text x="766" y="224" font-family="{MONO}" font-size="8.8" fill="{t['accent_alt']}">MAX {max_day}/DAY</text>
"""
    return wrap_svg(W, 236, css, body, "Commit Ledger and Language Weight")


def work_glyph(kind, t):
    """Crisp 24x24 architectural/pixel emblem inside 34x34 square frame at (68, 20)."""
    if kind == "voxel":
        # Minecraft skin head pixel emblem
        return (
            f'<rect x="77" y="29" width="16" height="16" fill="none" stroke="{t["ink"]}" stroke-width="1.3"/>'
            f'<rect x="77" y="29" width="16" height="4" fill="{t["ink"]}"/>'
            f'<rect x="80" y="36" width="3" height="3" fill="{t["accent"]}"/>'
            f'<rect x="87" y="36" width="3" height="3" fill="{t["accent"]}"/>'
            f'<rect x="83" y="40" width="4" height="2" fill="{t["ink_soft"]}"/>'
        )
    if kind == "keys":
        # Keycap + phoneme bar for Likhibi
        return (
            f'<rect x="76" y="28" width="18" height="14" fill="none" stroke="{t["ink"]}" stroke-width="1.3"/>'
            f'<rect x="79" y="31" width="3" height="3" fill="{t["ink"]}"/>'
            f'<rect x="84" y="31" width="3" height="3" fill="{t["accent"]}"/>'
            f'<rect x="89" y="31" width="2" height="3" fill="{t["ink"]}"/>'
            f'<rect x="79" y="37" width="12" height="2" fill="{t["ink_soft"]}"/>'
            f'<rect x="79" y="45" width="12" height="2" fill="{t["accent_alt"]}"/>'
        )
    if kind == "floor":
        # CCTV zone plan grid for Floor Ops
        return (
            f'<rect x="76" y="28" width="18" height="18" fill="none" stroke="{t["ink"]}" stroke-width="1.2"/>'
            f'<line x1="85" y1="28" x2="85" y2="46" stroke="{t["muted"]}" stroke-width="1"/>'
            f'<line x1="76" y1="37" x2="94" y2="37" stroke="{t["muted"]}" stroke-width="1"/>'
            f'<rect x="78" y="30" width="5" height="5" fill="{t["accent"]}"/>'
            f'<rect x="87" y="39" width="5" height="5" fill="{t["ink"]}"/>'
        )
    if kind == "gaze":
        # Optical reticle + gaze vector for De-cue
        return (
            f'<rect x="76" y="31" width="18" height="12" fill="none" stroke="{t["ink"]}" stroke-width="1.2"/>'
            f'<circle cx="85" cy="37" r="3.2" fill="{t["accent"]}"/>'
            f'<line x1="85" y1="26" x2="85" y2="30" stroke="{t["ink_soft"]}" stroke-width="1.2"/>'
            f'<line x1="85" y1="44" x2="85" y2="48" stroke="{t["ink_soft"]}" stroke-width="1.2"/>'
        )
    if kind == "wave":
        # 5-bar stepped waveform for WAVEform
        return (
            f'<rect x="76" y="36" width="2.5" height="7" fill="{t["ink_soft"]}"/>'
            f'<rect x="80" y="32" width="2.5" height="14" fill="{t["ink"]}"/>'
            f'<rect x="84" y="28" width="2.5" height="20" fill="{t["accent_alt"]}"/>'
            f'<rect x="88" y="31" width="2.5" height="15" fill="{t["ink"]}"/>'
            f'<rect x="92" y="35" width="2.5" height="8" fill="{t["ink_soft"]}"/>'
        )
    # PixelPea: marching-ants dashed canvas square + brush pixel
    return (
        f'<rect x="76" y="28" width="18" height="18" fill="none" stroke="{t["ink"]}" stroke-width="1.2" stroke-dasharray="3 2"/>'
        f'<rect x="80" y="32" width="6" height="6" fill="{t["accent"]}"/>'
        f'<rect x="86" y="38" width="4" height="4" fill="{t["accent_alt"]}"/>'
    )


def render_arcade_head(theme_name, t):
    css = font_face_css(["mono-400", "mono-600"])
    body = f"""
  <rect x="0" y="0" width="{W}" height="38" fill="{t['surface']}"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="37" fill="none" stroke="{t['frame']}" stroke-width="1"/>
  <rect x="24" y="15.5" width="7" height="7" fill="{t['accent']}"/>
  <text x="39" y="22.5" font-family="{MONO}" font-size="10.2" font-weight="600" letter-spacing="1.5" fill="{t['ink']}">ARCADE REPLAY / PAC-MAN</text>
  <text x="856" y="22.5" text-anchor="end" font-family="{MONO}" font-size="9.5" font-weight="400" letter-spacing="1.1" fill="{t['muted']}">ANIMATED FROM BEANER67 COMMITS</text>
"""
    return wrap_svg(W, 38, css, body, "Pac-Man Contribution Replay Header")


def render_works_head(theme_name, t):
    css = font_face_css(["mono-400", "mono-600"])
    body = f"""
  <rect x="0" y="0" width="{W}" height="44" fill="{t['surface']}"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="43" fill="none" stroke="{t['frame']}" stroke-width="1"/>
  <text x="24" y="26" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.6" fill="{t['ink']}">03 / SELECTED BUILDS</text>
  <text x="856" y="26" text-anchor="end" font-family="{MONO}" font-size="9.8" font-weight="400" letter-spacing="1.1" fill="{t['muted']}">ORIGINAL WORKS · CLICK ANY ROW TO OPEN SOURCE</text>
"""
    return wrap_svg(W, 44, css, body, "Selected Builds Header")


def render_work_row(theme_name, t, item, is_last):
    css = font_face_css(["serif", "mono-400", "mono-500", "mono-600", "sans-400"])
    badge_color = t[item["badge_color"]]
    body = f"""
  <rect x="0" y="0" width="{W}" height="74" fill="{t['bg']}"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="73" fill="none" stroke="{t['frame']}" stroke-width="1"/>

  <text x="24" y="45" font-family="{SERIF}" font-size="28" fill="{t['muted']}">{escape(item['num'])}</text>
  <rect x="68" y="20" width="34" height="34" fill="{t['surface']}" stroke="{t['rule']}" stroke-width="1"/>
  {work_glyph(item['glyph'], t)}

  <text x="118" y="33" font-family="{MONO}" font-size="12.5" font-weight="600" fill="{t['ink']}">{escape(item['title'])}</text>
  <text x="118" y="51" font-family="{MONO}" font-size="9.5" font-weight="500" letter-spacing="0.9" fill="{badge_color}">{escape(item['kind'])}</text>

  <text x="342" y="33" font-family="{SANS}" font-size="12.6" font-weight="400" fill="{t['ink_soft']}">{escape(item['line1'])}</text>
  <text x="342" y="51" font-family="{SANS}" font-size="12.6" font-weight="400" fill="{t['muted']}">{escape(item['line2'])}</text>

  <text x="856" y="33" text-anchor="end" font-family="{MONO}" font-size="10.2" font-weight="500" letter-spacing="0.8" fill="{t['ink']}">{escape(item['stack'])}</text>
  <text x="856" y="51" text-anchor="end" font-family="{MONO}" font-size="9.5" font-weight="500" letter-spacing="0.9" fill="{badge_color}">{escape(item['metric'])}</text>
"""
    return wrap_svg(W, 74, css, body, f"{item['num']} {item['title']}")


def render_spec(theme_name, t):
    css = font_face_css(["mono-400", "mono-500", "mono-600", "sans-400"])
    left_rows = [
        ("AI & VISION", "MediaPipe, Whisper, YOLO, ByteTrack, XGBoost, ONNX"),
        ("WEB & DESKTOP", "TypeScript, React, Next.js, FastAPI, Rust, Drizzle"),
        ("GRAPHICS & MODS", "Canvas 2D, Web Audio, GLSL Shaders, Fabric 1.21.1"),
        ("EXPERIENCE", "Data Operations Intern, Akumen AI (Jun to Jul 2026)"),
    ]
    right_rows = [
        ("KHONGCHAT", "Offline Manipur travel planner & craft passport"),
        ("CAREERNOVA AI", "Explainable O*NET matching across 1,016 roles"),
        ("ANGRYBLOCKMOD", "Minecraft 1.21.1 mod: blocks vanish or punch back"),
        ("EDUCATION", "B.Tech CSE, St. Joseph University, Chumoukedima ('27)"),
    ]

    rows_svg = []
    for idx in range(4):
        ry = 36 + idx * 45
        if idx > 0:
            rows_svg.append(f'<line x1="0" y1="{ry}" x2="{W}" y2="{ry}" stroke="{t["rule"]}" stroke-width="1"/>')
        lk, lv = left_rows[idx]
        rk, rv = right_rows[idx]
        rows_svg.append(
            f'<text x="24" y="{ry + 20}" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="1.2" fill="{t["accent"]}">{escape(lk)}</text>'
            f'<text x="24" y="{ry + 36}" font-family="{SANS}" font-size="12" fill="{t["ink_soft"]}">{escape(lv)}</text>'
            f'<text x="464" y="{ry + 20}" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="1.2" fill="{t["accent_alt"]}">{escape(rk)}</text>'
            f'<text x="464" y="{ry + 36}" font-family="{SANS}" font-size="12" fill="{t["ink_soft"]}">{escape(rv)}</text>'
        )

    body = f"""
  <rect x="0" y="0" width="{W}" height="216" fill="{t['bg']}"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="215" fill="none" stroke="{t['frame']}" stroke-width="1"/>
  <line x1="0" y1="36" x2="{W}" y2="36" stroke="{t['rule']}" stroke-width="1"/>
  <line x1="440" y1="36" x2="440" y2="216" stroke="{t['rule']}" stroke-width="1"/>

  <text x="24" y="22" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.6" fill="{t['ink']}">04 / CAPABILITIES &amp; ARCHIVE</text>
  <text x="856" y="22" text-anchor="end" font-family="{MONO}" font-size="9.8" letter-spacing="1.1" fill="{t['muted']}">STACK · EXPERIENCE · OTHER BUILDS</text>
  {"".join(rows_svg)}
"""
    return wrap_svg(W, 216, css, body, "Capabilities and Archive")


def render_footer(theme_name, t, data):
    css = (
        font_face_css(["mono-400", "mono-500", "mono-600"])
        + """
        @keyframes starTwinkle { 0%, 100% { opacity: 0.9; } 50% { opacity: 0.25; } }
        @keyframes lanternPulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
        .star-a { animation: starTwinkle 4.2s steps(2, end) infinite; }
        .star-b { animation: starTwinkle 5.6s steps(2, end) 1.4s infinite; }
        .lantern { animation: lanternPulse 2.8s steps(2, end) infinite; }
        """
    )

    # Stepped pixel terrain ridge across full 880px width (y=12..68)
    skyline = (
        "M0,68 L0,54 L36,54 L48,44 L84,44 L96,50 L142,50 L158,36 L186,36 L202,46 "
        "L256,46 L274,56 L320,56 L342,42 L374,42 L386,32 L416,32 L434,48 L496,48 "
        "L518,38 L554,38 L572,52 L630,52 L648,40 L674,40 L688,28 L718,28 L738,44 "
        "L788,44 L806,54 L846,54 L858,46 L880,46 L880,68 Z"
    )
    # Voxel blocks and pixel trees along skyline
    voxels = (
        f'<rect x="166" y="28" width="8" height="8" fill="{t["ink_soft"]}"/>'
        f'<rect x="174" y="24" width="4" height="12" fill="{t["ink"]}"/>'
        f'<rect x="392" y="22" width="10" height="10" fill="{t["surface_alt"]}" stroke="{t["ink"]}" stroke-width="1"/>'
        f'<rect x="696" y="18" width="12" height="10" fill="{t["ink"]}"/>'
        f'<rect x="701" y="22" width="2" height="2" fill="{t["accent"]}" class="lantern"/>'
        f'<rect x="528" y="30" width="4" height="8" fill="{t["ink"]}"/>'
        f'<rect x="526" y="32" width="8" height="3" fill="{t["ink"]}"/>'
    )

    body = f"""
  <rect x="0" y="0" width="{W}" height="114" fill="{t['bg']}"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="113" fill="none" stroke="{t['frame']}" stroke-width="1"/>

  <!-- Panorama Sky & Pixel Horizon -->
  <rect x="1" y="1" width="{W - 2}" height="67" fill="{t['surface']}"/>
  <rect x="64" y="16" width="2" height="2" fill="{t['muted']}" class="star-a"/>
  <rect x="228" y="22" width="2" height="2" fill="{t['muted']}" class="star-b"/>
  <rect x="462" y="14" width="2" height="2" fill="{t['accent']}" class="star-a"/>
  <rect x="614" y="18" width="2" height="2" fill="{t['muted']}" class="star-b"/>
  <rect x="782" y="15" width="2" height="2" fill="{t['muted']}" class="star-a"/>
  <path d="{skyline}" fill="{t['surface_alt']}"/>
  <path d="M0,68 L0,58 L64,58 L78,52 L134,52 L148,60 L290,60 L308,50 L356,50 L370,58 L544,58 L560,52 L608,52 L624,60 L760,60 L778,52 L834,52 L848,60 L880,60 L880,68 Z" fill="{t['ink']}"/>
  {voxels}

  <!-- Colophon Bar -->
  <line x1="0" y1="68" x2="{W}" y2="68" stroke="{t['frame']}" stroke-width="1"/>
  <text x="24" y="96" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="1.0" fill="{t['ink']}">BEANER67 · YOIHENBA MONGJAM</text>
  <text x="458" y="96" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="500" letter-spacing="1.0" fill="{t['ink_soft']}">PORTFOLIO XP · LARP LABS AI (@larplabsai)</text>
  <text x="856" y="96" text-anchor="end" font-family="{MONO}" font-size="9" letter-spacing="0.9" fill="{t['muted']}">SYNCED DAILY · PYTHON + SVG</text>
"""
    return wrap_svg(W, 114, css, body, "Colophon and Pixel Horizon")


def build_works(data):
    stars = data.get("repo_stars", {})
    vt_stars = stars.get("mc-vtuber-studio-desktop", 3)
    return [
        {
            "file": "work-01",
            "num": "01",
            "title": "mc-vtuber-studio-desktop",
            "kind": "DESKTOP / OBS RELAY",
            "glyph": "voxel",
            "line1": "Drives Minecraft skins and VRM avatars from webcam",
            "line2": "tracking, piped to OBS over a local Rust relay.",
            "stack": "TS · RUST",
            "metric": f"★ {vt_stars} · RELEASE",
            "badge_color": "accent_alt",
        },
        {
            "file": "work-02",
            "num": "02",
            "title": "likhibi",
            "kind": "ANDROID / NLLB-200",
            "glyph": "keys",
            "line1": "Offline Nagamese keyboard and translator running a",
            "line2": "27.7 MB distilled phone model plus consent dashboard.",
            "stack": "KOTLIN · ONNX",
            "metric": "2ND PRIZE · 2026",
            "badge_color": "accent",
        },
        {
            "file": "work-03",
            "num": "03",
            "title": "floor-ops",
            "kind": "COMPUTER VISION / OPS",
            "glyph": "floor",
            "line1": "Turns live restaurant CCTV into staff task dispatch",
            "line2": "with YOLO + ByteTrack and camera-verified completion.",
            "stack": "PYTHON · YOLO",
            "metric": "FASTAPI · WS",
            "badge_color": "accent_alt",
        },
        {
            "file": "work-04",
            "num": "04",
            "title": "de-cue",
            "kind": "THESIS / DETECTION",
            "glyph": "gaze",
            "line1": "Detects covert real-time AI assistance in interviews",
            "line2": "via gaze tracking, response latency, and speech cues.",
            "stack": "PYTHON · XGBOOST",
            "metric": "MEDIAPIPE · WHISPER",
            "badge_color": "accent",
        },
        {
            "file": "work-05",
            "num": "05",
            "title": "waveform",
            "kind": "SPATIAL AUDIO / WEB",
            "glyph": "wave",
            "line1": "Play chords and melodies in mid-air via webcam hand",
            "line2": "tracking with four synth voices and a live looper.",
            "stack": "JS · WEB AUDIO",
            "metric": "MEDIAPIPE HANDS",
            "badge_color": "accent_alt",
        },
        {
            "file": "work-06",
            "num": "06",
            "title": "pixelpea",
            "kind": "RASTER EDITOR / WIN98",
            "glyph": "pixel",
            "line1": "Browser raster graphics editor in classic 90s chrome",
            "line2": "with layers, marching ants, Bezier, and healing tools.",
            "stack": "TS · CANVAS 2D",
            "metric": "LIVE WEB APP",
            "badge_color": "accent",
        },
    ]


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(OUT_DIR, exist_ok=True)
    works = build_works(data)

    nav_items = [
        ("nav-portfolio", "01", "PORTFOLIO XP", "accent_alt"),
        ("nav-larplabs", "02", "LARP LABS AI", "accent"),
        ("nav-email", "03", "DIRECT EMAIL", "ink"),
        ("nav-repos", "04", "ALL REPOS", "ink"),
    ]

    written = 0
    for theme_name, t in THEMES.items():
        outputs = {
            f"hero-{theme_name}.svg": render_hero(theme_name, t, data),
            f"ledger-{theme_name}.svg": render_ledger(theme_name, t, data),
            f"arcade-head-{theme_name}.svg": render_arcade_head(theme_name, t),
            f"works-head-{theme_name}.svg": render_works_head(theme_name, t),
            f"spec-{theme_name}.svg": render_spec(theme_name, t),
            f"footer-{theme_name}.svg": render_footer(theme_name, t, data),
        }
        for slug, idx_str, lbl, pip_key in nav_items:
            outputs[f"{slug}-{theme_name}.svg"] = render_nav_tab(theme_name, t, idx_str, lbl, pip_key)
        for idx, item in enumerate(works):
            outputs[f"{item['file']}-{theme_name}.svg"] = render_work_row(
                theme_name, t, item, is_last=(idx == len(works) - 1)
            )
        for fname, content in outputs.items():
            with open(os.path.join(OUT_DIR, fname), "w", encoding="utf-8") as out:
                out.write(content)
            written += 1

    print(f"Rendered {written} SVG assets into {OUT_DIR}")


if __name__ == "__main__":
    main()
