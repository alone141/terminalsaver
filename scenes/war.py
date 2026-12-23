"""Medieval war: a host besieges a castle, and no two battles end the same way.

Each battle runs muster, arrow volleys, a sortie and melee, then one of ten
endings: the castle is stormed, the attack is repelled, a relief force rides in,
a truce, single combat (either champion may win), a downpour, nightfall, a
dragon, or a field left to the crows. The ending is picked when the battle
starts and never repeats one of the last five; `history` holds the recent ones,
and the Windows screensaver keeps it on disk so each lock ends differently.

Left click looses a volley at that spot, right click hurls a stone there. v
volleys, t fires the trebuchet, e or space ends the battle now, n starts a new one.
"""

import math
import random

from engine import Scene, mix, rgb, shade

GRAVITY = 26.0  # rows per second squared, for arrows and stones
FADE_SECONDS = 1.5
FADE_STEPS = 12
SKY_BANDS = 6
FIELD_BANDS = 4
AVOID = 5  # an ending does not come back within this many battles
HISTORY = 8
MUSTER, VOLLEY, MELEE, AFTER = 9.0, 14.0, 26.0, 12.0
MAX_SHOTS = 70
MAX_PARTICLES = 220
MAX_FIRES = 44
MAX_STUCK = 70
MAX_DAMAGE = 60
MAX_CROWS = 14

# sky at the top, sky at the horizon, light on the ground, stars
MOODS = {
    "dawn": (rgb(92, 110, 150), rgb(236, 176, 128), 0.9, 0.0),
    "day": (rgb(96, 146, 200), rgb(190, 214, 226), 1.0, 0.0),
    "grey": (rgb(118, 128, 138), rgb(176, 182, 184), 0.85, 0.0),
    "dusk": (rgb(60, 56, 100), rgb(214, 120, 80), 0.7, 0.0),
    "night": (rgb(8, 10, 26), rgb(24, 28, 56), 0.42, 1.0),
    "storm": (rgb(40, 44, 54), rgb(84, 88, 96), 0.55, 0.0),
}

FIELD_FAR = rgb(98, 124, 62)
FIELD_NEAR = rgb(58, 84, 40)
GRASS = rgb(128, 156, 84)
DIRT = rgb(120, 98, 68)
HILL = rgb(70, 96, 66)
CLOUD = rgb(236, 236, 232)
STAR = rgb(220, 224, 240)
STONE = rgb(134, 130, 122)
STONE_LIT = rgb(150, 146, 136)
STONE_FAR = rgb(112, 110, 108)
SCAR = rgb(58, 54, 52)
WOOD = rgb(110, 76, 44)
WOOD_DARK = rgb(64, 44, 28)
TIMBER = rgb(206, 166, 110)
ARROW = rgb(236, 226, 196)
GATE_DARK = rgb(20, 16, 14)
WINDOW = rgb(244, 200, 96)
STEEL = rgb(190, 194, 200)
SKIN = rgb(228, 190, 150)
HORSE = rgb(128, 88, 56)
HORSE_DARK = rgb(78, 54, 38)
WHITE = rgb(240, 238, 228)
CANVAS = rgb(206, 192, 160)
DUST = rgb(168, 156, 132)
SMOKE = rgb(70, 68, 68)
FIRE = [rgb(255, 224, 96), rgb(250, 150, 40), rgb(210, 70, 30)]
EMBER = rgb(120, 40, 20)
RAIN = rgb(150, 162, 184)
BOLT = rgb(250, 250, 220)
CROW = rgb(18, 18, 24)
DRAGON = rgb(52, 120, 70)
DRAGON_WING = rgb(120, 44, 40)
DRAGON_LIT = rgb(150, 200, 120)
CAPTION_FG = rgb(238, 222, 182)
CAPTION_BG = rgb(26, 22, 20)

HOUSES = [
    ("Red Lion", rgb(196, 44, 40)),
    ("Blue Boar", rgb(52, 92, 196)),
    ("Golden Stag", rgb(224, 180, 44)),
    ("Green Wyvern", rgb(40, 150, 90)),
    ("Black Raven", rgb(66, 64, 84)),
    ("White Hart", rgb(228, 228, 220)),
    ("Purple Rose", rgb(146, 72, 176)),
    ("Orange Fox", rgb(232, 124, 40)),
]
PLACES = [
    "Ashford", "Dunmere", "Blackmoor", "Carrow", "Wexley", "Thornwick", "Ravensholt", "Eskdale",
    "Hollin", "Marrow Hill", "Stonebridge", "Aldwyn", "Greywater", "Harrow Keep", "Merewick", "Oxmoor",
]

# name: (script, seconds the ending plays, caption). {a} attackers, {d} defenders, {p} place.
ENDINGS = {
    "stormed": ("stormed", 20.0, "The gate is broken. The {a} flies over {p}."),
    "repelled": ("repelled", 18.0, "The walls hold. The host of the {a} is driven off."),
    "relief": ("relief", 19.0, "Riders of the {d}! The siege of {p} is lifted."),
    "truce": ("truce", 25.0, "A truce is sworn before the gate. Both hosts go home."),
    "duel_attacker": ("duel", 25.0, "Single combat decides it: the champion of the {a} wins {p}."),
    "duel_defender": ("duel", 25.0, "Single combat decides it: the champion of the {d} keeps {p}."),
    "rain": ("rain", 22.0, "The heavens open. The field is mud and the battle is abandoned."),
    "night": ("night", 22.0, "Night falls with nothing decided. The siege of {p} goes on."),
    "dragon": ("dragon", 20.0, "A dragon settles the matter. Nobody argues."),
    "crows": ("crows", 22.0, "No one is left to claim the field. Only the crows win."),
}

MIRROR = str.maketrans("/\\()<>[]{}", "\\/)(><][}{")

# Art faces right. A palette letter is a coloured cell; any other character is drawn as itself.
#   o head   B tunic   H horse   h horse, darker   f banner   F white flag   | wood
FOOT = {
    "hit1": [" o/", "/B ", "/ \\"],
    "hit2": [" o ", "/B-", "/ \\"],
    "cheer1": ["\\o/", " B ", "/ \\"],
    "cheer2": [" o ", "/B\\", "/ \\"],
    "yield": [" o ", "/B_"],
    "dead": ["_Bo"],
}
ART = {
    "foot": dict(FOOT, a=[" o|", "/B|", "/ \\"], b=[" o|", "/B|", " | "]),
    "archer": dict(FOOT, a=[" o ", "/B)", "/ \\"], b=[" o ", "/B)", " | "], aim=[" o ", "-B)", "/ \\"]),
    "banner": {
        "a": ["|ff", "|o ", "|B\\", "/ \\"],
        "b": ["|ff", "|o ", "|B\\", " | "],
        "yield": ["|ff", "|o ", "|B_"],
        "dead": ["_Bo"],
    },
    "herald": {
        "a": ["|FF", "|o ", "|B\\", "/ \\"],
        "b": ["|FF", "|o ", "|B\\", " | "],
        "dead": ["_Bo"],
    },
    "knight": {
        "a": ["    o     ", "   BB--hh-", "~HHHHHHH  ", " h h  h h "],
        "b": ["    o     ", "   BB--hh-", "~HHHHHHH  ", "h  h h   h"],
        "cheer1": ["    o/    ", "   BB  hh ", "~HHHHHHH  ", " h h  h h "],
        "cheer2": ["    o|    ", "   BB| hh ", "~HHHHHHH  ", " h h  h h "],
        "dead": ["~HHHHh_Bo"],
    },
}
WIDTHS = {kind: max(len(line) for art in poses.values() for line in art) for kind, poses in ART.items()}
SPEEDS = {"foot": 6.0, "archer": 5.5, "banner": 5.5, "herald": 6.0, "knight": 14.0}
FIGHTERS = ("foot", "knight")

ENGINE_ART = {
    "cocked": ["         [#]", "        /   ", "     /\\/    ", "   _/  \\    ", "  o/____\\   ", "  O      O  "],
    "loosed": [" o          ", "  \\         ", "   \\ /\\     ", "    /\\ \\    ", "   /_[#]\\   ", "  O      O  "],
}
TENT_ART = ["  CC  ", " CCCC ", "CCddCC"]
DRAGON_ART = {
    "up": (
        [
            "        WWW             ",
            "       WWWWW        GGe ",
            "      WWWWWWW      GGGG=",
            "~--GGGGGGGGGGGGGGGGGG   ",
            "     GGGGGGGGGGGGG      ",
            "       v      v         ",
        ],
        3,
    ),
    "down": (
        [
            "                    GGe ",
            "~--GGGGGGGGGGGGGGGGGGGG=",
            "     GGGGGGGGGGGGG      ",
            "      WWWWWWW           ",
            "       WWWWW            ",
            "        WWW             ",
        ],
        1,
    ),
}
DRAGON_W = 24


def build(art, palette, width=None, anchor=None):
    """Return (cells facing left, cells facing right) for one drawing.

    A cell is (dx, dy, character, foreground, background or None); dy counts up
    from the anchor row, which is the last row unless given.
    """
    width = width or max(len(line) for line in art)
    anchor = len(art) - 1 if anchor is None else anchor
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
                cells.append((dx, i - anchor, ch.translate(MIRROR) if flip else ch, fg, bg))
        sides.append(cells)
    return sides[0], sides[1]


def side_sprites(tunic, k):
    """Every pose of every kind of unit in one house's colour, at brightness k."""
    palette = {
        "*": shade(STEEL, k),
        "o": ("o", shade(SKIN, k), None),
        "B": (" ", 0, shade(tunic, k)),
        "H": (" ", 0, shade(HORSE, k)),
        "h": (" ", 0, shade(HORSE_DARK, k)),
        "f": ("~", shade(tunic, k * 0.6), shade(tunic, k)),
        "F": (" ", 0, shade(WHITE, k)),
        "|": ("|", shade(WOOD, k * 1.2), None),
    }
    return {
        kind: {pose: build(art, palette, WIDTHS[kind]) for pose, art in poses.items()} for kind, poses in ART.items()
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
    """One soldier or rider. x is the left edge, row is where the feet stand."""

    def __init__(self, war, side, kind, x, row):
        self.war, self.side, self.kind = war, side, kind
        self.x = float(x)
        self.row = int(row)
        self.rowF = float(row)
        self.tx = self.x
        self.trow = self.row
        self.speed = SPEEDS[kind]
        self.width = WIDTHS[kind]
        self.pace = 1.0
        self.state = "march"  # march, fight, cheer, yield, dead
        self.face = 1 if side == 0 else -1  # which way to look when standing
        self.dir = self.face
        self.clock = war.rng.uniform(0.0, 1.0)
        self.timer = 0.0
        self.cool = war.rng.uniform(0.5, 3.5)  # archers: seconds until the next arrow
        self.aim = 0.0
        self.foe = None
        self.exit = False  # leaves the scene on reaching its target
        self.safe = False  # heralds and champions are not hit by stray shots
        self.ready = True  # False while a sortie is still spreading out from the gate
        self.moving = False

    def go(self, x, row=None, pace=1.0, leave=False):
        self.state = "march"
        self.foe = None
        self.tx = float(x)
        if row is not None:
            self.trow = int(row)
        self.pace = pace
        self.exit = leave

    def update(self, dt):
        """Walk toward the target; return True once standing on it."""
        self.clock += dt
        if self.state != "march":
            self.moving = False
            return False
        moving = False
        dx = self.tx - self.x
        if abs(dx) > 0.01:
            step = self.speed * self.pace * dt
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
        if not moving and not self.exit:
            self.dir = self.face
        return not moving

    def cells(self):
        state = self.state
        if state == "dead":
            pose = "dead"
        elif state == "fight":
            pose = ("hit1", "hit2")[int(self.clock * 4.0) % 2]
        elif state == "cheer":
            pose = ("cheer1", "cheer2")[int(self.clock * 2.5) % 2]
        elif state == "yield":
            pose = "yield"
        elif self.moving:
            pose = "ab"[int(self.clock * (7.0 if self.pace > 1.4 else 3.5)) % 2]
        else:
            pose = "aim" if self.aim > 0 else "a"
        poses = self.war.sprites[self.side][self.kind]
        return (poses.get(pose) or poses["a"])[1 if self.dir > 0 else 0]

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


class War(Scene):
    name = "medieval war"
    keys = "click volley  rclick stone  v t  e end it  n new battle"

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
        self.houses = HOUSES[:2]
        self.place = PLACES[0]
        self.year = 1200
        self.startMood = "day"
        self.mood = MOODS["day"]
        self.sprites = [{}, {}]
        self.reset()

    def reset(self):
        self.phase = "muster"
        self.pt = self.prevPt = 0.0
        self.fade = 0.0
        self.units = []
        self.shots = []
        self.particles = []
        self.fires = []
        self.stuck = []
        self.damage = []
        self.crows = []
        self.drops = []
        self.tents = []
        self.sortie = []
        self.engine = None
        self.dragon = None
        self.duel = None
        self.bolt = None
        self.fighting = False
        self.shooting = False
        self.wallRate = 0.0
        self.wallAim = 0.12
        self.wallCool = 1.0
        self.wallManned = True
        self.torches = False
        self.owner = 1
        self.gate = "closed"
        self.bias = 0.5  # chance the attacker wins a fight
        self.tempo = 1.0
        self.keep = [0, 0]  # fighters each side may not drop below yet
        self.count = [0, 0]
        self.raining = False
        self.crowing = False
        self.nextBolt = 1.0
        self.nextCrow = 0.0
        self.moodFrom = self.moodTo = None
        self.moodT = self.moodSpan = self.moodDue = 0.0

    # ---- layout and the still parts

    def resize(self, cols, rows):
        if (cols, rows) == (self.cols, self.rows) and self.base is not None:
            return
        self.cols, self.rows = cols, rows
        horizon = self.horizon = min(rows - 1, max(1, int(rows * 0.55)))
        floor = rows - horizon
        self.big = cols >= 50 and rows >= 16
        self.baseRow = min(rows - 4, horizon + max(1, floor // 5))
        self.low, self.high = self.baseRow + 1, rows - 2
        self.mid = (self.low + self.high) // 2
        width = max(18, min(60, int(cols * 0.28)))
        self.cx1 = cols - 3
        self.cx0 = self.cx1 - width + 1
        self.wallTop = max(3, horizon - max(3, rows // 8))
        self.towerW = max(4, width // 7)
        self.towerTop = max(2, self.wallTop - max(2, rows // 12))
        self.keep0 = self.cx0 + int(width * 0.58)
        self.keep1 = min(self.cx1 - self.towerW - 1, self.keep0 + max(6, width // 4) - 1)
        self.keepTop = max(1, self.wallTop - max(3, rows // 7))
        gateW = max(4, width // 8)
        self.gate0 = self.cx0 + width // 2 - gateW // 2
        self.gate1 = self.gate0 + gateW - 1
        self.gateTop = max(self.wallTop + 2, self.baseRow - max(2, rows // 10))
        self.gateX = self.gate0 + gateW // 2 - 1
        self.poles = [
            (self.cx0 - 1 + self.towerW // 2, self.towerTop),
            (self.cx1 + 1 - self.towerW // 2, self.towerTop),
            ((self.keep0 + self.keep1) // 2, self.keepTop),
        ]
        gaps = [x for x in range(self.cx0 + self.towerW, self.cx1 - self.towerW - 1) if (x - self.cx0) % 4 == 2]
        self.archerXs = gaps[::2]
        self.start_battle(self.ending is None)

    def start_battle(self, fresh):
        """Set the field for a battle; a fresh one gets new houses and a new ending."""
        rng = self.rng
        if fresh:
            recent = self.history[-AVOID:]
            choices = [name for name in ENDINGS if name not in recent] or list(ENDINGS)
            self.ending = rng.choice(choices)
            self.history.append(self.ending)
            del self.history[:-HISTORY]
            self.houses = rng.sample(HOUSES, 2)
            self.place = rng.choice(PLACES)
            self.year = rng.randint(1066, 1453)
            self.startMood = rng.choice(("dawn", "day", "day", "grey"))
        self.reset()
        self.mood = MOODS[self.startMood]
        self.refresh()
        self.muster()

    def refresh(self):
        """Rebuild everything that depends on the light: sprites and the still layer."""
        k = self.mood[2]
        self.sprites = [side_sprites(colour, k) for _, colour in self.houses]
        self.engineArt = {pose: build(art, {"*": shade(TIMBER, k)})[1] for pose, art in ENGINE_ART.items()}
        canvas = mix(CANVAS, self.houses[0][1], 0.25)
        self.tentArt = build(TENT_ART, {"*": 0, "C": (" ", 0, shade(canvas, k)), "d": (" ", 0, shade(WOOD_DARK, k))})[1]
        glow = max(k, 0.8)
        palette = {
            "*": shade(DRAGON_LIT, glow),
            "G": (" ", 0, shade(DRAGON, glow)),
            "W": (" ", 0, shade(DRAGON_WING, glow)),
            "e": ("o", FIRE[0], shade(DRAGON, glow)),
        }
        self.dragonArt = {pose: build(art, palette, DRAGON_W, anchor) for pose, (art, anchor) in DRAGON_ART.items()}
        self.tint = {
            "wood": shade(WOOD, k),
            "woodDark": shade(WOOD_DARK, k),
            "steel": shade(STEEL, k),
            "skin": shade(SKIN, k),
            "scar": shade(SCAR, k),
            "arrow": shade(ARROW, max(k, 0.7)),
            "stuck": shade(WOOD, k * 1.3),
        }
        self.build_base()

    def build_base(self):
        cols, rows, horizon = self.cols, self.rows, self.horizon
        rng = random.Random(self.layoutSeed)  # the same field however often the light changes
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
                c = shade(mix(FIELD_FAR, FIELD_NEAR, min(1.0, band)), k)
            bgs.append([c] * cols)

        spots = [(rng.randrange(cols), rng.randrange(horizon)) for _ in range(cols * horizon // 40)]
        if stars > 0.5:
            for x, y in spots:
                chars[y][x] = ".+"[(x + y) % 7 == 0]
                fgs[y][x] = STAR
        if horizon >= 6:
            cloud = shade(CLOUD, max(0.3, k))
            for _ in range(cols // 28):
                x0, y, length = rng.randrange(cols), rng.randrange(1, horizon - 3), rng.randint(6, 18)
                for x in range(x0, min(cols, x0 + length)):
                    bgs[y][x] = mix(bgs[y][x], cloud, 0.3)
                for x in range(x0 + 2, min(cols, x0 + length - 3)):
                    bgs[y - 1][x] = mix(bgs[y - 1][x], cloud, 0.3)

        phases = [rng.uniform(0, math.tau) for _ in range(2)]
        if horizon >= 4:
            hill = mix(low, shade(HILL, k), 0.65)
            for x in range(cols):
                wave = math.sin(x * 0.045 + phases[0]) + 0.5 * math.sin(x * 0.13 + phases[1])
                for y in range(max(0, horizon - max(0, int(rows * 0.05 + rows * 0.035 * wave))), horizon):
                    bgs[y][x] = hill
                    chars[y][x] = "^" if rng.random() < 0.16 else " "
                    fgs[y][x] = shade(hill, 0.78)

        grass = shade(GRASS, k)
        for y in range(horizon, rows):
            for x in range(cols):
                if rng.random() < 0.07:
                    chars[y][x] = rng.choice("\",.'`;")
                    fgs[y][x] = mix(bgs[y][x], grass, 0.6)

        self.stone = set()
        self.wallCells = []
        if self.big:
            # the road to the gate
            dirt = shade(DIRT, k)
            for x in range(0, self.gate1 + 1):
                bgs[self.low][x] = mix(bgs[self.low][x], dirt, 0.55)
                if rng.random() < 0.2:
                    chars[self.low][x] = rng.choice(".,_")
                    fgs[self.low][x] = shade(dirt, 0.75)

            def box(x0, x1, y0, y1, colour):
                for y in range(max(0, y0), min(rows, y1 + 1)):
                    for x in range(max(0, x0), min(cols, x1 + 1)):
                        if y == y0 and (x - x0) % 4 >= 2:
                            continue  # the gap between two merlons
                        side = (x - x0) / max(1, x1 - x0)
                        c = shade(colour, k * (1.08 if side < 0.2 else (0.8 if side > 0.85 else 1.0)))
                        roll = rng.random()
                        bgs[y][x] = c
                        chars[y][x] = "_" if roll < 0.1 else ("|" if roll < 0.14 else " ")
                        fgs[y][x] = shade(c, 0.78)
                        self.stone.add((x, y))

            box(self.keep0, self.keep1, self.keepTop, self.wallTop, STONE_FAR)
            box(self.cx0, self.cx1, self.wallTop, self.baseRow, STONE)
            towers = ((self.cx0 - 1, self.cx0 + self.towerW - 2), (self.cx1 - self.towerW + 2, self.cx1 + 1))
            for x0, x1 in towers:
                box(x0, x1, self.towerTop, self.baseRow, STONE_LIT)
                for y in range(self.towerTop + 2, self.baseRow - 1, 4):
                    bgs[y][(x0 + x1) // 2] = shade(SCAR, k)
                    chars[y][(x0 + x1) // 2] = " "
            for x in (self.keep0 + 1, self.keep1 - 2):
                for dx in (0, 1):
                    if self.keepTop + 2 < self.wallTop and 0 <= x + dx < cols:
                        bgs[self.keepTop + 2][x + dx] = WINDOW if stars > 0.5 else shade(SCAR, k)
                        chars[self.keepTop + 2][x + dx] = " "
            for x, y in self.poles:
                for py in range(max(0, y - 3), y):
                    if 0 <= x < cols:
                        chars[py][x] = "|"
                        fgs[py][x] = shade(WOOD_DARK, max(k, 0.6))
            self.wallCells = sorted(
                (x, y)
                for x, y in self.stone
                if not (self.gate0 - 1 <= x <= self.gate1 + 1 and y >= self.gateTop - 1) and y > self.keepTop
            )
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
        unit = Unit(self, side, kind, x, max(self.low, min(self.high, row)))
        self.units.append(unit)
        return unit

    def muster(self):
        """Bring the attacking host on from the left."""
        if not self.big:
            return
        rng, cols = self.rng, self.cols
        feet = max(5, min(30, cols // 6))
        riders = max(1, min(6, cols // 30))
        plan = [("knight", 0.42, 0.62)] * riders + [("foot", 0.25, 0.58)] * feet
        plan += [("archer", 0.1, 0.22)] * max(2, min(9, cols // 20)) + [("banner", 0.2, 0.4)] * 2
        for kind, near, far in plan:
            unit = self.add(0, kind, -WIDTHS[kind] - rng.uniform(0, 12), rng.randint(self.low, self.high))
            target = rng.uniform(near, far) * self.cx0
            unit.go(target, pace=max(1.0, (target - unit.x) / (unit.speed * rng.uniform(5.5, 8.0))))
        self.count = [feet + riders, max(4, int(feet * 0.85)) + riders]
        self.keep = [int(self.count[0] * 0.8), self.count[1]]
        if cols >= 70:
            self.engine = {"x": max(1, int(cols * 0.03)), "row": self.low + (self.high - self.low) // 3,
                           "cool": 3.0, "swing": 0.0, "burnt": False}

    def enter(self, phase):
        rng = self.rng
        self.phase = phase
        self.pt = self.prevPt = 0.0
        if phase == "volley":
            self.shooting = True
            self.wallRate = 1.0
            for unit in self.units:
                unit.pace = 1.0
        elif phase == "melee":
            self.shooting = True
            self.wallRate = 1.0
            self.fighting = True
            self.gate = "open"
            self.keep = [self.count[0] // 2, self.count[1] // 2]
            riders = max(0, self.count[1] - max(4, int((self.count[0] - 1) * 0.8)))
            kinds = ["knight"] * min(riders, max(1, self.cols // 30)) if self.big else []
            kinds += ["foot"] * (self.count[1] - len(kinds)) + ["banner"]
            self.sortie = [[rng.uniform(0.0, 6.0), kind] for kind in kinds] if self.big else []

    def at(self, seconds):
        """True on the one step in which the current phase passes that many seconds."""
        return self.prevPt <= seconds < self.pt

    def alive(self, side):
        return sum(1 for u in self.units if u.side == side and u.state != "dead" and u.kind in FIGHTERS)

    def may_die(self, unit):
        return unit.kind not in FIGHTERS or self.alive(unit.side) > self.keep[unit.side]

    def kill(self, unit):
        unit.state = "dead"
        unit.foe = None
        unit.exit = False
        unit.moving = False

    def cease(self):
        """Stop every fight and all shooting; everyone stands where they are."""
        self.fighting = self.shooting = False
        self.wallRate = 0.0
        self.sortie = []
        for unit in self.units:
            if unit.state == "fight":
                unit.go(unit.x)
            unit.foe = None

    def withdraw(self, side, pace=1.3):
        """Send a side home: attackers off the left edge, defenders through the gate."""
        for unit in self.units:
            if unit.side != side or unit.state == "dead" or unit.exit:
                continue
            if unit.face > 0:
                unit.go(-unit.width - 3.0, pace=pace, leave=True)
            else:
                unit.go(self.gateX - unit.width // 2 + 1, self.low, pace=pace, leave=True)

    def cheer(self, side):
        for unit in self.units:
            if unit.side == side and unit.state in ("march", "fight") and not unit.exit:
                unit.state = "cheer"
                unit.foe = None

    def launch(self, x0, y0, tx, ty, speed, kind, payload=None):
        """Send an arrow or a stone on an arc that comes down at (tx, ty)."""
        if len(self.shots) >= MAX_SHOTS:
            return
        t = max(0.6, abs(tx - x0) / speed)
        self.shots.append([float(x0), float(y0), (tx - x0) / t, (ty - y0) / t - 0.5 * GRAVITY * t, float(ty), kind, payload])

    def fire_engine(self, target, col=0, row=0):
        """Hurl a stone at the wall, the gate or a spot; without a trebuchet it comes from off screen."""
        if not self.big:
            return
        engine = self.engine
        if engine is not None and not engine["burnt"]:
            x0, y0 = engine["x"] + 2, engine["row"] - 6
            engine["swing"] = 1.2
        else:
            x0, y0 = -2, self.horizon
        if target == "gate":
            col, row = self.gateX + 1, (self.gateTop + self.baseRow) // 2
        elif target == "wall" and self.wallCells:
            col, row = self.rng.choice(self.wallCells)
        self.launch(x0, y0, col, row, 38.0, "stone", target)

    def volley(self, col, row, side, count=6):
        """Loose arrows at a spot from the given side (0 the field, 1 the wall)."""
        rng = self.rng
        if not self.big:
            return
        archers = [u for u in self.units if u.side == 0 and u.kind == "archer" and u.state == "march"]
        near = [u for u in self.units if u.side != side and u.state not in ("dead",) and not u.safe
                and abs(u.x + u.width / 2 - col) < 4 and abs(u.row - row) < 3]
        victim = rng.choice(near) if near and self.phase in ("volley", "melee") else None
        for i in range(count):
            if side == 0:
                if archers:
                    source = rng.choice(archers)
                    x0, y0 = source.x + 2, source.row - 2
                    source.aim = 0.5
                else:
                    x0, y0 = -1, self.mid
            else:
                x0, y0 = rng.choice(self.archerXs) if self.archerXs else self.cx0, self.wallTop - 1
            self.launch(x0, y0, col + rng.uniform(-4, 4), row + rng.uniform(-1, 1), 55.0, "arrow", victim if i == 0 else None)

    def puff(self, x, y, count, kind):
        rng = self.rng
        for _ in range(count):
            if len(self.particles) >= MAX_PARTICLES:
                return
            if kind == "smoke":
                self.particles.append([x, y, rng.uniform(-0.6, 1.6), rng.uniform(-3.5, -2.0), rng.uniform(1.5, 3.0), kind])
            else:
                self.particles.append([x, y, rng.uniform(-7, 7), rng.uniform(-5, 1), rng.uniform(0.3, 0.9), kind])

    def ignite(self, x, y, size):
        if len(self.fires) < MAX_FIRES:
            self.fires.append((int(x), int(y), size))

    def land(self, shot):
        x, y, kind, payload = int(shot[0]), int(shot[4]), shot[5], shot[6]
        if kind == "arrow":
            if payload is not None and payload.state != "dead" and payload in self.units and self.may_die(payload):
                self.kill(payload)
            elif y >= self.low and len(self.stuck) < MAX_STUCK:
                self.stuck.append((x, y, "/" if shot[2] < 0 else "\\"))
            return
        self.puff(x, y, 8, "dust")
        if payload == "gate":
            self.gate = "broken"
            self.puff(x, y, 10, "dust")
        elif (x, y) in self.stone:
            for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0)):
                if (x + dx, y + dy) in self.stone and len(self.damage) < MAX_DAMAGE and self.rng.random() < 0.8:
                    self.damage.append((x + dx, y + dy, self.rng.choice("#x%:")))
        else:
            near = [u for u in self.units if u.state != "dead" and not u.safe
                    and abs(u.x + u.width / 2 - x) < 3 and abs(u.row - y) < 3]
            if near and self.may_die(near[0]) and self.phase in ("volley", "melee"):
                self.kill(near[0])

    # ---- the ten ways it can end

    def end_stormed(self, at):
        rng = self.rng
        if at(0):
            self.bias, self.tempo = 0.92, 2.5
            self.keep = [max(3, int(self.alive(0) * 0.7)), 0]
            self.fire_engine("gate")
        if at(5):
            self.gate = "broken"
        if at(6):
            self.cease()
            self.withdraw(1, 1.7)
            for i, unit in enumerate(u for u in self.units if u.side == 0 and u.state != "dead"):
                if unit.kind in FIGHTERS and i % 3:
                    unit.go(self.gateX - unit.width // 2 + 1, self.low, pace=1.4, leave=True)
                else:
                    unit.go(min(unit.x + self.cols * 0.2, self.cx0 - rng.uniform(4, 16)))
        if at(9):
            self.wallManned = False
        for seconds in (9, 11, 12.5, 14):
            if at(seconds) and self.wallCells:
                x, y = rng.choice(self.wallCells)
                self.ignite(x, y, rng.randint(1, 3))
        if at(13):
            self.owner = 0
        if at(14):
            self.cheer(0)

    def end_repelled(self, at):
        if at(0):
            self.bias, self.tempo = 0.1, 2.0
            self.keep = [max(3, int(self.alive(0) * 0.45)), self.alive(1)]
            self.wallRate, self.wallAim = 3.0, 0.35
        if at(7):
            rate = self.wallRate
            self.cease()
            self.wallRate = rate
            self.withdraw(0, 1.8)
            if self.engine is not None:
                self.engine["burnt"] = True
                self.ignite(self.engine["x"] + 5, self.engine["row"] - 1, 3)
        if at(9):
            self.cheer(1)
        if at(13):
            self.wallRate = 0.0

    def end_relief(self, at):
        rng = self.rng
        if at(0) and self.big:
            self.bias, self.tempo = 0.06, 2.5
            for i in range(max(3, min(8, self.cols // 25))):
                rider = self.add(1, "knight", -12.0 - 7 * i, rng.randint(self.low, self.high))
                rider.face = rider.dir = 1
            self.keep = [max(2, int(self.alive(0) * 0.3)), self.alive(1)]
            self.fighting = True
        if at(11):
            self.cease()
            for unit in self.units:
                if unit.side == 0 and unit.state != "dead":
                    unit.state = "yield"
            self.cheer(1)

    def end_truce(self, at):
        if at(0):
            self.cease()
            if self.big:
                middle = (self.cols * 0.3 + self.cx0) / 2
                for side, x, target in ((0, self.cols * 0.08, middle - 4), (1, self.gateX, middle + 1)):
                    herald = self.add(side, "herald", x, self.low if side else self.mid)
                    herald.safe = True
                    herald.speed = max(4.0, abs(target - x) / 6.0)
                    herald.go(target, self.mid)
        if at(10):
            heralds = [u for u in self.units if u.kind == "herald"]
            self.units = [u for u in self.units if u.kind != "herald"]
            self.withdraw(0)
            self.withdraw(1)
            self.units += heralds
        if at(14):
            self.withdraw(0)
            self.withdraw(1)

    def end_duel(self, at):
        rng = self.rng
        winner = 0 if self.ending == "duel_attacker" else 1
        if at(0):
            self.cease()
            for unit in self.units:
                if unit.state != "dead" and not unit.exit:
                    if unit.side == 0:
                        unit.go(rng.uniform(0.04, 0.26) * self.cols)
                    else:
                        unit.go(self.cx0 - rng.uniform(2, max(3.0, self.cols * 0.1)))
        if at(4.5) and self.big:
            a = self.add(0, "knight", self.cols * 0.28, self.mid)
            d = self.add(1, "knight", max(a.x + 2, self.cx0 - 14.0), self.mid)
            a.safe = d.safe = True
            a.speed = d.speed = 20.0
            self.duel = {"a": a, "d": d, "ax": a.x, "dx": d.x, "stage": 0, "wait": 0.0}
            a.go(d.x)
            d.go(a.x)
        duel = self.duel
        if duel is not None:
            a, d = duel["a"], duel["d"]
            clash = ((a.x + d.x) / 2 + 5, self.mid - 2)
            if duel["stage"] == 0 and a.x >= d.x - 3:
                duel["stage"] = 1
                self.puff(clash[0], clash[1], 6, "spark")
            elif duel["stage"] == 1 and not a.moving and not d.moving:
                duel["wait"] += self.pt - self.prevPt
                if duel["wait"] > 1.0:
                    duel["stage"] = 2
                    a.go(duel["ax"])
                    d.go(duel["dx"])
            elif duel["stage"] == 2 and a.x <= d.x + 3:
                duel["stage"] = 3
                self.puff(clash[0], clash[1], 10, "spark")
                self.kill(d if winner == 0 else a)
        if at(16):
            self.cheer(winner)
            self.withdraw(1 - winner)
        if at(21) and winner == 0:
            self.owner = 0
            self.wallManned = False

    def end_rain(self, at):
        rng = self.rng
        if at(0):
            self.set_mood("storm", 3.0)
            self.raining = True
            self.tempo = 0.6
            self.drops = [[rng.uniform(0, self.cols), rng.uniform(0, self.rows)] for _ in range(self.cols * self.rows // 45)]
        if at(5):
            self.cease()
        if at(6):
            self.withdraw(0, 1.0)
            self.withdraw(1, 1.0)

    def end_night(self, at):
        rng = self.rng
        if at(0):
            self.set_mood("dusk", 4.0)
        if at(5):
            self.cease()
            self.withdraw(1, 1.0)
            for unit in self.units:
                if unit.side == 0 and unit.state != "dead":
                    unit.go(rng.uniform(0.03, 0.3) * self.cols, rng.randint(self.low, self.high))
        if at(9):
            self.set_mood("night", 5.0)
        if at(11) and self.big:
            self.torches = True
            for i, part in enumerate((0.05, 0.15, 0.25)):
                x, row = int(self.cols * part), min(self.high, self.low + 2 + (i % 2) * 2)
                self.tents.append((x, row))
                self.ignite(x + 9, min(self.high, row + 1), 1)
        if at(14):
            self.gate = "closed"

    def end_dragon(self, at):
        if at(0) and self.big:
            perch = ((self.keep0 + self.keep1) // 2 - DRAGON_W // 2, max(1, self.keepTop - 2))
            self.dragon = {
                "x": -DRAGON_W - 4.0, "y": self.rows * 0.12, "dir": 1, "leg": 0, "cool": 0.0, "clock": 0.0,
                "path": [(self.cx0 - DRAGON_W - 6.0, self.rows * 0.3, 20.0), (perch[0], perch[1], 12.0)],
            }
        if at(1.5):
            self.cease()
            self.withdraw(0, 1.9)
            self.withdraw(1, 1.9)

    def end_crows(self, at):
        if at(0):
            self.bias, self.tempo = 0.5, 3.0
            self.keep = [1, 1]
        if at(4):
            self.crowing = True
        if at(13):
            self.cease()
            self.withdraw(0, 0.45)
            self.withdraw(1, 0.45)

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
        if phase == "muster":
            if self.pt >= MUSTER:
                self.enter("volley")
        elif phase == "volley":
            if self.pt >= VOLLEY:
                self.enter("melee")
        elif phase == "melee":
            if self.pt >= MELEE:
                self.enter("ending")
        elif phase == "ending":
            script, seconds, _ = ENDINGS[self.ending]
            getattr(self, "end_" + script)(self.at)
            if self.pt >= seconds:
                self.enter("after")
        elif phase == "after" and self.pt >= AFTER:
            self.phase = "fadeout"

        self.step_units(dt)
        if self.fighting:
            self.step_combat(dt)
        self.step_shooting(dt)
        self.step_air(dt)

    def step_units(self, dt):
        rng = self.rng
        for item in self.sortie:
            item[0] -= dt
        for item in [item for item in self.sortie if item[0] <= 0]:
            self.sortie.remove(item)
            unit = self.add(1, item[1], self.gateX - WIDTHS[item[1]] // 2 + 1, self.low)
            unit.ready = False
            if item[1] == "banner":
                unit.go(self.cx0 - rng.uniform(3, 10), rng.randint(self.low, self.high))
            else:
                unit.go(self.cx0 * rng.uniform(0.62, 0.92), rng.randint(self.low, self.high), 1.5)
        for unit in self.units[:]:
            if unit.update(dt):
                unit.ready = True
                if unit.exit:
                    self.units.remove(unit)

    def step_combat(self, dt):
        rng = self.rng
        live = [u for u in self.units if u.state in ("march", "fight") and u.kind in FIGHTERS and not u.exit and u.ready]
        foes = ([u for u in live if u.side == 1], [u for u in live if u.side == 0])
        taken = {}
        for unit in live:
            if unit.foe is not None:
                taken[unit.foe] = taken.get(unit.foe, 0) + 1
        for unit in live:
            if unit.state == "dead":
                continue
            foe = unit.foe
            if foe is not None and (foe.state not in ("march", "fight") or foe.exit):
                foe = unit.foe = None
                if unit.state == "fight":
                    unit.go(unit.x)
            if unit.state == "fight":
                if foe is None:
                    unit.go(unit.x)
                    continue
                unit.timer -= dt
                if unit.timer <= 0:
                    self.resolve(unit, foe)
                continue
            if foe is None:
                # One on one: a man with no free foe waits his turn, so the lines meet along their length.
                others = [f for f in foes[unit.side] if f.state == "march" and not taken.get(f)]
                if not others:
                    continue
                centre = unit.x + unit.width / 2
                foe = unit.foe = min(others, key=lambda f: abs(f.x + f.width / 2 - centre) * 0.5 + 3 * abs(f.row - unit.row))
                taken[foe] = 1
                if foe.foe is None:
                    foe.foe = unit
                    taken[unit] = 1
            unit.tx = foe.x - unit.width if unit.x < foe.x else foe.x + foe.width
            # When two units hunt each other only the attacker changes rows, or they would swap for ever.
            unit.trow = unit.row if foe.foe is unit and unit.side == 1 else foe.row
            if abs(unit.x - unit.tx) < 1.2 and unit.row == foe.row:
                unit.state = "fight"
                unit.dir = 1 if foe.x > unit.x else -1
                unit.timer = rng.uniform(2.0, 5.0) / self.tempo
                if foe.state == "march":
                    foe.state = "fight"
                    foe.foe = unit
                    foe.dir = -unit.dir
                    foe.timer = unit.timer + 9.0

    def resolve(self, unit, foe):
        """End one fight: somebody falls, unless both sides are down to the men they must keep."""
        attackerWins = self.rng.random() < self.bias
        winner, loser = (unit, foe) if (unit.side == 0) == attackerWins else (foe, unit)
        if not self.may_die(loser):
            winner, loser = loser, winner
            if not self.may_die(loser):
                unit.timer = self.rng.uniform(1.5, 3.5) / self.tempo
                return
        self.kill(loser)
        winner.go(winner.x)

    def step_shooting(self, dt):
        rng = self.rng
        if self.wallRate > 0 and self.wallManned and self.archerXs and self.big:
            self.wallCool -= dt * self.wallRate
            if self.wallCool <= 0:
                self.wallCool = rng.uniform(0.5, 1.4)
                targets = [u for u in self.units if u.side == 0 and u.state != "dead" and u.x > 0]
                if targets:
                    target = rng.choice(targets)
                    victim = target if rng.random() < self.wallAim and not target.safe else None
                    spread = 0.0 if victim else rng.uniform(-5, 5)
                    self.launch(rng.choice(self.archerXs), self.wallTop - 1, target.x + 1 + spread, target.row - 1, 55.0, "arrow", victim)
        for unit in self.units:
            if unit.kind != "archer" or unit.side != 0:
                continue
            unit.aim = max(0.0, unit.aim - dt)
            if not self.shooting or unit.state != "march" or unit.moving or unit.exit:
                continue
            unit.cool -= dt
            if unit.cool <= 0:
                unit.cool = rng.uniform(2.0, 4.5)
                unit.aim = 0.5
                out = [u for u in self.units if u.side == 1 and u.state in ("march", "fight")]
                if out and rng.random() < 0.5:
                    target = rng.choice(out)
                    victim = target if rng.random() < 0.1 and not target.safe else None
                    self.launch(unit.x + 2, unit.row - 2, target.x + 1, target.row - 1, 55.0, "arrow", victim)
                else:
                    self.launch(unit.x + 2, unit.row - 2, rng.uniform(self.cx0, self.cx1), self.wallTop - rng.randint(0, 1), 55.0, "arrow")
        engine = self.engine
        if engine is not None:
            engine["swing"] = max(0.0, engine["swing"] - dt)
            if self.phase in ("volley", "melee") and not engine["burnt"]:
                engine["cool"] -= dt
                if engine["cool"] <= 0:
                    engine["cool"] = rng.uniform(4.5, 7.5)
                    self.fire_engine("wall")

    def step_air(self, dt):
        rng = self.rng
        cols, rows = self.cols, self.rows
        for shot in self.shots[:]:
            shot[0] += shot[2] * dt
            shot[1] += shot[3] * dt
            shot[3] += GRAVITY * dt
            if (shot[3] > 0 and shot[1] >= shot[4]) or shot[1] > rows + 2 or not -8 < shot[0] < cols + 8:
                self.shots.remove(shot)
                self.land(shot)
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[4] -= dt
            if p[5] != "smoke":
                p[3] += 9.0 * dt
        self.particles = [p for p in self.particles if p[4] > 0]
        for x, y, size in self.fires:
            if rng.random() < dt * 1.3:
                self.puff(x, y - size - 1, 1, "smoke")

        if self.raining:
            for drop in self.drops:
                drop[1] += 34.0 * dt
                drop[0] -= 8.0 * dt
                if drop[1] >= rows:
                    drop[0], drop[1] = rng.uniform(0, cols + 8), drop[1] - rows
            self.nextBolt -= dt
            if self.bolt is not None:
                self.bolt[1] -= dt
                if self.bolt[1] <= 0:
                    self.bolt = None
            if self.nextBolt <= 0 and cols > 4:
                self.nextBolt = rng.uniform(2.5, 6.0)
                x, cells = rng.randrange(cols), []
                for y in range(self.horizon):
                    move = rng.randint(-1, 1)
                    x = max(0, min(cols - 1, x + move))
                    cells.append((x, y, "\\|/"[1 - move]))
                self.bolt = [cells, 0.25]

        if self.crowing:
            self.nextCrow -= dt
            if self.nextCrow <= 0 and len(self.crows) < MAX_CROWS and cols:
                self.nextCrow = rng.uniform(0.5, 1.2)
                fallen = [u for u in self.units if u.state == "dead"]
                if fallen:
                    body = rng.choice(fallen)
                    tx, ty = body.x + rng.randint(0, 2), body.row - 1
                else:
                    tx, ty = rng.uniform(0, cols), rng.randint(min(self.low, rows - 1), rows - 1)
                self.crows.append([rng.uniform(0, cols), -1.0, float(tx), float(ty), rng.uniform(0, 1)])
        for crow in self.crows:
            crow[4] += dt
            dx, dy = crow[2] - crow[0], crow[3] - crow[1]
            crow[0] += max(-16 * dt, min(16 * dt, dx))
            crow[1] += max(-7 * dt, min(7 * dt, dy))

        dragon = self.dragon
        if dragon is not None:
            dragon["clock"] += dt
            tx, ty, speed = dragon["path"][dragon["leg"]]
            dx, dy = tx - dragon["x"], (ty - dragon["y"]) * 2
            distance = math.hypot(dx, dy)
            if distance <= speed * dt:
                dragon["x"], dragon["y"] = tx, ty
                if dragon["leg"] < len(dragon["path"]) - 1:
                    dragon["leg"] += 1
                else:
                    dragon["dir"] = -1  # perched on the keep, looking over the field
            else:
                dragon["x"] += dx / distance * speed * dt
                dragon["y"] += dy / distance * speed * dt / 2
                if abs(dx) > 0.5:
                    dragon["dir"] = 1 if dx > 0 else -1
            mouth = dragon["x"] + DRAGON_W + 1
            if dragon["leg"] == 0 and mouth > cols * 0.1:
                dragon["cool"] -= dt
                if dragon["cool"] <= 0:
                    dragon["cool"] = 0.22
                    gx, gy = mouth + rng.uniform(2, 10), rng.randint(self.low, self.high)
                    self.ignite(gx, gy, rng.randint(1, 2))
                    for i in range(1, 5):
                        if len(self.particles) < MAX_PARTICLES:
                            t = i / 5
                            self.particles.append([mouth + (gx - mouth) * t, dragon["y"] + (gy - dragon["y"]) * t, 6.0, 4.0, 0.3, "flame"])
                    for unit in self.units:
                        if unit.state != "dead" and abs(unit.x + unit.width / 2 - gx) < 4 and abs(unit.row - gy) <= 2:
                            if rng.random() < 0.6:
                                self.kill(unit)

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

    def draw_castle(self, chars, fgs, bgs):
        """The parts of the castle that change: scars, gate, men on the wall, banners."""
        cols, rows, tint = self.cols, self.rows, self.tint
        k = self.mood[2]
        for x, y, ch in self.damage:
            chars[y][x] = ch
            fgs[y][x] = shade(tint["scar"], 0.5)
            bgs[y][x] = tint["scar"]
        for y in range(self.gateTop, self.baseRow + 1):
            for x in range(self.gate0, self.gate1 + 1):
                if self.gate == "closed":
                    bgs[y][x] = tint["wood"]
                    chars[y][x] = "=" if y == self.gateTop else ("|" if (x - self.gate0) % 2 == 0 else " ")
                    fgs[y][x] = tint["woodDark"]
                else:
                    bgs[y][x] = GATE_DARK
                    chars[y][x] = " "
                    if self.gate == "open" and y == self.gateTop:
                        chars[y][x] = "v"
                        fgs[y][x] = tint["steel"]
                    elif self.gate == "broken" and y == self.baseRow:
                        chars[y][x] = "#x,/"[x % 4]
                        fgs[y][x] = tint["wood"]
        tick = int(self.clock * 6)
        if self.wallManned:
            for x in self.archerXs:
                chars[self.wallTop][x] = "o"
                fgs[self.wallTop][x] = tint["skin"]
                chars[self.wallTop][x + 1] = "("
                fgs[self.wallTop][x + 1] = tint["wood"]
        if self.torches:
            for i, x in enumerate(self.archerXs[::2]):
                chars[self.wallTop][x] = "*'"[(tick + i) % 2]
                fgs[self.wallTop][x] = FIRE[(tick + i) % 2]
        colour = shade(self.houses[self.owner][1], max(k, 0.6))
        dark = shade(colour, 0.6)
        for px, py in self.poles:
            for r in range(2):
                for i in range(4):
                    x, y = px + 1 + i, py - 3 + r
                    if 0 <= x < cols and 0 <= y < rows:
                        bgs[y][x] = colour
                        chars[y][x] = "~" if (i + tick + r) % 3 == 0 else " "
                        fgs[y][x] = dark

    def draw_engine(self, chars, fgs, bgs):
        """The trebuchet, and the camp once night has fallen."""
        for x, row in self.tents:
            self.stamp(chars, fgs, bgs, self.tentArt, x, row)
        engine = self.engine
        if engine is not None:
            self.stamp(chars, fgs, bgs, self.engineArt["loosed" if engine["swing"] > 0 or engine["burnt"] else "cocked"], engine["x"], engine["row"])

    def draw_arrows(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        arrow = self.tint["arrow"]
        for x, y, ch in self.stuck:
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = self.tint["stuck"]
        for sx, sy, vx, vy, _, kind, _ in self.shots:
            x, y = int(sx), int(sy)
            if 0 <= x < cols and 0 <= y < rows:
                if kind == "stone":
                    chars[y][x] = "O"
                    fgs[y][x] = self.tint["steel"]
                else:
                    chars[y][x] = "-" if abs(vy) * 4 < abs(vx) else ("/" if vx * vy < 0 else "\\")
                    fgs[y][x] = arrow

    def draw_fires(self, chars, fgs, bgs):
        """Flames, then whatever drifts: dust, smoke, sparks."""
        cols, rows = self.cols, self.rows
        tick = int(self.clock * 9)
        for fx, fy, size in self.fires:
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
                    chars[y][x] = "~" if life > 1.2 else "'"
                    fgs[y][x] = mix(SMOKE, bgs[y][x], 0.2 if life > 1.2 else 0.6)
                elif kind == "dust":
                    chars[y][x] = ":" if life > 0.4 else "."
                    fgs[y][x] = DUST
                else:
                    chars[y][x] = "*" if kind == "spark" or life > 0.15 else "'"
                    fgs[y][x] = FIRE[0 if kind == "spark" else 1]

    def draw_sky(self, chars, fgs, bgs):
        """What comes from above: crows, the dragon, rain and lightning."""
        cols, rows = self.cols, self.rows
        for cx, cy, tx, ty, age in self.crows:
            x, y = int(cx), int(cy)
            if 0 <= x < cols and 0 <= y < rows:
                landed = abs(cx - tx) < 0.5 and abs(cy - ty) < 0.5
                chars[y][x] = ("w" if int(age * 1.5) % 4 else "m") if landed else "v^"[int(age * 7) % 2]
                fgs[y][x] = CROW
        dragon = self.dragon
        if dragon is not None:
            perched = dragon["leg"] == len(dragon["path"]) - 1 and dragon["dir"] < 0 and dragon["x"] == dragon["path"][-1][0]
            beat = 1.2 if perched else 4.0
            pose = "up" if perched and int(dragon["clock"] * beat) % 4 else ("up", "down")[int(dragon["clock"] * beat) % 2]
            self.stamp(chars, fgs, bgs, self.dragonArt[pose][1 if dragon["dir"] > 0 else 0], int(dragon["x"]), int(dragon["y"]))
        for dx, dy in self.drops:
            x, y = int(dx), int(dy)
            if 0 <= x < cols and 0 <= y < rows and chars[y][x] == " ":
                chars[y][x] = "/"
                fgs[y][x] = RAIN
        if self.bolt is not None:
            for x, y, ch in self.bolt[0]:
                if 0 <= x < cols and 0 <= y < rows:
                    chars[y][x] = ch
                    fgs[y][x] = BOLT

    def caption(self):
        attackers, defenders = self.houses[0][0], self.houses[1][0]
        if self.phase == "muster" and self.pt < 8.0:
            return "The Siege of %s, A.D. %d: the %s against the %s" % (self.place, self.year, attackers, defenders)
        if self.phase in ("after", "fadeout"):
            return ENDINGS[self.ending][2].format(a=attackers, d=defenders, p=self.place)
        return ""

    def features(self):
        return [(Unit, "draw"), (War, "draw_castle"), (War, "draw_arrows"), (War, "draw_engine"), (War, "draw_fires")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        if self.base is None:
            return [[" "] * cols for _ in range(rows)], [[0] * cols for _ in range(rows)], [[0] * cols for _ in range(rows)]
        chars = [row[:] for row in self.base[0]]
        fgs = [row[:] for row in self.base[1]]
        bgs = [row[:] for row in self.base[2]]
        if self.big:
            self.draw_castle(chars, fgs, bgs)
            self.draw_engine(chars, fgs, bgs)
        # The fallen lie underfoot; the living are painted back to front.
        for unit in sorted(self.units, key=lambda u: (u.state != "dead", u.row)):
            unit.draw(chars, fgs, bgs)
        self.draw_arrows(chars, fgs, bgs)
        self.draw_fires(chars, fgs, bgs)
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
            if self.phase in ("muster", "volley"):
                self.enter("melee")
            if self.phase == "melee":
                self.enter("ending")
        elif key == "v" and self.big:
            self.volley(self.rng.uniform(self.cx0, self.cx1), self.wallTop, 0)
            self.volley(self.rng.uniform(0.2, 0.6) * self.cx0, self.mid, 1)
        elif key == "t":
            self.fire_engine("wall")

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows) or not self.big:
            return
        if button == 1:
            # arrows fly at the click from the other side of the field
            self.volley(col, row, 0 if col >= self.cx0 * 0.6 else 1)
        else:
            self.fire_engine("spot", col, row)


SCENE = War
