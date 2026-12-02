"""Koi pond: a top-down pond where koi swim under lily pads and leave ripples.

Left click or f drops food, right click or s makes a splash that scatters the
fish, + and - add or remove a koi.
"""

import math

from engine import Scene, mix, rgb, shade

TAU = math.tau
TAIL_POINTS = 3
GLINT_HZ = 3.0

WHITE = rgb(240, 236, 225)
RED = rgb(226, 72, 32)
ORANGE = rgb(242, 138, 36)
BLACK = rgb(34, 32, 38)
GOLD = rgb(238, 186, 66)
BLUE = rgb(104, 138, 172)

WATER_DEEP = rgb(5, 26, 42)
WATER_SHALLOW = rgb(16, 62, 80)
WATER_BANDS = 7
GLINT_BRIGHT = rgb(70, 132, 150)
GLINT_DIM = rgb(42, 98, 118)
RIPPLE = rgb(150, 205, 222)
FOOD = rgb(214, 170, 96)
SENSE_RANGE = 45.0
EAT_RANGE = 2.2
SPLASH_RANGE = 28.0
PELLET_LIFE = 40.0
MAX_KOI = 30

# name, base colour, patches (colour, threshold, noise index), orange flanks
VARIETIES = [
    ("kohaku", WHITE, [(RED, 0.25, 0)], False),
    ("sanke", WHITE, [(RED, 0.35, 0), (BLACK, 1.25, 1)], False),
    ("showa", BLACK, [(RED, 0.2, 0), (WHITE, 0.9, 1)], False),
    ("ogon", GOLD, [], False),
    ("orenji", ORANGE, [(WHITE, 1.3, 1)], False),
    ("utsuri", WHITE, [(BLACK, 0.3, 0)], False),
    ("asagi", BLUE, [], True),
]


def wrap_angle(a):
    return (a + math.pi) % TAU - math.pi


def body_profile(t):
    if t < 0.18:
        return 0.6 + 0.4 * (t / 0.18)
    if t < 0.45:
        return 1.0
    return 1.0 - 0.72 * (t - 0.45) / 0.55


class Koi:
    def __init__(self, rng, width, height):
        self.rng = rng
        self.radius = rng.uniform(1.7, 2.7)
        self.count = int(self.radius * 8)
        _, self.base, self.patches, self.flanks = rng.choice(VARIETIES)
        self.freqA = [rng.uniform(5.0, 11.0) for _ in range(2)]
        self.freqB = [rng.uniform(-4.0, 4.0) for _ in range(2)]
        self.phaseA = [rng.uniform(0, TAU) for _ in range(2)]
        self.phaseB = [rng.uniform(0, TAU) for _ in range(2)]
        self.fin = mix(self.base if self.base != BLACK else WHITE, WATER_SHALLOW, 0.3)
        self.theta = rng.uniform(0, TAU)
        self.cruise = rng.uniform(3.5, 6.5)
        self.speed = self.cruise
        self.targetSpeed = self.cruise
        self.turn = 0.0
        self.phase = rng.uniform(0, TAU)
        self.timer = rng.uniform(1.0, 5.0)
        self.fleeTime = 0.0
        x = rng.uniform(0.15, 0.85) * width
        y = rng.uniform(0.15, 0.85) * height
        cx, cy = math.cos(self.theta), math.sin(self.theta)
        self.points = [[x - i * cx, y - i * cy] for i in range(self.count + TAIL_POINTS)]

    def scare(self, x, y):
        head = self.points[0]
        self.theta = math.atan2(head[1] - y, head[0] - x) + self.rng.uniform(-0.5, 0.5)
        self.turn = 0.0
        self.targetSpeed = self.cruise * 3.2
        self.speed = max(self.speed, self.cruise * 2.4)
        self.timer = self.rng.uniform(0.7, 1.2)
        self.fleeTime = 2.0

    def update(self, dt, width, height, pellets):
        """Advance the fish. Returns (started a dart, pellet eaten or None)."""
        rng = self.rng
        head = self.points[0]
        darted = False
        eaten = None
        self.fleeTime = max(0.0, self.fleeTime - dt)

        target = None
        best = SENSE_RANGE * SENSE_RANGE
        if self.fleeTime <= 0:
            for pellet in pellets:
                d2 = (pellet[0] - head[0]) ** 2 + (pellet[1] - head[1]) ** 2
                if d2 < best:
                    best = d2
                    target = pellet

        self.timer -= dt
        if self.timer <= 0:
            if target is None and rng.random() < 0.18:
                self.targetSpeed = self.cruise * rng.uniform(2.2, 3.0)
                self.timer = rng.uniform(0.5, 1.0)
                self.turn += rng.uniform(-1.5, 1.5)
                darted = True
            else:
                self.targetSpeed = self.cruise * rng.uniform(0.45, 1.15)
                self.timer = rng.uniform(2.0, 6.0)

        goal = self.targetSpeed
        if target is not None:
            goal = self.cruise * (1.8 if best > 64.0 else 0.8)
            want = math.atan2(target[1] - head[1], target[0] - head[0])
            diff = wrap_angle(want - self.theta)
            self.theta += max(-1.0, min(1.0, diff)) * 3.2 * dt
            self.turn *= 0.9
            if best < EAT_RANGE * EAT_RANGE:
                eaten = target
        self.speed += (goal - self.speed) * min(1.0, 2.0 * dt)

        self.turn += -self.turn * dt + rng.gauss(0, 1) * 0.9 * math.sqrt(dt)
        self.theta += self.turn * dt

        marginX = min(12.0, width * 0.2)
        marginY = min(8.0, height * 0.2)
        push = max(
            (marginX - head[0]) / marginX,
            (head[0] - (width - marginX)) / marginX,
            (marginY - head[1]) / marginY,
            (head[1] - (height - marginY)) / marginY,
            0.0,
        )
        if push > 0:
            want = math.atan2(height / 2 - head[1], width / 2 - head[0])
            diff = wrap_angle(want - self.theta)
            self.theta += max(-1.0, min(1.0, diff)) * 2.4 * min(push, 2.0) * dt

        self.phase += self.speed * dt * 2.6 / self.radius
        heading = self.theta + 0.32 * math.sin(self.phase)
        head[0] += math.cos(heading) * self.speed * dt
        head[1] += math.sin(heading) * self.speed * dt

        pts = self.points
        for i in range(1, len(pts)):
            px, py = pts[i - 1]
            dx = pts[i][0] - px
            dy = pts[i][1] - py
            d = math.hypot(dx, dy) or 1.0
            pts[i][0] = px + dx / d
            pts[i][1] = py + dy / d
        return darted, eaten

    def colour(self, t, lat):
        c = self.base
        for patch, threshold, k in self.patches:
            n = math.sin(t * self.freqA[k] + self.phaseA[k]) + math.sin(
                lat * 2.0 + self.phaseB[k] + t * self.freqB[k]
            )
            if n > threshold:
                c = patch
        if self.flanks and abs(lat) > 0.55:
            c = ORANGE
        return c

    def stamp(self, cells, px, py, r, dirX, dirY, t, solid):
        r = max(r, 1.1)
        r2 = r * r
        for cy in range(int((py - r) // 2), int((py + r) // 2) + 1):
            dy = cy * 2 + 1 - py
            if abs(dy) > r:
                continue
            for cx in range(math.floor(px - r), math.floor(px + r) + 1):
                dx = cx + 0.5 - px
                d2 = dx * dx + dy * dy
                if d2 > r2:
                    continue
                norm = math.sqrt(d2) / r
                priority = norm if solid else 2.0 + norm
                key = (cx, cy)
                old = cells.get(key)
                if old is not None and old[0] <= priority:
                    continue
                if solid:
                    lat = (dirX * dy - dirY * dx) / r
                    c = self.colour(t, lat)
                    ch = "@" if t < 0.12 else ("O" if norm < 0.5 else "o")
                    cells[key] = (priority, ch, c, shade(c, 0.6))
                else:
                    cells[key] = (priority, '"' if norm < 0.6 else ":", self.fin, None)

    def draw(self, cells):
        pts = self.points
        last = len(pts) - 1
        n = self.count
        finAt = int(n * 0.3)
        for i, (px, py) in enumerate(pts):
            ax, ay = pts[max(i - 1, 0)]
            bx, by = pts[min(i + 1, last)]
            dx, dy = ax - bx, ay - by
            d = math.hypot(dx, dy) or 1.0
            dx, dy = dx / d, dy / d
            if i < n:
                t = i / (n - 1)
                r = self.radius * body_profile(t)
                self.stamp(cells, px, py, r, dx, dy, t, True)
                if i == finAt:
                    reach = r + 0.5 + 0.25 * math.sin(self.phase * 0.5)
                    for side in (-1, 1):
                        fx = px - dy * side * reach - dx * 0.9
                        fy = py + dx * side * reach - dy * 0.9
                        self.stamp(cells, fx, fy, 1.2, dx, dy, t, False)
            else:
                k = i - n + 1
                self.stamp(cells, px, py, self.radius * (0.45 + 0.3 * k), dx, dy, 1.0, False)


class Pond(Scene):
    name = "koi pond"
    keys = "click/f feed   right-click/s splash   +/- koi"

    def __init__(self, rng):
        self.rng = rng
        self.fishCount = 0
        self.padCount = None
        self.cols = 0
        self.rows = 0
        self.kois = []
        self.ripples = []
        self.pellets = []
        self.clock = 0.0
        self.glintTick = -1
        self.nextRipple = 1.0

    def resize(self, cols, rows):
        self.cols, self.rows = cols, rows
        width, height = cols, rows * 2
        rng = self.rng

        self.bg = []
        self.shadow = []
        for y in range(rows):
            bgRow = []
            shadowRow = []
            for x in range(cols):
                ex = (x + 0.5 - cols / 2) / (cols / 2)
                ey = (y + 0.5 - rows / 2) / (rows / 2)
                d = min(1.0, math.hypot(ex, ey) / 1.25)
                band = int((1.0 - d) * WATER_BANDS) / WATER_BANDS
                c = mix(WATER_DEEP, WATER_SHALLOW, band)
                bgRow.append(c)
                shadowRow.append(shade(c, 0.55))
            self.bg.append(bgRow)
            self.shadow.append(shadowRow)

        count = self.fishCount or max(3, min(12, cols * rows // 450))
        if not self.kois:
            self.kois = [Koi(rng, width, height) for _ in range(count)]

        self.pads = {}
        padCount = self.padCount if self.padCount is not None else max(2, cols * rows // 700)
        for _ in range(padCount):
            self.add_pad(rng, width, height)
        self.glintTick = -1

    def add_pad(self, rng, width, height):
        r = rng.uniform(2.6, 5.2)
        px = rng.uniform(r, max(r + 1, width - r))
        py = rng.uniform(r, max(r + 1, height - r))
        notch = rng.uniform(0, TAU)
        flower = rng.random() < 0.35
        face = rgb(30, 104, 56)
        rim = rgb(20, 76, 42)
        vein = rgb(70, 150, 88)
        centre = (math.floor(px), int(py // 2))
        for cy in range(int((py - r) // 2), int((py + r) // 2) + 1):
            if not 0 <= cy < self.rows:
                continue
            dy = cy * 2 + 1 - py
            for cx in range(math.floor(px - r), math.floor(px + r) + 1):
                if not 0 <= cx < self.cols:
                    continue
                dx = cx + 0.5 - px
                norm = math.hypot(dx, dy) / r
                if norm > 1.0:
                    continue
                angle = math.atan2(dy, dx)
                if norm > 0.3 and abs(wrap_angle(angle - notch)) < 0.32:
                    continue
                ch = " "
                spoke = (angle - notch) * 7 / TAU
                if 0.3 < norm < 0.85 and abs(spoke - round(spoke)) < 0.12:
                    a = angle % math.pi
                    if a < math.pi / 8 or a > 7 * math.pi / 8:
                        ch = "-"
                    elif a < 3 * math.pi / 8:
                        ch = "\\"
                    elif a < 5 * math.pi / 8:
                        ch = "|"
                    else:
                        ch = "/"
                self.pads[(cx, cy)] = (ch, vein, rim if norm > 0.8 else face)
        if flower and 0 <= centre[1] < self.rows:
            pink = rgb(255, 182, 208)
            for off, ch in ((-1, "("), (0, "@"), (1, ")")):
                key = (centre[0] + off, centre[1])
                if key in self.pads:
                    self.pads[key] = (ch, rgb(255, 240, 200) if ch == "@" else pink, self.pads[key][2])

    def feed(self, x=None, y=None, count=3):
        """Drop pellets around a point, or around a random spot when none is given."""
        rng = self.rng
        width, height = self.cols, self.rows * 2
        if x is None:
            x = rng.uniform(0.15, 0.85) * width
            y = rng.uniform(0.15, 0.85) * height
        for i in range(count):
            spread = 0.0 if i == 0 else 4.0
            px = min(width - 1.0, max(1.0, x + rng.uniform(-spread, spread)))
            py = min(height - 1.0, max(1.0, y + rng.uniform(-spread, spread)))
            self.pellets.append([px, py, 0.0])
        self.ripples.append([x, y, 0.0, 1.2])

    def splash(self, x=None, y=None):
        """Make a splash that scatters nearby koi."""
        width, height = self.cols, self.rows * 2
        if x is None:
            x, y = width / 2, height / 2
        for delay in (0.0, -0.35, -0.7):
            self.ripples.append([x, y, delay, 3.5])
        for koi in self.kois:
            head = koi.points[0]
            if math.hypot(head[0] - x, head[1] - y) < SPLASH_RANGE:
                koi.scare(x, y)

    def add_koi(self):
        if len(self.kois) < MAX_KOI:
            self.kois.append(Koi(self.rng, self.cols, self.rows * 2))

    def remove_koi(self):
        if len(self.kois) > 1:
            self.kois.pop()

    def step(self, dt):
        self.clock += dt
        width, height = self.cols, self.rows * 2
        for pellet in self.pellets:
            pellet[2] += dt
        self.pellets = [p for p in self.pellets if p[2] < PELLET_LIFE]
        for koi in self.kois:
            darted, eaten = koi.update(dt, width, height, self.pellets)
            if darted:
                self.ripples.append([koi.points[0][0], koi.points[0][1], 0.0, 2.2])
            if eaten is not None and eaten in self.pellets:
                self.pellets.remove(eaten)
                self.ripples.append([eaten[0], eaten[1], 0.0, 1.0])
        self.nextRipple -= dt
        if self.nextRipple <= 0:
            self.nextRipple = self.rng.uniform(0.8, 3.0)
            self.ripples.append(
                [self.rng.uniform(0, width), self.rng.uniform(0, height), 0.0, self.rng.uniform(2.0, 3.5)]
            )
        for ripple in self.ripples:
            ripple[2] += dt
        self.ripples = [r for r in self.ripples if r[2] < r[3]]

    def update_glints(self):
        tick = int(self.clock * GLINT_HZ)
        if tick == self.glintTick:
            return
        self.glintTick = tick
        t = tick / GLINT_HZ
        cols, rows = self.cols, self.rows
        a = [math.sin(x * 0.23 + t * 0.7) for x in range(cols)]
        b = [math.sin(y * 0.81 - t * 0.5) for y in range(rows)]
        c = [math.sin(k * 0.11 + t * 0.9) for k in range(cols + 3 * rows)]
        self.glintCh = []
        self.glintFg = []
        for y in range(rows):
            chRow = [" "] * cols
            fgRow = [0] * cols
            by = b[y]
            off = 3 * y
            for x in range(cols):
                v = a[x] + by + c[x + off]
                if v > 2.0:
                    if v > 2.4:
                        chRow[x] = "~"
                        fgRow[x] = GLINT_BRIGHT
                    else:
                        chRow[x] = "."
                        fgRow[x] = GLINT_DIM
            self.glintCh.append(chRow)
            self.glintFg.append(fgRow)

    def features(self):
        return [(Koi, "draw")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        self.update_glints()
        cols, rows = self.cols, self.rows
        chars = [row[:] for row in self.glintCh]
        fgs = [row[:] for row in self.glintFg]
        bgs = [row[:] for row in self.bg]

        for cx, cy, age, life in self.ripples:
            if age < 0:
                continue
            radius = 0.6 + age * 4.0
            fade = age / life
            steps = max(10, int(TAU * radius * 1.3))
            for i in range(steps):
                ang = TAU * i / steps
                ca, sa = math.cos(ang), math.sin(ang)
                x = math.floor(cx + radius * ca)
                y = int((cy + radius * sa) // 2)
                if not (0 <= x < cols and 0 <= y < rows):
                    continue
                if abs(sa) > 0.92:
                    ch = "-"
                elif abs(ca) > 0.92:
                    ch = ")" if ca > 0 else "("
                elif fade > 0.6:
                    ch = "."
                else:
                    ch = "/" if ca * sa > 0 else "\\"
                chars[y][x] = ch
                fgs[y][x] = mix(RIPPLE, bgs[y][x], fade)

        cells = {}
        for koi in self.kois:
            koi.draw(cells)
        for (x, y), cell in cells.items():
            if cell[3] is not None and 0 <= x + 2 < cols and 0 <= y + 1 < rows:
                bgs[y + 1][x + 2] = self.shadow[y + 1][x + 2]
        for (x, y), (_, ch, fg, bg) in cells.items():
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = fg
                if bg is not None:
                    bgs[y][x] = bg
        for px, py, age in self.pellets:
            x, y = math.floor(px), int(py // 2)
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = "*"
                fgs[y][x] = mix(FOOD, bgs[y][x], 0.6 * age / PELLET_LIFE)
        for (x, y), (ch, fg, bg) in self.pads.items():
            chars[y][x] = ch
            fgs[y][x] = fg
            bgs[y][x] = bg
        return chars, fgs, bgs

    def key(self, key):
        if key == "f":
            self.feed(count=5)
        elif key in ("s", " "):
            self.splash()
        elif key in ("+", "="):
            self.add_koi()
        elif key in ("-", "_"):
            self.remove_koi()

    def click(self, col, row, button):
        x, y = col + 0.5, row * 2 + 1.0
        if button == 1:
            self.feed(x, y)
        else:
            self.splash(x, y)


SCENE = Pond
