"""Build the static SVG plates used by README.md.

Plates share the paper, ink, indigo and vermilion palette of the Loktak cover.
Fonts are embedded as base64 so they render inside <img> tags on GitHub.
Run once after editing the copy below: python scripts/render_plates.py
"""
import base64
import textwrap
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "plates"

PAPER, INK, INDIGO, VERMILION, SOFT = "#fae8cb", "#30251e", "#25505b", "#cf3826", "#ed8661"
MUTED = "#6b5a4b"


def font_face(family, file, style="normal", weight=400):
    data = base64.b64encode((ROOT / "fonts" / file).read_bytes()).decode()
    return (
        f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};"
        f"src:url(data:font/woff;base64,{data}) format('woff')}}"
    )


FACES = {
    ("serif", False): font_face("Serif", "instrument-serif-400.woff"),
    ("serif", True): font_face("Serif", "instrument-serif-400-italic.woff", "italic"),
    ("sans", False): font_face("Sans", "ibm-plex-sans-400.woff"),
    ("mono", False): font_face("Mono", "ibm-plex-mono-400.woff"),
    ("mono", True): font_face("Mono", "ibm-plex-mono-500.woff", weight=500),
}
CLASS_RULES = (
    ".serif{font-family:Serif,Georgia,serif}"
    ".sans{font-family:Sans,Arial,sans-serif}"
    ".mono{font-family:Mono,Consolas,monospace}"
)


def fonts_for(body):
    """Embed only the faces a plate actually draws with."""
    css = []
    if 'class="serif"' in body:
        css.append(FACES[("serif", False)])
        if 'font-style="italic"' in body:
            css.append(FACES[("serif", True)])
    if 'class="sans"' in body:
        css.append(FACES[("sans", False)])
    if 'class="mono"' in body:
        css.append(FACES[("mono", False)])
        if 'font-weight="500"' in body:
            css.append(FACES[("mono", True)])
    return "".join(css)


def svg(width, height, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">'
        f"<title>{escape(title)}</title><style>{fonts_for(body)}{CLASS_RULES}</style>"
        f'<rect width="{width}" height="{height}" fill="{PAPER}"/>{body}</svg>\n'
    )


def hanko(x, y, size=64, rot=-4):
    """Red seal with the initials, the way a print is signed."""
    half = size / 2
    return (
        f'<g transform="translate({x} {y}) rotate({rot})">'
        f'<rect x="{-half}" y="{-half}" width="{size}" height="{size}" fill="{VERMILION}"/>'
        f'<rect x="{-half+4}" y="{-half+4}" width="{size-8}" height="{size-8}" fill="none" '
        f'stroke="{PAPER}" stroke-width="1.2"/>'
        f'<text class="serif" x="0" y="{size*0.17}" text-anchor="middle" font-size="{size*0.5}" '
        f'fill="{PAPER}">YM</text></g>'
    )


def masthead():
    w, h = 900, 232
    body = (
        f'<line x1="24" y1="28" x2="876" y2="28" stroke="{INK}" stroke-width="1"/>'
        f'<text class="mono" x="24" y="52" font-size="12.5" letter-spacing="2.4" fill="{VERMILION}" '
        f'font-weight="500">CREATIVE TECHNOLOGIST / AI ENGINEER</text>'
        f'<text class="mono" x="876" y="52" font-size="12.5" letter-spacing="2.4" fill="{MUTED}" '
        f'text-anchor="end">MANIPUR, INDIA</text>'
        f'<text class="serif" x="20" y="140" font-size="92" fill="{INK}" letter-spacing="-1">Yoihenba Mongjam</text>'
        f'<text class="serif" x="24" y="186" font-size="27" font-style="italic" fill="{INDIGO}">'
        f"I build tools for making music, drawing and performing on camera.</text>"
        f'<line x1="24" y1="206" x2="876" y2="206" stroke="{INK}" stroke-width="1"/>'
        + hanko(826, 124)
    )
    return svg(w, h, body, "Yoihenba Mongjam, creative technologist and AI engineer from Manipur")


def section(number, name, note=""):
    w, h = 900, 76
    title_w = 26 + len(name) * 17  # rough serif advance so the rule starts after the title
    body = (
        f'<text class="mono" x="24" y="46" font-size="14" fill="{VERMILION}" font-weight="500">{number}</text>'
        f'<text class="serif" x="64" y="52" font-size="40" fill="{INK}">{escape(name)}</text>'
        f'<line x1="{64 + title_w + 14}" y1="42" x2="{876 if not note else 640}" y2="42" '
        f'stroke="{INK}" stroke-width="1"/>'
    )
    if note:
        body += (
            f'<text class="serif" x="876" y="48" font-size="19" font-style="italic" fill="{MUTED}" '
            f'text-anchor="end">{escape(note)}</text>'
        )
    return svg(w, h, body, f"{number} {name}")


def card(slug, title, tag, blurb, shot):
    """A framed screenshot with the project title and a short description."""
    w = 440
    lines = textwrap.wrap(blurb, 50)
    img_h = round(400 * 710 / 1100)
    h = 24 + img_h + 24 + 44 + 20 + 22 * len(lines) + 56
    data = base64.b64encode((ROOT / "assets" / shot).read_bytes()).decode()
    y = 24 + img_h + 24
    body = (
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{INK}"/>'
        f'<image x="20" y="24" width="400" height="{img_h}" xlink:href="data:image/webp;base64,{data}"/>'
        f'<rect x="20.5" y="24.5" width="399" height="{img_h-1}" fill="none" stroke="{INK}" stroke-width="1"/>'
        f'<text class="mono" x="20" y="{y+8}" font-size="11.5" letter-spacing="2" fill="{VERMILION}" '
        f'font-weight="500">{escape(tag)}</text>'
        f'<text class="serif" x="20" y="{y+44}" font-size="38" fill="{INK}">{escape(title)}</text>'
    )
    for i, line in enumerate(lines):
        body += (
            f'<text class="sans" x="20" y="{y+78+22*i}" font-size="14.5" fill="{INK}">{escape(line)}</text>'
        )
    body += (
        f'<text class="mono" x="20" y="{h-24}" font-size="12.5" fill="{INDIGO}" font-weight="500" '
        f'letter-spacing="1">OPEN LIVE DEMO</text>'
    )
    return svg(w, h, body, f"{title}. {blurb}")


def entry(number, title, tag, blurb, kind):
    """A full-width row for projects without a screenshot."""
    w = 900
    lines = textwrap.wrap(blurb, 104)
    h = 34 + 30 + 22 * len(lines) + 34
    body = (
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="none" stroke="{INK}"/>'
        f'<text class="mono" x="24" y="52" font-size="13" fill="{VERMILION}" font-weight="500">{number}</text>'
        f'<text class="serif" x="64" y="56" font-size="36" fill="{INK}">{escape(title)}</text>'
        f'<text class="mono" x="876" y="50" font-size="11.5" letter-spacing="2" fill="{MUTED}" '
        f'text-anchor="end">{escape(tag)}</text>'
    )
    for i, line in enumerate(lines):
        body += f'<text class="sans" x="64" y="{84+22*i}" font-size="15.5" fill="{INK}">{escape(line)}</text>'
    return svg(w, h, body, f"{title}. {blurb}")


def stack():
    w, h = 900, 162
    cols = [
        ("VISION", ["Python", "MediaPipe", "YOLO"]),
        ("DESKTOP", ["TypeScript", "Rust"]),
        ("BROWSER", ["Web Audio", "Canvas"]),
    ]
    body = f'<line x1="24" y1="22" x2="876" y2="22" stroke="{INK}"/>'
    for i, (label, items) in enumerate(cols):
        x = 24 + i * 292
        body += (
            f'<text class="mono" x="{x}" y="54" font-size="12" letter-spacing="2.4" fill="{VERMILION}" '
            f'font-weight="500">{label}</text>'
        )
        for j, item in enumerate(items):
            body += f'<text class="serif" x="{x}" y="{86+j*26}" font-size="25" fill="{INK}">{escape(item)}</text>'
        if i:
            body += f'<line x1="{x-16}" y1="38" x2="{x-16}" y2="{h-20}" stroke="{INK}" stroke-width="1"/>'
    body += f'<line x1="24" y1="{h+4}" x2="876" y2="{h+4}" stroke="{INK}"/>'
    return svg(w, h + 12, body,
               "Tools: vision with Python, MediaPipe and YOLO; desktop with TypeScript and Rust; "
               "browser with Web Audio and Canvas")


def closing():
    w, h = 900, 120
    body = (
        f'<line x1="24" y1="18" x2="876" y2="18" stroke="{INK}"/>'
        f'<text class="serif" x="24" y="76" font-size="46" font-style="italic" fill="{INK}">Say hello.</text>'
        f'<text class="mono" x="24" y="102" font-size="13" fill="{INDIGO}" letter-spacing="1">'
        f"yoihenmon17@gmail.com</text>"
        + hanko(836, 68, 56, 3)
    )
    return svg(w, h, body, "Say hello: yoihenmon17@gmail.com")


PLATES = {
    "masthead.svg": masthead(),
    "section-work.svg": section("01", "Selected work", "two views of Loktak Lake"),
    "section-camera.svg": section("02", "Camera experiments"),
    "section-more.svg": section("03", "More projects"),
    "section-tools.svg": section("04", "Tools and activity"),
    "card-khongchat.svg": card(
        "khongchat", "Khongchat", "TRAVEL PLANNER",
        "Opens on a photograph of the lake. Plan a trip through Manipur offline and collect "
        "local crafts in a digital passport.", "khongchat.webp"),
    "card-pixelpea.svg": card(
        "pixelpea", "PixelPea", "IMAGE EDITOR",
        "A browser image editor with layers, Bézier curves and a Windows 98 interface. "
        "The cover illustration is open in it for this screenshot.", "pixelpea.webp"),
    "entry-vtuber.svg": entry(
        "i", "MC VTuber Studio", "DESKTOP / WEBCAM",
        "Animate a Minecraft skin or VRM avatar with your webcam and stream it through OBS.", None),
    "entry-waveform.svg": entry(
        "ii", "Waveform", "BROWSER / HAND TRACKING",
        "Hold a chord with your left hand and pinch a note with your right. "
        "You can also play with a mouse.", None),
    "stack.svg": stack(),
    "closing.svg": closing(),
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, content in PLATES.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"{name}: {len(content) / 1024:.0f} KB")
