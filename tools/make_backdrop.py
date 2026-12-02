#!/usr/bin/env python3
"""Build the koi pond backdrop for the Claude desktop app mod.

Writes an animated SVG of the koi pond scene, as a TypeScript string, to the
mod's hooks/scene.ts. The koi are smooth vector fish in the scene's varieties.
Water bands, glints, lily pads and ripples follow the scene's own look.

    python tools/make_backdrop.py <mod folder>
"""

import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scenes import koi  # noqa: E402

WIDTH = 1600
HEIGHT = 1000
CELL_W = 13.333
CELL_H = 26.0
COLS = int(WIDTH / CELL_W)
ROWS = int(HEIGHT / CELL_H) + 1
FONT = CELL_W / 0.6
# Calm settings: the scene sits behind text, so it stays dark and soft.
VEIL = 0.38
KOI_OPACITY = 0.72
KOI_BLUR = 0.4
PAD_OPACITY = 0.6
GLINT_OPACITY = 0.55
RIPPLE_OPACITY = 0.45
SEED = 7

PAD_FACE = "#1e6838"
PAD_RIM = "#144c2a"
PAD_VEIN = "#469658"
PETAL = "#ffb6d0"
PETAL_CORE = "#fff0c8"


COLOURS = {}


def hexc(c):
    return "#%06x" % c


def cls(c):
    """Short class name for a colour, so repeated fills stay small."""
    if c not in COLOURS:
        COLOURS[c] = "c%d" % len(COLOURS)
    return COLOURS[c]


def water():
    """Concentric bands from shallow in the middle to deep at the edges."""
    parts = []
    for band in range(koi.WATER_BANDS + 1):
        t = 1.0 - band / koi.WATER_BANDS
        colour = koi.mix(koi.WATER_DEEP, koi.WATER_SHALLOW, band / koi.WATER_BANDS)
        scale = 1.25 * t + 0.02
        parts.append(
            '<ellipse cx="%d" cy="%d" rx="%.0f" ry="%.0f" fill="%s"/>'
            % (WIDTH / 2, HEIGHT / 2, WIDTH / 2 * scale + 4, HEIGHT / 2 * scale + 4, hexc(colour))
        )
    return '<rect width="%d" height="%d" fill="%s"/>' % (WIDTH, HEIGHT, hexc(koi.WATER_DEEP)) + "".join(parts)


def veil():
    """A dark wash over everything, so text in front stays readable."""
    return '<rect width="%d" height="%d" fill="%s" opacity="%.2f"/>' % (WIDTH, HEIGHT, hexc(koi.WATER_DEEP), VEIL)


def glint_layer(t):
    """One shimmer frame of the scene's glint pattern, as runs of text."""
    out = []
    for y in range(ROWS):
        x = 0
        while x < COLS:
            v = math.sin(x * 0.23 + t * 0.7) + math.sin(y * 0.81 - t * 0.5) + math.sin((x + 3 * y) * 0.11 + t * 0.9)
            if v <= 2.0:
                x += 1
                continue
            start = x
            text = []
            bright = 0
            while x < COLS:
                v = math.sin(x * 0.23 + t * 0.7) + math.sin(y * 0.81 - t * 0.5) + math.sin((x + 3 * y) * 0.11 + t * 0.9)
                if v <= 2.0:
                    break
                text.append("~" if v > 2.4 else ".")
                bright += v > 2.4
                x += 1
            colour = koi.GLINT_BRIGHT if bright * 2 >= len(text) else koi.GLINT_DIM
            out.append(
                '<text x="%.0f" y="%.0f" class="%s">%s</text>'
                % (start * CELL_W, (y + 1) * CELL_H - 7, cls(colour), "".join(text))
            )
    return "".join(out)


def pad(rng, cx, cy, r, flower, index):
    notch = rng.uniform(0, math.tau)
    a1, a2 = notch - 0.32, notch + 0.32
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
    leaf = 'M%.0f %.0fL%.0f %.0fA%.0f %.0f 0 1 1 %.0f %.0fZ' % (cx, cy, x2, y2, r, r, x1, y1)
    veins = []
    for k in range(7):
        a = notch + (k + 0.5) * math.tau / 7
        if abs((a - notch + math.pi) % math.tau - math.pi) < 0.5:
            continue
        veins.append(
            "M%.0f %.0fL%.0f %.0f"
            % (cx + 0.3 * r * math.cos(a), cy + 0.3 * r * math.sin(a), cx + 0.85 * r * math.cos(a), cy + 0.85 * r * math.sin(a))
        )
    parts = [
        '<path d="%s" fill="%s" stroke="%s" stroke-width="6"/>' % (leaf, PAD_FACE, PAD_RIM),
        '<path d="%s" stroke="%s" stroke-width="2.5" stroke-dasharray="7 6" fill="none"/>' % ("".join(veins), PAD_VEIN),
    ]
    if flower:
        parts.append(
            '<text x="%.0f" y="%.0f" text-anchor="middle" fill="%s">(<tspan fill="%s">@</tspan>)</text>'
            % (cx, cy + 7, PETAL, PETAL_CORE)
        )
    return '<g class="pad p%d" style="transform-origin:%.0fpx %.0fpx">%s</g>' % (index % 3, cx, cy, "".join(parts))


# Vector koi, drawn head toward +x around the origin, about 200 units long.
KOI_BODY = (
    "M96 0C96-20 66-29 26-29C-14-28-50-17-74-6L-76 0L-74 6"
    "C-50 17-14 28 26 29C66 29 96 20 96 0Z"
)
KOI_TAIL = "M-70 0C-86-8-100-26-120-27C-110-12-108 12-120 27C-100 26-86 8-70 0Z"
KOI_FIN = "M46-20C38-44 18-52 4-48C14-38 26-29 36-21Z"
KOI_SHINE = "M86-4C70-14 30-18-20-14C-44-11-60-6-68-3C-40-6 10-8 40-7C60-6 76-4 86-4Z"
VARIETIES = [
    ("kohaku", "#efeae0", [("#d9471f", 3, 1.0)], None),
    ("showa", "#26242c", [("#d24a22", 3, 0.9), ("#ece6da", 2, 0.7)], None),
    ("ogon", "#e8b444", [], None),
    ("sanke", "#efeae0", [("#d9471f", 3, 0.9), ("#26242c", 4, 0.45)], None),
    ("asagi", "#6f8ba8", [], "#e07a34"),
]


def fish_art(rng, index):
    """One smooth vector koi with its variety's pattern clipped to the body."""
    _, base, patches, flanks = VARIETIES[index % len(VARIETIES)]
    clip = "kb%d" % index
    fin = "#d8dde0" if base != "#26242c" else "#b8bec2"
    parts = [
        '<ellipse cx="10" cy="14" rx="100" ry="30" fill="#000" opacity="0.3"/>',
        '<path class="tail" d="%s" fill="%s" opacity="0.55"/>' % (KOI_TAIL, fin),
        '<path d="%s" fill="%s" opacity="0.6"/>' % (KOI_FIN, fin),
        '<path d="%s" fill="%s" opacity="0.6" transform="scale(1 -1)"/>' % (KOI_FIN, fin),
        '<clipPath id="%s"><path d="%s"/></clipPath>' % (clip, KOI_BODY),
        '<path d="%s" fill="%s"/>' % (KOI_BODY, base),
    ]
    blobs = []
    for colour, count, size in patches:
        for _ in range(count):
            cx = rng.uniform(-55, 78)
            cy = rng.uniform(-18, 18)
            rx = rng.uniform(16, 30) * size
            ry = rng.uniform(10, 20) * size
            angle = rng.uniform(-35, 35)
            blobs.append(
                '<ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f" transform="rotate(%.0f %.0f %.0f)" fill="%s"/>'
                % (cx, cy, rx, ry, angle, cx, cy, colour)
            )
    if flanks:
        blobs.append('<path d="M70-30C20-18-30-16-80-8L-80-30Z" fill="%s"/>' % flanks)
        blobs.append('<path d="M70 30C20 18-30 16-80 8L-80 30Z" fill="%s"/>' % flanks)
    blobs.append('<path d="%s" fill="#fff" opacity="0.22"/>' % KOI_SHINE)
    parts.append('<g clip-path="url(#%s)">%s</g>' % (clip, "".join(blobs)))
    parts.append('<circle cx="80" cy="-11" r="3" fill="#111"/><circle cx="80" cy="11" r="3" fill="#111"/>')
    return "".join(parts)


def loop_path(rng, index, count):
    """A smooth closed wandering loop, kept off the edges."""
    points = []
    n = 7
    phase = rng.uniform(0, math.tau)
    cx = WIDTH * (0.3 + 0.4 * ((index * 0.37) % 1.0))
    cy = HEIGHT * (0.35 + 0.3 * ((index * 0.61) % 1.0))
    for k in range(n):
        a = phase + k * math.tau / n
        rx = WIDTH * rng.uniform(0.22, 0.42)
        ry = HEIGHT * rng.uniform(0.2, 0.36)
        x = min(WIDTH - 120, max(120, cx + rx * math.cos(a)))
        y = min(HEIGHT - 90, max(90, cy + ry * math.sin(a)))
        points.append((x, y))
    d = "M%.0f %.0f" % points[0]
    for k in range(n):
        p0, p1, p2, p3 = (points[(k + j - 1) % n] for j in range(4))
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += "C%.0f %.0f %.0f %.0f %.0f %.0f" % (c1 + c2 + p2)
    return d + "Z"


def ripples(rng):
    out = []
    for k in range(7):
        x = rng.uniform(150, WIDTH - 150)
        y = rng.uniform(120, HEIGHT - 120)
        out.append(
            '<circle class="rip" cx="%.0f" cy="%.0f" r="70" style="animation-delay:-%.1fs;transform-origin:%.0fpx %.0fpx"/>'
            % (x, y, k * 1.6, x, y)
        )
    return "".join(out)


def build():
    rng = random.Random(SEED)
    style = (
        "text{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:%.1fpx;white-space:pre}"
        ".g{animation:shimmer 9s ease-in-out infinite;opacity:0}"
        ".g0{opacity:%.2f}"
        ".g1{animation-delay:-3s}"
        ".g2{animation-delay:-6s}"
        "@keyframes shimmer{0%%{opacity:0}20%%{opacity:%.2f}45%%{opacity:%.2f}65%%{opacity:0}100%%{opacity:0}}"
        ".koi{offset-rotate:auto;animation:swim linear infinite}"
        "@keyframes swim{from{offset-distance:0%%}to{offset-distance:100%%}}"
        ".body{animation:wiggle 2.4s ease-in-out infinite alternate;transform-origin:60px 0}"
        ".tail{animation:tail 1.1s ease-in-out infinite alternate;transform-origin:-70px 0}"
        "@keyframes tail{from{transform:rotate(-14deg)}to{transform:rotate(14deg)}}"
        ".koi{opacity:%.2f;filter:blur(%.1fpx)}"
        ".pad{opacity:%.2f}"
        "@keyframes wiggle{from{transform:rotate(-4deg)}to{transform:rotate(4deg)}}"
        ".pad{animation:bob 14s ease-in-out infinite alternate}"
        ".p1{animation-duration:17s}"
        ".p2{animation-duration:21s}"
        "@keyframes bob{from{transform:rotate(-3deg)}to{transform:rotate(3deg)}}"
        ".rip{fill:none;stroke:%s;stroke-width:2.5;stroke-dasharray:4 10;vector-effect:non-scaling-stroke;"
        "opacity:0;transform:scale(0.1);animation:ripple 11s ease-out infinite}"
        "@keyframes ripple{0%%{opacity:0;transform:scale(0.1)}8%%{opacity:%.2f}60%%{opacity:0;transform:scale(1.6)}100%%{opacity:0;transform:scale(1.6)}}"
        "@media (prefers-reduced-motion:reduce){.g1,.g2,.rip{display:none}}"
    ) % (FONT, GLINT_OPACITY, GLINT_OPACITY, GLINT_OPACITY, KOI_OPACITY, KOI_BLUR, PAD_OPACITY, hexc(koi.RIPPLE), RIPPLE_OPACITY)

    glints = "".join(
        '<g class="g g%d">%s</g>' % (k, glint_layer(k * 2.6)) for k in range(3)
    )

    pads = []
    spots = [(0.12, 0.2, 70, True), (0.86, 0.16, 60, False), (0.9, 0.78, 82, True), (0.1, 0.82, 56, False), (0.55, 0.9, 48, False)]
    for i, (fx, fy, r, flower) in enumerate(spots):
        pads.append(pad(rng, WIDTH * fx, HEIGHT * fy, r, flower, i))

    kois = []
    count = 5
    for i in range(count):
        path = loop_path(rng, i, count)
        art = fish_art(random.Random(SEED * 31 + i), i)
        size = 0.75 + 0.35 * ((i * 0.53) % 1.0)
        duration = rng.uniform(70, 120)
        delay = rng.uniform(0, duration)
        kois.append(
            '<g class="koi" style="offset-path:path(\'%s\');animation-duration:%.0fs;animation-delay:-%.0fs">'
            '<g class="body" style="animation-delay:-%.1fs"><g transform="scale(%.2f)">%s</g></g></g>'
            % (path, duration, delay, rng.uniform(0, 2), size, art)
        )

    style += "".join(".%s{fill:%s}" % (name, hexc(c)) for c, name in COLOURS.items())
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid slice">'
        "<style>%s</style>%s%s%s%s%s%s</svg>"
        % (WIDTH, HEIGHT, style, water(), glints, ripples(rng), "".join(kois), "".join(pads), veil())
    )


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    svg = build()
    target = os.path.join(sys.argv[1], "hooks", "scene.ts")
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("// Generated by TerminalSaver/tools/make_backdrop.py. Do not edit by hand.\n")
        handle.write("export const KOI_POND = %s\n" % json.dumps(svg))
    print("wrote %s: %d characters, %d tags" % (target, len(svg), svg.count("<")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
