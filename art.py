"""
Draws the Vinland Saga panels used by README.md into assets/.

  pip install fonttools uharfbuzz
  python art.py

Text is converted to outlines because an SVG shown through <img> cannot load
web fonts. Edit the words and lists below, then run again.
hero.webp is built separately from the video: see hero.sh.
"""
import math
import random
import urllib.request
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

STACK = [
    ("Languages", ["Python", "TypeScript", "JavaScript", "Java", "C"]),
    ("Web & mobile", ["React", "Next.js", "Tailwind", "Flutter", "React Native"]),
    ("Servers", ["Node.js", "Express", "FastAPI", "Flask", "Docker"]),
    ("Data", ["PostgreSQL", "MongoDB", "Supabase", "Firebase", "Redis"]),
    ("AI & cloud", ["PyTorch", "TensorFlow", "OpenCV", "AWS", "Google Cloud"]),
]
LINKS = {
    "linkedin": "LinkedIn", "instagram": "Instagram", "email": "Email",
}
# Younger Futhark. "Adithya carved these runes" is how rune carvers signed.
RUNES_NAME = "ᛅᛏᛁᚦᛁᛅ᛫ᛁᛅᛏᚼᛅᚢ"
RUNES_CARVED = "ᛅᛏᛁᚦᛁᛅ᛫ᚱᛁᛋᛏᛁ᛫ᚱᚢᚾᛅᛦ᛫ᚦᛅᛋᛅᛦ"
RUNES_VINLAND = "ᚢᛁᚾᛚᛅᚾᛏ"

SOIL, UMBER, EMBER = "#1a0e07", "#4a240e", "#b8591c"
WHEAT, GOLD, SEA = "#e9a53a", "#f8dd7d", "#1d3a44"
PARCHMENT = "#f6e6c4"

OUT = Path(__file__).parent / "assets"
CACHE = Path.home() / ".cache" / "profile-art-fonts"
FONT_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {
    "display": "metamorphous/Metamorphous-Regular.ttf",
    "body": "alegreyasans/AlegreyaSans-Medium.ttf",
    "runes": "notosansrunic/NotoSansRunic-Regular.ttf",
}
_loaded = {}


def font(name):
    if name not in _loaded:
        path = CACHE / f"{name}.ttf"
        if not path.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(FONT_URL + FONTS[name], path)
        tt = TTFont(path)
        shaper = hb.Font(hb.Face(path.read_bytes()))
        _loaded[name] = (tt, tt.getGlyphSet(), shaper)
    return _loaded[name]


def text(s, x, y, size, fill, face="body", anchor="start", track=0, extra=""):
    """Outlined text. Returns (svg, width)."""
    tt, glyphs, shaper = font(face)
    k = size / tt["head"].unitsPerEm
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(shaper, buf)
    pen_x, parts = 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        assert info.codepoint, f"{face} font has no glyph for part of {s!r}"
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:g}")
        glyphs[tt.getGlyphName(info.codepoint)].draw(pen)
        if pen.getCommands():
            parts.append(f'<path transform="translate({pen_x:.0f})" d="{pen.getCommands()}"/>')
        pen_x += pos.x_advance + track / k
    width = (pen_x - track / k) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    return (f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) '
            f'scale({k:.4f} {-k:.4f})" {extra}>{"".join(parts)}</g>'), width


def t(*a, **kw):
    return text(*a, **kw)[0]


def svg(name, w, h, body, css="", defs=""):
    motion = f"@media (prefers-reduced-motion: no-preference) {{{css}}}" if css else ""
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}"><style>{motion}</style>'
        f"<defs>{defs}</defs>{body}</svg>\n", encoding="utf-8")


def gradient(id_, stops, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def clouds(id_, rgb, freq, seed, gain=2.6, cut=-1.15):
    """Streaked, painterly cloud: stretched noise pushed through a threshold."""
    r, g, b = (int(rgb[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return (f'<filter id="{id_}" x="0" y="0" width="100%" height="100%" '
            f'color-interpolation-filters="sRGB">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="4" seed="{seed}"/>'
            f'<feColorMatrix values="0 0 0 0 {r:.2f} 0 0 0 0 {g:.2f} 0 0 0 0 {b:.2f} '
            f'{gain} 0 0 0 {cut}"/></filter>')


def wheat(rng, x0, x1, base, height, color, count):
    """One row of wheat: curved stalks, each with a bearded ear."""
    stalks, ears = [], []
    for _ in range(count):
        x = rng.uniform(x0, x1)
        h = height * rng.uniform(.7, 1.1)
        lean = rng.uniform(4, 22)
        tx, ty = x + lean, base - h
        stalks.append(f"M{x:.0f} {base}Q{x + lean * .2:.0f} {base - h * .6:.0f} {tx:.0f} {ty:.0f}")
        a = math.atan2(-h * .4, lean * .8)
        for i in range(5):
            cx, cy = tx + math.cos(a) * i * 4.6, ty + math.sin(a) * i * 4.6
            for side in (-.4, .4):
                ears.append(f"M{cx:.1f} {cy:.1f}l{math.cos(a + side) * 6.5:.1f} {math.sin(a + side) * 6.5:.1f}")
    return (f'<path d="{"".join(stalks)}" stroke="{color}" stroke-width="1.6" fill="none"/>'
            f'<path d="{"".join(ears)}" stroke="{color}" stroke-width="1.9" '
            f'stroke-linecap="round" fill="none"/>')


def about():
    rng = random.Random(1002)
    w, h = 704, 392
    rows = [("#7d3e15", 326, 50, 190), ("#4d230c", 362, 72, 150), ("#231107", 400, 92, 120)]
    field = "".join(
        f'<g class="sway" style="animation-delay:{-i * 1.3}s;animation-duration:{5 + i}s">'
        f'{wheat(rng, -30, w + 10, base, ht, c, n)}</g>'
        f'<rect y="{base - 40}" width="{w}" height="{h - base + 40}" fill="url(#g{i})"/>'
        for i, (c, base, ht, n) in enumerate(rows))
    leaves = "".join(
        f'<path class="leaf" style="animation-delay:{-rng.uniform(0, 11):.1f}s;'
        f'animation-duration:{rng.uniform(8, 13):.1f}s" '
        f'd="M{w + 20} {rng.uniform(30, 250):.0f}q5 -6 12 -2q-4 7 -12 2z" fill="{SOIL}"/>'
        for _ in range(11))
    body = (f'<rect width="{w}" height="{h}" fill="url(#dusk)"/>'
            f'<circle cx="520" cy="232" r="210" fill="url(#sun)"/>'
            f'<rect width="{w}" height="300" filter="url(#dark)" opacity=".75"/>'
            f'<rect width="{w}" height="300" filter="url(#lit)" opacity=".6"/>'
            f'<path d="M0 290Q120 262 260 280T520 276T{w} 268V330H0z" fill="#8a4516"/>'
            f'{field}{leaves}<rect width="{w}" height="{h}" fill="url(#shade)"/>'
            + t("Far to the west,", 40, 104, 40, PARCHMENT, "display")
            + t("something worth building.", 40, 154, 40, PARCHMENT, "display"))
    line, lw = text("Open to collaborations and freelance work", 41, 204, 24, GOLD)
    body += line + f'<rect class="caret" x="{49 + lw:.0f}" y="185" width="11" height="24" fill="{GOLD}"/>'
    defs = "".join(gradient(f"g{i}", [(0, c, 0), (min(1, 40 / (h - base + 40)), c, 1)])
                   for i, (c, base, _, _) in enumerate(rows))
    defs += (gradient("dusk", [(0, "#8f4716", 1), (.45, "#d9842b", 1), (.75, GOLD, 1)])
            + gradient("shade", [(0, SOIL, .86), (.55, SOIL, .5), (1, SOIL, 0)], 1, 0)
            + f'<radialGradient id="sun"><stop stop-color="#fff3b8"/>'
              f'<stop offset=".25" stop-color="{GOLD}" stop-opacity=".8"/>'
              f'<stop offset="1" stop-color="{WHEAT}" stop-opacity="0"/></radialGradient>'
            + clouds("dark", UMBER, "0.0035 0.018", 7)
            + clouds("lit", "#ffe59a", "0.003 0.024", 21, 3.2, -1.7))
    return body, defs


def ship():
    """Clinker-built longship, side on, striped sail."""
    stripes = "".join(f'<path d="M{x} -70Q{x + 9} -40 {x - 1} -12h11Q{x + 21} -40 {x + 11} -70z" fill="#8f2f1b"/>'
                      for x in (-30, -8, 14))
    shields = "".join(f'<circle cx="{x}" cy="3" r="5.5" fill="{c}" stroke="{SOIL}" stroke-width="1.5"/>'
                      for x, c in zip(range(-36, 40, 12), [WHEAT, "#8f2f1b"] * 4))
    return (f'<path d="M0 6V-80" stroke="{SOIL}" stroke-width="4"/>'
            f'<path d="M-34 -70H36Q48 -40 34 -12H-32Q-22 -40 -34 -70z" fill="#dcc79a"/>{stripes}'
            f'<path d="M-38 -71H40" stroke="{SOIL}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M-74 -34Q-84 -40 -80 -28Q-72 0 -48 4Q0 10 48 4Q74 0 80 -30Q83 -46 70 -44'
            f'Q76 -40 72 -30Q64 20 0 22Q-64 20 -74 -34z" fill="{SOIL}"/>{shields}')


def wave(y, amp, length, w, color, dur, down):
    d = f"M{-length} {y}" + "".join(
        f"q{length / 4} {-amp} {length / 2} 0t{length / 2} 0" for _ in range(int(w / length) + 3))
    return (f'<path class="wave" style="animation-duration:{dur}s;--l:{length}px" '
            f'd="{d}V{down}H{-length}z" fill="{color}"/>')


def sea_tile():
    w, h = 280, 188
    body = (f'<rect width="{w}" height="{h}" fill="url(#seasky)"/>'
            f'<rect width="{w}" height="130" filter="url(#fog)" opacity=".7"/>'
            + wave(118, 5, 80, w, "#2f5a63", 9, h)
            + f'<g transform="translate(204 114) scale(.8)"><g class="bob">{ship()}</g></g>'
            + wave(128, 7, 100, w, "#204550", 7, h) + wave(146, 7, 120, w, "#122b34", 5, h)
            + t("Always", 20, 40, 25, PARCHMENT, "display")
            + t("voyaging", 20, 70, 25, PARCHMENT, "display"))
    defs = (gradient("seasky", [(0, "#16303a", 1), (.5, "#4f7a80", 1), (.68, "#d9b77c", 1)])
            + clouds("fog", "#12262e", "0.006 0.03", 4))
    return body, defs


def snow_tile():
    rng = random.Random(7)
    w, h = 280, 188
    flakes = "".join(
        f'<circle class="flake" style="animation-delay:{-rng.uniform(0, 9):.1f}s;'
        f'animation-duration:{rng.uniform(6, 10):.1f}s" cx="{rng.uniform(0, w + 40):.0f}" '
        f'cy="-6" r="{rng.uniform(1, 2.6):.1f}" fill="#fff"/>' for _ in range(34))
    body = (f'<rect width="{w}" height="{h}" fill="url(#night)"/>'
            f'<g class="aurora"><path d="M-20 88Q50 34 120 70T300 36V-40H-20z" fill="url(#aur)" filter="url(#soft)"/></g>'
            f'<path d="M-10 128L44 66L74 98L118 48L166 108L204 72L292 134V188H-10z" fill="#48636f"/>'
            f'<path d="M44 66L58 81L48 90L40 82L28 85zM118 48L139 74L124 86L114 74L98 82L95 74z'
            f'M204 72L228 89L212 94L202 88L190 92L188 87z" fill="#e6edec"/>'
            f'<path d="M-10 140Q70 112 150 132T292 122V188H-10z" fill="#c6d4d5"/>'
            f'<path d="M-10 160Q90 138 180 154T292 146V188H-10z" fill="#e9efec"/>{flakes}'
            + t("I have no enemies.", w / 2, 166, 22, SOIL, "display", "middle")
            )
    defs = (gradient("night", [(0, "#0e2029", 1), (.75, "#3d5c69", 1)])
            + gradient("aur", [(0, "#7fd0a8", 0), (.55, "#7fe0b0", .75), (1, "#7fd0a8", 0)])
            + '<filter id="soft"><feGaussianBlur stdDeviation="5"/></filter>')
    return body, defs


def saga():
    """The about scene with two smaller scenes stacked beside it."""
    (a, ad), (s, sd), (n, nd) = about(), sea_tile(), snow_tile()
    frames = [(0, 0, 704, 392, a), (720, 0, 280, 188, s), (720, 204, 280, 188, n)]
    body, clips = "", ""
    for i, (x, y, w, h, inner) in enumerate(frames):
        clips += f'<clipPath id="c{i}"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
        body += (f'<g transform="translate({x} {y})"><g clip-path="url(#c{i})">{inner}</g>'
                 f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="13.5" '
                 f'fill="none" stroke="{WHEAT}" stroke-opacity=".45" stroke-width="1.5"/></g>')
    css = """
.sway{transform-box:fill-box;transform-origin:50% 100%;animation:sway 5s ease-in-out infinite alternate}
@keyframes sway{from{transform:skewX(2deg)}to{transform:skewX(-7deg)}}
.leaf{animation:leaf 10s linear infinite}
@keyframes leaf{to{transform:translate(-780px,90px)}}
.caret{animation:caret 1.1s steps(1) infinite}@keyframes caret{50%{opacity:0}}
.wave{animation:wave linear infinite}@keyframes wave{to{transform:translateX(var(--l))}}
.bob{animation:bob 3.5s ease-in-out infinite alternate}
@keyframes bob{from{transform:translateY(2px) rotate(-2.5deg)}to{transform:translateY(-3px) rotate(2.5deg)}}
.flake{animation:flake linear infinite}@keyframes flake{to{transform:translate(-40px,206px)}}
.aurora{animation:aurora 6s ease-in-out infinite alternate}
@keyframes aurora{from{opacity:.55;transform:translateX(-14px)}to{opacity:1;transform:translateX(14px)}}
"""
    svg("saga.svg", 1000, 392, body, css, clips + ad + sd + nd)


def spaced(runes, x0, x1, y, size, fill):
    step = (x1 - x0) / (len(runes) - 1)
    return "".join(t(r, x0 + i * step, y, size, fill, "runes", "middle") for i, r in enumerate(runes))


def stack():
    w, h = 1000, 470
    m = 34
    b = h - m
    band_w, r = 34, 50
    # Body runs from the neck (left of centre) round the slab to the tail (right of centre).
    body_d = (f"M410 {b}H{m + r}Q{m} {b} {m} {b - r}V{m + r}Q{m} {m} {m + r} {m}H{w - m - r}"
              f"Q{w - m} {m} {w - m} {m + r}V{b - r}Q{w - m} {b} {w - m - r} {b}H590")
    ring = (f'<path d="{body_d}" fill="none" stroke="{WHEAT}" stroke-width="{band_w}"/>'
            f'<path d="{body_d}" fill="none" stroke="#2b1509" stroke-width="{band_w - 5}"/>')
    # Jormungandr: the tail tapers into the serpent's own open jaws.
    tail = (f'<path d="M592 {b - 17}C566 {b - 17} 540 {b - 9} 478 {b + 1}C540 {b + 11} 566 {b + 17} 592 {b + 17}" '
            f'fill="#2b1509" stroke="{WHEAT}" stroke-width="2.5" stroke-linejoin="round"/>')
    head = (f'<path d="M430 {b - 22}C412 {b - 40} 392 {b - 42} 372 {b - 36}C390 {b - 32} 396 {b - 24} 404 {b - 14}z" '
            f'fill="{EMBER}" stroke="{WHEAT}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M396 {b - 17}C416 {b - 18} 424 {b - 30} 448 {b - 30}C472 {b - 30} 486 {b - 20} 508 {b - 20}'
            f'C518 {b - 20} 522 {b - 30} 532 {b - 28}C544 {b - 25} 542 {b - 9} 530 {b - 8}'
            f'L521 {b - 7}L517 {b + 3}L511 {b - 6}L486 {b - 4}Q470 {b - 2} 464 {b + 2}'
            f'Q472 {b + 8} 488 {b + 10}L506 {b + 11}L511 {b + 3}L516 {b + 12}C528 {b + 14} 526 {b + 26} 510 {b + 26}'
            f'C476 {b + 28} 450 {b + 26} 432 {b + 20}Q416 {b + 17} 396 {b + 17}z" fill="{EMBER}" '
            f'stroke="{WHEAT}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M440 {b - 15}Q454 {b - 26} 470 {b - 13}Q454 {b - 7} 440 {b - 15}z" fill="{GOLD}"/>'
            f'<circle cx="457" cy="{b - 15}" r="3.4" fill="{SOIL}"/>'
            f'<circle cx="531" cy="{b - 20}" r="2" fill="{SOIL}"/>')
    runes = (spaced(RUNES_CARVED, 120, 880, m + 9, 25, GOLD)
             + spaced(RUNES_VINLAND, 110, 360, b + 9, 25, GOLD)
             + spaced(RUNES_VINLAND, 640, 890, b + 9, 25, GOLD))
    rows, y = "", 92
    for label, items in STACK:
        rows += t(label, 246, y + 28, 23, GOLD, "body", "end")
        x = 270
        for item in items:
            word, tw = text(item, x + 16, y + 28, 22, PARCHMENT)
            rows += (f'<rect x="{x}" y="{y}" width="{tw + 32:.0f}" height="42" rx="10" fill="{SOIL}" '
                     f'fill-opacity=".6" stroke="{WHEAT}" stroke-opacity=".4"/>{word}')
            x += tw + 44
        assert x < w - 60, f"row {label} is too wide: {x:.0f}"
        y += 60
    body = (f'<g clip-path="url(#slab)"><rect width="{w}" height="{h}" fill="url(#earth)"/>'
            f'<rect width="{w}" height="{h}" filter="url(#grain)" opacity=".5"/></g>'
            f'{ring}{tail}{head}<g class="glow">{runes}</g>{rows}')
    svg("stack.svg", w, h, body,
        ".glow{animation:glow 4s ease-in-out infinite alternate}@keyframes glow{from{opacity:.6}to{opacity:1}}",
        f'<clipPath id="slab"><rect width="{w}" height="{h}" rx="60"/></clipPath>'
        + gradient("earth", [(0, "#3a1d0d", 1), (1, SOIL, 1)])
        + clouds("grain", "#0c0603", "0.03 0.05", 3))


def links():
    icons = {
        "linkedin": '<path d="M0 7h4.6v13H0zM2.3 0a2.6 2.6 0 1 1 0 5.2 2.6 2.6 0 0 1 0-5.2zM7.6 7H12v1.8'
                    'C12.700 7.600 14.200 6.700 16 6.700c4 0 5 2.600 5 6V20h-4.600v-6.500c0-1.600-.3-3-2.100-3s-2.200 1.500-2.200 3V20H7.600z"/>',
        "instagram": '<path fill-rule="evenodd" d="M6 0h8a6 6 0 0 1 6 6v8a6 6 0 0 1-6 6H6a6 6 0 0 1-6-6V6a6 6 0 0 1 6-6z'
                     'm0 2a4 4 0 0 0-4 4v8a4 4 0 0 0 4 4h8a4 4 0 0 0 4-4V6a4 4 0 0 0-4-4zM10 5a5 5 0 1 1 0 10 5 5 0 0 1 0-10z'
                     'm0 2a3 3 0 1 0 0 6 3 3 0 0 0 0-6z"/><circle cx="15.300" cy="4.700" r="1.200"/>',
        "email": '<path d="M0 3h22v1.500L11 11.500 0 4.500zM0 7l11 7 11-7v11H0z"/>',
    }
    for key, label in LINKS.items():
        word, tw = text(label, 56, 34, 22, PARCHMENT)
        w = round(tw + 82)
        svg(f"{key}.svg", w, 52,
            f'<rect x="1.500" y="1.500" width="{w - 3}" height="49" rx="24.500" fill="{SOIL}" '
            f'stroke="url(#rim)" stroke-width="2.500"/>'
            f'<g fill="{GOLD}" transform="translate(25 16)">{icons[key]}</g>{word}',
            defs=gradient("rim", [(0, GOLD, 1), (1, EMBER, 1)], 1, 1))


def lines(rows, x, y, size, step, fill):
    return "".join(t(r, x, y + i * step, size, fill) for i, r in enumerate(rows))


def halls_scene(w, h):
    """CampusHub: many halls under one sky, windows lit."""
    def hall(x, y, k, fill):
        windows = "".join(f'<rect class="lamp" style="animation-delay:{-(x + i * 37) % 5}s" x="{i}" y="-20" '
                          f'width="8" height="11" fill="{GOLD}"/>' for i in (18, 40, 62, 84))
        return (f'<g transform="translate({x} {y}) scale({k})"><path d="M0 0V-26L-10 -24Q8 -62 14 -66'
                f'Q56 -74 98 -66Q104 -62 122 -24L112 -26V0z" fill="{fill}"/>'
                f'<path d="M20 -56L6 -82M8 -62L24 -78M92 -56L106 -82M104 -62L88 -78" stroke="{fill}" stroke-width="5"/>'
                f'{windows}</g>')
    return (f'<rect width="{w}" height="{h}" fill="url(#sky)"/>'
            f'<rect width="{w}" height="{h}" filter="url(#cl)" opacity=".6"/>'
            f'<path d="M0 122Q140 84 270 106T{w} 88V{h}H0z" fill="#8a4516"/>'
            + hall(196, 122, .62, "#5f2c0f") + hall(292, 116, .55, "#5f2c0f") + hall(396, 116, .62, "#5f2c0f")
            + f'<path d="M0 132Q200 108 {w} 126V{h}H0z" fill="#3a1a09"/>'
            + hall(238, 146, .85, "#231107") + hall(362, 150, .95, "#231107"),
            gradient("sky", [(0, "#a5561c", 1), (.5, GOLD, 1)]) + clouds("cl", UMBER, "0.004 0.02", 12),
            "@keyframes lamp{50%{opacity:.45}}.lamp{animation:lamp 5s ease-in-out infinite}")


def courses_scene(w, h):
    """Rangefinder: one ship, a fan of possible courses, the expected one brightest."""
    fan = "".join(f'<path class="course" d="M196 124Q300 {(124 + y) / 2 + 6:.0f} 478 {y}" fill="none" '
                  f'stroke="{GOLD}" stroke-opacity="{o}" stroke-width="{sw}" stroke-dasharray="7 7"/>'
                  f'<circle cx="478" cy="{y}" r="{sw + 1.5}" fill="{GOLD}" fill-opacity="{o}"/>'
                  for y, o, sw in ((22, .7, 1.8), (44, .4, 1.4), (66, 1, 3), (88, .4, 1.4), (108, .7, 1.8)))
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="1.3" fill="{PARCHMENT}" opacity=".7"/>'
                    for x, y in ((40, 26), (88, 58), (142, 18), (226, 34), (286, 14), (350, 26), (24, 84), (300, 60)))
    return (f'<rect width="{w}" height="{h}" fill="url(#sky)"/>{stars}'
            + wave(122, 5, 80, w, "#2f5a63", 9, h) + fan
            + f'<g transform="translate(130 116) scale(.78)"><g class="bob">{ship()}</g></g>'
            + wave(134, 6, 100, w, "#204550", 7, h) + wave(150, 6, 120, w, "#122b34", 5, h),
            gradient("sky", [(0, "#0e2029", 1), (.6, "#3f6a72", 1)]),
            WAVE_CSS + ".course{animation:course 1.6s linear infinite}@keyframes course{to{stroke-dashoffset:-14}}")


def scan_scene(w, h):
    """Clarity Scan: the moon as a brain slice, a scan line passing over it."""
    half = ("M-3 -50C-26 -56 -48 -40 -50 -14C-56 4 -48 34 -28 44C-18 52 -6 50 -3 44z",
            "M-3 -34C-14 -40 -24 -32 -22 -22C-38 -26 -42 -8 -32 -2C-44 8 -34 24 -22 20C-22 32 -10 36 -3 30",
            "M-3 -14C-14 -16 -18 -4 -10 0C-18 6 -12 16 -3 13")
    brain = "".join(f'<path d="{d}"/>' for d in half)
    peaks = (f'<path d="M0 136L70 78L110 112L168 58L232 122L300 84L360 126L430 72L{w} 118V{h}H0z" fill="#33505c"/>'
             '<path d="M168 58L194 84L178 94L166 82L148 90L143 81zM430 72L450 87L434 96L424 87L408 92L411 87z'
             'M70 78L86 92L72 98L54 91z" fill="#e6edec"/>')
    return (f'<rect width="{w}" height="{h}" fill="url(#sky)"/>'
            f'<g class="aurora"><path d="M-20 90Q90 20 220 62T{w + 20} 40V-40H-20z" fill="url(#aur)" '
            f'filter="url(#soft)"/></g>{peaks}'
            f'<g transform="translate(330 72)"><circle r="82" fill="{GOLD}" opacity=".12"/>'
            f'<circle r="62" fill="#132a34" stroke="{GOLD}" stroke-width="2"/>'
            f'<g fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round">{brain}'
            f'<g transform="scale(-1 1)">{brain}</g></g>'
            f'<g clip-path="url(#moon)"><g class="scan"><rect x="-62" y="-13" width="124" height="13" fill="#7fe0b0" opacity=".25"/>'
            f'<path d="M-62 0H62" stroke="#7fe0b0" stroke-width="2.5"/></g></g></g>',
            '<clipPath id="moon"><circle r="61"/></clipPath>'
            + gradient("sky", [(0, "#0e2029", 1), (.7, "#3d5c69", 1)])
            + gradient("aur", [(0, "#7fd0a8", 0), (.55, "#7fe0b0", .6), (1, "#7fd0a8", 0)])
            + '<filter id="soft"><feGaussianBlur stdDeviation="6"/></filter>',
            "@keyframes scan{from{transform:translateY(-44px)}to{transform:translateY(50px)}}"
            ".scan{animation:scan 3.5s ease-in-out infinite alternate}"
            "@keyframes aurora{from{opacity:.5}to{opacity:1}}.aurora{animation:aurora 6s infinite alternate}")


def carving_scene(w, h):
    """DocGen: a rune stone that carves its own record, line by line."""
    rng = random.Random(5)
    rows = "".join(f'<g class="carve" style="animation-delay:{i * .9:.1f}s">'
                   f'{spaced(r, 322, 408, 48 + i * 27, 21, GOLD)}</g>'
                   for i, r in enumerate(("ᛅᛏᛁᚦᛁᛅ", "ᚱᛁᛋᛏᛁ", "ᚱᚢᚾᛅᛦ", "ᚦᛅᛋᛅᛦ")))
    return (f'<rect width="{w}" height="{h}" fill="url(#sky)"/>'
            f'<rect width="{w}" height="{h}" filter="url(#cl)" opacity=".65"/>'
            + wheat(rng, -20, w, 150, 46, "#7d3e15", 130)
            + f'<path d="M296 170L302 50Q306 12 352 10Q414 6 426 44L436 170z" fill="#2b1a12" stroke="{WHEAT}" '
              f'stroke-opacity=".6" stroke-width="2"/>{rows}<g class="sway">'
            + wheat(rng, -20, w, 172, 44, "#2f1608", 110) + "</g>",
            gradient("sky", [(0, "#7a3a12", 1), (.6, WHEAT, 1)]) + clouds("cl", UMBER, "0.0035 0.02", 31),
            "@keyframes carve{0%{opacity:.12}12%,80%{opacity:1}100%{opacity:.12}}.carve{animation:carve 8s infinite}"
            ".sway{transform-box:fill-box;transform-origin:50% 100%;animation:sway 5s ease-in-out infinite alternate}"
            "@keyframes sway{to{transform:skewX(-6deg)}}")


WAVE_CSS = """.wave{animation:wave linear infinite}@keyframes wave{to{transform:translateX(var(--l))}}
.bob{animation:bob 3.5s ease-in-out infinite alternate}
@keyframes bob{from{transform:translateY(2px) rotate(-2.5deg)}to{transform:translateY(-3px) rotate(2.5deg)}}"""

# file, title, what it does, built with, scene
FEATURED = [
    ("campushub", "CampusHub", ["College ERP for MLR Institute of", "Technology, with 17 role-based portals."],
     "Next.js, TypeScript, Supabase", halls_scene),
    ("rangefinder", "Rangefinder", ["Turns a sales pipeline into worst,", "expected and best case revenue."],
     "TypeScript, Python, Supabase", courses_scene),
    ("clarity-scan", "Clarity Scan", ["Reads a brain MRI and grades", "Alzheimer's across four stages."],
     "React, FastAPI, Supabase", scan_scene),
    ("docgen", "DocGen", ["VS Code extension that writes a PDF", "report of every coding session."],
     "TypeScript, VS Code API", carving_scene),
]
# file, rune, title, what it does, built with
MORE = [
    ("med-hub", "ᛘ", "MED-HUB", "Prescription reminders", "Next.js, TypeScript"),
    ("alzheimer", "ᛅ", "Alzheimer Model", "MRI ensemble and API", "Python, FastAPI"),
    ("find-my-priest", "ᚠ", "Find My Priest", "Book a priest nearby", "Next.js, Supabase"),
]


def voyages():
    w, h = 490, 316
    for name, title, about_, built, scene in FEATURED:
        art, defs, css = scene(w, h)
        body = (f'<g clip-path="url(#c)">{art}<rect width="{w}" height="{h}" fill="url(#floor)"/></g>'
                f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="13.5" fill="none" '
                f'stroke="{WHEAT}" stroke-opacity=".6" stroke-width="1.5"/>'
                + t(title, 24, 208, 34, PARCHMENT, "display") + lines(about_, 24, 239, 22, 26, PARCHMENT)
                + t(built, 24, 297, 20, GOLD))
        svg(f"{name}.svg", w, h, body, css,
            f'<clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath>' + defs
            + gradient("floor", [(.36, SOIL, 0), (.56, SOIL, .95), (1, SOIL, 1)]))
    w, h = 322, 128
    for name, rune, title, about_, built in MORE:
        svg(f"{name}.svg", w, h,
            f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#earth)"/>'
            f'<rect width="{w}" height="{h}" filter="url(#grain)" opacity=".5"/>'
            + t(rune, 280, 98, 96, EMBER, "runes", "middle", extra='opacity=".75"') + "</g>"
            f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="13.5" fill="none" '
            f'stroke="{WHEAT}" stroke-opacity=".6" stroke-width="1.5"/>'
            + t(title, 20, 44, 25, PARCHMENT, "display") + t(about_, 20, 76, 21, PARCHMENT)
            + t(built, 20, 105, 19, GOLD),
            defs=f'<clipPath id="c"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
            + gradient("earth", [(0, "#3a1d0d", 1), (1, SOIL, 1)]) + clouds("grain", "#0c0603", "0.03 0.05", 3))
    # Section title: a dotted course with the ship under way. Mid-gold reads on light and dark pages.
    title, tw = text("Voyage log", 0, 60, 42, "#c47a22", "display")
    svg("voyage-log.svg", 1000, 84,
        title + f'<path class="course" d="M{tw + 28:.0f} 50Q{tw + 250:.0f} 20 620 48T996 40" fill="none" '
        f'stroke="#c47a22" stroke-width="2.5" stroke-dasharray="3 9" stroke-linecap="round"/>'
        f'<g transform="translate(900 50) scale(.42)"><g class="bob">{ship().replace(SOIL, EMBER)}</g></g>',
        WAVE_CSS + ".course{animation:course 1.8s linear infinite}@keyframes course{to{stroke-dashoffset:-12}}")


def hero_overlay():
    """Everything in the hero except the video: shade on the left, name, runes."""
    w, h = 1200, 540
    x, pills = 64, ""
    for label in ("Full-stack", "Mobile", "AI & ML"):
        word, tw = text(label, x + 20, 413, 25, PARCHMENT)
        pills += (f'<rect x="{x}" y="382" width="{tw + 40:.0f}" height="46" rx="23" fill="{SOIL}" '
                  f'fill-opacity=".55" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.5"/>{word}')
        x += tw + 54
    body = (f'<rect width="{w}" height="{h}" fill="url(#left)"/><rect width="{w}" height="{h}" fill="url(#low)"/>'
            + t("Adithya", 60, 196, 104, PARCHMENT, "display")
            + t("Jadhav", 60, 302, 104, PARCHMENT, "display")
            + spaced(RUNES_NAME, 76, 520, 352, 27, WHEAT) + pills)
    svg("hero-overlay.svg", w, h, body, defs=(
        gradient("left", [(0, SOIL, .96), (.3, SOIL, .82), (.62, SOIL, 0)], 1, 0)
        + gradient("low", [(.7, SOIL, 0), (1, SOIL, .6)])))


if __name__ == "__main__":
    saga()
    stack()
    links()
    voyages()
    hero_overlay()
