"""Modern war: a river crossing fought over one bridge, and no two battles end the same way.

Blue force comes from the left with armour, guns, helicopters and jets; Red force
holds the far bank and the town behind it. Both are invented, as are the places.
Each battle runs an approach, an artillery duel and an assault on the bridge,
then one of eight endings: the armour breaks through, the assault is held, an
air strike decides it, Red counterattacks, the bridge is blown, paratroops land
behind the town, a ceasefire, or both sides dig in. The ending is picked when the
battle starts and never repeats one of the last four; `history` holds the recent
ones, and the Windows screensaver keeps it on disk.

Left click drops a shell on that spot, right click calls a jet over, f sends up
a flare, e or space brings the ending on now, n starts a new battle.
"""

import math
import random

from engine import Scene, mix, rgb, shade

GRAVITY = 26.0
FADE_SECONDS = 1.5
FADE_STEPS = 12
SKY_BANDS = 6
FIELD_BANDS = 4
AVOID = 4  # an ending does not come back within this many battles
HISTORY = 7
APPROACH, BARRAGE, ASSAULT, AFTER = 16.0, 28.0, 50.0, 15.0
MAX_SHOTS = 110
MAX_PARTICLES = 300
MAX_FIRES = 40
MAX_MARKS = 90
MAX_BLASTS = 24
MAX_FALLEN = 36

# sky at the top, sky at the horizon, light on the ground, stars
MOODS = {
    "night": (rgb(8, 10, 22), rgb(46, 40, 58), 0.74, 1.0),
    "dusk": (rgb(44, 44, 78), rgb(206, 112, 72), 0.84, 0.0),
    "grey": (rgb(104, 110, 118), rgb(160, 162, 160), 0.85, 0.0),
    "dawn": (rgb(74, 92, 134), rgb(232, 178, 132), 0.9, 0.0),
}

MUD_FAR = rgb(112, 106, 82)
MUD_NEAR = rgb(70, 66, 52)
STUBBLE = rgb(150, 142, 104)
HILL = rgb(62, 72, 62)
TREE = rgb(38, 56, 40)
STAR = rgb(200, 204, 224)
WATER = rgb(52, 76, 104)
WAVE = rgb(120, 146, 176)
ROAD = rgb(82, 80, 78)
STEEL = rgb(150, 154, 160)
CONCRETE = rgb(128, 124, 118)
WALLS = [rgb(120, 110, 100), rgb(104, 100, 104), rgb(132, 118, 98), rgb(96, 96, 92)]
WINDOW_DARK = rgb(36, 36, 44)
WINDOW_LIT = rgb(240, 200, 110)
BURNT = rgb(34, 30, 28)
SAND = rgb(170, 150, 110)
BLUE_HULL = rgb(98, 116, 70)  # Blue force paints its armour olive
RED_HULL = rgb(160, 134, 96)  # Red force paints its armour sand
BLUE_MAN = rgb(120, 140, 86)
RED_MAN = rgb(176, 148, 108)
WHITE = rgb(236, 236, 230)
TRACK = rgb(40, 40, 40)
SKIN = rgb(214, 180, 144)
GLASS = rgb(150, 190, 210)
DUST = rgb(170, 160, 136)
SMOKE = rgb(92, 90, 92)
FIRE = [rgb(255, 236, 140), rgb(250, 156, 44), rgb(200, 66, 30)]
EMBER = rgb(120, 40, 20)
TRACER = [rgb(255, 232, 120), rgb(255, 110, 70)]
FLARES = {"white": rgb(255, 250, 230), "green": rgb(120, 255, 130), "red": rgb(255, 90, 70)}
CAPTION_FG = rgb(226, 232, 222)
CAPTION_BG = rgb(20, 24, 22)

CODE_FIRST = ["Iron", "Silent", "Amber", "Winter", "Broken", "Northern", "Hollow", "Granite", "Pale", "Burning"]
CODE_SECOND = ["Lantern", "Harbor", "Gate", "Anvil", "Meadow", "Sparrow", "Orchard", "Compass", "Furrow", "Kestrel"]
PLACES = ["Halden", "Varnek", "Kessel Ford", "Dunmark", "Orlitz", "Tavros", "Brennick", "Marrow Bridge", "Sedlow", "Ostwick"]

# name: (seconds the ending plays, caption). {p} is the place.
ENDINGS = {
    "breakthrough": (24.0, "The armour is across. Blue force holds the bridge at {p}."),
    "held": (22.0, "The assault breaks at the river. Red force keeps {p}."),
    "airstrike": (25.0, "Air power decides it. The defences at {p} are silenced."),
    "counterattack": (24.0, "Red armour counterattacks out of the town and throws the crossing back."),
    "bridge": (20.0, "The bridge goes into the river. Nobody crosses at {p} today."),
    "airborne": (27.0, "Paratroops land behind the town. {p} is taken from the rear."),
    "ceasefire": (22.0, "A ceasefire is called. The guns fall silent along the river."),
    "stalemate": (20.0, "Both sides dig in along the river. The line at {p} does not move."),
}

MIRROR = str.maketrans("/\\()<>[]{}", "\\/)(><][}{")

# Art faces right. H hull, T turret, K track, k track with a wheel, W glass, S sandbag; the rest is drawn as itself.
ART = {
    "tank": {
        "a": ["    TTTTTT=====-", "  TTTTTTTTTT    ", "HHHHHHHHHHHHHHH ", "KkKkKkKkKkKkKkK "],
        "dead": ["                ", "  \\TTTTTTTT_    ", "HHHHHHHHHHHHHHH ", "KkKkKkKkKkKkKkK "],
    },
    "apc": {
        "a": ["  HHHHHHHHH  ", "HHHHHHHHHHWWH", "KkKKkKKKkKKkK"],
        "dead": ["  HHHHH_HHH  ", "HHHHHHHHHHHHH", "KkKKkKKKkKKkK"],
    },
    "inf": {
        "a": [" o ", "/H-", "/ \\"],
        "b": [" o ", "/H-", " | "],
        "stand": [" o ", "/H\\", "/ \\"],
        "prone": ["_Ho-"],
        "dug": ["(o-)"],
        "dead": ["_Ho "],
    },
}
WIDTHS = {kind: max(len(line) for line in poses["a"]) for kind, poses in ART.items()}
SPEEDS = {"tank": 7.0, "apc": 9.0, "inf": 6.0}
VEHICLES = ("tank", "apc")
HELI_ART = {
    "a": ["   -----+-----  ", "       _|__     ", "=----HHHHHHWW   ", "       o    o   "],
    "b": ["     ---+---    ", "       _|__     ", "=----HHHHHHWW   ", "       o    o   "],
}
JET_ART = ["   \\\\     ", "==HHHHHHH>", "   //     "]
TRANSPORT_ART = ["       \\\\\\        ", "=HHHHHHHHHHHHHHWW>", "       ///        "]
GUN_ART = ["      /====", "   HHH/    ", " o-HHH-o   "]
NEST_ART = ["   o-  ", "SSSSSSS"]
AA_ART = ["  //  ", " HHHH ", "oHHHHo"]
CHUTE_ART = ["/WWW\\", " \\|/ ", "  o  "]


def build(art, palette, width=None):
    """Return (cells facing left, cells facing right); dy counts up from the last row."""
    width = width or max(len(line) for line in art)
    sides = []
    for flip in (True, False):
        cells = []
        for i, line in enumerate(art):
            line = line.ljust(width)
            if flip:
                line = line[::-1]
            for dx, letter in enumerate(line):
                if letter == " ":
                    continue
                ch, fg, bg = palette.get(letter) or (letter, palette["*"], None)
                cells.append((dx, i - len(art) + 1, ch.translate(MIRROR) if flip else ch, fg, bg))
        sides.append(cells)
    return sides[0], sides[1]


def paint(hull, man, k, burnt=False):
    """The palette for one side's machines and men at brightness k."""
    if burnt:
        hull = mix(BURNT, hull, 0.18)
    return {
        "*": shade(STEEL if not burnt else BURNT, k * (1.0 if not burnt else 2.0)),
        "H": (" ", 0, shade(hull, k)),
        "T": (" ", 0, shade(hull, k * 1.18)),
        "K": (" ", 0, shade(TRACK, k)),
        "k": ("o", shade(STEEL, k * 0.7), shade(TRACK, k)),
        "W": (" ", 0, shade(GLASS, k)),
        "S": ("#", shade(SAND, k * 0.7), shade(SAND, k)),
        "o": ("o", shade(SKIN, k), None),
        "-": ("-", shade(STEEL, k), None),
        "=": ("=", shade(hull, k * 1.35), None),
        "M": (" ", 0, shade(man, k)),
    }


class Dim(dict):
    """Colour -> the same colour at a fixed brightness, worked out once per colour."""

    def __init__(self, k):
        super().__init__()
        self.k = k

    def __missing__(self, colour):
        value = self[colour] = shade(colour, self.k)
        return value


class Unit:
    """A tank, a carrier or a soldier. x is the left edge, row is where it stands."""

    def __init__(self, war, side, kind, x, row):
        self.war, self.side, self.kind = war, side, kind
        self.x = float(x)
        self.row = int(row)
        self.rowF = float(row)
        self.tx = self.x
        self.trow = self.row
        self.path = []  # further (x, row) points to visit after the current target
        self.speed = SPEEDS[kind]
        self.width = WIDTHS[kind]
        self.pace = 1.0
        self.state = "move"  # move, prone, stand, dug, dead
        self.face = 1 if side == 0 else -1
        self.dir = self.face
        self.reverse = False  # backing away: keeps facing the enemy
        self.clock = war.rng.uniform(0.0, 1.0)
        self.cool = war.rng.uniform(1.0, 4.0)
        self.flash = 0.0
        self.exit = False
        self.crossing = False
        self.moving = False

    def go(self, x, row=None, pace=1.0, leave=False, path=()):
        self.state = "move"
        self.tx = float(x)
        if row is not None:
            self.trow = int(row)
        self.pace = pace
        self.exit = leave
        self.path = list(path)

    def update(self, dt):
        """Move toward the target; return True once the last point is reached."""
        self.clock += dt
        self.flash = max(0.0, self.flash - dt)
        if self.state != "move":
            self.moving = False
            return False
        # men move in bounds: a dash, then a moment flat on the ground
        if self.kind == "inf" and self.clock % 2.6 > 1.7 and not self.exit:
            self.moving = False
            return False
        moving = False
        dx = self.tx - self.x
        if abs(dx) > 0.01:
            step = self.speed * self.pace * dt
            if not self.reverse:
                self.dir = 1 if dx > 0 else -1
            self.x += max(-step, min(step, dx))
            moving = True
        dr = self.trow - self.rowF
        if abs(dr) > 0.01:
            step = 3.0 * max(1.0, self.pace) * dt
            self.rowF += max(-step, min(step, dr))
            self.row = int(round(self.rowF))
            moving = True
        self.moving = moving
        if moving:
            return False
        if self.path:
            self.tx, self.trow = float(self.path[0][0]), int(self.path[0][1])
            del self.path[0]
            return False
        if not self.exit:
            self.dir = self.face
        return True

    def cells(self):
        if self.kind == "inf":
            if self.state in ("dead", "prone", "stand", "dug"):
                pose = self.state
            elif self.moving:
                pose = "ab"[int(self.clock * 6.0) % 2]
            else:
                pose = "prone"
        else:
            pose = "dead" if self.state == "dead" else "a"
        look = self.war.sprites[2 if self.state == "dead" and self.kind != "inf" else self.side]
        return look[self.kind][pose][1 if self.dir > 0 else 0]

    def muzzle(self):
        """Where its shots leave from."""
        if self.kind == "inf":
            return self.x + (self.width if self.dir > 0 else -1), self.row - (0 if self.state != "move" else 1)
        return self.x + (self.width if self.dir > 0 else -1), self.row - (3 if self.kind == "tank" else 1)

    def draw(self, chars, fgs, bgs):
        cols, rows = len(chars[0]), len(chars)
        left, base = int(math.floor(self.x)), self.row
        for dx, dy, ch, fg, bg in self.cells():
            x, y = left + dx, base + dy
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = fg
                if bg is not None:
                    bgs[y][x] = bg
        if self.flash > 0 and self.state != "dead":
            mx, my = self.muzzle()
            mx, my = int(mx), int(my)
            for i in range(2 if self.kind == "tank" else 1):
                x = mx + i * self.dir
                if 0 <= x < cols and 0 <= my < rows:
                    chars[my][x] = "*"
                    fgs[my][x] = FIRE[0]
                    if self.kind != "inf":
                        bgs[my][x] = FIRE[1]


class ModernWar(Scene):
    name = "modern war"
    keys = "click shell  rclick jet  f flare  e end it  n new battle"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.clock = 0.0
        self.history = []  # endings already played, oldest first
        self.ending = None
        self.base = None
        self.layoutSeed = rng.random()
        self.dims = [Dim(i / FADE_STEPS) for i in range(FADE_STEPS)]
        self.code = "Iron Lantern"
        self.place = PLACES[0]
        self.day = 1
        self.hour = "0430"
        self.startMood = "night"
        self.mood = MOODS["night"]
        self.sprites = [{}, {}, {}, {}]
        self.reset()

    def reset(self):
        self.phase = "approach"
        self.pt = self.prevPt = 0.0
        self.fade = 0.0
        self.units = []
        self.shots = []
        self.particles = []
        self.fires = []  # [x, y, size, seconds left or None]
        self.blasts = []  # [x, y, age, size]
        self.marks = []
        self.holes = []
        self.aircraft = []
        self.chutes = []
        self.flares = []  # [x, y, vy, colour name, seconds left]
        self.guns = []  # Blue's battery: [x, row, flash]
        self.nests = []  # Red's sandbag posts: [x, row, alive]
        self.aaAlive = True
        self.bridgeUp = True
        self.firing = True
        self.tempo = 1.0
        self.bias = 0.5  # chance a Blue shot that matters goes Blue's way
        self.keep = {0: 0, 1: 0, "nest": 0}  # tanks and posts each side may not lose yet
        self.batteryRate = 0.0
        self.counterRate = 0.0
        self.batteryCool = 1.0
        self.counterCool = 2.0
        self.waveCool = 2.0
        self.crossCool = 8.0
        self.jetCool = 10.0
        self.aaCool = 0.0
        self.samCool = 5.0
        self.flareCool = 4.0
        self.column = False
        self.waves = False
        self.doomed = None
        self.heliLosses = 1
        self.blowAt = None
        self.dropping = False
        self.moodFrom = self.moodTo = None
        self.moodT = self.moodSpan = self.moodDue = 0.0

    # ---- layout and the still parts

    def river(self, y):
        """Columns of the water's left and right edge at row y."""
        centre = self.riverX - (y - self.horizon) * 0.3
        half = 3 + (y - self.horizon) * 0.22
        return int(centre - half), int(centre + half)

    def resize(self, cols, rows):
        if (cols, rows) == (self.cols, self.rows) and self.base is not None:
            return
        self.cols, self.rows = cols, rows
        horizon = self.horizon = min(rows - 1, max(1, int(rows * 0.5)))
        floor = rows - horizon
        self.big = cols >= 70 and rows >= 20
        self.low, self.high = min(rows - 2, horizon + 3), rows - 2
        self.roadRow = max(self.low, min(self.high - 2, horizon + int(floor * 0.45)))
        self.riverX = cols * 0.5
        left, right = self.river(self.roadRow)
        self.bridge0, self.bridge1 = left - 3, right + 3
        self.townX = int(cols * 0.63)
        self.aaX, self.aaRow = int(cols * 0.8), min(self.high, horizon + 2)
        self.start_battle(self.ending is None)

    def start_battle(self, fresh):
        """Set the field for a battle; a fresh one gets a new name and a new ending."""
        rng = self.rng
        if fresh:
            recent = self.history[-AVOID:]
            choices = [name for name in ENDINGS if name not in recent] or list(ENDINGS)
            self.ending = rng.choice(choices)
            self.history.append(self.ending)
            del self.history[:-HISTORY]
            self.code = "%s %s" % (rng.choice(CODE_FIRST), rng.choice(CODE_SECOND))
            self.place = rng.choice(PLACES)
            self.day = rng.randint(1, 40)
            self.startMood = rng.choice(("night", "night", "dusk", "grey", "dawn"))
            self.hour = {"night": "0310", "dusk": "1940", "grey": "1120", "dawn": "0520"}[self.startMood]
        self.reset()
        self.mood = MOODS[self.startMood]
        self.refresh()
        if not self.big:
            return
        cols = self.cols
        self.guns = [[2 + (i % 2) * 7, row, 0.0] for i, row in enumerate(range(self.high, self.roadRow + 3, -4))][:3]
        rowsFor = [self.low + 2, self.roadRow + 4, self.high - 2]
        for row in rowsFor:
            row = max(self.low, min(self.high, row))
            if abs(row - self.roadRow) > 1:
                self.nests.append([self.river(row)[1] + 5, row, True])
        for part, row in ((0.66, self.roadRow), (0.74, self.roadRow + 5), (0.61, self.low + 2)):
            tank = self.add(1, "tank", cols * part, row)
            tank.state = "stand"
        for _ in range(max(5, cols // 22)):
            row = rng.randint(self.low, self.high)
            man = self.add(1, "inf", self.river(row)[1] + rng.randint(2, 11), row)
            man.state = "prone"
        self.keep = {0: 9, 1: 3, "nest": len(self.nests)}

    def refresh(self):
        """Rebuild everything that depends on the light: sprites and the still layer."""
        k = self.mood[2]
        looks = [paint(BLUE_HULL, BLUE_MAN, k), paint(RED_HULL, RED_MAN, k), paint(BLUE_HULL, BLUE_MAN, k, True), paint(WHITE, WHITE, k)]
        self.sprites = []
        for n, palette in enumerate(looks):
            man = dict(palette, H=palette["M"])
            self.sprites.append({
                kind: {pose: build(art, man if kind == "inf" else palette, WIDTHS[kind]) for pose, art in poses.items()}
                for kind, poses in ART.items()
            })
        blue, red = looks[0], looks[1]
        self.heliArt = {pose: build(art, blue) for pose, art in HELI_ART.items()}
        self.jetArt = [build(JET_ART, blue), build(JET_ART, red)]
        self.transportArt = build(TRANSPORT_ART, blue)
        self.gunArt = build(GUN_ART, blue)[1]
        self.nestArt = build(NEST_ART, red)[0]
        self.aaArt = build(AA_ART, red)[0]
        self.chuteArt = build(CHUTE_ART, dict(blue, W=(" ", 0, shade(WHITE, max(k, 0.8)))))[1]
        self.tint = {"steel": shade(STEEL, k), "burnt": shade(BURNT, max(k, 0.8)), "water": shade(WATER, k), "wave": shade(WAVE, k)}
        self.build_base()

    def build_base(self):
        cols, rows, horizon = self.cols, self.rows, self.horizon
        rng = random.Random(self.layoutSeed)  # the same ground however often the light changes
        top, low, k, stars = self.mood
        floor = max(1, rows - horizon)
        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]
        bgs = []
        for y in range(rows):
            if y < horizon:
                c = mix(top, low, min(1.0, int(y / horizon * SKY_BANDS) / (SKY_BANDS - 1)))
            else:
                band = int((y - horizon) / floor * FIELD_BANDS) / (FIELD_BANDS - 1)
                c = shade(mix(MUD_FAR, MUD_NEAR, min(1.0, band)), k)
            bgs.append([c] * cols)

        def put(x, y, ch, fg, bg=None):
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = fg
                if bg is not None:
                    bgs[y][x] = bg

        spots = [(rng.randrange(cols), rng.randrange(max(1, horizon * 2 // 3))) for _ in range(cols * horizon // 40)]
        if stars > 0.5:
            for x, y in spots:
                put(x, y, ".+"[(x + y) % 6 == 0], STAR)
        phases = [rng.uniform(0, math.tau) for _ in range(2)]
        if horizon >= 4:
            hill = mix(low, shade(HILL, k), 0.7)
            tree = mix(low, shade(TREE, k), 0.85)
            for x in range(cols):
                wave = math.sin(x * 0.04 + phases[0]) + 0.5 * math.sin(x * 0.11 + phases[1])
                for y in range(max(0, horizon - max(0, int(rows * 0.04 + rows * 0.03 * wave))), horizon):
                    put(x, y, " ", 0, hill)
                if x < cols * 0.36 and horizon >= 3:  # the treeline Blue comes out of
                    tall = 1 + int(1.5 + 1.4 * math.sin(x * 0.9 + phases[1]) + rng.random())
                    for y in range(max(0, horizon - tall), horizon):
                        put(x, y, rng.choice("^&^ "), shade(tree, 1.5), tree)
        stubble = shade(STUBBLE, k)
        for y in range(horizon, rows):
            for x in range(cols):
                if rng.random() < 0.06:
                    put(x, y, rng.choice(".,'\"`_"), mix(bgs[y][x], stubble, 0.45))
        self.townCells = []
        self.bridgeCells = []
        if not self.big:
            self.base = (chars, fgs, bgs)
            return

        # the town on the far bank, already knocked about
        lit = stars > 0.5 or k < 0.8
        x = self.townX
        while x < cols - 4:
            wide, tall = rng.randint(6, 13), rng.randint(max(3, rows // 9), max(5, rows // 4))
            base = horizon + rng.randint(0, 2)
            wall = shade(rng.choice(WALLS), k * rng.uniform(0.8, 1.0))
            ragged = rng.random() < 0.6
            for bx in range(x, min(cols - 1, x + wide)):
                gone = rng.randint(0, 3) if ragged else 0
                for y in range(base - tall + gone, base + 1):
                    put(bx, y, " ", 0, wall if (bx - x) < wide * 0.8 else shade(wall, 0.8))
                    if y >= 0:
                        self.townCells.append((bx, y))
                    if (bx - x) % 3 == 1 and (base - y) % 3 == 2 and y > base - tall + 3:
                        glow = lit and rng.random() < 0.12
                        put(bx, y, " ", 0, WINDOW_LIT if glow else shade(WINDOW_DARK, max(k, 0.7)))
            x += wide + rng.randint(0, 3)
        mast = int(cols * 0.92)
        for y in range(max(0, horizon - max(8, rows // 4)), horizon):
            put(mast, y, "|" if y % 2 else "X", shade(STEEL, k))
        self.mast = (mast, max(0, horizon - max(8, rows // 4) - 1))

        # the road, the river running away to the horizon, and the bridge that carries one over the other
        road = shade(ROAD, k)
        for x in range(cols):
            put(x, self.roadRow, "-" if x % 6 < 2 else " ", shade(road, 1.5), road)
        water, wave = shade(WATER, k), shade(WAVE, k)
        for y in range(horizon, rows):
            left, right = self.river(y)
            for x in range(left, right + 1):
                put(x, y, "~" if (x * 3 + y * 7) % 9 == 0 else " ", wave, water)
        steel, concrete = shade(STEEL, k), shade(CONCRETE, k)
        for x in range(self.bridge0, self.bridge1 + 1):
            for dy, ch in ((-3, "="), (-2, "/\\"[(x - self.bridge0) % 2]), (-1, "\\/"[(x - self.bridge0) % 2])):
                put(x, self.roadRow + dy, ch, steel)
                self.bridgeCells.append((x, self.roadRow + dy))
            put(x, self.roadRow, "=" if x % 4 == 0 else " ", shade(concrete, 0.7), concrete)
            put(x, self.roadRow + 1, " ", 0, shade(concrete, 0.7))
            self.bridgeCells += [(x, self.roadRow), (x, self.roadRow + 1)]
        for x in (self.bridge0 + 4, self.bridge1 - 4):
            for y in range(self.roadRow + 2, min(rows, self.roadRow + 4)):
                put(x, y, " ", 0, shade(concrete, 0.6))
                put(x + 1, y, " ", 0, shade(concrete, 0.6))
        self.base = (chars, fgs, bgs)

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
        self.moodDue = 0.4  # the still layer is rebuilt a few times a second, not every frame
        a, b = self.moodFrom, self.moodTo
        self.mood = (mix(a[0], b[0], t), mix(a[1], b[1], t), a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t)
        if t >= 1.0:
            self.moodTo = None
        self.refresh()

    # ---- orders

    def add(self, side, kind, x, row):
        unit = Unit(self, side, kind, x, max(self.low, min(self.high, int(row))))
        self.units.append(unit)
        return unit

    def at(self, seconds):
        """True on the one step in which the current phase passes that many seconds."""
        return self.prevPt <= seconds < self.pt

    def tanks(self, side):
        return [u for u in self.units if u.side == side and u.kind in VEHICLES and u.state != "dead"]

    def men(self, side):
        return [u for u in self.units if u.side == side and u.kind == "inf" and u.state != "dead"]

    def may_die(self, unit):
        if unit.kind == "inf":
            return len(self.men(unit.side)) > 3
        return len(self.tanks(unit.side)) > self.keep[unit.side]

    def destroy(self, unit):
        """Knock out a vehicle or a man."""
        if unit.state == "dead" or unit not in self.units:
            return
        unit.state = "dead"
        unit.exit = unit.crossing = False
        unit.path = []
        if unit.kind == "inf":
            return
        if unit.row == self.roadRow and unit.side == 0 and self.bridge0 - 2 > unit.x:
            unit.row = min(self.high, unit.row + 4)  # shoved off the road so the column can pass
        self.blast(unit.x + unit.width / 2, unit.row - 2, 2, harm=False)
        self.ignite(unit.x + unit.width // 2, unit.row - 2, 2, 40.0)

    def enter(self, phase):
        self.phase = phase
        self.pt = self.prevPt = 0.0
        if phase == "barrage":
            self.batteryRate, self.counterRate = 1.0, 0.5
        elif phase == "assault":
            self.batteryRate, self.counterRate = 0.6, 0.5
            self.column = self.waves = True
            self.keep = {0: 3, 1: 2, "nest": 1}
            if self.big:
                for i in range(max(3, min(6, self.cols // 34))):
                    self.add(0, "tank" if i != 2 else "apc", -18.0 - i * 19, self.roadRow)
                for i in range(2):
                    self.send_heli(i)

    def line(self, x0, y0, tx, ty, speed, kind, payload=None):
        """A shot that flies straight: tracer, tank round, rocket, missile."""
        if len(self.shots) >= MAX_SHOTS:
            return
        t = max(0.08, math.hypot(tx - x0, (ty - y0) * 2) / speed)
        self.shots.append([float(x0), float(y0), (tx - x0) / t, (ty - y0) / t, t, kind, payload, 0.0])

    def arc(self, x0, y0, tx, ty, speed, kind, payload=None):
        """A shot that is lobbed: shell or bomb."""
        if len(self.shots) >= MAX_SHOTS:
            return
        t = max(0.6, abs(tx - x0) / speed)
        self.shots.append([float(x0), float(y0), (tx - x0) / t, (ty - y0) / t - 0.5 * GRAVITY * t, t, kind, payload, GRAVITY])

    def puff(self, x, y, count, kind):
        rng = self.rng
        for _ in range(count):
            if len(self.particles) >= MAX_PARTICLES:
                return
            if kind == "smoke":
                self.particles.append([x + rng.uniform(-2, 2), y + rng.uniform(-1, 1), rng.uniform(-0.5, 1.8), rng.uniform(-3.0, -1.2), rng.uniform(1.5, 4.0), kind])
            elif kind == "screen":
                self.particles.append([x + rng.uniform(-6, 6), y + rng.uniform(-2, 1), rng.uniform(-1.0, 1.0), rng.uniform(-0.8, -0.1), rng.uniform(5.0, 10.0), "smoke"])
            else:
                self.particles.append([x, y, rng.uniform(-9, 9), rng.uniform(-6, 1), rng.uniform(0.3, 0.9), kind])

    def ignite(self, x, y, size, seconds=None):
        if len(self.fires) < MAX_FIRES:
            self.fires.append([int(x), int(y), size, seconds])

    def blast(self, x, y, size, harm=True):
        """An explosion: the flash, the dust, a mark on the ground, and whatever it catches."""
        rng = self.rng
        x, y = int(x), int(y)
        if len(self.blasts) < MAX_BLASTS:
            self.blasts.append([x, y, 0.0, size])
        self.puff(x, y, 4 + size * 3, "dust")
        self.puff(x, y - 1, size, "smoke")
        if y >= self.horizon and len(self.marks) < MAX_MARKS and not self.river(y)[0] <= x <= self.river(y)[1]:
            self.marks.append((x, y, rng.choice("u_o")))
        elif y < self.horizon + 3 and x >= self.townX and len(self.holes) < MAX_MARKS:
            self.holes.append((x, y))
            if rng.random() < 0.4:
                self.ignite(x, y, rng.randint(1, 2), 30.0)
        if not harm:
            return
        for unit in self.units:
            if unit.kind == "inf" and unit.state != "dead" and abs(unit.x + 1 - x) < size * 2.5 and abs(unit.row - y) <= 2:
                if rng.random() < 0.5 and self.may_die(unit):
                    self.destroy(unit)
        for nest in self.nests:
            alive = sum(1 for n in self.nests if n[2])
            if nest[2] and abs(nest[0] + 3 - x) < 5 and abs(nest[1] - y) <= 2 and alive > self.keep["nest"] and rng.random() < 0.6:
                nest[2] = False
                self.ignite(nest[0] + 3, nest[1], 1, 20.0)

    def land(self, shot):
        x, y, kind, payload = shot[0], shot[1], shot[5], shot[6]
        if kind in ("tracer", "aa"):
            if isinstance(payload, Unit) and payload.state != "dead" and self.may_die(payload):
                self.destroy(payload)
            return
        if kind == "ap":
            self.puff(x, y, 5, "spark")
            if isinstance(payload, Unit):
                self.destroy(payload)
            return
        if kind == "sam":
            if payload in self.aircraft and payload["state"] == "fly":
                payload["state"] = "fall"
                payload["crash"] = self.rng.randint(self.low, self.high)
                self.blast(payload["x"] + 6, payload["y"], 2, harm=False)
            return
        if isinstance(payload, Unit):
            self.destroy(payload)
        elif isinstance(payload, list) and payload in self.nests:
            payload[2] = False
        self.blast(x, y, 3 if kind == "bomb" else 2)

    def flare(self, x, colour, y=None):
        self.flares.append([float(x), float(self.horizon if y is None else y), -9.0, colour, 9.0])

    def send_heli(self, i=0):
        self.aircraft.append({
            "kind": "heli", "side": 0, "x": -18.0 - i * 22, "y": self.rows * (0.2 + 0.09 * i), "vx": 13.0,
            "hover": self.cols * (0.18 + 0.13 * i), "state": "fly", "cool": 3.0 + i, "clock": 0.0, "leave": False,
        })

    def send_jet(self, side, bombs=0, targets=()):
        left = side == 0
        self.aircraft.append({
            "kind": "jet", "side": side, "x": -14.0 if left else self.cols + 4.0, "y": self.rows * self.rng.uniform(0.06, 0.16),
            "vx": 75.0 if left else -75.0, "state": "fly", "cool": 0.0, "clock": 0.0, "bombs": bombs, "targets": list(targets),
        })

    def send_transport(self, i=0):
        self.aircraft.append({
            "kind": "transport", "side": 0, "x": -22.0 - i * 34, "y": self.rows * (0.06 + 0.05 * i), "vx": 24.0,
            "state": "fly", "cool": 0.0, "clock": 0.0,
        })

    def cross(self):
        """Send Blue over the bridge: armour first, then the men."""
        far = self.bridge1 + 4
        for i, unit in enumerate(sorted(self.tanks(0), key=lambda u: -u.x)):
            unit.reverse = False
            unit.crossing = True
            if i < 2:
                unit.go(self.cols + 20.0, self.roadRow, 1.3, leave=True)
            else:
                unit.go(far + 6 + (i - 2) * 18, self.roadRow, 1.3)
        for unit in self.men(0):
            if unit.x < self.bridge1:
                row = self.rng.randint(self.low, self.high)
                unit.go(self.bridge0 - 2, self.roadRow, 1.3, path=[(far, self.roadRow), (far + self.rng.randint(4, 26), row)])

    def fall_back(self, side, smoke=True):
        """Pull a side back off the field, the armour in reverse."""
        for unit in self.units:
            if unit.side != side or unit.state == "dead":
                continue
            unit.crossing = False
            if unit.kind != "inf":
                unit.reverse = True
            edge = -20.0 if side == 0 else self.cols + 20.0
            if side == 0 and unit.x > self.bridge1:
                unit.go(self.bridge1 + 1, self.roadRow, 1.2, leave=True, path=[(self.bridge0 - 2, self.roadRow), (edge, unit.row)])
            else:
                unit.go(edge, None, 1.2, leave=True)
        if smoke:
            for row in range(self.low, self.high + 1, 3):
                bank = self.river(row)[0] - 6 if side == 0 else self.river(row)[1] + 6
                self.puff(bank, row, 7, "screen")

    def silence(self):
        """Wreck whatever Red still has on the bank."""
        self.keep[1] = self.keep["nest"] = 0
        for unit in self.tanks(1):
            self.destroy(unit)
        for nest in self.nests:
            if nest[2]:
                nest[2] = False
                self.blast(nest[0] + 3, nest[1], 2, harm=False)

    def aimed(self, side):
        """Have one of a side's tanks kill one of the other's; True if a shot went off."""
        shooters, targets = self.tanks(side), self.tanks(1 - side)
        shooters = [u for u in shooters if u.kind == "tank"]
        if not shooters or not targets:
            return False
        target = max(targets, key=lambda u: u.x) if side == 1 else min(targets, key=lambda u: u.x)
        shooter = min(shooters, key=lambda u: abs(u.x - target.x))
        shooter.flash = 0.2
        mx, my = shooter.muzzle()
        self.line(mx, my, target.x + target.width / 2, target.row - 2, 150.0, "ap", target)
        return True

    # ---- the eight ways it can end

    def end_breakthrough(self, at):
        if at(0):
            self.bias, self.tempo = 0.9, 1.6
            self.keep = {0: len(self.tanks(0)), 1: 0, "nest": 0}
            self.batteryRate, self.counterRate = 1.6, 0.0
        for seconds in (2, 4, 6):
            if at(seconds):
                self.aimed(0)
        if at(8):
            self.silence()
            for unit in self.men(1):
                unit.go(self.cols + 6.0, None, 1.3, leave=True)
        if at(9.5):
            self.batteryRate = 0.0
            self.cross()
        if at(17) or at(19):
            self.flare(self.cols * self.rng.uniform(0.66, 0.9), "green")

    def end_held(self, at):
        if at(0):
            self.bias, self.tempo = 0.1, 1.5
            self.keep = {0: 1, 1: len(self.tanks(1)), "nest": len(self.nests)}
            self.counterRate = 1.4
        for seconds in (1.5, 4, 6.5, 9):
            if at(seconds):
                self.aimed(1)
        if at(10.5):
            self.column = self.waves = False
            self.fall_back(0)
            for craft in self.aircraft:
                craft["leave"] = True
        if at(14):
            self.batteryRate = self.counterRate = 0.0
            self.tempo = 0.4
        if at(16) or at(18):
            self.flare(self.cols * self.rng.uniform(0.58, 0.8), "red")

    def end_airstrike(self, at):
        rng = self.rng
        for i, seconds in enumerate((0, 3.5, 7)):
            if at(seconds):
                targets = [u for u in self.tanks(1)][i::3] + [n for n in self.nests if n[2]][i::3]
                self.keep = {0: len(self.tanks(0)), 1: 0, "nest": 0}
                self.send_jet(0, 6, targets)
        if at(9.5):
            self.silence()
            self.aaAlive = False
            self.blast(self.aaX + 3, self.aaRow - 1, 3, harm=False)
            self.ignite(self.aaX + 3, self.aaRow - 1, 2)
            for _ in range(4):
                if self.townCells:
                    x, y = rng.choice(self.townCells)
                    self.ignite(x, y, rng.randint(1, 3))
            for unit in self.men(1):
                unit.go(self.cols + 6.0, None, 1.3, leave=True)
        if at(11.5):
            self.batteryRate = self.counterRate = 0.0
            self.cross()
        if at(18) or at(20):
            self.flare(self.cols * rng.uniform(0.66, 0.9), "green")

    def end_counterattack(self, at):
        if at(0) and self.big:
            self.bias, self.tempo = 0.1, 1.5
            self.keep = {0: 0, 1: 9, "nest": len(self.nests)}
            for i in range(max(3, min(5, self.cols // 40))):
                tank = self.add(1, "tank", self.cols + 2.0 + i * 19, self.roadRow)
                tank.go(self.bridge0 - 22 - i * 18, self.roadRow, 1.2)
            for unit in self.tanks(1):
                if unit.state == "stand" and unit.row == self.roadRow:
                    unit.go(self.bridge0 - 4, self.roadRow, 1.2)
        for seconds in (3, 5, 7, 9, 11):
            if at(seconds):
                self.aimed(1)
        if at(8):
            self.column = self.waves = False
            self.fall_back(0)
            self.batteryRate = 0.0
            for craft in self.aircraft:
                craft["leave"] = True
        if at(13):
            far = self.bridge0 - 4
            for unit in self.men(1):
                row = self.rng.randint(self.low, self.high)
                unit.go(self.bridge1 + 2, self.roadRow, 1.3, path=[(far, self.roadRow), (self.river(row)[0] - self.rng.randint(4, 22), row)])
            self.counterRate = 0.0
        if at(18) or at(20):
            self.flare(self.cols * self.rng.uniform(0.3, 0.46), "red")

    def end_bridge(self, at):
        if at(0):
            self.doomed = None
            self.crossCool = 99.0
            lead = max((u for u in self.tanks(0) if u.kind == "tank"), key=lambda u: u.x, default=None)
            if lead is not None:
                lead.crossing = True
                lead.go(self.bridge1 + 30.0, self.roadRow, 1.2)
            self.blowAt = lead
        lead = self.blowAt
        middle = (self.bridge0 + self.bridge1) / 2
        if self.bridgeUp and self.pt > 1 and (self.at(8) or (lead is not None and lead.state != "dead" and lead.x + lead.width / 2 >= middle)):
            self.bridgeUp = False
            for i in range(5):
                self.blast(self.bridge0 + (self.bridge1 - self.bridge0) * (i + 0.5) / 5, self.roadRow - self.rng.randint(0, 2), 3, harm=False)
            if lead in self.units and lead.x + lead.width > self.bridge0 + 4:
                self.units.remove(lead)
                self.puff(lead.x + 6, self.roadRow + 1, 16, "splash")
            self.column = False
            for unit in self.tanks(0):
                unit.crossing = False
                unit.go(min(unit.x, self.bridge0 - 20.0))
            self.tempo = 0.6
        if at(12):
            self.tempo = 0.3
            self.batteryRate = self.counterRate = 0.0
            self.waves = False
            for craft in self.aircraft:
                craft["leave"] = True
        if at(15):
            self.flare(self.cols * 0.7, "red")

    def end_airborne(self, at):
        if at(0) and self.big:
            self.dropping = True
            for i in range(2):
                self.send_transport(i)
            self.keep = {0: len(self.tanks(0)), 1: len(self.tanks(1)), "nest": len(self.nests)}
        if at(14):
            self.dropping = False
            self.keep[1] = self.keep["nest"] = 0
            for nest in self.nests:
                nest[2] = False
            for unit in self.tanks(1):
                unit.reverse = True
                unit.go(self.cols + 20.0, None, 1.3, leave=True)
            for unit in self.men(1):
                unit.state = "stand"  # hands up
            self.firing = False
            self.batteryRate = self.counterRate = 0.0
            self.aaAlive = False
        if at(16):
            self.cross()
        if at(21) or at(23):
            self.flare(self.cols * self.rng.uniform(0.66, 0.9), "green")

    def end_ceasefire(self, at):
        if at(0):
            self.tempo = 0.5
            self.column = self.waves = False
            self.crossCool = 99.0
            self.batteryRate = self.counterRate = 0.0
        if at(3):
            self.firing = False
            for craft in self.aircraft:
                craft["leave"] = True
            if self.startMood != "grey":
                self.set_mood("dawn" if self.startMood == "night" else "grey", 9.0)
        for i, seconds in enumerate((3, 5, 7)):
            if at(seconds):
                self.flare(self.cols * (0.3 + 0.2 * i), "white", self.horizon - 2)
        if at(7):
            for unit in self.units:
                if unit.kind == "inf" and unit.state != "dead":
                    unit.state = "stand"
                    unit.path = []
        if at(9) and self.big:
            car = self.add(1, "apc", self.cols + 2.0, self.roadRow)
            car.side = 3  # white: neither side's
            car.go((self.bridge0 + self.bridge1) / 2 - 6, self.roadRow, 0.8)

    def end_stalemate(self, at):
        if at(0):
            self.tempo = 0.6
            self.column = self.waves = False
            self.crossCool = 99.0
            for craft in self.aircraft:
                craft["leave"] = True
            for unit in self.tanks(0):
                unit.reverse = True
                unit.go(max(2.0, unit.x - self.cols * 0.1))
        if at(4):
            self.tempo = 0.25
            self.batteryRate, self.counterRate = 0.15, 0.15
            for unit in self.units:
                if unit.kind == "inf" and unit.state != "dead" and not unit.moving:
                    unit.state = "dug"
            self.set_mood("night" if self.startMood != "night" else "dawn", 12.0)
        if at(7) or at(13):
            self.flare(self.cols * self.rng.uniform(0.35, 0.65), "white", self.horizon - 2)

    # ---- one step

    def step(self, dt):
        self.clock += dt
        if self.base is None:
            return
        self.step_mood(dt)
        if self.phase == "fadeout":
            self.fade -= dt / FADE_SECONDS
            if self.fade <= 0:
                self.start_battle(True)
                return
        elif self.fade < 1.0:
            self.fade = min(1.0, self.fade + dt / FADE_SECONDS)
        self.prevPt = self.pt
        self.pt += dt
        phase = self.phase
        if phase == "approach":
            if self.pt >= APPROACH:
                self.enter("barrage")
        elif phase == "barrage":
            if self.pt >= BARRAGE:
                self.enter("assault")
        elif phase == "assault":
            if self.pt >= ASSAULT:
                self.enter("ending")
        elif phase == "ending":
            getattr(self, "end_" + self.ending)(self.at)
            if self.pt >= ENDINGS[self.ending][0]:
                self.enter("after")
        elif phase == "after" and self.pt >= AFTER:
            self.phase = "fadeout"
        if self.big:
            self.step_units(dt)
            self.step_fire(dt)
            self.step_sky(dt)
        self.step_air(dt)

    def step_units(self, dt):
        rng = self.rng
        cols = self.cols
        # Blue's men come up to the near bank in small groups
        if self.phase == "approach" and (self.at(1) or self.at(7)) or self.waves:
            self.waveCool -= dt
            if self.waveCool <= 0 or self.phase == "approach":
                self.waveCool = rng.uniform(7.0, 11.0)
                if len(self.men(0)) < max(8, cols // 14):
                    for _ in range(4):
                        row = rng.randint(self.low, self.high)
                        man = self.add(0, "inf", -3.0 - rng.uniform(0, 8), row)
                        man.go(self.river(row)[0] - rng.randint(4, 12))
        # the column closes up to the bridge, and now and then one tank tries to cross
        if self.column:
            queue = sorted((u for u in self.tanks(0) if not u.crossing and not u.exit), key=lambda u: -u.x)
            for i, unit in enumerate(queue):
                stop = self.bridge0 - 19 - i * 18
                if unit.state == "move" or abs(unit.x - stop) > 1:
                    unit.go(max(unit.x, stop) if unit.x > stop + 1 else stop, self.roadRow)
                    unit.reverse = unit.x > stop + 1
            if len(self.tanks(0)) < self.keep[0] + 1 and self.phase == "assault":
                self.add(0, "tank", -18.0, self.roadRow)
            self.crossCool -= dt * self.tempo
            if self.crossCool <= 0 and self.phase == "assault":
                self.crossCool = rng.uniform(11.0, 15.0)
                ready = [u for u in queue if not u.moving and u.kind == "tank"]
                if ready and self.may_die(ready[0]) and self.bridgeUp:
                    ready[0].crossing = True
                    ready[0].go(self.bridge1 + 20.0, self.roadRow)
                    self.doomed = ready[0]
        doomed = self.doomed
        if doomed is not None:
            if doomed.state == "dead" or doomed not in self.units:
                self.doomed = None
            elif doomed.x + doomed.width > self.bridge0 - 3:
                self.doomed = None
                foes = [u for u in self.tanks(1) if u.kind == "tank"]
                if foes:
                    foe = min(foes, key=lambda u: abs(u.x - doomed.x))
                    foe.flash = 0.2
                    mx, my = foe.muzzle()
                    self.line(mx, my, doomed.x + 8, doomed.row - 2, 150.0, "ap", doomed)
                else:
                    doomed.crossing = False
        fallen = 0
        for unit in self.units[:]:
            if unit.state == "dead":
                fallen += unit.kind == "inf"
                continue
            if unit.update(dt):
                if unit.exit:
                    self.units.remove(unit)
                elif unit.kind == "inf":
                    unit.state = "prone"
                    unit.face = 1 if unit.side == 0 else -1
        if fallen > MAX_FALLEN:
            for unit in self.units:
                if unit.state == "dead" and unit.kind == "inf":
                    self.units.remove(unit)
                    break

    def step_fire(self, dt):
        rng = self.rng
        cols = self.cols
        for gun in self.guns:
            gun[2] = max(0.0, gun[2] - dt)
        if not self.firing:
            return
        rate = dt * self.tempo
        # the batteries: Blue's is on the field, Red's is somewhere behind the town
        self.batteryCool -= dt * self.batteryRate
        if self.batteryCool <= 0 and self.guns and self.batteryRate > 0:
            self.batteryCool = rng.uniform(0.8, 1.6)
            gun = rng.choice(self.guns)
            gun[2] = 0.25
            self.puff(gun[0] + 12, gun[1] - 2, 3, "smoke")
            if rng.random() < 0.45 and self.townCells:
                tx, ty = rng.choice(self.townCells)
            else:
                ty = rng.randint(self.low, self.high)
                tx = self.river(ty)[1] + rng.randint(3, int(cols * 0.3))
            self.arc(gun[0] + 11, gun[1] - 3, tx, ty, 58.0, "shell")
        self.counterCool -= dt * self.counterRate
        if self.counterCool <= 0 and self.counterRate > 0:
            self.counterCool = rng.uniform(1.5, 3.0)
            ty = rng.randint(self.low, self.high)
            self.arc(cols + 4, self.horizon - 6, rng.randint(4, max(5, self.river(ty)[0] - 4)), ty, 62.0, "shell")
        # tanks trade fire at long range
        for unit in self.units:
            if unit.state == "dead" or unit.side > 1:
                continue
            unit.cool -= rate
            if unit.cool > 0:
                continue
            if unit.kind == "tank":
                unit.cool = rng.uniform(3.5, 7.0)
                foes = self.tanks(1 - unit.side)
                posts = [n for n in self.nests if n[2]] if unit.side == 0 else []
                if not foes and not posts or self.phase == "approach":
                    continue
                unit.flash = 0.2
                mx, my = unit.muzzle()
                wins = rng.random() < (self.bias if unit.side == 0 else 1 - self.bias) * 0.35
                if foes and (not posts or rng.random() < 0.6):
                    foe = rng.choice(foes)
                    hit = wins and self.may_die(foe) and not foe.crossing
                    self.line(mx, my, foe.x + foe.width / 2 + (0 if hit else rng.uniform(-9, 9)), foe.row - 2 + (0 if hit else rng.randint(-1, 2)), 150.0, "ap", foe if hit else None)
                else:
                    post = rng.choice(posts)
                    hit = wins and sum(1 for n in self.nests if n[2]) > self.keep["nest"]
                    self.arc(mx, my, post[0] + 3 + (0 if hit else rng.uniform(-8, 8)), post[1], 120.0, "shell", post if hit else None)
            elif unit.kind == "inf" and unit.state in ("prone", "dug"):
                unit.cool = rng.uniform(1.5, 5.0)
                foes = self.men(1 - unit.side)
                if not foes:
                    continue
                foe = min(foes, key=lambda u: abs(u.row - unit.row) + rng.random() * 6)
                unit.flash = 0.25
                mx, my = unit.muzzle()
                for i in range(3):
                    victim = foe if i == 0 and rng.random() < 0.07 else None
                    self.line(mx, my, foe.x + rng.uniform(-3, 4), foe.row - rng.randint(0, 1), 110.0, "tracer", victim)
        # Red's posts rake the near bank
        for nest in self.nests:
            if nest[2] and rng.random() < rate * 0.5:
                foes = self.men(0) or self.tanks(0)
                if foes:
                    foe = rng.choice(foes)
                    for i in range(4):
                        victim = foe if i == 0 and foe.kind == "inf" and rng.random() < 0.1 else None
                        self.line(nest[0] - 1, nest[1] - 1, foe.x + rng.uniform(-4, 5), foe.row - rng.randint(0, 2), 110.0, "tracer", victim)

    def step_sky(self, dt):
        rng = self.rng
        cols, rows = self.cols, self.rows
        self.jetCool -= dt
        if self.jetCool <= 0 and self.phase in ("barrage", "assault") and self.firing:
            self.jetCool = rng.uniform(12.0, 22.0)
            self.send_jet(rng.choice((0, 0, 1)), 3)
        self.flareCool -= dt
        if self.flareCool <= 0 and self.mood[2] < 0.7 and self.phase in ("approach", "barrage", "assault"):
            self.flareCool = rng.uniform(9.0, 16.0)
            self.flare(cols * rng.uniform(0.3, 0.8), "white", self.horizon - 2)
        targets = [c for c in self.aircraft if c["side"] == 0 and c["state"] == "fly" and -4 < c["x"] < cols + 4]
        if targets and self.aaAlive and self.firing:
            self.aaCool -= dt
            if self.aaCool <= 0:
                self.aaCool = 0.12
                craft = targets[0]
                lead = 0.5 if craft["kind"] != "heli" else 0.0
                self.line(self.aaX + 1, self.aaRow - 3, craft["x"] + 8 + craft["vx"] * lead + rng.uniform(-6, 6), craft["y"] + rng.uniform(-2, 2), 95.0, "aa")
            self.samCool -= dt
            helis = [c for c in targets if c["kind"] == "heli" and abs(c["x"] - c["hover"]) < 6]
            if self.samCool <= 0 and helis and self.heliLosses > 0 and self.phase == "assault" and self.pt > 18:
                self.samCool = 20.0
                self.heliLosses -= 1
                self.line(self.aaX + 1, self.aaRow - 3, helis[0]["x"] + 8, helis[0]["y"], 60.0, "sam", helis[0])
        for craft in self.aircraft[:]:
            craft["clock"] += dt
            kind = craft["kind"]
            if craft["state"] == "fall":
                craft["x"] += craft["vx"] * 0.4 * dt
                craft["y"] += (4.0 + craft["clock"] * 0.0 + 6.0) * dt
                self.puff(craft["x"] + 6, craft["y"] - 1, 1, "smoke")
                if craft["y"] >= craft["crash"]:
                    self.aircraft.remove(craft)
                    self.blast(craft["x"] + 6, craft["crash"], 3)
                    self.ignite(craft["x"] + 6, craft["crash"], 2, 40.0)
                continue
            if kind == "heli":
                goal = cols + 30.0 if craft["leave"] and False else (-30.0 if craft["leave"] else craft["hover"])
                gap = goal - craft["x"]
                craft["x"] += max(-13.0 * dt, min(13.0 * dt, gap))
                craft["y"] += math.sin(craft["clock"] * 1.3) * 0.6 * dt
                if craft["leave"] and craft["x"] < -24:
                    self.aircraft.remove(craft)
                    continue
                craft["cool"] -= dt * self.tempo
                if craft["cool"] <= 0 and abs(gap) < 3 and self.firing and not craft["leave"]:
                    craft["cool"] = rng.uniform(3.5, 6.0)
                    posts = [n for n in self.nests if n[2]]
                    for i in range(3):
                        if posts and rng.random() < 0.5:
                            post = rng.choice(posts)
                            tx, ty = post[0] + rng.uniform(-6, 9), post[1] - rng.randint(0, 1)
                        else:
                            ty = rng.randint(self.low, self.high)
                            tx = self.river(ty)[1] + rng.randint(4, int(cols * 0.25))
                        self.line(craft["x"] + 14, craft["y"], tx, ty, 80.0, "rocket")
                continue
            craft["x"] += craft["vx"] * dt
            if not -40 < craft["x"] < cols + 40:
                self.aircraft.remove(craft)
                continue
            if kind == "jet":
                self.puff(craft["x"] + (0 if craft["vx"] > 0 else 9), craft["y"], 1, "trail")
                craft["cool"] -= dt
                over = self.bridge1 + 2 < craft["x"] < cols - 8 if craft["side"] == 0 else 4 < craft["x"] < self.bridge0 - 6
                if over and craft["bombs"] > 0 and craft["cool"] <= 0 and self.firing:
                    craft["cool"] = 0.16
                    craft["bombs"] -= 1
                    target = craft["targets"].pop() if craft["targets"] else None
                    if isinstance(target, Unit):
                        tx, ty = target.x + target.width / 2, target.row - 1
                    elif target is not None:
                        tx, ty = target[0] + 3, target[1]
                    else:
                        ty = rng.randint(self.horizon - 1, self.high)
                        tx = craft["x"] + craft["vx"] * 0.4 + rng.uniform(-6, 6)
                    self.arc(craft["x"] + 5, craft["y"] + 1, tx, ty, max(20.0, abs(tx - craft["x"]) / 1.1), "bomb", target)
            elif kind == "transport" and self.dropping:
                craft["cool"] -= dt
                if craft["cool"] <= 0 and self.townX - 4 < craft["x"] < cols - 10:
                    craft["cool"] = 0.45
                    self.chutes.append([craft["x"] + 6, craft["y"] + 2, rng.randint(self.low, self.high), rng.uniform(0, 6)])
        for chute in self.chutes[:]:
            chute[1] += 3.2 * dt
            chute[3] += dt
            chute[0] += math.sin(chute[3] * 1.5) * 1.5 * dt
            if chute[1] >= chute[2]:
                self.chutes.remove(chute)
                man = self.add(0, "inf", chute[0], chute[2])
                man.state = "prone"
                man.face = man.dir = -1  # they fight toward the river, into Red's back
        for flare in self.flares:
            flare[1] += flare[2] * dt
            flare[2] = min(0.7, flare[2] + 9.0 * dt)
            flare[4] -= dt
            if rng.random() < dt * 4:
                self.puff(flare[0], flare[1] - 1, 1, "trail")
        self.flares = [f for f in self.flares if f[4] > 0 and f[1] < self.horizon + 2]

    def step_air(self, dt):
        rng = self.rng
        cols, rows = self.cols, self.rows
        for shot in self.shots[:]:
            shot[0] += shot[2] * dt
            shot[1] += shot[3] * dt
            shot[3] += shot[7] * dt
            shot[4] -= dt
            if shot[5] in ("rocket", "sam") and rng.random() < dt * 30:
                self.puff(shot[0], shot[1], 1, "trail")
            if shot[4] <= 0 or shot[1] > rows + 2 or not -30 < shot[0] < cols + 30:
                self.shots.remove(shot)
                if shot[4] <= 0:
                    self.land(shot)
        for blast in self.blasts:
            blast[2] += dt
        self.blasts = [b for b in self.blasts if b[2] < 0.55]
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[4] -= dt
            if p[5] in ("dust", "spark", "splash"):
                p[3] += 11.0 * dt
        self.particles = [p for p in self.particles if p[4] > 0]
        for fire in self.fires:
            if fire[3] is not None:
                fire[3] -= dt
            if fire[2] > 1 and rng.random() < dt * 1.6:
                self.puff(fire[0], fire[1] - fire[2] - 1, 1, "smoke")
        self.fires = [f for f in self.fires if f[3] is None or f[3] > 0]

    # ---- drawing

    def stamp(self, chars, fgs, bgs, cells, left, base):
        cols, rows = self.cols, self.rows
        for dx, dy, ch, fg, bg in cells:
            x, y = left + dx, base + dy
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = fg
                if bg is not None:
                    bgs[y][x] = bg

    def draw_ground(self, chars, fgs, bgs):
        """What the fighting has done to the place: craters, holes in the town, the bridge once it is down."""
        cols, rows = self.cols, self.rows
        burnt = self.tint["burnt"]
        for x, y, ch in self.marks:
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = burnt
        for x, y in self.holes:
            for dx in (-1, 0, 1):
                if 0 <= x + dx < cols and 0 <= y < rows:
                    bgs[y][x + dx] = burnt
                    chars[y][x + dx] = " "
        if not self.bridgeUp:
            first, last = self.bridge0 + 5, self.bridge1 - 5
            for x, y in self.bridgeCells:
                if first <= x <= last and 0 <= x < cols and 0 <= y < rows:
                    inside = self.river(y)[0] <= x <= self.river(y)[1]
                    bgs[y][x] = self.tint["water"] if inside and y >= self.horizon else self.base[2][y][0 if y < self.horizon else cols - 1]
                    chars[y][x] = "~" if inside and (x + y) % 4 == 0 else " "
                    fgs[y][x] = self.tint["wave"]
            for x, ch in ((first - 1, "\\"), (first, "_"), (last, "_"), (last + 1, "/")):
                if 0 <= x < cols and 0 <= self.roadRow + 1 < rows:
                    chars[self.roadRow + 1][x] = ch
                    fgs[self.roadRow + 1][x] = self.tint["steel"]
        tick = int(self.clock * 1.5) % 2
        x, y = self.mast
        if tick and 0 <= x < cols and 0 <= y < rows:
            chars[y][x] = "*"
            fgs[y][x] = FLARES["red"]

    def draw_posts(self, chars, fgs, bgs):
        """The weapons that stay put: Blue's battery, Red's sandbag posts and the gun that watches the sky."""
        cols, rows = self.cols, self.rows
        for x, row, flash in self.guns:
            self.stamp(chars, fgs, bgs, self.gunArt, x, row)
            if flash > 0:
                for i in range(3):
                    if 0 <= x + 11 + i < cols and 0 <= row - 2 < rows:
                        chars[row - 2][x + 11 + i] = "*"
                        fgs[row - 2][x + 11 + i] = FIRE[0]
                        bgs[row - 2][x + 11 + i] = FIRE[1]
        for x, row, alive in self.nests:
            if alive:
                self.stamp(chars, fgs, bgs, self.nestArt, x, row)
            else:
                for i in range(7):
                    if 0 <= x + i < cols and 0 <= row < rows:
                        chars[row][x + i] = "#._,# ."[i]
                        fgs[row][x + i] = self.tint["burnt"]
        if self.aaAlive:
            self.stamp(chars, fgs, bgs, self.aaArt, self.aaX, self.aaRow)

    def draw_shots(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        for sx, sy, vx, vy, _, kind, _, _ in self.shots:
            x, y = int(sx), int(sy)
            if not (0 <= x < cols and 0 <= y < rows):
                continue
            if kind in ("tracer", "aa", "ap"):
                chars[y][x] = "-" if abs(vy) * 3 < abs(vx) else ("/" if vx * vy < 0 else "\\")
                fgs[y][x] = TRACER[1 if kind == "aa" else 0]
                back = int(sx - vx * 0.02)
                if kind != "aa" and 0 <= back < cols and chars[y][back] == " ":
                    chars[y][back] = "-"
                    fgs[y][back] = TRACER[0]
            elif kind in ("rocket", "sam"):
                chars[y][x] = ">" if vx > 0 else "<"
                fgs[y][x] = FIRE[0]
            else:
                chars[y][x] = "o" if kind == "bomb" else "."
                fgs[y][x] = WHITE

    def draw_blasts(self, chars, fgs, bgs):
        """Explosions, fires, then whatever drifts: dust, smoke, sparks."""
        cols, rows = self.cols, self.rows
        tick = int(self.clock * 9)
        for bx, by, age, size in self.blasts:
            # the ball swells for a third of a second, then gutters out
            radius = size * (0.6 + age * 2.6) if age < 0.3 else size * 1.38 * (1.0 - (age - 0.3) * 2.4)
            hot = 0 if age < 0.14 else (1 if age < 0.3 else 2)
            for dy in range(-int(radius), int(radius) + 1):
                for dx in range(-int(radius * 2), int(radius * 2) + 1):
                    d = (dx / (radius * 2)) ** 2 + (dy / radius) ** 2
                    x, y = bx + dx, by + dy
                    if d <= 1 and 0 <= x < cols and 0 <= y < rows:
                        bgs[y][x] = FIRE[hot if d > 0.4 else max(0, hot - 1)]
                        chars[y][x] = "*" if (x * 5 + y * 3) % 4 == 0 else " "
                        fgs[y][x] = FIRE[0]
        for fx, fy, size, _ in self.fires:
            for dy in range(size + 1):
                half = (size - dy + 1) // 2
                for dx in range(-half, half + 1):
                    x, y = fx + dx, fy - dy
                    if 0 <= x < cols and 0 <= y < rows:
                        flicker = (x * 7 + y * 13 + tick * (3 + dx * dx)) % 5
                        if dy and flicker == 0:
                            continue
                        chars[y][x] = "^*'^W"[flicker]
                        fgs[y][x] = FIRE[min(2, dy * 3 // (size + 1))]
                        if dy == 0:
                            bgs[y][x] = EMBER
        for px, py, _, _, life, kind in self.particles:
            x, y = int(px), int(py)
            if 0 <= x < cols and 0 <= y < rows:
                if kind == "smoke":
                    chars[y][x] = "@" if life > 2.6 else ("~" if life > 1.2 else "'")
                    fgs[y][x] = mix(SMOKE, bgs[y][x], 0.15 if life > 1.2 else 0.55)
                elif kind == "trail":
                    chars[y][x] = "~" if life > 0.4 else "."
                    fgs[y][x] = mix(WHITE, bgs[y][x], 0.5)
                elif kind == "dust":
                    chars[y][x] = ":" if life > 0.4 else "."
                    fgs[y][x] = DUST
                elif kind == "splash":
                    chars[y][x] = "'"
                    fgs[y][x] = WHITE
                else:
                    chars[y][x] = "*"
                    fgs[y][x] = FIRE[0]

    def draw_sky(self, chars, fgs, bgs):
        """What flies: helicopters, jets, transports, parachutes and flares."""
        cols, rows = self.cols, self.rows
        for craft in self.aircraft:
            x, y = int(craft["x"]), int(craft["y"]) + 1
            if craft["kind"] == "heli":
                self.stamp(chars, fgs, bgs, self.heliArt["ab"[int(craft["clock"] * 14) % 2]][1], x, y + 1)
            elif craft["kind"] == "jet":
                self.stamp(chars, fgs, bgs, self.jetArt[craft["side"]][1 if craft["vx"] > 0 else 0], x, y)
            else:
                self.stamp(chars, fgs, bgs, self.transportArt[1], x, y)
        for cx, cy, _, _ in self.chutes:
            self.stamp(chars, fgs, bgs, self.chuteArt, int(cx) - 2, int(cy))
        for fx, fy, _, colour, life in self.flares:
            x, y = int(fx), int(fy)
            glow = FLARES[colour]
            for dx, dy, ch in ((0, 0, "*"), (-1, 0, "-"), (1, 0, "-"), (0, -1, "'"), (0, 1, ".")):
                if 0 <= x + dx < cols and 0 <= y + dy < rows and (dx == 0 and dy == 0 or int(life * 6) % 2):
                    chars[y + dy][x + dx] = ch
                    fgs[y + dy][x + dx] = glow

    def caption(self):
        if self.phase == "approach" and self.pt < 9.0:
            return "Operation %s, day %d, %s hours: the bridge at %s" % (self.code, self.day, self.hour, self.place)
        if self.phase in ("after", "fadeout"):
            return ENDINGS[self.ending][1].format(p=self.place)
        return ""

    def features(self):
        return [(Unit, "draw"), (ModernWar, "draw_sky"), (ModernWar, "draw_posts"), (ModernWar, "draw_shots"), (ModernWar, "draw_blasts")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        if self.base is None:
            return [[" "] * cols for _ in range(rows)], [[0] * cols for _ in range(rows)], [[0] * cols for _ in range(rows)]
        chars = [row[:] for row in self.base[0]]
        fgs = [row[:] for row in self.base[1]]
        bgs = [row[:] for row in self.base[2]]
        if self.big:
            self.draw_ground(chars, fgs, bgs)
            self.draw_posts(chars, fgs, bgs)
        # Wrecks and the fallen lie underfoot; the rest is painted back to front.
        for unit in sorted(self.units, key=lambda u: (u.state != "dead", u.row)):
            unit.draw(chars, fgs, bgs)
        self.draw_shots(chars, fgs, bgs)
        self.draw_blasts(chars, fgs, bgs)
        if self.big:
            self.draw_sky(chars, fgs, bgs)
        text = self.caption()
        if text and rows >= 3:
            text = (" " + text + " ")[:cols]
            y, first = (1 if rows > 5 else 0), (cols - len(text)) // 2
            for i, ch in enumerate(text):
                chars[y][first + i] = ch
                fgs[y][first + i] = CAPTION_FG
                bgs[y][first + i] = CAPTION_BG
        if self.fade < 1.0:
            dim = self.dims[max(0, min(FADE_STEPS - 1, int(self.fade * FADE_STEPS)))]
            fgs = [[dim[c] for c in row] for row in fgs]
            bgs = [[dim[c] for c in row] for row in bgs]
        return chars, fgs, bgs

    def key(self, key):
        if key == "n":
            if self.base is not None:
                self.phase = "fadeout"
        elif key in ("e", " "):
            if self.phase in ("approach", "barrage"):
                self.enter("assault")
            if self.phase == "assault":
                self.enter("ending")
        elif key == "f" and self.big:
            self.flare(self.cols * self.rng.uniform(0.25, 0.75), "white", self.horizon - 2)

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows) or not self.big:
            return
        if button == 1:
            # the shell comes from the other side of the river
            x0 = -3 if col > self.riverX else self.cols + 3
            self.arc(x0, self.horizon - 4, col, row, 60.0, "shell")
        else:
            self.send_jet(0 if col > self.riverX else 1, 3)


SCENE = ModernWar
