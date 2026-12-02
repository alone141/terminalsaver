"""Cherry blossoms: a spring garden where petals drift from a cherry tree over a stream.

Up and down change the breeze from still air to a wind that strips the
blossom. Left click shakes a branch, drops a ripple in the water, wakes the
cat, or starts a whirl of petals in open air. Right click lights or puts out
a lantern, sends a bird off across the sky, or adds a butterfly. g blows a
gust, t moves on to the next time of day, b calls a flock of birds.
"""

import math
import random

from engine import Scene, mix, rgb

TAU = math.tau

CYCLE_SECONDS = 360.0
START_PHASE = 0.22
SKIP_SPEED = 0.2
BLEND_STEPS = 24
TIME_STOPS = [0.10, 0.55, 0.74]

KEYFRAMES = []


def tone(day, sunset, evening):
    """Register a colour that follows the time of day; returns its palette index."""
    KEYFRAMES.append((rgb(*day), rgb(*sunset), rgb(*evening)))
    return len(KEYFRAMES) - 1


SKY = [
    tone((118, 170, 222), (84, 94, 158), (14, 18, 48)),
    tone((140, 186, 228), (138, 114, 168), (20, 24, 60)),
    tone((162, 200, 232), (194, 134, 158), (28, 32, 74)),
    tone((186, 214, 236), (234, 158, 138), (40, 40, 88)),
    tone((208, 226, 238), (250, 188, 128), (58, 50, 100)),
    tone((228, 234, 236), (254, 212, 150), (84, 64, 110)),
]
HILL = [
    tone((188, 206, 224), (176, 128, 150), (44, 44, 86)),
    tone((160, 192, 194), (134, 106, 138), (32, 38, 72)),
    tone((134, 178, 152), (102, 96, 112), (24, 36, 58)),
]
HILL_LINE = [
    tone((150, 172, 198), (140, 98, 126), (66, 64, 112)),
    tone((122, 160, 166), (102, 78, 112), (52, 58, 98)),
    tone((100, 148, 122), (76, 72, 90), (40, 56, 82)),
]
GRASS = [
    tone((150, 196, 120), (128, 128, 90), (28, 52, 56)),
    tone((126, 182, 100), (108, 114, 78), (24, 46, 50)),
    tone((104, 166, 86), (90, 100, 68), (20, 40, 44)),
]
GRASS_MARK = tone((78, 136, 66), (66, 80, 52), (42, 74, 70))
WATER = [
    tone((156, 204, 228), (238, 176, 150), (44, 56, 104)),
    tone((124, 182, 216), (204, 142, 150), (34, 46, 92)),
    tone((98, 162, 204), (152, 112, 150), (26, 38, 80)),
]
WATER_GLINT = tone((238, 248, 252), (255, 228, 184), (124, 144, 204))
TRUNK = tone((70, 46, 40), (54, 34, 40), (20, 16, 28))
TRUNK_HI = tone((124, 90, 72), (104, 70, 64), (52, 44, 62))
BLOSSOM = [
    tone((255, 236, 242), (255, 216, 206), (154, 134, 180)),
    tone((250, 190, 212), (244, 158, 170), (118, 92, 152)),
    tone((226, 140, 176), (204, 110, 140), (86, 64, 126)),
]
# foreground used on each blossom band; two bands share one so runs stay long
BLOSSOM_FG = [BLOSSOM[2], BLOSSOM[0], BLOSSOM[0]]
PETAL_HOT = tone((240, 112, 160), (230, 96, 130), (170, 110, 170))
PETAL_GROUND = tone((255, 224, 236), (255, 200, 196), (150, 128, 176))
PETAL = [BLOSSOM[1], BLOSSOM[2], PETAL_HOT]
BRIDGE = tone((176, 56, 44), (158, 46, 48), (62, 24, 44))
BRIDGE_RAIL = tone((208, 74, 54), (190, 60, 56), (92, 38, 58))
BRIDGE_DARK = tone((108, 30, 28), (92, 24, 32), (30, 12, 26))
STONE = tone((150, 150, 146), (140, 120, 124), (74, 74, 100))
PAGODA = tone((118, 130, 164), (92, 70, 112), (16, 18, 40))
ROOF = tone((58, 50, 62), (50, 36, 54), (12, 10, 24))
ROOF_FG = tone((104, 92, 108), (92, 66, 88), (36, 32, 56))
BIRD = tone((70, 80, 100), (60, 40, 70), (130, 130, 160))
SUN = tone((255, 249, 222), (255, 142, 86), (255, 142, 86))
CAT = tone((240, 206, 160), (236, 180, 140), (132, 116, 124))
PAPER = tone((224, 80, 70), (214, 70, 70), (116, 52, 74))
STRING = tone((96, 88, 96), (84, 62, 80), (60, 56, 84))
CHIME = tone((76, 150, 190), (120, 110, 160), (120, 150, 200))

MOON = rgb(238, 234, 210)
MOON_MARK = rgb(190, 186, 170)
STAR = rgb(222, 226, 242)
STAR_DIM = rgb(120, 124, 160)
LAMP_LIT = [rgb(255, 200, 100), rgb(246, 176, 76)]
LAMP_RIB = rgb(150, 62, 30)
GLOW = rgb(255, 190, 100)
FIREFLY = rgb(206, 240, 120)
FIREFLY_DIM = rgb(120, 150, 80)
TING = rgb(255, 255, 255)
RIPPLE = rgb(250, 252, 255)
WINGS = [rgb(250, 210, 60), rgb(255, 255, 255), rgb(90, 130, 230), rgb(240, 130, 40)]

MAX_LEVEL = 6
LEVEL_WIND = [0.0, 1.0, 2.2, 3.8, 5.8, 8.5, 12.0]
LEVEL_BLOOM = [1.0, 1.0, 1.0, 0.94, 0.8, 0.6, 0.42]
LEVEL_RATE = [0.4, 1.5, 3.2, 5.5, 9.0, 14.0, 22.0]
BLOOM_STEPS = 20
STRIP_WIND = 5.0
GLINT_HZ = 4.0
FLOAT_LIFE = 150.0
WHIRL_RANGE = 144.0
MAX_WHIRLS = 4
MAX_BUTTERFLIES = 8
MAX_BIRDS = 24
MAX_RIPPLES = 12

PAGODA_ART = [
    "    ^    ",
    "   /_\\   ",
    "  __|__  ",
    "  /___\\  ",
    " ___|___ ",
    " /_____\\ ",
    "   |_|   ",
]
TORII_ART = [
    "\\_________/",
    "  |_____|  ",
    "  |     |  ",
    "  |     |  ",
]
LANTERN_ART = [
    " _^_ ",
    "/___\\",
    " [o] ",
    " /H\\ ",
]
CAT_ART = [" /\\_/\\", "( -.- )"]
CAT_AWAKE = "( o.o )"
WING_FRAMES = ["}{", ")(", "]["]
PETAL_CHARS = ".,*'`"
GROUND_CHARS = ".,.,*"
FLOAT_CHARS = "*o."


def sky_state(phase):
    """Palette keyframes to blend at a phase of the day: (from, to, amount)."""
    if phase < 0.40:
        return 0, 0, 0.0
    if phase < 0.55:
        return 0, 1, (phase - 0.40) / 0.15
    if phase < 0.68:
        return 1, 2, (phase - 0.55) / 0.13
    if phase < 0.90:
        return 2, 2, 0.0
    if phase < 0.95:
        return 2, 1, (phase - 0.90) / 0.05
    return 1, 0, (phase - 0.95) / 0.05


def palette_at(a, b, t):
    if t <= 0.0 or a == b:
        return [frame[a] for frame in KEYFRAMES]
    return [mix(frame[a], frame[b], t) for frame in KEYFRAMES]


def grow_tree(rng, baseX, baseRow, heightRows, lean):
    """Grow a cherry tree upward from a base cell.

    Works in square units (one column wide, half a row tall). Returns the
    trunk as {(col, row): True for solid wood or a line character} and the
    blossom clouds as (x, y, radius).
    """
    trunk = {}
    blobs = []
    size = heightRows * 2.0
    if size < 6.0:
        trunk[(baseX, baseRow)] = "|"
        blobs.append((baseX + 0.5, baseRow * 2.0 - size * 0.5 + 1.0, max(1.5, size * 0.6)))
        return trunk, blobs
    depthMax = 4 if size >= 34.0 else (3 if size >= 16.0 else 2)
    reach = sum(0.7 ** i for i in range(depthMax + 1))

    def mark(x, y, thick, angle):
        row = int(y // 2)
        if thick >= 1.5:
            half = thick / 2.0
            for cx in range(math.floor(x - half + 0.5), math.floor(x + half + 0.5)):
                trunk[(cx, row)] = True
            return
        key = (math.floor(x), row)
        if trunk.get(key) is not True:
            lay = abs(angle)
            if lay < 0.4:
                trunk[key] = "|"
            elif lay < 1.1:
                trunk[key] = "/" if angle > 0 else "\\"
            else:
                trunk[key] = "_"

    def branch(x, y, angle, length, thick, depth):
        steps = int(length / 0.5) + 1
        for s in range(steps):
            angle += rng.uniform(-0.035, 0.035) - angle * 0.012
            x += math.sin(angle) * 0.5
            y -= math.cos(angle) * 0.5
            mark(x, y, thick * (1.0 - 0.35 * s / steps), angle)
        if depth >= depthMax:
            blobs.append((x, y, max(2.0, size * rng.uniform(0.10, 0.15))))
            return
        if depth >= depthMax - 2:
            blobs.append((x, y, max(2.0, size * rng.uniform(0.07, 0.10))))
        turns = [-rng.uniform(0.4, 0.95), rng.uniform(0.4, 0.95)]
        if depth == 0 or rng.random() < 0.4:
            turns.append(rng.uniform(-0.2, 0.2))
        for turn in turns:
            child = max(-1.35, min(1.35, angle + turn))
            branch(x, y, child, length * rng.uniform(0.62, 0.78), thick * 0.56, depth + 1)

    branch(baseX + 0.5, baseRow * 2.0 + 2.0, lean, size * 0.9 / reach, max(1.0, size * 0.085), 0)
    trunk.setdefault((baseX - 1 - int(size * 0.0425), baseRow), "/")
    trunk.setdefault((baseX + 1 + int(size * 0.0425), baseRow), "\\")
    return trunk, blobs


def bloom_cells(rng, blobs, cols, rows):
    """Turn blossom clouds into cells: (col, row, hold, band, char).

    hold is how much bloom the tree needs for the cell to show; band is the
    shade (0 lightest) or -1 for a loose blossom on the edge.
    """
    field = {}
    for bx, by, r in blobs:
        for row in range(max(0, int((by - r) // 2)), min(rows - 1, int((by + r) // 2)) + 1):
            dy = row * 2 + 1 - by
            for cx in range(max(0, math.floor(bx - r)), min(cols - 1, math.floor(bx + r)) + 1):
                d = math.hypot(cx + 0.5 - bx, dy) / r
                if d >= 1.0:
                    continue
                old = field.get((cx, row))
                if old is None or old[0] < 1.0 - d:
                    field[(cx, row)] = (1.0 - d, dy / r)
    cells = []
    phase = rng.uniform(0, TAU)
    for (x, row), (dens, rel) in field.items():
        pick = rng.random()
        hold = 0.1 + 0.9 * (0.55 * rng.random() + 0.45 * (1.0 - dens))
        if dens < 0.16:
            if pick < 0.7:
                cells.append((x, row, hold, -1, "*.'`,*"[int(pick * 8.5)]))
            continue
        light = 0.5 - 0.42 * rel + 0.12 * math.sin(x * 0.3 + row * 1.9 + phase)
        band = 0 if light > 0.62 else (1 if light > 0.30 else 2)
        if pick < 0.12:
            ch = "@"
        elif pick < 0.34:
            ch = "*"
        elif pick < 0.46:
            ch = "o"
        elif pick < 0.56:
            ch = "."
        elif pick < 0.62:
            ch = "'"
        else:
            ch = " "
        cells.append((x, row, hold, band, ch))
    return cells


class Garden(Scene):
    name = "cherry blossoms"
    keys = "up/dn wind  click shake  rclick wings  g gust  t time"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.seed = rng.random()
        self.clock = 0.0
        self.phase = START_PHASE
        self.skip = None
        self.dark = 0.0
        self.level = 2
        self.gust = 0.0
        self.wind = 0.0
        self.nextGust = rng.uniform(4.0, 9.0)
        self.bloom = 1.0
        self.bloomStep = BLOOM_STEPS
        self.swing = 0.0
        self.swingSpeed = 0.0
        self.ting = 0.0
        self.catAwake = 0.0
        self.flips = []
        self.petals = []
        self.settled = []
        self.settledAt = set()
        self.floaters = []
        self.ripples = []
        self.whirls = []
        self.birds = []
        self.butterflies = []
        self.fireflies = []
        self.spawnDebt = 0.0
        self.nextFlock = rng.uniform(12.0, 30.0)
        self.nextRipple = rng.uniform(3.0, 8.0)
        self.palKey = None
        self.pal = palette_at(0, 0, 0.0)
        self.frontDirty = True
        self.glintTick = -1
        self.glints = []

    # ---- layout -------------------------------------------------------

    def resize(self, cols, rows):
        self.cols, self.rows = cols, rows
        rng = random.Random(self.seed)
        hz = self.horizon = rows if rows < 2 else max(1, min(rows - 1, int(rows * 0.58)))
        ground = self.groundRows = rows - hz

        self.baseCh = [[" "] * cols for _ in range(rows)]
        self.baseFg = [[GRASS_MARK] * cols for _ in range(rows)]
        self.baseBg = []
        self.baseMask = []
        for y in range(rows):
            if y < hz:
                self.baseBg.append([SKY[min(5, y * 6 // hz)]] * cols)
                self.baseMask.append(bytearray(cols))
                continue
            self.baseBg.append([GRASS[min(2, (y - hz) * 3 // ground)]] * cols)
            self.baseMask.append(bytearray(b"\x02") * cols)
            chRow = self.baseCh[y]
            for x in range(cols):
                if rng.random() < 0.05:
                    chRow[x] = rng.choice(",.'`\"")

        self.stars = []
        for _ in range(cols * hz // 90):
            self.stars.append(
                (
                    rng.randrange(cols),
                    rng.randrange(max(1, int(hz * 0.8))),
                    rng.choice("..+*"),
                    rng.uniform(0, 9.0),
                    rng.uniform(0.3, 1.0),
                )
            )

        farHeights = self.paint_hills(rng)
        self.paint_art(PAGODA_ART, int(cols * 0.47), hz - self.far_height(farHeights, 0.47) + 1, PAGODA, 1, 50, 12)
        if ground >= 3:
            self.paint_art(TORII_ART, int(cols * 0.74), min(rows - 1, hz + ground // 8), BRIDGE_RAIL, 4, 60, 8)
        self.paint_stream(rng)
        self.paint_bridge()
        self.place_stone_lantern()

        self.canopy = []
        self.treeX = int(cols * 0.22) if cols >= 20 else cols // 3
        treeBase = min(rows - 1, hz + int(ground * 0.45))
        plans = []
        if cols >= 80 and hz >= 12:
            plans.append((int(cols * 0.89), min(rows - 1, hz + (1 if ground > 2 else 0)), int(hz * 0.5), 0.1))
        plans.append((self.treeX, treeBase, max(1, treeBase), rng.uniform(-0.12, 0.12)))
        for baseX, baseRow, height, lean in plans:
            trunk, blobs = grow_tree(rng, baseX, baseRow, height, lean)
            for (x, y), kind in trunk.items():
                if not (0 <= x < cols and 0 <= y < rows):
                    continue
                self.baseMask[y][x] = 4
                self.baseFg[y][x] = TRUNK_HI
                if kind is True:
                    self.baseBg[y][x] = TRUNK
                    pick = rng.random()
                    self.baseCh[y][x] = "|" if pick < 0.45 else (")" if pick < 0.53 else ("(" if pick < 0.61 else " "))
                else:
                    self.baseCh[y][x] = kind
            self.canopy.extend(bloom_cells(rng, blobs, cols, rows))

        self.place_eave()
        self.place_cat()
        if len(self.flips) != len(self.lamps):
            self.flips = [False] * len(self.lamps)

        self.maxPetals = max(4, cols * rows // 45)
        self.maxSettled = max(2, cols * ground // 22)
        self.maxFloaters = max(2, cols // 2)
        self.petals = []
        self.settled = []
        self.settledAt = set()
        self.floaters = []
        self.ripples = []
        self.whirls = []
        self.birds = []
        self.glintTick = -1
        self.build_front()
        self.seed_life()

    def paint_hills(self, rng):
        cols, hz = self.cols, self.horizon
        far = []
        for layer, (base, span) in enumerate(((0.22, 0.26), (0.10, 0.18), (0.03, 0.10))):
            wave = TAU / (hz * rng.uniform(3.0, 5.0) + 8.0)
            phases = [rng.uniform(0, TAU) for _ in range(3)]
            heights = []
            for x in range(cols):
                n = 0.5 + 0.27 * math.sin(x * wave + phases[0])
                n += 0.15 * math.sin(x * wave * 2.3 + phases[1]) + 0.08 * math.sin(x * wave * 5.1 + phases[2])
                heights.append(min(hz, int(hz * (base + span * n) + 0.5)))
            if layer == 0:
                far = heights
            for x in range(cols):
                h = heights[x]
                if h <= 0:
                    continue
                left = heights[x - 1] if x else h
                right = heights[x + 1] if x < cols - 1 else h
                top = hz - h
                for y in range(top, hz):
                    self.baseBg[y][x] = HILL[layer]
                    self.baseCh[y][x] = " "
                    self.baseMask[y][x] = 1
                if h > left or h > right:
                    self.baseCh[top][x] = "/" if h > left else "\\"
                    self.baseFg[top][x] = HILL_LINE[layer]
                elif top > 0:
                    self.baseCh[top - 1][x] = "_"
                    self.baseFg[top - 1][x] = HILL_LINE[layer]
                    self.baseMask[top - 1][x] = 1
        return far

    def far_height(self, heights, where):
        if not heights:
            return 0
        return heights[min(len(heights) - 1, int(len(heights) * where) + 4)]

    def paint_art(self, art, left, baseRow, fg, level, minCols, minHorizon):
        cols, rows = self.cols, self.rows
        if cols < minCols or self.horizon < minHorizon:
            return
        for dy, line in enumerate(art):
            y = baseRow - len(art) + 1 + dy
            if not 0 <= y < rows:
                continue
            for dx, ch in enumerate(line):
                x = left + dx
                if ch != " " and 0 <= x < cols:
                    self.baseCh[y][x] = ch
                    self.baseFg[y][x] = fg
                    self.baseMask[y][x] = level

    def paint_stream(self, rng):
        cols, rows, hz, ground = self.cols, self.rows, self.horizon, self.groundRows
        phase = rng.uniform(0, TAU)
        self.spans = []
        self.streamCx = []
        self.streamHw = []
        for i in range(ground):
            y = hz + i
            d = (i + 0.5) / ground
            cx = cols * (0.60 + 0.05 * math.sin(d * 5.0 + phase)) - d * cols * 0.04
            hw = 0.8 + d * d * cols * 0.10 + d * 2.0
            x0 = max(0, int(cx - hw))
            x1 = min(cols - 1, int(cx + hw))
            self.streamCx.append(cx)
            self.streamHw.append(hw)
            if x0 > x1:
                self.spans.append(None)
                continue
            self.spans.append((x0, x1))
            band = WATER[min(2, int(d * 3))]
            for x in range(x0, x1 + 1):
                self.baseMask[y][x] = 3
                self.baseBg[y][x] = band
                self.baseCh[y][x] = " "

    def paint_bridge(self):
        cols, rows, hz, ground = self.cols, self.rows, self.horizon, self.groundRows
        if ground < 5 or cols < 40:
            return
        base = hz + max(2, int(ground * 0.30 + 0.5))
        i = base - hz
        centre = int(self.streamCx[i])
        half = int(self.streamHw[i]) + 3 + cols // 50
        arch = max(1, min(3, ground // 5))
        pier = int(half * 0.6)
        for dx in range(-half, half + 1):
            x = centre + dx
            if not 0 <= x < cols:
                continue
            u = dx / half
            y = base - int(arch * (1.0 - u * u) + 0.5)
            if 0 <= y < rows:
                self.baseCh[y][x] = "="
                self.baseFg[y][x] = BRIDGE_DARK
                self.baseBg[y][x] = BRIDGE
                self.baseMask[y][x] = 4
            post = dx % 3 == 0 or abs(dx) == half
            if 0 <= y - 1 < rows:
                self.baseCh[y - 1][x] = "|" if post else "-"
                self.baseFg[y - 1][x] = BRIDGE_RAIL
                self.baseMask[y - 1][x] = 4
            if abs(dx) == half and 0 <= y - 2 < rows:
                self.baseCh[y - 2][x] = "i"
                self.baseFg[y - 2][x] = BRIDGE_RAIL
                self.baseMask[y - 2][x] = 4
            if abs(dx) == pier:
                for below in range(y + 1, min(rows, base + 1)):
                    self.baseCh[below][x] = "|"
                    self.baseFg[below][x] = BRIDGE_DARK
                    self.baseMask[below][x] = 4

    def place_stone_lantern(self):
        cols, rows, hz, ground = self.cols, self.rows, self.horizon, self.groundRows
        self.lamps = []
        self.glowCells = []
        if cols < 30 or rows < 12 or ground < 4:
            return
        base = hz + int(ground * 0.62)
        left = int(cols * 0.36)
        for _ in range(12):
            if all(self.baseMask[base][x] == 2 for x in range(max(0, left - 1), min(cols, left + 6))):
                break
            left -= 2
        if left < 0:
            return
        self.paint_art(LANTERN_ART, left, base, STONE, 4, 30, 1)
        self.lamps.append(("stone", left, base, 0.35))
        for y in range(base - 2, min(rows, base + 3)):
            for x in range(max(0, left - 6), min(cols, left + 11)):
                if self.baseMask[y][x] == 2 and ((x - left - 2) / 8.0) ** 2 + ((y - base) / 2.6) ** 2 < 1.0:
                    self.glowCells.append((x, y))

    def place_eave(self):
        """A teahouse eave in the top corner, with a wind chime and paper lanterns under it."""
        cols, rows = self.cols, self.rows
        self.overlay = []
        self.chime = None
        if cols < 60 or rows < 16:
            return
        width = min(cols // 4, 36)
        height = max(2, min(4, rows // 9))
        left = cols - width
        for i in range(height):
            for x in range(cols - int(width * (i + 1) / height), cols):
                if i == height - 1:
                    ch = "="
                else:
                    ch = "|" if (x + i * 2) % 5 == 0 else "_"
                self.overlay.append((x, i, ch, ROOF_FG, ROOF))
        self.overlay.append((left - 1, height - 1, "\\", ROOF_FG, None))
        self.overlay.append((left - 2, height - 2, "_", ROOF_FG, None))
        self.chime = (left + 3, height)
        x = left + 10
        for threshold in (0.5, 0.65, 0.8):
            if x >= cols - 2:
                break
            self.lamps.append(("paper", x, height, threshold))
            x += 7

    def place_cat(self):
        cols, rows, hz, ground = self.cols, self.rows, self.horizon, self.groundRows
        self.cat = None
        if cols < 50 or ground < 5:
            return
        row = min(rows - 2, hz + int(ground * 0.72))
        left = int(cols * 0.78)
        for _ in range(12):
            if left + 10 > cols:
                return
            if all(self.baseMask[y][x] == 2 for y in (row - 1, row) for x in range(left - 1, left + 9)):
                self.cat = (left, row)
                return
            left += 2

    def seed_life(self):
        """Start with petals already on the ground, on the water and in the air."""
        rng = self.rng
        cols, rows, hz, ground = self.cols, self.rows, self.horizon, self.groundRows
        for _ in range(self.maxSettled // 2 if ground else 0):
            x = int(rng.gauss(self.treeX, cols * 0.16))
            y = rng.randrange(hz, rows)
            self.settle(x, y)
        for _ in range(cols // 12 if ground else 0):
            i = rng.randrange(ground)
            span = self.spans[i]
            if span is not None:
                self.floaters.append(
                    [rng.uniform(span[0], span[1] + 1), hz + i + rng.random(), rng.uniform(0, TAU), 0.0, rng.choice(FLOAT_CHARS)]
                )
        if self.sites:
            for _ in range(self.maxPetals // 8):
                x, y = rng.choice(self.sites)
                self.spawn_petal(x + 0.5, y + 0.5)
                petal = self.petals[-1]
                petal[1] += rng.random() * (petal[7] - petal[1])
                petal[0] += rng.uniform(0.0, 6.0)
        if not self.butterflies and cols >= 40 and rows >= 12:
            for _ in range(2):
                self.add_butterfly(rng.uniform(0.1, 0.9) * cols, rng.uniform(hz - 3, rows - 2))
        self.fireflies = []
        if cols >= 20 and rows >= 8:
            for _ in range(cols // 14):
                self.fireflies.append([rng.uniform(0, cols), rng.uniform(hz - 2, rows - 1), rng.uniform(0, TAU)])

    # ---- front layer: the base plus the blossom that is still on the tree ----

    def build_front(self):
        self.frontDirty = False
        self.palKey = None
        chars = self.frontCh = [row[:] for row in self.baseCh]
        fgs = self.frontFgIndex = [row[:] for row in self.baseFg]
        bgs = self.frontBgIndex = [row[:] for row in self.baseBg]
        mask = self.mask = [bytearray(row) for row in self.baseMask]
        bloom = self.bloom
        edge = BLOSSOM[1]
        sites = self.sites = []
        for x, y, hold, band, ch in self.canopy:
            if hold > bloom:
                continue
            if band < 0:
                if mask[y][x] < 4:
                    chars[y][x] = ch
                    fgs[y][x] = edge
                continue
            chars[y][x] = ch
            fgs[y][x] = BLOSSOM_FG[band]
            bgs[y][x] = BLOSSOM[band]
            mask[y][x] = 5
            sites.append((x, y))
        for x, y, ch, fg, bg in self.overlay:
            if 0 <= x < self.cols and 0 <= y < self.rows:
                chars[y][x] = ch
                fgs[y][x] = fg
                if bg is not None:
                    bgs[y][x] = bg
                mask[y][x] = 4

    def remap(self):
        get = self.pal.__getitem__
        self.frontFg = [list(map(get, row)) for row in self.frontFgIndex]
        self.frontBg = [list(map(get, row)) for row in self.frontBgIndex]

    def build_glints(self, tick):
        self.glintTick = tick
        t = tick / GLINT_HZ
        hz = self.horizon
        sin = math.sin
        out = self.glints = []
        for i, span in enumerate(self.spans):
            if span is None:
                continue
            stretch = 0.9 / (1.0 + i * 0.15)
            rowShift = i * 1.7 - t * 1.3
            slow = i * 0.9 + t * 0.7
            for x in range(span[0], span[1] + 1):
                v = sin(x * stretch + rowShift) + sin(x * 0.23 + slow)
                if v > 1.5:
                    out.append((x, hz + i, "~"))
                elif v > 1.25:
                    out.append((x, hz + i, "-"))

    # ---- actions ------------------------------------------------------

    def spawn_petal(self, x, y, vx=0.0, vy=0.0):
        if len(self.petals) >= self.maxPetals:
            return
        rng = self.rng
        land = self.horizon + rng.random() * (self.groundRows + 1.5)
        self.petals.append(
            [x, y, vx, vy, rng.uniform(0, TAU), rng.uniform(1.5, 2.8), rng.uniform(0.55, 1.0), max(land, y + 1.0), rng.randrange(5)]
        )

    def settle(self, x, y):
        if not (0 <= x < self.cols and 0 <= y < self.rows) or self.baseMask[y][x] != 2:
            return
        if (x, y) in self.settledAt:
            return
        rng = self.rng
        if len(self.settled) >= self.maxSettled:
            self.lift_settled(rng.randrange(len(self.settled)))
        self.settled.append((x, y, rng.choice(GROUND_CHARS)))
        self.settledAt.add((x, y))

    def lift_settled(self, index):
        """Remove a petal from the ground and return it."""
        settled = self.settled
        settled[index], settled[-1] = settled[-1], settled[index]
        petal = settled.pop()
        self.settledAt.discard((petal[0], petal[1]))
        return petal

    def shake(self, col, row):
        """Shake the branches around a cell so they drop a burst of petals."""
        rng = self.rng
        near = [site for site in self.sites if abs(site[0] - col) <= 9 and abs(site[1] - row) <= 3]
        if not near:
            return
        for _ in range(min(45, 12 + len(near) // 2)):
            x, y = rng.choice(near)
            self.spawn_petal(x + 0.5, y + 0.5, rng.uniform(-4.0, 4.0), rng.uniform(-1.5, 1.0))
        self.bloom = max(0.1, self.bloom - 0.015)

    def ripple(self, x, y, size=1.0):
        self.ripples.append([x, y, 0.0, 1.6 + size, size])
        if len(self.ripples) > MAX_RIPPLES:
            self.ripples.pop(0)

    def whirl(self, x, y, strength):
        """Start a small whirlwind that spins nearby petals and lifts them off the ground."""
        self.whirls.append([x, y, strength, 4.0])
        if len(self.whirls) > MAX_WHIRLS:
            self.whirls.pop(0)
        rng = self.rng
        for i in range(len(self.settled) - 1, -1, -1):
            px, py, _ = self.settled[i]
            if abs(px - x) <= 9 and abs(py - y) <= 4 and rng.random() < 0.8:
                self.lift_settled(i)
                self.spawn_petal(px + 0.5, py + 0.4, rng.uniform(-2.0, 2.0), -rng.uniform(1.0, 3.5))

    def blow(self):
        """A gust: petals stream off the tree, the chime rings and a whirl forms."""
        rng = self.rng
        self.gust += (5.0 + 2.0 * self.level) * rng.uniform(0.8, 1.2)
        self.gust = min(self.gust, 22.0)
        self.swingSpeed += 4.0
        self.bloom = max(0.1, self.bloom - 0.02)
        if self.sites:
            for _ in range(12 + 5 * self.level):
                x, y = rng.choice(self.sites)
                self.spawn_petal(x + 0.5, y + 0.5, rng.uniform(2.0, 8.0), rng.uniform(-1.5, 0.5))
            x, y = rng.choice(self.sites)
            self.whirl(x + rng.uniform(4.0, 16.0), y + rng.uniform(1.0, 6.0), rng.choice((-1.0, 1.0)))

    def next_time(self):
        """Move on to the next of day, sunset and evening."""
        now = self.phase if self.skip is None else self.skip
        for stop in TIME_STOPS:
            if stop > now + 0.02:
                self.skip = stop
                return
        self.skip = TIME_STOPS[0]

    def add_butterfly(self, x, y):
        rng = self.rng
        self.butterflies.append([x, y, x, y, rng.uniform(0, TAU), rng.choice(WINGS), 0.0])
        if len(self.butterflies) > MAX_BUTTERFLIES:
            self.butterflies.pop(0)

    def add_bird(self, x, y, direction):
        rng = self.rng
        if len(self.birds) < MAX_BIRDS:
            self.birds.append([x, y, direction * rng.uniform(6.0, 9.0), -rng.uniform(0.1, 0.5), rng.uniform(0, TAU)])

    def send_flock(self):
        rng = self.rng
        if self.cols < 20 or self.horizon < 5:
            return
        direction = rng.choice((-1, 1))
        x = -2.0 if direction > 0 else self.cols + 2.0
        y = rng.uniform(2.0, max(3.0, self.horizon * 0.5))
        for i in range(rng.randrange(3, 7)):
            self.add_bird(x - direction * i * 2.5, y + ((i + 1) // 2) * (0.6 if i % 2 else -0.6), direction)

    def lamp_at(self, col, row):
        for i, (kind, x, y, _) in enumerate(self.lamps):
            if kind == "stone":
                if x <= col <= x + 4 and y - 3 <= row <= y:
                    return i
            elif abs(col - x) <= 2 and y <= row <= y + 2:
                return i
        return None

    # ---- simulation ---------------------------------------------------

    def step(self, dt):
        rng = self.rng
        cols, rows, hz, ground = self.cols, self.rows, self.horizon, self.groundRows
        if cols < 1 or rows < 1:
            return
        self.clock += dt
        clock = self.clock
        level = self.level
        sin = math.sin

        if self.skip is not None:
            left = (self.skip - self.phase) % 1.0
            if left <= dt * SKIP_SPEED:
                self.phase = self.skip
                self.skip = None
            else:
                self.phase = (self.phase + dt * SKIP_SPEED) % 1.0
        else:
            self.phase = (self.phase + dt / CYCLE_SECONDS) % 1.0
        a, b, t = sky_state(self.phase)
        self.dark = (1.0 - t if a == 2 else 0.0) + (t if b == 2 else 0.0)

        self.gust *= math.exp(-0.55 * dt)
        self.nextGust -= dt
        if self.nextGust <= 0:
            self.nextGust = rng.uniform(7.0, 16.0) / (1.0 + 0.25 * level)
            if level > 0:
                self.gust += (1.5 + 1.6 * level) * rng.uniform(0.6, 1.2)
                self.swingSpeed += 0.5 * level
                if level >= 2 and self.sites and rng.random() < 0.6:
                    x, y = rng.choice(self.sites)
                    self.whirl(x + rng.uniform(4.0, 20.0), y + rng.uniform(2.0, 8.0), rng.choice((-1.0, 1.0)) * 0.8)
        wind = self.wind = LEVEL_WIND[level] * (0.78 + 0.22 * sin(clock * 0.31)) + self.gust
        speed = abs(wind)

        goal = LEVEL_BLOOM[level]
        if self.bloom < goal:
            self.bloom = min(goal, self.bloom + 0.03 * dt)
        elif self.bloom > goal:
            self.bloom = max(goal, self.bloom - 0.02 * dt)
        bloomStep = int(self.bloom * BLOOM_STEPS + 0.5)
        if bloomStep != self.bloomStep:
            self.bloomStep = bloomStep
            self.frontDirty = True

        push = wind * 1.2 + wind * 0.6 * sin(clock * 3.1)
        self.swingSpeed += (push - 9.0 * self.swing - 1.2 * self.swingSpeed) * dt
        self.swing = max(-2.5, min(2.5, self.swing + self.swingSpeed * dt))
        self.ting = max(0.0, self.ting - dt)
        if abs(self.swingSpeed) > 3.0 and abs(self.swing) > 0.8 and self.ting <= 0:
            self.ting = 0.3
        self.catAwake = max(0.0, self.catAwake - dt)

        sites = self.sites
        if sites:
            self.spawnDebt += (LEVEL_RATE[level] + abs(self.gust) * 1.5) * len(sites) / 400.0 * self.bloom * dt
            while self.spawnDebt >= 1.0:
                self.spawnDebt -= 1.0
                x, y = rng.choice(sites)
                self.spawn_petal(x + rng.random(), y + rng.random())
        if rng.random() < speed * 0.12 * rows / 30.0 * dt:
            self.spawn_petal(-1.0, rng.uniform(0.0, rows * 0.8), wind, 0.0)

        for whirl in self.whirls:
            whirl[0] += wind * 0.3 * dt
            whirl[3] -= dt
        self.whirls = [whirl for whirl in self.whirls if whirl[3] > 0]
        whirls = [(w[0], w[1], w[2] * min(1.0, w[3] / 2.0)) for w in self.whirls]

        lift = min(3.0, speed * 0.25)
        ease = min(1.0, 2.5 * dt)
        mask = self.mask
        keep = []
        for petal in self.petals:
            x, y, vx, vy, phase = petal[0], petal[1], petal[2], petal[3], petal[4]
            goalX = wind * petal[6] + 1.6 * sin(clock * 2.1 + phase)
            goalY = petal[5] - lift * sin(x * 0.09 + clock * 0.8 + phase)
            for wx, wy, power in whirls:
                dx = x - wx
                dy = (y - wy) * 2.0
                d2 = dx * dx + dy * dy
                if d2 < WHIRL_RANGE:
                    k = power * (1.0 - d2 / WHIRL_RANGE)
                    pull = abs(k)
                    goalX += -dy * k * 1.3 - dx * 0.4 * pull
                    goalY += dx * k * 0.65 - dy * 0.2 * pull - 2.2 * pull
            vx += (goalX - vx) * ease
            vy += (goalY - vy) * ease
            x += vx * dt
            y += vy * dt
            if y >= petal[7]:
                if 0.0 <= x < cols and y < rows:
                    col, row = int(x), int(y)
                    spot = mask[row][col]
                    if spot == 2:
                        self.settle(col, row)
                    elif spot == 3 and len(self.floaters) < self.maxFloaters:
                        self.floaters.append([x, float(row) + 0.5, phase, 0.0, FLOAT_CHARS[petal[8] % 3]])
                        if rng.random() < 0.25:
                            self.ripple(x, row, 0.35)
                continue
            if x < -3.0 or x > cols + 3.0 or y < -6.0:
                continue
            petal[0], petal[1], petal[2], petal[3] = x, y, vx, vy
            keep.append(petal)
        self.petals = keep

        if speed > STRIP_WIND and self.settled:
            count = (speed - STRIP_WIND) * 0.05 * len(self.settled) * dt
            count = int(count) + (1 if rng.random() < count - int(count) else 0)
            for _ in range(min(count, len(self.settled))):
                x, y, _ = self.lift_settled(rng.randrange(len(self.settled)))
                self.spawn_petal(x + 0.5, y + 0.3, wind * 0.5, -rng.uniform(0.8, 2.6))

        if ground:
            spans, centres = self.spans, self.streamCx
            keep = []
            for floater in self.floaters:
                y = floater[1]
                before = min(ground - 1, max(0, int(y) - hz))
                y += 0.5 * (1.08 - (y - hz) / ground) * dt
                after = int(y) - hz
                floater[3] += dt
                if after >= ground or floater[3] > FLOAT_LIFE or spans[after] is None:
                    continue
                x0, x1 = spans[after]
                x = floater[0] + centres[after] - centres[before]
                x += (wind * 0.04 + 0.25 * sin(clock * 0.6 + floater[2])) * dt
                floater[0] = min(x1 + 0.9, max(x0 + 0.1, x))
                floater[1] = y
                keep.append(floater)
            self.floaters = keep

            self.nextRipple -= dt
            if self.nextRipple <= 0:
                self.nextRipple = rng.uniform(4.0, 10.0)
                i = rng.randrange(ground)
                if spans[i] is not None and spans[i][1] - spans[i][0] >= 4:
                    self.ripple(rng.uniform(spans[i][0] + 1, spans[i][1]), hz + i, 0.6)
        for ripple in self.ripples:
            ripple[2] += dt
        self.ripples = [ripple for ripple in self.ripples if ripple[2] < ripple[3]]

        self.nextFlock -= dt
        if self.nextFlock <= 0:
            self.nextFlock = rng.uniform(25.0, 60.0)
            if self.dark < 0.8:
                self.send_flock()
        for bird in self.birds:
            bird[0] += (bird[2] + wind * 0.15) * dt
            bird[1] += bird[3] * dt
        self.birds = [bird for bird in self.birds if -8.0 < bird[0] < cols + 8.0 and bird[1] > -2.0]

        low = max(0.0, hz - 5.0)
        for fly in self.butterflies:
            fly[6] -= dt
            if fly[6] <= 0:
                fly[6] = rng.uniform(1.5, 4.5)
                fly[2] = min(cols - 2.0, max(1.0, fly[0] + rng.uniform(-18.0, 18.0)))
                fly[3] = rng.uniform(low, max(low + 1.0, rows - 2.0))
            dx = fly[2] - fly[0]
            dy = (fly[3] - fly[1]) * 2.0
            d = math.hypot(dx, dy) or 1.0
            pace = min(4.5, d)
            fly[0] += (dx / d * pace + wind * 0.3 + 1.5 * sin(clock * 5.0 + fly[4])) * dt
            fly[1] += (dy / d * pace * 0.5 + 0.9 * sin(clock * 7.0 + fly[4] * 2.0)) * dt
            if fly[0] > cols + 3.0:
                fly[0] = -2.0
                fly[6] = 0.0
            elif fly[0] < -3.0:
                fly[0] = cols + 2.0
                fly[6] = 0.0
            fly[1] = min(rows - 1.0, max(0.0, fly[1]))

        for glow in self.fireflies:
            glow[0] = (glow[0] + (0.9 * sin(clock * 0.37 + glow[2]) + wind * 0.05) * dt) % cols
            glow[1] += 0.35 * sin(clock * 0.53 + glow[2] * 2.0) * dt
            glow[1] = min(rows - 1.0, max(low, glow[1]))

    # ---- drawing ------------------------------------------------------

    def features(self):
        return [(self, "draw_lamps"), (self, "draw_cat"), (self, "draw_sky_lights")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows, hz = self.cols, self.rows, self.horizon
        if self.frontDirty:
            self.build_front()
        a, b, t = sky_state(self.phase)
        key = (a, b, int(t * BLEND_STEPS))
        if key != self.palKey:
            self.palKey = key
            self.pal = palette_at(a, b, key[2] / BLEND_STEPS)
            self.remap()
        pal = self.pal
        chars = [row[:] for row in self.frontCh]
        fgs = [row[:] for row in self.frontFg]
        bgs = [row[:] for row in self.frontBg]
        mask = self.mask
        clock = self.clock
        dark = self.dark
        sin = math.sin

        if dark > 0.5:
            for x, y, ch, phase, rate in self.stars:
                if mask[y][x]:
                    continue
                blink = int(clock * rate + phase) % 9
                if blink == 0:
                    continue
                dim = blink == 1 or dark < 0.8
                chars[y][x] = "." if dim else ch
                fgs[y][x] = STAR_DIM if dim else STAR
        self.draw_sky_lights(chars, fgs, bgs)

        fg = pal[BIRD]
        for bx, by, _, _, phase in self.birds:
            x, y = int(bx), int(by)
            if bx >= 0 and by >= 0 and x < cols and y < rows and mask[y][x] < 2:
                chars[y][x] = "v" if sin(clock * 9.0 + phase) > 0 else "^"
                fgs[y][x] = fg

        tick = int(clock * GLINT_HZ)
        if tick != self.glintTick:
            self.build_glints(tick)
        fg = pal[WATER_GLINT]
        for x, y, ch in self.glints:
            if mask[y][x] == 3:
                chars[y][x] = ch
                fgs[y][x] = fg
        for rx, ry, age, life, size in self.ripples:
            radius = 0.8 + age * 3.2 * size
            fade = age / life
            steps = max(8, int(radius * 5.0))
            for i in range(steps):
                ang = TAU * i / steps
                ca, sa = math.cos(ang), sin(ang)
                x = math.floor(rx + radius * ca)
                y = math.floor(ry + 0.5 + radius * 0.4 * sa)
                if not (0 <= x < cols and 0 <= y < rows) or mask[y][x] != 3:
                    continue
                if abs(sa) > 0.8:
                    ch = "-"
                else:
                    ch = ")" if ca > 0 else "("
                chars[y][x] = "." if fade > 0.7 else ch
                fgs[y][x] = RIPPLE if fade < 0.5 else fg
        fg = pal[PETAL_GROUND]
        for fx, fy, _, _, ch in self.floaters:
            x, y = int(fx), int(fy)
            if 0 <= x < cols and 0 <= y < rows and mask[y][x] == 3:
                chars[y][x] = ch
                fgs[y][x] = fg
        for x, y, ch in self.settled:
            if mask[y][x] == 2:
                chars[y][x] = ch
                fgs[y][x] = fg

        self.draw_lamps(chars, fgs, bgs)
        self.draw_cat(chars, fgs)

        if dark > 0.45:
            for gx, gy, phase in self.fireflies:
                beat = sin(clock * 1.3 + phase * 3.0)
                x, y = int(gx), int(gy)
                if beat > 0.1 and 0 <= x < cols and 0 <= y < rows and mask[y][x] < 4:
                    chars[y][x] = "*" if beat > 0.6 else "."
                    fgs[y][x] = FIREFLY if beat > 0.6 else FIREFLY_DIM
        if dark < 0.85:
            for fly in self.butterflies:
                x, y = int(fly[0]), int(fly[1])
                if fly[0] < 0 or not 0 <= y < rows:
                    continue
                frame = WING_FRAMES[int(clock * 7.0 + fly[4]) % 3]
                for i in range(2):
                    if x + i < cols:
                        chars[y][x + i] = frame[i]
                        fgs[y][x + i] = fly[5]

        colours = [pal[index] for index in PETAL]
        for petal in self.petals:
            px, py = petal[0], petal[1]
            if px < 0 or py < 0:
                continue
            x, y = int(px), int(py)
            if x < cols and y < rows:
                kind = petal[8]
                chars[y][x] = PETAL_CHARS[kind]
                fgs[y][x] = colours[kind % 3]
        return chars, fgs, bgs

    def draw_sky_lights(self, chars, fgs, bgs):
        cols, hz = self.cols, self.horizon
        if cols < 20 or hz < 6:
            return
        phase = self.phase
        high = hz * 0.22
        if phase < 0.40:
            sunY = high
        elif phase < 0.62:
            sunY = high + (hz + 3.0 - high) * (phase - 0.40) / 0.22
        elif phase >= 0.93:
            sunY = hz + 3.0 - (hz + 3.0 - high) * (phase - 0.93) / 0.07
        else:
            sunY = None
        if sunY is not None:
            self.draw_disc(chars, bgs, int(cols * 0.64), int(sunY), self.pal[SUN])
        if 0.62 <= phase < 0.97:
            top = hz * 0.16
            if phase < 0.72:
                moonY = hz + 2.0 - (hz + 2.0 - top) * (phase - 0.62) / 0.10
            elif phase < 0.90:
                moonY = top
            else:
                moonY = top + (hz + 2.0 - top) * (phase - 0.90) / 0.07
            centre = int(cols * 0.5)
            row = int(moonY)
            self.draw_disc(chars, bgs, centre, row, MOON)
            if 0 <= row < hz and 0 <= centre + 1 < cols and self.mask[row][centre + 1] == 0:
                chars[row][centre + 1] = "o"
                fgs[row][centre + 1] = MOON_MARK

    def draw_disc(self, chars, bgs, cx, cy, colour):
        cols, hz = self.cols, self.horizon
        size = max(1, self.rows // 22)
        reach = (size + 0.4) ** 2
        mask = self.mask
        for dy in range(-size, size + 1):
            y = cy + dy
            if not 0 <= y < hz:
                continue
            half = int(2.0 * math.sqrt(reach - dy * dy))
            for x in range(max(0, cx - half), min(cols - 1, cx + half) + 1):
                if mask[y][x] == 0:
                    bgs[y][x] = colour
                    chars[y][x] = " "

    def draw_lamps(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        pal = self.pal
        clock = self.clock
        dark = self.dark
        swing = self.swing
        lean = int(max(-1.0, min(1.0, swing * 0.5)) + (0.5 if swing > 0 else -0.5))
        for i, (kind, x, y, threshold) in enumerate(self.lamps):
            lit = (dark > threshold) != self.flips[i]
            flame = LAMP_LIT[1 if (int(clock * 5.0) * 7919 + i * 31) % 5 < 2 else 0]
            if kind == "stone":
                if not lit:
                    continue
                strength = 0.14 + 0.24 * dark
                for gx, gy in self.glowCells:
                    bgs[gy][gx] = mix(bgs[gy][gx], GLOW, strength)
                chars[y - 1][x + 2] = "o"
                fgs[y - 1][x + 2] = LAMP_RIB
                bgs[y - 1][x + 2] = flame
                continue
            self.sprite(chars, fgs, x, y, "|", pal[STRING])
            left = x - 1 + lean
            for dy, text in ((1, "/~\\"), (2, "\\_/")):
                self.sprite(chars, fgs, left, y + dy, text, LAMP_RIB if lit else pal[PAPER])
                if lit and y + dy < rows:
                    for cx in range(max(0, left), min(cols, left + 3)):
                        bgs[y + dy][cx] = flame
        if self.chime is not None:
            x, y = self.chime
            self.sprite(chars, fgs, x, y, "|", pal[STRING])
            self.sprite(chars, fgs, x - 1, y + 1, "(_)", pal[CHIME])
            cord = "\\" if swing > 0.5 else ("/" if swing < -0.5 else "|")
            self.sprite(chars, fgs, x, y + 2, cord, pal[STRING])
            self.sprite(chars, fgs, x + int(round(swing * 0.6)), y + 3, "#", pal[PAPER])
            if self.ting > 0:
                self.sprite(chars, fgs, x + 2, y + 1, "*", TING)

    def draw_cat(self, chars, fgs):
        if self.cat is None:
            return
        x, y = self.cat
        fg = self.pal[CAT]
        clock = self.clock
        awake = self.catAwake > 0
        self.sprite(chars, fgs, x, y - 1, CAT_ART[0], fg)
        self.sprite(chars, fgs, x, y, CAT_AWAKE if awake else CAT_ART[1], fg)
        flick = int(clock * (4.0 if awake else 0.4)) % (2 if awake else 5) == 0
        self.sprite(chars, fgs, x + 7, y, "~" if flick else "_", fg)
        if not awake:
            beat = int(clock * 0.8) % 4
            if beat >= 1:
                self.sprite(chars, fgs, x + 7, y - 2, "z", fg)
            if beat >= 2:
                self.sprite(chars, fgs, x + 8, y - 3, "Z", fg)

    def sprite(self, chars, fgs, x, y, text, fg):
        if not 0 <= y < self.rows:
            return
        for i, ch in enumerate(text):
            cx = x + i
            if ch != " " and 0 <= cx < self.cols:
                chars[y][cx] = ch
                fgs[y][cx] = fg

    # ---- input --------------------------------------------------------

    def key(self, key):
        if key in ("up", "+", "="):
            self.level = min(MAX_LEVEL, self.level + 1)
        elif key in ("down", "-", "_"):
            self.level = max(0, self.level - 1)
        elif key in ("g", "w", " "):
            self.blow()
        elif key == "t":
            self.next_time()
        elif key == "b":
            self.send_flock()

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        if self.frontDirty:
            self.build_front()
        spot = self.mask[row][col]
        if button != 1:
            lamp = self.lamp_at(col, row)
            if lamp is not None:
                self.flips[lamp] = not self.flips[lamp]
            elif spot == 0 and self.dark < 0.8:
                self.add_bird(col + 0.5, row + 0.5, 1 if col < self.cols / 2 else -1)
            else:
                self.add_butterfly(col + 0.5, row + 0.5)
            return
        if self.cat is not None and self.cat[0] <= col <= self.cat[0] + 7 and self.cat[1] - 1 <= row <= self.cat[1]:
            self.catAwake = 4.0
        elif spot == 5:
            self.shake(col, row)
        elif spot == 3:
            self.ripple(col + 0.5, row, 1.0)
        else:
            near = [site for site in self.sites if abs(site[0] - col) <= 3 and abs(site[1] - row) <= 1]
            if near:
                self.shake(col, row)
            else:
                self.whirl(col + 0.5, row + 0.5, 1.0 if col < self.cols / 2 else -1.0)


SCENE = Garden
