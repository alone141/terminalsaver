"""Summit: roped teams climb a snowy ridge, and once in a long while the mountain blows up.

The view is from on the ridge itself, looking up it. The crest comes out of the
bottom of the screen, runs up to a near shoulder and then along the skyline to
the summit at the upper right. Left of the crest a steep face falls away in
shadow, with far ranges beyond it; right of it is the broad sunlit slope. The
sun stands in a deep blue sky with its rays out.

Most of the time this is a quiet scene. A little snow drifts down and the wind
takes more off the summit ridge; the sun comes up behind the mountain, crosses
the sky and sets beyond the far ranges, and night follows with a moon, stars
and the climbers' headlamps. Birds cross now and then. Teams of climbers walk
in from the foreground, large and seen from behind, follow the trail up the
crest, shrink with distance, cross the skyline as small figures, stand on the
summit by their flag and come back down past the viewer.

Rarely the mountain turns out to be a volcano. It rumbles and sheds avalanches
while the climbers hurry down, the summit is blown off, a fountain of lava and
a column of ash go up, lava runs down the gullies toward the viewer, the snow
melts away from the top down, lightning plays in the ash cloud and ash falls
instead of snow. Then it dies down, the lava crusts over, a blizzard comes in,
the snow returns from the top and fills the crater, and it is a snowy mountain
again with climbers on it. The cycle is: calm, rumble, blast, erupt, wane,
winter, calm.

Left click starts an avalanche, right click sends a team up, e or space sets
the eruption off now, n makes a new mountain.
"""

import bisect
import math
import random

from engine import Scene, mix, rgb, shade

TAU = math.tau
NAN = math.nan
CALM = (180.0, 480.0)  # seconds of quiet before an eruption
RUMBLE, BLAST, ERUPT, WANE, WINTER = 7.0, 1.2, 34.0, 22.0, 32.0
FULL = 1.4  # melt and snow-return levels run from 0 to this
FADE_SECONDS = 1.2
FADE_STEPS = 12
MAX_TEAMS = 3
MAX_PUFFS = 130
MAX_PARTICLES = 520
GRAVITY = 22.0
CLIMB_SECONDS = 190.0  # from the bottom of the screen to the summit, without rests
ROPE_LENGTH = 30.0  # cells between two climbers at the very front of the view; less with distance

# sky at the top, sky at the horizon, light, stars, how much of the horizon's colour the snow takes
MOODS = {
    "day": (rgb(16, 42, 108), rgb(120, 170, 220), 1.0, 0.0, 0.1),
    "dusk": (rgb(62, 58, 112), rgb(240, 150, 110), 0.8, 0.15, 0.42),
    "night": (rgb(8, 12, 30), rgb(30, 40, 74), 0.42, 1.0, 0.08),
    "dawn": (rgb(80, 96, 150), rgb(246, 196, 160), 0.88, 0.1, 0.36),
}
CYCLE = (("day", 90, 140), ("dusk", 20, 30), ("night", 45, 70), ("dawn", 20, 30))
MOOD_BLEND = 14.0

# shadow to full light
SNOW = [rgb(112, 134, 174), rgb(136, 156, 194), rgb(170, 186, 214), rgb(204, 214, 230), rgb(232, 237, 244), rgb(248, 250, 253)]
ROCK = [rgb(40, 40, 48), rgb(52, 50, 58), rgb(66, 62, 68), rgb(92, 84, 80), rgb(110, 100, 92), rgb(128, 116, 104)]
ASH = rgb(104, 100, 102)
ASHFALL = rgb(178, 172, 170)
NIGHT = rgb(18, 26, 54)
GLOOM = rgb(44, 30, 32)
WHITEOUT = rgb(218, 224, 232)
ASH_TOP = rgb(26, 22, 28)
ASH_HORIZON = rgb(120, 56, 40)
WHITE = rgb(250, 250, 252)
SUN = rgb(255, 250, 228)
HALO = rgb(196, 222, 255)
SUNSET = rgb(255, 176, 96)
LAMP = rgb(255, 226, 150)
BIRD = rgb(24, 26, 34)
BOULDER = rgb(58, 48, 46)
MOON = rgb(226, 230, 222)
FAR = (rgb(126, 150, 190), rgb(214, 224, 238), rgb(92, 112, 150), rgb(150, 170, 206))  # haze, snow in sun, dark ridge, snow in shade
JACKETS = [rgb(220, 50, 40), rgb(240, 130, 30), rgb(232, 196, 30), rgb(40, 100, 220), rgb(196, 60, 176), rgb(24, 160, 116)]
HELMETS = [rgb(40, 110, 200), rgb(60, 60, 70), rgb(230, 200, 40), rgb(210, 50, 50)]
TROUSERS = rgb(38, 42, 56)
BOOTS = rgb(24, 24, 30)
ROPE = rgb(176, 140, 60)
FLAG = rgb(230, 40, 40)
PLUME = rgb(88, 78, 80)
PLUME_LIT = rgb(170, 74, 36)
SMOKE = rgb(128, 126, 130)
BOLT = rgb(236, 226, 255)
FLASH = rgb(255, 240, 200)
LAVA_GLOW = rgb(210, 64, 20)
STEAM = rgb(214, 218, 224)
DEBRIS = rgb(124, 104, 92)

# Climbers seen from behind, two steps each. A row is (characters, parts): h helmet,
# j jacket, p pack, t trousers, b boots, and a for arms, which have no background.
HUGE_TOP = (
    ("   __   ", "   hh   "),
    ("  (  )  ", "  hhhh  "),
    (" /####\\ ", " jppppj "),
    ("/|####|\\", "ajppppja"),
    (" |####| ", " jppppj "),
    (" |_##_| ", " jjppjj "),
    ("  |  |  ", "  tttt  "),
    ("  |  |  ", "  tttt  "),
    (" ||  || ", " tt  tt "),
)
HUGE = (HUGE_TOP + (("___  || ", "bbb  tt "),), HUGE_TOP + ((" ||  ___", " tt  bbb"),))
BIG_TOP = (("  ()  ", "  hh  "), (" /##\\ ", " jppj "), ("/|##|\\", "ajppja"), (" |##| ", " jppj "), ("  ][  ", "  tt  "))
BIG = (
    BIG_TOP + (("  ||  ", "  tt  "), (" __ | ", " bb t ")),
    BIG_TOP + (("  ||  ", "  tt  "), (" | __ ", " t bb ")),
)
MID_TOP = ((" () ", " hh "), ("/##\\", "jppj"), ("|##|", "jppj"), (" || ", " tt "))
MID = (MID_TOP + ((" |  ", " t  "),), MID_TOP + (("  | ", "  t "),))
SMALL = ((("()", "hh"), ("##", "pp"), ("| ", "t ")), (("()", "hh"), ("##", "pp"), (" |", " t")))
TINY = ((("o", "a"), ("A", "j")), (("o", "a"), ("H", "j")))


def ramp(stops, count):
    """Return `count` colours running through the colour stops in order."""
    out = []
    for i in range(count):
        at = i / (count - 1) * (len(stops) - 1)
        j = min(len(stops) - 2, int(at))
        out.append(mix(stops[j], stops[j + 1], at - j))
    return out


# cold crust to white heat
LAVA = ramp([rgb(46, 30, 30), rgb(110, 24, 16), rgb(196, 42, 18), rgb(242, 112, 30), rgb(255, 200, 90), rgb(255, 240, 180)], 14)


def ease(now, aim, step):
    """Move `now` toward `aim` by at most `step`."""
    return now + max(-step, min(step, aim - now))


class Team:
    """Climbers on one rope. `at` is how far along the route the leader is, 0..1."""

    def __init__(self, rng, at=0.0):
        self.at = at
        self.size = rng.randint(2, 4)
        self.colours = [rng.choice(JACKETS) for _ in range(self.size)]
        self.helmets = [rng.choice(HELMETS) for _ in range(self.size)]
        self.state = "climb"
        self.timer = rng.uniform(8.0, 20.0)  # until the next rest
        self.pace = rng.uniform(0.85, 1.15)


class Summit(Scene):
    name = "summit"
    keys = "click avalanche  rclick send climbers  e erupt  n new mountain"

    def __init__(self, rng):
        super().__init__(rng)
        self.layoutSeed = rng.random()
        self.clock = 0.0
        self.base = None
        self.sig = None
        self.ok = False
        self.fade = 1.0
        self.fading = None
        self.dims = {}
        self.mood = 0
        self.moodFrom = self.moodTo = CYCLE[0][0]
        self.moodBlend = 1.0
        self.moodHold = rng.uniform(50.0, 120.0)
        self.light = 1.0
        # the sun crosses the sky once a day: 0 rising behind the mountain, 1 setting on the left
        self.sunP = 0.38
        self.dayLen = (self.moodHold + MOOD_BLEND) / (1.0 - self.sunP)
        self.sunny = 0.0
        self.flakes = []
        self.reset(True)

    def reset(self, fresh):
        """Back to a quiet snowy mountain. `fresh` also puts climbers already on the way up."""
        rng = self.rng
        self.phase = "calm"
        self.t = 0.0
        self.calmFor = rng.uniform(*CALM)
        self.melt = 0.0  # snow is gone where a cell's key is below this ...
        self.back = 0.0  # ... unless the key is below this: snow that has come back
        self.ash = 0.0
        self.dark = 0.0
        self.white = 0.0
        self.crater = 0.0
        self.power = 0.0
        self.cool = 0.0
        self.shake = 0.0
        self.flash = 0.0
        self.ashMix = 0.0
        self.amount = 0.3
        self.flag = False
        self.heads = []
        self.boltIn = 2.0
        self.wind = rng.choice((-1, 1))
        self.particles = []
        self.puffs = []
        self.slides = []
        self.bolts = []
        self.birds = []
        self.birdIn = rng.uniform(8.0, 30.0)
        self.gust = 0.0
        self.teamIn = rng.uniform(40.0, 70.0)
        self.teams = [Team(rng, rng.uniform(0.045, 0.085)), Team(rng, rng.uniform(0.5, 0.85))] if fresh else []
        self.sig = None

    # ---------------------------------------------------------------- layout

    def resize(self, cols, rows):
        if (cols, rows) == (self.cols, self.rows) and self.base is not None:
            return
        self.cols, self.rows = cols, rows
        self.ok = cols >= 24 and rows >= 10
        self.build()
        self.particles = []
        self.slides = []
        self.bolts = []
        self.puffs = []
        rng = random.Random(self.layoutSeed + 1)
        count = min(700, cols * rows // 28)
        self.flakes = [[rng.uniform(0, cols), rng.uniform(0, rows), rng.uniform(2.5, 6.0), rng.uniform(0, TAU), rng.choice("..,'*")] for _ in range(count)]
        self.sig = None
        self.paint()

    def build(self):
        """Work out everything about the mountain that does not change while it stands."""
        cols, rows = self.cols, self.rows
        rng = random.Random(self.layoutSeed)
        u = self.u = max(0.5, min(2.4, rows / 54.0))
        self.cells = [[] for _ in range(rows)]
        self.kind = [None] * rows
        self.route = []
        self.scale = []
        self.world = []  # along the route, in time
        self.reach = []  # along the route, in distance as the climbers would measure it
        self.trail = []
        self.paths = []
        self.stars = []
        self.clouds = []
        self.glints = []
        self.crest = [None] * rows
        self.rowHaze = [0] * rows
        self.shoulderY = rows
        self.horizon = max(1, int(rows * 0.6))
        self.sunHigh = max(1.0, rows * rng.uniform(0.09, 0.13))
        self.moonX, self.moonY = cols * rng.uniform(0.14, 0.28), max(1.0, rows * rng.uniform(0.12, 0.2))
        if not self.ok:
            self.peakX, self.peakY = cols // 2, rows
            self.top = [rows] * cols
            self.now = self.top[:]
            self.vent = []
            self.craterDepth = 0
            self.span = 1
            return
        peakY = self.peakY = max(2, int(rows * 0.18))
        peakX = self.peakX = min(cols - 4, int(cols * rng.uniform(0.76, 0.84)))
        span = self.span = rows - peakY
        # the near shoulder, where the ridge turns toward the viewer
        shX = int(cols * rng.uniform(0.28, 0.36))
        shY = max(peakY + 2, min(rows - 3, int(rows * rng.uniform(0.5, 0.56))))
        footX = int(cols * rng.uniform(0.0, 0.06))
        nearX = cols * rng.uniform(0.42, 0.5)  # where the crest leaves the bottom of the screen
        self.craterDepth = max(1, int(round(2.4 * u)))

        # the skyline: up the left face to the shoulder, along the ridge to the summit, down past a rock tower
        rise = shY - peakY
        knob = (rng.uniform(0.45, 0.65), rng.uniform(0.05, 0.08), rng.uniform(0.04, 0.09))
        tower = (min(cols - 1.0, peakX + cols * rng.uniform(0.07, 0.11)), cols * rng.uniform(0.02, 0.035), rise * rng.uniform(0.15, 0.3))
        fall = rows * rng.uniform(0.14, 0.22) / max(1, cols - 1 - peakX)
        top = []
        jag = 0.0
        for x in range(cols):
            jag = max(-1.0, min(1.0, jag + rng.uniform(-0.5, 0.5)))
            if x < footX:
                y = rows
            elif x < shX:
                t = (shX - x) / max(1, shX - footX)
                y = shY + (rows + 1 - shY) * t ** 1.1 + jag * 0.5
            elif x <= peakX:
                t = (x - shX) / (peakX - shX)
                y = shY - rise * (0.5 * t + 0.5 * t ** 2.4) - rise * knob[2] * math.exp(-(((t - knob[0]) / knob[1]) ** 2))
                y = max(peakY + 1, y + (jag * 0.5 if t < 0.92 else 0.0))
            else:
                d = x - peakX
                y = peakY + min(rise * 0.25, d * 0.9) + d * fall * 0.6 - tower[2] * math.exp(-(((x - tower[0]) / tower[1]) ** 2)) + jag * 0.5
                y = max(peakY + 1, y)
            top.append(max(peakY, min(rows, int(round(y)))))
        for x in (peakX - 1, peakX, peakX + 1):
            top[x] = peakY
        self.top = top
        self.now = top[:]
        self.vent = []

        # the crest from the shoulder down to the bottom edge
        wobble = rng.uniform(0, TAU)
        crest = [None] * rows
        for y in range(shY, rows):
            q = (y - shY) / max(1, rows - 1 - shY)
            crest[y] = shX + (nearX - shX) * q ** 1.25 + math.sin(q * 5 + wobble) * 1.5 * u * q
        self.crest = crest
        self.shoulderY = shY

        # ridges fan out from the summit across the sunlit slope; the left side of each is lit
        count = 4 if cols >= 60 else 2
        lo, hi = nearX + cols * 0.14, cols * 1.2
        ridges = []
        for i in range(count):
            aim = lo + (hi - lo) * (i + rng.uniform(0.2, 0.8)) / count
            walk = 0.0
            line = []
            for j in range(span + 1):
                s = j / span
                walk = (walk + rng.uniform(-0.7, 0.7)) * 0.96
                line.append(peakX + (aim - peakX) * s ** 0.85 + walk * s * u)
            ridges.append(line)

        # smooth random values, for patches of light and for where the snow goes first
        gridW, gridH = 40, 24
        grid = [[rng.random() for _ in range(gridW)] for _ in range(gridH)]

        def patch(x, y):
            x, y = x / (7.0 * u), y / (3.5 * u)
            xi, yi = int(math.floor(x)), int(math.floor(y))
            fx, fy = x - xi, y - yi
            fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
            a, b = grid[yi % gridH], grid[(yi + 1) % gridH]
            x0, x1 = xi % gridW, (xi + 1) % gridW
            return (a[x0] * (1 - fx) + a[x1] * fx) * (1 - fy) + (b[x0] * (1 - fx) + b[x1] * fx) * fy

        def blotch(x, y):
            return max(0.0, min(1.0, 0.5 + (0.65 * patch(x, y) + 0.35 * patch(x * 2.3 + 40, y * 2.3 + 17) - 0.5) * 1.8))

        towerX = tower[0]
        towerY = top[int(towerX)] + rows * 0.045
        towerRx, towerRy = tower[1] * 1.8, max(1.0, rows * 0.05)
        rocks = "/\\^:. ' "
        drifts = ". -~_"
        for y in range(peakY, rows):
            j = y - peakY
            s = j / span
            inside = [x for x in range(cols) if top[x] <= y]
            if not inside:
                continue
            lx, rx = inside[0], inside[-1]
            cx = crest[y]
            start = cx if cx is not None else lx - 0.5
            edges = [start] + sorted(c for c in (line[j] for line in ridges) if start < c <= rx) + [rx + 0.5]
            near = 0.0 if cx is None else (y - shY) / max(1, rows - 1 - shY)
            self.rowHaze[y] = int(round(4 * (1.0 - near)))
            row = self.cells[y]
            for x in inside:
                crag = False
                if cx is not None and x < cx:
                    # the steep face left of the crest, in shadow, with a band of rock across it
                    depth = cx - x
                    tone = 0 if depth < 2 else 2 if rng.random() < 0.15 else 1
                    band = depth / max(1.0, cx - lx)
                    crag = 0.28 < band < 0.62 and blotch(x * 1.6, y * 1.6) > 0.4 and rng.random() < 0.88
                else:
                    i = 0
                    while i < len(edges) - 2 and x >= edges[i + 1]:
                        i += 1
                    # the edge of each shadow wanders a little
                    t = (x - edges[i]) / max(0.5, edges[i + 1] - edges[i]) + (blotch(x * 1.3 + 9, y * 1.3) - 0.5) * 0.1
                    v = blotch(x * 0.5, y * 1.4)
                    if i == 0:
                        tone = 5 if t < 0.05 or v > 0.62 else 3 if v < 0.3 else 4
                    elif t < 0.24:
                        tone = 2 if t < 0.07 else 3
                    else:
                        tone = 5 if t > 0.9 or v > 0.7 else 4
                    if rng.random() < 0.04:
                        tone += rng.choice((-1, 1))
                    if 3 <= tone <= 4 and rng.random() < 0.03:
                        self.glints.append((x, y, rng.uniform(0, TAU)))
                    if ((x - towerX) / towerRx) ** 2 + ((y - towerY) / towerRy) ** 2 < 1 and blotch(x * 1.7, y * 1.7) > 0.3:
                        crag = True
                        tone = 1 if rng.random() < 0.6 else 2
                tone = max(0, min(5, tone))
                key = NAN if crag else max(0.02, s + 0.16 * blotch(x, y) + rng.uniform(0, 0.03))
                snowCh = rng.choice(drifts) if rng.random() < 0.02 + 0.05 * near else " "
                row.append((x, tone, key, snowCh, rng.choice(rocks)))

        # far ranges beyond the left face: haze on the horizon, snow peaks, a nearer dark ridge
        horizon = self.horizon
        phase = [rng.uniform(0, TAU) for _ in range(6)]
        far = []
        for n, (base, amp) in enumerate(((-0.01, 0.04), (0.08, 0.09), (0.2, 0.08))):
            line = []
            for x in range(cols):
                v = 0.7 * abs(math.sin(x * (0.05 + 0.03 * n) / u + phase[n * 2])) + 0.3 * math.sin(x * 0.31 / u + phase[n * 2 + 1])
                line.append(horizon + int(rows * (base - amp * v)))
            far.append(line)
        snows = far[1]
        for y in range(max(0, min(far[0])), rows):
            kinds = []
            for x in range(cols):
                if y >= far[2][x]:
                    kinds.append(3)
                elif y >= snows[x]:
                    # each snow peak has a side in the sun and a side in shade
                    kinds.append(2 if snows[min(cols - 1, x + 2)] > snows[max(0, x - 2)] else 4)
                else:
                    kinds.append(1 if y >= far[0][x] else 0)
            self.kind[y] = kinds

        # the way up: beside the crest to the shoulder, then along the skyline
        def size_at(y):
            return 0.22 + 0.78 * max(0.0, min(1.0, (y - shY) / max(1, rows - 1 - shY))) ** 1.1

        def beside(y):
            return max(0, min(cols - 1, int(crest[y] + 2 + 5 * size_at(y))))

        cells = []
        x = beside(rows - 1)
        for k in range(int(12 * min(1.5, u)), 0, -1):  # below the screen, so that climbers walk into view
            cells.append((x, rows - 1 + k))
        on = rows - 1
        cells.append((x, on))
        for y in range(rows - 2, shY, -1):
            aim = beside(y)
            while x != aim:
                x += 1 if aim > x else -1
                cells.append((x, on))
            cells.append((x, y))
            on = y
        ridgeFrom = len(cells)
        for xx in range(x + 1, peakX + 1):
            cells.append((xx, top[xx] - 1))
        self.route = cells
        total = away = 0.0
        for i, (x, y) in enumerate(cells):
            size = size_at(y) if i < ridgeFrom else 0.22 - 0.12 * (x - shX) / max(1, peakX - shX)
            self.scale.append(size)
            total += size ** -0.5  # far cells take longer to cross
            self.world.append(total)
            away += 1.0 / size
            self.reach.append(away)
            if i < ridgeFrom and 0 <= y < rows:
                self.trail.append((x, y, int(size * 2.2)))

        # lava runs down the gullies between ridges, toward the viewer
        gullies = [(ridges[g], ridges[g + 1], 0.42) for g in range(count - 1)]
        if count >= 2:
            gullies.append((ridges[0], ridges[1], -0.4))
        rng.shuffle(gullies)
        start = self.craterDepth + 1
        for a, b, part in gullies[:3]:
            end = min(span - 1, max(start + 1, int(span * rng.uniform(0.75, 1.0))))
            path = []
            for j in range(start, end + 1):
                x = int(round(a[j] + part * (b[j] - a[j])))
                if not 0 <= x < cols:
                    break
                s = j / span
                path.append((x, peakY + j, 0 if s < 0.25 or u < 0.8 else 1 if s < 0.6 else 2, s))
            if len(path) > 2:
                self.paths.append((path, 1.0 / rng.uniform(15.0, 25.0), rng.uniform(0.0, 5.0)))

        for _ in range(cols * horizon // 60):
            self.stars.append((rng.randrange(cols), rng.randrange(horizon), rng.uniform(0, TAU)))
        for _ in range(3):
            blobs = [(rng.uniform(-9, 9) * u, rng.uniform(-1, 1) * u, rng.uniform(5, 10) * u, rng.uniform(1.2, 2.2) * u) for _ in range(rng.randint(3, 5))]
            self.clouds.append([rng.uniform(0, cols), rng.uniform(2, max(3, horizon * 0.8)), rng.uniform(0.6, 1.8) * u * rng.choice((-1, 1)), blobs])
        for _ in range(5):  # low cloud lying in the valley beyond the left face
            blobs = [(rng.uniform(-12, 12) * u, rng.uniform(-0.6, 0.6) * u, rng.uniform(8, 14) * u, rng.uniform(1.0, 1.6) * u) for _ in range(rng.randint(3, 5))]
            self.clouds.append([rng.uniform(0, cols), horizon + rows * rng.uniform(0.1, 0.2), rng.uniform(0.3, 0.8) * u * rng.choice((-1, 1)), blobs])

    def tint(self, colour):
        """A colour as it looks in the present light, ash gloom and blizzard."""
        colour = mix(colour, NIGHT, (1.0 - self.light) * 0.8)
        if self.dark:
            colour = mix(colour, GLOOM, self.dark * 0.5)
        if self.white:
            colour = mix(colour, WHITEOUT, self.white)
        return colour

    def paint(self):
        """Rebuild the cached picture of sky, far ranges, mountain and trail."""
        cols, rows = self.cols, self.rows
        self.tones = {}
        a, b, k = MOODS[self.moodFrom], MOODS[self.moodTo], self.moodBlend
        self.light = a[2] + (b[2] - a[2]) * k
        self.starry = (a[3] + (b[3] - a[3]) * k) * (1.0 - self.dark) * (1.0 - self.white)
        glow = a[4] + (b[4] - a[4]) * k
        skyTop = mix(mix(a[0], b[0], k), ASH_TOP, self.dark * 0.92)
        horizon = mix(mix(a[1], b[1], k), ASH_HORIZON, self.dark * 0.8)
        if self.white:
            skyTop, horizon = mix(skyTop, WHITEOUT, self.white), mix(horizon, WHITEOUT, self.white)
        sky = self.sky = [mix(skyTop, horizon, min(1.0, y / self.horizon) ** 1.3) for y in range(rows)]
        snowTones = [self.tint(mix(c, horizon, glow if i >= 3 else glow * 0.35)) for i, c in enumerate(SNOW)]
        rockTones = [self.tint(mix(c, shade(ASH, 0.55 + 0.1 * i), self.ash * 0.8)) for i, c in enumerate(ROCK)]
        # the farther a row is, the more of the sky's colour it takes
        snowPals = [[mix(c, horizon, 0.035 * n) for c in snowTones] for n in range(5)]
        rockPals = [[mix(c, horizon, 0.035 * n) for c in rockTones] for n in range(5)]
        snowFgs = [[shade(c, 0.82) for c in pal] for pal in snowPals]
        rockFgs = [[shade(c, 1.45) for c in pal] for pal in rockPals]
        self.snowSet = {c for pal in snowPals for c in pal}
        fars = [mix(horizon, self.tint(FAR[0]), 0.45), mix(horizon, self.tint(FAR[1]), 0.6), mix(horizon, self.tint(FAR[2]), 0.75), mix(horizon, self.tint(FAR[3]), 0.6)]
        melt, back = self.melt, self.back

        peakY, top = self.peakY, self.top
        level = int(round(self.crater * self.craterDepth))
        now = top[:]
        cut = []
        if level > 0 and self.ok:
            reach = int(cols * 0.045) + 1
            cut = [x for x in range(max(0, self.peakX - reach), min(cols, self.peakX + reach + 1)) if top[x] < peakY + level]
            for x in cut:
                now[x] = peakY + level
            inner = cut[len(cut) // 4 : len(cut) - len(cut) // 4] if len(cut) >= 5 else []
            if self.crater >= 0.99 and rows >= 30:
                for x in inner:
                    now[x] += 1
            self.vent = inner or cut
        else:
            self.vent = []
        self.now = now

        chars, fgs, bgs = [], [], []
        for y in range(rows):
            skyC = sky[y]
            kinds = self.kind[y]
            if kinds is None:
                bg = [skyC] * cols
            else:
                pal = (skyC, fars[0], fars[1], fars[2], fars[3])
                bg = [pal[v] for v in kinds]
            ch = [" "] * cols
            fg = bg[:]
            haze = self.rowHaze[y]
            snowPal, snowFg, rockPal, rockFg = snowPals[haze], snowFgs[haze], rockPals[haze], rockFgs[haze]
            for x, tone, key, snowCh, rockCh in self.cells[y]:
                if key < back or key > melt:
                    bg[x] = snowPal[tone]
                    ch[x] = snowCh
                    fg[x] = snowFg[tone]
                else:
                    bg[x] = rockPal[tone]
                    ch[x] = rockCh
                    fg[x] = rockFg[tone]
            for x in cut:
                if top[x] <= y < now[x]:
                    bg[x] = fg[x] = skyC if kinds is None else pal[kinds[x]]
                    ch[x] = " "
            chars.append(ch)
            fgs.append(fg)
            bgs.append(bg)

        # the trodden trail beside the crest, wider toward the viewer
        snowSet = self.snowSet
        trodSet = self.trodSet = set()
        for x, y, wide in self.trail:
            for xx in range(x - wide, x + wide + 1):
                if 0 <= xx < cols and bgs[y][xx] in snowSet:
                    trod = bgs[y][xx] = shade(bgs[y][xx], 0.93)
                    trodSet.add(trod)
                    chars[y][xx] = ":" if (xx + y) % 2 else "."
                    fgs[y][xx] = shade(trod, 0.82)
        self.base = (chars, fgs, bgs)

    # ------------------------------------------------------------------ step

    def step(self, dt):
        self.clock += dt
        if self.base is None:
            return
        rng = self.rng
        if self.fading == "out":
            self.fade -= dt / FADE_SECONDS
            if self.fade <= 0:
                self.fade = 0.0
                self.fading = "in"
                self.layoutSeed = rng.random()
                self.reset(True)
                cols, rows = self.cols, self.rows
                self.base = None
                self.resize(cols, rows)
        elif self.fade < 1.0:
            self.fade = min(1.0, self.fade + dt / FADE_SECONDS)
            if self.fade >= 1.0:
                self.fading = None

        if self.moodBlend < 1.0:
            self.moodBlend = min(1.0, self.moodBlend + dt / MOOD_BLEND)
        else:
            self.moodHold -= dt
            if self.moodHold <= 0:
                self.mood = (self.mood + 1) % len(CYCLE)
                name, lo, hi = CYCLE[self.mood]
                self.moodFrom, self.moodTo, self.moodBlend = self.moodTo, name, 0.0
                self.moodHold = rng.uniform(lo, hi)
                if name == "day":
                    self.sunP = 0.0
                    self.dayLen = 2 * MOOD_BLEND + self.moodHold
        if self.moodTo == "day" or (self.moodFrom == "day" and self.moodBlend < 1.0):
            self.sunP = min(1.0, self.sunP + dt / self.dayLen)
        place = self.sun_place()
        self.sunny = 0.0 if place is None else min(1.0, place[2] * 3.0) * max(0.0, 1.0 - 1.6 * self.dark) * (1.0 - self.white)

        self.step_flakes(dt)
        if self.ok:
            self.step_phase(dt)
            self.step_teams(dt)
            self.step_air(dt)
        self.flash = max(0.0, self.flash - dt * 2.2)
        sig = (
            int(self.melt * 70),
            int(self.back * 70),
            int(self.ash * 14),
            int(self.dark * 18),
            int(self.white * 18),
            int(self.crater * 8 + 0.01),
            self.moodFrom,
            self.moodTo,
            int(self.moodBlend * 28),
        )
        if sig != self.sig:
            self.sig = sig
            self.paint()

    def step_flakes(self, dt):
        cols, rows = self.cols, self.rows
        rng = self.rng
        speed = self.u * (1.0 - 0.45 * self.ashMix) * (1.0 + self.white)
        drift = (1.5 + 9.0 * self.white) * self.wind * self.u
        for flake in self.flakes:
            flake[1] += flake[2] * speed * dt
            flake[0] += drift * dt
            if flake[1] >= rows:
                flake[1] -= rows
                flake[0] = rng.uniform(0, cols)
            if flake[0] < 0:
                flake[0] += cols
            elif flake[0] >= cols:
                flake[0] -= cols

    def erupt(self):
        """The quiet is over: the mountain starts to shake and everyone turns back."""
        if self.phase != "calm" or not self.ok:
            return
        self.phase = "rumble"
        self.t = 0.0
        self.wind = -1  # the ash blows back across the view
        for team in self.teams:
            team.state = "flee"

    def blast(self):
        """The summit goes."""
        rng, u = self.rng, self.u
        self.flash = 1.0
        self.flag = False
        x, y = self.peakX, self.peakY
        for _ in range(int(70 * min(1.5, u))):
            self.spark(x + rng.uniform(-3, 3) * u, y, rng.uniform(-22, 22) * u, -rng.uniform(6, 24) * u, rng.uniform(1.5, 3.2), rng.choice((1, 2, 2)))
        for _ in range(14):
            self.puff(1.6)
        self.slide(x - 4 * u, y + 2, -1)
        self.slide(x + 3 * u, y + 2, 1)
        for _ in range(8):  # boulders coming down the face
            self.spark(x + rng.uniform(-8, 8) * u, y + rng.uniform(2, 5) * u, rng.uniform(-5, 5) * u, rng.uniform(2, 6) * u, 7.0, 6)
        self.heads = [-delay * speed for _, speed, delay in self.paths]
        self.cool = 0.0

    def step_phase(self, dt):
        rng, u = self.rng, self.u
        self.t += dt
        t, phase = self.t, self.phase
        amountAim = 0.3
        if phase == "calm":
            self.shake = 0.0
            if t >= self.calmFor:
                self.erupt()
        elif phase == "rumble":
            self.shake = min(1.0, 0.45 + t / 4.0)
            self.power = 0.12
            self.dark = ease(self.dark, 0.15, 0.05 * dt)
            for mark, side in ((1.5, -1), (3.5, 1), (5.5, -1)):
                if t - dt < mark <= t:
                    self.slide(self.peakX + side * rng.uniform(3, 12) * u, self.peakY + rng.uniform(2, 6) * u, side)
            if t >= RUMBLE:
                self.phase, self.t = "blast", 0.0
                self.blast()
        elif phase == "blast":
            self.crater = min(1.0, self.crater + dt * 3.0)
            self.power = 1.0
            self.shake = 1.0 + 2.0 * max(0.0, 1.0 - t / BLAST)
            self.dark = ease(self.dark, 0.5, 0.4 * dt)
            if t >= BLAST:
                self.phase, self.t = "erupt", 0.0
        elif phase == "erupt":
            self.crater = 1.0
            self.power = 0.8 + 0.2 * math.sin(self.clock * 1.7)
            self.shake = 0.8 * max(0.0, math.sin(self.clock * 0.9)) ** 6
            self.melt = min(FULL, self.melt + dt * FULL / 26.0)
            self.dark = ease(self.dark, 1.0, 0.15 * dt)
            self.ashMix = ease(self.ashMix, 1.0, 0.12 * dt)
            self.ash = ease(self.ash, 0.6, 0.6 / ERUPT * dt)
            amountAim = 0.65
            self.boltIn -= dt
            if self.boltIn <= 0:
                self.boltIn = rng.uniform(1.2, 4.5)
                self.bolt()
            if rng.random() < 0.5 * dt:
                self.spark(self.peakX + rng.uniform(-8, 8) * u, self.peakY + rng.uniform(2, 5) * u, rng.uniform(-5, 5) * u, rng.uniform(2, 6) * u, 7.0, 6)
            if self.melt < 1.0 and rng.random() < 16 * dt:
                y = int(self.peakY + self.melt * self.span)
                x = rng.randrange(self.cols)
                if y < self.rows and self.top[x] <= y:
                    self.spark(x, y, rng.uniform(-1, 1) * u, -rng.uniform(1.5, 4) * u, rng.uniform(0.8, 1.8), 3)
            if t >= ERUPT:
                self.phase, self.t = "wane", 0.0
        elif phase == "wane":
            self.power = max(0.0, 0.8 * (1.0 - t / 12.0))
            self.shake = 0.0
            self.melt = min(FULL, self.melt + dt * FULL / 26.0)
            self.cool = min(1.0, t / 18.0)
            self.dark = ease(self.dark, 0.45, 0.04 * dt)
            self.ash = ease(self.ash, 1.0, 0.03 * dt)
            amountAim = 0.7
            if t >= WANE:
                self.phase, self.t = "winter", 0.0
        elif phase == "winter":
            self.power = 0.0
            self.cool = 1.0
            self.white = 0.7 * min(1.0, t / 12.0) if t < 24.0 else 0.7 * max(0.0, (WINTER - t) / (WINTER - 24.0))
            self.back = FULL * min(1.0, t / 22.0)
            self.crater = 1.0 - max(0.0, min(1.0, (t - 12.0) / 12.0))
            self.dark = ease(self.dark, 0.0, 0.04 * dt)
            self.ashMix = ease(self.ashMix, 0.0, 0.3 * dt)
            amountAim = 1.0 if t < 26.0 else 0.3
            if t >= WINTER:
                teams = self.teams
                self.reset(False)
                self.teams = teams
                self.teamIn = rng.uniform(3.0, 8.0)
        self.amount = ease(self.amount, amountAim, 0.25 * dt)

        if self.heads and phase in ("erupt", "wane"):
            for i, (_, speed, _) in enumerate(self.paths):
                if i < len(self.heads):
                    self.heads[i] = min(1.0, self.heads[i] + speed * dt * (1.0 - 0.7 * self.cool))

    def step_teams(self, dt):
        rng = self.rng
        if len(self.route) < 4:
            self.teams = []
            return
        if self.phase == "calm":
            self.teamIn -= dt
            if self.teamIn <= 0:
                self.teamIn = rng.uniform(35.0, 70.0)
                if len(self.teams) < MAX_TEAMS:
                    self.teams.append(Team(rng))
        rate = 1.0 / CLIMB_SECONDS
        for team in self.teams[:]:
            if team.state == "climb":
                team.timer -= dt
                team.at += rate * team.pace * dt
                if team.at >= 1.0:
                    team.at = 1.0
                    team.state, team.timer = "summit", rng.uniform(6.0, 9.0)
                    self.flag = True
                elif team.timer <= 0:
                    team.state, team.timer = "rest", rng.uniform(2.0, 5.0)
            elif team.state == "rest":
                team.timer -= dt
                if team.timer <= 0:
                    team.state, team.timer = "climb", rng.uniform(8.0, 20.0)
            elif team.state == "summit":
                team.timer -= dt
                if team.timer <= 0:
                    team.state = "descend"
            elif team.state == "descend":
                team.at -= rate * 1.7 * dt
            else:  # flee: down in a few seconds, whatever the height
                team.at -= dt / 8.0
            if team.at < 0:
                self.teams.remove(team)

    def spark(self, x, y, vx, vy, life, kind):
        """kind: 0 snow, 1 lava, 2 rock, 3 steam, 4 lava bomb, 5 wind-blown snow, 6 boulder on the face."""
        if len(self.particles) < MAX_PARTICLES:
            self.particles.append([x, y, vx, vy, 0.0, life, kind])

    def puff(self, scale=1.0):
        if len(self.puffs) >= MAX_PUFFS or not self.ok:
            return
        rng, u = self.rng, self.u
        x = self.peakX + rng.uniform(-2.5, 2.5) * u
        y = self.now[self.peakX] - 1.0
        ceiling = rng.uniform(0.5, max(1.0, self.peakY * 0.55))
        self.puffs.append([x, y, rng.uniform(-1.5, 1.5) * u + self.wind * rng.uniform(0, 2) * u, -rng.uniform(3.5, 6.5) * u, rng.uniform(2.0, 3.5) * u * scale, 0.0, rng.uniform(8.0, 13.0), ceiling])

    def slide(self, x, y, side):
        """An avalanche from (x, y) on the mountain, running down toward the viewer and to one side."""
        x = max(0, min(self.cols - 1, int(x)))
        if self.ok and self.melt <= 0 and self.top[x] < self.rows and len(self.slides) < 6:
            self.slides.append([float(x), float(max(y, self.top[x])), side, 0.0])

    def bolt(self):
        """Lightning inside the ash cloud."""
        high = [p for p in self.puffs if p[1] < self.peakY and p[5] > 1.0]
        if not high:
            return
        rng = self.rng
        p = rng.choice(high)
        x, y = int(p[0]), int(p[1])
        cells = []
        for _ in range(rng.randint(4, 9)):
            dx = rng.choice((-1, 0, 1))
            x += dx
            y += 1
            cells.append((x, y, "|" if dx == 0 else "/" if dx < 0 else "\\"))
        self.bolts.append([cells, 0.2])
        self.flash = max(self.flash, 0.2)

    def step_air(self, dt):
        rng, u = self.rng, self.u
        cols, rows = self.cols, self.rows
        now = self.now
        power = self.power
        if power > 0:
            for _ in range(int(16 * power * dt) + (rng.random() < (16 * power * dt) % 1)):
                self.puff()
        if power > 0.3 and self.phase != "rumble" and self.vent:
            y = now[self.peakX] - 1
            for _ in range(int(55 * power * u * dt) + 1):
                self.spark(rng.choice(self.vent), y, rng.uniform(-7, 7) * u, -rng.uniform(9, 20) * u, rng.uniform(1.2, 2.4), 1)
            if rng.random() < 1.5 * power * dt:
                self.spark(self.peakX, y, rng.uniform(-16, 16) * u, -rng.uniform(12, 18) * u, 4.0, 4)

        for p in self.puffs:
            p[5] += dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[4] = min(7.0 * u, p[4] + 0.9 * u * dt)
            if p[1] <= p[7] and p[3] < 0:
                p[3] = 0.0
                p[2] = (self.wind if rng.random() < 0.75 else -self.wind) * rng.uniform(3, 8) * u
        self.puffs = [p for p in self.puffs if p[5] < p[6] and -20 * u < p[0] < cols + 20 * u]

        for s in self.slides:
            s[3] += dt
            age = s[3]
            s[0] += s[2] * 5.0 * u * dt
            s[1] += (7.0 + 9.0 * age) * u * dt
            if not 0 <= s[0] < cols or s[1] >= rows or age > 6.0:
                s[3] = 99.0
                continue
            spread = (2.0 + 3.0 * age) * u  # the cloud grows as it comes nearer
            for _ in range(2 + int(age * 2)):
                self.spark(s[0] + rng.uniform(-spread, spread), s[1] - rng.uniform(0, 1.6) * u, s[2] * rng.uniform(1, 6) * u, -rng.uniform(0, 3) * u, rng.uniform(0.5, 1.1), 0)
        self.slides = [s for s in self.slides if s[3] < 90.0]

        gravity = GRAVITY * u
        keep = []
        for p in self.particles:
            p[4] += dt
            kind = p[6]
            if kind in (1, 2, 4):
                p[3] += gravity * dt
            elif kind == 0:
                p[3] += gravity * 0.25 * dt
            elif kind == 5:
                p[3] += 1.5 * u * dt
            elif kind == 6:
                p[3] += 9.0 * u * dt
                if rng.random() < 5 * dt and p[1] > self.peakY + self.melt * self.span:
                    self.spark(p[0], p[1], rng.uniform(-3, 3) * u, -rng.uniform(1, 3) * u, rng.uniform(0.4, 0.8), 0)
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            x, y = int(p[0]), p[1]
            if p[4] >= p[5] or not 0 <= x < cols or y >= rows:
                continue
            # what is thrown out comes down on the near face, a little below the skyline
            if kind in (1, 2, 4) and p[3] > 0 and y >= now[x] + p[5] * 2.0 * u:
                if kind == 4:
                    for _ in range(4):
                        self.spark(p[0], y - 1, rng.uniform(-5, 5) * u, -rng.uniform(2, 7) * u, rng.uniform(0.4, 0.9), 1)
                continue
            keep.append(p)
        self.particles = keep

        # the wind takes snow off the summit ridge and off the crest, more in the gusts
        gust = self.gust = 0.5 + 0.5 * math.sin(self.clock * 0.37 + 1.3 * math.sin(self.clock * 0.11))
        if self.melt <= 0 and self.crater <= 0 and self.white < 0.3:
            rate = (4.0 + 30.0 * gust * gust) * u * dt
            for _ in range(int(rate) + (rng.random() < rate % 1)):
                x = max(0, min(cols - 1, int(self.peakX + rng.uniform(-14, 1.5) * u)))
                self.spark(x, self.top[x] - 1, -(5 + 11 * gust) * u * rng.uniform(0.6, 1.2), -rng.uniform(0, 1.6) * u, rng.uniform(0.8, 2.0), 5)
            rate = (1.0 + 7.0 * gust * gust) * dt
            for _ in range(int(rate) + (rng.random() < rate % 1)):
                y = rng.randrange(self.shoulderY, rows)
                self.spark(self.crest[y], y, -(4 + 8 * gust) * u * rng.uniform(0.6, 1.2), -rng.uniform(0, 1.0) * u, rng.uniform(0.5, 1.2), 5)

        # now and then a few birds cross the sky; they bolt when the mountain stirs
        calm = self.phase == "calm"
        if calm and self.light > 0.6:
            self.birdIn -= dt
            if self.birdIn <= 0:
                self.birdIn = rng.uniform(35.0, 80.0)
                side = rng.choice((-1, 1))
                y = rng.uniform(3, max(4.0, self.horizon * 0.7))
                for n in range(rng.randint(3, 6)):
                    back = 3.0 + n * rng.uniform(2, 5) * u
                    self.birds.append([-back if side > 0 else cols + back, y + rng.uniform(-3, 3) * u, side * rng.uniform(9, 13) * u, rng.uniform(0, TAU)])
        for b in self.birds:
            b[0] += b[2] * (1.0 if calm else 2.5) * dt
            b[1] += (math.sin(self.clock * 0.7 + b[3]) * 0.8 - (0.0 if calm else 1.5)) * u * dt
        self.birds = [b for b in self.birds if -40 * u < b[0] < cols + 40 * u]

        for b in self.bolts:
            b[1] -= dt
        self.bolts = [b for b in self.bolts if b[1] > 0]
        for cloud in self.clouds:
            cloud[0] += cloud[2] * dt
            if cloud[0] < -30 * u:
                cloud[0] = cols + 28 * u
            elif cloud[0] > cols + 30 * u:
                cloud[0] = -28 * u

    # ------------------------------------------------------------------ draw

    def stain(self, bgs, cx, cy, rx, ry, target, strength, behind, steps=4, soft=False):
        """Tint an oval of background toward a colour, strongest in the middle."""
        cols, rows = self.cols, self.rows
        tones, now = self.tones, self.now
        if len(tones) > 60000:
            tones.clear()
        part = 0.88 / steps
        for y in range(max(0, int(cy - ry)), min(rows, int(cy + ry) + 1)):
            dy = (y - cy) / ry
            if dy * dy >= 1:
                continue
            half = rx * math.sqrt(1 - dy * dy)
            row = bgs[y]
            for x in range(max(0, int(cx - half)), min(cols, int(cx + half) + 1)):
                if behind and y >= now[x]:
                    continue
                dx = (x - cx) / rx
                v = 1 - dx * dx - dy * dy
                if soft:
                    v *= v
                level = min(steps, int(v * strength * steps + 0.5))
                if level <= 0:
                    continue
                key = (row[x], target, level, steps)
                colour = tones.get(key)
                if colour is None:
                    colour = tones[key] = mix(row[x], target, level * part)
                row[x] = colour

    def sun_place(self):
        """Where the sun is and how high it stands (0 on the horizon, 1 at noon), or None when it is down."""
        p = self.sunP
        if not 0.0 < p < 1.0:
            return None
        up = math.sin(math.pi * p)
        return self.cols * (0.93 - 0.81 * p), self.horizon - (self.horizon - self.sunHigh) * up ** 0.7, up

    def draw_sun(self, chars, fgs, bgs):
        """The sun with its rays out: it comes up behind the ridge and goes down beyond the far ranges."""
        place = self.sun_place()
        clear = max(0.0, 1.0 - 1.6 * self.dark) * (1.0 - self.white)
        if place is None or clear < 0.05:
            return
        cols, rows = self.cols, self.rows
        u, now, kind = self.u, self.now, self.kind
        x0, y0, up = place
        warm = int((1.0 - min(1.0, up * 1.8)) * 6 + 0.5) / 6.0  # low suns are orange
        sun, halo = mix(SUN, SUNSET, warm), mix(HALO, SUNSET, warm)
        self.stain(bgs, x0, y0, 17 * u, 7.5 * u, halo, 0.75 * clear, True, 8, True)
        self.stain(bgs, x0, y0, 5.5 * u, 2.4 * u, sun, clear, True, 8)
        cx, cy = int(round(x0)), int(round(y0))
        reach = (0.55 + 0.45 * up) * u * clear
        clock = self.clock

        def put(x, y, ch, f):
            if 0 <= x < cols and 0 <= y < rows and y < now[x] and not (kind[y] is not None and kind[y][x]):
                chars[y][x] = ch
                fgs[y][x] = mix(bgs[y][x], sun, 0.4 + 0.6 * f)

        def length(n, cells):
            return int(cells * reach * (1.0 + 0.16 * math.sin(clock * 0.9 + n * 2.1)))

        for n, side in enumerate((-1, 1)):  # level
            far = length(n, 27)
            for i in range(4, far):
                put(cx + side * i, cy, "-", 1 - i / far)
        for n, side in enumerate((-1, 1)):  # upright
            far = length(n + 2, 11)
            for i in range(2, far):
                put(cx, cy + side * i, "|", 1 - i / far)
        slants = ((1, -1), (1, 1), (-1, 1), (-1, -1))
        for n, (sx, sy) in enumerate(slants):  # steep: one column a row
            far = length(n + 4, 8)
            for i in range(2, far):
                put(cx + sx * i, cy + sy * i, "/" if sx * sy < 0 else "\\", 1 - i / far)
        for n, (sx, sy) in enumerate(slants):  # shallow: four columns a row, in marks of rising height
            far = length(n + 8, 21)
            marks = "_.-'" if sy < 0 else "'-._"
            for i in range(7, far):
                put(cx + sx * i, cy + sy * ((i + 2) // 4), marks[(i + 2) % 4], 1 - i / far)
        core = mix(self.sky[max(0, min(rows - 1, cy))], WHITE, clear)
        tall = 1 if u >= 1.4 else 0
        for y in range(cy - tall, cy + tall + 1):
            for x in range(cx - 1 - tall, cx + 2 + tall):
                if 0 <= x < cols and 0 <= y < rows and y < now[x] and not (kind[y] is not None and kind[y][x]):
                    bgs[y][x] = core
                    chars[y][x] = " "

    def draw_sky(self, chars, fgs, bgs):
        """Sun or moon, clouds behind the mountain, snow blowing off the summit, stars and birds."""
        cols, rows = self.cols, self.rows
        u, now, kind = self.u, self.now, self.kind
        self.draw_sun(chars, fgs, bgs)
        if self.starry > 0.3:
            mx, my = int(self.moonX), int(self.moonY)
            self.stain(bgs, mx + 0.5, my, 7 * u, 3 * u, MOON, 0.4 * self.starry, True, 8, True)
            for x in (mx, mx + 1):
                if 0 <= x < cols and 0 <= my < rows and my < now[x]:
                    bgs[my][x] = mix(self.sky[my], MOON, self.starry)
                    chars[my][x] = " "
        clear = max(0.0, 1.0 - 2.2 * self.dark) * (1.0 - self.white)
        if clear > 0.1:
            cloud = self.tint(WHITE)
            for x, y, _, blobs in self.clouds:
                for dx, dy, rx, ry in blobs:
                    self.stain(bgs, x + dx, y + dy, rx, max(1.0, ry), cloud, 0.8 * clear, True)
            if self.melt <= 0 and self.crater <= 0:
                # a banner of blown snow in the lee of the summit
                gust = self.gust
                self.stain(bgs, self.peakX - (6 + 3 * gust) * u, self.peakY - 0.2 * u, (7 + 4 * gust) * u, 1.6 * u, cloud, (0.2 + 0.4 * gust) * clear, True)
        if self.starry > 0.08:
            for x, y, phase in self.stars:
                if y >= now[x] or (kind[y] is not None and kind[y][x]) or bgs[y][x] != self.sky[y]:
                    continue
                glint = 0.5 + 0.5 * math.sin(self.clock * 1.3 + phase)
                chars[y][x] = "+" if glint > 0.93 else "."
                fgs[y][x] = mix(bgs[y][x], WHITE, self.starry * (0.35 + 0.6 * glint))
        if self.birds:
            dark = self.tint(BIRD)
            for x, y, _, phase in self.birds:
                x, y = int(x), int(y)
                if 0 <= x < cols and 0 <= y < rows and y < now[x]:
                    beat = math.sin(self.clock * 9 + phase)
                    chars[y][x] = "v" if beat > 0.3 else "^" if beat < -0.3 else "-"
                    fgs[y][x] = dark

    def draw_glints(self, chars, fgs, bgs):
        """The sun catching the snow here and there."""
        if self.sunny < 0.35:
            return
        snowSet, clock = self.snowSet, self.clock
        white = self.tint(rgb(255, 255, 255))
        for x, y, phase in self.glints:
            v = math.sin(clock * 1.7 + phase)
            if v > 0.93 and bgs[y][x] in snowSet:
                chars[y][x] = "*" if v > 0.985 else "+"
                fgs[y][x] = white

    def draw_plume(self, chars, fgs, bgs):
        """The ash column and its cloud, with lightning in it."""
        quiet = self.phase == "rumble"
        peakY = self.peakY
        if self.power > 0.3 and not quiet:
            self.stain(bgs, self.peakX, self.now[self.peakX] - 2 * self.u, 10 * self.u, 4.5 * self.u, PLUME_LIT, 0.55 * self.power, True)
            # and the fire lights the top of the mountain
            self.stain(bgs, self.peakX, self.now[self.peakX] + 5 * self.u, 20 * self.u, 9 * self.u, LAVA_GLOW, 0.34 * self.power, False, 12, True)
        for x, y, _, _, r, age, life, _ in self.puffs:
            fadeOut = min(1.0, (life - age) / 3.0, age * 3.0 + 0.3)
            target = SMOKE if quiet else PLUME_LIT if age < 0.9 and y > peakY - 5 * self.u and self.power > 0.3 else PLUME
            self.stain(bgs, x, y, r, max(1.0, r * 0.42), target, fadeOut, False)
        cols, rows = self.cols, self.rows
        for cells, _ in self.bolts:
            for x, y, c in cells:
                if 0 <= x < cols and 0 <= y < rows:
                    chars[y][x] = c
                    fgs[y][x] = BOLT

    def draw_lava(self, chars, fgs, bgs):
        """Lava in the crater and down the gullies, wider as it nears the viewer."""
        if not self.heads:
            return
        cols, rows = self.cols, self.rows
        clock, u = self.clock, self.u
        heat = 1.0 - self.cool
        back = self.back
        top = len(LAVA) - 1
        tick = int(clock * 4)
        if self.crater > 0.5 and back <= 0.05:
            for x in self.vent:
                y = self.now[x]
                if 0 <= y < rows:
                    bgs[y][x] = LAVA[int(top * max(0.0, min(1.0, 0.25 + 0.75 * heat * (0.7 + 0.3 * math.sin(clock * 6 + x)))))]
                    chars[y][x] = "~" if (x + tick) % 3 == 0 else " "
                    fgs[y][x] = LAVA[top]
        for i, (path, _, _) in enumerate(self.paths):
            if i >= len(self.heads) or self.heads[i] <= 0:
                continue
            count = int(self.heads[i] * len(path))
            for n in range(min(count, len(path))):
                x, y, wide, s = path[n]
                if s + 0.06 < back:
                    continue
                near = max(0.0, 1.0 - (count - n) / (8.0 * u), (1.0 - n / (6.0 * u)) * self.power)
                h = heat * (0.45 + 0.55 * near) + 0.07 * math.sin(clock * 5 + n * 1.3)
                level = int(top * max(0.0, min(1.0, h)))
                for xx in range(x - wide, x + wide + 1):
                    if 0 <= xx < cols and 0 <= y < rows:
                        bgs[y][xx] = LAVA[level]
                        chars[y][xx] = "~" if (n + xx + tick) % 3 == 0 else " "
                        fgs[y][xx] = LAVA[min(top, level + 2)]
                if h > 0.3:
                    for xx in (x - wide - 1, x + wide + 1):
                        if 0 <= xx < cols and 0 <= y < rows:
                            bgs[y][xx] = mix(bgs[y][xx], LAVA_GLOW, 0.4 * h)

    def draw_sparks(self, chars, fgs, bgs):
        """Avalanche snow, lava spray, rock, steam, snow on the wind and boulders."""
        cols, rows = self.cols, self.rows
        snow = self.tint(WHITE)
        top = len(LAVA) - 1
        peakY, span = self.peakY, self.span
        for x, y, _, _, age, life, kind in self.particles:
            x, y = int(x), int(y)
            if not (0 <= x < cols and 0 <= y < rows):
                continue
            f = age / life
            if kind == 0:
                chars[y][x] = "*" if f < 0.45 else "."
                fgs[y][x] = snow
            elif kind == 1:
                chars[y][x] = "*" if f < 0.5 else "."
                fgs[y][x] = LAVA[max(3, int(top * (1.0 - f * 0.75)))]
            elif kind == 2:
                chars[y][x] = "#" if f < 0.5 else "%"
                fgs[y][x] = DEBRIS
            elif kind == 3:
                chars[y][x] = "'" if f < 0.5 else "."
                fgs[y][x] = mix(STEAM, bgs[y][x], f)
            elif kind == 4:
                chars[y][x] = "@" if f < 0.6 else "o"
                fgs[y][x] = LAVA[top - 2]
            elif kind == 5:
                chars[y][x] = "-" if f < 0.3 else "." if f < 0.7 else "'"
                fgs[y][x] = mix(snow, bgs[y][x], 0.1 + 0.85 * f)
            else:  # a boulder grows as it comes down toward the viewer
                near = (y - peakY) / span
                chars[y][x] = "." if near < 0.2 else "o" if near < 0.45 else "O" if near < 0.7 else "@"
                fgs[y][x] = BOULDER
                if near >= 0.7:
                    for yy in (y, y - 1) if near >= 0.85 else (y,):
                        for xx in (x, x + 1):
                            if xx < cols and yy >= 0:
                                bgs[yy][xx] = BOULDER
                                chars[yy][xx] = "@"
                                fgs[yy][xx] = DEBRIS

    def figure(self, chars, fgs, bgs, x, y, art, colours):
        """One climber with the feet at (x, y)."""
        cols, rows = self.cols, self.rows
        left = x - len(art[0][0]) // 2
        first = y - len(art) + 1
        for dy, (glyphs, parts) in enumerate(art):
            yy = first + dy
            if not 0 <= yy < rows:
                continue
            for dx, part in enumerate(parts):
                xx = left + dx
                if part == " " or not 0 <= xx < cols:
                    continue
                colour = colours[part]
                chars[yy][xx] = glyphs[dx]
                if part == "a":
                    fgs[yy][xx] = colour
                else:
                    bgs[yy][xx] = colour
                    fgs[yy][xx] = shade(colour, 0.55)

    def draw_teams(self, chars, fgs, bgs):
        """The climbers on their ropes, larger the nearer they are, and the summit flag."""
        cols, rows = self.cols, self.rows
        route, world, reach = self.route, self.world, self.reach
        length = len(route)
        if length < 4:
            return
        clock = self.clock
        if self.flag and self.crater <= 0:
            x, y = self.peakX + 1, self.peakY - 1
            if x < cols and y >= 0:
                chars[y][x] = "P"
                fgs[y][x] = self.tint(FLAG)
        grid = min(1.5, rows / 54.0)
        gap = max(3.0, ROPE_LENGTH * grid)
        rope = self.tint(ROPE)
        figures = []
        for team in self.teams:
            lead = reach[min(length - 1, bisect.bisect_left(world, team.at * world[-1]))]
            spots = []
            for n in range(team.size):
                if lead - n * gap < 0:
                    break
                spots.append(min(length - 1, bisect.bisect_left(reach, lead - n * gap)))
            for a, b in zip(spots, spots[1:]):
                for i in range(b + 1, a):
                    x, y = route[i]
                    if 0 <= x < cols and 0 <= y < rows:
                        chars[y][x] = "."
                        fgs[y][x] = rope
            figures.extend((i, n, team) for n, i in enumerate(spots))
        figures.sort(key=lambda entry: -entry[0])  # the farthest first
        snowSet, trodSet = self.snowSet, self.trodSet
        trousers, boots = self.tint(TROUSERS), self.tint(BOOTS)
        lamp = max(0.0, min(1.0, (0.72 - self.light) / 0.25)) * (1.0 - self.dark)  # headlamps come on as it gets dark
        for i, n, team in figures:
            x, y = route[i]
            size = self.scale[i] * grid
            state = team.state
            step = int(clock * (7 if state == "flee" else 2.2) + n) % 2 if state in ("climb", "descend", "flee") else 0
            kind = HUGE if size >= 0.72 else BIG if size >= 0.5 else MID if size >= 0.36 else SMALL if size >= 0.24 else TINY
            wide, tall = len(kind[0][0][0]), len(kind[0])
            jacket = self.tint(team.colours[n])
            colours = {"h": self.tint(team.helmets[n]), "j": jacket, "p": shade(jacket, 0.72), "t": trousers, "b": boots, "a": shade(jacket, 0.8)}
            if kind in (HUGE, BIG, MID) and self.sunny > 0.4:
                # the sun is up and to the right, so the shadow lies down and to the left
                for k in range(1, tall + 5):
                    xx = x - wide // 2 - k
                    for yy in (y + k // 3,) if kind is MID else (y + k // 3, y + k // 3 - 1):
                        if 0 <= xx < cols and 0 <= yy < rows and (bgs[yy][xx] in snowSet or bgs[yy][xx] in trodSet):
                            bgs[yy][xx] = shade(bgs[yy][xx], 0.8)
            if lamp > 0.2 and kind is not TINY:
                # the lamp lights the trail a few steps ahead
                ax, ay = route[min(length - 1, i + tall + 3)]
                self.stain(bgs, ax, ay - tall * 0.45, wide * 1.1 + 1, max(1.0, tall * 0.22), LAMP, 0.55 * lamp, False, 6, True)
            self.figure(chars, fgs, bgs, x, y, kind[step], colours)
            high = y - tall
            if lamp > 0.2 and kind is TINY and 1 <= y < rows + 1 and 0 <= x < cols:
                chars[y - 1][x] = "*"
                fgs[y - 1][x] = LAMP
            if n == 0 and kind is TINY and state == "summit" and y >= 1:
                for xx, c in ((x - 1, "\\"), (x + 1, "/")):
                    if 0 <= xx < cols and not (self.flag and xx == self.peakX + 1):
                        chars[y - 1][xx] = c
                        fgs[y - 1][xx] = jacket
            elif n == 0 and state == "flee" and self.phase == "rumble" and self.t < 2.0 and 0 <= high < rows and 0 <= x < cols:
                chars[high][x] = "!"
                fgs[high][x] = FLAG

    def draw_flakes(self, chars, fgs, bgs):
        """Snow, or ash when the mountain is burning."""
        cols, rows = self.cols, self.rows
        colour = mix(self.tint(WHITE), ASHFALL, self.ashMix)
        clock = self.clock
        for flake in self.flakes[: int(len(self.flakes) * min(1.0, self.amount))]:
            x = int(flake[0] + math.sin(flake[3] + clock * 0.8) * 1.5)
            y = int(flake[1])
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = flake[4]
                fgs[y][x] = colour

    def features(self):
        return [(Summit, "draw_sun"), (Summit, "draw_glints"), (Summit, "draw_plume"), (Summit, "draw_lava"), (Summit, "draw_teams"), (Summit, "draw_flakes")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        if self.base is None:
            return [[" "] * cols for _ in range(rows)], [[0] * cols for _ in range(rows)], [[0] * cols for _ in range(rows)]
        chars = [row[:] for row in self.base[0]]
        fgs = [row[:] for row in self.base[1]]
        bgs = [row[:] for row in self.base[2]]
        if self.ok:
            self.draw_sky(chars, fgs, bgs)
            self.draw_plume(chars, fgs, bgs)
            self.draw_lava(chars, fgs, bgs)
            self.draw_glints(chars, fgs, bgs)
            self.draw_sparks(chars, fgs, bgs)
            self.draw_teams(chars, fgs, bgs)
        self.draw_flakes(chars, fgs, bgs)

        if self.flash > 0.03:
            k = int(self.flash * 8 + 0.5) / 8.0 * 0.8
            table = {}
            for layer in (fgs, bgs):
                for y, row in enumerate(layer):
                    out = []
                    for c in row:
                        v = table.get(c)
                        if v is None:
                            v = table[c] = mix(c, FLASH, k)
                        out.append(v)
                    layer[y] = out
        if self.fade < 1.0:
            level = int(self.fade * FADE_STEPS)
            table = self.dims.setdefault(level, {})
            if len(table) > 20000:
                table.clear()
            k = level / FADE_STEPS
            for layer in (fgs, bgs):
                for y, row in enumerate(layer):
                    out = []
                    for c in row:
                        v = table.get(c)
                        if v is None:
                            v = table[c] = shade(c, k)
                        out.append(v)
                    layer[y] = out
        if self.shake > 0 and cols > 4:
            shift = int(round(math.sin(self.clock * 47.0) * self.shake))
            if shift:
                for layer in (chars, fgs, bgs):
                    for y, row in enumerate(layer):
                        layer[y] = row[-shift:] + row[:-shift]
        return chars, fgs, bgs

    # ----------------------------------------------------------------- input

    def key(self, key):
        if key in ("e", " "):
            self.erupt()
        elif key == "n":
            if self.base is not None and self.fading is None:
                self.fading = "out"

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows) or not self.ok:
            return
        if button == 1:
            self.slide(col, row, -1 if col < self.peakX else 1)
        elif self.phase == "calm" and len(self.teams) < MAX_TEAMS + 1 and len(self.route) >= 4:
            self.teams.append(Team(self.rng))


SCENE = Summit
