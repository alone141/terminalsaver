"""Deep space: a slow drift past a ringed planet, nebulae, comets and a pulsar.

Up and down change the drift speed, all the way to warp where the stars
streak. Left click or c launches a comet, right click or space sets off a
supernova, n rolls a new sky and planet, w toggles warp.
"""

import math

from engine import Scene, mix, rgb, shade

TAU = math.tau

SPACE = rgb(3, 4, 10)
WHITE = rgb(255, 255, 255)

SPEEDS = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0]
DEFAULT_SPEED = 2
WARP_SPEED = 5.0
STREAK_SCALE = 0.07
MAX_STREAK = 16

LAYER_SPEED = [0.5, 1.3, 3.0, 6.5]
LAYER_SHARE = [0.45, 0.30, 0.17, 0.08]
LAYER_LIGHT = [0.38, 0.55, 0.8, 1.0]
LAYER_CHARS = [".'", ".'", "+.", "*+"]
STAR_TINTS = [rgb(215, 222, 255), rgb(150, 185, 255), rgb(255, 232, 165), rgb(255, 178, 150)]
TWINKLE_LIGHT = [0.5, 1.0, 1.3]
TWINKLE = [1, 1, 1, 2, 1, 1, 0, 1, 1, 2, 1, 1, 1, 0, 1, 1]
STAR_COLOURS = [
    [[shade(tint, light * k) for k in TWINKLE_LIGHT] for tint in STAR_TINTS] for light in LAYER_LIGHT
]
MAX_STARS = 600

NEBULA_HUES = [
    rgb(88, 24, 98),
    rgb(16, 70, 92),
    rgb(98, 36, 42),
    rgb(30, 42, 112),
    rgb(26, 84, 62),
]
NEBULA_LEVELS = [0.0, 0.3, 0.6, 0.9]
NEBULA_DRIFT = 0.12

GALAXY = [
    "     ..--.  ",
    " .-~:*@*:~-'",
    "  `--''     ",
]
GALAXY_ARM = rgb(150, 140, 200)
GALAXY_CORE = rgb(255, 240, 200)
PULSAR = rgb(170, 235, 255)
PULSAR_PERIOD = 1.4

# stripe colours, storm colour
PLANET_PALETTES = [
    ([rgb(206, 160, 110), rgb(170, 112, 70), rgb(226, 196, 150)], rgb(215, 70, 40)),
    ([rgb(70, 120, 200), rgb(50, 90, 170), rgb(110, 160, 220)], rgb(225, 238, 255)),
    ([rgb(190, 90, 50), rgb(150, 64, 40), rgb(214, 130, 80)], rgb(90, 40, 30)),
    ([rgb(70, 160, 130), rgb(40, 120, 110), rgb(120, 190, 150)], rgb(235, 225, 150)),
    ([rgb(150, 110, 190), rgb(110, 76, 150), rgb(190, 150, 210)], rgb(250, 200, 220)),
]
LIGHT = (-0.58, -0.46, 0.67)
LIGHT_EDGES = [0.03, 0.26, 0.5, 0.74]
LIGHT_LEVELS = [0.09, 0.3, 0.52, 0.74, 0.92]
PLANET_SPEED = 0.5
SPIN_RATE = 1.5
SPIN_HZ = 4.0
RING_INNER = 1.4
RING_OUTER = 2.2
RING_FLAT = 0.3
RING_COLOURS = [rgb(214, 196, 160), rgb(160, 146, 122), rgb(104, 96, 88)]
MOON_ORBIT = 2.7
MOON_RATE = 0.22
MOON_SHADES = [rgb(38, 38, 46), rgb(120, 120, 128), rgb(196, 196, 200)]

COMET_COLOURS = [rgb(240, 250, 255), rgb(150, 215, 245), rgb(80, 140, 205), rgb(44, 78, 140)]
MAX_COMETS = 12
COMET_LIFE = 25.0

NOVA_LIFE = 3.6
NOVA_FLASH = 0.7
NOVA_CORE = [rgb(255, 250, 230), rgb(250, 205, 110), rgb(190, 96, 40)]
NOVA_RING = [rgb(255, 245, 215), rgb(250, 190, 110), rgb(205, 100, 60), rgb(120, 46, 50)]
MAX_NOVAS = 6

SATELLITE = ["[#]-(o)-[#]"]
SHIP = [
    "   __/|  ",
    "<(_o__]=~",
]
HULL = rgb(200, 205, 215)
CRAFT_COLOURS = {
    "#": rgb(80, 130, 220),
    "o": rgb(255, 220, 120),
    "*": rgb(255, 90, 80),
    "=": rgb(255, 170, 70),
    "~": rgb(255, 120, 50),
    "-": rgb(150, 155, 170),
}


def ring_char(ca, sa, fade):
    if abs(sa) > 0.92:
        return "-"
    if abs(ca) > 0.92:
        return ")" if ca > 0 else "("
    if fade > 0.6:
        return "."
    return "/" if ca * sa > 0 else "\\"


class DeepSpace(Scene):
    name = "deep space"
    keys = "up/down speed  click comet  r-click nova  n sky  w warp"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.clock = 0.0
        self.speedIndex = DEFAULT_SPEED
        self.speed = SPEEDS[DEFAULT_SPEED]
        self.stars = []
        self.comets = []
        self.novas = []
        self.craft = None
        self.nextComet = 3.0
        self.nextCraft = 1.0
        self.nebOff = 0.0
        self.spin = 0.0
        self.spinTick = None
        self.moonAngle = 2.2
        self.sky = None
        self.planet = None
        self.planetX = 0.0
        self.new_sky_params()
        self.new_planet_params(True)

    def new_sky_params(self):
        rng = self.rng
        hueA, hueB = rng.sample(range(len(NEBULA_HUES)), 2)
        self.sky = {
            "hueA": NEBULA_HUES[hueA],
            "hueB": NEBULA_HUES[hueB],
            "freqA": rng.choice((1, 2)),
            "freqB": rng.choice((2, 3)),
            "phases": [rng.uniform(0, TAU) for _ in range(6)],
            "waves": [rng.uniform(0.7, 1.6) for _ in range(4)],
            "galaxy": (rng.random(), rng.random()),
            "pulsar": (rng.random(), rng.random()),
        }

    def new_planet_params(self, ringed=None):
        rng = self.rng
        self.planet = {
            "palette": rng.randrange(len(PLANET_PALETTES)),
            "ringed": rng.random() < 0.6 if ringed is None else ringed,
            "scale": rng.uniform(0.7, 1.0),
            "yFrac": rng.uniform(0.4, 0.6),
            "moon": rng.random() < 0.85,
        }

    def resize(self, cols, rows):
        cols, rows = max(1, cols), max(1, rows)
        if (cols, rows) == (self.cols, self.rows) and self.stars:
            return
        first = self.cols == 0
        if first:
            self.planetX = cols * 0.66
        else:
            self.planetX *= cols / self.cols
        self.cols, self.rows = cols, rows
        self.build_sky()
        self.build_stars()
        self.build_planet()

    def build_sky(self):
        cols, rows = self.cols, self.rows
        rng = self.rng
        sky = self.sky
        p = sky["phases"]
        w = sky["waves"]
        base = TAU / max(8.0, rows * 2.0)
        colours = {}
        for hue, key in ((sky["hueA"], 0), (mix(sky["hueA"], sky["hueB"], 0.5), 1), (sky["hueB"], 2)):
            for level, t in enumerate(NEBULA_LEVELS):
                bg = mix(SPACE, hue, t) if level else SPACE
                colours[(key, level)] = (bg, mix(bg, WHITE, 0.3))
        theta = [TAU * x / cols for x in range(cols)]
        self.nebCh = []
        self.nebFg = []
        self.nebBg = []
        for y in range(rows):
            yy = y * 2.0 * base
            warp = 1.2 * math.sin(yy * w[0] + p[0])
            tilt = yy * w[1]
            lift = 0.3 * math.sin(yy * w[2] + p[3])
            hueTilt = yy * w[3] + p[4]
            chRow = [" "] * cols
            fgRow = [SPACE] * cols
            bgRow = [SPACE] * cols
            for x in range(cols):
                th = theta[x]
                v = (
                    0.6 * math.sin(th * sky["freqA"] + warp + p[1])
                    + 0.4 * math.sin(th * sky["freqB"] - tilt + p[2])
                    + lift
                )
                level = int((v - 0.15) * 3.2) if v > 0.15 else 0
                if level <= 0:
                    continue
                h = math.sin(th + hueTilt)
                key = 0 if h > 0.25 else (2 if h < -0.25 else 1)
                bg, fg = colours[(key, min(level, 3))]
                bgRow[x] = bg
                if level >= 2 and rng.random() < 0.045:
                    chRow[x] = rng.choice(".:.'")
                    fgRow[x] = fg
            self.nebCh.append(chRow)
            self.nebFg.append(fgRow)
            self.nebBg.append(bgRow)

        if cols >= 40 and rows >= 12:
            gx = int(sky["galaxy"][0] * cols)
            gy = 1 + int(sky["galaxy"][1] * (rows - len(GALAXY) - 2))
            for j, line in enumerate(GALAXY):
                for i, ch in enumerate(line):
                    if ch != " ":
                        x = (gx + i) % cols
                        self.nebCh[gy + j][x] = ch
                        self.nebFg[gy + j][x] = GALAXY_CORE if ch in "@*" else GALAXY_ARM
        self.pulsarX = int(sky["pulsar"][0] * cols) % cols
        self.pulsarY = int(sky["pulsar"][1] * rows) % rows

    def build_stars(self):
        rng = self.rng
        cols, rows = self.cols, self.rows
        count = max(1, min(MAX_STARS, cols * rows // 40))
        self.stars = []
        for i in range(count):
            f = i / count
            layer = 0
            acc = 0.0
            for k, share in enumerate(LAYER_SHARE):
                acc += share
                if f < acc:
                    layer = k
                    break
            self.stars.append(self.make_star(layer, rng.uniform(0, cols), rng.randrange(rows)))

    def make_star(self, layer, x, y):
        rng = self.rng
        tint = 0 if rng.random() < 0.55 else rng.randrange(len(STAR_TINTS))
        rate = rng.uniform(1.5, 5.0) if rng.random() < 0.45 else 0.0
        return [x, y, layer, tint, rate, rng.uniform(0, 16), rng.choice(LAYER_CHARS[layer])]

    def build_planet(self):
        rng = self.rng
        cols, rows = self.cols, self.rows
        planet = self.planet
        self.planetRows = []
        self.planetDraw = []
        self.ringBack = []
        self.ringFront = []
        self.spinTick = None
        radius = min(rows * 0.6, cols * 0.13) * planet["scale"]
        self.planetR = radius
        self.planetRow = int(rows * planet["yFrac"])
        self.planetExt = radius * (MOON_ORBIT + 0.4) + 2.0
        if radius < 2.0:
            return

        stripes, storm = PLANET_PALETTES[planet["palette"]]
        bgTab = []
        fgTab = []
        for colour in stripes:
            bgRow = [mix(shade(colour, k), SPACE, 0.5 if i == 0 else 0.0) for i, k in enumerate(LIGHT_LEVELS)]
            bgTab.append(bgRow)
            fgTab.append([mix(bg, WHITE, 0.28) for bg in bgRow])
        stormTab = [shade(storm, k) for k in LIGHT_LEVELS]

        half = max(4, int(math.pi * radius))
        width = half * 2
        span = int(radius // 2) + 1
        stormRow = rng.choice((1, 2)) if span >= 3 else None
        colourIdx = rng.randrange(len(stripes))
        rate = 1.0
        left = 0
        lx, ly, lz = LIGHT
        for dyRow in range(-span, span + 1):
            ny = dyRow * 2.0 / radius
            if abs(ny) >= 1.0:
                continue
            if left <= 0 and dyRow != (stormRow or 0) + 1:
                left = rng.randint(1, 3)
                colourIdx = (colourIdx + rng.randint(1, len(stripes) - 1)) % len(stripes)
                rate = rng.uniform(0.6, 1.4)
            left -= 1
            reach = int(radius * math.sqrt(1.0 - ny * ny))
            cells = []
            bgs = []
            for dx in range(-reach, reach + 1):
                nx = dx / radius
                d2 = nx * nx + ny * ny
                nz = math.sqrt(max(0.0, 1.0 - d2))
                lum = nx * lx + ny * ly + nz * lz
                band = 0
                for edge in LIGHT_EDGES:
                    if lum > edge:
                        band += 1
                u = min(half - 1, int((math.atan2(nx, nz) / math.pi + 0.5) * half))
                cells.append((u, band))
                bgs.append(bgTab[colourIdx][band])
            tex = []
            while len(tex) < width:
                if rng.random() < 0.5:
                    tex.extend(" " * rng.randint(2, 7))
                else:
                    tex.extend(rng.choice("~~-=.:") * rng.randint(2, 6))
            tex = tex[:width]
            mask = [False] * width
            if stormRow is not None and dyRow in (stormRow, stormRow + 1):
                art = " (@@@@@) " if dyRow == stormRow else "  '~~~'  "
                for i, ch in enumerate(art):
                    tex[i % width] = ch
                    mask[i % width] = ch != " "
            self.planetRows.append((dyRow, -reach, cells, bgs, tex, mask, rate, fgTab[colourIdx], stormTab))

        if planet["ringed"]:
            reachX = int(radius * RING_OUTER) + 1
            reachY = int(radius * RING_OUTER * RING_FLAT / 2) + 1
            for dyRow in range(-reachY, reachY + 1):
                dy = dyRow * 2.0
                for dx in range(-reachX, reachX + 1):
                    q = math.hypot(dx, dy / RING_FLAT) / radius
                    if not RING_INNER <= q <= RING_OUTER:
                        continue
                    frac = (q - RING_INNER) / (RING_OUTER - RING_INNER)
                    if frac < 0.45:
                        cell = (dx, dyRow, "=", RING_COLOURS[0])
                    elif frac < 0.56:
                        continue
                    elif frac < 0.85:
                        cell = (dx, dyRow, "-", RING_COLOURS[1])
                    else:
                        cell = (dx, dyRow, ":", RING_COLOURS[2])
                    (self.ringBack if dyRow < 0 else self.ringFront).append(cell)

    def render_planet(self):
        tick = int(self.spin * SPIN_HZ)
        if tick == self.spinTick:
            return
        self.spinTick = tick
        turn = tick / SPIN_HZ
        self.planetDraw = []
        for dyRow, dx0, cells, bgs, tex, mask, rate, fgRow, stormTab in self.planetRows:
            width = len(tex)
            shift = int(turn * rate) % width
            chs = []
            fgs = []
            for u, band in cells:
                i = (u + shift) % width
                if band == 0:
                    chs.append(" ")
                    fgs.append(0)
                elif mask[i]:
                    chs.append(tex[i])
                    fgs.append(stormTab[band])
                else:
                    chs.append(tex[i])
                    fgs.append(fgRow[band])
            self.planetDraw.append((dyRow, dx0, chs, fgs, bgs))

    def add_comet(self, x=None, y=None):
        """Launch a comet from a point, or from a random edge when none is given."""
        rng = self.rng
        width, height = self.cols, self.rows * 2
        if len(self.comets) >= MAX_COMETS:
            self.comets.pop(0)
        speed = rng.uniform(13.0, 24.0)
        if x is None:
            fromLeft = rng.random() < 0.3
            x = -1.0 if fromLeft else width + 1.0
            y = rng.uniform(-0.1, 0.8) * height
            angle = rng.uniform(0.08, 0.5)
            vx = math.cos(angle) * speed * (1 if fromLeft else -1)
            vy = math.sin(angle) * speed
        else:
            angle = rng.uniform(0, TAU)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
        ux, uy = vx / speed, vy / speed
        slope = abs(uy / 2) / (abs(ux) + 1e-6)
        if slope < 0.3:
            ch = "-"
        elif slope > 2.5:
            ch = "|"
        else:
            ch = "\\" if ux * uy > 0 else "/"
        self.comets.append([x, y, vx, vy, 0.0, rng.uniform(12.0, 22.0), ch])

    def add_nova(self, x=None, y=None):
        """Set off a supernova at a point, or at a random spot when none is given."""
        rng = self.rng
        if x is None:
            x = rng.uniform(0.1, 0.9) * self.cols
            y = rng.uniform(0.1, 0.9) * self.rows * 2
        if len(self.novas) >= MAX_NOVAS:
            self.novas.pop(0)
        self.novas.append([x, y, 0.0])

    def new_sky(self):
        """Roll a new nebula and bring a new planet into view."""
        self.new_sky_params()
        self.new_planet_params()
        self.planetX = self.rng.uniform(0.3, 0.75) * self.cols
        self.build_sky()
        self.build_planet()

    def step(self, dt):
        rng = self.rng
        cols, rows = self.cols, self.rows
        self.clock += dt
        self.speed += (SPEEDS[self.speedIndex] - self.speed) * min(1.0, 1.6 * dt)
        speed = self.speed

        for star in self.stars:
            star[0] -= LAYER_SPEED[star[2]] * speed * dt
            if star[0] < 0:
                star[0] += cols
                star[1] = rng.randrange(rows)

        self.nebOff += NEBULA_DRIFT * speed ** 0.6 * dt
        self.spin += SPIN_RATE * dt
        self.moonAngle = (self.moonAngle + MOON_RATE * dt) % TAU
        self.planetX -= PLANET_SPEED * speed ** 0.75 * dt
        if self.planetX < -self.planetExt:
            self.new_planet_params()
            self.build_planet()
            self.planetX = cols + self.planetExt + rng.uniform(0.0, 0.4) * cols

        self.nextComet -= dt
        if self.nextComet <= 0:
            self.nextComet = rng.uniform(6.0, 14.0)
            self.add_comet()
        width, height = cols, rows * 2
        kept = []
        for comet in self.comets:
            comet[0] += comet[2] * dt
            comet[1] += comet[3] * dt
            comet[4] += dt
            margin = comet[5] + 3.0
            if (
                comet[4] < COMET_LIFE
                and -margin < comet[0] < width + margin
                and -margin < comet[1] < height + margin
            ):
                kept.append(comet)
        self.comets = kept

        for nova in self.novas:
            nova[2] += dt
        for nova in self.novas:
            if nova[2] >= NOVA_LIFE and self.stars:
                star = self.make_star(2, min(cols - 0.01, max(0.0, nova[0])), min(rows - 1, max(0, int(nova[1] // 2))))
                star[6] = "*"
                self.stars[rng.randrange(len(self.stars))] = star
        self.novas = [n for n in self.novas if n[2] < NOVA_LIFE]

        if self.craft is None:
            self.nextCraft -= dt
            if self.nextCraft <= 0:
                self.nextCraft = rng.uniform(18.0, 40.0)
                if rng.random() < 0.5:
                    sprite, vx = SATELLITE, rng.uniform(3.0, 5.0)
                    x = -float(len(sprite[0]))
                else:
                    sprite, vx = SHIP, -rng.uniform(5.0, 9.0)
                    x = float(cols)
                top = rng.randrange(max(1, rows - len(sprite)))
                self.craft = [sprite, x, top, vx]
        else:
            craft = self.craft
            craft[1] += craft[3] * dt
            if craft[1] < -len(craft[0][0]) - 1 or craft[1] > cols + 1:
                self.craft = None

    def draw_moon(self, chars, fgs, bgs, mx, my, radius):
        cols, rows = self.cols, self.rows
        if radius < 1.6:
            x, y = math.floor(mx), int(my // 2)
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = "o"
                fgs[y][x] = MOON_SHADES[2]
            return
        lx, ly, lz = LIGHT
        for cy in range(int((my - radius) // 2), int((my + radius) // 2) + 1):
            if not 0 <= cy < rows:
                continue
            ny = (cy * 2 + 1 - my) / radius
            for cx in range(math.floor(mx - radius), math.floor(mx + radius) + 1):
                if not 0 <= cx < cols:
                    continue
                nx = (cx + 0.5 - mx) / radius
                d2 = nx * nx + ny * ny
                if d2 > 1.0:
                    continue
                lum = nx * lx + ny * ly + math.sqrt(1.0 - d2) * lz
                band = 0 if lum < 0.05 else (1 if lum < 0.5 else 2)
                chars[cy][cx] = " "
                bgs[cy][cx] = MOON_SHADES[band]
                if band == 2 and d2 < 0.12 and radius >= 2.4:
                    chars[cy][cx] = "o"
                    fgs[cy][cx] = MOON_SHADES[1]

    def draw_ring(self, chars, fgs, cells, ox, oy):
        cols, rows = self.cols, self.rows
        for dx, dy, ch, fg in cells:
            x = ox + dx
            y = oy + dy
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = ch
                fgs[y][x] = fg

    def draw_planet(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        radius = self.planetR
        if not self.planetRows:
            return
        ox = math.floor(self.planetX)
        if ox + self.planetExt < 0 or ox - self.planetExt > cols:
            return
        oy = self.planetRow
        self.render_planet()

        orbit = radius * MOON_ORBIT
        sa = math.sin(self.moonAngle)
        mx = self.planetX + orbit * math.cos(self.moonAngle)
        my = oy * 2 + 1 + orbit * RING_FLAT * sa
        moonR = max(1.0, radius * 0.17)
        hasMoon = self.planet["moon"]
        if hasMoon and sa < 0:
            self.draw_moon(chars, fgs, bgs, mx, my, moonR)
        self.draw_ring(chars, fgs, self.ringBack, ox, oy)
        for dyRow, dx0, chs, fgRow, bgRow in self.planetDraw:
            y = oy + dyRow
            if not 0 <= y < rows:
                continue
            x0 = ox + dx0
            a = max(0, -x0)
            b = min(len(chs), cols - x0)
            if a >= b:
                continue
            chars[y][x0 + a : x0 + b] = chs[a:b]
            fgs[y][x0 + a : x0 + b] = fgRow[a:b]
            bgs[y][x0 + a : x0 + b] = bgRow[a:b]
        self.draw_ring(chars, fgs, self.ringFront, ox, oy)
        if hasMoon and sa >= 0:
            self.draw_moon(chars, fgs, bgs, mx, my, moonR)

    def draw_novas(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        for nx, ny, age in self.novas:
            fade = age / NOVA_LIFE
            radius = age * 12.0
            colour = NOVA_RING[min(3, int(fade * 4))]
            steps = max(12, int(TAU * radius * 1.2))
            skip = 2 if fade > 0.55 else 1
            for i in range(0, steps, skip):
                ang = TAU * i / steps
                ca, sa = math.cos(ang), math.sin(ang)
                x = math.floor(nx + radius * ca)
                y = int((ny + radius * sa) // 2)
                if 0 <= x < cols and 0 <= y < rows:
                    chars[y][x] = ring_char(ca, sa, fade)
                    fgs[y][x] = colour
            if age < NOVA_FLASH:
                r = 0.8 + 5.5 * math.sin(math.pi * age / NOVA_FLASH)
                for cy in range(int((ny - r) // 2), int((ny + r) // 2) + 1):
                    if not 0 <= cy < rows:
                        continue
                    dy = cy * 2 + 1 - ny
                    for cx in range(math.floor(nx - r), math.floor(nx + r) + 1):
                        if not 0 <= cx < cols:
                            continue
                        d = math.hypot(cx + 0.5 - nx, dy) / r
                        if d <= 1.0:
                            chars[cy][cx] = " "
                            bgs[cy][cx] = NOVA_CORE[0 if d < 0.45 else (1 if d < 0.75 else 2)]
            x, y = math.floor(nx), int(ny // 2)
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = "*" if fade < 0.7 else "+"
                fgs[y][x] = NOVA_RING[0] if age >= NOVA_FLASH else NOVA_RING[3]

    def draw_comets(self, chars, fgs):
        cols, rows = self.cols, self.rows
        for x, y, vx, vy, age, length, dirCh in self.comets:
            speed = math.hypot(vx, vy) or 1.0
            ux, uy = vx / speed, vy / speed
            for k in range(int(min(length, speed * age)), -1, -1):
                t = k / length
                if t >= 0.55 and k & 1:
                    continue
                cx = math.floor(x - ux * k)
                cy = int((y - uy * k) // 2)
                if not (0 <= cx < cols and 0 <= cy < rows):
                    continue
                if k == 0:
                    ch = "@"
                elif k < 3:
                    ch = "*"
                elif t < 0.55:
                    ch = dirCh
                else:
                    ch = "."
                chars[cy][cx] = ch
                fgs[cy][cx] = COMET_COLOURS[min(3, int(t * 4))]

    def draw_craft(self, chars, fgs):
        if self.craft is None:
            return
        cols, rows = self.cols, self.rows
        sprite, fx, top, _ = self.craft
        left = math.floor(fx)
        blink = int(self.clock * 2.5) & 1
        for j, line in enumerate(sprite):
            y = top + j
            if not 0 <= y < rows:
                continue
            for i, ch in enumerate(line):
                x = left + i
                if ch == " " or not 0 <= x < cols:
                    continue
                if ch == "o" and blink and sprite is SATELLITE:
                    ch = "*"
                elif ch == "~" and blink:
                    ch = "-"
                chars[y][x] = ch
                fgs[y][x] = CRAFT_COLOURS.get(ch, HULL)

    def features(self):
        return [(self, "draw_planet"), (self, "draw_craft"), (self, "draw_comets")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        off = int(self.nebOff) % cols
        chars = [row[off:] + row[:off] for row in self.nebCh]
        fgs = [row[off:] + row[:off] for row in self.nebFg]
        bgs = [row[off:] + row[:off] for row in self.nebBg]

        px = (self.pulsarX - off) % cols
        py = self.pulsarY
        beat = (self.clock % PULSAR_PERIOD) / PULSAR_PERIOD
        arm = 2 if beat < 0.1 else (1 if beat < 0.22 else 0)
        for k in range(1, arm + 1):
            for x in (px - k, px + k):
                if 0 <= x < cols:
                    chars[py][x] = "-"
                    fgs[py][x] = PULSAR
        if arm:
            for y in (py - 1, py + 1):
                if 0 <= y < rows:
                    chars[y][px] = "|"
                    fgs[y][px] = PULSAR
        chars[py][px] = "*" if arm == 2 else ("+" if arm else ".")
        fgs[py][px] = PULSAR

        clock = self.clock
        speed = self.speed
        streaking = speed > WARP_SPEED
        for x, y, layer, tint, rate, phase, ch in self.stars:
            cx = int(x)
            if not (0 <= cx < cols and 0 <= y < rows):
                continue
            level = TWINKLE[int(clock * rate + phase) & 15] if rate else 1
            colour = STAR_COLOURS[layer][tint][level]
            if streaking:
                n = min(MAX_STREAK, int(LAYER_SPEED[layer] * speed * STREAK_SCALE))
                if n >= 2:
                    end = min(cols, cx + n)
                    chars[y][cx:end] = "-" * (end - cx)
                    fgs[y][cx:end] = [colour] * (end - cx)
                    if layer >= 2:
                        chars[y][cx] = "="
                    continue
            if level == 2 and ch == "+":
                ch = "*"
            chars[y][cx] = ch
            fgs[y][cx] = colour

        self.draw_planet(chars, fgs, bgs)
        self.draw_novas(chars, fgs, bgs)
        self.draw_craft(chars, fgs)
        self.draw_comets(chars, fgs)
        return chars, fgs, bgs

    def key(self, key):
        if key == "up":
            self.speedIndex = min(len(SPEEDS) - 1, self.speedIndex + 1)
        elif key == "down":
            self.speedIndex = max(0, self.speedIndex - 1)
        elif key == "w":
            warp = len(SPEEDS) - 1
            self.speedIndex = DEFAULT_SPEED if self.speedIndex == warp else warp
        elif key == "c":
            self.add_comet()
        elif key == " ":
            self.add_nova()
        elif key == "n":
            self.new_sky()

    def click(self, col, row, button):
        x, y = col + 0.5, row * 2 + 1.0
        if button == 1:
            self.add_comet(x, y)
        else:
            self.add_nova(x, y)


SCENE = DeepSpace
