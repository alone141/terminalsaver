"""Quiet forest: misty daylight between tall trunks, and animals that wander through.

Deer, rabbits, squirrels, a fox and a hedgehog come by once in a while, stop to
graze or sniff, and move on. Leaves fall, dust drifts in the light shafts, a
woodpecker visits. Left click rustles (animals nearby run, the canopy sheds
leaves and birds), right click drops an acorn that brings a squirrel. Up and down
change the mist, d r f s h call an animal, b sends birds, w a breeze.
"""

import math

from engine import Scene, mix, rgb, shade

TAU = math.tau
MIST_HZ = 2.0
MIST_LEVELS = [9.0, 1.45, 1.05, 0.7]  # threshold a wisp must pass; lower is mistier
DEFAULT_MIST = 2
MAX_ANIMALS = 3
MAX_LEAVES = 140
MAX_BIRDS = 14
MAX_ACORNS = 3
FLEE_RANGE = 30.0
FLEE_SPEED = 3.0

MIST_TOP = rgb(140, 168, 150)
MIST_LOW = rgb(200, 214, 190)
MIST_BANDS = 5
WISP = rgb(228, 236, 220)
FLOOR_FAR = rgb(74, 102, 60)
FLOOR_NEAR = rgb(28, 46, 30)
FLOOR_BANDS = 4
LIGHT = rgb(250, 240, 180)
TRUNK = rgb(64, 60, 52)
BARK = rgb(56, 42, 32)
BARK_LIT = rgb(92, 72, 52)
BARK_DARK = rgb(34, 26, 22)
MOSS = rgb(64, 104, 48)
CANOPY_DARK = rgb(18, 44, 26)
CANOPY = rgb(30, 66, 34)
LEAF = rgb(84, 134, 62)
LEAF_LIT = rgb(150, 182, 84)
GRASS = rgb(104, 142, 76)
FERN = rgb(62, 124, 60)
FERN_LIT = rgb(108, 164, 78)
FLOWERS = [rgb(244, 240, 226), rgb(246, 214, 96), rgb(196, 160, 232)]
LEAF_COLOURS = [rgb(122, 164, 70), rgb(196, 176, 70), rgb(204, 132, 56)]
CAP = rgb(206, 62, 48)
STEM = rgb(232, 226, 204)
LOG = rgb(84, 62, 44)
LOG_END = rgb(170, 138, 96)
ROCK = rgb(104, 108, 104)
ACORN = rgb(176, 128, 66)
BIRD = rgb(44, 48, 46)
WING = rgb(250, 196, 84)
RED = rgb(206, 56, 46)
DARK = rgb(30, 26, 24)
WHITE = rgb(240, 236, 224)

DEER = rgb(168, 116, 70)
DEER_BELLY = rgb(206, 170, 126)
DEER_DARK = rgb(98, 66, 44)
ANTLER = rgb(214, 196, 160)
FOX = rgb(222, 116, 42)
FOX_DARK = rgb(64, 44, 36)
RABBIT = rgb(176, 162, 144)
RABBIT_EAR = rgb(150, 132, 120)
SQUIRREL = rgb(176, 96, 48)
TAIL = rgb(212, 136, 72)
HEDGEHOG = rgb(86, 70, 56)
SPINE = rgb(196, 180, 150)
FACE = rgb(190, 160, 124)

MIRROR = str.maketrans("/\\()<>", "\\/)(><")

# A sprite is drawn facing right, one palette letter per cell, space for see-through.
# A palette entry is (character, foreground, background); background None keeps the scene's.
PALETTES = {
    "deer": {
        "B": (" ", 0, DEER),
        "b": (" ", 0, DEER_BELLY),
        "s": (".", WHITE, DEER),
        "D": (" ", 0, DEER_DARK),
        "w": (" ", 0, WHITE),
        "e": ("o", DARK, DEER),
        "n": (" ", 0, DARK),
        "Y": ("Y", ANTLER, None),
        "k": (" ", 0, DEER_DARK),
    },
    "fox": {
        "F": (" ", 0, FOX),
        "T": (" ", 0, shade(FOX, 0.85)),
        "w": (" ", 0, WHITE),
        "c": (" ", 0, WHITE),
        "D": (" ", 0, FOX_DARK),
        "e": ("o", DARK, FOX),
        "n": (" ", 0, DARK),
    },
    "rabbit": {
        "R": (" ", 0, RABBIT),
        "w": (" ", 0, WHITE),
        "e": ("o", DARK, RABBIT),
        "E": (" ", 0, RABBIT_EAR),
    },
    "squirrel": {
        "S": (" ", 0, SQUIRREL),
        "T": (" ", 0, TAIL),
        "e": ("o", DARK, SQUIRREL),
        "a": ("o", ACORN, None),
    },
    "hedgehog": {
        "h": ("^", SPINE, HEDGEHOG),
        "H": (" ", 0, FACE),
        "e": ("o", DARK, FACE),
        "n": (" ", 0, DARK),
    },
}

POSES = {
    "deer": {
        "a": [
            "            Y Y  ",
            "           kBBe  ",
            "            BBBBn",
            "           BBB   ",
            " wBBBsBBsBBBBB   ",
            " BBBBBBBBBBBBB   ",
            "  bbbbbbbbbbb    ",
            "  D D     D D    ",
            "  D D     D D    ",
            "  D D     D D    ",
        ],
        "b": [
            "            Y Y  ",
            "           kBBe  ",
            "            BBBBn",
            "           BBB   ",
            " wBBBsBBsBBBBB   ",
            " BBBBBBBBBBBBB   ",
            "  bbbbbbbbbbb    ",
            "  D D     D D    ",
            " D   D   D   D   ",
            " D   D   D   D   ",
        ],
        "graze": [
            " wBBBsBBsBBBBB     ",
            " BBBBBBBBBBBBBB    ",
            "  bbbbbbbbbbbBBB   ",
            "  D D     D D BBY  ",
            "  D D     D D kBBe ",
            "  D D     D D  BBBn",
        ],
        "look": [
            "           Y Y   ",
            "           eBBk  ",
            "         nBBBB   ",
            "           BBB   ",
            " wBBBsBBsBBBBB   ",
            " BBBBBBBBBBBBB   ",
            "  bbbbbbbbbbb    ",
            "  D D     D D    ",
            "  D D     D D    ",
            "  D D     D D    ",
        ],
    },
    "fox": {
        "a": [
            "            F F  ",
            " wTTT       FFFe ",
            "wTTTTFFFFFFFFFFFn",
            "  TT FFFFFFFFcc  ",
            "     D D   D D   ",
            "     D D   D D   ",
        ],
        "b": [
            "            F F  ",
            " wTTT       FFFe ",
            "wTTTTFFFFFFFFFFFn",
            "  TT FFFFFFFFcc  ",
            "     D D   D D   ",
            "    D   D D   D  ",
        ],
        "sniff": [
            " wTTT              ",
            "wTTTTFFFFFFFFF F   ",
            "  TT FFFFFFFFFFFe  ",
            "     D D   D DFFFFn",
            "     D D   D D     ",
        ],
        "sit": [
            "        F F  ",
            "        FFFe ",
            "        FFFFn",
            "       FFFcc ",
            " wTT   FFFcc ",
            "wTTTTTFFFFcD ",
        ],
    },
    "rabbit": {
        "a": ["    EE ", "  RRRRe", "wRRRRRR"],
        "b": ["     EE ", " wRRRRRe", " R    R "],
        "up": ["  EE ", "  RRe", "  RR ", " wRRR"],
        "sit": ["    EE ", "  RRRRe", "wRRRRRR"],
    },
    "squirrel": {
        "a": [" TTT    ", "TTTT SSe", " TTTSSSS", "  TTSS S"],
        "b": ["        ", "TTTT SSe", "TTTTSSSS", "  TTSS S"],
        "sit": [" TTT   ", "TTTT Se", " TTTSSa", "  TTSS "],
        "climb": ["Se", "SS", "SS", "T ", "TT"],
    },
    "hedgehog": {
        "a": ["  hhhhh   ", " hhhhhhhHe", "hhhhhhhhHHn"],
        "b": ["  hhhhh   ", " hhhhhhhHe", "hhhhhhhhHHn"],
        "sit": ["  hhhhh  ", " hhhhhhh ", "hhhhhhhhh"],
    },
}

# speed in columns a second, gait, (shortest, longest) rest, poses to rest in, stops per visit
SPECS = {
    "deer": (4.0, "walk", (4.0, 10.0), ["graze", "graze", "look"], (1, 3)),
    "fox": (7.0, "walk", (2.0, 6.0), ["sniff", "sit"], (1, 2)),
    "rabbit": (9.0, "hop", (2.0, 7.0), ["up", "sit"], (1, 3)),
    "squirrel": (15.0, "dash", (1.5, 4.0), ["sit"], (1, 3)),
    "hedgehog": (1.6, "walk", (3.0, 6.0), ["sit"], (0, 1)),
}
SPAWN_WEIGHTS = [("deer", 3), ("rabbit", 3), ("squirrel", 3), ("fox", 2), ("hedgehog", 1)]


def build_sprites():
    """Turn POSES into {kind: {pose: (cells facing left, cells facing right, width)}}."""
    sprites = {}
    for kind, poses in POSES.items():
        palette = PALETTES[kind]
        sprites[kind] = {}
        for pose, art in poses.items():
            width = max(len(line) for line in art)
            sides = []
            for flip in (True, False):
                cells = []
                for i, line in enumerate(art):
                    line = line.ljust(width)
                    if flip:
                        line = line[::-1]
                    for dx, letter in enumerate(line):
                        if letter != " ":
                            ch, fg, bg = palette[letter]
                            cells.append((dx, i - len(art) + 1, ch.translate(MIRROR) if flip else ch, fg, bg))
                sides.append(cells)
            sprites[kind][pose] = (sides[0], sides[1], width)
    return sprites


SPRITES = build_sprites()


class Animal:
    """One visitor: walks in, stops a few times, walks out. x is its left edge, row its feet."""

    def __init__(self, kind, rng, cols, row, side=None):
        self.kind, self.rng, self.cols, self.row = kind, rng, cols, row
        self.speed, self.gait, self.rest, self.rests, stops = SPECS[kind]
        self.width = SPRITES[kind]["a"][2]
        self.stops = rng.randint(*stops)
        self.dir = side if side else rng.choice((-1, 1))
        self.x = float(-self.width if self.dir > 0 else cols)
        self.state = "walk"
        self.pose = "a"
        self.timer = 0.0
        self.clock = rng.uniform(0.0, 1.0)
        self.lift = 0
        self.fleeing = False
        self.leaving = False
        self.acorn = None  # an acorn this animal is heading for
        self.tree = None  # the trunk column a squirrel means to climb
        self.rowF = float(row)
        self.target = 0.0
        self.head_for(rng.uniform(0.1, 0.9) * max(1, cols - self.width))

    def head_for(self, x):
        self.target = x
        if x != self.x:
            self.dir = 1 if x > self.x else -1

    def leave(self, direction=None):
        self.leaving = True
        self.state = "walk"
        if direction is None:
            direction = self.dir if self.rng.random() < 0.7 else -self.dir
        self.head_for(self.cols + 3.0 if direction > 0 else -self.width - 3.0)

    def flee(self, x):
        self.fleeing = True
        self.acorn = self.tree = None
        if self.state != "climb":
            self.leave(1 if self.x + self.width / 2 >= x else -1)

    def depth(self):
        return self.row if self.state != "climb" else 10**6

    def update(self, dt, top):
        """Advance; return False once the animal has gone."""
        rng = self.rng
        self.clock += dt
        if self.state == "climb":
            self.rowF -= 9.0 * dt
            self.row = int(self.rowF)
            return self.row > top
        if self.state == "pause":
            self.timer -= dt
            if self.timer <= 0:
                self.stops -= 1
                self.state = "walk"
                if self.stops > 0:
                    self.head_for(rng.uniform(0.05, 0.95) * max(1, self.cols - self.width))
                elif self.tree is not None:
                    self.head_for(self.tree)
                else:
                    self.leave()
            return True
        speed = self.speed
        self.lift = 0
        if self.fleeing:
            speed *= FLEE_SPEED
            if self.gait == "hop":
                self.lift = 1 if self.clock % 0.3 < 0.18 else 0
        elif self.gait == "hop":
            phase = self.clock % 0.75
            self.lift = 1 if 0.06 < phase < 0.3 else 0
            if phase > 0.36:
                speed = 0.0
        elif self.gait == "dash":
            if self.clock % 1.2 > 0.5:
                speed = 0.0
        self.x += self.dir * speed * dt
        if (self.x - self.target) * self.dir >= 0:
            if self.leaving:
                return False
            self.x = self.target
            if self.stops <= 0 and self.tree is not None:
                self.state = "climb"
                self.rowF = float(self.row)
            else:
                self.state = "pause"
                self.pose = "sit" if self.acorn is not None else rng.choice(self.rests)
                self.timer = rng.uniform(*self.rest)
        return True

    def cells(self):
        poses = SPRITES[self.kind]
        if self.state == "climb":
            pose = "climb"
        elif self.state == "pause":
            pose = self.pose
            if self.kind == "deer" and pose == "graze" and self.timer % 4.0 < 0.8:
                pose = "a"
        elif self.gait == "hop":
            pose = "b" if self.lift else "a"
        else:
            pose = "ab"[int(self.clock * (7.0 if self.fleeing else 3.5)) % 2]
        return poses[pose][1 if self.dir > 0 else 0]

    def draw(self, chars, fgs, bgs):
        cols, rows = len(chars[0]), len(chars)
        left, base = int(math.floor(self.x)), self.row - self.lift
        for dx, dy, ch, fg, bg in self.cells():
            x, y = left + dx, base + dy
            if 0 <= x < cols and 0 <= y < rows:
                if bg is not None:
                    bgs[y][x] = bg
                    chars[y][x] = ch
                    fgs[y][x] = fg
                else:
                    chars[y][x] = ch
                    fgs[y][x] = fg


class Forest(Scene):
    name = "quiet forest"
    keys = "up/dn mist  click rustle  rclick acorn  d r f s h b"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.clock = 0.0
        self.mist = DEFAULT_MIST
        self.mistTick = -1
        self.animals = []
        self.leaves = []
        self.birds = []
        self.acorns = []
        self.motes = []
        self.butterflies = []
        self.pecker = None
        self.nextAnimal = rng.uniform(3.0, 7.0)
        self.nextLeaf = 1.0
        self.nextBird = rng.uniform(8.0, 20.0)
        self.nextPecker = rng.uniform(15.0, 40.0)
        self.breeze = 0.0

    # ---- the still parts, built once per size

    def resize(self, cols, rows):
        self.cols, self.rows = cols, rows
        rng = self.rng
        horizon = self.horizon = min(rows - 1, max(1, int(rows * 0.62)))
        floor = self.floor = rows - horizon
        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]
        bgs = []
        for y in range(rows):
            if y < horizon:
                band = int(y / max(1, horizon) * MIST_BANDS) / (MIST_BANDS - 1)
                c = mix(MIST_TOP, MIST_LOW, min(1.0, band))
            else:
                band = int((y - horizon) / max(1, floor) * FLOOR_BANDS) / (FLOOR_BANDS - 1)
                c = mix(FLOOR_FAR, FLOOR_NEAR, min(1.0, band))
            bgs.append([c] * cols)

        # Trunks further back are thinner and nearer the colour of the mist.
        for count, width, strength, reach in (
            (cols // 13, 1, 0.2, 0.0),
            (cols // 16, 2, 0.42, 0.1),
            (cols // 26, 3, 0.62, 0.22),
        ):
            base = min(rows, horizon + int(floor * reach) + (1 if reach else 0))
            for _ in range(count):
                x0 = rng.randrange(cols)
                c = mix(MIST_LOW, TRUNK, strength + rng.uniform(-0.05, 0.05))
                for y in range(base):
                    for x in range(x0, min(cols, x0 + width)):
                        bgs[y][x] = c if y < horizon else mix(c, FLOOR_NEAR, 0.55)
                        chars[y][x] = "|" if width > 1 and rng.random() < 0.12 else " "
                        fgs[y][x] = shade(c, 0.85)

        # Soften the horizon with a line of far undergrowth.
        for x in range(cols):
            if rng.random() < 0.7 and horizon >= 2:
                chars[horizon - 1][x] = rng.choice("^nm.,")
                fgs[horizon - 1][x] = mix(FLOOR_FAR, MIST_LOW, 0.35)

        # Light shafts slant down from the upper left.
        self.lit = [[False] * cols for _ in range(rows)]
        for _ in range(cols // 48 + 1):
            x0 = rng.uniform(-rows * 0.5, cols)
            width = rng.randint(4, 9)
            for y in range(rows):
                first = int(x0 + y * 0.55)
                for x in range(max(0, first), min(cols, first + width)):
                    self.lit[y][x] = True
                    bgs[y][x] = mix(bgs[y][x], LIGHT, 0.2 if y < horizon else 0.1)

        # Floor: grass, flowers, mushrooms, a log, rocks.
        self.blooms = []
        for y in range(horizon, rows):
            for x in range(cols):
                roll = rng.random()
                if roll < 0.1:
                    chars[y][x] = rng.choice("\"',.;v")
                    fgs[y][x] = mix(bgs[y][x], GRASS, 0.55)
                elif roll < 0.106:
                    chars[y][x] = "*"
                    fgs[y][x] = rng.choice(FLOWERS)
                    self.blooms.append((x, y))
        for _ in range(cols // 30):
            x, y = rng.randrange(cols), rng.randrange(horizon, rows)
            if y >= 1 and x + 2 < cols:
                self.stamp(chars, fgs, x, y - 1, ",-.", CAP)
                chars[y][x + 1], fgs[y][x + 1] = "|", STEM
        if cols >= 40 and floor >= 4:
            length = rng.randint(9, 16)
            x0, y = rng.randrange(cols - length), horizon + rng.randrange(1, floor - 1)
            for x in range(x0, x0 + length):
                bgs[y][x] = LOG if x < x0 + length - 1 else LOG_END
                chars[y][x] = "@" if x == x0 + length - 1 else rng.choice("  =-~")
                fgs[y][x] = LOG if chars[y][x] == "@" else (MOSS if rng.random() < 0.3 else shade(LOG, 0.7))
        for _ in range(cols // 45):
            x0, y = rng.randrange(cols), rng.randrange(horizon, rows)
            for x in range(x0, min(cols, x0 + rng.randint(2, 4))):
                bgs[y][x] = ROCK
                chars[y][x] = " "

        # Canopy along the top, ragged underneath.
        phases = [rng.uniform(0, TAU) for _ in range(3)]
        self.canopy = []
        for x in range(cols):
            wave = math.sin(x * 0.11 + phases[0]) + 0.6 * math.sin(x * 0.29 + phases[1]) + 0.4 * math.sin(x * 0.7 + phases[2])
            depth = max(0, min(horizon - 1, int(rows * 0.15 + rows * 0.045 * wave)))
            self.canopy.append(depth)
            for y in range(depth):
                bgs[y][x] = CANOPY_DARK if y < depth * 0.55 else CANOPY
                chars[y][x] = rng.choice("&%@#*") if rng.random() < 0.3 else " "
                fgs[y][x] = LEAF_LIT if self.lit[y][x] and rng.random() < 0.6 else LEAF
            if depth < horizon and rng.random() < 0.6:
                chars[depth][x] = rng.choice("v,'\"")
                fgs[depth][x] = LEAF
        self.base = (chars, fgs, bgs)

        # Near trunks and ferns sit in front of the animals, so they are kept apart.
        self.fronts = []
        self.trunks = []
        if cols >= 24 and rows >= 10:
            count = max(1, cols // 40)
            for i in range(count):
                width = max(3, min(9, rows // 8 + rng.randint(-1, 1)))
                x0 = int((i + rng.uniform(0.2, 0.8)) * cols / count) - width // 2
                base = rows - 1 - rng.randrange(0, max(1, floor // 3))
                self.trunks.append((x0, width, base))
                self.fronts.append((base, self.trunk_cells(x0, width, base)))
        ferns = []
        for _ in range(cols // 12):
            x, y = rng.randrange(cols), rows - 1 - rng.randrange(0, max(1, floor // 4))
            for dy, art in ((-1, " \\|/ "), (0, "\\\\|//")):
                for dx, ch in enumerate(art):
                    if ch != " ":
                        ferns.append((x + dx, y + dy, ch, FERN_LIT if dy else FERN, None))
        self.fronts.append((10**5, ferns))

        self.motes = [[rng.uniform(0, cols), rng.uniform(0, horizon), rng.uniform(0, TAU)] for _ in range(cols // 5)]
        self.butterflies = [
            [rng.uniform(0, cols), rng.uniform(horizon, rows - 1), rng.uniform(0, TAU), rng.choice(FLOWERS[1:] + [WING])]
            for _ in range(min(3, cols // 50))
        ]
        self.feetRows = (min(rows - 1, horizon + max(1, floor // 6)), max(horizon, rows - 2))
        for animal in self.animals:
            animal.cols = cols
            animal.row = max(self.feetRows[0], min(self.feetRows[1], animal.row))
        self.acorns = [a for a in self.acorns if a[0] < cols and a[1] < rows]
        self.leaves = []
        self.birds = []
        self.pecker = None
        self.mistTick = -1

    def stamp(self, chars, fgs, x, y, text, fg):
        if 0 <= y < self.rows:
            for i, ch in enumerate(text):
                if 0 <= x + i < self.cols and ch != " ":
                    chars[y][x + i] = ch
                    fgs[y][x + i] = fg

    def trunk_cells(self, x0, width, base):
        rng = self.rng
        cells = []
        for y in range(base + 1):
            for i in range(width):
                side = i / max(1, width - 1)
                bg = BARK_LIT if side < 0.25 else (BARK_DARK if side > 0.8 else BARK)
                if y > base - 4 and side < 0.5 and rng.random() < 0.5:
                    bg = MOSS
                ch = rng.choice("|:(|)") if rng.random() < 0.22 else " "
                cells.append((x0 + i, y, ch, shade(bg, 0.65), bg))
        for dx, ch in ((-2, "_"), (-1, "/"), (width, "\\"), (width + 1, "_")):
            cells.append((x0 + dx, base, ch, BARK_LIT, BARK if abs(dx - width / 2) < width / 2 + 1.5 and ch != "_" else None))
        return cells

    # ---- things that happen

    def can_host(self, kind):
        height = max(len(art) for art in POSES[kind].values())
        return self.cols >= 30 and self.feetRows[1] - height >= 0 and self.feetRows[1] >= self.feetRows[0]

    def send(self, kind, row=None, side=None):
        if not self.can_host(kind):
            return None
        if row is None:
            low, high = self.feetRows
            if kind == "deer":
                high = max(low, (low + high) // 2)
            row = self.rng.randint(low, high)
        animal = Animal(kind, self.rng, self.cols, row, side)
        if kind == "squirrel" and self.trunks and self.rng.random() < 0.6:
            x0, width, base = self.rng.choice(self.trunks)
            animal.tree = float(x0 + width // 2 - 1)
            animal.row = min(row, base)
        self.animals.append(animal)
        return animal

    def send_birds(self, x=None, y=None, count=None):
        rng = self.rng
        count = count or rng.randint(1, 3)
        direction = rng.choice((-1, 1))
        for i in range(count):
            if len(self.birds) >= MAX_BIRDS:
                break
            if x is None:
                bx = -2.0 - 3 * i if direction > 0 else self.cols + 2.0 + 3 * i
                by = rng.uniform(1, max(2, self.horizon - 2))
                self.birds.append([bx, by, direction * rng.uniform(16, 24), rng.uniform(-0.6, 0.6), rng.uniform(0, 1)])
            else:
                self.birds.append([x, y, rng.choice((-1, 1)) * rng.uniform(14, 26), rng.uniform(0.5, 3.0), rng.uniform(0, 1)])

    def shed(self, x, count):
        """Drop leaves from the canopy around column x."""
        rng = self.rng
        for _ in range(count):
            if len(self.leaves) >= MAX_LEAVES or not self.cols:
                break
            lx = min(self.cols - 1.0, max(0.0, x + rng.uniform(-6, 6)))
            land = rng.randint(self.horizon, self.rows - 1)
            self.leaves.append([lx, float(self.canopy[int(lx)]), rng.uniform(0, TAU), land, 0.0, rng.choice(LEAF_COLOURS)])

    def blow(self):
        self.breeze = 4.0
        for _ in range(6):
            self.shed(self.rng.uniform(0, self.cols), 3)

    def rustle(self, col, row):
        if not self.cols:
            return
        if row <= self.canopy[col] + 1:
            self.shed(col, 9)
            self.send_birds(float(col), float(row), self.rng.randint(2, 4))
            return
        self.shed(col, 3)
        for animal in self.animals:
            if abs(animal.x + animal.width / 2 - col) < FLEE_RANGE:
                animal.flee(col)

    def drop_acorn(self, col, row):
        if len(self.acorns) >= MAX_ACORNS or not self.can_host("squirrel"):
            return
        row = max(self.feetRows[0], min(self.feetRows[1], row))
        acorn = [col, row]
        self.acorns.append(acorn)
        squirrel = self.send("squirrel", row, 1 if col > self.cols / 2 else -1)
        if squirrel is not None:
            squirrel.acorn = acorn
            squirrel.tree = None
            squirrel.row = row
            squirrel.stops = 1
            squirrel.head_for(float(col - squirrel.width if squirrel.dir > 0 else col + 1))

    def step(self, dt):
        rng = self.rng
        cols, rows = self.cols, self.rows
        self.clock += dt
        self.breeze = max(0.0, self.breeze - dt)
        wind = 2.5 if self.breeze > 0 else 0.4

        self.nextAnimal -= dt
        if self.nextAnimal <= 0:
            self.nextAnimal = rng.uniform(7.0, 18.0)
            if len(self.animals) < MAX_ANIMALS:
                kinds = [kind for kind, _ in SPAWN_WEIGHTS]
                self.send(rng.choices(kinds, [weight for _, weight in SPAWN_WEIGHTS])[0])
        top = min(self.canopy) if self.canopy else 0
        for animal in self.animals[:]:
            alive = animal.update(dt, top)
            if animal.acorn is not None and animal.state == "pause" and animal.acorn in self.acorns:
                if animal.timer < 1.0:
                    self.acorns.remove(animal.acorn)
            if not alive:
                self.animals.remove(animal)
                if animal.acorn in self.acorns and animal.fleeing:
                    self.acorns.remove(animal.acorn)

        self.nextLeaf -= dt
        if self.nextLeaf <= 0 and cols:
            self.nextLeaf = rng.uniform(0.3, 2.2)
            self.shed(rng.uniform(0, cols), 1)
        for leaf in self.leaves:
            if leaf[1] < leaf[3]:
                leaf[2] += dt * 2.4
                leaf[0] += (math.sin(leaf[2]) * 2.2 + wind) * dt
                leaf[1] += (1.6 + 0.8 * math.cos(leaf[2] * 0.7)) * dt
            else:
                leaf[4] += dt
        self.leaves = [l for l in self.leaves if l[4] < 6.0 and -1 < l[0] < cols + 1]

        self.nextBird -= dt
        if self.nextBird <= 0:
            self.nextBird = rng.uniform(12.0, 35.0)
            self.send_birds()
        for bird in self.birds:
            bird[0] += bird[2] * dt
            bird[1] -= bird[3] * dt
            bird[4] += dt
        self.birds = [b for b in self.birds if -6 < b[0] < cols + 6 and b[1] > -2]

        for mote in self.motes:
            mote[2] += dt * 0.8
            mote[0] += (0.5 * math.sin(mote[2]) + wind * 0.3) * dt
            mote[1] += 0.35 * math.cos(mote[2] * 0.6) * dt
            if mote[0] >= cols:
                mote[0] -= cols
        for b in self.butterflies:
            b[2] += dt * 1.7
            b[0] = (b[0] + (math.sin(b[2] * 0.9) * 3.0 + 0.6) * dt) % max(1, cols)
            b[1] += math.sin(b[2] * 1.7) * 1.4 * dt
            b[1] = max(self.horizon - 2.0, min(rows - 1.0, b[1]))

        self.nextPecker -= dt
        if self.pecker is not None:
            self.pecker[2] -= dt
            if self.pecker[2] <= 0:
                self.pecker = None
        elif self.nextPecker <= 0:
            self.nextPecker = rng.uniform(30.0, 70.0)
            low, high = max(self.canopy) + 2 if self.canopy else 0, self.horizon - 2
            if self.trunks and high > low:
                x0, width, _ = rng.choice(self.trunks)
                self.pecker = [x0 - 2, rng.randint(low, high), rng.uniform(6.0, 10.0)]

    # ---- drawing

    def update_mist(self):
        tick = int(self.clock * MIST_HZ)
        if tick == self.mistTick:
            return
        self.mistTick = tick
        t = tick / MIST_HZ
        threshold = MIST_LEVELS[self.mist]
        cols, horizon = self.cols, self.horizon
        self.wisps = []
        for y in range(max(0, horizon - max(3, self.rows // 5)), min(self.rows, horizon + 2)):
            near = 1.0 - abs(horizon - 1 - y) / max(3.0, self.rows / 5.0)
            a, b = y * 1.3 + t * 0.12, y * 0.7 - t * 0.08
            for x in range(cols):
                v = math.sin(x * 0.09 + a) + math.sin(x * 0.031 + b) + 0.5 * near
                if v > threshold:
                    self.wisps.append((x, y, "~" if v > threshold + 0.35 else "-"))

    def draw_mist(self, chars, fgs, bgs):
        for x, y, ch in self.wisps:
            chars[y][x] = ch
            fgs[y][x] = WISP

    def draw_motes(self, chars, fgs, bgs):
        cols, horizon = self.cols, self.horizon
        for mx, my, phase in self.motes:
            x, y = int(mx), int(my)
            if 0 <= x < cols and 0 <= y < horizon and self.lit[y][x] and y >= self.canopy[x] and chars[y][x] == " ":
                chars[y][x] = "." if math.sin(phase * 3.0) > 0 else "'"
                fgs[y][x] = LIGHT

    def draw_leaves(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        for lx, ly, phase, land, age, colour in self.leaves:
            x, y = int(lx), int(min(ly, land))
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ",`'~"[int(phase * 1.5) % 4] if ly < land else ","
                fgs[y][x] = mix(colour, bgs[y][x], min(1.0, age / 6.0))

    def draw_birds(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        for bx, by, _, _, age in self.birds:
            x, y = int(bx), int(by)
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = "v^"[int(age * 7) % 2]
                fgs[y][x] = BIRD
        for bx, by, phase, colour in self.butterflies:
            x, y = int(bx), int(by)
            if 0 <= x < cols - 1 and 0 <= y < rows:
                wings = "}{" if int(phase * 5) % 2 else "><"
                chars[y][x], chars[y][x + 1] = wings
                fgs[y][x] = fgs[y][x + 1] = colour

    def draw_pecker(self, chars, fgs, bgs):
        if self.pecker is None:
            return
        x, y, left = self.pecker
        tapping = left % 2.2 < 1.2 and int(left * 12) % 2
        self.stamp(chars, fgs, x - 1, y - 1, " @=" if tapping else "@> ", RED)
        self.stamp(chars, fgs, x - 1, y, " )|" if tapping else ")| ", BIRD)
        self.stamp(chars, fgs, x - 1, y + 1, " \\ " if tapping else "\\  ", BIRD)

    def features(self):
        return [(Animal, "draw"), (Forest, "draw_mist"), (Forest, "draw_leaves"), (Forest, "draw_birds")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        self.update_mist()
        cols, rows = self.cols, self.rows
        chars = [row[:] for row in self.base[0]]
        fgs = [row[:] for row in self.base[1]]
        bgs = [row[:] for row in self.base[2]]
        self.draw_mist(chars, fgs, bgs)
        self.draw_motes(chars, fgs, bgs)
        for x, y in self.acorns:
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = "o"
                fgs[y][x] = ACORN

        # Paint back to front: whatever stands lower on the screen is nearer.
        layers = [(animal.depth(), 1, animal) for animal in self.animals]
        layers += [(depth, 0, cells) for depth, cells in self.fronts]
        layers.sort(key=lambda layer: layer[:2])
        for _, isAnimal, item in layers:
            if isAnimal:
                item.draw(chars, fgs, bgs)
                continue
            for x, y, ch, fg, bg in item:
                if 0 <= x < cols and 0 <= y < rows:
                    chars[y][x] = ch
                    fgs[y][x] = fg
                    if bg is not None:
                        bgs[y][x] = bg
        self.draw_pecker(chars, fgs, bgs)
        self.draw_leaves(chars, fgs, bgs)
        self.draw_birds(chars, fgs, bgs)
        return chars, fgs, bgs

    def key(self, key):
        if key in ("up", "+", "="):
            self.mist = min(len(MIST_LEVELS) - 1, self.mist + 1)
            self.mistTick = -1
        elif key in ("down", "-", "_"):
            self.mist = max(0, self.mist - 1)
            self.mistTick = -1
        elif key in ("d", "r", "f", "s", "h"):
            kind = {"d": "deer", "r": "rabbit", "f": "fox", "s": "squirrel", "h": "hedgehog"}[key]
            if len(self.animals) < MAX_ANIMALS + 3:
                self.send(kind)
        elif key == "b":
            self.send_birds()
        elif key in ("w", " "):
            self.blow()

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        if button == 1:
            self.rustle(col, row)
        else:
            self.drop_acorn(col, row)


SCENE = Forest
