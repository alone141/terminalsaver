#!/usr/bin/env python3
"""Turn the kitten picture into scenes/kitten_art.py, the pixel data the kitten scene draws from.

    python tools/make_kitten_art.py <picture>

Needs Pillow; the scene itself does not. The picture is expected at 211x374, the
size the regions in scenes/kitten.py are measured in. The watermark in the middle
of the left edge is painted out by blending the rows above and below it.
"""

import base64
import os
import sys
import zlib

from PIL import Image, ImageEnhance

SIZE = (211, 374)
WATERMARK = (0, 166, 62, 201)  # left, top, right, bottom
COLOURS = 240
SATURATION = 1.45  # the picture is dull; cells average colour away, so start richer


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    image = Image.open(sys.argv[1]).convert("RGB").resize(SIZE, Image.LANCZOS)
    pixels = image.load()
    left, top, right, bottom = WATERMARK
    for x in range(left, right):
        above, below = pixels[x, top - 1], pixels[x, bottom]
        for y in range(top, bottom):
            t = (y - top + 1) / (bottom - top + 1)
            pixels[x, y] = tuple(int(a * (1 - t) + b * t) for a, b in zip(above, below))
    image = ImageEnhance.Color(image).enhance(SATURATION)
    indexed = image.quantize(COLOURS, dither=Image.NONE)
    flat = indexed.getpalette()[: COLOURS * 3]
    palette = [(flat[i] << 16) | (flat[i + 1] << 8) | flat[i + 2] for i in range(0, len(flat), 3)]
    packed = base64.b64encode(zlib.compress(indexed.tobytes(), 9)).decode("ascii")
    lines = [packed[i : i + 100] for i in range(0, len(packed), 100)]
    target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scenes", "kitten_art.py")
    with open(target, "w", newline="\n") as out:
        out.write('"""Pixel data for the kitten scene. Written by tools/make_kitten_art.py; do not edit by hand."""\n\n')
        out.write("import base64\nimport zlib\n\n")
        out.write("WIDTH = %d\nHEIGHT = %d\n" % SIZE)
        out.write("# packed colours, indexed by the bytes of PIXELS\n")
        out.write("PALETTE = [\n")
        for i in range(0, len(palette), 8):
            out.write("    " + ", ".join("0x%06X" % c for c in palette[i : i + 8]) + ",\n")
        out.write("]\n_PACKED = (\n")
        for line in lines:
            out.write('    "%s"\n' % line)
        out.write(")\n# one palette index per pixel, row by row\n")
        out.write("PIXELS = zlib.decompress(base64.b64decode(_PACKED))\n")
    print("wrote %s (%d characters of data)" % (os.path.normpath(target), len(packed)))


if __name__ == "__main__":
    main()
