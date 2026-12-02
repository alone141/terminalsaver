"""Night train: the view from a compartment window while the night country rolls by.

The window frame, a curtain, a swinging strap and a steaming cup stay put in
the foreground. Outside, an endless generated landscape scrolls with parallax:
a moon and mountains that barely move, far hills with town lights, nearer
hills with forests, villages and lakes that mirror the moon, fields, and close
telegraph poles and trees that whip past. Now and then the train crosses a
girder bridge, runs through a tunnel (the glass then mirrors the compartment),
passes a small station, or meets a train going the other way.

Up and down change the speed from a crawl to express. Left click on the glass
wipes the condensation there (or breathes a fog patch onto clear glass), on
the cup it stirs up steam, anywhere else it switches the reading lamp. Right
click (or space) blows the whistle: steam streams past and birds take off.
t, s and b send a tunnel, a station or a bridge, x sends a passing train,
r toggles rain on the glass, f fogs the whole window up, l is the lamp.
"""

import math

from engine import Scene, mix, rgb, shade

TAU = math.tau

SPEEDS = (4.0, 10.0, 22.0, 38.0, 58.0, 84.0)
SPEED_NAMES = ("crawl", "slow", "cruise", "brisk", "fast", "express")
MOUNTAIN_FACTOR = 0.03
FAR_FACTOR = 0.09
MID_FACTOR = 0.25
TREE_FACTOR = 1.5
MOON_FACTOR = 0.004
POLE_GAP = 46
JOINT_GAP = 52
TUNNEL_PERIOD = 120
COACH_PERIOD = 90
RIVER_PERIOD = 64
TRAIN_SPEED = 80.0
NOTICE_SECONDS = 2.5
MAX_STEAM = 160

NIGHT = rgb(8, 10, 24)
SKY_TOP = rgb(5, 8, 22)
SKY_LOW = rgb(30, 40, 80)
SKY_BANDS = 5
STAR = rgb(200, 204, 222)
STAR_DIM = rgb(96, 104, 140)
MOON = rgb(236, 234, 206)
MOON_FACE = rgb(190, 190, 164)
MOON_MARK = rgb(140, 140, 124)

MOUNTAIN = rgb(22, 29, 58)
MOUNTAIN_EDGE = rgb(92, 108, 156)
SNOW = rgb(176, 186, 214)
FAR_HILL = rgb(14, 20, 38)
FAR_EDGE = rgb(58, 74, 108)
FAR_LIGHT = rgb(170, 140, 80)
HILL = rgb(8, 14, 20)
HILL_EDGE = rgb(46, 70, 70)
FOREST = rgb(5, 12, 9)
FOREST_EDGE = rgb(36, 74, 48)
FOREST_MARK = rgb(20, 44, 28)
TRUNK = rgb(48, 42, 34)
GROUND = rgb(8, 13, 13)
GROUND_MARK = rgb(34, 48, 40)
HEDGE = rgb(30, 52, 36)
HOUSE = rgb(24, 24, 34)
HOUSE_EDGE = rgb(96, 98, 120)
WINDOW_FG = rgb(255, 226, 150)
WINDOW_BG = rgb(168, 122, 48)
STREET_LAMP = rgb(240, 200, 120)
WATER = rgb(14, 28, 58)
WATER_MARK = rgb(60, 86, 136)
REED = rgb(52, 72, 50)
BOAT = rgb(110, 100, 90)

FIELD_FAR = rgb(10, 17, 15)
FIELD_NEAR = rgb(13, 22, 16)
FIELD_MARK = rgb(54, 78, 56)
EMBANK = rgb(11, 16, 12)
SPILL = rgb(27, 27, 17)
GRASS = rgb(52, 78, 48)
FENCE = rgb(86, 78, 66)
BALLAST = rgb(60, 60, 66)
RAIL = rgb(98, 102, 120)

POLE = rgb(84, 78, 72)
WIRE = rgb(60, 66, 88)
TREE = rgb(3, 6, 5)
LEAF = rgb(22, 42, 26)
BARK = rgb(40, 34, 28)
BIRD = rgb(132, 138, 164)

TUNNEL = rgb(4, 4, 7)
TUNNEL_MARK = rgb(30, 30, 38)
TUNNEL_CABLE = rgb(40, 40, 50)
TUNNEL_GLOW = rgb(34, 28, 16)
TUNNEL_CORE = rgb(92, 74, 36)
TUNNEL_LAMP = rgb(255, 232, 170)
CUTTING = rgb(6, 9, 8)
CUTTING_EDGE = rgb(36, 50, 40)
PORTAL = rgb(30, 30, 38)
PORTAL_MARK = rgb(74, 74, 88)

RIVER = rgb(12, 24, 50)
RIVER_MARK = rgb(56, 80, 128)
DECK = rgb(20, 20, 26)
GIRDER = rgb(98, 100, 118)
STONE = rgb(28, 28, 34)
STONE_MARK = rgb(66, 66, 78)

PLATFORM_TOP = rgb(44, 42, 44)
PLATFORM_LIT = rgb(84, 74, 52)
PLATFORM_LINE = rgb(170, 146, 60)
PLATFORM_FACE = rgb(24, 24, 28)
PLATFORM_MARK = rgb(56, 56, 64)
BUILDING = rgb(26, 23, 28)
ROOF = rgb(40, 28, 26)
ROOF_EDGE = rgb(110, 84, 70)
SIGN_FG = rgb(236, 230, 204)
SIGN_BG = rgb(22, 44, 84)
CANOPY = rgb(96, 90, 96)
LAMP_POST = rgb(84, 86, 100)
LAMP_BULB = rgb(255, 236, 176)
LAMP_GLOW = rgb(120, 96, 46)
PERSON = rgb(150, 144, 150)

COACH = rgb(15, 18, 28)
COACH_ROOF = rgb(28, 30, 40)
COACH_LINE = rgb(70, 74, 92)
COACH_STRIPE = rgb(130, 60, 50)
COACH_WINDOW = rgb(206, 170, 92)
PASSENGER = rgb(70, 48, 22)
GANGWAY = rgb(7, 8, 12)
UNDERFRAME = rgb(8, 8, 11)
WHEEL = rgb(80, 80, 92)
HEADLIGHT = rgb(255, 246, 200)
TAILLIGHT = rgb(226, 54, 46)
BEAM_NEAR = rgb(70, 64, 44)
BEAM_FAR = rgb(34, 32, 26)

WALL = rgb(54, 34, 28)
WALL_LOW = rgb(44, 28, 24)
WALL_MARK = rgb(88, 60, 46)
RACK = rgb(150, 124, 70)
RACK_BG = rgb(38, 26, 22)
FRAME = rgb(82, 56, 38)
FRAME_EDGE = rgb(146, 108, 70)
SILL = rgb(98, 68, 44)
SILL_EDGE = rgb(160, 122, 80)
SEAT = rgb(20, 40, 34)
SEAT_EDGE = rgb(64, 100, 82)
SEAT_MARK = rgb(38, 68, 56)
VENT = rgb(96, 70, 54)
CURTAIN = rgb(104, 32, 40)
CURTAIN_FOLD = rgb(62, 16, 24)
CURTAIN_EDGE = rgb(160, 70, 76)
TIE = rgb(206, 170, 84)
CORD = rgb(170, 138, 80)
CUP = rgb(92, 104, 126)
CUP_EDGE = rgb(214, 220, 232)
TEA = rgb(190, 130, 70)
CUP_STEAM = (rgb(170, 176, 190), rgb(116, 122, 140), rgb(72, 78, 98))
READING_LAMP = rgb(255, 238, 180)
READING_GLOW = rgb(130, 100, 50)
LAMP_OFF = rgb(110, 110, 120)
NOTICE = rgb(214, 196, 150)

FOG = rgb(66, 74, 94)
RAIN = rgb(150, 178, 224)
RAIN_DIM = rgb(76, 96, 136)
STEAM = (rgb(184, 188, 200), rgb(128, 134, 152), rgb(78, 84, 104))
REFLECT_LIT = rgb(82, 66, 44)
REFLECT_DIM = rgb(32, 34, 48)
GLINT = rgb(240, 214, 150)

MID_KINDS = ("plain", "forest", "plain", "village", "lake", "forest")
MID_LENGTHS = {"plain": (30, 70), "forest": (40, 90), "village": (44, 70), "lake": (50, 90)}
MID_CAPS = {"plain": 1.0, "forest": 1.0, "village": 0.4, "lake": 0.0}
EVENT_KINDS = ("tunnel", "bridge", "station", "tunnel", "bridge")

HOUSES = (
    (" /\\ ", "/..\\", "|#.|"),
    (" ____ ", "/....\\", "|#..#|"),
    ("  __  ", " /..\\ ", "/....\\", "|#.#.|", "|..#.|"),
    (" ___ ", "|#.#|"),
)
CHURCH = ("  +    ", "  A    ", " /.\\   ", " |#|___", " |.|.#|")
STATIONS = (
    "ELMWOOD",
    "ASHBY",
    "NORTH FELL",
    "LAKESIDE",
    "MILLBROOK",
    "ST. ANNA",
    "HOLLOW ROAD",
    "KESTREL HALT",
    "WINTERTON",
    "PINE HALT",
)
# art, then for each row the span of cells that form the bright face
MOON_SMALL = ((" .-. ", "(o .)", " `-' "), {1: (1, 4)})
MOON_LARGE = (("  .--.  ", " / o  \\ ", " \\  . / ", "  `--'  "), {1: (2, 6), 2: (2, 6)})
HEAD = ("  .-.  ", " (   ) ", "  `-'  ", ".-' '-.")


def dimmed(c):
    return mix(shade(c, 0.42), NIGHT, 0.2)


def outline(height, before, after):
    """Pick the ridge character for a column from its neighbours' heights."""
    rising = height > before
    falling = height > after
    if rising and falling:
        return "^"
    if rising:
        return "/"
    if falling:
        return "\\"
    return "_"


def ridge(rng, low, high, period, hold):
    """Yield (height, previous, following) forever; neighbours differ by at most one row."""
    high = max(low, high)
    phases = [rng.uniform(0, TAU) for _ in range(3)]
    waves = [(0.55, TAU / period), (0.3, TAU / (period * 0.37)), (0.15, TAU / (period * 0.13))]

    def target(i):
        v = sum(w * math.sin(i * f + p) for (w, f), p in zip(waves, phases))
        return int(round(low + (high - low) * (0.5 + 0.5 * v)))

    i = 0
    before = height = target(0)
    while True:
        i += 1
        after = height
        if i % hold == 0:
            want = target(i)
            after = height + (want > height) - (want < height)
        yield height, before, after
        before, height = height, after


class Sheet:
    """A small sprite canvas; None in a cell lets what is behind it show."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.ch = [[None] * width for _ in range(height)]
        self.fg = [[0] * width for _ in range(height)]
        self.bg = [[None] * width for _ in range(height)]
        self.spans = []

    def put(self, x, y, ch, fg, bg=None):
        if 0 <= x < self.width and 0 <= y < self.height:
            if ch is not None:
                self.ch[y][x] = ch
                self.fg[y][x] = fg
            if bg is not None:
                self.bg[y][x] = bg

    def text(self, x, y, text, fg, bg=None):
        for i, ch in enumerate(text):
            self.put(x + i, y, ch, fg, bg)

    def fill(self, x0, y0, x1, y1, bg, ch=" ", fg=0):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.put(x, y, ch, fg, bg)

    def seal(self):
        """Record each row's used span and whether that span is fully opaque."""
        self.spans = []
        for chRow, bgRow in zip(self.ch, self.bg):
            used = [x for x in range(self.width) if chRow[x] is not None or bgRow[x] is not None]
            if not used:
                self.spans.append(None)
                continue
            lo, hi = used[0], used[-1] + 1
            solid = all(chRow[x] is not None and bgRow[x] is not None for x in range(lo, hi))
            self.spans.append((lo, hi, solid))
        return self

    def blit(self, frame, left, top, clipLo, clipHi):
        """Draw onto frame with column `left` at the sheet's x=0, inside [clipLo, clipHi)."""
        chars, fgs, bgs = frame
        rows = len(chars)
        for r, span in enumerate(self.spans):
            y = top + r
            if span is None or not 0 <= y < rows:
                continue
            lo = max(span[0], clipLo - left)
            hi = min(span[1], clipHi - left)
            if lo >= hi:
                continue
            a, b = left + lo, left + hi
            sc = self.ch[r][lo:hi]
            sf = self.fg[r][lo:hi]
            sb = self.bg[r][lo:hi]
            if span[2]:
                chars[y][a:b] = sc
                fgs[y][a:b] = sf
                bgs[y][a:b] = sb
            else:
                fgs[y][a:b] = [f if s is not None else c for s, f, c in zip(sc, sf, fgs[y][a:b])]
                chars[y][a:b] = [s if s is not None else c for s, c in zip(sc, chars[y][a:b])]
                bgs[y][a:b] = [s if s is not None else c for s, c in zip(sb, bgs[y][a:b])]


class Strip:
    """A scrolling band of landscape fed one column at a time from a generator."""

    def __init__(self, width, height, top, solidFrom, factor, source):
        self.width = width
        self.height = height
        self.top = top
        self.solidFrom = solidFrom
        self.factor = factor
        self.source = source
        self.acc = 0.0
        self.ch = [[None] * width for _ in range(height)]
        self.fg = [[0] * width for _ in range(height)]
        self.bg = [[None] * width for _ in range(height)]
        for _ in range(width):
            self.push()

    def push(self):
        chs, fgs, bgs = next(self.source)
        for r in range(self.height):
            row = self.ch[r]
            del row[0]
            row.append(chs[r])
            row = self.fg[r]
            del row[0]
            row.append(fgs[r])
            row = self.bg[r]
            del row[0]
            row.append(bgs[r])

    def advance(self, amount):
        self.acc += amount
        whole = int(self.acc)
        self.acc -= whole
        for _ in range(min(whole, self.width)):
            self.push()


class NightTrain(Scene):
    name = "night train"
    keys = "up/dn speed  click wipe  r-click whistle  t s b x r f"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.ready = False
        self.speedIndex = 2
        self.speed = SPEEDS[2]
        self.dist = 0.0
        self.clock = 0.0
        self.lampOn = True
        self.rainOn = False
        self.noticeText = ""
        self.noticeTime = 0.0
        self.clack = 0.0
        self.swayPhase = 0.0
        self.whistle = 0.0
        self.cupPuff = 0.0
        self.moonX = None
        self.dims = {}
        self.clear_actors()

    def clear_actors(self):
        self.spans = []
        self.nextSpanAt = None
        self.trees = []
        self.train = None
        self.nextTrain = self.rng.uniform(25.0, 60.0)
        self.steam = []
        self.birds = []
        self.drops = []

    def tone(self, c, lamp):
        if lamp:
            return c
        out = self.dims.get(c)
        if out is None:
            out = self.dims[c] = dimmed(c)
        return out

    # ---- building the static parts -------------------------------------

    def resize(self, cols, rows):
        if (cols, rows) == (self.cols, self.rows) and self.ready:
            return
        self.cols, self.rows = cols, rows
        self.ready = False
        self.clear_actors()
        if cols < 1 or rows < 1:
            return
        self.layout()
        self.build_interior()
        self.build_sky()
        self.build_strips()
        self.build_ground()
        self.build_tunnel()
        self.build_coach()
        self.build_fog()
        self.reflection = [self.build_reflection(False), self.build_reflection(True)]
        rng = self.rng
        if self.moonX is None:
            self.moonX = self.W * 0.66
        self.moonX = min(self.moonX, self.W + 4.0)
        self.nextTreeX = self.dist * TREE_FACTOR + self.W + rng.uniform(0.0, 120.0)
        if self.rainOn:
            self.seed_rain()
        self.ready = True

    def layout(self):
        cols, rows = self.cols, self.rows
        self.full = cols >= 28 and rows >= 12
        if self.full:
            side = max(2, min(7, cols // 16))
            top = 2 if rows >= 20 else 1
            below = max(3, min(6, rows // 6))
            self.gx0, self.gx1 = side + 1, cols - side - 1
            self.gy0, self.gy1 = top + 1, rows - below
        else:
            self.gx0, self.gx1 = 0, cols
            self.gy0, self.gy1 = 0, rows
        W = self.W = self.gx1 - self.gx0
        H = self.H = self.gy1 - self.gy0

        near = (max(1, H // 9)) if H >= 5 else 0
        if H >= 7:
            ground = max(1, int(round(H * 0.3)))
        else:
            ground = 1 if H >= 3 else 0
        ground = max(0, min(ground, H - near - 1))
        self.near = near
        self.horizon = H - near - ground
        self.midDown = (ground + 1) // 2
        self.fieldCount = ground - self.midDown
        horizon = self.horizon
        self.midUp = min(horizon - 1, max(3, H // 5)) if horizon >= 4 else 0
        self.midPeak = max(0, self.midUp - 3)
        self.farUp = min(horizon - 1, max(2, H // 5 + 2)) if horizon >= 4 else 0
        self.mountainUp = min(horizon - 1, int(H * 0.36)) if horizon >= 3 else 0
        self.riverTop = min(H - 1, horizon + self.midDown)
        self.moonY = max(0, int(H * 0.1))
        self.moonArt, self.moonFace = MOON_LARGE if H >= 30 and W >= 60 else MOON_SMALL

        self.poleTop = max(1, int(H * 0.2))
        self.poleBottom = H - near if near else H - 1
        self.poles = H >= 10 and W >= 12 and self.poleBottom - self.poleTop >= 4
        depth = max(1.0, H * 0.07)
        self.sag = []
        for i in range(POLE_GAP):
            u = i / POLE_GAP
            y = depth * 4.0 * u * (1.0 - u)
            self.sag.append((int(y), "-" if y - int(y) < 0.5 else "_"))

        self.curtainWidth = max(3, min(10, W // 12)) if self.full and W >= 30 and H >= 8 else 0
        self.strap = (W - max(5, W // 7), max(3, H // 5)) if self.full and W >= 24 and H >= 8 else None
        self.cupX = int(W * 0.6) if self.full and W >= 24 and H >= 8 else None

    def build_interior(self):
        cols, rows = self.cols, self.rows
        ch = [[" "] * cols for _ in range(rows)]
        fg = [[WALL_MARK] * cols for _ in range(rows)]
        bg = [[WALL] * cols for _ in range(rows)]
        self.lampAt = None
        self.noticeRow = None
        if self.full:
            frameRow = self.gy0 - 1
            left, right = self.gx0 - 1, self.gx1
            if frameRow >= 2:
                for x in range(cols):
                    ch[0][x] = "#" if x % 11 == 5 else "="
                    fg[0][x] = RACK
                    bg[0][x] = RACK_BG
            for x in range(left, right + 1):
                ch[frameRow][x] = "+" if x in (left, right) else "-"
                fg[frameRow][x] = FRAME_EDGE
                bg[frameRow][x] = FRAME
            for y in range(self.gy0, self.gy1):
                for x in (left, right):
                    ch[y][x] = "|"
                    fg[y][x] = FRAME_EDGE
                    bg[y][x] = FRAME
            sill = self.gy1
            for x in range(max(0, left - 1), min(cols, right + 2)):
                ch[sill][x] = "="
                fg[sill][x] = SILL_EDGE
                bg[sill][x] = SILL
            for y in range(sill + 1, rows):
                for x in range(cols):
                    bg[y][x] = WALL_LOW
            seat = max(4, cols // 6)
            for y in range(sill + 1, rows):
                for x in list(range(seat)) + list(range(cols - seat, cols)):
                    if y == sill + 1:
                        ch[y][x] = "_"
                        fg[y][x] = SEAT_EDGE
                        continue
                    bg[y][x] = SEAT
                    fg[y][x] = SEAT_MARK
                    if x in (seat - 1, cols - seat):
                        ch[y][x] = "|"
                        fg[y][x] = SEAT_EDGE
                    elif x % 4 == 1 and (y - sill) % 2 == 1:
                        ch[y][x] = "."
            ventRow = sill + 3
            if ventRow < rows - 1:
                width = min(24, cols // 4)
                first = (cols - width) // 2
                for x in range(first, first + width):
                    ch[ventRow][x] = "|" if x % 2 else " "
                    fg[ventRow][x] = VENT
            self.lampAt = (max(1, right - 6), frameRow - 1)
            self.noticeRow = min(sill + 2, rows - 2)
        self.baseCh = ch
        self.baseFg = [[[self.tone(c, 0) for c in row] for row in fg], fg]
        self.baseBg = [[[self.tone(c, 0) for c in row] for row in bg], bg]

        self.curtain = []
        width = self.curtainWidth
        H = self.H
        tie = int(H * 0.62)
        for j in range(H if width else 0):
            if j <= tie:
                w = int(round(width - (width - 3) * (j / max(1, tie)) ** 2))
            else:
                w = int(round(3 + (width * 0.6 - 3) * min(1.0, (j - tie) / max(1, H - tie - 1))))
            w = max(2, w)
            chs = []
            fgs = []
            for x in range(w):
                if j == tie:
                    chs.append(">" if x == w - 1 else "=")
                    fgs.append(TIE)
                elif x == w - 1:
                    chs.append(")")
                    fgs.append(CURTAIN_EDGE)
                else:
                    chs.append("|" if x % 3 == 1 else " ")
                    fgs.append(CURTAIN_FOLD)
            bgs = [CURTAIN] * w
            self.curtain.append(
                (chs, [[self.tone(c, 0) for c in fgs], fgs], [[self.tone(c, 0) for c in bgs], bgs])
            )

    def build_sky(self):
        rng = self.rng
        W, H, horizon = self.W, self.H, self.horizon
        bands = [mix(SKY_TOP, SKY_LOW, i / (SKY_BANDS - 1)) for i in range(SKY_BANDS)]
        self.skyCh = []
        self.skyFg = []
        bgRows = []
        for j in range(H):
            ch = [" "] * W
            fg = [STAR_DIM] * W
            if j < horizon:
                bgRows.append([bands[j * SKY_BANDS // horizon]] * W)
                chance = 0.022 * (1.0 - j / horizon)
                for x in range(W):
                    if rng.random() < chance:
                        if rng.random() < 0.25:
                            ch[x] = rng.choice("+*")
                            fg[x] = STAR
                        else:
                            ch[x] = "."
            else:
                bgRows.append([GROUND] * W)
            self.skyCh.append(ch)
            self.skyFg.append(fg)
        self.skyBg = [bgRows, [row[:] for row in bgRows]]

    def build_strips(self):
        W, horizon = self.W, self.horizon
        self.strips = []
        self.midStrip = None
        if self.mountainUp > 0:
            up = self.mountainUp
            self.strips.append(Strip(W, up, horizon - up, up, MOUNTAIN_FACTOR, self.mountain_columns(up)))
        if self.farUp > 0:
            up = self.farUp
            self.strips.append(Strip(W, up, horizon - up, up, FAR_FACTOR, self.far_columns(up)))
        if self.midUp + self.midDown > 0:
            up = self.midUp
            self.midCap = float(self.midPeak)
            self.midHeights = self.mid_heights()
            self.midStrip = Strip(W, up + self.midDown, horizon - up, up, MID_FACTOR, self.mid_columns())
            self.strips.append(self.midStrip)

    def mountain_columns(self, up):
        snowLine = up * 0.72
        for height, before, after in ridge(self.rng, up * 0.2, up - 1, 80.0, 1):
            top = up - 1 - height
            chs = [None] * up
            fgs = [0] * up
            bgs = [None] * up
            chs[top] = outline(height, before, after)
            fgs[top] = SNOW if height >= snowLine else MOUNTAIN_EDGE
            for r in range(top + 1, up):
                chs[r] = " "
                bgs[r] = MOUNTAIN
            yield chs, fgs, bgs

    def far_columns(self, up):
        rng = self.rng
        town = 0
        for height, before, after in ridge(rng, min(1, up - 1), up - 1, 60.0, 2):
            top = up - 1 - height
            chs = [None] * up
            fgs = [0] * up
            bgs = [None] * up
            chs[top] = outline(height, before, after)
            fgs[top] = FAR_EDGE
            if town > 0:
                town -= 1
            elif rng.random() < 0.012:
                town = rng.randint(5, 14)
            for r in range(top + 1, up):
                chs[r] = " "
                bgs[r] = FAR_HILL
                if town and r - top <= 3 and rng.random() < 0.22:
                    chs[r] = "."
                    fgs[r] = FAR_LIGHT
            yield chs, fgs, bgs

    def mid_heights(self):
        """The mid hills' ridge, kept under self.midCap so lakes and villages sit low."""
        cap = float(self.midPeak)
        before = height = 0
        for raw, _, _ in ridge(self.rng, 0, self.midPeak, 50.0, 2):
            cap += max(-0.5, min(0.5, self.midCap - cap))
            after = max(height - 1, min(height + 1, min(raw, int(cap))))
            yield height, before, after
            before, height = height, after

    def mid_columns(self):
        opening = ["village", "lake", "forest", "plain"]
        while True:
            kind = opening.pop(0) if opening else self.rng.choice(MID_KINDS)
            for column in self.mid_segment(kind):
                yield column

    def mid_segment(self, kind):
        rng = self.rng
        up, down = self.midUp, self.midDown
        count = up + down
        if kind == "lake" and down < 2:
            kind = "plain"
        length = rng.randint(*MID_LENGTHS[kind])
        self.midCap = MID_CAPS[kind] * self.midPeak
        sheet = Sheet(length, count)
        tops = []
        for x in range(length):
            height, before, after = next(self.midHeights)
            top = up - 1 - height
            tops.append(top)
            if up > 0:
                sheet.put(x, top, outline(height, before, after), HILL_EDGE)
                for y in range(top + 1, up):
                    sheet.put(x, y, " ", HILL_EDGE, HILL)
            for y in range(up, count):
                ch = rng.choice(",.'") if rng.random() < 0.04 else " "
                sheet.put(x, y, ch, GROUND_MARK, GROUND)
        if kind == "forest":
            self.grow_forest(sheet, tops)
        elif kind == "village":
            self.raise_village(sheet)
        elif kind == "lake":
            self.flood_lake(sheet)
        else:
            self.dress_plain(sheet, tops)
        for x in range(length):
            yield [row[x] for row in sheet.ch], [row[x] for row in sheet.fg], [row[x] for row in sheet.bg]

    def grow_forest(self, sheet, tops):
        rng = self.rng
        up = self.midUp
        if up == 0:
            return
        length = sheet.width
        for x in range(length):
            top = tops[x]
            tall = 1 + (rng.random() < 0.5) + (rng.random() < 0.2)
            if min(x, length - 1 - x) < 3:
                tall = 1
            crown = max(0, top - tall)
            for y in range(crown, up):
                if y == crown:
                    sheet.put(x, y, rng.choice("A^"), FOREST_EDGE, FOREST if y >= top else None)
                elif rng.random() < 0.3:
                    sheet.put(x, y, rng.choice("^A"), FOREST_MARK, FOREST)
                else:
                    sheet.put(x, y, " ", FOREST_MARK, FOREST)
            if self.midDown > 0 and rng.random() < 0.4:
                sheet.put(x, up, rng.choice("|'!"), TRUNK)

    def stamp_house(self, sheet, x, base, art):
        rng = self.rng
        for r, line in enumerate(art):
            y = base - (len(art) - 1) + r
            for i, ch in enumerate(line):
                if ch == " ":
                    continue
                if ch == "#":
                    if rng.random() < 0.65:
                        sheet.put(x + i, y, "#", WINDOW_FG, WINDOW_BG)
                    else:
                        sheet.put(x + i, y, " ", HOUSE_EDGE, HOUSE)
                elif ch == ".":
                    sheet.put(x + i, y, " ", HOUSE_EDGE, HOUSE)
                elif ch in "_+":
                    sheet.put(x + i, y, ch, HOUSE_EDGE)
                else:
                    sheet.put(x + i, y, ch, HOUSE_EDGE, HOUSE)

    def house_base(self):
        up, down = self.midUp, self.midDown
        if down == 0:
            return up - 1
        return up + self.rng.randrange(max(1, down - 1))

    def raise_village(self, sheet):
        rng = self.rng
        up, down = self.midUp, self.midDown
        length = sheet.width
        church = False
        x = rng.randint(1, 4)
        while x < length - 8:
            art = rng.choice(HOUSES)
            if not church and rng.random() < 0.3:
                art = CHURCH
                church = True
            self.stamp_house(sheet, x, self.house_base(), art)
            x += len(art[0]) + rng.randint(0, 4)
        for _ in range(length // 12 if down else 0):
            lx = rng.randrange(length)
            ly = up + rng.randrange(down)
            if sheet.ch[ly][lx] == " " and sheet.bg[ly][lx] == GROUND:
                sheet.put(lx, ly, ".", STREET_LAMP)

    def flood_lake(self, sheet):
        rng = self.rng
        up, down = self.midUp, self.midDown
        length = sheet.width
        half = down / 2.0
        for r in range(down):
            y = up + r
            v = (r + 0.5 - half) / (half + 0.3)
            inset = int(length * 0.5 * (1.0 - math.sqrt(max(0.0, 1.0 - v * v)))) + 2 + rng.randint(0, 1)
            for x in range(inset, length - inset):
                ch = rng.choice("~-") if rng.random() < 0.12 else " "
                sheet.put(x, y, ch, WATER_MARK, WATER)
            sheet.put(inset - 1, y, '"', REED)
            sheet.put(length - inset, y, '"', REED)
        if rng.random() < 0.5 and length > 30:
            bx = rng.randint(length // 3, 2 * length // 3)
            by = up + down // 2
            sheet.text(bx, by, "\\_/", BOAT)
            sheet.put(bx + 1, by - 1, "'", STREET_LAMP)

    def dress_plain(self, sheet, tops):
        rng = self.rng
        up, down = self.midUp, self.midDown
        length = sheet.width
        if up > 0:
            for x in range(length):
                if rng.random() < 0.07:
                    sheet.put(x, tops[x], rng.choice("Y^"), FOREST_EDGE)
        if down > 0:
            for _ in range(rng.randint(0, 2)):
                y = up + rng.randrange(down)
                first = rng.randrange(length)
                for x in range(first, min(length, first + rng.randint(8, 22))):
                    sheet.put(x, y, "+" if x % 6 == 0 else "-", HEDGE)
        if rng.random() < 0.5 and length > 16:
            self.stamp_house(sheet, rng.randint(2, length - 9), self.house_base(), rng.choice(HOUSES))

    def build_ground(self):
        """Field and trackside rows: each is a tiled texture scrolled at its own speed."""
        rng = self.rng
        W, H, near = self.W, self.H, self.near
        self.bands = []
        fieldTop = self.horizon + self.midDown
        count = self.fieldCount
        for k in range(count):
            j = fieldTop + k
            t = (k + 1) / (count + 1)
            period = 83 + 14 * k
            cells = [rng.choice(",.'`") if rng.random() < 0.07 else " " for _ in range(period)]
            for _ in range(period // 45):
                x = rng.randrange(period - 3)
                cells[x : x + 3] = list(rng.choice(("&%&", "_n_", ".:.", ",;,")))
            self.bands.append((j, 0.35 + 0.5 * t, period, cells * (W // period + 2), None))
            self.skyFg[j] = [mix(GROUND_MARK, FIELD_MARK, t)] * W
            colour = FIELD_FAR if t < 0.5 else FIELD_NEAR
            self.skyBg[0][j] = [colour] * W
            self.skyBg[1][j] = [colour] * W
        period = 96
        repeat = W // period + 2
        for k in range(near):
            j = H - near + k
            if k == near - 1 and near >= 2:
                cells = ["#" if x % 6 == 0 else "=" for x in range(period)]
                fgs = [RAIL] * period
            elif k == near - 2 and near >= 3:
                cells = [rng.choice(".:,") if rng.random() < 0.6 else " " for _ in range(period)]
                fgs = [BALLAST] * period
            else:
                cells = [rng.choice(",'\";") if rng.random() < 0.3 else " " for _ in range(period)]
                fgs = [GRASS] * period
                if k == 0:
                    for x in range(0, period, 8):
                        cells[x] = "|"
                        fgs[x] = FENCE
            self.bands.append((j, 1.0, period, cells * repeat, fgs * repeat))
            for lamp in (0, 1):
                row = [EMBANK] * W
                if k >= 1:
                    for x in range(W):
                        rel = x - W // 2 + 6
                        if rel % 24 < 12 and (lamp or not 0 <= rel < 12):
                            row[x] = SPILL
                self.skyBg[lamp][j] = row
        self.riverCh = []
        for _ in range(4):
            cells = [rng.choice("~-_~") if rng.random() < 0.12 else " " for _ in range(RIVER_PERIOD)]
            self.riverCh.append(cells * (W // RIVER_PERIOD + 2))

    def build_tunnel(self):
        rng = self.rng
        W, H = self.W, self.H
        period = TUNNEL_PERIOD
        repeat = W // period + 2
        lampRow = H // 5
        cableRow = max(lampRow + 2, H // 3)
        self.tunnelCh = []
        self.tunnelFg = []
        self.tunnelBg = []
        for j in range(H):
            ch = [rng.choice(".:'_") if rng.random() < 0.035 else " " for _ in range(period)]
            fg = [TUNNEL_MARK] * period
            bg = [TUNNEL] * period
            if H >= 6 and j == cableRow:
                ch = ["+" if x % 15 == 0 else "-" for x in range(period)]
                fg = [TUNNEL_CABLE] * period
            for at in (30, 90):
                if j == lampRow:
                    for x in range(at - 3, at + 6):
                        bg[x] = TUNNEL_GLOW
                    for i, glyph in enumerate("(@)"):
                        ch[at + i] = glyph
                        fg[at + i] = TUNNEL_LAMP
                        bg[at + i] = TUNNEL_CORE
            self.tunnelCh.append(ch * repeat)
            self.tunnelFg.append(fg * repeat)
            self.tunnelBg.append(bg * repeat)

    def build_coach(self):
        """Tiled rows of the train that passes on the next track."""
        rng = self.rng
        W, H = self.W, self.H
        period = COACH_PERIOD
        repeat = W // period + 2
        roomy = H >= 8
        top = int(H * 0.28) if roomy else 0
        winTop = top + max(1, H // 12) if roomy else 0
        winCount = max(1, H // 10)
        under = 2 if H >= 12 else (1 if H >= 6 else 0)
        self.coachRows = []
        for j in range(top, H):
            ch = [" "] * period
            fg = [COACH_LINE] * period
            bg = [COACH] * period
            if roomy and j == top:
                bg = [COACH_ROOF] * period
                for x in range(9, period, 18):
                    ch[x] = "="
            elif winTop <= j < winTop + winCount:
                for x in range(4, period - 4):
                    if (x - 4) % 14 < 9:
                        bg[x] = COACH_WINDOW
                if j == winTop + winCount - 1:
                    for w in (1, 2, 4):
                        x = 4 + 14 * w + rng.randint(2, 6)
                        ch[x] = "o"
                        fg[x] = PASSENGER
            elif j >= H - under:
                bg = [UNDERFRAME] * period
                for at in (8, 15, 72, 79):
                    for i, glyph in enumerate("(o)"):
                        ch[at + i] = glyph
                        fg[at + i] = WHEEL
            elif j == winTop + winCount:
                ch = ["-"] * period
                fg = [COACH_STRIPE] * period
            for x in (0, 1, period - 2, period - 1):
                bg[x] = GANGWAY
                ch[x] = " "
            self.coachRows.append((j, ch * repeat, fg * repeat, bg * repeat))
        self.trainLamp = min(H - 1, winTop + winCount + 1)

    def build_fog(self):
        rng = self.rng
        W, H = self.W, self.H
        self.fog = [bytearray(W) for _ in range(H)]
        self.fogHome = [bytearray(W) for _ in range(H)]
        self.fogPattern = [[rng.choice(".:.,") for _ in range(W)] for _ in range(H)]
        if W >= 16 and H >= 6:
            a = rng.uniform(0, TAU)
            for j in range(H):
                t = (j + 0.5) / H
                v = abs(t * 2.0 - 1.0)
                limit = 1.0 - 0.05 * t
                wave = math.sin(j * 0.9 + a)
                for x in range(W):
                    u = abs((x + 0.5) / W * 2.0 - 1.0)
                    edge = u**6 + v**4 + 0.09 * math.sin(x * 0.31 + a) * wave
                    if edge > limit:
                        self.fogHome[j][x] = 1
                        self.fog[j][x] = 1
        self.fogCells = [[x for x in range(W) if row[x]] for row in self.fog]
        self.fogDirty = set()

    def build_reflection(self, lit):
        """The compartment as the dark glass mirrors it inside a tunnel."""
        W, H = self.W, self.H
        sheet = Sheet(W, H)
        if W < 30 or H < 10:
            return sheet.seal()
        colour = REFLECT_LIT if lit else REFLECT_DIM
        rack = max(1, H // 8)
        for x in range(W // 6, W - W // 6):
            sheet.put(x, rack, "#" if x % 10 == 0 else "=", colour)
        for x in (W // 6, W - W // 6 - 1):
            sheet.put(x, rack + 1, "'", colour)
        width = max(8, W // 7)
        seatTop = int(H * 0.52)
        for centre in (int(W * 0.25), int(W * 0.75)):
            first = centre - width // 2
            sheet.text(first, seatTop, "." + "-" * (width - 2) + ".", colour)
            for y in range(seatTop + 1, H):
                sheet.put(first, y, "|", colour)
                sheet.put(first + width - 1, y, "|", colour)
                if (y - seatTop) % 3 == 0:
                    sheet.put(first + width // 2, y, ".", colour)
        headTop = int(H * 0.4)
        first = W // 2 - len(HEAD[0]) // 2
        for r, line in enumerate(HEAD):
            for i, ch in enumerate(line):
                if ch != " ":
                    sheet.put(first + i, headTop + r, ch, colour)
        for k, y in enumerate(range(headTop + len(HEAD), H)):
            sheet.put(first - 1 - min(k, 3), y, "/" if k < 3 else "|", colour)
            sheet.put(first + len(HEAD[0]) + min(k, 3), y, "\\" if k < 3 else "|", colour)
        if lit:
            sheet.text(int(W * 0.68), rack + 2, "(*)", GLINT)
        return sheet.seal()

    def build_station(self):
        rng = self.rng
        H, near = self.H, self.near
        name = rng.choice(STATIONS)
        length = 170 + rng.randint(0, 60)
        tall = min(H, near + 9)
        sheet = Sheet(length, tall)
        floor = tall - near - 1
        for x in range(length):
            sheet.put(x, floor, "=", PLATFORM_LINE, PLATFORM_TOP)
            for y in range(floor + 1, tall):
                sheet.put(x, y, "|" if x % 8 == 0 else " ", PLATFORM_MARK, PLATFORM_FACE)

        wide = max(len(name) + 12, 40)
        left = (length - wide) // 2
        high = min(6, floor)
        roof = floor - high
        if high >= 2:
            sheet.fill(left, roof, left + wide, floor, BUILDING)
            sheet.fill(left - 1, roof, left + wide + 1, roof + 1, ROOF, "=", ROOF_EDGE)
            sign = "[ " + name + " ]"
            signAt = left + (wide - len(sign)) // 2
            sheet.text(signAt, roof + 1, sign, SIGN_FG, SIGN_BG)
            door = left + wide // 2 - 2
            for y in range(max(roof + 2, floor - 2), floor):
                sheet.text(door, y, "|  |", ROOF_EDGE, WINDOW_BG)
            if high >= 4:
                for x in range(left + 3, left + wide - 5, 7):
                    if door - 4 <= x <= door + 4:
                        continue
                    for y in range(max(roof + 2, floor - 3), floor - 1):
                        sheet.text(x, y, "###", WINDOW_FG, WINDOW_BG)
        if floor >= 5:
            for first, last in ((left - 30, left - 1), (left + wide + 1, left + wide + 30)):
                for x in range(first, last):
                    sheet.put(x, floor - 4, "=", CANOPY)
                    if (x - first) % 10 == 5:
                        for y in range(floor - 3, floor):
                            sheet.put(x, y, "|", CANOPY)
        for x in range(8, length - 4, 30):
            if left - 2 <= x <= left + wide + 2:
                continue
            for y in range(floor - 4, floor):
                sheet.put(x, y, "|", LAMP_POST)
            for i, glyph in enumerate("(o)"):
                sheet.put(x - 1 + i, floor - 5, glyph, LAMP_BULB if glyph == "o" else LAMP_POST, LAMP_GLOW)
            for i in range(x - 4, x + 5):
                sheet.put(i, floor, None, 0, PLATFORM_LIT)
        board = "|" + name + "|"
        for x in (18, length - 18 - len(board)):
            if floor >= 3:
                sheet.text(x, floor - 2, board, SIGN_FG, SIGN_BG)
                sheet.put(x, floor - 1, "|", LAMP_POST)
                sheet.put(x + len(board) - 1, floor - 1, "|", LAMP_POST)
        if floor >= 3:
            for _ in range(rng.randint(2, 5)):
                x = rng.randrange(4, length - 4)
                if sheet.ch[floor - 1][x] is None and sheet.ch[floor - 2][x] is None:
                    sheet.put(x, floor - 2, "o", PERSON)
                    sheet.put(x, floor - 1, rng.choice("AH"), PERSON)
            for x in (left - 12, left + wide + 9):
                if sheet.ch[floor - 1][x] is None:
                    sheet.text(x, floor - 1, "h=h", CANOPY)
        return sheet.seal()

    def build_tree(self):
        rng = self.rng
        H = self.H
        if rng.random() < 0.4:
            tall = max(3, int(H * rng.uniform(0.6, 1.0)))
            half = max(2, int(tall * 0.22) + 1)
            sheet = Sheet(2 * half + 2, H)
            mid = half + 1
            apex = H - tall
            tier = rng.randint(3, 5)
            for y in range(max(0, apex), H):
                k = y - apex
                if y >= H - 2 and tall > 5:
                    sheet.put(mid - 1, y, "|", BARK, TREE)
                    sheet.put(mid, y, "|", BARK, TREE)
                    continue
                reach = min(half, int(k * 0.18 + (k % tier) * 0.7))
                x0, x1 = mid - 1 - reach, mid + reach
                for x in range(x0, x1 + 1):
                    if x == x0:
                        ch = "/"
                    elif x == x1:
                        ch = "\\"
                    else:
                        ch = rng.choice("^'") if rng.random() < 0.2 else " "
                    sheet.put(x, y, ch, LEAF, TREE)
            return sheet.seal()
        tall = max(4, int(H * rng.uniform(0.75, 1.15)))
        rx = min(rng.uniform(5.0, 11.0), max(3.0, self.W / 5.0))
        ry = max(1.5, tall * 0.36)
        sheet = Sheet(int(2 * rx) + 6, H)
        cx = sheet.width / 2.0
        cy = H - tall + ry
        for y in range(H):
            v = (y + 0.5 - cy) / ry
            if abs(v) < 1.0:
                half = max(0.5, rx * math.sqrt(1.0 - v * v) + rng.uniform(-1.2, 1.2))
                x0, x1 = int(cx - half), int(cx + half)
                for x in range(x0, x1 + 1):
                    ragged = x in (x0, x1) or rng.random() < 0.12
                    sheet.put(x, y, rng.choice("%&*'") if ragged else " ", LEAF, TREE)
            elif v >= 1.0:
                sheet.put(int(cx) - 1, y, "|", BARK, TREE)
                sheet.put(int(cx), y, "|", BARK, TREE)
        return sheet.seal()

    # ---- things that happen ---------------------------------------------

    def notice(self, text):
        self.noticeText = text
        self.noticeTime = NOTICE_SECONDS

    def add_span(self, kind):
        """Put a tunnel, bridge or station on the line just beyond the window's right edge."""
        if not self.ready or len(self.spans) >= 3:
            return False
        rng = self.rng
        W, H = self.W, self.H
        lead = 2 * H + 10 if kind == "tunnel" else 12
        start = int(self.dist) + W + lead
        if self.spans:
            start = max(start, self.spans[-1][1] + 2 * H + 60)
        data = None
        if kind == "tunnel":
            length = rng.randint(260, 460)
        elif kind == "bridge":
            length = rng.randint(160, 340)
        else:
            data = self.build_station()
            length = data.width
        self.spans.append((start, start + length, kind, data))
        self.nextSpanAt = None
        return True

    def send_train(self):
        if self.ready and self.train is None:
            self.train = [float(self.W + 18), COACH_PERIOD * self.rng.randint(4, 8)]

    def blow_whistle(self, col=None):
        """Blow the whistle; birds take off near glass column `col` (random when None)."""
        if not self.ready:
            return
        rng = self.rng
        W, H = self.W, self.H
        self.whistle = 1.3
        if col is None:
            col = rng.randrange(W)
        col = max(0, min(W - 1, col))
        d = int(self.dist)
        for a, b, kind, _ in self.spans:
            if kind == "tunnel" and a - d <= col < b - d:
                return
        if H < 6:
            return
        for _ in range(rng.randint(5, 9)):
            self.birds.append(
                [
                    col + rng.uniform(-4.0, 4.0),
                    self.horizon + rng.uniform(-1.5, 0.5),
                    -rng.uniform(2.0, 9.0),
                    -rng.uniform(1.5, 4.0),
                    rng.uniform(0.0, 0.5),
                ]
            )

    def set_lamp(self, on):
        self.lampOn = on

    def seed_rain(self):
        rng = self.rng
        W, H = self.W, self.H
        self.drops = [
            [rng.uniform(0.0, W + 3.0), rng.uniform(0.0, H), rng.uniform(0.6, 1.4)]
            for _ in range(max(2, W * H // 70))
        ]

    def fog_up(self):
        if not self.ready:
            return
        for j, row in enumerate(self.fog):
            for x in range(self.W):
                row[x] = 1
            self.fogDirty.add(j)

    def smear(self, x, y, value):
        """Set the fog inside a rough ellipse around a glass cell (0 wipes, 1 fogs)."""
        rng = self.rng
        W, H = self.W, self.H
        rx, ry = (7.0, 3.0) if value else (6.0, 2.6)
        for j in range(max(0, int(y - ry)), min(H, int(y + ry) + 1)):
            v = (j - y) / ry
            half = rx * math.sqrt(max(0.0, 1.0 - v * v))
            if value:
                half += rng.uniform(-1.0, 1.0)
            row = self.fog[j]
            for i in range(max(0, int(x - half)), min(W, int(x + half) + 1)):
                row[i] = value
            self.fogDirty.add(j)

    def touch_glass(self, x, y):
        W, H = self.W, self.H
        foggy = 0
        for j in range(max(0, y - 1), min(H, y + 2)):
            foggy += sum(self.fog[j][max(0, x - 2) : min(W, x + 3)])
        self.smear(x, y, 0 if foggy else 1)

    def pole_clear(self, x):
        H = self.H
        for a, b, kind, _ in self.spans:
            pad = 2 * H + 6 if kind == "tunnel" else 6
            if a - pad <= x <= b + pad:
                return False
        return True

    def step(self, dt):
        if not self.ready:
            return
        rng = self.rng
        W, H = self.W, self.H
        self.clock += dt
        self.speed += (SPEEDS[self.speedIndex] - self.speed) * min(1.0, dt * 0.9)
        speed = self.speed
        move = speed * dt
        before = self.dist
        self.dist += move
        dist = self.dist
        for strip in self.strips:
            strip.advance(move * strip.factor)
        self.moonX -= move * MOON_FACTOR
        if self.moonX < -10.0:
            self.moonX = W + 4.0

        if int(dist / JOINT_GAP) != int(before / JOINT_GAP):
            self.clack = 0.3
        self.clack = max(0.0, self.clack - dt)
        self.swayPhase += dt * (0.8 + speed / 30.0)
        self.noticeTime = max(0.0, self.noticeTime - dt)
        self.cupPuff = max(0.0, self.cupPuff - dt)

        pad = 2 * H + 12
        self.spans = [span for span in self.spans if span[1] + pad > dist]
        if not self.spans:
            if self.nextSpanAt is None:
                self.nextSpanAt = dist + rng.uniform(450.0, 1300.0)
            elif dist >= self.nextSpanAt:
                self.add_span(rng.choice(EVENT_KINDS))

        treeDist = dist * TREE_FACTOR
        if self.trees and self.trees[0][0] + self.trees[0][1].width < treeDist:
            self.trees.pop(0)
        if self.nextTreeX < treeDist + W + 2:
            blocked = any(a - dist < W + 220 and b - dist > -60 for a, b, _, _ in self.spans)
            if not blocked and H >= 6 and len(self.trees) < 8:
                self.trees.append((self.nextTreeX, self.build_tree()))
            if rng.random() < 0.3:
                self.nextTreeX += rng.uniform(18.0, 44.0)
            else:
                self.nextTreeX += rng.uniform(260.0, 900.0)

        if self.train is not None:
            self.train[0] -= (speed + TRAIN_SPEED) * dt
            if self.train[0] + self.train[1] < -2:
                self.train = None
        else:
            self.nextTrain -= dt
            if self.nextTrain <= 0:
                self.nextTrain = rng.uniform(45.0, 110.0)
                self.send_train()

        if self.whistle > 0:
            self.whistle -= dt
            for _ in range(2):
                if len(self.steam) < MAX_STEAM:
                    self.steam.append(
                        [
                            W + rng.uniform(0.0, 4.0),
                            rng.uniform(0.0, max(1.0, H * 0.22)),
                            -(speed * 0.6 + rng.uniform(12.0, 26.0)),
                            rng.uniform(-0.4, 1.2),
                            0.0,
                            rng.uniform(1.6, 3.6),
                        ]
                    )
        if self.steam:
            for puff in self.steam:
                puff[0] += puff[2] * dt
                puff[1] += puff[3] * dt
                puff[4] += dt
            self.steam = [p for p in self.steam if p[4] < p[5] and p[0] > -1.0]
        if self.birds:
            for bird in self.birds:
                bird[0] += (bird[2] - speed * 0.2) * dt
                bird[1] += bird[3] * dt
                bird[4] += dt
            self.birds = [b for b in self.birds if b[4] < 5.0 and b[0] > -1.0 and b[1] > -1.0]

        if self.rainOn:
            slant = 3.0 + speed * 0.25
            for drop in self.drops:
                drop[0] -= slant * dt * drop[2]
                drop[1] += 7.0 * dt * drop[2]
                if drop[1] >= H or drop[0] < 0:
                    if rng.random() < 0.6:
                        drop[0] = rng.uniform(0.0, W + 3.0)
                        drop[1] = -rng.uniform(0.0, 2.0)
                    else:
                        drop[0] = W + rng.uniform(0.0, 3.0)
                        drop[1] = rng.uniform(0.0, H)

        fog, home = self.fog, self.fogHome
        for _ in range(max(1, W * H // 300)):
            x = rng.randrange(W)
            y = rng.randrange(H)
            if fog[y][x] != home[y][x] and rng.random() < 0.6:
                fog[y][x] = home[y][x]
                self.fogDirty.add(y)

    # ---- drawing ---------------------------------------------------------

    def draw_moon(self, frame):
        chars, fgs, bgs = frame
        W, H = self.W, self.H
        left = int(self.moonX)
        for r, line in enumerate(self.moonArt):
            y = self.moonY + r
            if not 0 <= y < H:
                continue
            face = self.moonFace.get(r, (0, 0))
            for i, ch in enumerate(line):
                x = left + i
                if not 0 <= x < W:
                    continue
                if face[0] <= i < face[1]:
                    chars[y][x] = ch
                    fgs[y][x] = MOON_MARK
                    bgs[y][x] = MOON_FACE
                elif ch != " ":
                    chars[y][x] = ch
                    fgs[y][x] = MOON

    def draw_glitter(self, frame, first, last, lo, hi, water):
        """Scatter the moon's reflection over rows first..last-1 where the cell is `water`."""
        chars, fgs, bgs = frame
        centre = int(self.moonX) + len(self.moonArt[0]) // 2
        tick = int(self.clock * 3.0)
        for j in range(first, last):
            reach = 1 + (j - first) // 2
            shift = int(round(math.sin(self.clock * 1.4 + j * 1.3)))
            row = bgs[j]
            for x in range(max(lo, centre - reach + shift), min(hi, centre + reach + shift + 1)):
                if row[x] == water:
                    chars[j][x] = "~" if (x + j + tick) % 3 else "="
                    fgs[j][x] = MOON

    def draw_landscape(self, frame, d):
        chars, fgs, bgs = frame
        W, H = self.W, self.H
        self.draw_moon(frame)
        for strip in self.strips:
            y = strip.top
            solidFrom = strip.solidFrom
            for r in range(strip.height):
                sc = strip.ch[r]
                if r >= solidFrom:
                    chars[y] = sc[:]
                    fgs[y] = strip.fg[r][:]
                    bgs[y] = strip.bg[r][:]
                else:
                    fgs[y] = [f if s is not None else c for s, f, c in zip(sc, strip.fg[r], fgs[y])]
                    chars[y] = [s if s is not None else c for s, c in zip(sc, chars[y])]
                    bgs[y] = [s if s is not None else c for s, c in zip(strip.bg[r], bgs[y])]
                y += 1
        mid = self.midStrip
        if mid is not None and self.midDown:
            self.draw_glitter(frame, mid.top + self.midUp, mid.top + mid.height, 0, W, WATER)
        dist = self.dist
        for j, factor, period, cells, tints in self.bands:
            start = int(dist * factor) % period
            chars[j] = cells[start : start + W]
            if tints is not None:
                fgs[j] = tints[start : start + W]

        for a, b, kind, _ in self.spans:
            if kind == "bridge":
                self.draw_river(frame, a, b, d)
        if self.poles:
            self.draw_poles(frame, d)
        treeDist = int(dist * TREE_FACTOR)
        for at, sheet in self.trees:
            sheet.blit(frame, int(at) - treeDist, 0, 0, W)
        for x, y, _, _, age in self.birds:
            ix, iy = int(x), int(y)
            if 0 <= ix < W and 0 <= iy < H:
                chars[iy][ix] = "v" if int(age * 7.0) % 2 else "-"
                fgs[iy][ix] = BIRD

    def draw_river(self, frame, a, b, d):
        chars, fgs, bgs = frame
        W, H = self.W, self.H
        lo, hi = max(0, a - d), min(W, b - d)
        if lo < hi:
            n = hi - lo
            start = (lo + d) % RIVER_PERIOD
            for j in range(self.riverTop, H - 1):
                chars[j][lo:hi] = self.riverCh[j % 4][start : start + n]
                fgs[j][lo:hi] = [RIVER_MARK] * n
                bgs[j][lo:hi] = [RIVER] * n
            chars[H - 1][lo:hi] = ["="] * n
            fgs[H - 1][lo:hi] = [GIRDER] * n
            bgs[H - 1][lo:hi] = [DECK] * n
            self.draw_glitter(frame, self.riverTop, H - 1, lo, hi, RIVER)
        for edge in (a - d - 4, b - d):
            c0, c1 = max(0, edge), min(W, edge + 4)
            if c0 < c1:
                n = c1 - c0
                for j in range(self.riverTop, H):
                    chars[j][c0:c1] = ["#"] * n
                    fgs[j][c0:c1] = [STONE_MARK] * n
                    bgs[j][c0:c1] = [STONE] * n

    def draw_girders(self, frame, a, b, d):
        chars, fgs, _ = frame
        W, H = self.W, self.H
        lo, hi = max(0, a - d), min(W, b - d)
        if lo >= hi:
            return
        n = hi - lo
        chars[0][lo:hi] = ["="] * n
        fgs[0][lo:hi] = [GIRDER] * n
        tall = H - 2
        if tall < 2:
            return
        panel = 2 * tall + 2
        for m in range((lo + d - a) // panel, (hi - 1 + d - a) // panel + 1):
            base = a + m * panel - d
            for k in range(tall):
                up, down = H - 2 - k, 1 + k
                for x, y, ch in (
                    (base, down, "H"),
                    (base + 1 + k, up, "/"),
                    (base + 2 + k, up, "/"),
                    (base + 1 + tall + k, down, "\\"),
                    (base + 2 + tall + k, down, "\\"),
                ):
                    if lo <= x < hi:
                        chars[y][x] = ch
                        fgs[y][x] = GIRDER

    def draw_poles(self, frame, d):
        chars, fgs, _ = frame
        W = self.W
        gap = POLE_GAP
        top, bottom = self.poleTop, self.poleBottom
        first = d // gap
        last = (d + W - 1) // gap + 1
        present = [self.pole_clear(k * gap) for k in range(first, last + 1)]
        sag = self.sag
        rowsHere = len(chars)
        arms = (top, top + 2) if rowsHere >= 30 else (top,)
        for x in range(W):
            k, u = divmod(x + d, gap)
            k -= first
            if present[k] and present[k + 1]:
                drop, ch = sag[u]
                for y in arms:
                    y += drop
                    if y < rowsHere:
                        chars[y][x] = ch
                        fgs[y][x] = WIRE
        for k in range(first, last + 1):
            if not present[k - first]:
                continue
            x = k * gap - d
            if 0 <= x < W:
                for y in range(top, bottom + 1):
                    chars[y][x] = "|"
                    fgs[y][x] = POLE
            for y in arms:
                for dx, ch in ((-1, "-"), (0, "+"), (1, "-")):
                    if 0 <= x + dx < W:
                        chars[y][x + dx] = ch
                        fgs[y][x + dx] = POLE

    def draw_tunnel(self, frame, a, b, d):
        chars, fgs, bgs = frame
        W, H = self.W, self.H
        if a - d - 3 - 2 * H > W or b - d + 3 + 2 * H < 0:
            return
        lo, hi = max(0, a - d), min(W, b - d)
        if lo < hi:
            n = hi - lo
            start = (lo + d) % TUNNEL_PERIOD
            for j in range(H):
                chars[j][lo:hi] = self.tunnelCh[j][start : start + n]
                fgs[j][lo:hi] = self.tunnelFg[j][start : start + n]
                bgs[j][lo:hi] = self.tunnelBg[j][start : start + n]
        for edge, side in ((a - d, -1), (b - d, 1)):
            for j in range(H):
                reach = 2 * (j + 1)
                if side < 0:
                    m0, m1 = edge - 3, edge
                    s0, s1 = m0 - reach, m0
                    tip = s0
                else:
                    m0, m1 = edge, edge + 3
                    s0, s1 = m1, m1 + reach
                    tip = s1 - 1
                c0, c1 = max(0, s0), min(W, s1)
                if c0 < c1:
                    n = c1 - c0
                    chars[j][c0:c1] = [" "] * n
                    fgs[j][c0:c1] = [CUTTING_EDGE] * n
                    bgs[j][c0:c1] = [CUTTING] * n
                    if 0 <= tip < W:
                        chars[j][tip] = "/" if side < 0 else "\\"
                c0, c1 = max(0, m0), min(W, m1)
                if c0 < c1:
                    n = c1 - c0
                    chars[j][c0:c1] = ["#"] * n
                    fgs[j][c0:c1] = [PORTAL_MARK] * n
                    bgs[j][c0:c1] = [PORTAL] * n

    def draw_train(self, frame):
        chars, fgs, bgs = frame
        W, H = self.W, self.H
        left = int(math.floor(self.train[0]))
        length = self.train[1]
        lo, hi = max(0, left), min(W, left + length)
        row = self.trainLamp
        b0, b1 = max(0, left - 16), min(W, left)
        if b0 < b1:
            for j in range(max(0, row - 1), min(H, row + 2)):
                for x in range(b0, b1):
                    bgs[j][x] = BEAM_NEAR if left - x <= 6 else BEAM_FAR
        if lo >= hi:
            return
        n = hi - lo
        start = (lo - left) % COACH_PERIOD
        for j, cells, tints, backs in self.coachRows:
            chars[j][lo:hi] = cells[start : start + n]
            fgs[j][lo:hi] = tints[start : start + n]
            bgs[j][lo:hi] = backs[start : start + n]
        for x, ch, colour in ((left, "@", HEADLIGHT), (left + length - 1, "*", TAILLIGHT)):
            if 0 <= x < W:
                chars[row][x] = ch
                fgs[row][x] = colour

    def draw_glass(self, frame, lamp, tunnelSpans):
        """Things on the pane itself: the mirrored compartment, rain and condensation."""
        chars, fgs, _ = frame
        W, H = self.W, self.H
        for lo, hi in tunnelSpans:
            self.reflection[lamp].blit(frame, 0, 0, lo, hi)
        if self.rainOn:
            steep = self.speed < 16.0
            for x, y, _ in self.drops:
                ix, iy = int(x), int(y)
                if 0 <= ix < W and 0 <= iy < H and y >= 0:
                    chars[iy][ix] = "|" if steep else "/"
                    fgs[iy][ix] = RAIN
                    tx = ix if steep else ix + 1
                    if iy > 0 and tx < W:
                        chars[iy - 1][tx] = "'"
                        fgs[iy - 1][tx] = RAIN_DIM
        if self.fogDirty:
            for j in self.fogDirty:
                row = self.fog[j]
                self.fogCells[j] = [x for x in range(W) if row[x]]
            self.fogDirty = set()
        for j, cells in enumerate(self.fogCells):
            if cells:
                rowCh, rowFg, pattern = chars[j], fgs[j], self.fogPattern[j]
                for x in cells:
                    rowCh[x] = pattern[x]
                    rowFg[x] = FOG

    def draw_foreground(self, frame, lamp):
        """Compartment things that hang or stand in front of the glass."""
        chars, fgs, bgs = frame
        W, H = self.W, self.H
        for j, (chs, tints, backs) in enumerate(self.curtain):
            n = len(chs)
            chars[j][:n] = chs
            fgs[j][:n] = tints[lamp]
            bgs[j][:n] = backs[lamp]
        kick = 1 if self.clack > 0.22 or 0.04 < self.clack < 0.12 else 0
        if self.strap is not None:
            anchor, length = self.strap
            swing = math.sin(self.swayPhase) * (0.5 + self.speed / 70.0) + 0.5 * kick
            colour = self.tone(CORD, lamp)
            last = anchor
            for i in range(length):
                x = anchor + int(round(swing * i / length))
                if 0 <= x < W and i < H:
                    if i == length - 1:
                        ch = "O"
                    else:
                        ch = "|" if x == last else ("\\" if x > last else "/")
                    chars[i][x] = ch
                    fgs[i][x] = colour
                last = x
        if self.cupX is not None:
            x0 = self.cupX
            edge = self.tone(CUP_EDGE, lamp)
            body = self.tone(CUP, lamp)
            tea = "-~" if kick else "~~"
            for r, line in enumerate((".-" + tea + "-.", "|    |)", "`----'")):
                y = H - 3 + r
                for i, ch in enumerate(line):
                    x = x0 + i
                    if not 0 <= x < W:
                        continue
                    chars[y][x] = ch
                    fgs[y][x] = self.tone(TEA, lamp) if ch == "~" else edge
                    if r > 0 and i < 6:
                        bgs[y][x] = body
            wisps = 4 + (3 if self.cupPuff > 0 else 0)
            for i in range(1, wisps + 1):
                y = H - 3 - i
                phase = self.clock * 1.6 - i * 0.8
                x = x0 + 2 + int(round(math.sin(phase) * min(2.0, 0.4 + 0.3 * i))) + kick
                if 0 <= y < H and 0 <= x < W:
                    if i == wisps:
                        ch = "'"
                    else:
                        ch = "(" if math.cos(phase) > 0 else ")"
                    chars[y][x] = ch
                    fgs[y][x] = CUP_STEAM[min(2, i * 3 // (wisps + 1))]

    def features(self):
        return [(self, "draw_poles"), (self, "draw_train"), (self, "draw_moon")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        if not self.ready:
            return (
                [[" "] * max(0, cols) for _ in range(max(0, rows))],
                [[0] * max(0, cols) for _ in range(max(0, rows))],
                [[NIGHT] * max(0, cols) for _ in range(max(0, rows))],
            )
        lamp = 1 if self.lampOn else 0
        W, H = self.W, self.H
        d = int(self.dist)
        frame = (
            [row[:] for row in self.skyCh],
            [row[:] for row in self.skyFg],
            [row[:] for row in self.skyBg[lamp]],
        )
        chars, fgs, bgs = frame

        tunnelSpans = []
        for a, b, kind, _ in self.spans:
            if kind == "tunnel" and a - d < W and b - d > 0:
                tunnelSpans.append((max(0, a - d), min(W, b - d)))
        dark = any(lo == 0 and hi == W for lo, hi in tunnelSpans)
        if not dark:
            self.draw_landscape(frame, d)
        for a, b, kind, data in self.spans:
            if kind == "tunnel":
                self.draw_tunnel(frame, a, b, d)
            elif kind == "station":
                data.blit(frame, a - d, H - data.height, 0, W)
        if self.train is not None:
            self.draw_train(frame)
        for a, b, kind, _ in self.spans:
            if kind == "bridge":
                self.draw_girders(frame, a, b, d)
        for x, y, _, _, age, life in self.steam:
            ix, iy = int(x), int(y)
            if 0 <= ix < W and 0 <= iy < H:
                stage = min(3, int(age / life * 4.0))
                chars[iy][ix] = "@Oo."[stage]
                fgs[iy][ix] = STEAM[min(2, stage)]
        self.draw_glass(frame, lamp, tunnelSpans)
        self.draw_foreground(frame, lamp)

        gx0, gx1, gy0, gy1 = self.gx0, self.gx1, self.gy0, self.gy1
        baseCh, baseFg, baseBg = self.baseCh, self.baseFg[lamp], self.baseBg[lamp]
        outCh = []
        outFg = []
        outBg = []
        for y in range(rows):
            if gy0 <= y < gy1:
                j = y - gy0
                outCh.append(baseCh[y][:gx0] + chars[j] + baseCh[y][gx1:])
                outFg.append(baseFg[y][:gx0] + fgs[j] + baseFg[y][gx1:])
                outBg.append(baseBg[y][:gx0] + bgs[j] + baseBg[y][gx1:])
            else:
                outCh.append(baseCh[y][:])
                outFg.append(baseFg[y][:])
                outBg.append(baseBg[y][:])

        if self.lampAt is not None:
            x, y = self.lampAt
            for i, ch in enumerate("(@)" if lamp else "(o)"):
                if 0 <= x + i < cols:
                    outCh[y][x + i] = ch
                    outFg[y][x + i] = READING_LAMP if lamp else LAMP_OFF
                    if lamp:
                        outBg[y][x + i] = READING_GLOW
        if self.noticeRow is not None and self.noticeTime > 0:
            text = self.noticeText[: max(0, cols - 2)]
            first = (cols - len(text)) // 2
            for i, ch in enumerate(text):
                outCh[self.noticeRow][first + i] = ch
                outFg[self.noticeRow][first + i] = NOTICE
        return outCh, outFg, outBg

    # ---- input -----------------------------------------------------------

    def show_speed(self):
        index = self.speedIndex
        bar = ">" * (index + 1) + "." * (len(SPEEDS) - 1 - index)
        self.notice("speed [%s] %s" % (bar, SPEED_NAMES[index]))

    def key(self, key):
        if key == "up":
            self.speedIndex = min(len(SPEEDS) - 1, self.speedIndex + 1)
            self.show_speed()
        elif key == "down":
            self.speedIndex = max(0, self.speedIndex - 1)
            self.show_speed()
        elif key in ("t", "s", "b"):
            kind = {"t": "tunnel", "s": "station", "b": "bridge"}[key]
            if self.add_span(kind):
                self.notice(kind + " ahead")
        elif key == "x":
            self.send_train()
        elif key == "r":
            self.rainOn = not self.rainOn
            if self.rainOn and self.ready:
                self.seed_rain()
            self.notice("rain on the glass" if self.rainOn else "rain stopped")
        elif key == "f":
            self.fog_up()
        elif key == "l":
            self.set_lamp(not self.lampOn)
        elif key == " ":
            self.blow_whistle()

    def click(self, col, row, button):
        if not self.ready or not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        x, y = col - self.gx0, row - self.gy0
        onGlass = 0 <= x < self.W and 0 <= y < self.H
        if button != 1:
            self.blow_whistle(x if onGlass else None)
            return
        if not onGlass:
            self.set_lamp(not self.lampOn)
        elif self.cupX is not None and self.cupX - 1 <= x <= self.cupX + 7 and y >= self.H - 5:
            self.cupPuff = 4.0
        else:
            self.touch_glass(x, y)


SCENE = NightTrain
