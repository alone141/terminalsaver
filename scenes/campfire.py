"""Campfire: a summer night in a forest clearing, seen from the side.

A small heat simulation drives the flames; sparks, smoke and a flickering glow
follow it. Up and down (or + and -) feed the fire or let it die down to embers.
Left click near the fire throws a log (or pokes it when the click is on the
logs), anywhere else it releases fireflies. Right click or s sends a shooting
star, f releases fireflies, m plants or removes the marshmallow, space pokes.
"""

import math

from engine import Scene, mix, rgb, shade

TAU = math.tau

FIRE_HZ = 14.0
MAX_FIRE_WIDTH = 23
MAX_LEVEL = 1.5
LEVEL_STEP = 0.15
START_LEVEL = 0.75
BOOST_HALF_LIFE = 9.0
MAX_BOOST = 0.75
LOG_FLIGHT = 0.5
GLOW_LEVELS = 10
GLOW_BANDS = 6
SKY_BANDS = 5
MAX_SPARKS = 140
MAX_SMOKE = 70
MAX_FIREFLIES = 40
RELEASED = 5
METEOR_TAIL = 7

SKY_TOP = rgb(3, 5, 16)
SKY_LOW = rgb(13, 22, 46)
MOON = rgb(226, 222, 190)
MOON_MARK = rgb(180, 176, 148)
CLOUD = (0, rgb(24, 31, 54), rgb(40, 48, 72), rgb(112, 116, 124))
STAR_DIM = rgb(96, 106, 140)
STAR_MID = rgb(168, 178, 206)
STAR_BRIGHT = rgb(240, 240, 255)
STAR_WARM = rgb(236, 214, 170)
METEOR = (rgb(255, 255, 255), rgb(196, 208, 255), rgb(124, 136, 190), rgb(64, 74, 118))

FAR_TREE = rgb(5, 12, 13)
FAR_FG = rgb(13, 28, 24)
PINE = rgb(2, 7, 6)
PINE_FG = rgb(12, 32, 22)
TRUNK = rgb(17, 11, 8)
TRUNK_FG = rgb(40, 27, 18)
GROUND_FAR = rgb(10, 20, 17)
GROUND = rgb(7, 15, 11)
GRASS = rgb(22, 46, 28)
DIRT = rgb(18, 14, 10)
DIRT_FG = rgb(44, 34, 24)
GLOW = rgb(214, 100, 30)

TENT_SIDE = rgb(24, 44, 50)
TENT_FRONT = rgb(34, 60, 66)
TENT_EDGE = rgb(84, 124, 126)
TENT_DOOR = rgb(5, 7, 9)
BARK = rgb(40, 25, 14)
BARK_FG = rgb(96, 64, 38)
STONE = rgb(86, 86, 94)
STEEL = rgb(40, 44, 50)
STEEL_FG = rgb(128, 134, 144)
STEAM = rgb(120, 124, 136)
STICK = rgb(120, 86, 52)
OWL = rgb(104, 88, 66)
OWL_EYE = rgb(240, 206, 70)

# heat band -> (char, foreground, background or None to keep what is behind)
FLAME = (
    None,
    (".", rgb(150, 30, 10), None),
    (":", rgb(204, 52, 12), None),
    ("^", rgb(240, 110, 24), rgb(110, 22, 8)),
    ("*", rgb(250, 150, 36), rgb(176, 44, 10)),
    ("%", rgb(255, 200, 70), rgb(226, 96, 16)),
    ("#", rgb(255, 236, 150), rgb(246, 160, 34)),
    ("@", rgb(255, 255, 235), rgb(255, 218, 110)),
)
EMBER_BG = (rgb(70, 16, 6), rgb(130, 34, 8), rgb(196, 70, 14))
EMBER_FG = (rgb(170, 50, 12), rgb(240, 120, 30), rgb(255, 200, 80))
EMBER_CH = (".", ":", "*")
SPARK = (rgb(255, 240, 170), rgb(255, 180, 60), rgb(230, 90, 20), rgb(140, 36, 10))
SPARK_CH = ("*", "'", ".", ".")
SMOKE = (rgb(150, 142, 134), rgb(104, 104, 112), rgb(62, 66, 84))
FLY_BRIGHT = rgb(216, 255, 110)
FLY_DIM = rgb(116, 158, 58)
MALLOW = (rgb(244, 240, 232), rgb(232, 190, 110), rgb(150, 96, 48), rgb(60, 40, 30))
MALLOW_CH = ("O", "O", "o", "*")


class Campfire(Scene):
    name = "campfire"
    keys = "up/dn fire  click log/fireflies  rclick star  m mallow"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.clock = 0.0
        self.target = START_LEVEL
        self.level = START_LEVEL
        self.boost = 0.0
        self.flick = 0.5
        self.glow = 0.5
        self.wind = 0.0
        self.fireTime = 0.0
        self.flameTop = 0
        self.sparkDebt = 0.0
        self.smokeDebt = 0.0
        self.nextMeteor = rng.uniform(4.0, 10.0)
        self.blinkIn = rng.uniform(2.0, 6.0)
        self.blinkLeft = 0.0
        self.mallow = True
        self.toast = 0.0
        self.tintCache = {}
        self.sparks = []
        self.smoke = []
        self.fireflies = []
        self.meteors = []
        self.logs = []

    # ------------------------------------------------------------ static layers

    def resize(self, cols, rows):
        self.cols, self.rows = cols, rows
        rng = self.rng
        horizon = max(0, min(rows - 1, int(rows * 0.68)))
        nearRows = rows - horizon
        fireX = cols // 2
        fireY = min(rows - 1, horizon + max(1, nearRows // 2))
        fireW = max(1, min(MAX_FIRE_WIDTH, cols // 7))
        if fireW % 2 == 0:
            fireW += 1
        fireH = max(1, min(int(rows * 0.42), fireY))
        half = fireW // 2
        self.horizon, self.fireX, self.fireY = horizon, fireX, fireY
        self.fireW, self.fireH, self.half = fireW, fireH, half
        self.unit = max(0.35, rows / 30.0)
        self.heat = [[0.0] * fireW for _ in range(fireH)]
        self.flameTop = 0
        self.sparks = []
        self.smoke = []
        self.meteors = []
        self.logs = []

        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[STAR_MID] * cols for _ in range(rows)]
        bgs = []
        mask = []
        lit = []
        farGround = horizon + max(1, nearRows // 3)
        for y in range(rows):
            if y < horizon:
                band = y * SKY_BANDS // max(1, horizon)
                colour = mix(SKY_TOP, SKY_LOW, band / (SKY_BANDS - 1))
                mask.append(bytearray([1]) * cols)
                lit.append(bytearray(cols))
            else:
                colour = GROUND_FAR if y < farGround else GROUND
                mask.append(bytearray(cols))
                lit.append(bytearray([4]) * cols)
            bgs.append([colour] * cols)

        def put(x, y, ch, fg, bg, scale):
            if 0 <= x < cols and 0 <= y < rows:
                if ch is not None:
                    chars[y][x] = ch
                    fgs[y][x] = fg
                if bg is not None:
                    bgs[y][x] = bg
                    mask[y][x] = 0
                    lit[y][x] = scale

        # moon with a faint halo
        if rows >= 12 and cols >= 30:
            mx = cols * 0.7
            my = max(2.0, horizon * 0.28)
            ry = max(1.3, rows / 14.0)
            rx = ry * 2.0
            for y in range(max(0, int(my - ry * 2) - 1), min(horizon, int(my + ry * 2) + 2)):
                for x in range(max(0, int(mx - rx * 2) - 1), min(cols, int(mx + rx * 2) + 2)):
                    e = ((x + 0.5 - mx) / rx) ** 2 + ((y + 0.5 - my) / ry) ** 2
                    if e <= 1.0:
                        bgs[y][x] = MOON
                        mask[y][x] = 3
                    elif e <= 2.6:
                        bgs[y][x] = mix(bgs[y][x], MOON, 0.07)
                        mask[y][x] = 2
            for dx, dy, ch in ((-1.5, 0.0, "o"), (1.5, -0.8, "."), (0.8, 0.9, ".")):
                x, y = int(mx + dx), int(my + dy)
                if 0 <= x < cols and 0 <= y < horizon and mask[y][x] == 3:
                    chars[y][x] = ch
                    fgs[y][x] = MOON_MARK

        # distant treeline
        farH = max(1, rows // 9)
        if horizon >= 2 and cols >= 2:
            far = [1] * cols
            peaks = set()
            x = rng.randrange(0, 4)
            while x < cols:
                h = rng.randint(1, farH)
                for dx in range(-2 * h, 2 * h + 1):
                    if 0 <= x + dx < cols:
                        far[x + dx] = max(far[x + dx], h + 1 - (abs(dx) + 1) // 2)
                peaks.add(x)
                x += rng.randint(2, 6)
            for x in range(cols):
                for k in range(far[x]):
                    top = k == far[x] - 1 and x in peaks
                    put(x, horizon - 1 - k, "^" if top else " ", FAR_FG, FAR_TREE, 1)

        # ground texture and the bare patch around the fire
        patchX = fireW * 0.9 + 3.0
        for y in range(horizon, rows):
            for x in range(cols):
                e = ((x - fireX) / patchX) ** 2 + ((y - fireY) / 2.2) ** 2
                if e < 1.0:
                    bgs[y][x] = DIRT
                    if rng.random() < 0.05:
                        chars[y][x] = "."
                        fgs[y][x] = DIRT_FG
                elif rng.random() < 0.1:
                    chars[y][x] = rng.choice(",.'\"`v")
                    fgs[y][x] = GRASS

        # pines on both sides and the tent, nearest drawn last
        items = []
        perSide = max(1, min(4, cols // 45))
        zone = cols * 0.21
        for side in (0, 1):
            for i in range(perSide):
                off = int(zone * (i + rng.uniform(0.1, 0.6)) / perSide)
                tx = off if side == 0 else cols - 1 - off
                height = max(2, int(rows * (0.9 - 0.32 * i / perSide + rng.uniform(-0.08, 0.05))))
                baseY = horizon + rng.randint(0, max(0, nearRows // 3))
                items.append((baseY, len(items), "pine", tx, height, side))
        tentH = max(3, min(7, rows // 5))
        tentL = tentH + 3
        tentX = fireX - half - 5 - tentH
        tentBase = min(rows - 1, horizon + 1 + nearRows // 6)
        if cols >= 56 and rows >= 14 and tentX - tentH - tentL >= 2:
            items.append((tentBase, len(items), "tent", tentX, tentH, 0))
        items.sort()
        owlTree = None
        for baseY, _, kind, x, height, side in items:
            if kind == "tent":
                self.add_tent(put, x, baseY, height, tentL)
                continue
            topY, widths = self.add_pine(put, x, baseY, height)
            if side == 1 and (owlTree is None or height > owlTree[0]):
                owlTree = (height, x, topY, widths)

        self.owl = None
        if owlTree is not None and cols >= 40:
            _, tx, topY, widths = owlTree
            for r in range(int(len(widths) * 0.35), len(widths) - 1):
                y = topY + r
                if widths[r] >= 4 and widths[r - 1] >= 2 and 1 <= y < horizon - farH - 1 and 3 <= tx < cols - 3:
                    self.owl = (tx, y)
                    break
        if self.owl is not None:
            ox, oy = self.owl
            for dx, ch in ((-1, ","), (0, "_"), (1, ",")):
                put(ox + dx, oy - 1, ch, OWL, None, 0)
            for dx, ch in ((-2, "("), (0, ","), (2, ")")):
                put(ox + dx, oy, ch, OWL, None, 0)
            for dx, ch in ((-1, '"'), (1, '"')):
                put(ox + dx, oy + 1, ch, OWL, None, 0)

        # logs, stones and the things around the fire
        for x in range(fireX - half - 1, fireX + half + 2):
            edge = x - (fireX - half - 1)
            last = fireW + 1 - edge
            if edge == 0:
                ch = "("
            elif last == 0:
                ch = ")"
            elif edge == 1 or last == 1:
                ch = "@"
            else:
                ch = "="
            put(x, fireY, ch, BARK_FG, BARK, 4)
        if half >= 2:
            put(fireX - half // 2 - 1, fireY - 1, "/", BARK_FG, None, 0)
            put(fireX + half // 2 + 1, fireY - 1, "\\", BARK_FG, None, 0)
            put(fireX - half - 2, fireY, "O", STONE, None, 0)
            put(fireX + half + 2, fireY, "O", STONE, None, 0)
            stones = (fireW + 4) // 3
            first = fireX - (stones * 3) // 2
            for k in range(stones * 3):
                put(first + k, fireY + 1, "(_)"[k % 3], STONE, None, 0)

        self.stick = None
        if half >= 2 and fireY >= 3:
            tipX, tipY = fireX + half, fireY - 2
            self.stick = (tipX, tipY)
            for k in range(3):
                put(tipX + 1 + k, tipY + 1 + k, "\\", STICK, None, 0)

        self.kettle = None
        if cols >= 60 and fireY >= 3:
            kx = fireX + half + 7
            for dx, ch in ((1, "_"), (2, "n"), (3, "_")):
                put(kx + dx, fireY - 1, ch, STEEL_FG, None, 0)
            for dx, ch in enumerate("[___]"):
                put(kx + dx, fireY, ch, STEEL_FG, STEEL, 4)
            put(kx + 5, fireY, ">", STEEL_FG, None, 0)
            self.kettle = (kx + 5, fireY - 1)
        if cols >= 80 and fireY + 1 < rows:
            sx = fireX + half + 15
            for dx, ch in enumerate("(@)======)"):
                put(sx + dx, fireY + 1, ch, BARK_FG, BARK, 4)

        # stars, only where the sky is still open
        self.stars = []
        if horizon > 0:
            for _ in range(cols * horizon // 45):
                x, y = rng.randrange(cols), rng.randrange(horizon)
                if mask[y][x] != 1 or chars[y][x] != " ":
                    continue
                roll = rng.random()
                if roll < 0.7:
                    ch, fg = ".", STAR_DIM if rng.random() < 0.6 else STAR_MID
                elif roll < 0.92:
                    ch, fg = "+", STAR_MID if rng.random() < 0.7 else STAR_WARM
                else:
                    ch, fg = "*", STAR_BRIGHT
                chars[y][x] = ch
                fgs[y][x] = fg
                self.stars.append((x, y, ch, rng.uniform(0.6, 2.4), rng.uniform(0, TAU)))

        self.clouds = []
        if horizon >= 6 and cols >= 30:
            for _ in range(3):
                width = max(6, int(rng.randint(12, 26) * min(2.0, cols / 100.0)))
                inset = rng.randint(1, max(1, width // 4))
                spans = [(0, inset, max(2, width - 2 * inset - rng.randint(0, 3))), (1, 0, width)]
                if rng.random() < 0.6:
                    spans.append((2, rng.randint(1, 4), max(2, width - rng.randint(5, 9))))
                self.clouds.append(
                    [rng.uniform(-width, cols), rng.randint(0, int(horizon * 0.5)), rng.uniform(0.4, 1.2), width, spans]
                )

        self.flyTop = max(0, horizon - farH - 3)
        count = max(1, min(14, cols * rows // 450))
        self.fireflies = [self.new_firefly(None, None, None) for _ in range(count)]

        self.baseCh, self.baseFg, self.baseBg = chars, fgs, bgs
        self.mask = mask
        self.lit = lit
        self.litTop = max(0, fireY - int(rows * 0.5) - 1)
        self.dist = []
        for y in range(self.litTop, rows):
            dy = (y - fireY) * (1.3 if y > fireY else 1.0)
            self.dist.append([math.hypot((x - fireX) * 0.5, dy) for x in range(cols)])
        self.layers = {}

    def add_pine(self, put, tx, baseY, height):
        """Draw one pine silhouette. Returns (top row, half-width of each foliage row)."""
        rng = self.rng
        trunkH = max(1, height // 6)
        foliageH = max(1, height - trunkH)
        halfMax = max(1.0, height * 0.36)
        tierLen = foliageH / max(1, foliageH // 4)
        topY = baseY - height + 1
        widths = []
        for r in range(foliageH):
            v = (r + 1) / foliageH
            u = (r % tierLen) / tierLen
            hw = int(halfMax * (0.62 * v + 0.38 * u * (0.35 + 0.65 * v)))
            widths.append(hw)
            for x in range(tx - hw, tx + hw + 1):
                if hw == 0:
                    ch = "^"
                elif x == tx - hw:
                    ch = "/"
                elif x == tx + hw:
                    ch = "\\"
                elif rng.random() < 0.07:
                    ch = rng.choice("^/\\'")
                else:
                    ch = " "
                put(x, topY + r, ch, PINE_FG, PINE, 1)
        trunkHalf = int(halfMax) // 5
        for y in range(topY + foliageH, baseY + 1):
            for x in range(tx - trunkHalf, tx + trunkHalf + 1):
                put(x, y, "|" if rng.random() < 0.4 else " ", TRUNK_FG, TRUNK, 3)
        return topY, widths

    def add_tent(self, put, ax, baseY, height, length):
        """Draw a ridge tent whose front triangle has its apex at column ax."""
        ridge = baseY - height
        for x in range(ax - length, ax):
            put(x, ridge, "_", TENT_EDGE, None, 0)
        doorFrom = height // 2
        for k in range(1, height + 1):
            y = ridge + k
            fill = "_" if k == height else " "
            put(ax - k - length, y, "/", TENT_EDGE, None, 0)
            for x in range(ax - k - length + 1, ax - k):
                put(x, y, fill, TENT_EDGE, TENT_SIDE, 4)
            put(ax - k, y, "/", TENT_EDGE, TENT_FRONT, 4)
            for x in range(ax - k + 1, ax + k - 1):
                put(x, y, fill, TENT_EDGE, TENT_FRONT, 4)
            put(ax + k - 1, y, "\\", TENT_EDGE, TENT_FRONT, 4)
            w = k - doorFrom
            if w > 0:
                for x in range(ax - w, ax + w):
                    put(x, y, " ", TENT_EDGE, TENT_DOOR, 4)
                put(ax - w, y, "/", TENT_EDGE, TENT_DOOR, 4)
                put(ax + w - 1, y, "\\", TENT_EDGE, TENT_DOOR, 4)

    def tint(self, colour, amount):
        key = (colour, amount)
        out = self.tintCache.get(key)
        if out is None:
            out = self.tintCache[key] = mix(shade(colour, 1.0 + 0.25 * amount), GLOW, 0.085 * amount)
        return out

    def layer(self, level):
        """Foreground and background rows of the fire-lit region for one glow level."""
        made = self.layers.get(level)
        if made is not None:
            return made
        k = level / (GLOW_LEVELS - 1)
        strength = 0.2 + 0.8 * k
        radius = max(1.5, self.rows * (0.12 + 0.38 * k))
        scaleUp = strength * GLOW_BANDS
        top = self.litTop
        tint = self.tint
        fgRows = []
        bgRows = []
        for i, distRow in enumerate(self.dist):
            y = top + i
            fgRow = self.baseFg[y][:]
            bgRow = self.baseBg[y][:]
            litRow = self.lit[y]
            chRow = self.baseCh[y]
            for x, d in enumerate(distRow):
                if d >= radius or not litRow[x]:
                    continue
                band = int(scaleUp * (1.0 - d / radius))
                amount = (min(band, GLOW_BANDS - 1) * litRow[x] + 2) // 4
                if amount:
                    bgRow[x] = tint(bgRow[x], amount)
                    if chRow[x] != " ":
                        fgRow[x] = tint(fgRow[x], amount)
            fgRows.append(fgRow)
            bgRows.append(bgRow)
        made = self.layers[level] = (fgRows, bgRows)
        return made

    # ------------------------------------------------------------------ actors

    def new_firefly(self, x, y, life):
        """Make a firefly at a point, or somewhere in the dark when x is None."""
        rng = self.rng
        if x is None:
            x = rng.uniform(0, self.cols)
            y = rng.uniform(self.flyTop, self.rows)
        return [x, y, rng.uniform(-2.0, 2.0), rng.uniform(-0.6, 0.6), rng.random(), rng.uniform(2.0, 4.5), life]

    def release_fireflies(self, x=None, y=None):
        """Release a handful of short-lived fireflies at a point, or at a random dark spot."""
        rng = self.rng
        if x is None:
            x = rng.uniform(0.1, 0.9) * self.cols
            y = rng.uniform(self.flyTop, self.rows)
        for _ in range(RELEASED):
            if len(self.fireflies) >= MAX_FIREFLIES:
                break
            fly = self.new_firefly(x + rng.uniform(-1.5, 1.5), y + rng.uniform(-0.8, 0.8), rng.uniform(25.0, 45.0))
            fly[2] = rng.uniform(-5.0, 5.0)
            fly[3] = rng.uniform(-2.0, 1.0)
            self.fireflies.append(fly)

    def burst(self, count):
        """Throw a shower of sparks out of the fire."""
        rng = self.rng
        unit = self.unit
        for _ in range(count):
            if len(self.sparks) >= MAX_SPARKS:
                break
            self.sparks.append(
                [
                    self.fireX + rng.uniform(-0.6, 0.6) * (self.half + 0.5),
                    self.fireY - rng.uniform(0.5, 2.0),
                    rng.uniform(-7.0, 7.0),
                    -rng.uniform(4.0, 11.0) * unit,
                    0.0,
                    rng.uniform(0.7, 2.2),
                ]
            )

    def poke(self):
        self.burst(26)
        self.boost = min(MAX_BOOST, self.boost + 0.05)

    def throw_log(self, x, y):
        if len(self.logs) < 6:
            self.logs.append([x, y, 0.0])

    def shoot(self, x=None, y=None):
        """Send a shooting star that ends at a point, or across a random part of the sky."""
        rng = self.rng
        if len(self.meteors) >= 6:
            return
        if x is None:
            x = rng.uniform(0.1, 0.9) * self.cols
            y = rng.uniform(0.1, 0.6) * self.horizon
        life = rng.uniform(0.6, 0.9)
        speed = max(12.0, self.cols * rng.uniform(0.45, 0.65))
        vx = speed if x > self.cols / 2 else -speed
        if rng.random() < 0.25:
            vx = -vx
        vy = rng.uniform(8.0, 14.0) * self.unit
        self.meteors.append([x - vx * life, y - vy * life, vx, vy, 0.0, life])

    def burn(self):
        """One tick of the heat simulation: seed the bottom row, then let heat rise and cool."""
        random = self.rng.random
        heat = self.heat
        w, h = self.fireW, self.fireH
        level = self.level
        centre = (w - 1) / 2.0
        outer = w / 2.0 + 0.5
        spread = w / 2.0 * (0.3 + 0.7 * min(1.0, level)) + 0.5
        strength = min(1.0, 0.3 + level * 0.75) if level > 0.05 else 0.0
        bottom = heat[0]
        for i in range(w):
            off = abs(i - centre)
            p = 1.0 - (off / spread) ** 2
            seed = p * strength * (0.7 + 0.3 * random()) if p > 0 else 0.0
            ember = 0.27 * (1.0 - (off / outer) ** 2) * (0.55 + 0.45 * random())
            bottom[i] = seed if seed > ember else ember
        cool = 1.0 / (0.9 * h * (0.32 + 0.6 * level / MAX_LEVEL) + 0.4)
        cooling = [cool * (1.0 + 2.2 * ((i - centre) / outer) ** 2) for i in range(w)]
        last = w - 1
        top = 0
        for j in range(h - 1, 0, -1):
            below = heat[j - 1]
            row = heat[j]
            for i in range(w):
                k = i + int(random() * 3) - 1
                if k < 0:
                    k = 0
                elif k > last:
                    k = last
                v = below[k] * 0.55 + below[i] * 0.45 - cooling[i] * (0.3 + random())
                if v < 0.25:
                    v -= 0.04
                if v > 0:
                    row[i] = v
                    if v > 0.3 and j > top:
                        top = j
                else:
                    row[i] = 0.0
        self.flameTop = top
        self.flick += (random() - self.flick) * 0.4

    def step(self, dt):
        rng = self.rng
        self.clock += dt
        clock = self.clock
        cols, rows = self.cols, self.rows
        unit = self.unit
        fireX, fireY = self.fireX, self.fireY

        self.boost *= 0.5 ** (dt / BOOST_HALF_LIFE)
        want = min(MAX_LEVEL, self.target + self.boost)
        self.level += (want - self.level) * min(1.0, dt * 1.2)
        level = self.level
        self.wind = 0.6 * math.sin(clock * 0.13) + 0.3 * math.sin(clock * 0.31 + 1.0)
        wind = self.wind

        self.fireTime += dt
        ticks = 0
        while self.fireTime >= 1.0 / FIRE_HZ and ticks < 3:
            self.fireTime -= 1.0 / FIRE_HZ
            ticks += 1
            self.burn()
        if ticks == 3:
            self.fireTime = 0.0
        aim = min(1.0, level / MAX_LEVEL) ** 0.6 * (0.8 + 0.2 * self.flick)
        self.glow += (aim - self.glow) * min(1.0, dt * 6.0)

        # thrown logs land in the fire
        for log in self.logs:
            log[2] += dt
        landed = [log for log in self.logs if log[2] >= LOG_FLIGHT]
        if landed:
            self.logs = [log for log in self.logs if log[2] < LOG_FLIGHT]
            for _ in landed:
                self.boost = min(MAX_BOOST, self.boost + 0.35)
                self.burst(30)

        # sparks
        self.sparkDebt += dt * (0.3 + 5.0 * level)
        while self.sparkDebt >= 1.0:
            self.sparkDebt -= 1.0
            if len(self.sparks) < MAX_SPARKS and level > 0.03:
                self.sparks.append(
                    [
                        fireX + rng.uniform(-0.5, 0.5) * (self.half + 0.5),
                        fireY - 1 - rng.uniform(0.0, self.flameTop * 0.6),
                        rng.uniform(-3.0, 3.0),
                        -rng.uniform(3.0, 8.0) * unit,
                        0.0,
                        rng.uniform(0.8, 2.4),
                    ]
                )
        for spark in self.sparks:
            spark[4] += dt
            spark[0] += (spark[2] + wind * 3.0) * dt
            spark[1] += spark[3] * dt
            spark[3] += 2.2 * unit * dt
            spark[2] *= 1.0 - min(1.0, dt * 0.8)
        self.sparks = [s for s in self.sparks if s[4] < s[5]]

        # smoke
        self.smokeDebt += dt * (1.5 + 5.0 * level)
        while self.smokeDebt >= 1.0:
            self.smokeDebt -= 1.0
            if len(self.smoke) < MAX_SMOKE:
                self.smoke.append(
                    [
                        fireX + rng.uniform(-0.3, 0.3) * (self.half + 0.5),
                        fireY - 1.5 - self.flameTop * rng.uniform(0.6, 1.0),
                        0.0,
                        rng.uniform(3.5, 7.0),
                        rng.uniform(0, TAU),
                        rng.uniform(0.6, 1.8),
                        0.0,
                    ]
                )
        for puff in self.smoke:
            puff[2] += dt
            age = puff[2]
            puff[6] = math.cos(age * 1.5 + puff[4]) * puff[5] + wind * (0.6 + age * 0.5)
            puff[0] += puff[6] * dt
            puff[1] -= (2.6 - 1.4 * age / puff[3]) * unit * dt
        self.smoke = [p for p in self.smoke if p[2] < p[3] and p[1] > -1.0]

        # fireflies wander, and keep out of the firelight
        keepOut = rows * 0.22
        top = self.flyTop
        for fly in self.fireflies:
            fly[2] = max(-4.0, min(4.0, fly[2] * (1.0 - dt * 0.6) + rng.uniform(-6.0, 6.0) * dt))
            fly[3] = max(-1.4, min(1.4, fly[3] * (1.0 - dt * 0.6) + rng.uniform(-2.5, 2.5) * dt))
            dx = (fly[0] - fireX) * 0.5
            dy = fly[1] - fireY
            if abs(dx) < keepOut and abs(dy) < keepOut:
                fly[2] += (3.0 if dx >= 0 else -3.0) * dt
            if fly[0] < 1.0:
                fly[2] += 4.0 * dt
            elif fly[0] > cols - 2.0:
                fly[2] -= 4.0 * dt
            if fly[1] < top:
                fly[3] += 2.0 * dt
            elif fly[1] > rows - 1.5:
                fly[3] -= 2.0 * dt
            fly[0] += fly[2] * dt
            fly[1] += fly[3] * dt
            if fly[6] is not None:
                fly[6] -= dt
        self.fireflies = [f for f in self.fireflies if f[6] is None or f[6] > 0]

        # sky
        for cloud in self.clouds:
            cloud[0] += cloud[2] * dt
            if cloud[0] > cols + 2:
                cloud[0] = -cloud[3] - rng.uniform(2.0, 30.0)
                cloud[1] = rng.randint(0, int(self.horizon * 0.5))
        self.nextMeteor -= dt
        if self.nextMeteor <= 0:
            self.nextMeteor = rng.uniform(7.0, 20.0)
            self.shoot()
        for meteor in self.meteors:
            meteor[4] += dt
            meteor[0] += meteor[2] * dt
            meteor[1] += meteor[3] * dt
        self.meteors = [m for m in self.meteors if m[4] < m[5]]

        # the owl blinks, the marshmallow toasts
        if self.blinkLeft > 0:
            self.blinkLeft -= dt
        else:
            self.blinkIn -= dt
            if self.blinkIn <= 0:
                self.blinkIn = rng.uniform(2.5, 8.0)
                self.blinkLeft = 0.25 if rng.random() < 0.8 else 1.6
        if self.mallow:
            self.toast += dt * level * 0.035
            if self.toast >= 1.25:
                self.toast = 0.0

    # ----------------------------------------------------------------- drawing

    def draw_fire(self, chars, fgs, bgs):
        """Draw the embers along the logs, then the flames above them."""
        cols, rows = self.cols, self.rows
        clock = self.clock
        fireX, fireY = self.fireX, self.fireY
        sin = math.sin
        half = self.half
        for i in range(-max(0, half - 2), max(0, half - 2) + 1):
            x = fireX + i
            if 0 <= x < cols and 0 <= fireY < rows:
                v = sin(clock * 1.7 + i * 2.3) + sin(clock * 0.9 + i * 1.1)
                k = 2 if v > 0.9 else (1 if v > -0.5 else 0)
                chars[fireY][x] = EMBER_CH[k]
                fgs[fireY][x] = EMBER_FG[k]
                bgs[fireY][x] = EMBER_BG[k]
        x0 = fireX - half
        for j, heatRow in enumerate(self.heat):
            y = fireY - 1 - j
            if not 0 <= y < rows:
                continue
            chRow = chars[y]
            fgRow = fgs[y]
            bgRow = bgs[y]
            for i, v in enumerate(heatRow):
                if v < 0.125:
                    continue
                x = x0 + i
                if 0 <= x < cols:
                    ch, fg, bg = FLAME[min(7, int(v * 8))]
                    chRow[x] = ch
                    fgRow[x] = fg
                    if bg is not None:
                        bgRow[x] = bg

    def features(self):
        return [(self, "draw_fire")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        clock = self.clock
        fireX, fireY = self.fireX, self.fireY
        mask = self.mask
        top = self.litTop
        level = max(0, min(GLOW_LEVELS - 1, int(self.glow * (GLOW_LEVELS - 1) + 0.5)))
        fgLit, bgLit = self.layer(level)
        chars = [row[:] for row in self.baseCh]
        fgs = [row[:] for row in self.baseFg[:top]]
        fgs.extend(row[:] for row in fgLit)
        bgs = [row[:] for row in self.baseBg[:top]]
        bgs.extend(row[:] for row in bgLit)

        sin = math.sin
        for x, y, ch, speed, phase in self.stars:
            b = sin(clock * speed + phase)
            if b > 0.72:
                chars[y][x] = "*" if ch != "." else "+"
                fgs[y][x] = STAR_BRIGHT
            elif b < -0.8:
                chars[y][x] = "."
                fgs[y][x] = STAR_DIM

        for cx, cy, _, _, spans in self.clouds:
            left = math.floor(cx)
            for dy, off, length in spans:
                y = cy + dy
                if not 0 <= y < rows:
                    continue
                maskRow = mask[y]
                chRow = chars[y]
                bgRow = bgs[y]
                for x in range(max(0, left + off), min(cols, left + off + length)):
                    m = maskRow[x]
                    if m:
                        chRow[x] = " "
                        bgRow[x] = CLOUD[m]

        for mx, my, vx, vy, age, life in self.meteors:
            stepT = 1.0 / max(1.0, abs(vx))
            fade = 1 if age > life * 0.75 else 0
            for k in range(METEOR_TAIL - 1, -1, -1):
                x = math.floor(mx - vx * stepT * k)
                y = math.floor(my - vy * stepT * k)
                if 0 <= x < cols and 0 <= y < rows and mask[y][x] in (1, 2):
                    chars[y][x] = "*" if k == 0 else ("-" if k < 4 else ".")
                    fgs[y][x] = METEOR[min(3, (k + 1) // 2 + fade)]

        for x, y, age, life, _, _, drift in self.smoke:
            x, y = math.floor(x), math.floor(y)
            if 0 <= x < cols and 0 <= y < rows:
                f = age / life
                if f < 0.3:
                    ch = ")" if drift > 0.35 else ("(" if drift < -0.35 else "|")
                    fg = SMOKE[0]
                elif f < 0.65:
                    ch = "~"
                    fg = SMOKE[1]
                else:
                    ch = "'" if f < 0.85 else "."
                    fg = SMOKE[2]
                chars[y][x] = ch
                fgs[y][x] = fg

        self.draw_fire(chars, fgs, bgs)

        if self.kettle is not None and self.level > 0.2:
            x, y = self.kettle
            wisp = int(clock * 2.5) % 4
            if wisp < 3 and 0 <= x < cols and 0 <= y - (wisp > 1) < rows:
                chars[y - (wisp > 1)][x] = "'`,"[wisp]
                fgs[y - (wisp > 1)][x] = STEAM

        if self.mallow and self.stick is not None:
            x, y = self.stick
            if 0 <= x < cols and 0 <= y < rows:
                t = self.toast
                k = 0 if t < 0.35 else (1 if t < 0.7 else (2 if t < 1.0 else 3))
                chars[y][x] = MALLOW_CH[k]
                fgs[y][x] = MALLOW[k]

        for sx, sy, age in self.logs:
            t = age / LOG_FLIGHT
            x = math.floor(sx + (fireX - sx) * t)
            y = math.floor(sy + (fireY - 1 - sy) * t - 2.5 * self.unit * sin(math.pi * t))
            for dx in (0, 1):
                if 0 <= x + dx < cols and 0 <= y < rows:
                    chars[y][x + dx] = "="
                    fgs[y][x + dx] = STICK

        for x, y, _, _, age, life in self.sparks:
            x, y = math.floor(x), math.floor(y)
            if 0 <= x < cols and 0 <= y < rows:
                k = min(3, int(age / life * 4))
                chars[y][x] = SPARK_CH[k]
                fgs[y][x] = SPARK[k]

        for x, y, _, _, phase, period, life in self.fireflies:
            x, y = math.floor(x), math.floor(y)
            if 0 <= x < cols and 0 <= y < rows:
                p = (clock / period + phase) % 1.0
                if p < 0.4:
                    bright = 0.1 < p < 0.3 and (life is None or life > 2.0)
                    chars[y][x] = "*" if bright else "."
                    fgs[y][x] = FLY_BRIGHT if bright else FLY_DIM

        if self.owl is not None:
            x, y = self.owl
            eye = "-" if self.blinkLeft > 0 else "O"
            for dx in (-1, 1):
                if 0 <= x + dx < cols and 0 <= y < rows:
                    chars[y][x + dx] = eye
                    fgs[y][x + dx] = OWL_EYE
        return chars, fgs, bgs

    # ------------------------------------------------------------------- input

    def key(self, key):
        if key in ("up", "+", "="):
            self.target = min(MAX_LEVEL, self.target + LEVEL_STEP)
        elif key in ("down", "-", "_"):
            self.target = max(0.0, self.target - LEVEL_STEP)
        elif key == " ":
            self.poke()
        elif key == "f":
            self.release_fireflies()
        elif key == "s":
            self.shoot()
        elif key == "m":
            self.mallow = not self.mallow
            self.toast = 0.0

    def click(self, col, row, button):
        if button != 1:
            self.shoot(col + 0.5, row + 0.5)
            return
        dx = col - self.fireX
        dy = row - self.fireY
        if abs(dx) <= self.half + 1 and -1 <= dy <= 1:
            self.poke()
        elif abs(dx) <= self.half + 5 and -self.fireH <= dy <= 2:
            self.throw_log(col, row)
        else:
            self.release_fireflies(col + 0.5, row + 0.5)


SCENE = Campfire
