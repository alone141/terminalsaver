"""Lighthouse: a side view of a rocky coast at night.

A striped lighthouse stands on a cliff beside the keeper's cottage and sweeps
its beam around level, lighting the sea, the spray and the fog it passes.
Waves roll in toward the rocks in several depth layers and throw spray where
they break, the moon sits behind drifting clouds and lays a shimmering path on
the water, a ship crosses the horizon, a fishing boat and a buoy ride the swell,
gulls circle, and now and then a whale comes up to blow.

Up and down change the sea from glassy calm to storm (the storm brings rain,
heavy cloud and lightning). Left click launches a fishing boat on the water,
startles the gulls in the sky, or switches the cottage light on land. Right
click on the water calls a whale up at that spot, anywhere else it sounds the
foghorn (space does too). f rolls the fog in or out, b changes the beam speed.
"""

import math

from engine import Scene, mix, rgb

TAU = math.tau
MAX_LEVEL = 5
MAX_LAYERS = 6

SKY_TOP = rgb(4, 6, 18)
SKY_LOW = rgb(20, 26, 50)
SKY_BANDS = 5
STAR = rgb(200, 204, 220)
STAR_DIM = rgb(96, 102, 132)

MOON = rgb(226, 222, 196)
MOON_SHADE = rgb(190, 188, 170)
MOON_GLOW = rgb(170, 178, 190)
PATH_FG = rgb(206, 212, 220)

CLOUD_LIGHT = rgb(52, 57, 80)
CLOUD_DARK = rgb(36, 40, 60)
CLOUD_MOON = rgb(98, 102, 120)
STORM_LIGHT = rgb(34, 37, 50)
STORM_DARK = rgb(22, 24, 34)
STORM_MOON = rgb(58, 61, 76)

SEA_FAR = rgb(36, 66, 100)
SEA_NEAR = rgb(5, 15, 32)
STORM_FAR = rgb(52, 66, 74)
STORM_NEAR = rgb(8, 18, 24)
CREST = rgb(120, 160, 190)
FOAM = rgb(226, 236, 240)
FOAM_DIM = rgb(140, 164, 180)
CREST_CHARS = ('"', "-", "_")
FOAM_CHARS = ('"', "~", "_")
PATTERNS = (("-_.", 0.022), ("~-.~", 0.05), ("~~^-,", 0.085))

ROCK = (rgb(30, 30, 40), rgb(22, 22, 31), rgb(40, 39, 48))
ROCK_WET = (rgb(18, 20, 28), rgb(12, 14, 21), rgb(24, 27, 36))
ROCK_RIM = rgb(54, 56, 70)
ROCK_RIM_WET = rgb(34, 38, 50)
ROCK_LINE = rgb(74, 76, 92)
TURF = rgb(20, 36, 28)
GRASS = rgb(62, 104, 70)

TOWER_WHITE = rgb(170, 170, 178)
TOWER_WHITE_DARK = rgb(112, 112, 126)
TOWER_RED = rgb(150, 44, 40)
TOWER_RED_DARK = rgb(96, 30, 32)
GALLERY = rgb(40, 42, 54)
RAIL = rgb(150, 150, 160)
LANTERN = rgb(214, 180, 96)
LAMP_CORE = rgb(255, 250, 220)
LAMP_GLOW = rgb(230, 200, 120)
ROOF = rgb(96, 36, 34)
WALL = rgb(64, 60, 62)
COTTAGE_ROOF = rgb(70, 40, 34)
DOOR = rgb(34, 24, 20)
WINDOW_WARM = rgb(236, 190, 96)
WINDOW_DARK = rgb(26, 28, 38)
WINDOW_FRAME = rgb(90, 60, 30)
SMOKE = (rgb(120, 122, 134), rgb(78, 82, 98))

BEAM = rgb(255, 238, 176)
BEAM_PERIODS = (14.0, 8.0, 24.0)
FOG = rgb(126, 136, 148)
FLASH = rgb(170, 180, 225)
BOLT = rgb(240, 242, 255)
RAIN = rgb(92, 106, 134)
RINGS = (rgb(204, 194, 150), rgb(132, 128, 122), rgb(78, 82, 98))
RING_LIFE = 3.2
RING_SPEED = 15.0

SHIP_TOP = "  _[]_i       "
SHIP_BOTTOM = "\\__:_:_.___._/"
SHIP = rgb(74, 80, 104)
SHIP_LIGHT = rgb(240, 206, 120)
SHIP_SPEED = 1.5

BOAT_BIG = ("   *_   ", " __|#|_ ", " \\_____/")
BOAT_SMALL = ("  |\\ ", "\\_|_/")
BOAT = rgb(168, 126, 82)
BOAT_HULL = rgb(46, 32, 26)
BOAT_LIGHT = rgb(250, 214, 120)
SAIL = rgb(176, 176, 170)
MAX_BOATS = 6

BUOY = rgb(196, 64, 52)
BUOY_ON = rgb(255, 96, 70)
BUOY_OFF = rgb(110, 40, 40)
GULL = rgb(190, 192, 200)
WHALE = rgb(98, 114, 138)
WHALE_LIFE = 6.5
MAX_SPRAY = 140
MIRROR = str.maketrans("()[]/\\", ")(][\\/")


def mirror(text):
    return text[::-1].translate(MIRROR)


class LitMap(dict):
    """Colour -> the same colour blended toward a light; filled in on demand."""

    def __init__(self, target, amount):
        dict.__init__(self)
        self.target = target
        self.amount = amount

    def __missing__(self, c):
        out = self[c] = mix(c, self.target, self.amount)
        return out


class Lighthouse(Scene):
    name = "lighthouse"
    keys = "up/dn sea  click boat  r-click horn  f fog  b beam"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.built = False
        self.level = 2
        self.sea = self.level / MAX_LEVEL
        self.clock = 0.0
        self.drift = 0.0
        self.fog = False
        self.fogAmount = 0.0
        self.fogTimer = rng.uniform(80.0, 140.0)
        self.beamIndex = 0
        self.beamAngle = rng.uniform(-0.6, 0.3)
        self.windowLit = True
        self.beamDim = LitMap(BEAM, 0.13)
        self.beamCore = LitMap(BEAM, 0.27)
        self.beamFg = LitMap(BEAM, 0.45)
        self.pathDim = LitMap(MOON_GLOW, 0.17)
        self.pathBright = LitMap(MOON_GLOW, 0.4)
        self.fogBg = LitMap(FOG, 0.22)
        self.fogFg = LitMap(FOG, 0.4)
        self.flashBg = LitMap(FLASH, 0.22)
        self.clear_actors()

    def clear_actors(self):
        self.boats = []
        self.spray = []
        self.smoke = []
        self.rings = []
        self.whale = None
        self.bolt = None
        self.ship = None
        self.nextShip = 0.0
        self.nextWhale = self.rng.uniform(25.0, 50.0)
        self.nextBolt = self.rng.uniform(4.0, 9.0)
        self.nextSmoke = 0.0

    def resize(self, cols, rows):
        if (cols, rows) == (self.cols, self.rows) and self.built:
            return
        self.cols, self.rows = cols, rows
        self.built = False
        self.clear_actors()
        if cols < 1 or rows < 1:
            return
        self.build()
        self.built = True

    # ---- static layout -------------------------------------------------

    def build(self):
        rng = self.rng
        cols, rows = self.cols, self.rows
        horizon = int(rows * 0.58)
        if rows >= 4:
            horizon = max(2, horizon)
        horizon = max(0, min(rows - 1, horizon))
        self.horizon = horizon
        seaRows = rows - horizon

        layers = max(1, min(MAX_LAYERS, (seaRows + 1) // 2))
        sizes = [1] * layers
        spare = seaRows - layers
        total = sum(range(1, layers + 1))
        for k in range(layers):
            sizes[k] += spare * (k + 1) // total
        sizes[-1] += seaRows - sum(sizes)
        self.layers = layers
        self.sizes = sizes
        self.tops = []
        self.layerOf = [0] * rows
        y = horizon
        for k in range(layers):
            self.tops.append(y)
            for r in range(y, min(rows, y + sizes[k])):
                self.layerOf[r] = k
            y += sizes[k]
        self.waveK = [TAU / (10.0 + 7.0 * k) for k in range(layers)]
        self.wavePhase = [rng.uniform(0, TAU) for _ in range(layers)]
        self.swellPhase = [rng.uniform(0, TAU) for _ in range(layers)]
        self.tables = {}
        self.set_amps()

        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]
        bands = [mix(SKY_TOP, SKY_LOW, i / (SKY_BANDS - 1)) for i in range(SKY_BANDS)]
        bgs = []
        for y in range(rows):
            if y < horizon:
                bgs.append([bands[min(SKY_BANDS - 1, y * SKY_BANDS // horizon)]] * cols)
            else:
                bgs.append([SEA_NEAR] * cols)
        self.baseChars, self.baseFgs, self.baseBgs = chars, fgs, bgs

        self.twinklers = []
        starRows = horizon - 2
        if starRows > 0:
            for _ in range(cols * starRows // 55):
                x = rng.randrange(cols)
                y = rng.randrange(starRows)
                roll = rng.random()
                chars[y][x] = "." if roll < 0.8 else ("+" if roll < 0.93 else "*")
                fgs[y][x] = STAR if rng.random() < 0.3 else STAR_DIM
                if len(self.twinklers) < 10 + cols // 8 and rng.random() < 0.3:
                    self.twinklers.append((x, y, rng.uniform(0, TAU), rng.uniform(1.0, 3.0)))

        self.build_moon()
        self.build_land()
        self.build_tower()
        self.build_rocks()

        self.cloudLimit = max(0, min(int(horizon * 0.5), self.cliffTop - 4))
        self.clouds = []
        if self.cloudLimit >= 2:
            for _ in range(cols // 32 + 2):
                self.clouds.append(self.new_cloud(False, 0))
            for i in range(cols // 16 + 2):
                self.clouds.append(self.new_cloud(True, (3, 4, 4, 5, 5)[i % 5]))

        self.gulls = []
        if horizon >= 5 and cols >= 16:
            for _ in range(min(8, 3 + cols // 40)):
                # anchor x, anchor y, radius x, radius y, angle, turn rate, offset x, y, velocity x, y, fright
                self.gulls.append(
                    [
                        rng.uniform(0.25, 0.85) * cols,
                        rng.uniform(0.3, 0.8) * horizon,
                        rng.uniform(5.0, min(22.0, cols * 0.2)),
                        rng.uniform(0.8, max(1.0, horizon * 0.12)),
                        rng.uniform(0, TAU),
                        rng.choice((-1, 1)) * rng.uniform(0.18, 0.4),
                        0.0,
                        0.0,
                        0.0,
                        0.0,
                        0.0,
                    ]
                )

        self.fogBands = []
        for _ in range(5 + cols // 14):
            row = rng.randint(max(0, horizon - 4), max(0, horizon - 4, horizon + int(seaRows * 0.7)))
            self.fogBands.append(
                [rng.uniform(0, cols), row, rng.uniform(16.0, 56.0), rng.uniform(0.8, 2.2), rng.choice((1, 2, 2))]
            )

        self.rain = [[rng.uniform(0, cols), rng.uniform(0, rows)] for _ in range(min(220, cols * rows // 55))]

        self.patterns = []
        for letters, density in PATTERNS:
            variant = []
            for i in range(seaRows):
                chance = density * (0.4 if i == 0 else 1.0)
                variant.append([rng.choice(letters) if rng.random() < chance else " " for _ in range(cols)])
            self.patterns.append(variant)

        self.buoy = None
        if cols >= 30 and seaRows >= 3:
            self.buoy = (int(cols * 0.5), max(1, layers // 2) if layers > 1 else 0)
        if cols >= 24 and seaRows >= 4:
            self.boats.append([cols * 0.4, max(0, layers - 2), -rng.uniform(0.5, 0.9)])
            if horizon >= 4:
                self.ship = [rng.uniform(0.5, 0.85) * cols, rng.choice((-1, 1))]

    def paint(self, x, y, ch, fg, bg=None):
        if 0 <= x < self.cols and 0 <= y < self.rows:
            self.baseChars[y][x] = ch
            self.baseFgs[y][x] = fg
            if bg is not None:
                self.baseBgs[y][x] = bg

    def build_moon(self):
        cols, horizon = self.cols, self.horizon
        bgs = self.baseBgs
        self.moon = None
        if horizon < 6 or cols < 20:
            return
        r = max(1, min(3, horizon // 10))
        mx = int(cols * 0.68)
        my = max(r + 1, int(horizon * 0.2))
        for dy in range(-r - 1, r + 2):
            y = my + dy
            if not 0 <= y < horizon:
                continue
            inside = abs(dy) <= r
            near = min(r, abs(dy))
            half = int(round(2.0 * r * math.sqrt(max(0.0, 1.0 - (near / (r + 0.35)) ** 2))))
            reach = half + 2 if inside else half
            for x in range(max(0, mx - reach), min(cols, mx + reach + 1)):
                if inside and abs(x - mx) <= half:
                    bgs[y][x] = MOON
                    self.baseChars[y][x] = " "
                else:
                    bgs[y][x] = mix(bgs[y][x], MOON, 0.12)
        if r >= 2:
            for dx, dy in ((-2, -1), (-1, -1), (2, 1), (3, 1), (-3, 1)):
                if bgs[my + dy][mx + dx] == MOON:
                    bgs[my + dy][mx + dx] = MOON_SHADE
        self.moon = (mx, my, r)

    def build_land(self):
        rng = self.rng
        cols, rows, horizon = self.cols, self.rows, self.horizon
        cliffWidth = min(46, int(cols * 0.24)) if cols >= 12 else 0
        cliffTop = horizon - min(horizon, int(horizon * 0.2) + 1)
        flatEnd = max(0, cliffWidth - 3)
        landTop = [rows] * cols
        top = cliffTop
        if cliffWidth:
            for x in range(cols):
                if x >= flatEnd:
                    top += rng.choice((0, 1, 2, 3) if top < horizon - 1 else (1, 1, 2, 2, 3))
                    if top >= rows:
                        break
                landTop[x] = top
        edge = []
        e = 0
        for y in range(rows):
            while e < cols and landTop[e] <= y:
                e += 1
            edge.append(e)
        for x in range(cols):
            for y in range(landTop[x], rows):
                wet = y >= horizon
                ch = " "
                fg = ROCK_LINE
                bg = (ROCK_WET if wet else ROCK)[((x + 3 * y) // 11) % 3]
                if x == edge[y] - 1 and y > landTop[x]:
                    bg = ROCK_RIM_WET if wet else ROCK_RIM
                if y == landTop[x]:
                    if wet:
                        ch = rng.choice("_.-_ ")
                    else:
                        ch = rng.choice("\"\",.'_")
                        fg = GRASS
                        bg = TURF
                elif rng.random() < 0.08:
                    ch = rng.choice("/\\'|_.")
                self.paint(x, y, ch, fg, bg)
        self.cliffWidth = cliffWidth
        self.cliffTop = cliffTop
        self.flatEnd = flatEnd
        self.landTop = landTop
        self.edge = edge

    def build_tower(self):
        cols, horizon = self.cols, self.horizon
        cliffTop, cliffWidth = self.cliffTop, self.cliffWidth
        bgs = self.baseBgs
        self.lamp = None
        self.window = None
        self.chimney = None
        self.structures = []
        half = 3 if cliffWidth >= 16 else (2 if cliffWidth >= 10 else 1)
        topHalf = max(1, half - 1)
        tx = self.flatEnd - 2 - half
        body = min(14, cliffTop - 4, int(horizon * 0.45))
        if cliffWidth < 6 or tx - half < 0 or tx + half >= cols or body < 2:
            return
        lampHalf = max(0, topHalf - 1)
        galleryRow = cliffTop - body - 1
        lampRow = galleryRow - 1
        for dy in (-1, 0, 1):
            for dx in range(-lampHalf - 3, lampHalf + 4):
                x, y = tx + dx, lampRow + dy
                if 0 <= x < cols and 0 <= y < horizon:
                    bgs[y][x] = mix(bgs[y][x], LAMP_GLOW, 0.2 if dy == 0 else 0.1)
        stripe = max(1, round(body / 6))
        for i in range(body):
            y = cliffTop - body + i
            width = topHalf if i < body * 0.55 else half
            red = (i // stripe) % 2 == 0
            shadow = max(1, (2 * width + 1) // 3)
            for x in range(tx - width, tx + width + 1):
                dark = x < tx - width + shadow
                if red:
                    self.paint(x, y, " ", 0, TOWER_RED_DARK if dark else TOWER_RED)
                else:
                    self.paint(x, y, " ", 0, TOWER_WHITE_DARK if dark else TOWER_WHITE)
            if body >= 5 and i == body // 2:
                self.paint(tx, y, " ", 0, WINDOW_WARM)
            if i == body - 1:
                self.paint(tx, y, " ", 0, DOOR)
            self.structures.append((y, tx - width, tx + width + 1))
        for x in range(tx - topHalf - 1, tx + topHalf + 2):
            self.paint(x, galleryRow, "=", RAIL, GALLERY)
        self.structures.append((galleryRow, max(0, tx - topHalf - 1), tx + topHalf + 2))
        for x in range(tx - lampHalf, tx + lampHalf + 1):
            self.paint(x, lampRow, "|" if x != tx else "*", GALLERY if x != tx else LAMP_CORE, LANTERN)
        self.structures.append((lampRow, tx - lampHalf, tx + lampHalf + 1))
        if lampHalf:
            self.paint(tx - lampHalf, lampRow - 1, "/", ROOF)
            self.paint(tx + lampHalf, lampRow - 1, "\\", ROOF)
            for x in range(tx - lampHalf + 1, tx + lampHalf):
                self.paint(x, lampRow - 1, "^", ROOF)
        else:
            self.paint(tx, lampRow - 1, "^", ROOF)
        self.structures.append((lampRow - 1, tx - lampHalf, tx + lampHalf + 1))
        self.lamp = (tx, lampRow)

        right = tx - half - 3
        left = right - 6
        wallRow = cliffTop - 1
        if left < 1 or wallRow < 4:
            return
        for x in range(left, right + 1):
            self.paint(x, wallRow, " ", 0, WALL)
        self.paint(left + 4, wallRow, " ", 0, DOOR)
        self.paint(left, wallRow - 1, "/", COTTAGE_ROOF)
        self.paint(right, wallRow - 1, "\\", COTTAGE_ROOF)
        for x in range(left + 1, right):
            self.paint(x, wallRow - 1, "=" if x % 2 else " ", ROOF, COTTAGE_ROOF)
        for x in range(left + 1, left + 4):
            self.paint(x, wallRow - 2, "_", COTTAGE_ROOF)
        self.paint(left + 5, wallRow - 2, " ", 0, WALL)
        self.structures.append((wallRow, left, right + 1))
        self.structures.append((wallRow - 1, left, right + 1))
        self.structures.append((wallRow - 2, left + 1, left + 6))
        self.window = (left + 1, wallRow)
        self.chimney = (left + 5, wallRow - 3)

    def build_rocks(self):
        rng = self.rng
        cols, rows, horizon = self.cols, self.rows, self.horizon
        self.rockCells = []
        self.sprayPoints = []
        if self.layers < 3 or cols < 40:
            return
        x = 0
        for i in range(1 + (cols >= 120)):
            k = min(self.layers - 2, 1 + i)
            base = min(rows - 1, self.tops[k] + min(self.sizes[k] - 1, 1))
            width = rng.randint(5, 8)
            x = max(x, self.edge[base]) + rng.randint(6, 13)
            if x + width >= cols - 8:
                break
            left, right = x, x + width - 1
            self.sprayPoints.append((right + 1, k))
            for step in range(rng.randint(2, 3)):
                y = base - step
                if y < horizon - 1 or right - left < 1:
                    break
                for cx in range(left, right + 1):
                    wet = step == 0
                    bg = (ROCK_WET if wet else ROCK)[(cx // 3) % 2]
                    if cx == right:
                        bg = ROCK_RIM_WET if wet else ROCK_RIM
                    ch = rng.choice("/\\'_.") if rng.random() < 0.2 else " "
                    self.rockCells.append((cx, y, ch, ROCK_LINE, bg))
                left += rng.randint(1, 2)
                right -= rng.randint(0, 2)
            x += width

    def new_cloud(self, storm, minLevel):
        rng = self.rng
        radiusX = rng.uniform(7.0, 16.0) * (1.5 if storm else 1.0)
        radiusY = rng.randint(1, 2) + (1 if storm else 0)
        spans = []
        for dy in range(-radiusY, 1):
            frac = math.sqrt(max(0.0, 1.0 - (dy / (radiusY + 0.6)) ** 2))
            spans.append((dy, radiusX * frac * rng.uniform(0.7, 1.0), radiusX * frac * rng.uniform(0.7, 1.0)))
        spans.append((1, radiusX * rng.uniform(0.3, 0.6), radiusX * rng.uniform(0.3, 0.6)))
        y = rng.randint(min(radiusY, self.cloudLimit), self.cloudLimit)
        present = 1.0 if self.level >= minLevel else 0.0
        # x, y, speed, spans, lowest sea level it shows at, presence 0..1, storm, radius y
        return [rng.uniform(0, self.cols), y, rng.uniform(0.4, 1.1), spans, minLevel, present, storm, radiusY]

    def sea_tables(self, shown):
        table = self.tables.get(shown)
        if table is None:
            t = shown / MAX_LEVEL
            far = mix(SEA_FAR, STORM_FAR, t)
            near = mix(SEA_NEAR, STORM_NEAR, t)
            span = max(1, self.layers - 1)
            colours = [mix(far, near, k / span) for k in range(self.layers)]
            crest = [mix(c, CREST, 0.45) for c in colours]
            rowBg = []
            rowFg = []
            for y in range(self.horizon, self.rows):
                c = colours[self.layerOf[y]]
                rowBg.append([c] * self.cols)
                rowFg.append([mix(c, CREST, 0.3)] * self.cols)
            table = self.tables[shown] = (colours, crest, rowBg, rowFg)
        return table

    def set_amps(self):
        span = max(1, self.layers - 1)
        power = self.sea**1.15
        self.amps = [0.0] + [
            power * (0.3 + 0.7 * k / span) * min(2.8, self.sizes[k] * 0.6 + 0.4) for k in range(1, self.layers)
        ]
        self.crestLimit = 0.45 - self.sea
        self.foamLimit = 1.12 - self.sea

    def surface(self, k, x):
        """Where layer k's water surface is at column x: (row, third of the cell, wave height -1..1)."""
        wk = self.waveK[k]
        raw = 0.72 * math.sin(x * wk + self.wavePhase[k]) + 0.28 * math.sin(x * wk * 0.37 + self.swellPhase[k])
        u = 0.5 + 0.5 * raw
        s = 2.0 * u * u - 1.0
        top = self.tops[k]
        h = top + 0.5 - self.amps[k] * (s + 0.3)
        row = int(h)
        low = top + self.sizes[k] - 1
        if row < self.horizon:
            return self.horizon, 0, s
        if row > low:
            return low, 2, s
        return row, int((h - row) * 3), s

    def on_land(self, col, row):
        if row >= self.landTop[col]:
            return True
        return any(y == row and a <= col < b for y, a, b in self.structures)

    # ---- actions ---------------------------------------------------------

    def launch_boat(self, col, row):
        """Put a fishing boat on the water at a cell."""
        k = self.layerOf[row]
        direction = self.rng.choice((-1, 1))
        if len(self.boats) >= MAX_BOATS:
            self.boats.pop(0)
        self.boats.append([float(col), k, direction * self.rng.uniform(0.5, 1.0) * (1.0 + 0.15 * k)])
        self.burst(col, row, 0.6)

    def call_whale(self, col=None, row=None):
        """Bring a whale up to blow at a cell (a random spot when none is given)."""
        if self.rows - self.horizon < 3 or self.cols < 24:
            return
        if col is None:
            low = min(self.cols - 6, self.edge[self.rows - 1] + 8)
            if low >= self.cols - 6:
                return
            col = self.rng.randint(low, self.cols - 6)
            row = self.rng.randint(self.horizon + 1, self.rows - 1)
        self.whale = [col, self.layerOf[row], 0.0]

    def foghorn(self):
        """Sound the horn: rings spread from the lantern and the gulls take fright."""
        if self.lamp is None:
            cx, cy = self.cols * 0.2, self.horizon
        else:
            cx, cy = self.lamp[0] + 0.5, self.lamp[1] * 2 + 3.0
        if len(self.rings) < 9:
            for delay in (0.0, -0.45, -0.9):
                self.rings.append([cx, cy, delay])
        self.startle(cx, cy / 2, None)

    def startle(self, col, row, reach):
        for gull in self.gulls:
            gx, gy = self.gull_at(gull)
            dx = gx - col
            dy = (gy - row) * 2.0
            d = math.hypot(dx, dy) or 1.0
            if reach is not None and d > reach:
                continue
            gull[8] += dx / d * 20.0 + self.rng.uniform(-4.0, 4.0)
            gull[9] += dy / d * 4.0 - 3.0
            gull[10] = 3.0

    def strike(self, col=None):
        """A lightning bolt from the clouds down to the sea."""
        if self.horizon < 4:
            return
        rng = self.rng
        cols = self.cols
        if col is None:
            col = rng.randint(cols // 3, cols - 1)
        x = max(0, min(cols - 1, col))
        cells = []
        for y in range(self.horizon - 1, rng.randint(0, self.horizon // 4) - 1, -1):
            dx = rng.choice((-1, 0, 0, 1))
            if not 0 <= x + dx < cols:
                dx = 0
            cells.append((x, y, "|" if dx == 0 else ("/" if dx > 0 else "\\")))
            x += dx
        self.bolt = [cells, 0.0]
        self.burst(col, self.horizon, 1.0)

    def burst(self, col, row, strength):
        rng = self.rng
        for _ in range(int(3 + 6 * strength)):
            if len(self.spray) >= MAX_SPRAY:
                break
            self.spray.append(
                [
                    col + rng.uniform(-1.5, 1.5),
                    float(row),
                    rng.uniform(-4.0, 4.0),
                    -rng.uniform(2.0, 5.0) * (0.6 + strength),
                    0.0,
                    rng.uniform(0.5, 1.1),
                ]
            )

    def gull_at(self, gull):
        return (
            gull[0] + gull[2] * math.cos(gull[4]) + gull[6],
            gull[1] + gull[3] * math.sin(2.0 * gull[4]) + gull[7],
        )

    # ---- simulation ------------------------------------------------------

    def step(self, dt):
        if not self.built:
            return
        rng = self.rng
        cols, rows, horizon = self.cols, self.rows, self.horizon
        self.clock += dt
        target = self.level / MAX_LEVEL
        self.sea += (target - self.sea) * min(1.0, dt * 0.9)
        sea = self.sea
        self.set_amps()
        pace = 0.5 + 1.3 * sea
        for k in range(self.layers):
            self.wavePhase[k] += dt * (0.55 + 0.16 * k) * pace
            self.swellPhase[k] += dt * 0.23 * pace
        self.drift += dt * (1.0 + 4.0 * sea)

        turn = TAU / BEAM_PERIODS[self.beamIndex]
        if math.cos(self.beamAngle) < -0.25:
            turn *= 1.9
        self.beamAngle = (self.beamAngle + turn * dt) % TAU

        wind = 0.6 + 2.2 * sea
        for cloud in self.clouds:
            cloud[0] -= cloud[2] * wind * dt
            reach = 26.0 if cloud[6] else 18.0
            if cloud[0] < -reach:
                cloud[0] = cols + reach
            want = 1.0 if self.level >= cloud[4] else 0.0
            cloud[5] += max(-dt * 0.35, min(dt * 0.35, want - cloud[5]))

        self.fogTimer -= dt
        if self.fogTimer <= 0:
            self.fog = not self.fog
            self.fogTimer = rng.uniform(40.0, 60.0) if self.fog else rng.uniform(90.0, 160.0)
        self.fogAmount += max(-dt * 0.25, min(dt * 0.25, (1.0 if self.fog else 0.0) - self.fogAmount))
        for band in self.fogBands:
            band[0] -= band[3] * dt
            if band[0] < -band[2]:
                band[0] = cols + band[2]

        for gull in self.gulls:
            fast = 2.2 if gull[10] > 0 else 1.0
            gull[4] += gull[5] * fast * dt
            gull[8] += (-1.3 * gull[6] - 1.7 * gull[8]) * dt
            gull[9] += (-1.3 * gull[7] - 1.7 * gull[9]) * dt
            gull[6] += gull[8] * dt
            gull[7] += gull[9] * dt
            gull[10] = max(0.0, gull[10] - dt)

        if self.ship is not None:
            self.ship[0] += self.ship[1] * SHIP_SPEED * dt
            if self.ship[0] > cols + 2 or self.ship[0] < -len(SHIP_BOTTOM) - 2:
                self.ship = None
                self.nextShip = rng.uniform(15.0, 40.0)
        elif horizon >= 4 and cols >= 24:
            self.nextShip -= dt
            if self.nextShip <= 0:
                direction = rng.choice((-1, 1))
                self.ship = [-len(SHIP_BOTTOM) if direction > 0 else float(cols), direction]

        kept = []
        for boat in self.boats:
            boat[0] += boat[2] * dt
            shore = self.edge[min(rows - 1, self.tops[boat[1]] + self.sizes[boat[1]] - 1)]
            if boat[0] < shore + 2 and boat[2] < 0:
                boat[2] = -boat[2]
            if boat[0] < cols + 4:
                kept.append(boat)
        self.boats = kept
        if not self.boats and cols >= 24 and rows - horizon >= 4 and rng.random() < dt * 0.1:
            self.boats.append([cols + 2.0, rng.randrange(self.layers), -rng.uniform(0.6, 1.1)])

        if self.whale is not None:
            before = self.whale[2]
            self.whale[2] += dt
            if before < WHALE_LIFE - 0.7 <= self.whale[2]:
                row = self.surface(self.whale[1], self.whale[0])[0]
                self.burst(self.whale[0] + 3, row, 0.8)
            if self.whale[2] > WHALE_LIFE:
                self.whale = None
        else:
            self.nextWhale -= dt
            if self.nextWhale <= 0:
                self.nextWhale = rng.uniform(50.0, 110.0)
                self.call_whale()

        if sea > 0.12 and len(self.spray) < MAX_SPRAY:
            points = list(self.sprayPoints)
            for k in range(1, self.layers):
                points.append((self.edge[min(rows - 1, self.tops[k] + self.sizes[k] // 2)], k))
            for x, k in points:
                if x >= cols:
                    continue
                row, _, s = self.surface(k, x)
                strength = (s - 0.2) * self.amps[k]
                if strength > 0 and rng.random() < dt * 16.0 * strength:
                    for _ in range(1 + int(strength * 2)):
                        self.spray.append(
                            [
                                x + rng.uniform(-1.0, 1.5),
                                float(row),
                                rng.uniform(-1.5, 4.0),
                                -rng.uniform(2.0, 5.0) * (0.6 + strength),
                                0.0,
                                rng.uniform(0.5, 1.1),
                            ]
                        )
        for item in self.spray:
            item[0] += item[2] * dt
            item[1] += item[3] * dt
            item[3] += 9.0 * dt
            item[4] += dt
        self.spray = [s for s in self.spray if s[4] < s[5]]

        if self.chimney is not None and self.windowLit:
            self.nextSmoke -= dt
            if self.nextSmoke <= 0:
                self.nextSmoke = rng.uniform(0.5, 0.9)
                self.smoke.append([float(self.chimney[0]), float(self.chimney[1]), 0.0])
        for puff in self.smoke:
            puff[0] -= (0.3 + 1.6 * sea) * dt
            puff[1] -= 0.8 * dt
            puff[2] += dt
        self.smoke = [p for p in self.smoke if p[2] < 4.0]

        for ring in self.rings:
            ring[2] += dt
        self.rings = [r for r in self.rings if r[2] < RING_LIFE]

        active = int(len(self.rain) * max(0.0, min(1.0, (sea - 0.5) / 0.45)))
        for drop in self.rain[:active]:
            drop[0] -= 14.0 * dt
            drop[1] += 24.0 * dt
            if drop[1] >= rows:
                drop[1] -= rows
                drop[0] = rng.uniform(0, cols + rows * 0.6)
        self.rainActive = active

        if self.bolt is not None:
            self.bolt[1] += dt
            if self.bolt[1] > 0.45:
                self.bolt = None
        if self.level == MAX_LEVEL and sea > 0.85:
            self.nextBolt -= dt
            if self.nextBolt <= 0:
                self.nextBolt = rng.uniform(7.0, 18.0)
                self.strike()

    # ---- drawing ---------------------------------------------------------

    def put(self, chars, fgs, x, y, ch, fg):
        if 0 <= x < self.cols and 0 <= y < self.rows:
            chars[y][x] = ch
            fgs[y][x] = fg

    def draw_sky(self, chars, fgs, bgs):
        cols, horizon = self.cols, self.horizon
        clock = self.clock
        for x, y, phase, rate in self.twinklers:
            fgs[y][x] = STAR if math.sin(clock * rate + phase) > 0.2 else STAR_DIM

        if self.ship is not None:
            x0 = math.floor(self.ship[0])
            top, bottom = SHIP_TOP, SHIP_BOTTOM
            if self.ship[1] < 0:
                top, bottom = mirror(top), mirror(bottom)
            for y, text in ((horizon - 2, top), (horizon - 1, bottom)):
                if y < 0:
                    continue
                shore = self.edge[y]
                for i, ch in enumerate(text):
                    x = x0 + i
                    if ch != " " and shore <= x < cols:
                        chars[y][x] = ch
                        fgs[y][x] = SHIP_LIGHT if ch in ":.[]" else SHIP

        covered = False
        limit = max(0, self.cliffTop - 1)
        moon = self.moon
        for x, y, _, spans, _, present, storm, radiusY in self.clouds:
            if present < 0.05:
                continue
            light, dark, lit = (STORM_LIGHT, STORM_DARK, STORM_MOON) if storm else (CLOUD_LIGHT, CLOUD_DARK, CLOUD_MOON)
            for dy, left, right in spans:
                row = y + dy
                if not 0 <= row < limit or abs(dy) > radiusY * present + 0.5:
                    continue
                a = max(0, int(x - left * present))
                b = min(cols, int(x + right * present) + 1)
                if b <= a:
                    continue
                bgs[row][a:b] = [dark if dy >= 0 else light] * (b - a)
                chars[row][a:b] = [" "] * (b - a)
                if moon is not None and abs(row - moon[1]) <= moon[2] + 1:
                    reach = 4 * moon[2] + 5
                    ma = max(a, moon[0] - reach)
                    mb = min(b, moon[0] + reach + 1)
                    if mb > ma:
                        bgs[row][ma:mb] = [lit] * (mb - ma)
                        if row == moon[1] and ma <= moon[0] < mb:
                            covered = True

        for y, a, b in self.structures:
            chars[y][a:b] = self.baseChars[y][a:b]
            fgs[y][a:b] = self.baseFgs[y][a:b]
            bgs[y][a:b] = self.baseBgs[y][a:b]
        if self.window is not None:
            x, y = self.window
            for i, ch in enumerate("[]"):
                chars[y][x + i] = ch
                fgs[y][x + i] = WINDOW_FRAME
                bgs[y][x + i] = WINDOW_WARM if self.windowLit else WINDOW_DARK
        return covered

    def draw_sea(self, chars, fgs, bgs, covered):
        cols, rows, horizon = self.cols, self.rows, self.horizon
        sin = math.sin
        shown = int(round(self.sea * MAX_LEVEL))
        colours, crestFg, rowBg, rowFg = self.sea_tables(shown)
        patterns = self.patterns[0 if shown <= 1 else (1 if shown <= 3 else 2)]
        for y in range(horizon, rows):
            i = y - horizon
            pattern = patterns[i]
            shift = int(self.drift * (0.4 + 0.12 * i)) % cols
            chars[y] = pattern[shift:] + pattern[:shift]
            fgs[y] = rowFg[i][:]
            bgs[y] = rowBg[i][:]

        first = self.edge[horizon]
        crestLimit, foamLimit = self.crestLimit, self.foamLimit
        for k in range(1, self.layers):
            amp = self.amps[k]
            top = self.tops[k]
            low = top + self.sizes[k] - 1
            mine = colours[k]
            behind = colours[k - 1]
            crest = crestFg[k]
            wk = self.waveK[k]
            wk2 = wk * 0.37
            p1 = self.wavePhase[k]
            p2 = self.swellPhase[k]
            drawCrest = amp > 0.12
            near = k >= self.layers - 2
            base = top + 0.5 - amp * 0.3
            prev = -2.0
            for x in range(first, cols):
                u = 0.5 + 0.36 * sin(x * wk + p1) + 0.14 * sin(x * wk2 + p2)
                s = 2.0 * u * u - 1.0
                h = base - amp * s
                row = int(h)
                if row < horizon:
                    row = horizon
                    sub = 0
                elif row > low:
                    row = low
                    sub = 2
                else:
                    sub = int((h - row) * 3)
                start = row + 1 if sub == 2 else row
                if start < top:
                    for y in range(start, top):
                        bgs[y][x] = mine
                        chars[y][x] = " "
                elif start > top:
                    for y in range(top, start):
                        bgs[y][x] = behind
                        chars[y][x] = " "
                if drawCrest and s > crestLimit:
                    if s > foamLimit:
                        chars[row][x] = FOAM_CHARS[sub]
                        fgs[row][x] = FOAM
                        if near and prev < s and s > foamLimit + 0.2 and row < low and x % 2:
                            chars[row + 1][x] = "."
                            fgs[row + 1][x] = FOAM_DIM
                    else:
                        chars[row][x] = CREST_CHARS[sub]
                        fgs[row][x] = crest
                prev = s

        if self.moon is not None:
            mx = self.moon[0]
            tick = int(self.clock * 5)
            tq = tick / 5.0
            rough = 1.0 + self.sea * 1.5
            dim, bright = self.pathDim, self.pathBright
            for y in range(horizon, rows):
                i = y - horizon
                shore = self.edge[y]
                width = min(cols / 5.0, (1.2 + i * 0.55) * rough)
                rowB, rowC, rowF = bgs[y], chars[y], fgs[y]
                for j in range(1 if covered else 2):
                    centre = mx + width * 0.7 * sin(tq * (0.7 + 0.3 * j) + i * 1.7 + j * 2.6)
                    half = width * (0.3 + 0.22 * sin(tq * 1.1 + i * 2.3 + j * 1.3)) / rough + 0.5
                    a = max(shore, int(centre - half))
                    b = min(cols, int(centre + half) + 1)
                    if b <= a:
                        continue
                    lit = bright if j == 0 and not covered else dim
                    rowB[a:b] = [lit[c] for c in rowB[a:b]]
                    for x in range(a, b):
                        if rowC[x] == " " and (x + i + tick) % 3 == 0:
                            rowC[x] = "~"
                            rowF[x] = PATH_FG

    def draw_floaters(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        clock = self.clock
        put = self.put
        if self.whale is not None:
            x, k, age = self.whale
            row = self.surface(k, x + 3)[0]
            if age < 4.4:
                hump = "  .--.  " if age < 0.7 or age > 3.8 else '_.-""-._'
                for i, ch in enumerate(hump):
                    if ch != " ":
                        put(chars, fgs, x + i, row, ch, WHALE)
            if 1.0 < age < 3.4:
                flip = int(age * 6) % 2
                plume = ("  |  ", " \\:/ ", ". ' .") if flip else ("  :  ", " ':' ", "' . '")
                for j, text in enumerate(plume[: 1 + int((age - 1.0) * 5)]):
                    for i, ch in enumerate(text):
                        if ch != " ":
                            put(chars, fgs, x + 1 + i, row - 1 - j, ch, FOAM if j else FOAM_DIM)
            if 4.4 <= age < WHALE_LIFE - 0.6:
                for i, ch in enumerate("`-.,.-'"):
                    put(chars, fgs, x + i, row - 2, ch, WHALE)
                put(chars, fgs, x + 3, row - 1, ")", WHALE)
                put(chars, fgs, x + 4, row - 1, "(", WHALE)

        if self.buoy is not None:
            x, k = self.buoy
            row, sub, _ = self.surface(k, x)
            if sub == 0:
                row -= 1
            for i, ch in enumerate("/_\\"):
                put(chars, fgs, x - 1 + i, row, ch, BUOY)
            on = clock % 2.4 < 0.4
            put(chars, fgs, x, row - 1, "*" if on else ".", BUOY_ON if on else BUOY_OFF)
            if on:
                put(chars, fgs, x, row + 1, ":", BUOY_OFF)

        for bx, k, speed in self.boats:
            sprite = BOAT_BIG if k >= max(1, self.layers // 2) else BOAT_SMALL
            if speed > 0:
                sprite = [mirror(text) for text in sprite]
            x0 = math.floor(bx)
            row, sub, _ = self.surface(k, x0 + len(sprite[0]) // 2)
            if sub == 0:
                row -= 1
            last = len(sprite) - 1
            for j, text in enumerate(sprite):
                y = row - last + j
                if not 0 <= y < rows:
                    continue
                for i, ch in enumerate(text):
                    x = x0 + i
                    if ch == " " or not 0 <= x < cols:
                        continue
                    chars[y][x] = ch
                    if ch in "*#":
                        fgs[y][x] = BOAT_LIGHT
                    elif j < last and ch in "|\\/" and sprite is not BOAT_BIG and len(sprite) == 2:
                        fgs[y][x] = SAIL
                    else:
                        fgs[y][x] = BOAT
                    if j == last:
                        bgs[y][x] = BOAT_HULL

        for x, y, ch, fg, bg in self.rockCells:
            chars[y][x] = ch
            fgs[y][x] = fg
            bgs[y][x] = bg

        rough = self.sea > 0.1
        for y in range(self.horizon, rows):
            shore = self.edge[y]
            if shore:
                chars[y][:shore] = self.baseChars[y][:shore]
                fgs[y][:shore] = self.baseFgs[y][:shore]
                bgs[y][:shore] = self.baseBgs[y][:shore]
            if 0 < shore < cols:
                s = self.surface(self.layerOf[y], shore)[2]
                if rough and s > 0.5:
                    chars[y][shore] = "%"
                    fgs[y][shore] = FOAM
                    put(chars, fgs, shore + 1, y, "~", FOAM_DIM)
                elif rough and s > 0.0:
                    chars[y][shore] = "~"
                    fgs[y][shore] = FOAM_DIM
                else:
                    chars[y][shore] = "."
                    fgs[y][shore] = FOAM_DIM

    def draw_air(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        put = self.put
        for x, y, _, _, age, life in self.spray:
            part = age / life
            put(chars, fgs, int(x), int(y), "'" if part < 0.35 else (":" if part < 0.6 else "."), FOAM if part < 0.6 else FOAM_DIM)
        for x, y, age in self.smoke:
            put(chars, fgs, int(x), int(y), "." if age < 1.0 else ("o" if age < 2.4 else "'"), SMOKE[age > 2.0])

        for gull in self.gulls:
            gx, gy = self.gull_at(gull)
            x, y = int(gx), int(gy)
            rate = 9.0 if gull[10] > 0 else 2.4
            wings = "^v^" if math.sin(self.clock * rate + gull[4] * 3.0) > 0 else "-v-"
            for i, ch in enumerate(wings):
                put(chars, fgs, x - 1 + i, y, ch, GULL)

        for cx, cy, age in self.rings:
            if age <= 0:
                continue
            radius = 1.0 + age * RING_SPEED
            fg = RINGS[min(2, int(age * 3 / RING_LIFE))]
            steps = max(12, int(TAU * radius * 0.8))
            for i in range(steps):
                ang = TAU * i / steps
                ca, sa = math.cos(ang), math.sin(ang)
                x = int(cx + radius * ca)
                y = int((cy + radius * sa) // 2)
                if 0 <= x < cols and 0 <= y < rows and chars[y][x] == " " and x >= self.edge[y]:
                    chars[y][x] = "-" if abs(sa) > 0.9 else (")" if ca > 0 else "(")
                    fgs[y][x] = fg

        for drop in self.rain[: self.rainActive]:
            x, y = int(drop[0]), int(drop[1])
            if 0 <= x < cols and 0 <= y < rows and chars[y][x] == " ":
                chars[y][x] = "/"
                fgs[y][x] = RAIN

        if self.bolt is not None:
            cells, age = self.bolt
            if age < 0.3:
                for x, y, ch in cells:
                    put(chars, fgs, x, y, ch, BOLT)
            if age < 0.1 or 0.16 < age < 0.24:
                flash = self.flashBg
                for y in range(self.horizon):
                    bgs[y] = [flash[c] for c in bgs[y]]

    def draw_fog(self, fgs, bgs):
        cols, rows = self.cols, self.rows
        amount = self.fogAmount
        fogBg, fogFg = self.fogBg, self.fogFg
        for x, row, length, _, thick in self.fogBands:
            half = length * amount * 0.5
            for j in range(thick):
                y = row + j
                if not 0 <= y < rows:
                    continue
                a = max(0, int(x - half * (1.0 - 0.35 * j)))
                b = min(cols, int(x + half) + 1)
                if b - a < 2:
                    continue
                bgs[y][a:b] = [fogBg[c] for c in bgs[y][a:b]]
                fgs[y][a:b] = [fogFg[c] for c in fgs[y][a:b]]

    def scan(self, triangle):
        """Rows a triangle (in half-row pixels) covers: {row: (first col, end col)}."""
        cols, rows = self.cols, self.rows
        ys = [p[1] for p in triangle]
        out = {}
        for y in range(max(0, int(min(ys) // 2)), min(rows - 1, int(max(ys) // 2)) + 1):
            py = y * 2 + 1.0
            xs = []
            for i in range(3):
                ax, ay = triangle[i]
                bx, by = triangle[i - 1]
                if (ay <= py) != (by <= py):
                    xs.append(ax + (py - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                a = max(0, int(min(xs)))
                b = min(cols, int(max(xs)) + 1)
                if b > a:
                    out[y] = (a, b)
        return out

    def draw_beam(self, chars, fgs, bgs):
        lx = self.lamp[0] + 0.5
        ly = self.lamp[1] * 2 + 1.0
        ca, sa = math.cos(self.beamAngle), math.sin(self.beamAngle)
        # The lamp turns level, like a real one. From the side that is a beam that reaches
        # out left or right and shortens as it swings round; it only ever dips, a little
        # always and more as it comes toward us across the water, and never climbs the sky.
        dx = self.cols * 0.85 * ca
        dy = (self.rows - self.lamp[1]) * (0.1 + 0.45 * max(0.0, sa))
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length
        spread = length * 0.075 + 1.0
        ex, ey = lx + dx, ly + dy
        outer = self.scan(((lx, ly), (ex + nx * spread, ey + ny * spread), (ex - nx * spread, ey - ny * spread)))
        ex, ey = lx + dx * 0.75, ly + dy * 0.75
        spread *= 0.3
        inner = self.scan(((lx, ly), (ex + nx * spread, ey + ny * spread), (ex - nx * spread, ey - ny * spread)))
        dim, core, lit = self.beamDim, self.beamCore, self.beamFg
        for y, (a, b) in outer.items():
            rowB = bgs[y]
            span = inner.get(y)
            c0, c1 = (max(a, span[0]), min(b, span[1])) if span is not None else (a, a)
            if c1 > c0:
                rowB[a:c0] = [dim[c] for c in rowB[a:c0]]
                rowB[c0:c1] = [core[c] for c in rowB[c0:c1]]
                rowB[c1:b] = [dim[c] for c in rowB[c1:b]]
            else:
                rowB[a:b] = [dim[c] for c in rowB[a:b]]
            fgs[y][a:b] = [lit[c] for c in fgs[y][a:b]]
        x, y = self.lamp
        chars[y][x] = "@" if sa > 0.75 else "*"
        fgs[y][x] = LAMP_CORE

    def features(self):
        return [(self, "draw_beam"), (self, "draw_floaters"), (self, "draw_air")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        if not self.built:
            cols, rows = max(0, self.cols), max(0, self.rows)
            return (
                [[" "] * cols for _ in range(rows)],
                [[0] * cols for _ in range(rows)],
                [[SKY_TOP] * cols for _ in range(rows)],
            )
        chars = [row[:] for row in self.baseChars]
        fgs = [row[:] for row in self.baseFgs]
        bgs = [row[:] for row in self.baseBgs]
        covered = self.draw_sky(chars, fgs, bgs)
        self.draw_sea(chars, fgs, bgs, covered)
        self.draw_floaters(chars, fgs, bgs)
        self.draw_air(chars, fgs, bgs)
        if self.fogAmount > 0.02:
            self.draw_fog(fgs, bgs)
        if self.lamp is not None:
            self.draw_beam(chars, fgs, bgs)
        return chars, fgs, bgs

    # ---- input -----------------------------------------------------------

    def key(self, key):
        if key == "up":
            self.level = min(MAX_LEVEL, self.level + 1)
        elif key == "down":
            self.level = max(0, self.level - 1)
        elif key == "f":
            self.fog = not self.fog
            self.fogTimer = 120.0
        elif key == "b":
            self.beamIndex = (self.beamIndex + 1) % len(BEAM_PERIODS)
        elif key == " " and self.built:
            self.foghorn()

    def click(self, col, row, button):
        if not self.built or not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        land = self.on_land(col, row)
        water = row >= self.horizon and not land
        if button == 1:
            if land:
                self.windowLit = not self.windowLit
                self.startle(col, row, 24.0)
            elif water:
                self.launch_boat(col, row)
            else:
                self.startle(col, row, 40.0)
        elif water:
            self.call_whale(col, row)
        else:
            self.foghorn()


SCENE = Lighthouse
