"""Rainy night: a side view of a city street in the rain.

Slanted rain falls in three depth layers over a skyline whose windows flicker,
street lamps light the drops that cross their cones, puddles ripple and mirror
the lit windows, and now and then lightning flashes the sky. A cat watches from
a rooftop, a car and an umbrella walker pass by.

Up and down change the rain from drizzle to downpour, left click (or space)
calls a lightning strike on that column (a struck building loses power for a
few seconds), right click switches a window light or lets a heavy drop fall
from that spot, w turns the wind, c sends a car down the street.
"""

import math

from engine import Scene, mix, rgb, shade

SKY_TOP = rgb(6, 8, 20)
SKY_LOW = rgb(27, 24, 46)
SKY_BANDS = 5
CLOUD = rgb(52, 56, 80)
FAR_TOWER = rgb(17, 19, 36)
FAR_DOT = rgb(120, 104, 64)
TOWERS = [rgb(9, 10, 18), rgb(13, 14, 24), rgb(11, 13, 27)]
ROOF_EDGE = rgb(64, 72, 100)

WARM = [rgb(214, 170, 84), rgb(206, 138, 66), rgb(188, 184, 150)]
TV_A = rgb(96, 140, 196)
TV_B = rgb(140, 176, 214)
WINDOW_FRAME = rgb(110, 80, 40)
LIT_CHANCES = (0.12, 0.25, 0.3, 0.4, 0.6)
WINDOW_PERIOD = 45.0
SIGNS = ("BAR", "CAFE", "HOTEL", "JAZZ", "24H")
NEON = [rgb(240, 80, 160), rgb(80, 210, 220)]

PAVEMENT = rgb(30, 32, 42)
PAVEMENT_LIT = rgb(62, 54, 40)
ROAD = rgb(15, 16, 23)
ROAD_NEAR = rgb(19, 20, 28)
LANE = rgb(112, 102, 58)
PUDDLE = rgb(24, 31, 50)
PUDDLE_WARM = rgb(58, 48, 40)
PUDDLE_LAMP = rgb(96, 76, 40)
PUDDLE_GLINT = rgb(84, 104, 140)
RIPPLE = rgb(160, 186, 220)
RIPPLE_DIM = rgb(92, 112, 150)
SPLASH = rgb(140, 160, 196)
HEAVY = rgb(200, 220, 250)

LAMP_POST = rgb(72, 74, 90)
LAMP_BULB = rgb(255, 232, 170)
GLOW_CORE = rgb(128, 98, 46)
GLOW = rgb(120, 92, 44)
LAMP_HEIGHT = 6

RAIN_COLOURS = (rgb(46, 56, 86), rgb(92, 108, 148), rgb(156, 174, 212))
LAMP_RAIN = rgb(232, 204, 140)
FLASH_RAIN = rgb(214, 222, 250)
FALL_SPEEDS = (7.0, 13.0, 22.0)
DENSITY = (0.014, 0.012, 0.006)
LEVELS = (0.2, 0.45, 0.8, 1.2, 1.7, 2.3)
WINDS = (0.7, 0.0, -0.7)
HEAVY_SPEED = 32.0

BOLT = rgb(245, 245, 255)
BOLT_DIM = rgb(150, 160, 215)
FLASH_TINT = rgb(150, 160, 205)
FLASH_MIX = (0.0, 0.22, 0.5)
FLASH_LENGTH = 0.6

CAT = rgb(112, 108, 124)
CAT_EYE = rgb(170, 210, 90)
BEACON_ON = rgb(230, 50, 50)
BEACON_OFF = rgb(104, 30, 34)

CAR_TOP = "  ,-[]-.__ "
CAR_BOTTOM = " :=O----O=)"
CAR_BODY = rgb(34, 40, 62)
CAR_LINE = rgb(124, 134, 164)
CAR_GLASS = rgb(200, 170, 100)
CAR_WHEEL = rgb(92, 92, 104)
HEADLIGHT = rgb(255, 240, 180)
TAILLIGHT = rgb(224, 52, 44)
BEAM_NEAR = rgb(70, 62, 40)
BEAM_FAR = rgb(40, 38, 32)
CAR_SPEED = 26.0
MIRROR = str.maketrans("()[]/\\", ")(][\\/")

UMBRELLA = rgb(180, 62, 62)
WALKER = rgb(140, 134, 130)
WALK_SPEED = 3.5


def mirror(text):
    return text[::-1].translate(MIRROR)


class RainyNight(Scene):
    name = "rainy night"
    keys = "up/down rain  click bolt  r-click drop  w wind  c car"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.intensity = 2
        self.windIndex = 0
        self.wind = WINDS[0]
        self.clock = 0.0
        self.bgLayers = []
        self.nextBolt = rng.uniform(8.0, 16.0)
        self.nextCar = rng.uniform(5.0, 10.0)
        self.nextWalker = 1.5
        self.clear_actors()

    def clear_actors(self):
        self.drops = [[], [], []]
        self.counts = [0, 0, 0]
        self.splashes = []
        self.ripples = []
        self.bursts = []
        self.heavy = []
        self.pending = []
        self.bolt = []
        self.flashKind = 0
        self.flashAge = 0.0
        self.catStartle = 0.0
        self.car = None
        self.walker = None
        self.signOff = None
        self.toggleDebt = 0.0
        self.tvTimer = 0.3

    def resize(self, cols, rows):
        if (cols, rows) == (self.cols, self.rows) and self.bgLayers:
            return
        self.cols, self.rows = cols, rows
        self.bgLayers = []
        self.clear_actors()
        if cols < 1 or rows < 1:
            return
        self.build()
        self.set_counts()
        for layer in range(3):
            self.drops[layer] = [self.new_drop(layer, True) for _ in range(self.counts[layer])]

    def tint(self, c, level):
        if level == 0:
            return c
        cache = self.tints[level]
        out = cache.get(c)
        if out is None:
            out = cache[c] = mix(c, FLASH_TINT, FLASH_MIX[level])
        return out

    def build(self):
        rng = self.rng
        cols, rows = self.cols, self.rows
        groundRows = max(1, min(12, rows // 5))
        groundTop = rows - groundRows
        self.groundTop = groundTop
        roadSplit = groundTop + 1 + (groundRows - 1) // 2
        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]

        bands = [mix(SKY_TOP, SKY_LOW, i / (SKY_BANDS - 1)) for i in range(SKY_BANDS)]
        cloudBands = [mix(c, CLOUD, 0.35) for c in bands]
        bg = []
        for y in range(rows):
            if y < groundTop:
                c = bands[y * SKY_BANDS // groundTop]
            elif y == groundTop:
                c = PAVEMENT
            else:
                c = ROAD if y < roadSplit else ROAD_NEAR
            bg.append([c] * cols)

        for _ in range(cols // 26 + 1):
            cx = rng.uniform(0, cols)
            cy = rng.uniform(0, groundTop * 0.3)
            rx = rng.uniform(5.0, 15.0)
            ry = rng.uniform(0.8, 2.2)
            for y in range(max(0, int(cy - ry)), min(groundTop, int(cy + ry) + 1)):
                half = rx * math.sqrt(max(0.0, 1.0 - ((y + 0.5 - cy) / ry) ** 2))
                c = cloudBands[y * SKY_BANDS // groundTop]
                for x in range(max(0, int(cx - half)), min(cols, int(cx + half) + 1)):
                    bg[y][x] = c

        x = -rng.randint(0, 3)
        while x < cols:
            w = rng.randint(4, 9)
            h = min(groundTop, int(groundTop * rng.uniform(0.3, 0.8)))
            for bx in range(max(0, x), min(cols, x + w)):
                for y in range(groundTop - h, groundTop):
                    bg[y][bx] = FAR_TOWER
                    if rng.random() < 0.035:
                        chars[y][bx] = "."
                        fgs[y][bx] = FAR_DOT
            x += w + rng.choice((0, 0, 1, 3))

        roof = [groundTop] * cols
        owner = [-1] * cols
        windows = []
        self.buildings = []
        lo = max(1, int(groundTop * 0.28))
        hi = max(lo, int(groundTop * 0.72))
        last = -1
        x = -rng.randint(0, 4)
        while x < cols:
            w = rng.randint(7, 15)
            h = min(rng.randint(lo, hi), groundTop - 1)
            if h > 0:
                last = rng.choice([i for i in range(len(TOWERS)) if i != last])
                colour = TOWERS[last]
                top = groundTop - h
                index = len(self.buildings)
                tops = [top] * w
                if w >= 8 and top >= 3 and rng.random() < 0.5:
                    boxWidth = rng.randint(2, w // 2)
                    boxAt = rng.randint(1, w - boxWidth - 1)
                    boxHeight = rng.randint(1, 2)
                    for i in range(boxAt, boxAt + boxWidth):
                        tops[i] = top - boxHeight
                for i in range(w):
                    bx = x + i
                    if 0 <= bx < cols:
                        roof[bx] = tops[i]
                        owner[bx] = index
                        for y in range(tops[i], groundTop):
                            bg[y][bx] = colour
                            chars[y][bx] = " "
                count = w // 4
                left = x + (w - (4 * count - 2)) // 2
                chance = rng.choice(LIT_CHANCES)
                warm = rng.choice(WARM)
                for wy in range(top + 1, groundTop - 1, 2):
                    for i in range(count):
                        wx = left + 4 * i
                        if wx < 0 or wx + 1 >= cols:
                            continue
                        tv = rng.random() < 0.06
                        # x, y, colour, lit, building, tv, wanted at start
                        windows.append([wx, wy, TV_A if tv else warm, False, index, tv, rng.random() < chance])
                self.buildings.append((x, x + w - 1, top, colour))
            x += w + rng.choice((0, 0, 0, 1, 2))

        for bx in range(cols):
            if 0 < roof[bx] < groundTop:
                chars[roof[bx] - 1][bx] = "_"
                fgs[roof[bx] - 1][bx] = ROOF_EDGE

        self.lamps = []
        self.cone = [bytearray(cols) for _ in range(rows)]
        self.lampNear = bytearray(cols)
        height = min(LAMP_HEIGHT, groundTop - 1)
        if height >= 3 and cols >= 16:
            count = max(1, cols // 50)
            for i in range(count):
                lx = int((i + 0.5) * cols / count + rng.uniform(-4.0, 4.0))
                lx = max(2, min(cols - 3, lx))
                head = groundTop - height
                for y in range(head + 1, groundTop):
                    chars[y][lx] = "|"
                    fgs[y][lx] = LAMP_POST
                for dy in (-1, 0, 1):
                    reach = 3 if dy == 0 else 2
                    for gx in range(max(0, lx - reach), min(cols, lx + reach + 1)):
                        bg[head + dy][gx] = mix(bg[head + dy][gx], GLOW, 0.3)
                for dx, ch, fg in ((-1, "(", LAMP_POST), (0, "@", LAMP_BULB), (1, ")", LAMP_POST)):
                    bg[head][lx + dx] = GLOW_CORE
                    chars[head][lx + dx] = ch
                    fgs[head][lx + dx] = fg
                for dy in range(1, height + 1):
                    for gx in range(max(0, lx - 1 - dy), min(cols, lx + dy + 2)):
                        self.cone[head + dy][gx] = 1
                for gx in range(max(0, lx - 5), min(cols, lx + 6)):
                    bg[groundTop][gx] = PAVEMENT_LIT
                    if abs(gx - lx) <= 3:
                        self.lampNear[gx] = 1
                self.lamps.append((lx, head))

        self.puddles = []
        self.puddleAt = {}
        puddleRows = list(range(groundTop + 1, rows)) or [groundTop]
        for _ in range(cols * len(puddleRows) // 55 + 1):
            y = rng.choice(puddleRows)
            length = rng.randint(4, 9) + 2 * (y - groundTop)
            x0 = rng.randint(-2, cols - 1)
            x1 = min(cols - 1, x0 + length - 1)
            x0 = max(0, x0)
            if any((px, y) in self.puddleAt for px in range(x0 - 1, x1 + 2)):
                continue
            texture = [rng.choice("~-") if rng.random() < 0.14 else " " for _ in range(x0, x1 + 1)]
            self.puddles.append((y, x0, x1, texture))
            for px in range(x0, x1 + 1):
                self.puddleAt[(px, y)] = (x0, x1)

        self.laneRow = -1
        if groundRows >= 4:
            self.laneRow = roadSplit
            for lx in range(cols):
                if lx % 8 < 4:
                    chars[roadSplit][lx] = "-"
                    fgs[roadSplit][lx] = LANE

        order = list(range(len(self.buildings)))
        rng.shuffle(order)
        self.signs = []
        signRow = groundTop - 1
        for index in order:
            if len(self.signs) >= max(1, cols // 70):
                break
            x0, x1, top, colour = self.buildings[index]
            text = rng.choice(SIGNS)
            if top > signRow - 2 or x1 - x0 + 1 < len(text) + 4:
                continue
            sx = x0 + (x1 - x0 + 1 - len(text)) // 2
            if sx < 0 or sx + len(text) > cols:
                continue
            if any(sx - 1 <= lx <= sx + len(text) for lx, _ in self.lamps):
                continue
            self.signs.append((sx, signRow, text, rng.choice(NEON)))

        self.cat = None
        for index in order:
            x0, x1, top, colour = self.buildings[index]
            if top < 3:
                continue
            spots = [
                cx
                for cx in range(max(0, x0 + 1), min(cols, x1) - 7)
                if all(roof[cx + i] == top for i in range(7))
            ]
            if spots:
                cx = rng.choice(spots)
                self.cat = (cx, top)
                for i, ch in enumerate("/\\_/\\"):
                    chars[top - 2][cx + i] = ch
                    fgs[top - 2][cx + i] = CAT
                for i, ch in enumerate("(o.o)_"):
                    chars[top - 1][cx + i] = ch
                    fgs[top - 1][cx + i] = CAT
                break

        self.beacon = None
        if self.buildings:
            x0, x1, top, colour = min(self.buildings, key=lambda b: b[2])
            ax = (x0 + x1) // 2
            onCat = self.cat is not None and self.cat[0] - 1 <= ax <= self.cat[0] + 7
            if 0 <= ax < cols and 4 <= roof[ax] < groundTop and not onCat:
                for y in (roof[ax] - 1, roof[ax] - 2):
                    chars[y][ax] = "|"
                    fgs[y][ax] = LAMP_POST
                self.beacon = (ax, roof[ax] - 3)

        self.tints = [{}, {}, {}]
        self.bare = [bg] + [[[self.tint(c, level) for c in row] for row in bg] for level in (1, 2)]
        self.bgLayers = [[row[:] for row in layer] for layer in self.bare]
        self.charsBase = chars
        self.fgBase = fgs
        self.roof = roof
        self.owner = owner
        self.litCols = [0] * cols
        self.windows = [w for w in windows if chars[w[1]][w[0]] == " " and chars[w[1]][w[0] + 1] == " "]
        self.tvWindows = [w for w in self.windows if w[5]]
        for win in self.windows:
            if win[6]:
                self.set_window(win, True)

    def set_counts(self):
        area = self.cols * self.rows
        scale = LEVELS[self.intensity]
        self.counts = [math.ceil(area * density * scale) for density in DENSITY]

    def new_drop(self, layer, anywhere):
        rng = self.rng
        if anywhere:
            y = rng.uniform(0.0, self.groundTop)
        else:
            y = -rng.uniform(0.0, 3.0)
        land = rng.randint(self.groundTop, self.rows - 1)
        return [rng.uniform(0.0, self.cols), y, land, rng.random() < 0.6]

    def set_window(self, win, lit):
        if win[3] == lit:
            return
        win[3] = lit
        change = 1 if lit else -1
        self.litCols[win[0]] += change
        self.litCols[win[0] + 1] += change
        self.paint_window(win)

    def paint_window(self, win):
        x, y, colour, lit = win[0], win[1], win[2], win[3]
        for level in range(3):
            row = self.bgLayers[level][y]
            if lit:
                row[x] = row[x + 1] = self.tint(colour, level)
            else:
                row[x] = self.bare[level][y][x]
                row[x + 1] = self.bare[level][y][x + 1]
        self.charsBase[y][x] = "[" if lit else " "
        self.charsBase[y][x + 1] = "]" if lit else " "
        self.fgBase[y][x] = self.fgBase[y][x + 1] = WINDOW_FRAME

    def land(self, x, y):
        span = self.puddleAt.get((x, y))
        if span is not None:
            if len(self.ripples) < self.cols // 2 + 4:
                self.ripples.append([x, y, 0.0, span[0], span[1]])
        elif len(self.splashes) < self.cols * 2:
            self.splashes.append([x, y, 0.0])

    def strike(self, col=None):
        """Send a bolt down to the roof or ground at a column (random when none is given)."""
        if not self.bgLayers:
            return
        rng = self.rng
        cols, groundTop, roof = self.cols, self.groundTop, self.roof
        if col is None:
            col = rng.randrange(cols)
        col = max(0, min(cols - 1, col))
        surface = min(roof[col], groundTop)
        cells = []
        x = col
        for y in range(surface - 1, -1, -1):
            dx = rng.choice((-1, 0, 0, 1))
            if not 0 <= x + dx < cols or roof[x + dx] <= y - 1:
                dx = 0
            cells.append((x, y, "|" if dx == 0 else ("/" if dx > 0 else "\\"), True))
            if y > 1 and rng.random() < 0.14:
                side = rng.choice((-1, 1))
                bx = x
                for k in range(1, rng.randint(3, 6)):
                    bx += side
                    if not 0 <= bx < cols or y + k >= min(roof[bx], groundTop):
                        break
                    cells.append((bx, y + k, "\\" if side > 0 else "/", False))
            x += dx
        self.bolt = cells
        self.flashKind = 1
        self.flashAge = 0.0
        self.catStartle = 1.8
        self.bursts.append([col, surface, 0.0])
        index = self.owner[col]
        if index >= 0 and roof[col] < groundTop:
            for win in self.windows:
                if win[4] == index and win[3]:
                    self.set_window(win, False)
                    self.pending.append([self.clock + rng.uniform(2.5, 6.0), win])

    def drop_heavy(self, col, row):
        """Let one fat drop fall from a cell; it bursts where it lands."""
        if len(self.heavy) >= 20:
            return
        groundTop = self.groundTop
        if row >= groundTop:
            self.heavy.append([col, float(max(0, row - 8)), row])
        elif self.roof[col] > row and self.roof[col] < groundTop:
            self.heavy.append([col, float(row), self.roof[col]])
        elif self.roof[col] > row:
            self.heavy.append([col, float(row), groundTop + (self.rows - groundTop) // 2])
        else:
            self.heavy.append([col, float(row), groundTop])

    def call_car(self):
        if self.car is not None or self.cols < 24 or self.rows < 8:
            return
        direction = self.rng.choice((-1, 1))
        if self.laneRow >= 0:
            row = min(self.rows - 1, self.laneRow + 2) if direction > 0 else self.laneRow - 1
        else:
            row = min(self.rows - 1, self.groundTop + 1)
        self.car = [-12.0 if direction > 0 else self.cols + 1.0, direction, row]

    def flash_level(self):
        age = self.flashAge
        if self.flashKind == 1:
            if age < 0.1:
                return 2
            if age < 0.16:
                return 1
            if age < 0.26:
                return 2
            return 1 if age < 0.55 else 0
        if self.flashKind == 2:
            return 1 if age < 0.1 or 0.18 < age < 0.3 else 0
        return 0

    def step(self, dt):
        if not self.bgLayers:
            return
        self.clock += dt
        rng = self.rng
        cols, rows, groundTop = self.cols, self.rows, self.groundTop
        roof = self.roof

        target = WINDS[self.windIndex] + 0.1 * math.sin(self.clock * 0.37)
        self.wind += (target - self.wind) * min(1.0, dt * 1.5)

        boost = 1.0 + 0.08 * self.intensity
        splashes = self.splashes
        for layer in range(3):
            fall = FALL_SPEEDS[layer] * boost * dt
            drift = self.wind * fall
            want = self.counts[layer]
            kept = []
            for drop in self.drops[layer]:
                x = (drop[0] + drift) % cols
                y = drop[1] + fall
                drop[0] = x
                drop[1] = y
                if y < 0:
                    kept.append(drop)
                    continue
                ix = min(cols - 1, int(x))
                iy = int(y)
                done = False
                if layer == 0:
                    done = iy >= roof[ix]
                elif layer == 1:
                    top = roof[ix]
                    if iy >= groundTop:
                        done = True
                        if rng.random() < 0.5:
                            self.land(ix, groundTop)
                    elif drop[3] and iy >= top:
                        if iy - top <= 1:
                            done = True
                            if top > 0 and len(splashes) < cols * 2:
                                splashes.append([ix, top - 1, 0.0])
                        else:
                            drop[3] = False
                elif iy >= drop[2]:
                    done = True
                    self.land(ix, drop[2])
                if not done:
                    kept.append(drop)
                elif len(kept) < want:
                    kept.append(self.new_drop(layer, False))
            for _ in range(min(want - len(kept), max(1, want // 10))):
                drop = self.new_drop(layer, False)
                drop[1] = -rng.uniform(0.0, groundTop + 1.0)
                kept.append(drop)
            self.drops[layer] = kept

        for item in splashes:
            item[2] += dt
        self.splashes = [s for s in splashes if s[2] < 0.25]
        for item in self.ripples:
            item[2] += dt
        self.ripples = [r for r in self.ripples if r[2] < 0.8]
        for item in self.bursts:
            item[2] += dt
        self.bursts = [b for b in self.bursts if b[2] < 0.45]

        falling = []
        for drop in self.heavy:
            drop[1] += HEAVY_SPEED * dt
            if drop[1] < drop[2]:
                falling.append(drop)
                continue
            self.bursts.append([drop[0], drop[2], 0.0])
            span = self.puddleAt.get((drop[0], drop[2]))
            if span is not None:
                for delay in (0.0, -0.2, -0.4):
                    self.ripples.append([drop[0], drop[2], delay, span[0], span[1]])
        self.heavy = falling

        if self.windows:
            self.toggleDebt += len(self.windows) * dt / WINDOW_PERIOD
            while self.toggleDebt >= 1.0:
                self.toggleDebt -= 1.0
                win = rng.choice(self.windows)
                self.set_window(win, not win[3])
        if self.pending:
            due = [p for p in self.pending if p[0] <= self.clock]
            if due:
                self.pending = [p for p in self.pending if p[0] > self.clock]
                for _, win in due:
                    self.set_window(win, True)
        self.tvTimer -= dt
        if self.tvTimer <= 0:
            self.tvTimer = rng.uniform(0.12, 0.5)
            for win in self.tvWindows:
                if win[3]:
                    win[2] = rng.choice((TV_A, TV_B))
                    self.paint_window(win)

        if self.signOff is not None and self.clock >= self.signOff[2]:
            self.signOff = None
        if self.signs and self.signOff is None and rng.random() < dt * 0.25:
            index = rng.randrange(len(self.signs))
            letter = rng.randrange(len(self.signs[index][2]))
            self.signOff = (index, letter, self.clock + rng.uniform(0.1, 0.5))

        if self.flashKind:
            self.flashAge += dt
            if self.flashAge > FLASH_LENGTH:
                self.flashKind = 0
                self.bolt = []
        self.catStartle = max(0.0, self.catStartle - dt)
        self.nextBolt -= dt
        if self.nextBolt <= 0:
            self.nextBolt = rng.uniform(14.0, 30.0) / (0.6 + 0.2 * self.intensity)
            if rng.random() < 0.45:
                self.flashKind = 2
                self.flashAge = 0.0
            else:
                self.strike()

        if self.car is not None:
            car = self.car
            car[0] += car[1] * CAR_SPEED * dt
            for offset in (3, 8):
                wheel = (math.floor(car[0]) + offset, car[2])
                span = self.puddleAt.get(wheel)
                if span is not None and rng.random() < dt * 8.0 and len(self.ripples) < cols:
                    self.ripples.append([wheel[0], wheel[1], 0.0, span[0], span[1]])
            if car[0] > cols + 14 or car[0] < -26:
                self.car = None
                self.nextCar = rng.uniform(18.0, 40.0)
        else:
            self.nextCar -= dt
            if self.nextCar <= 0:
                self.nextCar = 5.0
                self.call_car()

        if self.walker is not None:
            walker = self.walker
            walker[0] += walker[1] * WALK_SPEED * dt
            if walker[0] > cols + 4 or walker[0] < -4:
                self.walker = None
                self.nextWalker = rng.uniform(12.0, 30.0)
        else:
            self.nextWalker -= dt
            if self.nextWalker <= 0:
                self.nextWalker = 5.0
                if groundTop >= 4 and cols >= 20:
                    direction = rng.choice((-1, 1))
                    self.walker = [-3.0 if direction > 0 else cols + 3.0, direction]

    def put(self, frame, x, y, ch, fg):
        if 0 <= x < self.cols and 0 <= y < self.rows:
            frame[0][y][x] = ch
            frame[1][y][x] = fg

    def draw_puddles(self, frame, level):
        chars, fgs, bgs = frame
        cols = self.cols
        litCols, lampNear = self.litCols, self.lampNear
        base = self.tint(PUDDLE, level)
        warm = self.tint(PUDDLE_WARM, level)
        lamp = self.tint(PUDDLE_LAMP, level)
        for y, x0, x1, texture in self.puddles:
            wobble = int(round(math.sin(self.clock * 1.3 + y * 1.7) * 1.4))
            rowBg = bgs[y]
            for x in range(x0, x1 + 1):
                k = x + wobble
                if lampNear[x]:
                    rowBg[x] = lamp
                elif 0 <= k < cols and litCols[k] > 0:
                    rowBg[x] = warm
                else:
                    rowBg[x] = base
            chars[y][x0 : x1 + 1] = texture
            fgs[y][x0 : x1 + 1] = [PUDDLE_GLINT] * (x1 - x0 + 1)
        for x, y, age, x0, x1 in self.ripples:
            if age < 0:
                continue
            reach = int(age * 7.0)
            fg = RIPPLE if age < 0.4 else RIPPLE_DIM
            if reach == 0:
                self.put(frame, x, y, "o", fg)
                continue
            if x - reach >= x0:
                self.put(frame, x - reach, y, "(", fg)
            if x + reach <= x1:
                self.put(frame, x + reach, y, ")", fg)

    def draw_rain(self, frame, level):
        chars, fgs, _ = frame
        cols, rows = self.cols, self.rows
        cone = self.cone
        wind = self.wind
        if wind > 0.25:
            slant, back, mist = "\\", -1, "'"
        elif wind < -0.25:
            slant, back, mist = "/", 1, ","
        else:
            slant, back, mist = "|", 0, "'"
        for layer in range(3):
            colour = FLASH_RAIN if level == 2 else RAIN_COLOURS[layer]
            glyph = mist if layer == 0 else slant
            for drop in self.drops[layer]:
                if drop[1] < 0:
                    continue
                y = int(drop[1])
                if y >= rows:
                    continue
                x = min(cols - 1, int(drop[0]))
                if chars[y][x] == " ":
                    chars[y][x] = glyph
                    fgs[y][x] = LAMP_RAIN if layer and cone[y][x] else colour
                if layer == 2 and y > 0:
                    tx = x + back
                    if 0 <= tx < cols and chars[y - 1][tx] == " ":
                        chars[y - 1][tx] = glyph
                        fgs[y - 1][tx] = LAMP_RAIN if cone[y - 1][tx] else colour
        for x, y, age in self.splashes:
            if age < 0.1:
                self.put(frame, x, y, ",", SPLASH)
            else:
                self.put(frame, x - 1, y, "'", SPLASH)
                self.put(frame, x + 1, y, "'", SPLASH)
        for x, y, age in self.bursts:
            if age < 0.15:
                for dx, ch in ((-1, "\\"), (0, "|"), (1, "/")):
                    self.put(frame, x + dx, y - 1, ch, RIPPLE)
            else:
                for dx, dy, ch in ((-2, 2, "'"), (0, 2, "'"), (2, 2, "'"), (-3, 1, "."), (3, 1, ".")):
                    self.put(frame, x + dx, y - dy, ch, RIPPLE)
        for x, y, _ in self.heavy:
            self.put(frame, x, int(y), "O", HEAVY)

    def draw_details(self, frame, level):
        clock = self.clock
        for index, (sx, sy, text, colour) in enumerate(self.signs):
            for i, ch in enumerate(text):
                off = self.signOff is not None and self.signOff[0] == index and self.signOff[1] == i
                self.put(frame, sx + i, sy, ch, shade(colour, 0.3) if off else colour)
        if self.beacon is not None:
            on = clock % 1.6 < 0.8
            self.put(frame, self.beacon[0], self.beacon[1], "*" if on else ".", BEACON_ON if on else BEACON_OFF)
        if self.cat is not None:
            cx, top = self.cat
            if self.catStartle > 0:
                eye = "O"
            else:
                eye = "-" if clock % 6.3 < 0.2 else "o"
            self.put(frame, cx + 1, top - 1, eye, CAT_EYE)
            self.put(frame, cx + 3, top - 1, eye, CAT_EYE)
            self.put(frame, cx + 6, top - 1, "/" if clock % 2.8 < 1.6 else "~", CAT)
        if self.flashKind == 1 and self.flashAge < 0.32:
            for x, y, ch, main in self.bolt:
                self.put(frame, x, y, ch, BOLT if main and level == 2 else BOLT_DIM)

    def draw_actors(self, frame, level):
        chars, fgs, bgs = frame
        cols, rows = self.cols, self.rows
        if self.walker is not None:
            x = math.floor(self.walker[0])
            y = self.groundTop
            for i, ch in enumerate(".-^-."):
                self.put(frame, x - 2 + i, y - 2, ch, UMBRELLA)
            self.put(frame, x, y - 1, "o", WALKER)
            if x % 2:
                self.put(frame, x, y, "|", WALKER)
            else:
                self.put(frame, x - 1, y, "/", WALKER)
                self.put(frame, x + 1, y, "\\", WALKER)
        if self.car is not None:
            x = math.floor(self.car[0])
            direction, row = self.car[1], self.car[2]
            top, bottom = CAR_TOP, CAR_BOTTOM
            if direction < 0:
                top, bottom = mirror(top), mirror(bottom)
            body = self.tint(CAR_BODY, level)
            for y, text in ((row - 1, top), (row, bottom)):
                if not 0 <= y < rows:
                    continue
                for i, ch in enumerate(text):
                    cx = x + i
                    if ch == " " or not 0 <= cx < cols:
                        continue
                    if ch in "()":
                        fg = HEADLIGHT
                    elif ch == ":":
                        fg = TAILLIGHT
                    elif ch in "[]":
                        fg = CAR_GLASS
                    elif ch == "O":
                        fg = CAR_WHEEL
                    else:
                        fg = CAR_LINE
                    chars[y][cx] = ch
                    fgs[y][cx] = fg
                    bgs[y][cx] = body
            if 0 <= row < rows:
                front = x + len(bottom) if direction > 0 else x - 1
                for i in range(12):
                    bx = front + i * direction
                    if 0 <= bx < cols:
                        bgs[row][bx] = BEAM_NEAR if i < 6 else BEAM_FAR

    def features(self):
        return [(self, "draw_actors"), (self, "draw_details"), (self, "draw_puddles")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        if not self.bgLayers:
            cols, rows = max(0, self.cols), max(0, self.rows)
            return (
                [[" "] * cols for _ in range(rows)],
                [[0] * cols for _ in range(rows)],
                [[SKY_TOP] * cols for _ in range(rows)],
            )
        level = self.flash_level()
        frame = (
            [row[:] for row in self.charsBase],
            [row[:] for row in self.fgBase],
            [row[:] for row in self.bgLayers[level]],
        )
        self.draw_puddles(frame, level)
        self.draw_details(frame, level)
        self.draw_rain(frame, level)
        self.draw_actors(frame, level)
        return frame

    def key(self, key):
        if key == "up":
            self.intensity = min(len(LEVELS) - 1, self.intensity + 1)
            self.set_counts()
        elif key == "down":
            self.intensity = max(0, self.intensity - 1)
            self.set_counts()
        elif key == "w":
            self.windIndex = (self.windIndex + 1) % len(WINDS)
        elif key == "c":
            self.call_car()
        elif key == " ":
            self.strike()

    def click(self, col, row, button):
        if not self.bgLayers or not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        if button == 1:
            self.strike(col)
            return
        if self.roof[col] <= row < self.groundTop:
            for win in self.windows:
                if abs(win[1] - row) <= 1 and win[0] - 1 <= col <= win[0] + 2:
                    self.set_window(win, not win[3])
                    return
        self.drop_heavy(col, row)


SCENE = RainyNight
