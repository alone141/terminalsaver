"""Dogfight: two sides' propeller fighters fight over a coast, and the fight never ends.

Blue comes from the left, Red from the right; both are invented. The planes
steer for themselves: each picks a target, turns onto its tail, fires when it
has a shot, and breaks when someone is behind it. A plane that is hit trails
smoke, then burns and goes down; the pilot may get out under a parachute, and
the winner sometimes flies a victory loop. Fresh fighters keep arriving, so the
sky is never empty, and the luck of the fight drifts from one side to the other.

Blue's guns on the land and Red's ships on the water put flak up at whatever
enemy comes over them. Every so often something more happens: a bomber raid
from either side, a fresh flight of five, a pair of aces, a weather front, or
the light moving on through day, dusk and dawn. `history` holds the recent ones
so they do not repeat straight away; the Windows screensaver keeps it on disk.

Left click bursts a flak shell there, right click calls in another fighter, e or
space makes the next thing happen now, n starts over with a new sky.
"""

import math
import random

from engine import Scene, mix, rgb, shade

TAU = math.tau
GRAVITY = 26.0
FADE_SECONDS = 1.5
FADE_STEPS = 12
AVOID = 3  # an event does not come back within this many
HISTORY = 6
EVENTS = ("raid_blue", "raid_red", "wave_blue", "wave_red", "aces", "front", "light")
LIGHTS = ("day", "dusk", "dawn")
WANT_ROWS = 96  # this scene asks the screensaver for a finer grid than the usual 54 rows
TURN = 1.9  # radians a second a fighter can turn
# Distances and speeds below are for a 54-row screen; the scene scales them by rows / 54.
CRUISE = 30.0  # columns a second
TRACER_SPEED = 115.0
RANGE = 42.0
CONE = 0.34
SCROLL = 4.0  # columns a second the coast slides by
MAX_SHOTS = 90
MAX_PARTICLES = 420  # twice this on a fine grid
MAX_BLASTS = 16

# sky at the top, sky at the horizon, light, sun height (0 top of sky .. 1 horizon)
MOODS = {
    "day": (rgb(58, 112, 190), rgb(170, 206, 232), 1.0, 0.22),
    "dawn": (rgb(74, 96, 150), rgb(244, 188, 140), 0.92, 0.8),
    "dusk": (rgb(52, 54, 104), rgb(232, 132, 84), 0.82, 0.86),
    "grey": (rgb(112, 122, 134), rgb(176, 182, 186), 0.85, 0.3),
}
SUN = rgb(255, 244, 200)
CLOUD = rgb(244, 246, 248)
SEA = rgb(44, 92, 140)
SEA_LIT = rgb(110, 160, 200)
SAND = rgb(206, 190, 138)
LANDS = [rgb(86, 128, 70), rgb(110, 142, 74), rgb(150, 150, 84), rgb(72, 110, 66)]
BLUE = rgb(70, 110, 190)
RED = rgb(196, 62, 52)
BOMBER = rgb(84, 104, 130)
WHITE = rgb(240, 240, 234)
GLASS = rgb(170, 214, 232)
GOLD = rgb(250, 210, 80)
SKIN = rgb(220, 184, 148)
SMOKE = rgb(60, 60, 64)
VAPOUR = rgb(236, 240, 244)
FIRE = [rgb(255, 236, 140), rgb(250, 156, 44), rgb(200, 66, 30)]
TRACER = rgb(255, 236, 130)
GUN = rgb(74, 84, 62)
HULL = rgb(168, 174, 182)
DARK = rgb(34, 38, 40)

MIRROR = str.maketrans("/\\()<>", "\\/)(><")

# H fuselage, w wing, T tail, W canopy, S a white band, P propeller.
# The small set is for a coarse grid: flying right, right and up, up, right and down, down.
FIGHTER = {
    "E": [" T  W  ", "HHHwwHP"],
    "NE": ["    HP", " HwwH ", "TH    "],
    "N": [" P ", " H ", "wHw", " H ", " T "],
    "SE": ["TH    ", " HwwH ", "    HP"],
    "S": [" T ", " H ", "wHw", " H ", " P "],
}
BOMBER_ART = ["  T       WW    ", "HHHHHHHHHHHHHHHP", "    PwwwwwwP    "]
CHUTE_ART = ["/WWW\\", " \\|/ ", "  o  "]
GUN_ART = [" / ", "GGG"]
SHIP_ART = ["   R     ", "   |/    ", " DDDDDD  ", "SSSSSSSSS"]

# The large set is for a fine grid: a quarter turn in five drawings, east round to north.
# East is seen from the side; the rest bank over and show their wings. The other eleven
# headings are these turned over top to bottom or left to right.
FIGHTER_BIG = [
    [
        " TT     WWW     ",
        "TTTHSSHHHHHHHHHP",
        "   HHHwwwwwwHH  ",
        "      wwwww     ",
    ],
    [
        "       ww        ",
        "       www  WHHHP",
        " T    HHHHHHHH   ",
        "TTTSHHHHwww      ",
        "  TT     www     ",
        "          ww     ",
    ],
    [
        "   ww        HP",
        "    www   HHWW ",
        "     wwwHHHH   ",
        "     HHHHwww   ",
        "  TSHH    www  ",
        " TTT       ww  ",
        "  T            ",
    ],
    [
        "         PP   ",
        " ww      HH   ",
        " wwww   WW    ",
        "   wwwwHHH    ",
        "      HHHwwww ",
        "     HH   wwww",
        "    SS      ww",
        "  TTHHT       ",
        "    TT        ",
    ],
    [
        "      PP      ",
        "      HH      ",
        "      WW      ",
        "wwwwwwHHwwwwww",
        "wwwwwwHHwwwwww",
        "      HH      ",
        "      SS      ",
        "    TTHHTT    ",
        "      TT      ",
    ],
]
BOMBER_BIG = [
    "  TT                   WWW    ",
    " TTT      HHHHHHHHHHHHHHHHHH  ",
    "HHHHHSSHHHHHHHHHHHHHHHHHHHHHHW",
    "   HHHHHHHHHwwwwwwwwwwwPHHHH  ",
    "            wwwwwwwwwP        ",
]
CHUTE_BIG = [" /WWWWW\\ ", "/WWWWWWW\\", " \\  |  / ", "  \\ | /  ", "    o    "]
GUN_BIG = ["    //  ", "   //   ", " GGGGGG ", "GGGGGGGG"]
SHIP_BIG = [
    "        R        ",
    "        |   /    ",
    "     DD |  /  DD ",
    "   DDDDDDDDDDDD  ",
    "SSSSSSSSSSSSSSSSS",
    " SSSSSSSSSSSSSSS ",
]


def build(art, palette, flip=False):
    """Cells of one drawing, measured from its middle: (dx, dy, character, foreground, background or None)."""
    width = max(len(line) for line in art)
    cells = []
    for i, line in enumerate(art):
        line = line.ljust(width)
        if flip:
            line = line[::-1]
        for dx, letter in enumerate(line):
            if letter == " ":
                continue
            ch, fg, bg = palette.get(letter) or (letter, palette["*"], None)
            cells.append((dx - width // 2, i - len(art) // 2, ch.translate(MIRROR) if flip else ch, fg, bg))
    return cells


def headings(art, palette):
    """The eight small drawings of a plane, indexed by heading: east, north-east, north and so on round."""
    return [
        build(art["E"], palette), build(art["NE"], palette), build(art["N"], palette), build(art["NE"], palette, True),
        build(art["E"], palette, True), build(art["SE"], palette, True), build(art["S"], palette), build(art["SE"], palette),
    ]


def headings_big(art, palette):
    """The sixteen large drawings of a plane, indexed by heading from east round through north."""
    up = [build(a, palette) for a in art]  # east .. north
    upWest = [build(a, palette, True) for a in art]  # west .. north
    down = [build(a[::-1], palette) for a in art]  # east .. south
    downWest = [build(a[::-1], palette, True) for a in art]  # west .. south
    return up + upWest[3:0:-1] + upWest[:1] + downWest[1:4] + down[4:0:-1]


def wrap(angle):
    """An angle folded into -pi..pi."""
    return (angle + math.pi) % TAU - math.pi


class Dim(dict):
    """Colour -> the same colour at a fixed brightness, worked out once per colour."""

    def __init__(self, k):
        super().__init__()
        self.k = k

    def __missing__(self, colour):
        value = self[colour] = shade(colour, self.k)
        return value


class Plane:
    """One aircraft. th is its heading in radians: 0 east, a quarter turn is straight up."""

    def __init__(self, sky, side, x, y, th, kind="fighter"):
        self.sky, self.side, self.kind = sky, side, kind
        self.x, self.y, self.th = float(x), float(y), th % TAU
        self.speed = (CRUISE if kind == "fighter" else 16.0) * sky.u
        self.hp = 3 if kind == "fighter" else 6
        self.state = "fly"  # fly, cruise, form, leave, fall
        self.course = th  # for cruise: the heading to hold
        self.level = float(y)  # for cruise: the height to hold
        self.slot = None  # for form: (leader, columns behind, rows below)
        self.target = None
        self.retarget = 0.0
        self.cool = sky.rng.uniform(1.0, 3.0)
        self.burst = 0
        self.burstCool = 0.0
        self.jink = sky.rng.uniform(0.0, 3.0)
        self.jinkDir = sky.rng.choice((-1, 1))
        self.limp = None  # seconds until a smoking plane gives up and goes home
        self.roll = 0.0  # radians of loop still to fly
        self.rollDir = 1.0
        self.dropAt = None  # for a bomber: the column where it lets go
        self.fuel = sky.rng.uniform(55.0, 110.0)  # seconds of fighting before it must turn for home
        self.ace = False
        self.trail = 0.0

    def flying(self):
        return self.state != "fall"

    def draw(self, chars, fgs, bgs):
        cols, rows = len(chars[0]), len(chars)
        look = self.sky.sprites[self.kind][self.side]
        if self.kind == "bomber":
            cells = look[0 if math.cos(self.th) >= 0 else 1]
        else:
            count = len(look)
            cells = look[int(self.th / (TAU / count) + 0.5) % count]
        left, top = int(self.x), int(self.y)
        gold = self.sky.gold
        blade = "+x"[int(self.sky.clock * 14) % 2]
        for dx, dy, ch, fg, bg in cells:
            x, y = left + dx, top + dy
            if 0 <= x < cols and 0 <= y < rows:
                if ch == "+":
                    ch, fg = blade, (gold if self.ace else fg)
                chars[y][x] = ch
                fgs[y][x] = fg
                if bg is not None:
                    bgs[y][x] = bg


class Dogfight(Scene):
    name = "dogfight"
    keys = "click flak  rclick send fighter  e next event  n new sky"
    wantRows = WANT_ROWS

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.clock = 0.0
        self.history = []  # events already played, oldest first
        self.started = False
        self.guns = []
        self.gunArt = [[], []]
        self.base = None
        self.layoutSeed = rng.random()
        self.dims = [Dim(i / FADE_STEPS) for i in range(FADE_STEPS)]
        self.startMood = "day"
        self.mood = MOODS["day"]
        self.sprites = {}
        self.gold = GOLD
        self.scroll = 0.0
        self.u = 1.0  # how much bigger than a 54-row screen everything is
        self.fine = False
        self.maxPlanes = 14
        self.tones = {}
        self.reset()

    def reset(self):
        self.phase = "fight"
        self.fade = 0.0
        self.planes = []
        self.shots = []
        self.particles = []
        self.blasts = []  # [x, y, age, size, kind]
        self.flak = []  # shells on their way up: [x, y, seconds left, the plane aimed at]
        self.chutes = []
        self.wrecks = []  # fires on the ground: [place along the coast, row, seconds left]
        self.bombing = []
        self.firing = True
        self.bias = self.biasAim = 0.5  # chance a telling burst goes Blue's way; it drifts
        self.biasCool = 0.0
        self.want = [4, 4]  # fighters each side tries to keep in the sky
        self.reinforce = 2.0
        self.eventCool = self.rng.uniform(8.0, 14.0)
        self.front = 0.0  # seconds the weather front still has to arrive
        self.frontCool = 0.0
        self.clearIn = 0.0  # seconds until the grey of a front lifts
        self.moodFrom = self.moodTo = None
        self.moodT = self.moodSpan = self.moodDue = 0.0

    # ---- layout and the still parts

    def resize(self, cols, rows):
        if (cols, rows) == (self.cols, self.rows) and self.base is not None:
            return
        self.cols, self.rows = cols, rows
        self.guns = []
        self.big = cols >= 50 and rows >= 16
        self.groundRows = max(2, rows // 9) if rows >= 8 else 0
        self.groundTop = rows - self.groundRows
        u = self.u = max(0.6, min(2.4, rows / 54.0))
        self.fine = u >= 1.4  # room for the large drawings
        self.maxPlanes = 20 if self.fine else 14
        self.floorY = self.groundTop - 3 * u  # as low as a pilot will fly
        self.middle = max(2.0, self.groundTop * 0.45)
        rng = random.Random(self.layoutSeed)
        # clouds: [x, row, [(offset, width) per row], speed, near]
        self.clouds = []
        for i in range(max(3, int(cols / (20 * u)))):
            near = i % 3 == 0
            wide = int((rng.randint(10, 26) + (8 if near else 0)) * u)
            shape = self.cloud_shape(rng, wide, int((rng.randint(3, 4) + (1 if near else 0)) * u))
            y = rng.randint(1, max(2, self.groundTop - int(6 * u)))
            self.clouds.append([rng.uniform(-20, cols), y, shape, rng.uniform(1.5, 3.0) * (2.2 if near else 1.0) * u, near])
        self.start_sky(not self.started)

    def start_sky(self, fresh):
        """Set the sky up with the fight already going; a fresh one gets a new time of day."""
        rng = self.rng
        if fresh:
            self.started = True
            self.startMood = rng.choice(("day", "day", "dawn", "dusk", "grey"))
        self.reset()
        self.light = LIGHTS.index(self.startMood) if self.startMood in LIGHTS else 0
        self.clouds = [c for c in self.clouds if len(c) == 5]  # a front's cloud goes with the old sky
        self.mood = MOODS[self.startMood]
        self.refresh()
        if self.big:
            for side in (0, 1):
                for _ in range(5 if self.fine else 4):
                    x = rng.uniform(0.12, 0.88) * self.cols
                    y = rng.uniform(3 * self.u, max(4.0 * self.u, self.floorY - 5 * self.u))
                    self.planes.append(Plane(self, side, x, y, rng.uniform(0, TAU)))

    def cloud_shape(self, rng, wide, tall):
        """Rows of a cumulus as (offset, width): a few domes heaped side by side on a flat base."""
        tall = max(3, tall)
        body = tall - 1
        domes = []  # (middle, half width, height in rows)
        for i in range(rng.randint(2, 4)):
            half = wide * rng.uniform(0.16, 0.3)
            domes.append((rng.uniform(half, wide - half), half, rng.uniform(0.55, 1.0) * body))
        tallest = max(range(len(domes)), key=lambda i: domes[i][2])
        domes[tallest] = (domes[tallest][0], domes[tallest][1], float(body))
        shape = []
        for r in range(body):
            up = body - r - 0.5  # rows above the base
            left, right = wide, 0.0
            for middle, half, height in domes:
                if up < height:
                    reach = half * math.sqrt(1.0 - (up / height) ** 2)
                    left, right = min(left, middle - reach), max(right, middle + reach)
            shape.append((max(0, int(left)), max(3, int(right - left))))
        shape[-1] = (0, wide)
        inset = max(2, wide // 9)
        shape.append((rng.randint(inset, inset * 2), max(3, wide - rng.randint(inset * 3, inset * 4))))
        return shape

    def place_guns(self, k):
        """Blue's guns on the land and Red's ships on the water, spaced along the coast."""
        self.gunArt = [
            build(GUN_BIG if self.fine else GUN_ART, {"*": shade(DARK, k), "G": (" ", 0, shade(GUN, k))}),
            build(SHIP_BIG if self.fine else SHIP_ART, {"*": shade(DARK, k), "R": (" ", 0, shade(RED, k)), "D": (" ", 0, shade(HULL, k * 0.62)), "S": (" ", 0, shade(HULL, k))}),
        ]
        if self.guns or not self.big:
            return
        rng = random.Random(self.layoutSeed + 1)
        dry, length = self.ring[0][3], self.ringLength
        low = self.ring[min(2 if self.fine else 1, self.groundRows - 1)][3]
        clear, step = (11, 12) if self.fine else (6, 7)
        for i in range(5):
            spot = int(length * (i + 0.5) / 5) + rng.randint(-6, 6)
            for off in (0, step, -step, step * 2, -step * 2, step * 3, -step * 3):
                at = (spot + off) % length
                if all(dry[(at + d) % length] for d in range(-clear // 2, clear // 2 + 1)):
                    self.guns.append([at, 0, rng.uniform(0, 2), 0])
                    break
                if not any(dry[(at + d) % length] or low[(at + d) % length] for d in range(-clear, clear + 1)):
                    self.guns.append([at, 1, rng.uniform(0, 2), 0])
                    break

    def flight(self, side, count):
        """Bring a flight on in a vee, cruising toward the other side of the sky."""
        east = side == 0
        u = self.u
        height = self.middle + (2 if east else -4) * u
        lead = None
        for i in range(count):
            back, down = (i + 1) // 2 * 10 * u, ((i + 1) // 2) * (2.5 if i % 2 else -2.5) * u
            x = (-8.0 * u - back) if east else (self.cols + 8.0 * u + back)
            plane = Plane(self, side, x, height + down, 0.0 if east else math.pi)
            plane.state = "cruise"
            plane.level = height + down
            plane.speed = CRUISE * 0.6 * u
            if lead is None:
                lead = plane
                plane.ace = True
            self.planes.append(plane)

    def refresh(self):
        """Rebuild everything that depends on the light: sprites and the still sky."""
        k = self.mood[2]
        self.gold = shade(GOLD, k)

        def palette(body):
            return {
                "*": shade(WHITE, k),
                "H": (" ", 0, shade(body, k)),
                "w": (" ", 0, shade(body, k * 0.62)),
                "T": (" ", 0, shade(body, k * 1.25)),
                "W": (" ", 0, shade(GLASS, k)),
                "S": (" ", 0, shade(WHITE, k)),
                "P": ("+", shade(WHITE, k), None),
                "o": ("o", shade(SKIN, k), None),
            }

        heavy = BOMBER_BIG if self.fine else BOMBER_ART
        self.sprites = {
            "fighter": [headings_big(FIGHTER_BIG, palette(c)) if self.fine else headings(FIGHTER, palette(c)) for c in (BLUE, RED)],
            "bomber": [[build(heavy, palette(c)), build(heavy, palette(c), True)] for c in (BOMBER, RED)],
        }
        self.chuteArt = build(CHUTE_BIG if self.fine else CHUTE_ART, palette(WHITE))
        self.tones = {}
        self.cloudFar = None
        self.build_base()

    def build_base(self):
        cols, rows = self.cols, self.rows
        rng = random.Random(self.layoutSeed)
        top, low, k, sunAt = self.mood
        sky = max(1, self.groundTop)
        bgs = []
        for y in range(rows):
            bgs.append([mix(top, low, min(y, sky - 1) / max(1, sky - 1))] * cols)
        self.skyRow = [row[0] for row in bgs] if cols else [0] * rows
        if self.big:
            sx, sy, ry = int(cols * 0.78), int(sky * sunAt), max(1, rows // 22)
            self.sunX = sx
            sun = shade(SUN, min(1.0, k + 0.1))
            for y in range(max(0, sy - ry * 4), min(sky, sy + ry * 4 + 1)):
                for x in range(max(0, sx - ry * 8), min(cols, sx + ry * 8 + 1)):
                    d = math.hypot((x - sx) / (ry * 2 + 0.5), (y - sy) / (ry + 0.3))
                    if d <= 1:
                        bgs[y][x] = mix(sun, bgs[y][x], 0.08)
                    elif d < 3.6:
                        bgs[y][x] = mix(bgs[y][x], sun, 0.42 * (int((3.6 - d) / 2.6 * 5) / 5) ** 1.6)
        self.base = bgs
        self.cloudTones = {}
        self.cloudShade = mix(top, shade(rgb(120, 130, 150), k), 0.5)
        self.cloudFar = mix(low, shade(CLOUD, k), 0.55)
        self.cloudNear = shade(CLOUD, k)
        # the coast far below, as a strip longer than the screen that slides past
        length = self.ringLength = max(8, cols * 2)
        self.ring = []
        sea, lit = shade(SEA, k), shade(SEA_LIT, k)
        self.glint = [mix(sea, shade(SUN, k), 0.3 + 0.2 * i) for i in range(3)]
        surf = shade(WHITE, k)
        phase = rng.uniform(0, TAU)

        shores = [math.sin(x * TAU / length * 2 + phase) + 0.4 * math.sin(x * TAU / length * 7) for x in range(length)]

        slope = min(0.12, 0.72 / max(1, self.groundRows))  # the shore runs out toward the eye
        plot = max(4, int(7 * self.u))
        deep = max(1, int(self.u + 0.5))
        for r in range(self.groundRows):
            chars, fgs, row, dry = [], [], [], []
            haze = 0.34 * max(0.0, 1.0 - 3.5 * r / self.groundRows)  # the far edge pales toward the horizon
            for x in range(length):
                shore = shores[x]
                land = shore > 0.1 - r * slope
                dry.append(land)
                if land:
                    field = LANDS[(x // plot + (r // deep) * 3 + int(shore * 3)) % len(LANDS)]
                    edge = shore < 0.22 - r * slope
                    row.append(mix(shade(SAND if edge else field, k * (0.8 + 0.2 * r / max(1, self.groundRows))), low, haze))
                    chars.append("'" if not edge and (x * 5 + r * 3) % 11 == 0 else " ")
                    fgs.append(shade(row[-1], 0.75))
                else:
                    breaking = shores[x - 1] > 0.1 - r * slope or shores[(x + 1) % length] > 0.1 - r * slope
                    row.append(mix(mix(sea, lit, 0.35) if breaking else sea, low, haze))
                    chars.append("~" if breaking or (x * 3 + r * 7) % 13 == 0 else " ")
                    fgs.append(surf if breaking else lit)
            self.ring.append((chars, fgs, row, dry))
        self.place_guns(k)

    def set_mood(self, name, seconds):
        self.moodFrom, self.moodTo = self.mood, MOODS[name]
        self.moodT, self.moodSpan, self.moodDue = 0.0, max(0.1, seconds), 0.0

    def step_mood(self, dt):
        if self.moodTo is None:
            return
        self.moodT += dt
        self.moodDue -= dt
        t = min(1.0, self.moodT / self.moodSpan)
        if t < 1.0 and self.moodDue > 0:
            return
        self.moodDue = 0.4  # the still sky is rebuilt a few times a second, not every frame
        a, b = self.moodFrom, self.moodTo
        self.mood = (mix(a[0], b[0], t), mix(a[1], b[1], t), a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t)
        if t >= 1.0:
            self.moodTo = None
        self.refresh()

    # ---- orders

    def fighters(self, side):
        return [p for p in self.planes if p.side == side and p.kind == "fighter" and p.state in ("fly", "form", "cruise")]

    def event(self):
        """Something more than the usual fight; never one of the last few again."""
        rng = self.rng
        recent = self.history[-AVOID:]
        name = rng.choice([e for e in EVENTS if e not in recent] or list(EVENTS))
        self.history.append(name)
        del self.history[:-HISTORY]
        room = self.maxPlanes - len(self.planes)
        if name in ("raid_blue", "raid_red"):
            if room >= 0:
                self.bombers(0 if name == "raid_blue" else 1)
        elif name in ("wave_blue", "wave_red"):
            if room >= 2:
                self.flight(0 if name == "wave_blue" else 1, min(5, room))
        elif name == "aces":
            for side in (0, 1) if room >= 2 else ():
                plane = self.add_fighter(side)
                plane.ace = True
                plane.hp = 6
        elif name == "front":
            self.front = 12.0
            self.clearIn = 40.0
            self.set_mood("grey", 9.0)
        else:
            self.light = (self.light + 1) % len(LIGHTS)
            self.clearIn = 0.0
            self.set_mood(LIGHTS[self.light], 18.0)

    def puff(self, x, y, count, kind, life=1.0):
        rng = self.rng
        for _ in range(count):
            if len(self.particles) >= MAX_PARTICLES * (2 if self.fine else 1):
                del self.particles[0]
            u = self.u
            if kind == "spark":
                self.particles.append([x, y, rng.uniform(-10, 10) * u, rng.uniform(-5, 5) * u, rng.uniform(0.2, 0.5), kind])
            else:
                self.particles.append([x + rng.uniform(-0.6, 0.6) * u, y + rng.uniform(-0.3, 0.3) * u, -SCROLL * 0.3 * u, rng.uniform(-0.3, 0.3) * u, life * rng.uniform(0.7, 1.2), kind])

    def blast(self, x, y, size, kind="fire"):
        if len(self.blasts) < MAX_BLASTS:
            self.blasts.append([int(x), int(y), 0.0, size * self.u, kind])
        self.puff(x, y, 3 + size * 2, "smoke", 2.0)

    def hit(self, plane, shooter=None):
        """Put a burst into a plane: smoke first, then it burns and goes down."""
        if not plane.flying():
            return
        self.puff(plane.x, plane.y, 5, "spark")
        plane.hp -= 1
        if plane.hp <= 0:
            plane.state = "fall"
            plane.target = None
            self.blast(plane.x, plane.y, 1)
            if self.rng.random() < 0.7 and len(self.chutes) < 12:
                self.chutes.append([plane.x, plane.y - self.u, self.rng.uniform(0, 6)])
            if shooter is not None and shooter.flying() and shooter.y > self.groundTop * 0.4 and self.rng.random() < 0.3:
                shooter.roll = TAU  # a loop for the kill
                shooter.rollDir = 1.0 if math.cos(shooter.th) >= 0 else -1.0
        elif plane.hp == 1 and plane.limp is None and plane.kind == "fighter":
            plane.limp = self.rng.uniform(8.0, 14.0)

    def shot(self, x, y, tx, ty):
        """A streak of tracer from one point to another; returns the seconds it takes."""
        t = max(0.08, math.hypot(tx - x, (ty - y) * 2) / (TRACER_SPEED * self.u))
        if len(self.shots) < MAX_SHOTS:
            self.shots.append([x, y, (tx - x) / t, (ty - y) / t, t])
        return t

    def tracer(self, plane, tx, ty):
        self.shot(plane.x, plane.y, tx, ty)

    def add_fighter(self, side):
        u = self.u
        y = self.rng.uniform(3 * u, max(4.0 * u, self.floorY - 4 * u))
        plane = Plane(self, side, -8.0 * u if side == 0 else self.cols + 8.0 * u, y, 0.0 if side == 0 else math.pi)
        self.planes.append(plane)
        return plane

    def bombers(self, side):
        east = side == 0
        for i in range(3):
            reach = (18.0 + i * 19) * self.u
            x = -reach if east else self.cols + reach
            plane = Plane(self, side, x, self.middle + ((i % 2) * 5 - 1) * self.u, 0.0 if east else math.pi, "bomber")
            plane.state = "cruise"
            plane.level = plane.y
            plane.dropAt = self.cols * (self.rng.uniform(0.4, 0.7) if east else self.rng.uniform(0.3, 0.6))
            self.planes.append(plane)

    # ---- one step

    def step(self, dt):
        self.clock += dt
        if self.base is None:
            return
        rng = self.rng
        self.step_mood(dt)
        self.scroll = (self.scroll + SCROLL * self.u * dt) % max(1, self.ringLength)
        if self.phase == "fadeout":
            self.fade -= dt / FADE_SECONDS
            if self.fade <= 0:
                self.start_sky(True)
                return
        elif self.fade < 1.0:
            self.fade = min(1.0, self.fade + dt / FADE_SECONDS)
        if self.big:
            self.eventCool -= dt
            if self.eventCool <= 0:
                self.eventCool = rng.uniform(14.0, 24.0)
                self.event()
            self.reinforce -= dt
            if self.reinforce <= 0:
                self.reinforce = rng.uniform(1.5, 3.0)
                for side in (0, 1):
                    have = len(self.fighters(side))
                    if have < self.want[side] and len(self.planes) < self.maxPlanes:
                        self.add_fighter(side)
                        if not have:
                            self.add_fighter(side)  # nobody left up there: send a pair
            self.biasCool -= dt
            if self.biasCool <= 0:
                # the luck of the fight swings, and so does how many each side can put up
                self.biasCool = rng.uniform(15.0, 30.0)
                self.biasAim = rng.uniform(0.2, 0.8)
                top = 7 if self.fine else 5
                self.want = [rng.randint(3, top), rng.randint(3, top)]
            self.bias += (self.biasAim - self.bias) * min(1.0, dt * 0.3)
            if self.clearIn > 0:
                self.clearIn -= dt
                if self.clearIn <= 0:
                    self.set_mood(LIGHTS[self.light], 14.0)
        self.step_planes(dt)
        self.step_air(dt)

    def desire(self, plane, dt):
        """The heading this plane wants right now."""
        cols, u = self.cols, self.u
        east = math.cos(plane.th) >= 0
        if plane.roll > 0:
            plane.roll -= TURN * dt
            return plane.th + plane.rollDir  # keep pulling: a loop, up and over
        if plane.state == "cruise":
            ahead = 22.0 * u if math.cos(plane.course) >= 0 else -22.0 * u
            return math.atan2(-(plane.level - plane.y) * 2, ahead)
        if plane.state == "form":
            lead, back, down = plane.slot
            if lead not in self.planes or not lead.flying():
                plane.state = "leave"
            else:
                way = 1.0 if math.cos(lead.th) >= 0 else -1.0
                tx, ty = lead.x - way * back + way * 16, lead.y + down
                gap = (lead.x - way * back - plane.x) * way
                plane.speed = lead.speed + max(-8.0, min(12.0, gap * 1.5))
                return math.atan2(-(ty - plane.y) * 2, tx - plane.x)
        if plane.state == "leave":
            home = math.pi if plane.side == 0 else 0.0
            if plane.y > self.floorY - 3 * u:
                return home + (-0.5 if plane.side == 0 else 0.5)
            return home
        # keep out of the sea and inside the sky
        if plane.y > self.floorY - 4.0 * u:
            return 0.8 if east else math.pi - 0.8
        if plane.y < 2.5 * u:
            return -0.6 if east else math.pi + 0.6
        if plane.x < 5 * u:
            return 0.0
        if plane.x > cols - 5 * u:
            return math.pi
        plane.jink -= dt
        if plane.jink <= -1.6:
            plane.jink = 1.6
            plane.jinkDir = self.rng.choice((-1, 1))
        for foe in self.planes:
            if foe.target is plane and foe.flying() and math.hypot(foe.x - plane.x, (foe.y - plane.y) * 2) < 22 * u:
                if plane.jink > 0:
                    return plane.th + plane.jinkDir * 1.3  # break hard, then run straight a moment
                break
        target = plane.target
        if target is not None:
            lead = math.hypot(target.x - plane.x, (target.y - plane.y) * 2) / (TRACER_SPEED * u)
            ax = target.x + target.speed * math.cos(target.th) * lead
            ay = target.y - target.speed * math.sin(target.th) * lead * 0.5
            return math.atan2(-(ay - plane.y) * 2, ax - plane.x)
        return math.atan2(-(self.middle - plane.y) * 2, cols / 2 - plane.x) + math.sin(self.clock + plane.jink) * 0.6

    def step_planes(self, dt):
        rng = self.rng
        cols, u = self.cols, self.u
        for plane in self.planes[:]:
            if plane.state == "fall":
                plane.th = (plane.th + max(-1.4 * dt, min(1.4 * dt, wrap(-math.pi / 2 - plane.th)))) % TAU
                plane.x += 18.0 * u * math.cos(plane.th) * dt
                plane.y += (5.0 + 9.0 * abs(math.sin(plane.th))) * u * dt
                self.puff(plane.x, plane.y, 2, "fire", 0.5)
                self.puff(plane.x, plane.y - 0.5 * u, 1, "smoke", 3.0)
                if plane.y >= self.groundTop:
                    self.planes.remove(plane)
                    self.blast(plane.x, self.groundTop, 2)
                    place = int(plane.x + self.scroll) % self.ringLength
                    if self.groundRows and self.ring[0][3][place]:
                        self.wrecks.append([place, self.groundTop, 18.0])  # it burns on land; the sea just closes over it
                continue
            turn = TURN if plane.kind == "fighter" else 0.5
            want = wrap(self.desire(plane, dt) - plane.th)
            plane.th = (plane.th + max(-turn * dt, min(turn * dt, want))) % TAU
            speed = plane.speed - 7.0 * u * math.sin(plane.th)
            plane.x += speed * math.cos(plane.th) * dt
            plane.y = min(plane.y - speed * math.sin(plane.th) * dt * 0.5, self.groundTop - 2.0 * u)
            if plane.state in ("leave", "cruise", "form") and not -70 * u < plane.x < cols + 70 * u:
                self.planes.remove(plane)
                continue
            if plane.state == "cruise":
                if plane.kind == "fighter" and cols * 0.12 < plane.x < cols * 0.88:
                    plane.state = "fly"  # the flight breaks up and goes in
                    plane.speed = CRUISE * u
                elif plane.dropAt is not None and (plane.x - plane.dropAt) * math.cos(plane.th) > 0:
                    plane.dropAt = None
                    way = 1.0 if math.cos(plane.th) >= 0 else -1.0
                    for i in range(4):
                        self.bombing.append([plane.x - way * i * 2 * u, plane.y + u, way * (6.0 - i) * u, 0.0])
            # the thin trail every wing leaves, and the thick one from a damaged engine
            plane.trail -= dt
            if plane.trail <= 0:
                plane.trail = 0.07 / u
                if plane.hp <= (1 if plane.kind == "fighter" else 3):
                    self.puff(plane.x, plane.y, 1, "smoke", 2.6)
                elif plane.kind == "fighter" and abs(want) > 0.5:
                    self.puff(plane.x, plane.y, 1, "vapour", 0.7)
            if plane.state == "fly":
                plane.fuel -= dt
                if plane.fuel <= 0:
                    plane.state = "leave"
            if plane.limp is not None and plane.state == "fly":
                plane.limp -= dt
                if plane.limp <= 0:
                    plane.state = "leave"
            if plane.kind != "fighter" or plane.state != "fly":
                continue
            plane.retarget -= dt
            target = plane.target
            if target is None or not target.flying() or target not in self.planes or plane.retarget <= 0:
                plane.retarget = rng.uniform(1.5, 3.0)
                foes = [p for p in self.planes if p.side != plane.side and p.flying() and -4 * u < p.x < cols + 4 * u]
                heavy = [p for p in foes if p.kind == "bomber"]
                if heavy and rng.random() < 0.75:
                    foes = heavy
                plane.target = min(foes, key=lambda p: abs(p.x - plane.x) + abs(p.y - plane.y) * 2 + rng.random() * 12 * u) if foes else None
                target = plane.target
            plane.cool -= dt
            if plane.burst > 0:
                plane.burstCool -= dt
                if plane.burstCool <= 0 and target is not None:
                    plane.burstCool = 0.07
                    plane.burst -= 1
                    self.tracer(plane, plane.x + 40 * u * math.cos(plane.th) + rng.uniform(-1, 1) * u, plane.y - 20 * u * math.sin(plane.th) + rng.uniform(-0.6, 0.6) * u)
            elif target is not None and self.firing and plane.cool <= 0:
                dx, dy = target.x - plane.x, -(target.y - plane.y) * 2
                if math.hypot(dx, dy) < RANGE * u and abs(wrap(math.atan2(dy, dx) - plane.th)) < CONE:
                    plane.cool = rng.uniform(1.0, 2.2)
                    plane.burst = 5
                    luck = self.bias if plane.side == 0 else 1.0 - self.bias
                    if rng.random() < 0.25 + 0.5 * luck:
                        self.hit(target, plane)

    def step_air(self, dt):
        rng = self.rng
        cols, u = self.cols, self.u
        for shot in self.shots:
            shot[0] += shot[2] * dt
            shot[1] += shot[3] * dt
            shot[4] -= dt
        self.shots = [s for s in self.shots if s[4] > 0]
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[4] -= dt
        self.particles = [p for p in self.particles if p[4] > 0]
        for blast in self.blasts:
            blast[2] += dt
        self.blasts = [b for b in self.blasts if b[2] < 0.55]
        for chute in self.chutes:
            chute[1] += 2.2 * u * dt
            chute[2] += dt
            chute[0] += (math.sin(chute[2] * 1.4) * 1.5 - SCROLL * 0.2) * u * dt
        self.chutes = [c for c in self.chutes if c[1] < self.groundTop]
        for bomb in self.bombing[:]:
            bomb[3] += GRAVITY * 0.4 * u * dt
            bomb[0] += bomb[2] * dt
            bomb[1] += bomb[3] * dt
            if bomb[1] >= self.groundTop:
                self.bombing.remove(bomb)
                self.blast(bomb[0], self.groundTop, 2)
                place = int(bomb[0] + self.scroll) % self.ringLength
                if self.groundRows and self.ring[0][3][place] and len(self.wrecks) < 20:
                    self.wrecks.append([place, self.groundTop, 14.0])
        # the guns below: a few shells at whatever enemy is overhead, then a pause
        for gun in self.guns:
            gun[2] -= dt
            if gun[2] > 0:
                continue
            x = int(gun[0] - self.scroll) % self.ringLength
            foes = [p for p in self.planes if p.side != gun[1] and p.flying() and abs(p.x - x) < 55 * u and 0 <= p.x < cols] if 2 <= x < cols - 2 else []
            if not foes:
                gun[2] = 0.6
                continue
            foe = min(foes, key=lambda p: abs(p.x - x))
            gun[3] -= 1
            if gun[3] <= 0:
                gun[3] = rng.randint(3, 6)
                gun[2] = rng.uniform(2.5, 5.0)
            else:
                gun[2] = rng.uniform(0.3, 0.55)
            bx = foe.x + foe.speed * math.cos(foe.th) * 0.4 + rng.uniform(-5, 5) * u
            by = min(self.groundTop - 4.0 * u, foe.y - foe.speed * math.sin(foe.th) * 0.2 + rng.uniform(-2.5, 2.5) * u)
            self.flak.append([bx, by, self.shot(x, self.groundTop - (3 if self.fine else 1), bx, by), foe])
        for shell in self.flak:
            shell[2] -= dt
            if shell[2] <= 0:
                self.blast(shell[0], shell[1], 1, "flak")
                # each side's guns together are as dangerous as the other's, however many there are
                mine = sum(1 for g in self.guns if g[1] != shell[3].side)
                if rng.random() < 0.09 * len(self.guns) / (2.0 * max(1, mine)):
                    self.hit(shell[3])
        self.flak = [s for s in self.flak if s[2] > 0]
        for wreck in self.wrecks:
            wreck[2] -= dt
            if rng.random() < dt * 2:
                x = (wreck[0] - self.scroll) % self.ringLength
                if x < cols:
                    self.puff(x, wreck[1] - u, 1, "smoke", 3.0)
        self.wrecks = [w for w in self.wrecks if w[2] > 0]
        for cloud in self.clouds:
            cloud[0] -= cloud[3] * dt
            if cloud[0] < -50 * u:
                cloud[0] = cols + rng.uniform(2, 30)
                if len(cloud) > 5:
                    cloud[0] = -999.0  # a cloud of the front passes once
        self.clouds = [c for c in self.clouds if c[0] > -900]
        if self.front > 0:
            self.front -= dt
            self.frontCool -= dt
            if self.frontCool <= 0:
                self.frontCool = 0.5
                wide = int(rng.randint(24, 46) * u)
                shape = self.cloud_shape(rng, wide, int(rng.randint(4, 6) * u))
                self.clouds.append([cols + 2.0, rng.randint(0, max(1, self.groundTop - int(5 * u))), shape, rng.uniform(9, 15) * u, True, "front"])

    # ---- drawing

    def stamp(self, chars, fgs, bgs, cells, left, top):
        cols, rows = self.cols, self.rows
        for dx, dy, ch, fg, bg in cells:
            x, y = left + dx, top + dy
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = fg
                if bg is not None:
                    bgs[y][x] = bg

    def draw_clouds(self, chars, fgs, bgs, near):
        cols = self.cols
        colour = self.cloudNear if near else self.cloudFar
        for cloud in self.clouds:
            if cloud[4] != near:
                continue
            left = int(cloud[0])
            for r, (inset, wide) in enumerate(cloud[2]):
                y = cloud[1] + r
                if 0 <= y < self.groundTop:
                    first, last = max(0, left + inset), min(cols, left + inset + wide)
                    if first < last:
                        under = r == len(cloud[2]) - 1
                        key = (near, y, under)
                        tones = self.cloudTones.get(key)
                        if tones is None:
                            body = mix(colour, self.cloudShade, 0.3) if under else colour
                            tones = self.cloudTones[key] = (body, mix(body, self.skyRow[y], 0.5))
                        bgs[y][first:last] = [tones[0]] * (last - first)
                        chars[y][first:last] = [" "] * (last - first)
                        soft = 2 if self.fine and last - first > 6 else 1
                        if left + inset >= 0:
                            bgs[y][first:first + soft] = [tones[1]] * soft  # a soft end, half sky
                        if left + inset + wide <= cols:
                            bgs[y][last - soft:last] = [tones[1]] * soft

    def draw_coast(self, chars, fgs, bgs):
        """The strip of sea and fields far below, sliding past, with whatever burns on it."""
        cols = self.cols
        if not cols:
            return
        start = int(self.scroll) % self.ringLength
        for r, (ringChars, ringFg, ringBg, _) in enumerate(self.ring):
            y = self.groundTop + r
            for layer, ring in ((chars, ringChars), (fgs, ringFg), (bgs, ringBg)):
                piece = ring[start:start + cols]
                if len(piece) < cols:
                    piece = piece + ring[: cols - len(piece)]
                layer[y] = piece
        tick = int(self.clock * 9)
        if self.big and self.mood[2] > 0.86:
            # the sun's road on the water, widening toward the eye
            for r in range(self.groundRows):
                dry, y = self.ring[r][3], self.groundTop + r
                half = min(2 + r * 2, 16)
                for dx in range(-half, half + 1):
                    x = self.sunX + dx
                    if 0 <= x < cols and not dry[(start + x) % self.ringLength] and ((dx + half) // 3 + r * 3 + tick // 3) % 4 < 2:
                        bgs[y][x] = self.glint[2 if abs(dx) < half * 0.4 else (1 if abs(dx) < half * 0.75 else 0)]
                        chars[y][x] = "~" if (dx + r + tick // 2) % 3 == 0 else " "
                        fgs[y][x] = SUN
        for gun in self.guns:
            x = int(gun[0] - self.scroll) % self.ringLength
            if x > self.ringLength - 20:
                x -= self.ringLength
            if x < cols + 10:
                self.stamp(chars, fgs, bgs, self.gunArt[gun[1]], x, self.groundTop)
        for place, row, _ in self.wrecks:
            x = int(place - self.scroll) % self.ringLength
            for x in range(x, min(cols, x + (3 if self.fine else 1))):
                if 0 <= row < self.rows:
                    chars[row][x] = "^*"[(tick + x) % 2]
                    fgs[row][x] = FIRE[(tick + x) % 2]
                    bgs[row][x] = FIRE[2]

    def draw_shots(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        for sx, sy, vx, vy, _ in self.shots:
            mark = "-" if abs(vy) * 4 < abs(vx) else ("|" if abs(vx) * 2 < abs(vy) else ("/" if vx * vy < 0 else "\\"))
            for back in (0.0, 0.007, 0.014) if self.fine else (0.0,):  # a longer streak on a fine grid
                x, y = int(sx - vx * back), int(sy - vy * back)
                if 0 <= x < cols and 0 <= y < rows:
                    chars[y][x] = mark
                    fgs[y][x] = TRACER
        for bx, by, _, _ in self.bombing:
            x, y = int(bx), int(by)
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = "o"
                fgs[y][x] = SMOKE
                if self.fine:
                    bgs[y][x] = DARK

    def draw_smoke(self, chars, fgs, bgs):
        """Trails, sparks, bursts, and the men who got out."""
        cols, rows = self.cols, self.rows
        tones = self.tones  # (colour underneath, how thin) -> the stained colour
        if len(tones) > 6000:
            tones.clear()
        widths = (4, 3, 2) if self.fine else (2, 2, 1)
        for px, py, _, _, life, kind in self.particles:
            x, y = int(px), int(py)
            if 0 <= x < cols and 0 <= y < rows:
                if kind == "smoke":
                    level = 0 if life > 1.8 else (1 if life > 0.8 else 2)
                    last = min(cols, x + widths[level])
                    for yy in (y, y + 1) if self.fine and level < 2 and y + 1 < rows else (y,):
                        row, line = bgs[yy], chars[yy]
                        for xx in range(x, last):
                            under = row[xx]
                            tone = tones.get((under, level))
                            if tone is None:
                                tone = tones[(under, level)] = mix(SMOKE, under, (0.42, 0.62, 0.82)[level])
                            row[xx] = tone
                            line[xx] = " "
                elif kind == "vapour":
                    chars[y][x] = "~" if life > 0.35 else "."
                    fgs[y][x] = mix(VAPOUR, bgs[y][x], 0.2)
                elif kind == "fire":
                    chars[y][x] = "*"
                    fgs[y][x] = FIRE[0 if life > 0.3 else 1]
                    bgs[y][x] = FIRE[1 if life > 0.3 else 2]
                else:
                    chars[y][x] = "*"
                    fgs[y][x] = FIRE[0]
        for bx, by, age, size, kind in self.blasts:
            radius = size * (0.6 + age * 2.6) if age < 0.3 else size * 1.38 * (1.0 - (age - 0.3) * 2.4)
            hot = 0 if age < 0.14 else (1 if age < 0.3 else 2)
            for dy in range(-int(radius), int(radius) + 1):
                for dx in range(-int(radius * 2), int(radius * 2) + 1):
                    x, y = bx + dx, by + dy
                    if (dx / (radius * 2 + 0.01)) ** 2 + (dy / (radius + 0.01)) ** 2 <= 1 and 0 <= x < cols and 0 <= y < rows:
                        bgs[y][x] = SMOKE if kind == "flak" and hot else FIRE[hot]
                        chars[y][x] = "*" if (x * 5 + y * 3) % 4 == 0 else " "
                        fgs[y][x] = FIRE[0]
        for cx, cy, _ in self.chutes:
            self.stamp(chars, fgs, bgs, self.chuteArt, int(cx), int(cy))

    def features(self):
        return [(Plane, "draw"), (Dogfight, "draw_smoke"), (Dogfight, "draw_shots"), (Dogfight, "draw_coast")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]
        if self.base is None:
            return chars, fgs, [[0] * cols for _ in range(rows)]
        bgs = [row[:] for row in self.base]
        self.draw_clouds(chars, fgs, bgs, False)
        self.draw_coast(chars, fgs, bgs)
        self.draw_smoke(chars, fgs, bgs)
        for plane in sorted(self.planes, key=lambda p: p.kind == "fighter"):
            plane.draw(chars, fgs, bgs)
        self.draw_shots(chars, fgs, bgs)
        self.draw_clouds(chars, fgs, bgs, True)  # planes fly into the near cloud and out again
        if self.fade < 1.0:
            dim = self.dims[max(0, min(FADE_STEPS - 1, int(self.fade * FADE_STEPS)))]
            fgs = [[dim[c] for c in row] for row in fgs]
            bgs = [[dim[c] for c in row] for row in bgs]
        return chars, fgs, bgs

    def key(self, key):
        if key == "n":
            if self.base is not None:
                self.phase = "fadeout"
        elif key in ("e", " ") and self.big and self.phase == "fight":
            self.eventCool = self.rng.uniform(14.0, 24.0)
            self.event()

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows) or not self.big:
            return
        if button == 1:
            self.blast(col, row, 2, "flak")
            for plane in self.planes:
                if plane.flying() and abs(plane.x - col) < 5 * self.u and abs(plane.y - row) < 3 * self.u and self.phase == "fight":
                    self.hit(plane)
        elif len(self.planes) < self.maxPlanes and self.phase == "fight":
            plane = self.add_fighter(0 if col < self.cols / 2 else 1)
            plane.y = float(max(2 * self.u, min(self.floorY - 2 * self.u, row)))


SCENE = Dogfight
