"""Snowy mountain: a night range under an aurora, with a pine forest and a lit cabin.

Up and down change the snowfall from flurries to blizzard. Left click shakes
the snow off a pine, switches the cabin light, starts a shooting star in the
sky, or builds a snowman on open ground. Right click plants a pine. w blows a
gust of wind, a toggles the aurora, f sends a fox across and s a skier.
"""

import math
import random

from engine import Scene, mix, rgb

TAU = math.tau

SKY_BANDS = [
    rgb(6, 8, 24),
    rgb(9, 11, 32),
    rgb(14, 15, 42),
    rgb(22, 19, 52),
    rgb(33, 25, 62),
    rgb(48, 33, 70),
]
STAR_COLOURS = [rgb(230, 232, 245), rgb(170, 190, 240), rgb(240, 220, 180)]
STAR_DIM = rgb(96, 102, 138)
MOON = rgb(226, 226, 204)
MOON_MARK = rgb(160, 160, 150)

FAR_ROCK = rgb(60, 68, 106)
FAR_SNOW = rgb(134, 146, 186)
MID_ROCK = rgb(34, 40, 70)
MID_SNOW = rgb(194, 204, 232)
HILL = rgb(11, 20, 28)
HILL_TREE = rgb(28, 58, 50)
GROUND_BANDS = [rgb(112, 126, 168), rgb(88, 102, 144), rgb(70, 84, 126)]
GROUND_MARK = rgb(150, 164, 202)
PRINT = rgb(50, 60, 98)

PINE_NEAR = rgb(44, 124, 78)
PINE_FAR = rgb(30, 78, 70)
TRUNK = rgb(98, 68, 46)
SNOW = rgb(236, 242, 255)
SNOW_DIM = rgb(176, 188, 218)

ROOF = rgb(48, 34, 30)
WALL = rgb(76, 50, 34)
WALL_LINE = rgb(140, 100, 66)
BRICK = rgb(150, 84, 66)
GLASS_LIT = [rgb(255, 196, 84), rgb(244, 170, 62)]
GLASS_DARK = rgb(18, 22, 38)
GLASS_FRAME = rgb(120, 72, 28)
GLOW = rgb(230, 170, 90)

AURORA_HZ = 5.0
AURORA_BG = [rgb(22, 96, 70), rgb(16, 62, 68), rgb(30, 28, 76)]
AURORA_FG = [rgb(96, 214, 150), rgb(60, 142, 134), rgb(86, 76, 150)]
AURORA_RAYS = "|:."

FLAKE_CHARS = ".+*"
FLAKE_COLOURS = [rgb(112, 122, 156), rgb(176, 186, 214), SNOW]
FLAKE_FALL = [2.4, 3.8, 6.0]
FLAKE_WIND = [0.4, 0.7, 1.0]
FLAKE_SHARE = [0.4, 0.35, 0.25]
DENSITY = [2.5, 7.0, 14.0, 26.0, 42.0, 62.0]
MAX_LEVEL = len(DENSITY) - 1
DEPOSIT = 0.05

SMOKE_LIFE = 6.5
SMOKE_CHARS = ".oOOo~~.."
SMOKE_COLOURS = [rgb(168, 168, 178), rgb(122, 124, 142), rgb(84, 86, 112)]
FOX = rgb(232, 124, 44)
SKIER = rgb(226, 70, 70)
STREAK = rgb(255, 250, 220)
STREAK_DIM = rgb(150, 150, 170)

MAX_PINES = 90
MAX_SNOWMEN = 10
MAX_PUFFS = 400
PRINT_LIFE = 30.0

CABIN_ART = [
    "      _    ",
    "  ___|_|__ ",
    " /________\\",
    " | _  [##]|",
    " ||_|_____|",
]
# c chimney, s roof snow, r roof, w wall, g window glass
CABIN_STYLE = [
    "      c    ",
    "  ssscccss ",
    " rrrrrrrrrr",
    " wwwwwwwggw",
    " wwwwwwwwww",
]
CABIN_WIDTH = 11
CABIN_HEIGHT = 5
CHIMNEY = 6
MOON_ART = [" .-. ", "(  o)", " `-' "]
SNOWMAN_ART = ["  _  ", ' (") ', "( : )"]


def tree_widths(n):
    """Half-widths of n foliage rows, top first, stepped like a pine."""
    widths = [0]
    rest = n - 1
    tiers = []
    if rest % 3 == 1:
        tiers = [1] if rest == 1 else [2, 2]
    elif rest % 3 == 2:
        tiers = [2]
    tiers += [3] * ((rest - sum(tiers)) // 3)
    for start, size in enumerate(tiers, 1):
        widths.extend(range(start, start + size))
    return widths


def ridge_line(rng, cols, spacing, peaky):
    """Value noise in 0..1 per column; peaky alternates high and low lattice points."""
    out = [0.0] * cols
    weight = 1.0
    total = 0.0
    for octave in range(3):
        step = max(2.0, spacing / (2.3 ** octave))
        count = int(cols / step) + 3
        offset = rng.random()
        if octave == 0 and peaky:
            lattice = [rng.uniform(0.6, 1.0) if i % 2 else rng.uniform(0.0, 0.3) for i in range(count)]
        else:
            lattice = [rng.random() for _ in range(count)]
        for x in range(cols):
            p = x / step + offset
            i = int(p)
            f = p - i
            out[x] += weight * (lattice[i] * (1 - f) + lattice[i + 1] * f)
        total += weight
        weight *= 0.4
    if peaky:
        low, high = min(out), max(out)
        return [(v - low) / ((high - low) or 1.0) for v in out]
    return [v / total for v in out]


class Pine:
    def __init__(self, rng, fx, depth, planted):
        self.fx = fx
        self.depth = depth
        self.planted = planted
        self.jitter = rng.choice((-1, 0, 0, 1))
        self.snow = 0.0 if planted else rng.uniform(0.0, 0.6)
        self.limit = rng.uniform(0.75, 1.0)
        self.grow = 0.0 if planted else 1.0
        self.shake = 0.0
        self.x = 0
        self.top = 0
        self.base = 0
        self.widths = [0]
        self.hidden = False
        self.stamp = None


class Mountain(Scene):
    name = "snowy mountain"
    keys = "up/dn snow  click shake  rclick pine  w gust  a aurora"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.seed = rng.random()
        self.clock = 0.0
        self.level = 2
        self.windPhase = rng.uniform(0, TAU)
        self.gust = 0.0
        self.wind = 0.0
        self.auroraOn = True
        self.auroraGain = 1.0
        self.auroraPhase = [rng.uniform(0, TAU) for _ in range(3)]
        self.auroraTick = -1
        self.lit = True
        self.pines = []
        self.snowmen = []
        self.flakes = [[], [], []]
        self.targets = [0, 0, 0]
        self.smoke = []
        self.puffs = []
        self.prints = []
        self.streaks = []
        self.fox = None
        self.skier = None
        self.smokeTimer = 0.0
        self.slowTimer = 0.0
        self.slowDirty = False
        self.frontDirty = True
        self.nextFox = rng.uniform(20.0, 45.0)
        self.nextSkier = rng.uniform(45.0, 80.0)
        self.nextStreak = rng.uniform(8.0, 20.0)

    # ---- layout -------------------------------------------------------

    def resize(self, cols, rows):
        self.cols, self.rows = cols, rows
        rng = random.Random(self.seed)
        groundRows = 1 if rows < 2 else max(1, min(rows - 1, int(rows * 0.24 + 0.5)))
        top = self.groundTop = rows - groundRows
        self.groundRows = groundRows
        self.maxTree = max(3, min(10, top // 3 + 2))
        self.maxDrift = min(3.0, float(top // 7))

        self.backCh = [[" "] * cols for _ in range(rows)]
        self.backFg = [[0] * cols for _ in range(rows)]
        self.backBg = []
        self.backMask = [bytearray(cols) for _ in range(rows)]
        bands = len(SKY_BANDS)
        for y in range(rows):
            if y < top:
                self.backBg.append([SKY_BANDS[min(bands - 1, y * bands // top)]] * cols)
            else:
                band = (y - top) * len(GROUND_BANDS) // groundRows
                self.backBg.append([GROUND_BANDS[band]] * cols)
                maskRow = self.backMask[y]
                chRow = self.backCh[y]
                fgRow = self.backFg[y]
                for x in range(cols):
                    maskRow[x] = 2
                    if rng.random() < 0.045:
                        chRow[x] = rng.choice("._,")
                        fgRow[x] = GROUND_MARK

        self.stars = []
        if top >= 2 and cols >= 2:
            for _ in range(cols * top // 40):
                ch = rng.choice("...'+*")
                self.stars.append(
                    (
                        rng.randrange(cols),
                        rng.randrange(max(1, int(top * 0.85))),
                        ch,
                        rng.choice(STAR_COLOURS),
                        rng.uniform(0, 9.0),
                        rng.uniform(0.3, 1.2),
                    )
                )

        if cols >= 30 and top >= 10:
            moonX = int(cols * 0.8)
            moonY = max(1, int(top * 0.1))
            for dy, line in enumerate(MOON_ART):
                for dx, ch in enumerate(line):
                    x, y = moonX + dx, moonY + dy
                    if not (0 <= x < cols and 0 <= y < top):
                        continue
                    inside = dy == 1 and 0 < dx < 4
                    if ch == " " and not inside:
                        continue
                    self.backMask[y][x] = 1
                    self.backCh[y][x] = ch
                    self.backFg[y][x] = MOON_MARK if inside else MOON
                    if inside:
                        self.backBg[y][x] = MOON

        far = ridge_line(rng, cols, max(5.0, top * 0.55), True)
        mid = ridge_line(rng, cols, max(4.0, top * 0.42), True)
        wiggle = ridge_line(rng, cols, 4.0, False)
        farH = [int(top * (0.24 + 0.5 * v) + 0.5) for v in far]
        midH = [int(top * (0.12 + 0.36 * v) + 0.5) for v in mid]
        phase = rng.uniform(0, TAU)
        hillH = []
        for x in range(cols):
            v = 0.08 + 0.05 * (1 + math.sin(x * 4.0 / max(8.0, top * 1.5) + phase)) + 0.05 * wiggle[x]
            hillH.append(max(1 if top >= 3 else 0, int(top * v + 0.5)))
        self.paint_ridge(rng, farH, FAR_ROCK, FAR_SNOW, 0.42, wiggle, False)
        self.paint_ridge(rng, midH, MID_ROCK, MID_SNOW, 0.38, wiggle, False)
        self.paint_ridge(rng, hillH, HILL, HILL, None, wiggle, True)

        self.cabin = None
        cabinX = min(int(cols * 0.56), cols - CABIN_WIDTH - 1)
        cabinBase = top + min(groundRows - 1, int((groundRows - 1) * 0.3))
        if cols >= 30 and cabinBase - CABIN_HEIGHT >= 3:
            self.cabin = (cabinX, cabinBase)

        if not self.pines:
            for _ in range(max(2, min(40, cols // 6))):
                self.pines.append(Pine(self.rng, self.rng.random(), self.rng.random(), False))
        for pine in self.pines:
            self.place_pine(pine)

        if not hasattr(self, "drift") or len(self.drift) != cols:
            self.drift = [0.45 * v * min(1.0, self.maxDrift) for v in ridge_line(rng, cols, 9.0, False)]
        else:
            self.drift = [min(v, self.maxDrift) for v in self.drift]

        self.foxRow = max(top, min(rows - 2, top + int((groundRows - 1) * 0.6)))
        self.skiRow = max(top, min(rows - 2, top + (1 if groundRows > 2 else 0)))
        self.fox = None
        self.skier = None
        self.prints = []
        self.streaks = []
        self.set_targets()
        self.flakes = [[], [], []]
        for layer in range(3):
            for _ in range(self.targets[layer]):
                self.flakes[layer].append(self.new_flake(layer, True))
        self.frontDirty = True

    def paint_ridge(self, rng, heights, rock, snow, snowFrac, wiggle, forest):
        cols, top = self.cols, self.groundTop
        if not heights:
            return
        low, high = min(heights), max(heights)
        level = 2 if forest else 1
        for x in range(cols):
            h = min(heights[x], top)
            if h <= 0:
                continue
            left = heights[x - 1] if x else h
            right = heights[x + 1] if x < cols - 1 else h
            line = None
            if snowFrac is not None:
                line = low + (high - low) * snowFrac + (wiggle[x] - 0.5) * top * 0.16
            yTop = top - h
            edge = None
            if not forest:
                if h > left and h > right:
                    edge = "^"
                elif h > left:
                    edge = "/"
                elif h > right:
                    edge = "\\"
            for y in range(yTop + (1 if edge else 0), top):
                self.backMask[y][x] = level
                self.backCh[y][x] = " "
                if forest:
                    self.backBg[y][x] = rock
                    if y == yTop or rng.random() < 0.1:
                        self.backCh[y][x] = "^"
                        self.backFg[y][x] = HILL_TREE
                else:
                    self.backBg[y][x] = snow if top - 1 - y >= line else rock
            if forest:
                continue
            colour = snow if h - 1 >= line else rock
            y = yTop if edge else yTop - 1
            if y >= 0:
                self.backMask[y][x] = level
                self.backCh[y][x] = edge or "_"
                self.backFg[y][x] = colour

    def place_pine(self, pine):
        cols, rows, top = self.cols, self.rows, self.groundTop
        pine.base = min(rows - 1, top + int(pine.depth * (rows - top - 1) + 0.5))
        target = 3 + int(pine.depth * (self.maxTree - 3) + 0.5) + pine.jitter
        target = max(3, min(self.maxTree + 1, target))
        height = 2 + int((target - 2) * pine.grow)
        pine.widths = tree_widths(height - 1)
        pine.top = pine.base - (height - 1)
        pine.x = max(0, min(cols - 1, int(pine.fx * cols)))
        pine.hidden = False
        if self.cabin is not None and not pine.planted:
            cabinX, cabinBase = self.cabin
            pine.hidden = pine.base >= cabinBase and cabinX - 3 <= pine.x <= cabinX + CABIN_WIDTH + 2
        pine.stamp = None

    def set_targets(self):
        total = DENSITY[self.level] * self.cols * self.rows / 1000.0
        self.targets = [max(1, int(total * share)) for share in FLAKE_SHARE]

    def new_flake(self, layer, anywhere):
        rng = self.rng
        top, rows = self.groundTop, self.rows
        if layer == 0:
            land = top
        elif layer == 1:
            land = top + rng.random() * (rows - top) * 0.5
        else:
            land = rows
        y = rng.uniform(0, land) if anywhere else -rng.random() * 2.0
        return [rng.random() * self.cols, y, rng.uniform(0, TAU), land]

    # ---- front layer: back plus everything that changes rarely -----------

    def build_front(self):
        cols, rows, top = self.cols, self.rows, self.groundTop
        self.frontDirty = False
        self.auroraTick = -1
        chars = self.frontCh = [row[:] for row in self.backCh]
        fgs = self.frontFg = [row[:] for row in self.backFg]
        bgs = self.frontBg = [row[:] for row in self.backBg]
        mask = self.mask = [bytearray(row) for row in self.backMask]

        if self.maxDrift > 0:
            snow = GROUND_BANDS[0]
            for x in range(cols):
                d = self.drift[x]
                full = int(d)
                for k in range(full):
                    y = top - 1 - k
                    if y >= 0:
                        chars[y][x] = " "
                        bgs[y][x] = snow
                        mask[y][x] = 2
                y = top - 1 - full
                if d - full >= 0.4 and y >= 0 and mask[y][x] >= 1:
                    chars[y][x] = "_"
                    fgs[y][x] = snow

        things = [(pine.base, 0, i) for i, pine in enumerate(self.pines) if not pine.hidden]
        things += [(self.snowman_row(man), 2, i) for i, man in enumerate(self.snowmen)]
        if self.cabin is not None:
            things.append((self.cabin[1], 1, 0))
        things.sort()
        self.glass = []
        for _, kind, i in things:
            if kind == 0:
                self.draw_pine(self.pines[i], chars, fgs, mask)
            elif kind == 1:
                self.draw_cabin(chars, fgs, bgs, mask)
            else:
                self.draw_snowman(self.snowmen[i], chars, fgs, mask)

    def draw_pine(self, pine, chars, fgs, mask):
        cols, rows = self.cols, self.rows
        x = pine.x + (1 if pine.shake > 0 and int(pine.shake * 14) % 2 else 0)
        widths = pine.widths
        n = len(widths)
        green = mix(PINE_FAR, PINE_NEAR, int(pine.depth * 3) / 3.0)
        snowRows = int(pine.snow * n + 0.5)
        for i, w in enumerate(widths):
            y = pine.top + i
            if not 0 <= y < rows:
                continue
            snowy = i < snowRows
            ledge = snowy and (i == n - 1 or widths[i + 1] < w)
            for dx in range(-w, w + 1):
                cx = x + dx
                if not 0 <= cx < cols:
                    continue
                if w == 0:
                    ch = "^"
                elif dx == 0:
                    ch = "|"
                else:
                    ch = "/" if dx < 0 else "\\"
                chars[y][cx] = ch
                white = snowy and (abs(dx) == w or (ledge and dx != 0))
                fgs[y][cx] = SNOW if white else green
                mask[y][cx] = 3
        if 0 <= pine.base < rows and 0 <= x < cols:
            chars[pine.base][x] = "|"
            fgs[pine.base][x] = TRUNK
            mask[pine.base][x] = 3

    def draw_cabin(self, chars, fgs, bgs, mask):
        cols, rows = self.cols, self.rows
        cabinX, cabinBase = self.cabin
        for dy in range(CABIN_HEIGHT):
            y = cabinBase - CABIN_HEIGHT + 1 + dy
            if not 0 <= y < rows:
                continue
            for dx in range(CABIN_WIDTH):
                x = cabinX + dx
                style = CABIN_STYLE[dy][dx]
                if style == " " or not 0 <= x < cols:
                    continue
                chars[y][x] = CABIN_ART[dy][dx]
                mask[y][x] = 3
                if style == "c":
                    fgs[y][x] = BRICK
                elif style == "s":
                    fgs[y][x] = SNOW
                elif style == "r":
                    fgs[y][x] = SNOW
                    bgs[y][x] = ROOF
                elif style == "w":
                    fgs[y][x] = WALL_LINE
                    bgs[y][x] = WALL
                else:
                    fgs[y][x] = GLASS_FRAME if self.lit else WALL_LINE
                    bgs[y][x] = GLASS_DARK
                    self.glass.append((x, y))
        y = cabinBase + 1
        if self.lit and y < rows:
            for x in range(cabinX + 5, cabinX + CABIN_WIDTH):
                if 0 <= x < cols and mask[y][x] == 2:
                    bgs[y][x] = mix(bgs[y][x], GLOW, 0.3)

    def snowman_row(self, man):
        top, rows = self.groundTop, self.rows
        return min(rows - 1, top + int(man[1] * (rows - top - 1) + 0.5))

    def draw_snowman(self, man, chars, fgs, mask):
        cols, rows = self.cols, self.rows
        base = self.snowman_row(man)
        centre = max(0, min(cols - 1, int(man[0] * cols)))
        for dy, line in enumerate(SNOWMAN_ART):
            y = base - len(SNOWMAN_ART) + 1 + dy
            if not 0 <= y < rows:
                continue
            for dx, ch in enumerate(line):
                x = centre - 2 + dx
                if ch != " " and 0 <= x < cols:
                    chars[y][x] = ch
                    fgs[y][x] = SNOW_DIM if ch in '_":' else SNOW
                    mask[y][x] = 3

    def build_aurora(self, tick):
        self.auroraTick = tick
        cols, top = self.cols, self.groundTop
        gain = self.auroraGain
        n = int(top * 0.85) if gain > 0.02 and top >= 6 else 0
        chars = self.skyCh = [row[:] for row in self.frontCh[:n]]
        fgs = self.skyFg = [row[:] for row in self.frontFg[:n]]
        bgs = self.skyBg = [row[:] for row in self.frontBg[:n]]
        if not n:
            return
        t = tick / AURORA_HZ
        gain *= 0.8 + 0.2 * math.sin(t * 0.07)
        p0, p1, p2 = self.auroraPhase
        mask = self.mask
        sin = math.sin
        for x in range(cols):
            power = 0.5 + 0.3 * sin(x * 0.045 + t * 0.23 + p0) + 0.2 * sin(x * 0.11 - t * 0.37 + p1)
            power = (power + 0.15 * sin(x * 0.021 + t * 0.11)) * gain
            if power < 0.35:
                continue
            bottom = top * (0.44 + 0.1 * sin(x * 0.035 + t * 0.17 + p2) + 0.04 * sin(x * 0.19 + t * 0.5))
            length = (power - 0.35) / 0.65 * top * 0.36 + 1.0
            ray = sin(x * 2.3 + t * 0.6 + 2.0 * sin(x * 0.7 + p1)) > 0.8
            for y in range(max(0, int(bottom - length)), min(n - 1, int(bottom)) + 1):
                if mask[y][x]:
                    continue
                rel = (bottom - y) / length
                band = 0 if rel < 0.35 else (1 if rel < 0.7 else 2)
                bgs[y][x] = AURORA_BG[band]
                if ray:
                    chars[y][x] = AURORA_RAYS[band]
                    fgs[y][x] = AURORA_FG[band]

    # ---- actions ------------------------------------------------------

    def puff(self, x, y, count, spread, push=0.0):
        rng = self.rng
        for _ in range(count):
            if len(self.puffs) >= MAX_PUFFS:
                return
            self.puffs.append(
                [
                    x + rng.uniform(-spread, spread),
                    y + rng.uniform(-0.5, 0.5),
                    push + rng.uniform(-2.5, 2.5),
                    rng.uniform(-1.0, 1.5),
                    rng.uniform(0.7, 1.8),
                ]
            )

    def shake_pine(self, pine, wobble=True):
        n = len(pine.widths)
        count = 3 + int(pine.snow * n * 4)
        for i, w in enumerate(pine.widths):
            self.puff(pine.x, pine.top + i, max(1, count // n), w + 0.5)
        pine.snow = 0.0
        pine.limit = self.rng.uniform(0.75, 1.0)
        if wobble:
            pine.shake = 0.5
        self.frontDirty = True

    def blow(self):
        """A gust of wind: bends the snowfall and smoke and strips loose snow."""
        rng = self.rng
        sign = 1.0 if self.wind > 0.3 else (-1.0 if self.wind < -0.3 else rng.choice((-1.0, 1.0)))
        self.gust = sign * (12.0 + 2.0 * self.level)
        for pine in self.pines:
            if pine.snow > 0.15 and not pine.hidden:
                self.puff(pine.x, pine.top + 1, 2, 1.5, self.gust * 0.5)
            pine.snow *= 0.55
        self.drift = [d * 0.75 for d in self.drift]
        for _ in range(self.cols // 5):
            self.puff(rng.uniform(0, self.cols), self.groundTop + rng.uniform(-1, 1), 1, 0.5, self.gust * 0.6)
        self.frontDirty = True

    def shooting_star(self, x=None, y=None):
        rng = self.rng
        cols, top = self.cols, self.groundTop
        if top < 3:
            return
        if x is None:
            x = rng.uniform(0.1, 0.9) * cols
            y = rng.uniform(0, top * 0.3)
        sign = 1.0 if x < cols / 2 else -1.0
        speed = max(14.0, cols * 0.22)
        self.streaks.append([x, y, sign * speed, speed * 0.2, rng.uniform(0.8, 1.3)])
        if len(self.streaks) > 6:
            self.streaks.pop(0)

    def send_fox(self):
        if self.fox is None and self.cols >= 12:
            side = self.rng.choice((-1, 1))
            self.fox = [-4.0 if side > 0 else self.cols + 4.0, side, -99]

    def send_skier(self):
        if self.skier is None and self.cols >= 12:
            side = self.rng.choice((-1, 1))
            self.skier = [-4.0 if side > 0 else self.cols + 4.0, side, -99]

    def plant(self, col, row):
        top, rows = self.groundTop, self.rows
        depth = (row - top) / max(1, rows - top - 1)
        depth = max(0.0, min(1.0, depth))
        if len(self.pines) >= MAX_PINES:
            for i, pine in enumerate(self.pines):
                if pine.planted:
                    del self.pines[i]
                    break
            else:
                del self.pines[0]
        pine = Pine(self.rng, (col + 0.5) / max(1, self.cols), depth, True)
        self.place_pine(pine)
        self.pines.append(pine)
        self.puff(col, pine.base, 5, 1.5)
        self.frontDirty = True

    def build_snowman(self, col, row):
        top, rows = self.groundTop, self.rows
        depth = max(0.0, min(1.0, (row - top) / max(1, rows - top - 1)))
        self.snowmen.append(((col + 0.5) / max(1, self.cols), depth))
        if len(self.snowmen) > MAX_SNOWMEN:
            self.snowmen.pop(0)
        self.puff(col, row - 1, 6, 2.0)
        self.frontDirty = True

    def pine_at(self, col, row):
        best = None
        for pine in self.pines:
            if pine.hidden or not pine.top <= row <= pine.base:
                continue
            i = row - pine.top
            w = pine.widths[i] if i < len(pine.widths) else 0
            if abs(col - pine.x) <= w + 1 and (best is None or pine.base >= best.base):
                best = pine
        return best

    def deposit(self, x):
        limit = self.maxDrift
        if limit <= 0 or not 0 <= x < self.cols:
            return
        drift = self.drift
        left = x - 1 if x > 0 else x
        right = x + 1 if x < self.cols - 1 else x
        low = left if drift[left] < drift[right] else right
        if drift[x] > drift[low] + 0.6:
            x = low
        if drift[x] < limit:
            drift[x] += DEPOSIT
            self.slowDirty = True

    # ---- simulation ---------------------------------------------------

    def step(self, dt):
        rng = self.rng
        cols, rows, top = self.cols, self.rows, self.groundTop
        if cols < 1 or rows < 1:
            return
        self.clock += dt
        clock = self.clock
        level = self.level
        self.gust *= math.exp(-0.6 * dt)
        self.wind = (0.6 + 1.1 * level) * math.sin(clock * 0.045 + self.windPhase) + self.gust
        wind = self.wind

        goal = 1.0 if self.auroraOn else 0.0
        if self.auroraGain != goal:
            change = 0.35 * dt
            self.auroraGain = min(goal, self.auroraGain + change) if goal else max(0.0, self.auroraGain - change)

        sin = math.sin
        scale = 1.0 + 0.12 * level
        sway = 0.9 + 0.2 * level
        for layer in range(3):
            flakes = self.flakes[layer]
            fall = FLAKE_FALL[layer] * scale * dt
            push = wind * FLAKE_WIND[layer] * dt
            swing = sway * dt
            extra = len(flakes) - self.targets[layer]
            keep = []
            for flake in flakes:
                flake[0] = (flake[0] + push + swing * sin(clock * 1.1 + flake[2])) % cols
                flake[1] += fall
                if flake[1] >= flake[3]:
                    if layer:
                        self.deposit(int(flake[0]))
                    if extra > 0:
                        extra -= 1
                        continue
                    flake[0] = rng.random() * cols
                    flake[1] = -rng.random() * 2.0
                keep.append(flake)
            if extra < 0:
                for _ in range(min(-extra, 1 + (-extra) // 20)):
                    keep.append(self.new_flake(layer, False))
            self.flakes[layer] = keep

        rate = 0.004 * (level + 0.5) * dt
        for pine in self.pines:
            if pine.grow < 1.0:
                pine.grow = min(1.0, pine.grow + dt / 9.0)
                height = len(pine.widths)
                self.place_pine(pine)
                if len(pine.widths) != height:
                    self.frontDirty = True
            else:
                pine.snow = min(1.0, pine.snow + rate)
                if pine.snow >= pine.limit and not pine.hidden and rng.random() < dt * 0.04:
                    self.shake_pine(pine, False)
            if pine.shake > 0:
                pine.shake = max(0.0, pine.shake - dt)
                self.frontDirty = True
            stamp = int(pine.snow * len(pine.widths) + 0.5)
            if stamp != pine.stamp:
                pine.stamp = stamp
                self.slowDirty = True

        self.slowTimer -= dt
        if self.slowDirty and self.slowTimer <= 0:
            self.slowDirty = False
            self.slowTimer = 1.0
            self.frontDirty = True

        if self.cabin is not None:
            self.smokeTimer -= dt
            if self.smokeTimer <= 0:
                self.smokeTimer = 0.3
                cabinX, cabinBase = self.cabin
                self.smoke.append([cabinX + CHIMNEY + 0.5, cabinBase - CABIN_HEIGHT + 0.9, 0.0, rng.uniform(0, TAU)])
        for bit in self.smoke:
            age = bit[2]
            bit[0] += (wind * 0.45 * min(1.0, age / 1.5) + 0.5 * sin(age * 1.7 + bit[3])) * dt
            bit[1] -= max(0.4, 1.5 - 0.17 * age) * dt
            bit[2] = age + dt
        self.smoke = [bit for bit in self.smoke if bit[2] < SMOKE_LIFE]

        for bit in self.puffs:
            bit[0] += (bit[2] + wind * 0.4) * dt
            bit[1] += bit[3] * dt
            bit[2] *= 1.0 - min(1.0, 1.5 * dt)
            bit[3] += 5.0 * dt
            bit[4] -= dt
        self.puffs = [bit for bit in self.puffs if bit[4] > 0 and bit[1] < rows]

        for mark in self.prints:
            mark[3] += dt
        if self.prints and self.prints[0][3] > PRINT_LIFE:
            self.prints = [mark for mark in self.prints if mark[3] <= PRINT_LIFE]

        for streak in self.streaks:
            streak[0] += streak[2] * dt
            streak[1] += streak[3] * dt
            streak[4] -= dt
        self.streaks = [streak for streak in self.streaks if streak[4] > 0]

        self.fox = self.walk(self.fox, 10.0, dt, self.foxRow, ".", 2)
        self.skier = self.walk(self.skier, 6.0, dt, self.skiRow, "=", 1)
        self.nextFox -= dt
        if self.nextFox <= 0:
            self.nextFox = rng.uniform(40.0, 80.0)
            self.send_fox()
        self.nextSkier -= dt
        if self.nextSkier <= 0:
            self.nextSkier = rng.uniform(70.0, 120.0)
            self.send_skier()
        self.nextStreak -= dt
        if self.nextStreak <= 0:
            self.nextStreak = rng.uniform(12.0, 30.0)
            self.shooting_star()

    def walk(self, mover, speed, dt, row, track, gap):
        """Move a fox or skier along its row, leaving tracks. Returns None once it has left."""
        if mover is None:
            return None
        mover[0] += mover[1] * speed * dt
        cell = int(mover[0]) - mover[1]
        if cell != mover[2] and cell % gap == 0 and 0 <= cell < self.cols:
            mover[2] = cell
            self.prints.append([cell, row, track, 0.0])
        if mover[0] < -6 or mover[0] > self.cols + 6:
            return None
        return mover

    # ---- drawing ------------------------------------------------------

    def features(self):
        return [
            (self, "draw_cabin", "frontDirty"),
            (self, "draw_pine", "frontDirty"),
            (self, "draw_snowman", "frontDirty"),
        ]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows, top = self.cols, self.rows, self.groundTop
        if self.frontDirty:
            self.build_front()
        tick = int(self.clock * AURORA_HZ)
        if tick != self.auroraTick:
            self.build_aurora(tick)
        n = len(self.skyCh)
        chars = [row[:] for row in self.skyCh]
        chars.extend(row[:] for row in self.frontCh[n:])
        fgs = [row[:] for row in self.skyFg]
        fgs.extend(row[:] for row in self.frontFg[n:])
        bgs = [row[:] for row in self.skyBg]
        bgs.extend(row[:] for row in self.frontBg[n:])
        mask = self.mask
        clock = self.clock

        for x, y, ch, fg, phase, rate in self.stars:
            if mask[y][x]:
                continue
            blink = int(clock * rate + phase) % 9
            if blink == 0:
                continue
            chars[y][x] = "." if blink == 1 else ch
            fgs[y][x] = STAR_DIM if blink == 1 else fg

        for sx, sy, vx, vy, life in self.streaks:
            stepX = 1 if vx > 0 else -1
            slope = vy / abs(vx)
            for k in range(7):
                x = int(sx) - stepX * k
                y = int(sy - slope * k)
                if 0 <= x < cols and 0 <= y < rows and not mask[y][x]:
                    chars[y][x] = "*" if k == 0 else ("-" if k < 4 else ".")
                    fgs[y][x] = STREAK if k < 2 and life > 0.2 else STREAK_DIM

        if self.glass and self.lit:
            colour = GLASS_LIT[1 if (tick * 7919) % 5 < 2 else 0]
            for x, y in self.glass:
                bgs[y][x] = colour

        for mark in self.prints:
            x, y = mark[0], mark[1]
            if 0 <= y < rows and 0 <= x < cols and mask[y][x] == 2:
                chars[y][x] = mark[2]
                fgs[y][x] = PRINT

        self.draw_flakes(0, chars, fgs)

        for sx, sy, age, _ in self.smoke:
            x, y = int(sx), int(sy)
            if sx >= 0 and sy >= 0 and x < cols and y < rows and mask[y][x] < 3:
                part = age / SMOKE_LIFE
                chars[y][x] = SMOKE_CHARS[int(part * len(SMOKE_CHARS))]
                fgs[y][x] = SMOKE_COLOURS[int(part * 3)]

        self.draw_flakes(1, chars, fgs)

        if self.skier is not None:
            x = int(self.skier[0])
            head = 2 if self.skier[1] > 0 else 1
            self.sprite(chars, fgs, x + head, self.skiRow - 1, "o", SKIER)
            self.sprite(chars, fgs, x, self.skiRow, "_/\\_", SKIER)
        if self.fox is not None:
            x = int(self.fox[0])
            if self.fox[1] > 0:
                self.sprite(chars, fgs, x, self.foxRow, "~", SNOW)
                self.sprite(chars, fgs, x + 1, self.foxRow, "==^.", FOX)
            else:
                self.sprite(chars, fgs, x, self.foxRow, ".^==", FOX)
                self.sprite(chars, fgs, x + 4, self.foxRow, "~", SNOW)

        for px, py, _, _, life in self.puffs:
            x, y = int(px), int(py)
            if px >= 0 and py >= 0 and x < cols and y < rows:
                chars[y][x] = "*" if life > 0.6 else "."
                fgs[y][x] = SNOW if life > 0.3 else SNOW_DIM

        self.draw_flakes(2, chars, fgs)
        return chars, fgs, bgs

    def draw_flakes(self, layer, chars, fgs):
        cols, rows = self.cols, self.rows
        mask = self.mask
        ch = FLAKE_CHARS[layer]
        fg = FLAKE_COLOURS[layer]
        limit = layer + 1
        for flake in self.flakes[layer]:
            y = int(flake[1])
            if flake[1] < 0 or y >= rows:
                continue
            x = int(flake[0])
            if x < cols and mask[y][x] <= limit:
                chars[y][x] = ch
                fgs[y][x] = fg

    def sprite(self, chars, fgs, x, y, text, fg):
        if not 0 <= y < self.rows:
            return
        maskRow = self.mask[y]
        for i, ch in enumerate(text):
            cx = x + i
            if 0 <= cx < self.cols and maskRow[cx] < 3:
                chars[y][cx] = ch
                fgs[y][cx] = fg

    # ---- input --------------------------------------------------------

    def key(self, key):
        if key in ("up", "+", "="):
            self.level = min(MAX_LEVEL, self.level + 1)
            self.set_targets()
        elif key in ("down", "-", "_"):
            self.level = max(0, self.level - 1)
            self.set_targets()
        elif key in ("w", " "):
            self.blow()
        elif key == "a":
            self.auroraOn = not self.auroraOn
        elif key == "f":
            self.send_fox()
        elif key == "s":
            self.send_skier()

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        if self.frontDirty:
            self.build_front()
        if button != 1:
            self.plant(col, max(row, self.groundTop))
            return
        pine = self.pine_at(col, row)
        if pine is not None:
            self.shake_pine(pine)
            return
        if self.cabin is not None:
            cabinX, cabinBase = self.cabin
            if cabinX <= col < cabinX + CABIN_WIDTH and cabinBase - 3 <= row <= cabinBase:
                self.lit = not self.lit
                self.frontDirty = True
                return
        level = self.mask[row][col]
        if level == 0:
            self.shooting_star(col + 0.5, row + 0.5)
        elif level == 1:
            self.puff(col, row, 14, 2.0)
        else:
            self.build_snowman(col, row)


SCENE = Mountain
