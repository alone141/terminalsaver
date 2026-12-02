"""Balloons at sunrise: hot air balloons drift over patchwork fields under a rising sun.

Up and down change the wind, through calm into the opposite direction. Left
click fires the burner of the balloon under the pointer, or launches a new
balloon from the ground below that column. Right click brings a balloon down
to land, or releases a flock of birds from open sky. t cycles the time of day
(sunrise, noon, sunset), b launches a balloon, f or space fires every burner,
a sends the banner plane across and v a flock of birds.
"""

import math
import random

from engine import Scene, mix, rgb, shade

TAU = math.tau

SKY_BANDS = 8
SKY_BEND = 0.55
BLEND_STEPS = 8
BLEND_SECONDS = 4.0
SUN_TRAVEL = 300.0

# sky top, sky middle, sky horizon, sun, cloud lit, cloud shade, haze, ground tint, tint amount
TIMES = [
    (
        rgb(134, 188, 234),
        rgb(244, 220, 176),
        rgb(240, 120, 48),
        rgb(255, 242, 184),
        rgb(255, 246, 230),
        rgb(246, 196, 164),
        rgb(238, 190, 150),
        rgb(255, 196, 110),
        0.12,
    ),
    (
        rgb(70, 144, 226),
        rgb(126, 186, 240),
        rgb(192, 226, 246),
        rgb(255, 253, 228),
        rgb(255, 255, 255),
        rgb(208, 222, 238),
        rgb(172, 208, 234),
        rgb(255, 255, 255),
        0.0,
    ),
    (
        rgb(72, 76, 144),
        rgb(216, 122, 132),
        rgb(250, 150, 62),
        rgb(255, 184, 98),
        rgb(252, 200, 184),
        rgb(176, 114, 154),
        rgb(204, 134, 134),
        rgb(124, 62, 92),
        0.3,
    ),
]
# sun position per time of day: column fraction, start and end height as fractions of the sky
SUN_PATHS = [(0.3, 0.74, 0.4), (0.5, 0.14, 0.14), (0.72, 0.5, 0.97)]

RIDGES = [
    # base height, extra height (fractions of the sky), wavelength in columns, colour, haze amount
    (0.06, 0.13, 0.62, rgb(112, 124, 170), 0.4),
    (0.03, 0.11, 0.41, rgb(96, 148, 118), 0.32),
    (0.0, 0.07, 0.27, rgb(86, 160, 84), 0.12),
]
RIDGE_TREE = rgb(52, 118, 62)

# background, mark colour, pattern, weight
FIELDS = [
    (rgb(104, 176, 76), rgb(70, 138, 56), "sparse", 5),
    (rgb(136, 196, 88), rgb(96, 158, 66), "sparse", 4),
    (rgb(228, 194, 90), rgb(186, 146, 52), "ears", 3),
    (rgb(158, 112, 72), rgb(120, 82, 50), "furrow", 2),
    (rgb(74, 152, 76), rgb(42, 110, 54), "rows", 3),
    (rgb(240, 218, 76), rgb(255, 246, 156), "bloom", 2),
    (rgb(162, 130, 198), rgb(122, 92, 164), "rows", 1),
    (rgb(118, 186, 82), rgb(228, 70, 60), "bloom", 1),
]
FIELD_WEIGHTS = [field[3] for field in FIELDS]
HEDGE = rgb(54, 122, 60)
HEDGE_MARK = rgb(36, 92, 46)
LAYER_HAZE = [0.22, 0.1, 0.0]
PATCH_WIDTH = [11, 17, 25]
PATCH_DEPTH = [2, 3, 4]
PATCH_SKEW = [1.5, -2.0, 2.5]

RIVER = [rgb(156, 206, 236), rgb(104, 170, 222), rgb(66, 134, 204)]
RIVER_MARK = rgb(196, 226, 244)
GLINT = rgb(255, 252, 226)
GLINT_HZ = 4.0

TREE = rgb(36, 104, 50)
TRUNK = rgb(104, 72, 44)
MILL_WALL = rgb(234, 222, 198)
MILL_LINE = rgb(120, 86, 60)
MILL_SAIL = rgb(250, 244, 228)
BARN_WALL = rgb(184, 56, 46)
BARN_ROOF = rgb(112, 40, 38)
BARN_LINE = rgb(244, 226, 206)
WOOL = rgb(248, 246, 238)
SHEEP_HEAD = rgb(58, 52, 50)
KITE = rgb(232, 52, 72)
KITE_TAIL = rgb(255, 214, 64)
KITE_LINE = rgb(238, 238, 230)
BIRD = rgb(48, 42, 52)
PLANE = rgb(204, 44, 44)
PLANE_ROPE = rgb(92, 86, 90)
BANNER_BG = rgb(252, 244, 216)
BANNER_FG = rgb(176, 38, 44)

ROPE = rgb(92, 70, 50)
BASKET_BG = rgb(126, 84, 46)
BASKET_FG = rgb(226, 188, 128)
FLAME = rgb(255, 236, 130)
FLAME_GLOW = rgb(255, 196, 70)
CAT_FACE = rgb(70, 40, 24)

RED = rgb(226, 54, 48)
ORANGE = rgb(244, 138, 40)
YELLOW = rgb(250, 212, 60)
GREEN = rgb(72, 176, 84)
TEAL = rgb(40, 168, 170)
BLUE = rgb(52, 108, 214)
PURPLE = rgb(140, 78, 188)
PINK = rgb(240, 110, 164)
WHITE = rgb(248, 244, 232)
NAVY = rgb(40, 54, 120)

LIVERIES = [
    [RED, YELLOW],
    [RED, WHITE, BLUE],
    [ORANGE, PURPLE, YELLOW],
    [TEAL, WHITE],
    [PINK, YELLOW, TEAL],
    [GREEN, YELLOW],
    [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE],
    [BLUE, WHITE],
    [PINK, WHITE, PURPLE],
    [NAVY, YELLOW, RED],
    [PURPLE, ORANGE],
]
SCHEMES = ["gores", "gores", "gores", "bands", "chevron", "swirl", "belt"]
CAT_COLOURS = [rgb(244, 156, 62), rgb(252, 226, 190)]

BANNERS = ["GOOD MORNING", "UP UP AND AWAY", "HAVE A NICE DAY", "LOOK UP", "HELLO DOWN THERE", "FLY WITH US"]

MAX_WIND = 6
WIND_SPEED = 1.5
MAX_FLEET = 12
MAX_BALLOONS = 22
MAX_FLOCKS = 8
GROUND_STAY = 6.0
DEFLATE = 1.5
BURN_SECONDS = 1.2

SKY, RIDGE, LAND, WATER, THING = 0, 1, 2, 3, 4


def rolling(rng, cols, wavelength):
    """Smooth 0..1 profile per column built from three sine waves."""
    waves = []
    for part, weight in ((1.0, 0.55), (0.43, 0.3), (0.19, 0.15)):
        waves.append((TAU / max(6.0, wavelength * part), rng.uniform(0, TAU), weight))
    return [sum(w * (0.5 + 0.5 * math.sin(x * f + p)) for f, p, w in waves) for x in range(cols)]


def cloud_runs(rng, width, height):
    """Rows of a flat-bottomed cloud as (row offset, first column, characters, is base)."""
    lumps = []
    count = max(2, width // 6)
    for i in range(count):
        at = (i + 0.5) / count
        tall = height * rng.uniform(0.55, 1.0) * (1.0 - 0.6 * abs(at - 0.5) * 2.0)
        lumps.append((width * at + rng.uniform(-1.0, 1.0), width / count * rng.uniform(0.8, 1.3), max(0.6, tall)))
    runs = []
    for r in range(height):
        covered = [r == 0] * width
        for centre, half, tall in lumps:
            if r >= tall:
                continue
            span = half * math.sqrt(1.0 - (r / tall) ** 2)
            for x in range(max(0, int(centre - span)), min(width, int(centre + span) + 1)):
                covered[x] = True
        x = 0
        while x < width:
            if not covered[x]:
                x += 1
                continue
            first = x
            while x < width and covered[x]:
                x += 1
            n = x - first
            if n == 1:
                text = ["_" if r == 0 else " "]
            else:
                text = ["("] + ["_" if r == 0 else " "] * (n - 2) + [")"]
            runs.append((-r, first, text, r == 0))
    return runs


class Balloon:
    def __init__(self, rng, depth, cat=False):
        self.depth = depth
        self.cat = cat
        self.scheme = "cat" if cat else rng.choice(SCHEMES)
        self.colours = CAT_COLOURS if cat else rng.choice(LIVERIES)
        self.shift = rng.randrange(6)
        self.phase = rng.uniform(0, TAU)
        self.drift = rng.uniform(-0.25, 0.25)
        self.cool = rng.uniform(0.5, 6.0)
        self.x = 0.0
        self.y = 0.0
        self.vy = 0.0
        self.cruise = 0.0
        self.burn = 0.0
        self.timer = 0.0
        self.mode = "fly"
        self.runs = []
        self.flame = (0, -1)
        self.high = 0
        self.low = 0
        self.half = 1

    def stripe(self, u, j, dx, k, gores, band):
        scheme = self.scheme
        if scheme == "gores":
            return min(gores - 1, int((math.asin(max(-1.0, min(1.0, u))) / math.pi + 0.5) * gores)) + self.shift
        if scheme == "bands":
            return (j + 4 * k) // band + self.shift
        if scheme == "chevron":
            return int((j + 4 * k + abs(dx + 0.5) * 0.5) // band) + self.shift
        if scheme == "swirl":
            return int((2 * j + dx + 400) // (2 * band)) + self.shift
        if scheme == "belt":
            return 1 if -band <= j < 0 else 0
        return 1 if j >= k // 2 and abs(u) < 0.45 else 0

    def shape(self, radius, haze, fade):
        """Build the sprite as runs of (row, column, chars, fgs, bgs or None, burner-lit bgs or None)."""
        k = max(1, int(radius + 0.5))
        lower = max(1, int(radius * 1.25 + 0.5))
        colours = [mix(c, haze, fade) for c in self.colours]
        count = len(colours)
        gores = 3 if radius < 1.6 else (5 if radius < 3.3 else 7)
        band = max(1, int(radius * 0.5 + 0.5))
        warmFrom = lower - max(1, (lower + 1) // 2)
        runs = []
        widest = 1
        half = 1
        topHalf = 1
        for j in range(-k, lower):
            v = (j + 0.5) / k
            if v < 0:
                w = 2.0 * radius * math.sqrt(max(0.0, 1.0 - v * v))
            else:
                w = 2.0 * radius * (1.0 - 0.7 * min(1.0, v / 1.25) ** 1.7)
            half = max(1, int(w + 0.5))
            widest = max(widest, half)
            if j == -k:
                topHalf = half
            n = 2 * half
            chars = [" "] * n
            bgs = []
            for i in range(n):
                dx = i - half
                bgs.append(colours[self.stripe((dx + 0.5) / half, j, dx, k, gores, band) % count])
            fgs = [shade(c, 0.62) for c in bgs]
            if j == -k:
                chars = ["."] + ["-"] * (n - 2) + ["."]
            elif v > 0.4:
                chars[0], chars[-1] = "\\", "/"
            else:
                chars[0], chars[-1] = "(", ")"
            glow = [mix(c, FLAME_GLOW, 0.55) for c in bgs] if j >= warmFrom else None
            runs.append((j, -half, chars, fgs, bgs, glow))

        self.high = -k
        if self.cat:
            face = "=^.^=" if widest >= 5 else "^.^"
            j, _, chars, fgs, _, _ = runs[min(len(runs) - 1, k - 1 if k > 1 else 0)]
            first = len(chars) // 2 - len(face) // 2
            for i, ch in enumerate(face):
                if 0 <= first + i < len(chars):
                    chars[first + i] = ch
                    fgs[first + i] = CAT_FACE
            if topHalf >= 3:
                ear = colours[0]
                dark = shade(ear, 0.62)
                for dx in (-topHalf, topHalf - 2):
                    runs.append((-k - 1, dx, ["/", "\\"], [dark, dark], [ear, ear], None))
                self.high = -k - 1

        j = lower
        if half >= 2:
            runs.append((j, -half, ["\\"], [ROPE], None, None))
            runs.append((j, half - 1, ["/"], [ROPE], None, None))
            self.flame = (j, -1)
            j += 1
            width = 2 * half - 2
        else:
            self.flame = (lower - 1, -1)
            width = 2
        basket = ["["] + ["_"] * (width - 2) + ["]"]
        runs.append((j, -(width // 2), basket, [BASKET_FG] * width, [BASKET_BG] * width, None))
        self.low = j
        self.half = widest
        self.runs = runs


class Balloons(Scene):
    name = "balloons at sunrise"
    keys = "up/dn wind  click fly/burn  rclick land/birds  t time"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.top = 0
        self.ground = 0
        self.scale = 1.0
        self.seed = rng.random()
        self.clock = 0.0
        self.windLevel = 2
        self.wind = self.windLevel * WIND_SPEED
        self.timeIndex = 0
        self.lastIndex = 0
        self.blend = 1.0
        self.blendStep = BLEND_STEPS
        self.modeClock = 0.0
        self.sunX, self.sunY = SUN_PATHS[0][0], SUN_PATHS[0][1]
        self.palette = list(TIMES[0])
        self.balloons = []
        self.fleet = 2
        self.spawnTimer = 2.0
        self.cloudDrift = [rng.uniform(0, 500.0), rng.uniform(0, 500.0)]
        self.clouds = []
        self.flocks = []
        self.plane = None
        self.sheep = []
        self.millAngle = rng.uniform(0, TAU)
        self.kite = None
        self.kiteAt = [0.0, 0.0]
        self.glintTick = -1
        self.glints = []
        self.nextFlock = rng.uniform(6.0, 14.0)
        self.nextPlane = rng.uniform(25.0, 45.0)

    # ---- layout -------------------------------------------------------

    def resize(self, cols, rows):
        oldCols, oldTop = self.cols, self.top
        self.cols, self.rows = cols, rows
        ground = 0 if rows < 2 else max(1, min(rows - 1, int(rows * 0.32 + 0.5)))
        self.ground = ground
        top = self.top = rows - ground
        self.scale = max(0.5, min(1.7, top / 21.0))
        self.sunR = max(1.0, min(4.5, top * 0.11))
        self.fleet = max(2, min(MAX_FLEET, cols * rows // 420))
        self.build_static()

        if not self.balloons:
            rng = self.rng
            for i in range(self.fleet):
                balloon = self.new_balloon(i == self.fleet // 2 and top >= 14)
                balloon.x = (i + rng.uniform(0.2, 0.8)) * cols / self.fleet
                balloon.y = balloon.cruise + rng.uniform(-1.0, 1.0)
                self.balloons.append(balloon)
            self.balloons.sort(key=lambda b: b.depth)
        else:
            for balloon in self.balloons:
                balloon.x *= cols / max(1, oldCols)
                balloon.y *= top / max(1, oldTop)
                self.pick_cruise(balloon)
                if balloon.mode == "ground":
                    balloon.y = self.ground_y(balloon)

        self.build_clouds()
        self.place_sheep()
        self.flocks = []
        self.plane = None
        self.glintTick = -1
        if self.kite is not None:
            self.kiteAt = [float(self.kite[0]), float(self.kite[1] - 2)]

    def blend_palette(self):
        a = TIMES[self.lastIndex]
        b = TIMES[self.timeIndex]
        t = self.blendStep / BLEND_STEPS
        self.palette = [mix(a[i], b[i], t) for i in range(8)] + [a[8] * (1 - t) + b[8] * t]

    def build_static(self):
        """Paint everything that does not move: sky, ridges, fields, river, buildings."""
        cols, rows, top, ground = self.cols, self.rows, self.top, self.ground
        rng = random.Random(self.seed)
        skyTop, skyMid, skyLow, sun, lit, dim, haze, tint, amount = self.palette

        bands = []
        for i in range(SKY_BANDS):
            t = i / (SKY_BANDS - 1)
            if t < SKY_BEND:
                bands.append(mix(skyTop, skyMid, t / SKY_BEND))
            else:
                bands.append(mix(skyMid, skyLow, (t - SKY_BEND) / (1 - SKY_BEND)))
        self.rowBand = [min(SKY_BANDS - 1, y * SKY_BANDS // top) for y in range(top)]
        self.sunColour = sun
        self.sunMark = shade(sun, 0.93)
        self.haloBands = [mix(c, sun, 0.4) for c in bands]
        farLit = mix(lit, skyMid, 0.4)
        farDim = mix(dim, skyMid, 0.4)
        self.cloudColours = [(farLit, farDim, mix(farDim, skyTop, 0.3)), (lit, dim, mix(dim, skyTop, 0.35))]
        self.haze = haze

        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]
        bgs = [[bands[self.rowBand[y]]] * cols if y < top else [0] * cols for y in range(rows)]
        mask = [bytearray(cols) for _ in range(rows)]

        def tinted(c, fade):
            return mix(mix(c, haze, fade), tint, amount)

        tallest = 0
        for i, (base, extra, wavelength, colour, fade) in enumerate(RIDGES):
            profile = rolling(rng, cols, max(24.0, cols * wavelength))
            heights = [int(top * (base + extra * v) + 0.5) for v in profile]
            if top < 5:
                heights = [0] * cols
            tallest = max(tallest, max(heights))
            self.paint_ridge(rng, heights, tinted(colour, fade), tinted(RIDGE_TREE, fade), i == 2, chars, fgs, bgs, mask)
        self.skyClear = top - tallest - 1

        scaleX = max(0.7, min(1.6, cols / 100.0))
        scaleY = max(0.5, min(2.0, ground / 9.0))
        crests = [[top] * cols]
        for share, swing, wavelength in ((0.3, 0.1, 0.55), (0.62, 0.13, 0.8)):
            f = TAU / max(20.0, cols * wavelength)
            p = rng.uniform(0, TAU)
            crests.append([top + int(ground * (share + swing * math.sin(x * f + p)) + 0.5) for x in range(cols)])
        widths = [max(4, int(w * scaleX)) for w in PATCH_WIDTH]
        depths = [max(1, int(d * scaleY + 0.5)) for d in PATCH_DEPTH]
        offsets = [rng.randrange(1000, 2000) for _ in range(3)]
        hedge = tinted(HEDGE, 0.05)
        hedgeMark = tinted(HEDGE_MARK, 0.05)
        kinds = {}
        shades = {}
        for y in range(top, rows):
            chRow, fgRow, bgRow, maskRow = chars[y], fgs[y], bgs[y], mask[y]
            for x in range(cols):
                layer = 2 if y >= crests[2][x] else (1 if y >= crests[1][x] else 0)
                d = y - crests[layer][x]
                maskRow[x] = LAND
                if layer and d == 0:
                    bgRow[x] = hedge
                    if rng.random() < 0.3:
                        chRow[x] = rng.choice("\"'^")
                        fgRow[x] = hedgeMark
                    continue
                key = (layer, int(x + PATCH_SKEW[layer] * d + offsets[layer]) // widths[layer], d // depths[layer])
                kind = kinds.get(key)
                if kind is None:
                    kind = kinds[key] = rng.choices(range(len(FIELDS)), FIELD_WEIGHTS)[0]
                pair = shades.get((kind, layer))
                if pair is None:
                    pair = shades[(kind, layer)] = (
                        tinted(FIELDS[kind][0], LAYER_HAZE[layer]),
                        tinted(FIELDS[kind][1], LAYER_HAZE[layer]),
                    )
                bgRow[x] = pair[0]
                pattern = FIELDS[kind][2]
                ch = " "
                if pattern == "sparse":
                    if rng.random() < 0.07:
                        ch = rng.choice(",.'")
                elif pattern == "ears":
                    if (x + d) % 2 == 0:
                        ch = "'"
                elif pattern == "furrow":
                    ch = "_"
                elif pattern == "rows":
                    if (x + d) % 3 == 0:
                        ch = ":"
                elif rng.random() < 0.14:
                    ch = "*"
                if ch != " ":
                    chRow[x] = ch
                    fgRow[x] = pair[1]

        self.riverCells = []
        if cols >= 20 and ground >= 3:
            centre = cols * 0.56
            p = rng.uniform(0, TAU)
            water = [tinted(c, 0.0) for c in RIVER]
            mark = tinted(RIVER_MARK, 0.0)
            for y in range(top, rows):
                d = (y - top + 0.5) / ground
                cx = centre + math.sin(d * 4.6 + p) * cols * 0.08 * (0.35 + d)
                half = 0.7 + d * d * cols * 0.04
                colour = water[min(2, int(d * 3))]
                for x in range(max(0, int(cx - half)), min(cols, int(cx + half) + 1)):
                    chars[y][x] = "~" if rng.random() < 0.12 else " "
                    fgs[y][x] = mark
                    bgs[y][x] = colour
                    mask[y][x] = WATER
                    self.riverCells.append((x, y))

        tree = tinted(TREE, 0.0)
        trunk = tinted(TRUNK, 0.0)
        for _ in range(cols // 11 if ground >= 3 else 0):
            x = rng.randrange(cols)
            y = rng.randrange(top, rows)
            d = (y - top) / ground
            if d < 0.3:
                self.put_static(chars, fgs, mask, x, y, rng.choice(("o", "@")), tree)
            elif d < 0.62:
                self.put_static(chars, fgs, mask, x, y - 1, "@@", tree)
                self.put_static(chars, fgs, mask, x, y, "||" if rng.random() < 0.5 else "@@", trunk if d > 0.45 else tree)
            else:
                self.put_static(chars, fgs, mask, x, y - 2, "_@@_", tree)
                self.put_static(chars, fgs, mask, x, y - 1, "(@@)", tree)
                self.put_static(chars, fgs, mask, x + 1, y, "||", trunk)

        self.mill = None
        if cols >= 44 and top >= 12 and ground >= 4:
            radius = max(2, min(5, top // 6))
            body = max(1, radius - 1)
            art = ["  _  ", " /o\\ "] + [" | | "] * body + ["/___\\"]
            left = int(cols * 0.15)
            base = min(rows - 1, top + int(ground * 0.18))
            wall = tinted(MILL_WALL, 0.0)
            line = tinted(MILL_LINE, 0.0)
            self.put_art(chars, fgs, bgs, mask, left, base, art, line, wall, 1)
            self.mill = (left + 2, base - len(art) + 2, radius)

        if cols >= 60 and top >= 4 and ground >= 5:
            art = [" ____ ", "/____\\", "|_[]_|"]
            left = int(cols * 0.83)
            base = min(rows - 1, top + int(ground * 0.24))
            self.put_art(chars, fgs, bgs, mask, left, base, art, tinted(BARN_LINE, 0.0), tinted(BARN_WALL, 0.0), 1)
            for x in range(left, min(cols, left + 6)):
                if base - 1 >= 0:
                    bgs[base - 1][x] = tinted(BARN_ROOF, 0.0)

        self.kite = None
        if cols >= 50 and top >= 12 and ground >= 4:
            x = int(cols * 0.7)
            y = min(rows - 1, top + int(ground * 0.45))
            self.kite = (x, y)
            self.put_static(chars, fgs, mask, x, y, "i", tinted(NAVY, 0.0))

        self.staticCh, self.staticFg, self.staticBg, self.mask = chars, fgs, bgs, mask
        for balloon in self.balloons:
            self.shape_balloon(balloon)

    def paint_ridge(self, rng, heights, colour, dots, wooded, chars, fgs, bgs, mask):
        cols, top = self.cols, self.top
        for x in range(cols):
            h = min(heights[x], top)
            if h <= 0:
                continue
            left = heights[x - 1] if x else h
            right = heights[x + 1] if x < cols - 1 else h
            yTop = top - h
            edge = None
            if h > left and h > right:
                edge = "."
            elif h > left:
                edge = "/"
            elif h > right:
                edge = "\\"
            for y in range(yTop + (1 if edge else 0), top):
                chars[y][x] = " "
                bgs[y][x] = colour
                mask[y][x] = RIDGE
                if wooded and rng.random() < 0.12:
                    chars[y][x] = rng.choice("o@")
                    fgs[y][x] = dots
            y = yTop if edge else yTop - 1
            if y >= 0:
                chars[y][x] = edge or "_"
                fgs[y][x] = colour

    def put_static(self, chars, fgs, mask, x, y, text, fg):
        if not 0 <= y < self.rows:
            return
        for i, ch in enumerate(text):
            cx = x + i
            if 0 <= cx < self.cols and mask[y][cx] in (LAND, THING) and ch != " ":
                chars[y][cx] = ch
                fgs[y][cx] = fg
                mask[y][cx] = THING

    def put_art(self, chars, fgs, bgs, mask, left, base, art, fg, bg, filledFrom):
        """Stamp a building; rows from `filledFrom` down get a solid wall between their outer marks."""
        for i, line in enumerate(art):
            y = base - len(art) + 1 + i
            if not 0 <= y < self.rows:
                continue
            first = len(line) - len(line.lstrip())
            last = len(line.rstrip()) - 1
            for dx in range(first, last + 1):
                x = left + dx
                if not 0 <= x < self.cols:
                    continue
                if line[dx] != " ":
                    chars[y][x] = line[dx]
                    fgs[y][x] = fg
                elif i >= filledFrom:
                    chars[y][x] = " "
                if i >= filledFrom:
                    bgs[y][x] = bg
                    mask[y][x] = THING

    def build_clouds(self):
        cols = self.cols
        rng = random.Random(self.seed + 1.0)
        self.clouds = []
        self.cloudMargin = 0
        if self.skyClear < 4 or cols < 12:
            return
        scale = max(0.6, min(1.6, cols / 100.0))
        for layer, count, low, high, tall, reach in ((0, cols // 26 + 1, 7, 15, 2, 0.55), (1, cols // 38 + 1, 13, 27, 4, 0.72)):
            limit = int(self.skyClear * reach)
            for i in range(count):
                width = int(rng.uniform(low, high) * scale)
                height = max(1, min(tall, limit // 3, rng.randrange(1, tall + 1) + (1 if self.top > 30 else 0)))
                if limit < height + 1:
                    continue
                y = height - 1 + rng.randrange(0, limit - height + 1)
                self.clouds.append((layer, (i + rng.random()) / count, y, cloud_runs(rng, width, height)))
                self.cloudMargin = max(self.cloudMargin, width + 2)

    def place_sheep(self):
        cols, rows, top, ground = self.cols, self.rows, self.top, self.ground
        rng = random.Random(self.seed + 2.0)
        self.sheep = []
        if cols < 40 or ground < 4:
            return
        for _ in range(max(3, min(8, cols // 16)) * 4):
            x = int(cols * rng.uniform(0.26, 0.47))
            y = top + int(ground * rng.uniform(0.35, 0.62))
            if len(self.sheep) < max(3, min(8, cols // 16)) and self.sheep_fits(x, y):
                self.sheep.append([x, y, rng.choice((-1, 1)), rng.uniform(1.0, 8.0)])

    def sheep_fits(self, x, y, skip=None):
        if not (0 <= y < self.rows and x >= 0 and x + 3 <= self.cols):
            return False
        maskRow = self.mask[y]
        if maskRow[x] != LAND or maskRow[x + 1] != LAND or maskRow[x + 2] != LAND:
            return False
        for other in self.sheep:
            if other is not skip and other[1] == y and abs(other[0] - x) < 4:
                return False
        return True

    # ---- balloons -----------------------------------------------------

    def shape_balloon(self, balloon):
        radius = (1.1 + 2.5 * balloon.depth) * self.scale
        balloon.shape(radius, self.haze, 0.32 * (1.0 - balloon.depth))

    def pick_cruise(self, balloon):
        low = 1 - balloon.high
        high = max(low, self.top - balloon.low - 2)
        balloon.cruise = self.rng.uniform(low, low + (high - low) * 0.85)

    def ground_row(self, balloon):
        if self.ground < 1:
            return self.rows - 1
        return min(self.rows - 1, self.top + int(balloon.depth * (self.ground - 1) + 0.5))

    def ground_y(self, balloon):
        return float(self.ground_row(balloon) - balloon.low)

    def new_balloon(self, cat=False, depth=None):
        rng = self.rng
        if depth is None:
            depth = rng.uniform(0.6, 0.95) if cat else rng.random() ** 1.4
        balloon = Balloon(rng, depth, cat)
        self.shape_balloon(balloon)
        self.pick_cruise(balloon)
        return balloon

    def launch(self, col=None):
        """Send a new balloon up from the ground under a column (a random one when none is given)."""
        rng = self.rng
        if col is None:
            col = rng.randrange(self.cols)
        if len(self.balloons) >= MAX_BALLOONS:
            for other in self.balloons:
                if other.mode == "fly":
                    other.mode = "land"
                    break
            if len(self.balloons) >= MAX_BALLOONS + 6:
                return
        balloon = self.new_balloon(self.top >= 14 and rng.random() < 0.12, rng.uniform(0.15, 1.0))
        balloon.x = col + 0.5
        balloon.y = self.ground_y(balloon)
        balloon.mode = "launch"
        balloon.burn = BURN_SECONDS
        self.balloons.append(balloon)
        self.balloons.sort(key=lambda b: b.depth)

    def fire(self, balloon):
        if balloon.mode in ("land", "ground"):
            balloon.mode = "launch" if balloon.mode == "ground" else "fly"
            self.pick_cruise(balloon)
        balloon.burn = BURN_SECONDS + 0.4
        balloon.cool = self.rng.uniform(2.5, 5.0)

    def balloon_at(self, col, row):
        for balloon in reversed(self.balloons):
            y = math.floor(balloon.y)
            if y + balloon.high - 1 <= row <= y + balloon.low + 1 and abs(col + 0.5 - balloon.x) <= balloon.half + 1.5:
                return balloon
        return None

    def release_birds(self, x=None, y=None):
        """Start a flock: from a point when one is given, otherwise flying in from a side."""
        rng = self.rng
        if len(self.flocks) >= MAX_FLOCKS:
            self.flocks.pop(0)
        if abs(self.wind) > 0.5:
            side = 1 if self.wind > 0 else -1
        else:
            side = rng.choice((-1, 1))
        age = 0.0
        if x is None:
            side = rng.choice((-1, 1))
            x = -12.0 if side > 0 else self.cols + 12.0
            y = rng.uniform(1.0, max(2.0, self.top * 0.6))
            age = 9.0
        birds = [(0.0, 0.0, rng.uniform(0, TAU))]
        for i in range(1, rng.randrange(5, 10)):
            rank = (i + 1) // 2
            birds.append((-side * rank * 2.0, (1 if i % 2 else -1) * rank * 0.55, rng.uniform(0, TAU)))
        self.flocks.append([float(x), float(y), side * rng.uniform(6.0, 9.0), age, birds, rng.uniform(0, TAU)])

    def send_plane(self):
        if self.plane is not None or self.cols < 40 or self.top < 8:
            return
        rng = self.rng
        side = rng.choice((-1, 1))
        text = "[ " + rng.choice(BANNERS) + " ]"
        y = rng.randrange(1, max(2, int(self.top * 0.3)))
        self.plane = [-2.0 if side > 0 else self.cols + 2.0, side, y, text]

    def next_time(self):
        self.lastIndex = self.timeIndex
        self.timeIndex = (self.timeIndex + 1) % len(TIMES)
        self.blend = 0.0
        self.blendStep = 0
        self.modeClock = 0.0

    # ---- simulation ---------------------------------------------------

    def step(self, dt):
        rng = self.rng
        cols, rows, top = self.cols, self.rows, self.top
        if cols < 1 or rows < 1:
            return
        self.clock += dt
        self.modeClock += dt
        self.wind += (self.windLevel * WIND_SPEED - self.wind) * min(1.0, 0.9 * dt)
        wind = self.wind

        if self.blend < 1.0:
            self.blend = min(1.0, self.blend + dt / BLEND_SECONDS)
            stepNow = int(self.blend * BLEND_STEPS)
            if stepNow != self.blendStep:
                self.blendStep = stepNow
                self.blend_palette()
                self.build_static()
        sunX, startY, endY = SUN_PATHS[self.timeIndex]
        part = min(1.0, self.modeClock / SUN_TRAVEL)
        ease = min(1.0, 0.7 * dt)
        self.sunX += (sunX - self.sunX) * ease
        self.sunY += (startY + (endY - startY) * part - self.sunY) * ease

        self.cloudDrift[0] += (wind * 0.16 + 0.12) * dt
        self.cloudDrift[1] += (wind * 0.32 + 0.25) * dt
        self.millAngle = (self.millAngle + (0.3 + 0.28 * abs(wind)) * (1 if wind >= 0 else -1) * dt) % TAU

        gone = []
        for balloon in self.balloons:
            if balloon.mode == "ground":
                balloon.timer -= dt
                if balloon.timer <= 0:
                    gone.append(balloon)
                continue
            rate = (0.6 + 0.5 * balloon.depth) * self.scale
            floor = self.ground_y(balloon)
            aloft = min(1.0, max(0.0, (floor - balloon.y) / 2.0))
            balloon.x += (wind * (0.35 + 0.65 * balloon.depth) + balloon.drift) * aloft * dt
            if balloon.mode == "launch":
                balloon.burn = max(balloon.burn, 0.3)
                if balloon.y <= balloon.cruise:
                    balloon.mode = "fly"
                    balloon.cool = rng.uniform(2.0, 5.0)
            elif balloon.mode == "fly":
                balloon.cool -= dt
                if balloon.cool <= 0 and balloon.burn <= 0:
                    if balloon.y > balloon.cruise or rng.random() < 0.15:
                        balloon.burn = rng.uniform(0.8, 1.4)
                    balloon.cool = rng.uniform(2.5, 6.0)
            if balloon.burn > 0:
                goal = -1.15 * rate
            elif balloon.mode == "land":
                goal = 0.9 * rate
            else:
                goal = 0.22 * rate
            balloon.vy += (goal - balloon.vy) * min(1.0, 0.9 * dt)
            balloon.burn = max(0.0, balloon.burn - dt)
            balloon.y += balloon.vy * dt
            ceiling = 1.0 - balloon.high
            if balloon.y < ceiling and balloon.vy < 0:
                balloon.vy *= 0.8
                balloon.burn = 0.0
            if balloon.y >= floor and balloon.mode != "launch":
                balloon.y = floor
                balloon.vy = 0.0
                balloon.burn = 0.0
                if balloon.mode == "land":
                    balloon.mode = "ground"
                    balloon.timer = GROUND_STAY
                else:
                    balloon.burn = BURN_SECONDS
            margin = balloon.half + 2
            if balloon.x > cols + margin or balloon.x < -margin:
                if len(self.balloons) - len(gone) > self.fleet + 3:
                    gone.append(balloon)
                else:
                    balloon.x = -margin if balloon.x > 0 else cols + margin
                    self.pick_cruise(balloon)
        for balloon in gone:
            self.balloons.remove(balloon)

        if len(self.balloons) < self.fleet:
            self.spawnTimer -= dt
            if self.spawnTimer <= 0:
                self.spawnTimer = rng.uniform(3.0, 7.0)
                if abs(wind) < 0.4:
                    self.launch()
                else:
                    balloon = self.new_balloon(top >= 14 and rng.random() < 0.1)
                    balloon.x = -balloon.half - 2.0 if wind > 0 else cols + balloon.half + 2.0
                    balloon.y = balloon.cruise
                    self.balloons.append(balloon)
                    self.balloons.sort(key=lambda b: b.depth)

        for flock in self.flocks:
            flock[0] += (flock[2] + wind * 0.3) * dt
            flock[1] += 0.25 * math.sin(flock[3] * 0.6 + flock[5]) * dt - (0.5 * dt if flock[1] > top * 0.7 else 0.0)
            flock[3] += dt
        self.flocks = [flock for flock in self.flocks if -30 < flock[0] < cols + 30]
        self.nextFlock -= dt
        if self.nextFlock <= 0:
            self.nextFlock = rng.uniform(22.0, 48.0)
            if cols >= 20 and top >= 5:
                self.release_birds()

        if self.plane is not None:
            self.plane[0] += self.plane[1] * 9.0 * dt
            span = len(self.plane[3]) + 12
            if self.plane[0] < -span or self.plane[0] > cols + span:
                self.plane = None
        self.nextPlane -= dt
        if self.nextPlane <= 0:
            self.nextPlane = rng.uniform(70.0, 130.0)
            self.send_plane()

        for sheep in self.sheep:
            sheep[3] -= dt
            if sheep[3] <= 0:
                sheep[3] = rng.uniform(2.0, 10.0)
                move = rng.choice((-1, 1))
                sheep[2] = move
                if rng.random() < 0.7 and self.sheep_fits(sheep[0] + move, sheep[1], sheep):
                    sheep[0] += move

        if self.kite is not None:
            reach = top * 0.5
            strength = min(1.0, abs(wind) / 3.5)
            side = 1 if wind >= 0 else -1
            goalX = self.kite[0] + side * reach * (0.25 + 1.1 * strength) + 1.2 * math.sin(self.clock * 1.3)
            goalY = self.kite[1] - reach * (0.2 + 0.8 * strength) + 0.6 * math.sin(self.clock * 0.9)
            ease = min(1.0, 1.2 * dt)
            self.kiteAt[0] += (goalX - self.kiteAt[0]) * ease
            self.kiteAt[1] += (goalY - self.kiteAt[1]) * ease

    # ---- drawing ------------------------------------------------------

    def features(self):
        return [(self, "draw_balloon"), (self, "draw_mill"), (self, "draw_kite"), (self, "draw_sun")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        chars = [row[:] for row in self.staticCh]
        fgs = [row[:] for row in self.staticFg]
        bgs = [row[:] for row in self.staticBg]
        mask = self.mask

        self.draw_sun(chars, fgs, bgs)
        self.draw_clouds(0, chars, fgs, bgs)

        tick = int(self.clock * GLINT_HZ)
        if tick != self.glintTick:
            self.build_glints(tick)
        for x, y, ch in self.glints:
            chars[y][x] = ch
            fgs[y][x] = GLINT

        for x, y, facing, _ in self.sheep:
            if y < rows and x + 3 <= cols:
                head = x + 2 if facing > 0 else x
                body = x if facing > 0 else x + 1
                chars[y][body] = chars[y][body + 1] = "@"
                fgs[y][body] = fgs[y][body + 1] = WOOL
                chars[y][head] = "o"
                fgs[y][head] = SHEEP_HEAD

        self.draw_mill(chars, fgs)
        self.draw_kite(chars, fgs)

        near = False
        for balloon in self.balloons:
            if not near and balloon.depth >= 0.5:
                near = True
                self.draw_clouds(1, chars, fgs, bgs)
            self.draw_balloon(balloon, chars, fgs, bgs)
        if not near:
            self.draw_clouds(1, chars, fgs, bgs)

        clock = self.clock
        for fx, fy, _, age, birds, _ in self.flocks:
            spread = min(1.0, age / 2.5)
            for ox, oy, phase in birds:
                x = math.floor(fx + ox * spread)
                y = math.floor(fy + oy * spread)
                if 0 <= x < cols and 0 <= y < rows:
                    chars[y][x] = "v" if math.sin(clock * 7.0 + phase) > -0.2 else "-"
                    fgs[y][x] = BIRD

        if self.plane is not None:
            nose, side, y, text = self.plane
            x = math.floor(nose)
            if side > 0:
                self.put(chars, fgs, bgs, x - 4, y, "-=|=>", PLANE, None)
                self.put(chars, fgs, bgs, x - 8, y, "~~~~", PLANE_ROPE, None)
                self.put(chars, fgs, bgs, x - 8 - len(text), y, text, BANNER_FG, BANNER_BG)
            else:
                self.put(chars, fgs, bgs, x, y, "<=|=-", PLANE, None)
                self.put(chars, fgs, bgs, x + 5, y, "~~~~", PLANE_ROPE, None)
                self.put(chars, fgs, bgs, x + 9, y, text, BANNER_FG, BANNER_BG)
        return chars, fgs, bgs

    def put(self, chars, fgs, bgs, x, y, text, fg, bg):
        if not 0 <= y < self.rows:
            return
        for i, ch in enumerate(text):
            cx = x + i
            if 0 <= cx < self.cols:
                chars[y][cx] = ch
                fgs[y][cx] = fg
                if bg is not None:
                    bgs[y][cx] = bg

    def draw_sun(self, chars, fgs, bgs):
        cols, top = self.cols, self.top
        cx = self.sunX * cols
        cy = self.sunY * top
        r = self.sunR
        halo = r + max(1.0, r * 0.45)
        mask = self.mask
        sun, mark = self.sunColour, self.sunMark
        for y in range(max(0, int(cy - halo)), min(top, int(cy + halo) + 1)):
            dy = y + 0.5 - cy
            rest = halo * halo - dy * dy
            if rest <= 0:
                continue
            span = math.sqrt(rest) * 2.0
            inner = r * r - dy * dy
            inner = math.sqrt(inner) * 2.0 if inner > 0 else -1.0
            glow = self.haloBands[self.rowBand[y]]
            maskRow, chRow, fgRow, bgRow = mask[y], chars[y], fgs[y], bgs[y]
            for x in range(max(0, int(cx - span)), min(cols, int(cx + span) + 1)):
                if maskRow[x]:
                    continue
                if abs(x + 0.5 - cx) <= inner:
                    bgRow[x] = sun
                    if chRow[x] == " ":
                        chRow[x] = "@"
                        fgRow[x] = mark
                else:
                    bgRow[x] = glow

    def draw_clouds(self, layer, chars, fgs, bgs):
        cols = self.cols
        lit, dim, edge = self.cloudColours[layer]
        margin = self.cloudMargin
        span = cols + 2 * margin
        drift = self.cloudDrift[layer]
        limit = min(self.rows, self.skyClear)
        for cloudLayer, at, y, runs in self.clouds:
            if cloudLayer != layer:
                continue
            x = int((at * span + drift) % span) - margin
            for dy, first, text, base in runs:
                row = y + dy
                if not 0 <= row < limit:
                    continue
                start = x + first
                a = -start if start < 0 else 0
                b = min(len(text), cols - start)
                if a >= b:
                    continue
                chars[row][start + a : start + b] = text[a:b]
                fgs[row][start + a : start + b] = [edge] * (b - a)
                bgs[row][start + a : start + b] = [dim if base else lit] * (b - a)

    def build_glints(self, tick):
        self.glintTick = tick
        t = tick / GLINT_HZ
        sin = math.sin
        glints = []
        for x, y in self.riverCells:
            v = sin(x * 0.9 + y * 1.7 + t * 2.1) + sin(x * 0.37 - t * 1.3 + y * 0.8)
            if v > 1.3:
                glints.append((x, y, "*" if v > 1.75 else "~"))
        self.glints = glints

    def draw_mill(self, chars, fgs):
        if self.mill is None:
            return
        cols, rows = self.cols, self.rows
        hubX, hubY, radius = self.mill
        cells = {}
        for arm in range(4):
            angle = self.millAngle + arm * TAU / 4
            ca, sa = math.cos(angle), math.sin(angle)
            if abs(sa) < 0.38:
                ch = "-"
            elif abs(ca) < 0.38:
                ch = "|"
            else:
                ch = "\\" if ca * sa > 0 else "/"
            for i in range(2, radius * 4 + 1):
                reach = i / 4.0
                cells[(hubX + int(round(ca * reach * 2.0)), hubY + int(round(sa * reach)))] = ch
        cells[(hubX, hubY)] = "o"
        for (x, y), ch in cells.items():
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = MILL_SAIL if ch != "o" else MILL_LINE

    def draw_kite(self, chars, fgs):
        if self.kite is None:
            return
        cols, rows = self.cols, self.rows
        anchorX, anchorY = self.kite
        kx = math.floor(self.kiteAt[0])
        ky = max(1, min(anchorY - 2, math.floor(self.kiteAt[1])))
        side = 1 if kx >= anchorX else -1
        height = anchorY - ky
        for y in range(ky + 2, anchorY):
            t = (anchorY - y) / height
            x = int(anchorX + (kx - anchorX) * t ** 1.4)
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = "/" if side > 0 else "\\"
                fgs[y][x] = KITE_LINE
        for dy, text in ((0, "/\\"), (1, "\\/")):
            y = ky + dy
            for i, ch in enumerate(text):
                x = kx + i
                if 0 <= x < cols and 0 <= y < rows:
                    chars[y][x] = ch
                    fgs[y][x] = KITE
        tail = 1 if self.wind >= 0 else -1
        for i in range(3):
            x = kx + (2 + i if tail > 0 else -1 - i)
            y = ky + 1 + (1 if i == 2 else 0)
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = "~"
                fgs[y][x] = KITE_TAIL

    def draw_balloon(self, balloon, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        left = math.floor(balloon.x)
        y = balloon.y
        firstRow = balloon.high
        if balloon.mode == "fly":
            y += 0.35 * math.sin(self.clock * 0.6 + balloon.phase)
        elif balloon.mode == "ground" and balloon.timer < DEFLATE:
            firstRow = balloon.low - int((balloon.low - balloon.high) * balloon.timer / DEFLATE)
        base = math.floor(y)
        burning = balloon.burn > 0
        for dy, dx, text, runFg, runBg, glow in balloon.runs:
            row = base + dy
            if dy < firstRow or not 0 <= row < rows:
                continue
            start = left + dx
            a = -start if start < 0 else 0
            b = min(len(text), cols - start)
            if a >= b:
                continue
            chars[row][start + a : start + b] = text[a:b]
            fgs[row][start + a : start + b] = runFg[a:b]
            if runBg is not None:
                bgs[row][start + a : start + b] = (glow if burning and glow is not None else runBg)[a:b]
        if burning:
            row = base + balloon.flame[0]
            if 0 <= row < rows:
                flick = int(self.clock * 9.0 + balloon.phase) % 2
                for i in range(2):
                    x = left + balloon.flame[1] + i
                    if 0 <= x < cols:
                        chars[row][x] = "^" if (i + flick) % 2 else "*"
                        fgs[row][x] = FLAME

    # ---- input --------------------------------------------------------

    def key(self, key):
        if key == "up":
            self.windLevel = min(MAX_WIND, self.windLevel + 1)
        elif key == "down":
            self.windLevel = max(-MAX_WIND, self.windLevel - 1)
        elif key == "t":
            self.next_time()
        elif key in ("b", "n"):
            if self.cols > 0:
                self.launch()
        elif key in ("f", " "):
            for balloon in self.balloons:
                if balloon.mode == "fly":
                    balloon.burn = BURN_SECONDS + self.rng.uniform(0.0, 0.5)
        elif key == "a":
            self.send_plane()
        elif key == "v":
            self.release_birds()

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        balloon = self.balloon_at(col, row)
        if button == 1:
            if balloon is not None:
                self.fire(balloon)
            else:
                self.launch(col)
        elif balloon is not None:
            if balloon.mode != "ground":
                balloon.mode = "land"
                balloon.burn = 0.0
        else:
            self.release_birds(col + 0.5, row + 0.5)


SCENE = Balloons
