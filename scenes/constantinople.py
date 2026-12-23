"""Constantinople, 29 May 1453: the last night of the siege, told through its stories.

Every night runs the same way until its climax: the camp before the land walls,
the great bombard working on the wall, waves of janissaries at the breach and the
ladders. Then one of six stories decides it: the bombard opens the wall, the
ships hauled over the hill take the Golden Horn, the Kerkoporta is found open,
the moon darkens and the light leaves the great church, the emperor's last
charge, or Giustiniani is carried from the breach. The city falls at dawn each
time; which story is told changes, and never repeats one of the last three.
`history` holds the recent ones, and the Windows screensaver keeps it on disk.

Left click draws arrows from the wall to that spot, right click or b fires the
bombard, e or space brings the climax on now, n starts a new night.
"""

import math
import random

from engine import Scene, mix, rgb, shade

GRAVITY = 26.0
FADE_SECONDS = 1.5
FADE_STEPS = 12
SKY_BANDS = 6
FIELD_BANDS = 4
AVOID = 3  # a story does not come back within this many nights
HISTORY = 6
CAMP, BOMBARD, ASSAULT, FALL = 20.0, 35.0, 45.0, 18.0
REFRESH_SECONDS = 0.4
MAX_SHOTS = 60
MAX_PARTICLES = 240
MAX_FIRES = 30
MAX_STUCK = 60
MAX_DAMAGE = 70
MAX_MARCHERS = 60
MAX_FALLEN = 45

# sky at the top, in the middle and at the horizon
NIGHT = (rgb(12, 14, 34), rgb(40, 32, 66), rgb(140, 78, 66))
DAWN = (rgb(70, 96, 150), rgb(196, 160, 160), rgb(250, 196, 124))
FIELD_FAR = rgb(96, 114, 72)
FIELD_NEAR = rgb(52, 70, 50)
GRASS = rgb(150, 164, 100)
STAR = rgb(200, 204, 224)
MOON = rgb(232, 208, 170)
MOON_DARK = rgb(112, 36, 32)
WATER = rgb(48, 80, 138)
WAVE = rgb(126, 160, 210)
CHAIN = rgb(196, 198, 206)
HILL = rgb(56, 82, 70)
HULL = rgb(150, 104, 62)
SAIL = rgb(226, 214, 188)
ROOF = rgb(60, 54, 80)
WINDOW = rgb(250, 206, 110)
DOME = rgb(196, 168, 176)
DOME_LIT = rgb(250, 222, 206)
DOME_DARK = rgb(140, 122, 136)
GLOW = rgb(250, 220, 150)
LIME = rgb(206, 196, 170)
BRICK = rgb(186, 108, 80)
GAP = rgb(30, 26, 30)
RUBBLE = rgb(92, 82, 76)
MOAT = rgb(36, 54, 80)
WOOD = rgb(150, 110, 70)
WOOD_DARK = rgb(90, 62, 40)
BRONZE = rgb(190, 132, 66)
BRONZE_LIT = rgb(244, 186, 100)
STEEL = rgb(200, 204, 210)
SKIN = rgb(228, 190, 150)
CAP = rgb(240, 236, 226)
RED = rgb(190, 44, 44)
GREEN = rgb(70, 130, 92)
MAIL = rgb(96, 110, 150)
PURPLE = rgb(140, 62, 176)
GOLD = rgb(246, 204, 84)
SILVER = rgb(230, 230, 224)
CANVAS = rgb(214, 202, 172)
DUST = rgb(176, 164, 140)
SMOKE = rgb(120, 118, 122)
FIRE = [rgb(255, 228, 110), rgb(250, 150, 40), rgb(210, 70, 30)]
EMBER = rgb(130, 44, 20)
ARROW = rgb(236, 226, 196)
CAPTION_FG = rgb(238, 222, 182)
CAPTION_BG = rgb(26, 22, 20)

TITLE = "Constantinople, 29 May 1453"
# name: (seconds the story plays, caption)
STORIES = {
    "bombard": (19.0, "The great gun breaks the wall by the Gate of St. Romanus. The janissaries pour through."),
    "ships": (21.0, "The ships that crossed the hill hold the Golden Horn. The walls are too thinly manned."),
    "kerkoporta": (20.0, "The Kerkoporta is found unbarred. A banner rises on the tower above it."),
    "omens": (23.0, "The moon is darkened, and the light is seen to leave the great church."),
    "charge": (25.0, "The emperor casts off the purple and charges into the breach. He is not seen again."),
    "giustiniani": (19.0, "Giustiniani is wounded and carried to his ship. The line at the breach gives way."),
}

MIRROR = str.maketrans("/\\()<>[]{}", "\\/)(><][}{")

# Art faces right. W is the cap or helmet, R the coat, o the head; other characters are drawn as themselves.
ART = {
    "a": [" W ", " o ", "/R|", "/ \\"],
    "b": [" W ", " o ", "/R|", " | "],
    "hit1": [" W ", " o/", "/R ", "/ \\"],
    "hit2": [" W ", " o ", "/R-", "/ \\"],
    "cheer1": [" W ", "\\o/", " R ", "/ \\"],
    "cheer2": [" W ", " o ", "/R\\", "/ \\"],
    "dead": ["_RoW"],
}
LOOKS = {
    "jan": (CAP, RED),
    "jan2": (CAP, GREEN),
    "guard": (STEEL, MAIL),
    "emperor": (GOLD, PURPLE),
    "genoese": (STEEL, SILVER),
}
SHIP_ART = {
    "afloat": ["  SS|  ", " SSS|  ", "HHHHHHH", " HHHHH "],
    "ashore": ["    |  ", "    |  ", "HHHHHHH", " HHHHH "],  # sail struck for the haul
}
TENT_ART = ["   (   ", "   |   ", "  CCC  ", " CCCCC ", "CCCdCCC"]
PAVILION_ART = [
    "       (       ",
    "       |       ",
    "     RRRRR     ",
    "   RRGRRRGRR   ",
    "  RRRRRRRRRRR  ",
    " RRGRRdddRRGRR ",
    "RRRRRRdddRRRRRR",
]


def build(art, palette):
    """Return (cells facing left, cells facing right); dy counts up from the last row."""
    width = max(len(line) for line in art)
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


class Dim(dict):
    """Colour -> the same colour at a fixed brightness, worked out once per colour."""

    def __init__(self, k):
        super().__init__()
        self.k = k

    def __missing__(self, colour):
        value = self[colour] = shade(colour, self.k)
        return value


class Unit:
    """One man. x is the left edge, row is where the feet stand."""

    def __init__(self, scene, side, look, x, row):
        self.scene, self.side, self.look = scene, side, look
        self.x = float(x)
        self.row = int(row)
        self.rowF = float(row)
        self.tx = self.x
        self.trow = self.row
        self.speed = 6.5
        self.pace = 1.0
        self.state = "march"  # march, fight, climb, cheer, dead
        self.goal = None  # breach, ladder, gate: what to do on arriving
        self.ladder = 0
        self.face = 1 if side == 0 else -1
        self.dir = self.face
        self.clock = scene.rng.uniform(0.0, 1.0)
        self.timer = 0.0
        self.exit = False
        self.moving = False

    def go(self, x, row=None, pace=1.0, leave=False):
        self.state = "march"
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
            step = 3.5 * max(1.0, self.pace) * dt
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
        elif self.moving or state == "climb":
            pose = "ab"[int(self.clock * (7.0 if self.pace > 1.4 else 3.5)) % 2]
        else:
            pose = "a"
        return self.scene.sprites[self.look][pose][1 if self.dir > 0 else 0]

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


class Constantinople(Scene):
    name = "constantinople 1453"
    keys = "click arrows  rclick/b bombard  e climax  n new night"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.clock = 0.0
        self.history = []  # stories already told, oldest first
        self.story = None
        self.base = None
        self.layoutSeed = rng.random()
        self.dims = [Dim(i / FADE_STEPS) for i in range(FADE_STEPS)]
        self.sprites = {}
        self.reset()

    def reset(self):
        self.phase = "camp"
        self.pt = self.prevPt = 0.0
        self.fade = 0.0
        self.units = []
        self.shots = []
        self.particles = []
        self.fires = []
        self.stuck = []
        self.damage = []
        self.ladders = [False, False, False]
        # how far each has come: below 0 still afloat in the Bosphorus, 0 to 1 over the ridge, 2 at its station
        self.ships = [0.45, 0.0, -0.6]
        self.shipHaste = 1.0
        self.shipsFire = False
        self.shipCool = 1.0
        self.dawn = 0.0
        self.eclipse = 0.0
        self.glow = 0.5
        self.aims = {"dawn": (0.0, 0.1), "eclipse": (0.0, 0.2), "glow": (0.5, 0.25)}
        self.stale = False
        self.staleFor = 0.0
        self.lightLeaving = False
        self.breach = 0.0  # 0 whole wall, 1 open to the ground; only a hit from the gun raises it
        self.breachCap = 0.45
        self.gunShots = 0
        self.battering = False
        self.stockade = True
        self.gateOpen = False
        self.gateBanner = False
        self.through = False  # the breach no longer holds
        self.over = False  # the ladders no longer fail
        self.assault = False
        self.waveCool = 0.5
        self.wallRate = 0.0
        self.wallCool = 1.0
        self.manned = 1.0
        self.mannedAim = 1.0
        self.owner = 1
        self.gunCool = 1.5
        self.gunFlash = 0.0
        self.gunOn = False
        self.emperor = None
        self.captain = None
        self.posted = False
        self.companions = []
        self.strike = 0.0

    # ---- layout and the still parts

    def resize(self, cols, rows):
        if (cols, rows) == (self.cols, self.rows) and self.base is not None:
            return
        self.cols, self.rows = cols, rows
        horizon = self.horizon = min(rows - 1, max(1, int(rows * 0.52)))
        floor = rows - horizon
        self.big = cols >= 60 and rows >= 18
        self.wx0 = int(cols * 0.53)
        width = self.wallW = cols - self.wx0
        self.oBase = min(rows - 5, horizon + int(floor * 0.35))
        self.oTop = self.oBase - max(4, rows // 9)
        self.iTop = self.oTop - max(4, int(rows * 0.15))
        self.tTop = self.iTop - max(3, rows // 9)
        self.high = rows - 2
        self.low = min(self.high, self.oBase + 3)
        self.bx = self.wx0 + int(width * 0.36)
        self.bHalf = max(4, width // 8)
        self.kx = self.wx0 + int(width * 0.74)
        self.ladderXs = [self.wx0 + int(width * part) for part in (0.08, 0.56, 0.82)]
        self.domeX = self.wx0 + int(width * 0.68)
        self.domeRy = max(3, rows // 7)
        self.bodyTop = self.iTop - max(2, rows // 10)
        self.domeTop = self.bodyTop - max(1, rows // 18) - self.domeRy
        # the ridge behind Galata, with the Bosphorus on its left and the Golden Horn on its right
        self.hillX0 = int(cols * 0.06)
        self.hillW = max(8, int(cols * 0.2))
        self.waterX0 = int(cols * 0.23)
        self.towerW = max(6, width // 9)
        self.towers = [self.wx0 + int(width * part) for part in (0.0, 0.5, 0.78)]
        self.smallW = max(4, width // 13)
        self.smalls = [self.wx0 + int(width * part) for part in (0.14, 0.62, 0.92)]
        self.gunX = int(cols * 0.29)
        self.gunLen = max(10, int(cols * 0.12))
        self.gunRow = min(self.high, self.low + 8)
        hillH = max(3, rows // 7)
        self.hillTop = [
            horizon - 1 - int(hillH * max(0.0, math.sin(math.pi * x / self.hillW)) ** 0.8) for x in range(self.hillW + 1)
        ]
        blocked = [(x, x + self.smallW) for x in self.smalls] + [(self.bx - self.bHalf - 2, self.bx + self.bHalf + 2)]
        self.menXs = [
            x
            for x in range(self.wx0 + 2, cols - 2)
            if (x - self.wx0) % 4 == 2 and not any(a - 1 <= x <= b + 1 for a, b in blocked)
        ]
        self.start_night(self.story is None)

    def start_night(self, fresh):
        """Set the field for a night; a fresh one gets a new story for its climax."""
        if fresh:
            recent = self.history[-AVOID:]
            choices = [name for name in STORIES if name not in recent] or list(STORIES)
            self.story = self.rng.choice(choices)
            self.history.append(self.story)
            del self.history[:-HISTORY]
        self.reset()
        self.refresh()
        if self.big:
            for i in range(3):
                self.ignite(int(self.cols * (0.07 + 0.09 * i)), min(self.high, self.low + 3 + (i % 2) * 5), 1)

    def light(self):
        return 0.7 + 0.27 * self.dawn

    def refresh(self):
        """Rebuild everything that depends on the light: sprites and the still layer."""
        k = self.light()
        self.stale = False
        self.staleFor = 0.0
        self.sprites = {}
        for look, (cap, coat) in LOOKS.items():
            palette = {
                "*": shade(STEEL, k),
                "o": ("o", shade(SKIN, k), None),
                "W": (" ", 0, shade(cap, k)),
                "R": (" ", 0, shade(coat, k)),
                "|": ("|", shade(WOOD, k), None),
            }
            self.sprites[look] = {pose: build(art, palette) for pose, art in ART.items()}
        palette = {"*": shade(SAIL, k), "H": (" ", 0, shade(HULL, k)), "S": (" ", 0, shade(SAIL, k))}
        self.shipArt = {pose: build(art, palette)[1] for pose, art in SHIP_ART.items()}
        self.tint = {name: shade(colour, k) for name, colour in (
            ("wood", WOOD), ("woodDark", WOOD_DARK), ("steel", STEEL), ("skin", SKIN), ("rubble", RUBBLE),
            ("bronze", BRONZE), ("bronzeLit", BRONZE_LIT), ("moat", MOAT), ("cap", CAP))}
        self.tint["arrow"] = shade(ARROW, max(k, 0.7))
        self.build_base()

    def build_base(self):
        cols, rows, horizon = self.cols, self.rows, self.horizon
        rng = random.Random(self.layoutSeed)  # the same place however often the light changes
        k, dawn = self.light(), self.dawn
        top, middle, low = (mix(NIGHT[i], DAWN[i], dawn) for i in range(3))
        floor = max(1, rows - horizon)
        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]
        bgs = []
        sky = []
        for y in range(rows):
            if y < horizon:
                t = int(y / horizon * SKY_BANDS) / (SKY_BANDS - 1)
                c = mix(top, middle, t * 2) if t < 0.5 else mix(middle, low, min(1.0, t * 2 - 1))
                sky.append(c)
            else:
                band = int((y - horizon) / floor * FIELD_BANDS) / (FIELD_BANDS - 1)
                c = shade(mix(FIELD_FAR, FIELD_NEAR, min(1.0, band)), k)
            bgs.append([c] * cols)

        def put(x, y, ch, fg, bg=None):
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = fg
                if bg is not None:
                    bgs[y][x] = bg

        def fill(x0, y0, x1, y1, bg):
            for y in range(max(0, y0), min(rows, y1 + 1)):
                for x in range(max(0, x0), min(cols, x1 + 1)):
                    chars[y][x] = " "
                    bgs[y][x] = bg

        def stamp(cells, left, base):
            for dx, dy, ch, fg, bg in cells:
                put(left + dx, base + dy, ch, fg, bg)

        spots = [(rng.randrange(cols), rng.randrange(max(1, horizon * 2 // 3))) for _ in range(cols * horizon // 34)]
        if dawn < 0.5:
            for x, y in spots:
                put(x, y, ".+"[(x + y) % 5 == 0], mix(STAR, bgs[y][x], dawn * 1.6))
        grass = shade(GRASS, k)
        for y in range(horizon, rows):
            for x in range(cols):
                if rng.random() < 0.06:
                    put(x, y, rng.choice(".,'\"`"), mix(bgs[y][x], grass, 0.5))
        self.stone = set()
        self.wallCells = []
        self.sky = sky
        if not self.big:
            self.base = (chars, fgs, bgs)
            return

        # the moon; the shadow that crosses it in one of the stories comes from the right
        ry = max(2, rows // 17)
        rx = ry * 2 + 0.5
        mx, my = int(cols * 0.18), max(ry + 1, int(rows * 0.11))
        offset = (1.0 - self.eclipse) * 2.2 * rx
        for y in range(my - ry, my + ry + 1):
            for x in range(int(mx - rx), int(mx + rx) + 1):
                if ((x - mx) / rx) ** 2 + ((y - my) / (ry + 0.2)) ** 2 <= 1 and 0 <= y < horizon and 0 <= x < cols:
                    dark = ((x - mx - offset) / rx) ** 2 + ((y - my) / (ry + 0.2)) ** 2 <= 1
                    put(x, y, " ", 0, mix(MOON_DARK if dark else MOON, bgs[y][x], dawn * 0.75))

        # the Golden Horn, the chain across its mouth, and the ridge behind Galata
        water, wave = shade(WATER, k), shade(WAVE, k)
        for y in range(horizon - 4, horizon):
            for x in list(range(0, self.hillX0 + 3)) + list(range(self.waterX0, self.wx0 + 8)):
                put(x, y, "~" if (x * 3 + y * 5) % 11 == 0 else " ", wave, water)
        for x in range(self.waterX0 + 10, self.wx0 + 8):
            put(x, horizon - 2, "o=" [(x - self.waterX0) % 2], shade(CHAIN, k))
        fill(self.waterX0 + 7, horizon - 7, self.waterX0 + 9, horizon - 1, shade(RUBBLE, k * 1.3))
        fill(self.waterX0 + 6, horizon - 8, self.waterX0 + 10, horizon - 8, shade(LIME, k * 0.8))
        hill = shade(HILL, k)
        for i, top in enumerate(self.hillTop):
            for y in range(max(0, top), horizon):
                put(self.hillX0 + i, y, "^" if rng.random() < 0.1 else " ", shade(hill, 1.4), hill)
            if top < horizon - 1:
                put(self.hillX0 + i, top, "=", shade(WOOD, k), hill)  # the greased timber slipway over the crest

        # the city: roofs, then the great church with its light
        roof = shade(ROOF, k)
        for part, wide, tall in ((0.05, 7, 3), (0.18, 5, 5), (0.27, 9, 2), (0.42, 6, 3), (0.9, 7, 4)):
            x0 = self.wx0 + int(self.wallW * part)
            fill(x0, self.iTop - 1 - tall, x0 + wide, self.iTop, roof)
            put(x0 + 2, self.iTop - tall, " ", 0, WINDOW)
        cx, ry = self.domeX, self.domeRy
        radius = max(6, int(self.wallW * 0.15))
        middleRow = self.domeTop + ry
        reach = rows * 0.24
        if self.glow > 0:
            for y in range(max(0, int(middleRow - reach)), min(horizon, self.iTop)):
                for x in range(max(0, cx - int(reach * 2.2)), min(cols, cx + int(reach * 2.2) + 1)):
                    d = math.hypot((x - cx) / 2.0, y - middleRow)
                    if d < reach:
                        level = int(self.glow * (1 - d / reach) * 11) / 10  # stepped, so runs of cells share a colour
                        if level > 0:
                            bgs[y][x] = mix(bgs[y][x], GLOW, min(0.8, level))
        dome, lit, dark = shade(DOME, k), shade(DOME_LIT, k), shade(DOME_DARK, k)
        for y in range(self.domeTop, self.domeTop + ry + 1):
            half = int(radius * math.sqrt(max(0.0, 1 - ((self.domeTop + ry - y) / (ry + 0.5)) ** 2)))
            fill(cx - half, y, cx + half, y, dome)
            fill(cx - half, y, cx - half + max(1, half // 3), y, lit)
        for side in (-1, 1):
            sx = cx + side * int(radius * 1.3)
            for y in range(self.bodyTop - ry * 2 // 3, self.bodyTop + 1):
                half = int(radius * 0.62 * math.sqrt(max(0.0, 1 - ((self.bodyTop - y) / (ry * 0.7 + 0.5)) ** 2)))
                fill(sx - half, y, sx + half, y, dark)
        fill(cx - radius * 2, self.bodyTop, cx + radius * 2, self.iTop, dark)
        fill(cx - radius - 1, self.domeTop + ry, cx + radius + 1, self.bodyTop - 1, shade(dome, 0.85))
        for x in range(cx - radius + 1, cx + radius, 3):
            put(x, self.bodyTop - 1, " ", 0, WINDOW)
        put(cx, self.domeTop - 1, "+", GOLD)

        # the land walls: bands of stone and brick, the inner wall and its towers behind the outer wall
        lime, brick = shade(LIME, k), shade(BRICK, k)

        def wall(x0, y0, x1, y1, depth):
            for y in range(max(0, y0), min(rows, y1 + 1)):
                for x in range(max(0, x0), min(cols, x1 + 1)):
                    if y == y0 and (x - x0) % 4 >= 2:
                        continue  # the gap between two merlons
                    c = shade(brick if (y1 - y) % 4 == 3 else lime, depth * (1.0 if x - x0 < (x1 - x0) * 0.8 else 0.82))
                    chars[y][x] = "_" if rng.random() < 0.08 else " "
                    fgs[y][x] = shade(c, 0.78)
                    bgs[y][x] = c
                    self.stone.add((x, y))

        wall(self.wx0, self.iTop, cols - 1, self.oTop + 2, 0.62)
        self.flags = []
        for x0 in self.towers:
            wall(x0, self.tTop, x0 + self.towerW, self.oTop + 2, 0.72)
            put(x0 + self.towerW // 2, self.tTop + 3, " ", 0, WINDOW)
            self.flags.append((x0 + self.towerW // 2, self.tTop))
            for y in range(self.tTop - 3, self.tTop):
                put(x0 + self.towerW // 2, y, "|", shade(WOOD_DARK, max(k, 0.7)))
        wall(self.wx0, self.oTop, cols - 1, self.oBase, 0.95)
        for x0 in self.smalls:
            wall(x0, self.oTop - max(2, rows // 18), x0 + self.smallW, self.oBase, 1.0)
        moat = shade(MOAT, k)
        for y in (self.oBase + 1, self.oBase + 2):
            for x in range(self.wx0 - 4, cols):
                put(x, y, "~" if y == self.oBase + 2 and x % 4 == 1 else " ", shade(moat, 1.7), moat)
        fill(self.kx, self.oBase - 3, self.kx + 2, self.oBase, shade(WOOD_DARK, k))
        self.wallCells = sorted(
            (x, y) for x, y in self.stone if abs(x - self.bx) > self.bHalf + 3 and y >= self.oTop + 1
        )

        # the camp: tents, the sultan's pavilion, horsetail standards and crescent banners
        tents = [(0.02, 0.0, CANVAS), (0.12, 0.3, RED), (0.04, 0.75, GREEN), (0.26, 0.05, CANVAS), (0.4, 0.3, CANVAS),
                 (0.16, 1.0, RED), (0.36, 0.9, GREEN), (0.52, 0.0, RED)]
        span = max(0, self.high - self.low)
        for px, py, colour in tents:
            x, y = int(self.wx0 * 0.5 * px * 2) if px < 0.5 else int(self.wx0 * 0.5), self.low - 2 + int(py * span)
            if y - 5 > horizon:
                stamp(build(TENT_ART, {"*": shade(CAP, k), "C": (" ", 0, shade(colour, k)), "d": (" ", 0, shade(GAP, k))})[1], x, y)
        px, py = int(self.wx0 * 0.2), self.low + span // 2
        if py - 7 > horizon:
            palette = {"*": shade(GOLD, k), "R": (" ", 0, shade(RED, k)), "G": (" ", 0, shade(GOLD, k)), "d": (" ", 0, shade(GAP, k))}
            stamp(build(PAVILION_ART, palette)[1], px, py)
            for x in (px - 2, px + 17):
                for y in range(py - 6, py):
                    put(x, y, "|", shade(WOOD, k))
                put(x, py - 7, "o", shade(GOLD, k))
                put(x - 1, py - 6, "}", shade(GAP, 2.2))
                put(x + 1, py - 6, "{", shade(GAP, 2.2))
        red = shade(RED, max(k, 0.7))
        for part, up in ((0.24, 9), (0.58, 2), (0.76, 6), (0.92, -2)):
            x, y = int(self.wx0 * part), self.low - up
            if y - 1 > horizon and y + 3 < rows:
                for i in range(4):
                    put(x, y + i, "|", shade(WOOD, k))
                fill(x + 1, y, x + 5, y + 1, red)
                put(x + 2, y, "(", shade(CAP, k))
                put(x + 3, y, "*", shade(CAP, k))
        self.base = (chars, fgs, bgs)

    # ---- orders

    def at(self, seconds):
        """True on the one step in which the current phase passes that many seconds."""
        return self.prevPt <= seconds < self.pt

    def enter(self, phase):
        self.phase = phase
        self.pt = self.prevPt = 0.0
        if phase == "bombard":
            self.gunOn = True
            self.wallRate = 0.6
        elif phase == "assault":
            self.gunOn = True
            self.assault = True
            self.wallRate = 1.6
            self.breachCap = 0.7
        elif phase == "story":
            self.assault = True
            self.wallRate = 1.6
            self.breachCap = max(self.breachCap, 0.7)
        elif phase == "fall":
            self.break_through()
            self.assault = False
            self.gunOn = False
            self.owner = 0
            self.mannedAim = 0.0
            self.lightLeaving = False
            self.aims["dawn"] = (1.0, 0.11)
            for unit in self.units:
                if unit.side == 0 and unit.state in ("march", "fight") and unit.goal != "ladder":
                    unit.state = "cheer"
                    unit.exit = False

    def man_breach(self):
        """Post the men who hold the breach: the emperor in purple, the Genoese captain in white."""
        if not self.big or self.emperor is not None or self.through:
            return
        for i, look in enumerate(("guard", "guard", "emperor", "genoese", "guard")):
            unit = Unit(self, 1, look, self.bx - 7 + i * 3, self.oBase + 2)
            self.units.append(unit)
            if look == "emperor":
                self.emperor = unit
            elif look == "genoese":
                self.captain = unit

    def batter(self):
        """Turn the gun on the breach without pause until the wall is open to the ground."""
        self.battering = True
        self.gunOn = True
        self.breachCap = 1.0
        self.gunCool = min(self.gunCool, 0.4)

    def break_through(self):
        """The defence gives: the breach lies open, the ladders hold, the wall empties."""
        if self.through:
            return
        self.through = self.over = True
        self.batter()
        self.stockade = False
        self.wallRate = 0.4
        self.mannedAim = min(self.mannedAim, 0.25)
        for unit in self.units:
            if unit.side == 1 and unit.state != "dead":
                unit.state = "dead"
            elif unit.side == 0 and unit.state == "march":
                unit.pace = 1.5

    def launch(self, x0, y0, tx, ty, speed, kind, payload=None):
        if len(self.shots) >= MAX_SHOTS:
            return
        t = max(0.5, abs(tx - x0) / speed)
        self.shots.append([float(x0), float(y0), (tx - x0) / t, (ty - y0) / t - 0.5 * GRAVITY * t, float(ty), kind, payload])

    def fire_gun(self, col=None, row=None):
        """Fire the great bombard at the breach, or at a given spot."""
        if not self.big:
            return
        rng = self.rng
        muzzle = self.gunX + self.gunLen + 2
        self.gunFlash = 0.4
        self.puff(muzzle + 3, self.gunRow - 4, 16, "smoke")
        if col is None:
            self.gunShots += 1
            if self.wallCells and self.gunShots % 3 == 0 and not self.battering:
                col, row = rng.choice(self.wallCells)  # every third shot goes wide of the breach
            else:
                col, row = self.bx + rng.randint(-self.bHalf // 2, self.bHalf // 2), self.oBase - rng.randint(1, 4)
        self.launch(muzzle, self.gunRow - 3, col, row, 46.0, "ball")

    def volley(self, col, row, count=6):
        if not self.big or not self.menXs or self.manned <= 0:
            return
        near = [u for u in self.units if u.side == 0 and u.state in ("march", "fight")
                and abs(u.x + 1 - col) < 4 and abs(u.row - row) < 3]
        victim = self.rng.choice(near) if near else None
        for i in range(count):
            x0 = self.rng.choice(self.menXs)
            self.launch(x0, self.oTop - 1, col + self.rng.uniform(-4, 4), row + self.rng.uniform(-1, 1), 55.0, "arrow", victim if i == 0 else None)

    def puff(self, x, y, count, kind):
        rng = self.rng
        for _ in range(count):
            if len(self.particles) >= MAX_PARTICLES:
                return
            if kind == "smoke":
                self.particles.append([x + rng.uniform(-3, 5), y + rng.uniform(-1, 2), rng.uniform(-0.6, 1.8), rng.uniform(-3.0, -1.0), rng.uniform(1.5, 3.5), kind])
            elif kind == "light":
                self.particles.append([x + rng.uniform(-3, 3), y, rng.uniform(-0.4, 0.4), rng.uniform(-7.0, -4.0), rng.uniform(1.5, 2.8), kind])
            else:
                self.particles.append([x, y, rng.uniform(-7, 7), rng.uniform(-5, 1), rng.uniform(0.3, 0.9), kind])

    def ignite(self, x, y, size):
        if len(self.fires) < MAX_FIRES:
            self.fires.append((int(x), int(y), size))

    def land(self, shot):
        x, y, kind, payload = int(shot[0]), int(shot[4]), shot[5], shot[6]
        if kind == "arrow":
            if payload is not None and payload.state in ("march", "fight") and payload in self.units:
                payload.state = "dead"
            elif y >= self.low and len(self.stuck) < MAX_STUCK:
                self.stuck.append((x, y, "/" if shot[2] < 0 else "\\"))
            return
        if kind == "spark":
            self.puff(x, y, 4, "spark")
            return
        self.puff(x, y, 10, "dust")
        if abs(x - self.bx) <= self.bHalf + 2 and self.iTop <= y <= self.oBase + 2:
            # a hit on the breach brings down a piece of wall: the gap deepens and stone falls
            before = self.breach
            self.breach = min(self.breachCap, self.breach + (0.16 if self.battering else 0.12))
            if self.breach > before:
                top = self.oBase - int(self.breach * (self.oBase - self.iTop))
                for _ in range(22):
                    self.puff(self.bx + self.rng.randint(-self.bHalf, self.bHalf), self.rng.randint(top, self.oBase), 1, "dust")
                self.puff(x, y, 6, "spark")
                if self.breach >= 0.99:
                    self.stockade = False
        elif (x, y) in self.stone:
            for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (1, 1), (2, 0), (0, -1), (-1, 1)):
                if (x + dx, y + dy) in self.stone and len(self.damage) < MAX_DAMAGE and self.rng.random() < 0.85:
                    self.damage.append((x + dx, y + dy, self.rng.choice("#x%:")))
        else:
            for unit in self.units:
                if unit.state in ("march", "fight") and abs(unit.x + 1 - x) < 3 and abs(unit.row - y) < 3:
                    unit.state = "dead"
                    break

    def send_wave(self, count, pace=1.0):
        rng = self.rng
        marching = sum(1 for u in self.units if u.side == 0 and u.state != "dead")
        for i in range(count):
            if marching + i >= MAX_MARCHERS:
                return
            unit = Unit(self, 0, "jan" if rng.random() < 0.75 else "jan2", -3 - rng.uniform(0, 14), rng.randint(self.low, self.high))
            if rng.random() < 0.68:
                unit.goal = "breach"
                unit.go(self.bx + rng.randint(-self.bHalf, self.bHalf - 2), None, pace)
            else:
                unit.goal = "ladder"
                unit.ladder = rng.randrange(len(self.ladderXs))
                unit.go(self.ladderXs[unit.ladder] - 2, None, pace)
            self.units.append(unit)

    # ---- the six stories

    def story_bombard(self, at):
        if at(0):
            self.batter()
        if at(9):
            self.break_through()
            self.send_wave(max(6, self.cols // 10), 1.6)

    def story_ships(self, at):
        if at(0):
            self.shipsFire = True
            self.ships += [-0.3, -0.7]  # more of the fleet comes over the hill
            self.shipHaste = 4.0
        if at(7):
            self.batter()
        if at(11):
            self.mannedAim = 0.3
        if at(14):
            self.break_through()

    def story_kerkoporta(self, at):
        if at(0):
            self.gateOpen = True
        if at(2):
            marchers = [u for u in self.units if u.side == 0 and u.state == "march" and not u.exit]
            marchers.sort(key=lambda u: abs(u.x - self.kx))
            for unit in marchers[:8]:
                unit.goal = "gate"
                unit.go(self.kx, None, 1.6)
        if at(7):
            self.batter()
        if at(10):
            self.gateBanner = True
            self.mannedAim = 0.4
        if at(14):
            self.break_through()

    def story_omens(self, at):
        if at(0):
            self.aims["eclipse"] = (0.8, 0.2)
            self.assault = False
            self.wallRate = 0.0
        if at(5):
            self.aims["glow"] = (1.5, 0.3)
        if at(9):
            self.lightLeaving = True
            self.aims["glow"] = (0.0, 0.3)
        if at(10):
            self.batter()
        if at(14):
            self.lightLeaving = False
            self.mannedAim = 0.4
            self.assault = True
        if at(17):
            self.break_through()

    def story_charge(self, at):
        rng = self.rng
        if at(0):
            self.batter()
        if at(6) and self.emperor is not None:
            self.companions = [u for u in self.units if u.side == 1 and u.state != "dead"]
            for i, unit in enumerate(self.companions):
                unit.face = -1
                unit.go(self.bx - self.cols * rng.uniform(0.08, 0.2), self.low + i * 2 % max(1, self.high - self.low + 1), 1.5)
        if self.pt > 6 and self.emperor is not None and self.emperor.state != "dead":
            self.strike -= self.pt - self.prevPt
            if self.strike <= 0:
                self.strike = 0.5
                for unit in self.units:
                    if unit.side == 0 and unit.state in ("march", "fight") and any(
                        c.state != "dead" and abs(c.x - unit.x) < 5 and abs(c.row - unit.row) < 3 for c in self.companions
                    ):
                        unit.state = "dead"
                        break
        for i, seconds in enumerate((12, 13.5, 15, 16.5)):
            if at(seconds):
                others = [u for u in self.companions if u is not self.emperor and u.state != "dead"]
                if others:
                    others[0].state = "dead"
        if at(18) and self.emperor is not None:
            self.puff(self.emperor.x, self.emperor.row - 1, 14, "dust")
            if self.emperor in self.units:
                self.units.remove(self.emperor)
            self.emperor = None
        if at(19):
            self.break_through()

    def story_giustiniani(self, at):
        captain = self.captain
        if at(0) and captain is not None:
            self.launch(self.gunX + self.gunLen, self.gunRow - 3, captain.x + 1, captain.row - 2, 70.0, "spark")
        if at(1.6) and captain is not None:
            captain.state = "dead"
        if at(4) and captain is not None:
            # two men lift him and carry him back through the breach
            bearers = [u for u in self.units if u.side == 1 and u.look == "guard" and u.state != "dead"][:2]
            for unit in bearers + [captain]:
                unit.state = "march"
                unit.dir = 1
                unit.go(self.bx + self.bHalf, self.oBase - 1, 0.6, leave=True)
            captain.state = "dead"
            self.carried = bearers
        if 4 < self.pt < 9 and captain is not None and captain in self.units:
            bearers = [u for u in getattr(self, "carried", []) if u in self.units]
            if bearers:
                captain.x, captain.row = bearers[0].x + 1, bearers[0].row
            else:
                self.units.remove(captain)
        if at(5):
            self.batter()
        if at(9):
            self.mannedAim = 0.5
            self.wallRate = 0.6
        if at(12):
            self.break_through()

    # ---- one step

    def step(self, dt):
        self.clock += dt
        if self.base is None:
            return
        changed = False
        for name, (target, rate) in self.aims.items():
            value = getattr(self, name)
            if value != target:
                value = target if abs(target - value) <= rate * dt else value + math.copysign(rate * dt, target - value)
                setattr(self, name, value)
                changed = True
        self.stale = self.stale or changed
        self.staleFor += dt
        if self.stale and self.staleFor >= REFRESH_SECONDS:
            self.refresh()
        if self.phase == "fadeout":
            self.fade -= dt / FADE_SECONDS
            if self.fade <= 0:
                self.start_night(True)
                return
        elif self.fade < 1.0:
            self.fade = min(1.0, self.fade + dt / FADE_SECONDS)
        self.prevPt = self.pt
        self.pt += dt
        phase = self.phase
        if phase == "camp":
            if self.pt >= CAMP:
                self.enter("bombard")
        elif phase == "bombard":
            if self.pt >= BOMBARD:
                self.enter("assault")
        elif phase == "assault":
            if self.pt >= ASSAULT:
                self.enter("story")
        elif phase == "story":
            getattr(self, "story_" + self.story)(self.at)
            if self.pt >= STORIES[self.story][0]:
                self.enter("fall")
        elif phase == "fall":
            if self.big and (self.at(1) or self.at(3) or self.at(5.5)) and self.wallCells:
                x, y = self.rng.choice(self.wallCells)
                self.ignite(x, min(y, self.oTop + 1), self.rng.randint(1, 3))
            if self.pt >= FALL:
                self.phase = "fadeout"
        if self.big:
            self.step_units(dt)
            self.step_engines(dt)
        self.step_air(dt)

    def step_units(self, dt):
        rng = self.rng
        if self.manned != self.mannedAim:
            self.manned = max(self.mannedAim, self.manned - 0.12 * dt)
        if not self.posted and self.breach >= 0.3 and self.phase in ("assault", "story"):
            self.posted = True
            self.man_breach()
        if self.assault:
            self.waveCool -= dt
            if self.waveCool <= 0:
                self.waveCool = rng.uniform(3.0, 5.0) if rng.random() < 0.8 else 9.0  # now and then a lull
                self.send_wave(max(3, self.cols // 18))
        fighting = any(u.side == 0 and u.state == "fight" for u in self.units)
        fallen = 0
        for unit in self.units[:]:
            if unit.state == "dead":
                fallen += 1
                continue
            if unit.side == 1:
                if unit.state in ("march", "fight") and not unit.moving and unit.tx == unit.x and unit not in self.companions:
                    unit.state = "fight" if fighting else "march"
                if unit.update(dt) and unit.exit:
                    self.units.remove(unit)
                continue
            if unit.state == "fight":
                unit.timer -= dt
                if self.through or unit.timer <= 0:
                    if self.through:
                        self.units.remove(unit)  # in through the breach
                    elif rng.random() < 0.55:
                        unit.state = "dead"
                    else:
                        unit.goal = None
                        unit.go(-6.0, rng.randint(self.low, self.high), 1.3, leave=True)
                continue
            if unit.state == "climb":
                unit.clock += dt
                unit.rowF -= 4.0 * dt
                unit.row = int(unit.rowF)
                lx = self.ladderXs[unit.ladder]
                unit.x = float(lx + (self.oBase + 2 - unit.row) // 3 - 1)
                if unit.row <= self.oTop:
                    if self.over:
                        self.units.remove(unit)  # over the wall
                    else:
                        unit.state = "dead"
                        unit.row = self.low
                        unit.rowF = float(self.low)
                        unit.x = float(lx - rng.randint(1, 5))
                continue
            if unit.goal and unit.tx - unit.x < 14:
                unit.trow = self.low  # the ranks close up only as they reach the moat
            if unit.update(dt):
                if unit.exit or unit.goal == "gate":
                    self.units.remove(unit)
                elif unit.goal == "breach":
                    unit.state = "fight"
                    unit.timer = rng.uniform(1.5, 4.0)
                elif unit.goal == "ladder":
                    unit.state = "climb"
                    unit.rowF = float(unit.row)
                    self.ladders[unit.ladder] = True
        if fallen > MAX_FALLEN:
            for unit in self.units:
                if unit.state == "dead" and unit.side == 0:
                    self.units.remove(unit)
                    break

    def step_engines(self, dt):
        rng = self.rng
        self.gunFlash = max(0.0, self.gunFlash - dt)
        if self.gunOn:
            self.gunCool -= dt
            if self.gunCool <= 0:
                if self.battering:
                    self.gunCool = 1.3
                    self.gunOn = self.breach < 1.0 and self.phase != "fall"
                else:
                    self.gunCool = 7.0 if self.phase == "bombard" else 9.0
                self.fire_gun()
        if self.wallRate > 0 and self.manned > 0.05 and self.menXs:
            self.wallCool -= dt * self.wallRate * self.manned
            if self.wallCool <= 0:
                self.wallCool = rng.uniform(0.5, 1.3)
                targets = [u for u in self.units if u.side == 0 and u.state == "march" and u.x > 0]
                if targets:
                    target = rng.choice(targets)
                    victim = target if rng.random() < 0.3 and not self.through else None
                    spread = 0.0 if victim else rng.uniform(-5, 5)
                    self.launch(rng.choice(self.menXs), self.oTop - 1, target.x + 1 + spread, target.row - 1, 55.0, "arrow", victim)
        # the ships: hauled over the ridge on rollers, then down the slope and out to their stations
        for i, progress in enumerate(self.ships):
            self.ships[i] = min(2.0, progress + (0.018 if 0.0 <= progress < 1.0 else 0.055) * self.shipHaste * dt)
        afloat = [i for i, progress in enumerate(self.ships) if progress >= 1.5]
        if afloat and self.shipsFire:
            self.shipCool -= dt
            if self.shipCool <= 0:
                self.shipCool = rng.uniform(0.8, 2.0)
                x, y, _ = self.ship_place(rng.choice(afloat))
                self.puff(x + 8, y - 2, 3, "smoke")
                self.launch(x + 8, y - 1, rng.uniform(self.wx0 + 4, self.cols - 4), self.iTop - rng.randint(1, 4), 60.0, "spark")

    def ground(self, x):
        """The row of the ridge's surface at column x, or None over water."""
        i = x - self.hillX0
        if 0 <= i < len(self.hillTop) and self.hillTop[i] < self.horizon - 1:
            return self.hillTop[i]
        return None

    def ship_place(self, i):
        """Where ship i is: (left edge, row of its keel, True while it is on land)."""
        progress = self.ships[i]
        afloat = self.horizon - 2
        beach, shore = self.hillX0 - 4, self.hillX0 + self.hillW - 3
        if progress < 0.0:
            return int(beach + progress * (beach + 9)), afloat, False
        if progress <= 1.0:
            x = int(beach + progress * (shore - beach))
            top = self.ground(x + 3)
            return x, afloat if top is None else top - 1, top is not None
        # three abreast; later arrivals lie a little further out, behind them
        station = self.waterX0 + 13 + (i % 3) * max(9, (self.wx0 - self.waterX0 - 24) // 3) + (i // 3) * 6
        return int(shore + (progress - 1.0) * (station - shore)), afloat - i // 3, False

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
            if p[5] in ("dust", "spark"):
                p[3] += 9.0 * dt
        self.particles = [p for p in self.particles if p[4] > 0]
        for x, y, size in self.fires:
            if size > 1 and rng.random() < dt * 1.3:
                self.puff(x, y - size - 1, 1, "smoke")
        if self.lightLeaving and self.big:
            self.puff(self.domeX, self.domeTop - 1, 2, "light")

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

    def draw_walls(self, chars, fgs, bgs):
        """What changes on the walls: scars, the breach, the small gate, ladders, men, banners."""
        cols, rows, tint = self.cols, self.rows, self.tint
        k = self.light()
        scar = shade(RUBBLE, k * 0.7)
        for x, y, ch in self.damage:
            chars[y][x] = ch
            fgs[y][x] = shade(scar, 0.5)
            bgs[y][x] = scar
        depth = self.breach
        if depth > 0:
            first = self.oBase - int(depth * (self.oBase - self.iTop))
            span = max(1, self.oBase + 2 - first)
            gap, rubble = shade(GAP, max(k, 0.8)), tint["rubble"]
            for y in range(max(0, first), min(rows, self.oBase + 3)):
                half = int(self.bHalf * (0.35 + 0.65 * depth) * (1 - 0.55 * (y - first) / span)) + (y * 7) % 3 - 1
                low = y > self.oBase - 2
                # above the horizon the gap shows open sky, below it the dark of the city behind
                back = self.sky[y] if y < len(self.sky) else gap
                for x in range(max(0, self.bx - half), min(cols, self.bx + half + 1)):
                    bgs[y][x] = rubble if low else back
                    chars[y][x] = "#%&x:"[(x * 7 + y * 3) % 5] if low and (x + y) % 2 else " "
                    fgs[y][x] = shade(rubble, 1.6)
            if self.stockade and depth >= 0.3 and 0 <= self.oBase - 2 < rows:
                for x in range(self.bx - self.bHalf // 2, self.bx + self.bHalf // 2 + 1, 2):
                    if 0 <= x < cols:
                        chars[self.oBase - 2][x] = "H"
                        fgs[self.oBase - 2][x] = tint["wood"]
                        bgs[self.oBase - 2][x] = tint["woodDark"]
        if self.gateOpen:
            for y in range(self.oBase - 3, self.oBase + 3):
                for x in range(self.kx, self.kx + 3):
                    if 0 <= x < cols and 0 <= y < rows:
                        bgs[y][x] = WINDOW if y <= self.oBase else tint["wood"]
                        chars[y][x] = " " if y <= self.oBase else "="
                        fgs[y][x] = tint["woodDark"]
        for i, lx in enumerate(self.ladderXs):
            if self.ladders[i]:
                for y in range(self.oTop, self.oBase + 3):
                    x = lx + (self.oBase + 2 - y) // 3
                    if 0 <= x < cols and 0 <= y < rows:
                        chars[y][x] = "H"
                        fgs[y][x] = tint["wood"]
        tick = int(self.clock * 6)
        if 0 <= self.oTop < rows:
            for x in self.menXs[: int(len(self.menXs) * self.manned + 0.5)]:
                chars[self.oTop][x] = "o"
                fgs[self.oTop][x] = SKIN
                if x + 1 < cols:
                    chars[self.oTop][x + 1] = "|"
                    fgs[self.oTop][x + 1] = STEEL
        red, gold = shade(RED, max(k, 0.7)), shade(GOLD, max(k, 0.8))
        flags = list(self.flags)
        if self.gateBanner:
            flags.append((self.kx + 1, self.oTop))
        for n, (px, py) in enumerate(flags):
            taken = self.owner == 0 or n >= len(self.flags)
            for r in range(2):
                for i in range(5):
                    x, y = px + 1 + i, py - 3 + r
                    if 0 <= x < cols and 0 <= y < rows:
                        bgs[y][x] = red
                        if taken:
                            chars[y][x] = "(*"[i - 1] if r == 0 and i in (1, 2) else " "
                            fgs[y][x] = shade(CAP, max(k, 0.8))
                        else:
                            chars[y][x] = "}X{"[i - 1] if r == 0 and 1 <= i <= 3 else ("~" if (i + tick) % 4 == 0 else " ")
                            fgs[y][x] = gold

    def draw_ships(self, chars, fgs, bgs):
        """The galleys: under sail on the water, or on rollers with a gang hauling them over the ridge."""
        cols, rows = self.cols, self.rows
        wood, skin, rope = self.tint["bronzeLit"], self.tint["skin"], self.tint["cap"]
        for i in range(len(self.ships)):
            x, y, ashore = self.ship_place(i)
            if not ashore:
                self.stamp(chars, fgs, bgs, self.shipArt["afloat"], x, y)
                continue
            self.stamp(chars, fgs, bgs, self.shipArt["ashore"], x, y)
            turn = int(self.ships[i] * 90) % 2  # the rollers turn as the hull moves
            for dx in range(turn, 7, 2):
                if 0 <= x + dx < cols and 0 <= y + 1 < rows:
                    chars[y + 1][x + dx] = "O"
                    fgs[y + 1][x + dx] = wood
            # the hauling gang, each man standing on the slope ahead of the bow
            for n, ch in enumerate("--o--o--o--o"):
                px = x + 7 + n
                top = self.ground(px)
                if top is None:
                    break  # nobody hauls from the water
                py = top - 1
                if 0 <= px < cols and 0 <= py < rows:
                    chars[py][px] = ch
                    fgs[py][px] = skin if ch == "o" else rope

    def draw_gun(self, chars, fgs, bgs):
        """The great bombard on its bed, and the flash when it fires."""
        cols, rows, tint = self.cols, self.rows, self.tint
        x0, x1, row = self.gunX, self.gunX + self.gunLen, self.gunRow
        for y in range(row - 4, row + 1):
            for x in range(x0 - 2, x1 + 2):
                if not (0 <= x < cols and 0 <= y < rows):
                    continue
                if y >= row - 1:
                    bgs[y][x], chars[y][x], fgs[y][x] = tint["woodDark"], "=", shade(tint["woodDark"], 0.6)
                elif x0 <= x <= x1:
                    hoop = (x - x0) % 6 == 5 or x == x1
                    bgs[y][x] = shade(tint["bronze"], 0.55 if x == x1 else 0.85) if hoop else (tint["bronzeLit"] if y == row - 4 else tint["bronze"])
                    chars[y][x] = " "
                elif x < x0 and y > row - 4:
                    bgs[y][x], chars[y][x] = shade(tint["bronze"], 0.8), " "
        if self.gunFlash > 0:
            for y in range(row - 5, row):
                for x in range(x1 + 1, x1 + 9):
                    if 0 <= x < cols and 0 <= y < rows and (x - x1 < 5 or row - 4 <= y <= row - 2):
                        bgs[y][x] = FIRE[0] if x - x1 < 4 else FIRE[1]
                        chars[y][x] = "*"
                        fgs[y][x] = CAP

    def draw_shots(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        arrow = self.tint["arrow"]
        for x, y, ch in self.stuck:
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = self.tint["wood"]
        for sx, sy, vx, vy, _, kind, _ in self.shots:
            x, y = int(sx), int(sy)
            if 0 <= x < cols and 0 <= y < rows:
                if kind == "arrow":
                    chars[y][x] = "-" if abs(vy) * 4 < abs(vx) else ("/" if vx * vy < 0 else "\\")
                    fgs[y][x] = arrow
                else:
                    chars[y][x] = "O" if kind == "ball" else "*"
                    fgs[y][x] = CAP if kind == "ball" else FIRE[0]
                    if kind == "ball":
                        for back in (0.04, 0.08, 0.12):
                            tx, ty = int(sx - vx * back), int(sy - vy * back)
                            if 0 <= tx < cols and 0 <= ty < rows and chars[ty][tx] == " ":
                                chars[ty][tx] = "."
                                fgs[ty][tx] = DUST

    def draw_fires(self, chars, fgs, bgs):
        """Flames, then whatever drifts: dust, smoke, sparks, the light from the dome."""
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
                    chars[y][x] = "@" if life > 2.4 else ("~" if life > 1.2 else "'")
                    fgs[y][x] = mix(SMOKE, bgs[y][x], 0.15 if life > 1.2 else 0.55)
                elif kind == "dust":
                    chars[y][x] = ":" if life > 0.4 else "."
                    fgs[y][x] = DUST
                elif kind == "light":
                    chars[y][x] = "|" if life > 1.0 else "."
                    fgs[y][x] = GLOW
                else:
                    chars[y][x] = "*"
                    fgs[y][x] = FIRE[0]

    def caption(self):
        if self.phase == "camp" and self.pt < 7.0:
            return TITLE
        if self.phase in ("fall", "fadeout"):
            return STORIES[self.story][1]
        return ""

    def features(self):
        return [(Unit, "draw"), (Constantinople, "draw_gun"), (Constantinople, "draw_walls"),
                (Constantinople, "draw_ships"), (Constantinople, "draw_fires")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        if self.base is None:
            return [[" "] * cols for _ in range(rows)], [[0] * cols for _ in range(rows)], [[0] * cols for _ in range(rows)]
        chars = [row[:] for row in self.base[0]]
        fgs = [row[:] for row in self.base[1]]
        bgs = [row[:] for row in self.base[2]]
        if self.big:
            self.draw_walls(chars, fgs, bgs)
            self.draw_ships(chars, fgs, bgs)
            self.draw_gun(chars, fgs, bgs)
        # The fallen lie underfoot; the living are painted back to front.
        for unit in sorted(self.units, key=lambda u: (u.state != "dead", u.row)):
            unit.draw(chars, fgs, bgs)
        self.draw_shots(chars, fgs, bgs)
        self.draw_fires(chars, fgs, bgs)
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
            if self.phase in ("camp", "bombard", "assault"):
                self.enter("story")
        elif key == "b":
            self.fire_gun()

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        if button == 1:
            self.volley(col, row)
        else:
            self.fire_gun(col, row)


SCENE = Constantinople
