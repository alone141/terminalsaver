"""Deep sea: a side view of the dark ocean with glowing jellyfish and a vent.

Up and down change the depth, from sunlit shafts to the black abyss. Left
click releases a jellyfish (or a burst of bubbles on the seabed), right click
or space sends a sonar ping that lights up creatures and scatters the fish,
w calls the whale, s calls the submarine or switches its searchlight.
"""

import math

from engine import Scene, mix, rgb, shade

TAU = math.tau

BLACK = rgb(0, 0, 0)
WHITE = rgb(255, 255, 255)
FLASH = rgb(225, 255, 248)

DEPTH_NAMES = ["200 m", "500 m", "1000 m", "2000 m", "4000 m"]
DEFAULT_DEPTH = 1
DEPTH_STEPS = 4
WATER_TOP = [rgb(10, 64, 100), rgb(7, 44, 76), rgb(5, 28, 54), rgb(3, 16, 34), rgb(2, 8, 20)]
WATER_BOTTOM = [rgb(3, 20, 40), rgb(2, 12, 28), rgb(2, 7, 18), rgb(1, 4, 11), rgb(0, 2, 6)]
SHAFT_STRENGTH = [1.0, 0.75, 0.4, 0.12, 0.0]
SEABED_LIGHT = [1.3, 1.0, 0.8, 0.62, 0.5]
JELLIES_AT_DEPTH = [4, 5, 7, 9, 11]
SCHOOLS_AT_DEPTH = [4, 3, 2, 1, 1]
WATER_BANDS = 8
SHAFT_BANDS = 5.0
SHAFT_TINT = rgb(130, 200, 205)
SHAFT_SLOPE = -0.7
SHAFT_HZ = 2.0
LABEL = rgb(130, 170, 190)
SCROLL_KICK = 6.0

# surface, below surface, deep sand, rock, vent rock
SEABED_TONES = [rgb(46, 52, 60), rgb(33, 38, 47), rgb(22, 26, 34), rgb(27, 28, 36), rgb(42, 31, 29)]
SAND_FG = rgb(92, 100, 108)
ROCK_FG = rgb(74, 78, 90)
VENT_FG = rgb(128, 90, 68)
VENT_GLOW = [rgb(86, 36, 16), rgb(130, 56, 20)]
EMBERS = [rgb(255, 176, 64), rgb(204, 96, 42), rgb(112, 54, 44)]
BUBBLES = [rgb(150, 200, 222), rgb(92, 134, 164)]
SNOW = [rgb(66, 86, 106), rgb(112, 132, 152)]
KELP = [rgb(40, 124, 72), rgb(28, 94, 62)]
WORM_STALK = rgb(196, 192, 176)
WORM_TIP = rgb(232, 62, 52)
CRAB = rgb(214, 92, 60)
STAR = rgb(226, 132, 70)
MAX_BUBBLES = 260

ROCKS = [
    [" .-. ", "/   \\"],
    ["  __  ", " /  \\_", "/     \\"],
    [" _ ", "/ \\"],
]
VENT = [
    "   ||   ",
    "  /::\\  ",
    " /:  :\\ ",
    "/:  . :\\",
]

JELLY_HUES = [
    rgb(80, 220, 235),
    rgb(230, 100, 220),
    rgb(150, 120, 255),
    rgb(110, 240, 150),
    rgb(250, 180, 90),
    rgb(255, 130, 160),
]
# bell colours by glow level, tentacle colours near and far, bell glow by level
JELLY_COLOURS = [
    (
        [shade(hue, 0.8), mix(hue, WHITE, 0.2), mix(hue, WHITE, 0.5)],
        [shade(hue, 0.62), shade(hue, 0.38)],
        [shade(hue, 0.13), shade(hue, 0.19), shade(hue, 0.27)],
    )
    for hue in JELLY_HUES
]
# per size: open, half closed and closed bell
JELLY_ART = [
    [
        [" .-. ", "(___)"],
        [" .-. ", "(___)"],
        [" .-. ", " (_) "],
    ],
    [
        ["  .--.  ", " /    \\ ", "(______)"],
        ["  .--.  ", " /    \\ ", " (____) "],
        ["  .--.  ", "  |  |  ", "  (__)  "],
    ],
    [
        ["   _.--._   ", " .'  ..  '. ", "(__________)"],
        ["   _.--._   ", "  /  ..  \\  ", " (________) "],
        ["    .--.    ", "   / .. \\   ", "   (____)   "],
    ],
]
JELLY_TENTACLES = [(2, 2, 3), (3, 3, 5), (5, 4, 8)]
MAX_JELLIES = 26


def spans(art):
    """Pair every line with the columns of its first and last drawn character."""
    out = []
    for line in art:
        body = line.strip()
        first = len(line) - len(line.lstrip())
        out.append((line, first, first + len(body) - 1))
    return out


JELLY_FRAMES = [[spans(frame) for frame in size] for size in JELLY_ART]

SCHOOL_HUES = [rgb(150, 190, 212), rgb(226, 188, 92), rgb(118, 200, 172), rgb(214, 134, 112)]
SCARE_RANGE = 46.0

ANGLER_LEFT = spans(
    [
        " *-.         ",
        "   _\\____    ",
        " ,' o    `./|",
        " `.vvvv__.'\\|",
    ]
)
ANGLER_RIGHT = spans(
    [
        "         .-* ",
        "    ____/_   ",
        "|\\.'    o `. ",
        "|/`.__vvvv.' ",
    ]
)
ANGLER_WIDTH = 13
ANGLER_BODY = rgb(84, 70, 80)
ANGLER_BG = rgb(12, 9, 14)
ANGLER_TEETH = rgb(170, 168, 150)
ANGLER_EYE = rgb(226, 222, 150)
LURE = [rgb(130, 220, 110), rgb(196, 255, 150), rgb(240, 255, 215)]

WHALE_LEFT = [
    "              ############                         ",
    "         ######################                  # ",
    "      #############################             ## ",
    "    ##################################        #### ",
    "   ###.##################################   ###### ",
    "   ################################################",
    "    ####---------########################## ###### ",
    "      ##----------####################        #### ",
    "         ###########   #########                ## ",
    "            ####  ####                           # ",
    "                   ###                             ",
]
WHALE_WIDTH = len(WHALE_LEFT[0])
WHALE_TAIL = 41
WHALE_MARK = rgb(74, 104, 128)
WHALE_SPEED = 2.2

SUB_RIGHT = spans(
    [
        "     _|_     ",
        " .--'---'--. ",
        "=( o  o  o  )",
        " `---------' ",
    ]
)
SUB_LEFT = spans(
    [
        "     _|_     ",
        " .--'---'--. ",
        "(  o  o  o )=",
        " `---------' ",
    ]
)
SUB_WIDTH = 13
SUB_HULL = rgb(196, 172, 70)
SUB_BG = rgb(58, 50, 18)
SUB_PORT = rgb(255, 240, 170)
SUB_SPEED = 3.4

# what a background is blended toward, and how far: whale in bright water,
# whale in dark water, whale lit by sonar, lure halo, light cone near and far
TINTS = [
    (BLACK, 0.45),
    (rgb(60, 92, 118), 0.3),
    (rgb(140, 222, 216), 0.32),
    (rgb(96, 176, 74), 0.3),
    (rgb(236, 226, 150), 0.18),
    (rgb(236, 226, 150), 0.08),
]
TINT_WHALE_LIT = 2
TINT_LURE = 3
TINT_CONE = 4

PING = [rgb(170, 255, 232), rgb(92, 204, 184), rgb(42, 114, 114)]
PING_SPEED = 30.0
PING_LIFE = 3.0
PING_REACH = 3.0
MAX_PINGS = 6


def whale_cells(art, tailLeft):
    cells = []
    for j, line in enumerate(art):
        for i, ch in enumerate(line):
            if ch != " ":
                tail = i < WHALE_WIDTH - WHALE_TAIL if tailLeft else i >= WHALE_TAIL
                cells.append((i, j, ch, tail))
    return cells


WHALE_CELLS = {
    -1: whale_cells(WHALE_LEFT, False),
    1: whale_cells([line[::-1] for line in WHALE_LEFT], True),
}


def lerp_table(table, q):
    i = min(len(table) - 2, int(q))
    return table[i], table[i + 1], q - i


def ring_char(ca, sa, fade):
    if abs(sa) > 0.92:
        return "-"
    if abs(ca) > 0.92:
        return ")" if ca > 0 else "("
    if fade > 0.6:
        return "."
    return "/" if ca * sa > 0 else "\\"


class Jelly:
    def __init__(self, rng, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.hue = rng.randrange(len(JELLY_HUES))
        self.period = rng.uniform(2.4, 3.4) + size * 0.5
        self.pulse = rng.random()
        self.rise = rng.uniform(0.8, 1.4) * (1.0 - 0.15 * size)
        self.phase = rng.uniform(0, TAU)
        count, shortest, longest = JELLY_TENTACLES[size]
        self.tentacles = [rng.randint(shortest, longest) for _ in range(count)]
        self.reach = len(JELLY_ART[size][0]) + max(self.tentacles)
        self.vx = 0.0
        self.flash = 0.0

    def update(self, dt, clock, scroll):
        self.pulse = (self.pulse + dt / self.period) % 1.0
        thrust = 0.3 + 1.7 * math.exp(-5.0 * self.pulse)
        self.y -= (self.rise * thrust + scroll) * dt
        self.vx = 0.4 * math.sin(clock * 0.23 + self.phase)
        self.x += self.vx * dt
        self.flash = max(0.0, self.flash - 1.4 * dt)

    def draw(self, chars, fgs, bgs, cols, floorY, clock):
        p = self.pulse
        frame = 1 if p < 0.08 else (2 if p < 0.28 else (1 if p < 0.42 else 0))
        level = 2 if p < 0.28 else (1 if p < 0.55 else 0)
        bells, strands, glows = JELLY_COLOURS[self.hue]
        bell = bells[level]
        glow = glows[level]
        if self.flash > 0:
            bell = FLASH
            glow = glows[2]
            strands = (bells[2], bells[0])
        art = JELLY_FRAMES[self.size][frame]
        left = math.floor(self.x - len(art[0][0]) / 2)
        top = math.floor(self.y)
        for j, (line, a, b) in enumerate(art):
            y = top + j
            if y < 0:
                continue
            for i in range(a, b + 1):
                x = left + i
                if 0 <= x < cols and y < floorY[x]:
                    chars[y][x] = line[i]
                    fgs[y][x] = bell
                    if j:
                        bgs[y][x] = glow

        _, a, b = art[-1]
        centre = left + (a + b) / 2
        inner = (b - a) / 2 - 1
        bottom = top + len(art) - 1
        count = len(self.tentacles)
        for k, length in enumerate(self.tentacles):
            base = centre + (k * 2.0 / (count - 1) - 1.0) * inner
            prev = None
            for j in range(1, length + 1):
                y = bottom + j
                sway = math.sin(clock * 1.5 + self.phase + j * 0.7 + k * 1.3) * min(1.6, j * 0.35)
                x = int(round(base + sway - self.vx * j * 0.5))
                if 0 <= x < cols and 0 <= y < floorY[x]:
                    if j == length:
                        ch = "."
                    elif prev is None or x == prev:
                        ch = "|"
                    else:
                        ch = "\\" if x > prev else "/"
                    chars[y][x] = ch
                    fgs[y][x] = strands[0 if j * 2 <= length else 1]
                prev = x


class School:
    def __init__(self, rng, cols, top, bottom, count, entering):
        self.rng = rng
        self.dir = rng.choice((-1, 1))
        self.speed = rng.uniform(3.5, 6.5)
        self.vel = self.dir * self.speed
        self.spreadX = 2.0 + count * 0.9
        spreadY = min(3.0, 0.6 + count * 0.2)
        if entering:
            self.cx = -self.spreadX - 3.0 if self.dir > 0 else cols + self.spreadX + 3.0
        else:
            self.cx = rng.uniform(0.15, 0.85) * cols
        self.cy = rng.uniform(top, bottom)
        self.goalY = self.cy
        self.colour = shade(rng.choice(SCHOOL_HUES), rng.uniform(0.75, 1.0))
        self.timer = rng.uniform(8.0, 20.0)
        self.leaving = False
        self.flash = 0.0
        # offset x, offset y, x, y, kick x, kick y, facing, turn delay, phase
        self.members = []
        taken = set()
        for _ in range(count):
            ox = rng.uniform(-self.spreadX, self.spreadX)
            oy = rng.uniform(-spreadY, spreadY)
            for _ in range(8):
                slot = (int(ox // 4), int(round(oy)))
                if slot not in taken:
                    break
                ox = rng.uniform(-self.spreadX, self.spreadX)
                oy = rng.uniform(-spreadY, spreadY)
            taken.add(slot)
            self.members.append(
                [ox, oy, self.cx + ox, self.cy + oy, 0.0, 0.0, self.dir, 0.0, rng.uniform(0, TAU)]
            )

    def turn(self, top, bottom):
        """Reverse the school; the fish at the front turn first."""
        rng = self.rng
        old = self.dir
        self.dir = -old
        self.timer = rng.uniform(8.0, 20.0)
        self.goalY = rng.uniform(top, bottom)
        for member in self.members:
            front = member[0] * old / self.spreadX
            member[7] = 0.05 + (1.0 - front) * 0.35 + rng.uniform(0.0, 0.25)

    def scare(self, px, py, top, bottom):
        if self.leaving:
            return
        dx = self.cx - px
        if math.hypot(dx, (self.cy - py) * 2) > SCARE_RANGE:
            return
        for member in self.members:
            mx = member[2] - px
            my = (member[3] - py) * 2
            d = math.hypot(mx, my) or 1.0
            push = 8.0 + 24.0 * max(0.0, 1.0 - d / SCARE_RANGE)
            member[4] += mx / d * push
            member[5] += my / d * push * 0.3
        if dx * self.dir < 0:
            self.turn(top, bottom)
        self.vel = self.dir * self.speed * 2.2

    def update(self, dt, clock, cols, top, bottom):
        self.timer -= dt
        self.flash = max(0.0, self.flash - 1.4 * dt)
        if not self.leaving:
            margin = min(12.0, cols * 0.12)
            ahead = self.cx > cols - margin if self.dir > 0 else self.cx < margin
            if ahead or self.timer <= 0:
                self.turn(top, bottom)
        self.vel += (self.dir * self.speed - self.vel) * min(1.0, 1.3 * dt)
        self.cx += self.vel * dt
        self.cy += (self.goalY - self.cy) * min(1.0, 0.25 * dt)
        pull = min(1.0, 2.5 * dt)
        drag = max(0.0, 1.0 - 1.8 * dt)
        for member in self.members:
            ty = self.cy + member[1] + 0.4 * math.sin(clock * 1.3 + member[8])
            member[2] += (self.cx + member[0] - member[2]) * pull + member[4] * dt
            member[3] += (ty - member[3]) * pull + member[5] * dt
            member[4] *= drag
            member[5] *= drag
            if member[7] > 0:
                member[7] -= dt
            elif member[6] != self.dir:
                member[6] = self.dir

    def draw(self, chars, fgs, cols, rows):
        colour = FLASH if self.flash > 0 else self.colour
        for member in self.members:
            y = int(member[3])
            if not 0 <= y < rows:
                continue
            x = math.floor(member[2]) - 1
            glyph = "><>" if member[6] > 0 else "<><"
            for i in range(3):
                if 0 <= x + i < cols:
                    chars[y][x + i] = glyph[i]
                    fgs[y][x + i] = colour


class DeepSea(Scene):
    name = "deep sea"
    keys = "up/dn depth  click jelly  r-click ping  w whale  s sub"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.clock = 0.0
        self.depthIndex = DEFAULT_DEPTH
        self.depth = float(DEFAULT_DEPTH)
        self.scroll = 0.0
        self.labelTime = 0.0
        self.waterKey = None
        self.tintCache = {}
        self.shafts = [
            (rng.uniform(0.1, 1.3), rng.uniform(3.0, 7.0), rng.uniform(0, TAU), rng.uniform(0.05, 0.11))
            for _ in range(5)
        ]
        self.terrain = (rng.uniform(0, TAU), rng.uniform(0, TAU))
        self.ventFrac = rng.uniform(0.58, 0.8)
        self.jellies = []
        self.schools = []
        self.snow = []
        self.bubbles = []
        self.pings = []
        self.kelp = []
        self.worms = []
        self.angler = None
        self.crab = None
        self.whale = None
        self.sub = None
        self.vent = None
        self.lightOn = True
        self.wormHide = 0.0
        self.ventFlow = 0.0
        self.emberFlow = 0.0
        self.jellyTimer = 2.0
        self.schoolTimer = 3.0
        self.visitorTimer = 14.0

    def resize(self, cols, rows):
        cols, rows = max(1, cols), max(1, rows)
        if (cols, rows) == (self.cols, self.rows):
            return
        oldCols, oldRows = self.cols, self.rows
        self.cols, self.rows = cols, rows
        rng = self.rng
        self.build_seabed()
        self.waterKey = None
        self.bubbles = []
        self.pings = []
        self.whale = None
        self.sub = None
        count = min(260, cols * rows // 45)
        self.snow = [
            [rng.uniform(0, cols), rng.uniform(0, rows), rng.uniform(0.3, 1.2), rng.uniform(0, TAU), i % 5]
            for i in range(count)
        ]

        if oldCols:
            sx, sy = cols / oldCols, rows / oldRows
            for jelly in self.jellies:
                jelly.x *= sx
                jelly.y *= sy
            for school in self.schools:
                school.cx *= sx
                school.cy *= sy
                school.goalY = min(self.swimBottom, max(self.swimTop, school.goalY * sy))
                for member in school.members:
                    member[2] *= sx
                    member[3] *= sy
        else:
            for _ in range(self.jelly_target()):
                self.add_jelly(rng.uniform(0, cols), rng.uniform(0, max(1.0, self.swimBottom)))
            for _ in range(self.school_target()):
                self.add_school(False)

        if cols >= 40 and rows >= 16:
            low = rows * 0.45
            y = rng.uniform(low, max(low, rows - self.maxHeight - 10.0))
            if self.angler is None:
                self.angler = [rng.uniform(0.1, 0.7) * cols, y, rng.choice((-1, 1)), rng.uniform(10, 25), 0.0]
            else:
                self.angler[0] = min(cols - ANGLER_WIDTH - 1.0, self.angler[0] * cols / oldCols)
                self.angler[1] = y
        else:
            self.angler = None
        if cols >= 40 and self.maxHeight:
            self.crab = [rng.uniform(0.1, 0.5) * cols, 1, 0.0]
        else:
            self.crab = None

    def build_seabed(self):
        """Lay out the static seabed: sand, rocks, the vent, kelp and tube worms."""
        rng = self.rng
        cols, rows = self.cols, self.rows
        maxHeight = max(0, min(5, rows // 4))
        self.maxHeight = maxHeight
        p1, p2 = self.terrain
        self.floorY = []
        for x in range(cols):
            wave = 0.5 + 0.3 * math.sin(x * 0.045 + p1) + 0.2 * math.sin(x * 0.13 + p2)
            height = min(maxHeight, max(1, 1 + int((maxHeight - 1) * wave + 0.5))) if maxHeight else 0
            self.floorY.append(rows - height)
        self.staticTop = max(0, rows - maxHeight - len(VENT)) if maxHeight else rows
        self.swimTop = rows * 0.12
        self.swimBottom = max(self.swimTop, (rows - maxHeight) * 0.72)

        self.baseCh = [[" "] * cols for _ in range(rows)]
        self.baseFg = [[0] * cols for _ in range(rows)]
        self.tones = [[-1] * cols for _ in range(rows - self.staticTop)]
        for x in range(cols):
            surface = self.floorY[x]
            for y in range(surface, rows):
                below = y - surface
                self.tones[y - self.staticTop][x] = min(2, below)
                self.baseFg[y][x] = SAND_FG
                if below == 0:
                    self.baseCh[y][x] = rng.choice("__..,-~:")
                elif rng.random() < 0.16:
                    self.baseCh[y][x] = rng.choice(".:,'`")
            if maxHeight and rng.random() < 0.02:
                self.baseCh[surface][x] = "*"
                self.baseFg[surface][x] = STAR

        for _ in range(cols // 28 if maxHeight else 0):
            art = rng.choice(ROCKS)
            x = rng.randrange(max(1, cols - len(art[0])))
            foot = self.floorY[min(cols - 1, x + len(art[0]) // 2)]
            self.stamp(art, x, foot - len(art) + 1, 3, ROCK_FG)

        self.vent = None
        ventLeft = None
        if maxHeight and cols >= 24 and rows >= 10:
            ventLeft = max(0, min(cols - len(VENT[0]), int(self.ventFrac * cols)))
            foot = self.floorY[min(cols - 1, ventLeft + 4)]
            top = foot - len(VENT) + 1
            self.stamp(VENT, ventLeft, top, 4, VENT_FG)
            self.vent = (ventLeft + 3, top - 1)

        self.worms = []
        self.kelp = []
        if ventLeft is not None:
            for offset in (-9, -7, -6, -4, -3, 9, 10, 12, 13, 15, 18):
                x = ventLeft + offset + rng.randint(0, 1)
                if 0 <= x < cols:
                    self.worms.append((x, self.floorY[x] - 1, rng.randint(1, 3), rng.uniform(0, TAU)))
        if maxHeight and rows >= 8:
            for _ in range(cols // 9):
                x = rng.randrange(cols)
                if ventLeft is not None and -12 <= x - ventLeft <= 21:
                    continue
                height = max(2, int(rng.uniform(0.1, 0.34) * rows))
                self.kelp.append((x, self.floorY[x] - 1, height, rng.uniform(0, TAU), rng.randrange(2)))

    def stamp(self, art, left, top, tone, fg):
        for j, (line, a, b) in enumerate(spans(art)):
            y = top + j
            if not self.staticTop <= y < self.rows:
                continue
            for i in range(a, b + 1):
                x = left + i
                if 0 <= x < self.cols:
                    self.baseCh[y][x] = line[i]
                    self.baseFg[y][x] = fg
                    self.tones[y - self.staticTop][x] = tone

    def update_water(self):
        """Rebuild the background when the depth or the light shafts have moved."""
        step = int(round(self.depth * DEPTH_STEPS))
        tick = int(self.clock * SHAFT_HZ)
        if (step, tick) == self.waterKey:
            return
        self.waterKey = (step, tick)
        cols, rows = self.cols, self.rows
        q = step / DEPTH_STEPS
        a, b, f = lerp_table(WATER_TOP, q)
        top = mix(a, b, f)
        a, b, f = lerp_table(WATER_BOTTOM, q)
        bottom = mix(a, b, f)
        a, b, f = lerp_table(SHAFT_STRENGTH, q)
        strength = a + (b - a) * f
        a, b, f = lerp_table(SEABED_LIGHT, q)
        light = a + (b - a) * f

        palette = []
        for band in range(WATER_BANDS):
            base = mix(top, bottom, band / (WATER_BANDS - 1))
            fade = max(0.0, 1.0 - band / SHAFT_BANDS) * strength
            if fade > 0.05:
                palette.append((base, mix(base, SHAFT_TINT, 0.09 * fade), mix(base, SHAFT_TINT, 0.18 * fade)))
            else:
                palette.append((base, base, base))

        t = tick / SHAFT_HZ
        count = max(1, min(len(self.shafts), cols // 40))
        beams = [
            (frac * cols + 3.0 * math.sin(t * rate + phase), width)
            for frac, width, phase, rate in self.shafts[:count]
        ]
        self.bg = []
        for y in range(rows):
            base, soft, core = palette[min(WATER_BANDS - 1, y * WATER_BANDS // rows)]
            row = [base] * cols
            if soft != base:
                for x0, width in beams:
                    centre = x0 + SHAFT_SLOPE * y
                    half = width / 2 + y * 0.08
                    lo = max(0, int(centre - half - 2))
                    hi = min(cols, int(centre + half + 2))
                    if lo < hi:
                        row[lo:hi] = [soft] * (hi - lo)
                    lo = max(0, int(centre - half))
                    hi = min(cols, int(centre + half))
                    if lo < hi:
                        row[lo:hi] = [core] * (hi - lo)
            self.bg.append(row)

        tones = [shade(c, light) for c in SEABED_TONES]
        for j, toneRow in enumerate(self.tones):
            row = self.bg[self.staticTop + j]
            for x, tone in enumerate(toneRow):
                if tone >= 0:
                    row[x] = tones[tone]

    def tint(self, bg, kind):
        key = (kind << 24) | bg
        c = self.tintCache.get(key)
        if c is None:
            target, t = TINTS[kind]
            c = self.tintCache[key] = mix(bg, target, t)
        return c

    def jelly_target(self):
        scale = min(1.6, self.cols * self.rows / 3000.0)
        return max(1, int(JELLIES_AT_DEPTH[self.depthIndex] * scale))

    def school_target(self):
        scale = min(1.5, self.cols * self.rows / 3000.0)
        return max(1, int(SCHOOLS_AT_DEPTH[self.depthIndex] * scale + 0.5))

    def add_jelly(self, x, y):
        """Release a jellyfish with the top of its bell at a point."""
        rng = self.rng
        if self.cols >= 40 and self.rows >= 16:
            size = rng.choice((0, 1, 1, 2))
        elif self.cols >= 20 and self.rows >= 8:
            size = rng.choice((0, 0, 1))
        else:
            size = 0
        if len(self.jellies) >= MAX_JELLIES:
            self.jellies.pop(0)
        self.jellies.append(Jelly(rng, x, y, size))

    def add_school(self, entering):
        count = max(1, min(self.rng.randint(6, 13), self.cols * self.rows // 60))
        self.schools.append(School(self.rng, self.cols, self.swimTop, self.swimBottom, count, entering))

    def add_bubble(self, x, y, ember=False):
        rng = self.rng
        if len(self.bubbles) >= MAX_BUBBLES:
            self.bubbles.pop(0)
        if ember:
            self.bubbles.append([x, y, rng.uniform(1.2, 2.4), 0.0, rng.uniform(0.7, 1.6), 0.0, True, False])
        else:
            self.bubbles.append(
                [x, y, rng.uniform(2.4, 5.0), 0.0, rng.uniform(4.0, 16.0), rng.uniform(0, TAU), False, rng.random() < 0.3]
            )

    def burst(self, x, y, count):
        """Release a cluster of bubbles around a point."""
        rng = self.rng
        for _ in range(count):
            self.add_bubble(x + rng.uniform(-2.0, 2.0), y + rng.uniform(-1.0, 0.5))

    def add_ping(self, x=None, y=None, echo=False):
        """Send a sonar ring out from a point, or from the middle when none is given."""
        if x is None:
            x, y = self.cols / 2, self.rows / 2
        if len(self.pings) >= MAX_PINGS:
            self.pings.pop(0)
        self.pings.append([x, y, 0.0, echo])
        if not echo:
            for school in self.schools:
                school.scare(x, y, self.swimTop, self.swimBottom)

    def call_whale(self):
        if self.whale is None and self.cols >= 70 and self.rows >= 18:
            rng = self.rng
            direction = rng.choice((-1, 1))
            x = float(self.cols) if direction < 0 else -float(WHALE_WIDTH)
            self.whale = [x, rng.uniform(0.08, 0.3) * self.rows, direction, 0.0, rng.uniform(0, TAU)]

    def call_sub(self):
        if self.sub is None and self.cols >= 50 and self.rows >= 14:
            rng = self.rng
            direction = rng.choice((-1, 1))
            x = float(self.cols) if direction < 0 else -float(SUB_WIDTH)
            self.sub = [x, rng.uniform(0.15, 0.45) * self.rows, direction, rng.uniform(0, TAU)]

    def set_depth(self, index):
        index = max(0, min(len(DEPTH_NAMES) - 1, index))
        if index != self.depthIndex:
            self.scroll += SCROLL_KICK * (1 if index > self.depthIndex else -1)
            self.depthIndex = index
        self.labelTime = 4.0

    def step(self, dt):
        rng = self.rng
        cols, rows = self.cols, self.rows
        self.clock += dt
        clock = self.clock
        self.depth += (self.depthIndex - self.depth) * min(1.0, 1.5 * dt)
        self.scroll *= max(0.0, 1.0 - 1.6 * dt)
        self.labelTime = max(0.0, self.labelTime - dt)
        self.wormHide = max(0.0, self.wormHide - dt)
        scroll = self.scroll

        for flake in self.snow:
            flake[0] = (flake[0] + 0.5 * math.sin(clock * 0.3 + flake[3]) * dt) % cols
            flake[1] += (flake[2] - scroll) * dt
            if flake[1] >= rows:
                flake[1] -= rows
                flake[0] = rng.uniform(0, cols)
            elif flake[1] < 0:
                flake[1] += rows

        if self.vent is not None:
            vx, vy = self.vent
            self.ventFlow += dt * (4.0 + 3.0 * math.sin(clock * 0.8))
            while self.ventFlow >= 1.0:
                self.ventFlow -= 1.0
                self.add_bubble(vx + rng.uniform(0.0, 2.0), vy + 0.9)
            self.emberFlow += dt * 5.0
            while self.emberFlow >= 1.0:
                self.emberFlow -= 1.0
                self.add_bubble(vx + rng.uniform(-0.5, 2.5), vy + 0.9, True)
        kept = []
        for bubble in self.bubbles:
            bubble[3] += dt
            bubble[1] -= (bubble[2] + scroll) * dt
            bubble[0] += math.sin(bubble[3] * 3.0 + bubble[5]) * 0.8 * dt
            if bubble[3] < bubble[4] and bubble[1] > -1.0:
                kept.append(bubble)
        self.bubbles = kept

        for jelly in self.jellies:
            jelly.update(dt, clock, scroll)
        self.jellies = [j for j in self.jellies if -j.reach - 2 < j.y < rows + 8]
        self.jellyTimer -= dt
        if self.jellyTimer <= 0:
            self.jellyTimer = rng.uniform(1.5, 4.0)
            if len(self.jellies) < self.jelly_target():
                self.add_jelly(rng.uniform(0, cols), rows + 0.5)

        top, bottom = self.swimTop, self.swimBottom
        staying = 0
        for school in self.schools:
            school.update(dt, clock, cols, top, bottom)
            staying += not school.leaving
        self.schools = [s for s in self.schools if -s.spreadX - 8 < s.cx < cols + s.spreadX + 8]
        self.schoolTimer -= dt
        if self.schoolTimer <= 0:
            self.schoolTimer = rng.uniform(3.0, 7.0)
            target = self.school_target()
            if staying < target:
                self.add_school(True)
            elif staying > target:
                for school in self.schools:
                    if not school.leaving:
                        school.leaving = True
                        break

        angler = self.angler
        if angler is not None:
            angler[3] -= dt
            angler[4] = max(0.0, angler[4] - 1.0 * dt)
            ahead = angler[0] > cols - ANGLER_WIDTH - 3 if angler[2] > 0 else angler[0] < 3
            if ahead or angler[3] <= 0:
                angler[2] = -angler[2] if ahead or rng.random() < 0.5 else angler[2]
                angler[3] = rng.uniform(12.0, 30.0)
            angler[0] += angler[2] * 1.3 * dt

        crab = self.crab
        if crab is not None:
            crab[2] -= dt
            if crab[2] <= 0:
                if crab[1] == 0:
                    crab[1] = rng.choice((-1, 1))
                    crab[2] = rng.uniform(3.0, 9.0)
                else:
                    crab[1] = 0
                    crab[2] = rng.uniform(1.0, 4.0)
            crab[0] += crab[1] * 1.6 * dt
            if crab[0] < 2:
                crab[0], crab[1] = 2.0, 1
            elif crab[0] > cols - 8:
                crab[0], crab[1] = cols - 8.0, -1

        whale = self.whale
        if whale is not None:
            whale[0] += whale[2] * WHALE_SPEED * dt
            whale[3] = max(0.0, whale[3] - 0.8 * dt)
            if whale[0] < -WHALE_WIDTH - 1 or whale[0] > cols + 1:
                self.whale = None
        sub = self.sub
        if sub is not None:
            sub[0] += sub[2] * SUB_SPEED * dt
            if sub[0] < -SUB_WIDTH - 1 or sub[0] > cols + 1:
                self.sub = None
        self.visitorTimer -= dt
        if self.visitorTimer <= 0:
            self.visitorTimer = rng.uniform(35.0, 80.0)
            if rng.random() < 0.5:
                self.call_whale()
            else:
                self.call_sub()

        echoes = []
        for ping in self.pings:
            ping[2] += dt
            px, py = ping[0], ping[1]
            radius = ping[2] * PING_SPEED
            for jelly in self.jellies:
                if abs(math.hypot(jelly.x - px, (jelly.y + 1 - py) * 2) - radius) < PING_REACH:
                    jelly.flash = 1.0
            for school in self.schools:
                if abs(math.hypot(school.cx - px, (school.cy - py) * 2) - radius) < PING_REACH:
                    school.flash = 1.0
            if angler is not None:
                if abs(math.hypot(angler[0] + 6 - px, (angler[1] + 2 - py) * 2) - radius) < PING_REACH:
                    angler[4] = 1.0
            if self.whale is not None:
                wx = self.whale[0] + WHALE_WIDTH / 2
                if abs(math.hypot(wx - px, (self.whale[1] + 5 - py) * 2) - radius) < PING_REACH:
                    self.whale[3] = 1.0
            if self.vent is not None:
                if abs(math.hypot(self.vent[0] - px, (self.vent[1] - py) * 2) - radius) < PING_REACH:
                    self.wormHide = 2.5
            if self.sub is not None and not ping[3]:
                sx, sy = self.sub[0] + SUB_WIDTH / 2, self.sub[1] + 2
                if abs(math.hypot(sx - px, (sy - py) * 2) - radius) < PING_REACH / 2:
                    echoes.append((sx, sy))
        self.pings = [p for p in self.pings if p[2] < (PING_LIFE / 2 if p[3] else PING_LIFE)]
        for sx, sy in echoes[:1]:
            if not any(p[3] and p[2] < 1.0 for p in self.pings):
                self.add_ping(sx, sy, True)

    def draw_whale(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        x, y, direction, flash, phase = self.whale
        left = math.floor(x)
        top = math.floor(y + math.sin(self.clock * 0.25 + phase))
        flap = int(round(math.sin(self.clock * 0.9)))
        if flash > 0:
            kind = TINT_WHALE_LIT
        else:
            kind = 0 if self.depth < 1.6 else 1
        tint = self.tint
        for i, j, ch, tail in WHALE_CELLS[direction]:
            cx = left + i
            cy = top + j + (flap if tail else 0)
            if 0 <= cx < cols and 0 <= cy < rows:
                bgs[cy][cx] = tint(bgs[cy][cx], kind)
                if ch != "#":
                    chars[cy][cx] = ch
                    fgs[cy][cx] = WHALE_MARK

    def draw_cone(self, bgs):
        cols, rows = self.cols, self.rows
        x, y, direction, phase = self.sub
        left = math.floor(x)
        nose = left + SUB_WIDTH - 1 if direction > 0 else left
        length = min(28, max(6, cols // 4))
        tilt = 0.05 + 0.09 * math.sin(self.clock * 0.45 + phase)
        tint = self.tint
        for k in range(1, length + 1):
            cx = nose + direction * k
            if not 0 <= cx < cols:
                continue
            half = 0.4 + k * 0.14
            mid = math.floor(y) + 2.5 + k * tilt
            kind = TINT_CONE if k * 2 < length else TINT_CONE + 1
            for cy in range(math.floor(mid - half), math.floor(mid + half) + 1):
                if 0 <= cy < rows:
                    bgs[cy][cx] = tint(bgs[cy][cx], kind)

    def draw_sub(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        x, y, direction, _ = self.sub
        left = math.floor(x)
        top = math.floor(y)
        spin = int(self.clock * 6) & 1
        for j, (line, a, b) in enumerate(SUB_RIGHT if direction > 0 else SUB_LEFT):
            cy = top + j
            if not 0 <= cy < rows:
                continue
            for i in range(a, b + 1):
                cx = left + i
                if not 0 <= cx < cols:
                    continue
                ch = line[i]
                if ch == "=" and spin:
                    ch = "x"
                chars[cy][cx] = ch
                fgs[cy][cx] = SUB_PORT if ch == "o" else SUB_HULL
                if j and ch not in "=x":
                    bgs[cy][cx] = SUB_BG

    def draw_seabed_life(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        clock = self.clock
        for x0, base, height, phase, tone in self.kelp:
            colour = KELP[tone]
            amp = 1.0 + height * 0.12
            prev = 0
            for k in range(height):
                f = (k + 1) / height
                off = int(round(amp * f * f * math.sin(clock * 0.7 + phase - k * 0.3)))
                x, y = x0 + off, base - k
                if 0 <= x < cols and 0 <= y < rows:
                    if off > prev:
                        ch = "/"
                    elif off < prev:
                        ch = "\\"
                    else:
                        ch = ")" if k & 1 else "("
                    chars[y][x] = ch
                    fgs[y][x] = colour
                prev = off

        hidden = self.wormHide > 0
        for x, base, height, phase in self.worms:
            if hidden:
                height = 1
            for k in range(height):
                y = base - k
                if 0 <= y < rows:
                    tip = k == height - 1 and not hidden
                    if tip:
                        chars[y][x] = "*" if math.sin(clock * 1.1 + phase) > -0.3 else "o"
                    else:
                        chars[y][x] = "|"
                    fgs[y][x] = WORM_TIP if tip else WORM_STALK

        if self.vent is not None:
            vx, vy = self.vent
            glow = VENT_GLOW[1 if math.sin(clock * 2.3) > 0.2 else 0]
            if 0 <= vy + 1 < rows:
                for x in (vx, vx + 1):
                    if 0 <= x < cols:
                        bgs[vy + 1][x] = glow
                        fgs[vy + 1][x] = EMBERS[0]

        if self.crab is not None:
            left = int(self.crab[0])
            y = self.floorY[min(cols - 1, max(0, left + 3))] - 1
            walking = self.crab[1] != 0 and int(clock * 5) & 1
            if 0 <= y < rows:
                for i, ch in enumerate("'(oo)'" if walking else ",(oo),"):
                    if 0 <= left + i < cols:
                        chars[y][left + i] = ch
                        fgs[y][left + i] = CRAB

    def draw_angler(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        x, baseY, direction, _, flash = self.angler
        left = math.floor(x)
        top = math.floor(baseY + 1.2 * math.sin(self.clock * 0.3))
        beat = math.sin(self.clock * 2.0)
        level = 2 if beat > 0.5 else (1 if beat > -0.4 else 0)
        body = FLASH if flash > 0 else ANGLER_BODY
        lureX = lureY = None
        for j, (line, a, b) in enumerate(ANGLER_RIGHT if direction > 0 else ANGLER_LEFT):
            cy = top + j
            for i in range(a, b + 1):
                cx = left + i
                ch = line[i]
                if ch == "*":
                    lureX, lureY = cx, cy
                if not (0 <= cx < cols and 0 <= cy < rows):
                    continue
                if j >= 2:
                    bgs[cy][cx] = ANGLER_BG
                    chars[cy][cx] = ch
                elif ch == " ":
                    continue
                else:
                    chars[cy][cx] = ch
                if ch == "o":
                    fgs[cy][cx] = ANGLER_EYE
                elif ch == "v":
                    fgs[cy][cx] = ANGLER_TEETH
                else:
                    fgs[cy][cx] = body
        reach = 1 + level
        for dy, span in ((-1, reach - 1), (0, reach), (1, reach - 1)):
            cy = lureY + dy
            if not 0 <= cy < rows:
                continue
            for cx in range(lureX - span, lureX + span + 1):
                if 0 <= cx < cols and bgs[cy][cx] != ANGLER_BG:
                    bgs[cy][cx] = self.tint(bgs[cy][cx], TINT_LURE)
        if 0 <= lureX < cols and 0 <= lureY < rows:
            chars[lureY][lureX] = "*" if level else "+"
            fgs[lureY][lureX] = LURE[level]

    def draw_pings(self, chars, fgs):
        cols, rows = self.cols, self.rows
        for px, py, age, echo in self.pings:
            fade = age / (PING_LIFE / 2 if echo else PING_LIFE)
            radius = 0.5 + age * PING_SPEED
            colour = PING[min(2, int(fade * 3))]
            steps = max(10, int(TAU * radius * 1.2))
            skip = 2 if fade > 0.5 else 1
            for i in range(0, steps, skip):
                ang = TAU * i / steps
                ca, sa = math.cos(ang), math.sin(ang)
                x = math.floor(px + radius * ca)
                y = math.floor(py + radius * sa / 2)
                if 0 <= x < cols and 0 <= y < rows:
                    chars[y][x] = ring_char(ca, sa, fade)
                    fgs[y][x] = colour

    def features(self):
        return [
            (Jelly, "draw"),
            (self, "draw_angler"),
            (School, "draw"),
            (self, "draw_whale"),
            (self, "draw_sub"),
        ]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        self.update_water()
        cols, rows = self.cols, self.rows
        clock = self.clock
        chars = [row[:] for row in self.baseCh]
        fgs = [row[:] for row in self.baseFg]
        bgs = [row[:] for row in self.bg]

        if self.whale is not None:
            self.draw_whale(chars, fgs, bgs)
        if self.sub is not None and self.lightOn:
            self.draw_cone(bgs)

        floorY = self.floorY
        for x, y, _, _, kind in self.snow:
            cx, cy = int(x), int(y)
            if 0 <= cx < cols and 0 <= cy < floorY[cx]:
                chars[cy][cx] = ".'.,:"[kind]
                fgs[cy][cx] = SNOW[kind & 1]

        self.draw_seabed_life(chars, fgs, bgs)
        for school in self.schools:
            school.draw(chars, fgs, cols, rows)
        if self.sub is not None:
            self.draw_sub(chars, fgs, bgs)

        for x, y, _, age, life, _, ember, big in self.bubbles:
            cx, cy = math.floor(x), math.floor(y)
            if not (0 <= cx < cols and 0 <= cy < rows):
                continue
            if ember:
                fade = age / life
                chars[cy][cx] = "'" if fade < 0.4 else (":" if fade < 0.7 else ".")
                fgs[cy][cx] = EMBERS[min(2, int(fade * 3))]
            else:
                chars[cy][cx] = "." if age < 0.5 else ("O" if big and age > 1.6 else "o")
                fgs[cy][cx] = BUBBLES[1 if age > life * 0.7 else 0]

        if self.angler is not None:
            self.draw_angler(chars, fgs, bgs)
        for jelly in self.jellies:
            jelly.draw(chars, fgs, bgs, cols, floorY, clock)
        self.draw_pings(chars, fgs)

        if self.labelTime > 0:
            text = "depth " + DEPTH_NAMES[self.depthIndex]
            if len(text) + 2 <= cols:
                for i, ch in enumerate(text):
                    chars[0][1 + i] = ch
                    fgs[0][1 + i] = LABEL
        return chars, fgs, bgs

    def key(self, key):
        if key == "up":
            self.set_depth(self.depthIndex - 1)
        elif key == "down":
            self.set_depth(self.depthIndex + 1)
        elif key == " ":
            self.add_ping()
        elif key == "w":
            self.call_whale()
        elif key == "s":
            if self.sub is None:
                self.call_sub()
            else:
                self.lightOn = not self.lightOn

    def click(self, col, row, button):
        col = max(0, min(self.cols - 1, col))
        row = max(0, min(self.rows - 1, row))
        if button != 1:
            self.add_ping(col + 0.5, row + 0.5)
        elif row >= self.floorY[col]:
            self.burst(col + 0.5, row + 0.5, 14)
        else:
            self.add_jelly(col + 0.5, row - 1.0)
            self.burst(col + 0.5, row + 1.5, 3)


SCENE = DeepSea
