"""Starship: the tower catches the booster and the ship out of the air, stacks them, and they fly again.

A side view of a launch pad on the coast: the open steel tower with its two
"chopstick" arms on a carriage, the launch mount over its flame trench, the
tank farm, the sea. The scene follows one loop of the system, cutting from
camera to camera the way a launch broadcast does:

  descent     the booster falls engines-first, tilted, from the sea side
  landing     landing burn on 13 engines, then 3; it slows to a near hover
              beside the tower, slides sideways between the open arms, the arms
              close round it under its grid fins as it comes in, it settles onto
              them and the engines cut
  caught      it hangs there, flames dying at the base
  lower       the arms set it down on the mount, let go and go up the tower
  entry       the ship meets the air belly-first over the night side, in a
              cushion of glowing plasma
  shipfall    the ship comes down belly-first, flaps out
  shipcatch   three engines light and swing it upright (the flip), it slows on
              two, then one, slides to the tower and is caught below its flaps
  stack       the arms lower the ship onto the booster
  turn        the rest of the day goes by in seconds, and night comes
  load        frost creeps up the tanks as propellant goes in
  count       flame deflector water, engines lighting in rings, liftoff
  ascent      it clears the tower and pitches downrange; sky darkens
  staging     most booster engines cut, the ship lights while still attached
              and pulls away; the booster flips
  boostback   13 engines push it back toward the pad
  coast       it turns engines-down and falls, and the loop begins again

A loop is also a day. The launch is before dawn, so the flames light the pad and
the clouds of steam from inside; from the edge of space the sun comes up over
the curve of the Earth; the booster is caught at sunrise, the ship in the
morning. All of it comes from one number, the height of the sun (DAY, Light).

The lengths, the event times on the clock and the order of each manoeuvre are
those of the real flights (72 m booster, 52 m ship, 146 m tower; landing burn
to catch 24 seconds; flip to catch 18 seconds). The landing, both catches and
the first ten seconds of the climb run in real time; the long stretches between
are compressed, and the clock runs fast through them. Catching the ship while
the booster stands on the mount, and flying the pair again the next day, is the
planned quick turnaround, not yet something that has been flown that way. Speed
and altitude are approximate.

Along the bottom runs the strip of telemetry a launch broadcast shows: for the
booster on the left and the ship on the right, the engines that are lit, speed,
altitude, the propellant left and which way the craft is leaning, with the
mission clock between them. Where the host can draw graphics() (the Windows
screensaver) it is drawn in pixels over a darkened band, and soft light is laid
over the sun, the flames and the lamps; in a terminal the same figures are
written in characters at the top left. The ship's figures while it is out of
sight, and the propellant levels, are a plausible sketch, not data.

Left click sends up gulls, right click a puff of vapour, n or space skips to the
next step, t hides the telemetry.
"""

import math
import random

from engine import Scene, mix, rgb, shade

TAU = math.tau
WANT_ROWS = 120  # this scene asks the screensaver for a finer grid than the usual 54 rows
# the cameras: metres of height each shows between the ground line and the top of the picture
WIDE = 176.0
NEAR = 112.0
BASE = 60.0
TALL = 262.0
CHASE = 150.0
ENTRY = 104.0
PUFFS = 150  # the most clouds of steam at once

# the hardware, in metres
BOOSTER_LEN = 72.0
SHIP_LEN = 52.0
RADIUS = 4.5
TOWER_TOP = 146.0
TOWER_LEFT = 20.0
TOWER_WIDE = 12.0
ARM_LEN = 36.0
DECK_TOP = 18.0  # top of the launch mount
BOOSTER_PIN = 61.5  # the catch points just under the grid fins, above the booster's base
SHIP_PIN = 33.0  # the catch points below the forward flaps, above the ship's base
QD_HEIGHT = DECK_TOP + BOOSTER_LEN + 3.0  # the arm that feeds the ship
MASTS = (-52.0, 61.0)
MAST_TOP = 44.0

# heights of a craft's middle
BOOSTER_ON_MOUNT = DECK_TOP + BOOSTER_LEN / 2
BOOSTER_CAUGHT = BOOSTER_ON_MOUNT + 28.0  # it is caught well clear of the mount
SHIP_STACKED = DECK_TOP + BOOSTER_LEN + SHIP_LEN / 2
SHIP_CAUGHT = SHIP_STACKED + 15.0

# speed of fall through the two landing burns, metres a second against seconds
BOOSTER_FALL = [(0, 340), (5.5, 40), (12, 12), (19, 4), (23, 1.5), (24, 0)]
SHIP_FALL = [(0, 80), (4, 45), (9, 15), (14, 4), (17, 1.5), (18, 0)]
# the far part of the flight for the readout: clock, altitude in metres, speed in metres a second
FLIGHT = [(12, 250, 50), (30, 2300, 180), (62, 11500, 420), (100, 30000, 800), (155, 64000, 1480), (165, 70000, 1440), (221, 96000, 380), (250, 100000, 300), (320, 45000, 1150), (350, 18000, 800), (381, 4372, 340)]

# the ship's own flight on toward orbit after staging, for its side of the telemetry
SHIP_FLIGHT = FLIGHT[:5] + [(165, 71000, 1560), (221, 92000, 1950), (300, 112000, 2900), (381, 130000, 4100), (436, 138000, 5100), (530, 150000, 7300)]
SHIP_HEIGHT = [(c, a) for c, a, _ in SHIP_FLIGHT]
SHIP_SPEED = [(c, v) for c, _, v in SHIP_FLIGHT]
# and its way down from the plasma to the clouds, the same three figures as FLIGHT
SHIP_DOWN = [(2841, 67000, 6870), (3300, 61000, 5000), (3540, 50000, 2700), (3700, 36000, 900), (3780, 20000, 330), (3840, 7870, 150), (3880, 3470, 95), (3908, 1227.5, 80)]
DOWN_HEIGHT = [(c, a) for c, a, _ in SHIP_DOWN]
DOWN_SPEED = [(c, v) for c, _, v in SHIP_DOWN]
GLIDE_FALL = [(0, 500), (8, 300), (12, 80)]  # how fast the camera falls with it, metres a second against seconds
SHIP_LEAN = [(165, -40), (300, -70), (436, -84)]  # degrees, as it pitches over to gather speed
# share of the propellant left, against the clock
BOOSTER_FUEL = [(2, 1.0), (155, 0.2), (165, 0.19), (221, 0.07), (390, 0.065), (395.5, 0.04), (414, 0.02)]
SHIP_FUEL = [(157, 1.0), (530, 0.05)]

PHASES = ("descent", "landing", "caught", "lower", "entry", "glide", "shipfall", "shipcatch", "stack", "turn", "load", "count", "ascent", "staging", "boostback", "coast")
SECONDS = {"descent": 9.0, "landing": 24.0, "caught": 7.0, "lower": 15.0, "entry": 11.0, "glide": 12.0, "shipfall": 8.0, "shipcatch": 18.0, "stack": 10.0, "turn": 9.0, "load": 13.0, "count": 17.0, "ascent": 23.0, "staging": 9.0, "boostback": 8.0, "coast": 6.0}

DAY_TOP = rgb(44, 100, 184)
DAY_LOW = rgb(166, 204, 236)
SPACE = rgb(3, 4, 10)
WHITE = rgb(250, 250, 252)
TILE = rgb(30, 32, 40)
FLAP = rgb(44, 46, 56)
SKIRT = rgb(72, 74, 84)
NOZZLE = rgb(36, 36, 42)
FIN_DARK = rgb(44, 47, 56)
FIN_LIGHT = rgb(122, 128, 140)
VENT = rgb(32, 34, 40)
TOWER = rgb(64, 68, 78)
ARM_NEAR = rgb(58, 62, 72)
ARM_FAR = rgb(92, 98, 110)
RAIL = rgb(206, 210, 216)
DECK = rgb(98, 102, 110)
DECK_LIT = rgb(146, 150, 158)
CONCRETE = rgb(158, 156, 150)
CAVITY = rgb(34, 36, 42)
WEDGE = rgb(78, 78, 84)
APRON = rgb(166, 164, 158)
SAND = rgb(214, 198, 158)
SCRUB = rgb(104, 118, 78)
SEA = rgb(30, 78, 118)
LAND = rgb(96, 112, 82)
TOWN = rgb(255, 196, 116)
HAZE = rgb(156, 176, 198)
WATER = rgb(214, 234, 248)
MOON = rgb(236, 232, 216)
GULL = rgb(240, 240, 240)
TEXT = rgb(226, 232, 240)
DIM = rgb(128, 142, 164)
LIT = rgb(255, 214, 120)
LAMP, RED = rgb(255, 232, 186), rgb(255, 70, 56)
# where lights burn at night, metres across and up, and in what colour
LAMPS = (
    [(TOWER_LEFT + 0.7, y, LAMP) for y in (20, 44, 68, 92, 116, 140)]
    + [(TOWER_LEFT + 6.0, TOWER_TOP + 13.5, RED), (TOWER_LEFT + 11, TOWER_TOP + 3.0, RED)]
    + [(x, MAST_TOP + 0.6, WHITE) for m in MASTS for x in (m - 1.6, m, m + 1.6)]
    + [(-11.5, 15.0, LAMP), (11.5, 15.0, LAMP), (48, 4.0, LAMP), (53, 4.0, LAMP), (-31, 8.0, LAMP)]
    + [(72 + 11.6 * i, 5.0, LAMP) for i in range(6)]
    + [(153 + 3.4 * i, 5.0 + 5.0 * (i * 7 % 4), LAMP) for i in range(15)]
    + [(212, 119, RED), (212, 60, RED)]
)

# the telemetry strip
BAND = 0.15  # share of the screen's height
BAND_SHADE = 0x9E060A12  # what darkens the picture under it; colours for graphics() are 0xAARRGGBB
BRIGHT = 0xF5FFFFFF  # colours for graphics() are 0xAARRGGBB
FAINT = 0x6CFFFFFF
ZERO = 0x3CFFFFFF
SOFT = 0xA8FFFFFF
TRACK = 0x2CFFFFFF  # lighter than the strip, so an empty tank still shows against a night sky
HORIZON = 0x80FFFFFF
HORIZON_FAINT = 0x40FFFFFF
# outlines for the two small pictures that show how each craft leans: metres across, metres up from the base
BOOSTER_SHAPE = [(-4.5, 0), (-4.5, 62.5), (-9.5, 62.5), (-9.5, 66.5), (-4.5, 66.5), (-4.5, 72), (4.5, 72), (4.5, 66.5), (9.5, 66.5), (9.5, 62.5), (4.5, 62.5), (4.5, 0)]
SHIP_SIDE = [(4.5, 0), (4.5, 1.5), (8.8, 1.5), (8.8, 8.5), (4.5, 14), (4.5, 33.5), (7.4, 35), (6.6, 40.5), (4.2, 43), (3.4, 46), (2.0, 49.5)]
SHIP_SHAPE = [(-r, s) for r, s in SHIP_SIDE] + [(0, 52)] + SHIP_SIDE[::-1]


def ramp(stops, count):
    """Return `count` colours running through the colour stops in order."""
    out = []
    for i in range(count):
        at = i / (count - 1) * (len(stops) - 1)
        j = min(len(stops) - 2, int(at))
        out.append(mix(stops[j], stops[j + 1], at - j))
    return out


HEATS = 24  # steps from the faint edge of a flame to its white heart
FLAME = ramp([rgb(96, 44, 70), rgb(168, 66, 58), rgb(232, 104, 48), rgb(255, 158, 70), rgb(255, 208, 130), rgb(255, 240, 206), rgb(255, 252, 244)], HEATS)
VACUUM = ramp([rgb(56, 74, 140), rgb(110, 132, 206), rgb(168, 186, 240), rgb(222, 226, 252), rgb(255, 236, 214), rgb(255, 252, 246)], HEATS)
PLASMA = ramp([rgb(48, 18, 74), rgb(120, 34, 118), rgb(206, 62, 134), rgb(250, 116, 112), rgb(255, 186, 142), rgb(255, 242, 228)], HEATS)

# The light of a day by the sun's height in degrees: the sky at the horizon, low, halfway and overhead; how much
# red, green and blue reaches things; and a cloud's lit and shaded side.
DAY = [
    (-20, (22, 32, 58), (12, 20, 44), (7, 11, 28), (3, 5, 15), (0.13, 0.16, 0.25), (60, 70, 104), (16, 21, 38)),
    (-11, (92, 66, 92), (40, 46, 92), (14, 26, 66), (6, 11, 34), (0.19, 0.22, 0.34), (120, 98, 128), (32, 36, 66)),
    (-7, (214, 116, 78), (110, 80, 116), (32, 48, 104), (11, 20, 56), (0.28, 0.29, 0.42), (206, 132, 124), (60, 56, 92)),
    (-2, (255, 164, 88), (206, 136, 130), (74, 92, 154), (24, 46, 104), (0.56, 0.48, 0.55), (255, 170, 122), (112, 92, 128)),
    (3, (255, 214, 140), (246, 188, 142), (118, 146, 194), (42, 84, 158), (1.06, 0.92, 0.78), (255, 226, 178), (168, 134, 150)),
    (10, (248, 226, 186), (190, 206, 216), (96, 150, 210), (38, 90, 176), (1.02, 0.95, 0.86), (255, 246, 226), (166, 172, 194)),
    (24, (206, 226, 238), (156, 198, 230), (74, 138, 212), (30, 84, 172), (1.03, 1.02, 1.0), (255, 255, 252), (172, 188, 210)),
]


class Light:
    """The state of the sky for one height of the sun."""

    def __init__(self, sun):
        sun = max(DAY[0][0], min(DAY[-1][0], sun))
        for a, b in zip(DAY, DAY[1:]):
            if sun <= b[0]:
                break
        k = (sun - a[0]) / (b[0] - a[0])
        parts = [tuple(u + (v - u) * k for u, v in zip(p, q)) for p, q in zip(a[1:], b[1:])]
        self.edge, self.low, self.high, self.top = (rgb(*p) for p in parts[:4])
        self.on = parts[4]
        self.lit, self.shade = rgb(*parts[5]), rgb(*parts[6])
        self.dark = max(0.0, min(1.0, (1.0 - sun) / 9.0))
        self.glow = max(0.0, min(1.0, (sun + 16.0) / 9.0)) * max(0.25, min(1.0, 1.3 - sun / 16.0))  # of the sky round the sun


class Grade(dict):
    """A thing's own colour -> the colour it has in this light, with a flame `fire` strong playing on it."""

    def __init__(self, on, fire):
        super().__init__()
        self.r, self.g, self.b = on[0] + fire, on[1] + 0.58 * fire, on[2] + 0.27 * fire
        self.extra = 16.0 * fire

    def __missing__(self, c):
        light = ((c >> 16) * self.r + self.extra, ((c >> 8) & 255) * self.g + self.extra * 0.55, (c & 255) * self.b + self.extra * 0.2)
        most = max(light)
        if most > 190.0:  # like film, the brightest tones run together instead of burning out, and keep their hue
            k = (190.0 + 65.0 * (1.0 - math.exp((190.0 - most) / 85.0))) / most
            light = [v * k for v in light]
        value = self[c] = rgb(*light)
        return value


def along(keys, t):
    """Value at t along [(time, value), ...], straight between the points."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return keys[-1][1]


def covered(keys, t):
    """Distance covered by time t at the speeds in [(time, speed), ...]."""
    total = 0.0
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t0:
            break
        end = min(t, t1)
        v = v0 + (v1 - v0) * (end - t0) / (t1 - t0)
        total += (v0 + v) / 2.0 * (end - t0)
    return total


def smooth(x):
    """0..1 with a gentle start and stop."""
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


BOOSTER_DROP = covered(BOOSTER_FALL, 24.0)
SHIP_DROP = covered(SHIP_FALL, 18.0)
GLIDE_END = SHIP_CAUGHT + SHIP_DROP + 80.0 * SECONDS["shipfall"]  # the height where the last of the fall begins
GLIDE_TOP = GLIDE_END + covered(GLIDE_FALL, SECONDS["glide"])
GLIDE_X = 202.0


def cloth(size, cells, seed):
    """A size x size table of soft noise, 0..1, that repeats in both directions."""
    rng = random.Random(seed)
    grid = [[rng.random() for _ in range(cells)] for _ in range(cells)]
    weave = []
    for i in range(size):
        at = i * cells / size
        j = int(at)
        weave.append((j, (j + 1) % cells, smooth(at - j)))
    out = []
    for a, b, k in weave:
        row = [grid[a][c] * (1 - k) + grid[b][c] * k for c in range(cells)]
        out.append([row[c] * (1 - m) + row[d] * m for c, d, m in weave])
    return out


NOISE = cloth(64, 16, 3)
FINE = cloth(64, 32, 8)


def rings(groups):
    """Places for engines drawn as rings of dots: [(count, half-width, half-height, turn)] -> [(dx, dy)], no two alike."""
    spots = []
    for count, rx, ry, turn in groups:
        for i in range(count):
            a = TAU * i / count + turn
            spots.append((int(round(rx * math.cos(a))), int(round(ry * math.sin(a)))))
    return spots


# the booster's 33 engines: 3 in the middle, a ring of 10, a ring of 20; the ship's 3 and 3
BOOSTER_ENGINES = rings(((3, 2, 1, TAU / 4), (10, 6, 2.6, 0.31), (20, 11, 4.6, 0.16)))
SHIP_ENGINES = rings(((3, 2, 1, TAU / 4), (3, 6, 2.4, -TAU / 4)))


def dots(groups):
    """The same engines for graphics(): [(count, distance out, radius, turn)] -> [(dx, dy, radius)], in strip heights."""
    return [(out * math.cos(TAU * i / count + turn), out * math.sin(TAU * i / count + turn), size) for count, out, size, turn in groups for i in range(count)]


BOOSTER_DOTS = dots(((3, 0.063, 0.04, TAU / 4), (10, 0.187, 0.04, 0.31), (20, 0.306, 0.04, 0.16)))
SHIP_DOTS = dots(((3, 0.078, 0.06, TAU / 4), (3, 0.27, 0.124, -TAU / 4)))


# ------------------------------------------------------------------- the craft

# A craft is looked up cell by cell in a picture of itself, laid out flat: TEX_S samples to a metre along it from
# TEX_LOW below its base, TEX_R samples to a metre across from TEX_HALF to one side of its middle to the other.
TEX_S, TEX_R, TEX_LOW, TEX_HALF = 2.0, 4.0, 2.0, 11.0
STEELS = ramp([rgb(52, 58, 72), rgb(84, 92, 108), rgb(124, 132, 146), rgb(166, 172, 183), rgb(206, 210, 217), rgb(255, 255, 255), rgb(234, 238, 242), rgb(190, 197, 206)], 24)
FROSTS = ramp([rgb(138, 154, 180), rgb(182, 196, 216), rgb(216, 226, 238), rgb(240, 245, 250), rgb(255, 255, 255), rgb(248, 251, 255)], 24)


def grain(a, b):
    """A fixed random number, 0..1, for a pair of whole numbers."""
    n = (a * 374761393 + b * 668265263) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 1023) / 1023.0


def steel(s, r, radius, frosted):
    """Bare steel round a barrel: dark at the far edge, a bright band toward the light, a seam at every ring of plate."""
    n = max(-1.0, min(1.0, r / radius))
    tone = (FROSTS if frosted else STEELS)[int((n + 1.0) * 11.99)]
    plate = int(s / 1.83)
    k = 0.97 + 0.04 * grain(plate, 3) + (0.05 * grain(int(s * 2), int(r * 3)) if frosted else 0.0)
    if s - plate * 1.83 < 0.5:
        k *= 0.93 if not frosted else 0.97
    return shade(tone, k)


def booster_at(s, r, frosted):
    """Colour of the booster s metres up from its base and r metres across (positive toward the light), or None."""
    a = abs(r)
    if s < -1.6 or s > BOOSTER_LEN:
        return None
    if s < 0:  # the bells of the outer engines
        return (NOZZLE if int(a * 1.25 + 0.5) % 2 else rgb(84, 80, 84)) if a < RADIUS * 0.94 else None
    if BOOSTER_LEN - 9.8 < s < BOOSTER_LEN - 5.4:  # the grid fins: one each side, one toward the viewer
        if a < 2.1:
            return FIN_LIGHT if a > 1.8 or int(a * 2.2 + 0.5) % 2 == int(s * 1.1) % 2 else FIN_DARK
        if RADIUS < a <= RADIUS + 5.2:
            return FIN_LIGHT if a > RADIUS + 4.8 or int(a * 1.1) % 2 == int(s * 1.1) % 2 else FIN_DARK
    if a > RADIUS:
        if 4 < s < 27 and a < RADIUS + 0.7:  # the strakes over the gas bottles
            return rgb(76, 80, 90)
        if BOOSTER_LEN - 11.4 < s < BOOSTER_LEN - 10.4 and a < RADIUS + 1.3:  # the pins it hangs by
            return rgb(58, 60, 68)
        return None
    if s < 2.6:
        return shade(SKIRT, 0.8 + 0.5 * (r / RADIUS + 1) / 2 + (0.12 if int(r * 1.5 + 20) % 2 else 0))
    if s > BOOSTER_LEN - 3.2:  # the vented ring the ship's engines fire through
        return VENT if int(r * 1.7 + 50) % 3 == 0 and s < BOOSTER_LEN - 0.6 else shade(steel(s, r, RADIUS, False), 0.82)
    colour = steel(s, r, RADIUS, frosted)
    if 4 < s < 27 and 2.4 < a < 3.1:
        return shade(colour, 0.66)
    if -0.9 < r < -0.4:  # the run of cables and pipes
        return shade(colour, 0.78)
    if not frosted and s < 20:  # soot from the engines
        colour = mix(colour, rgb(74, 66, 62), max(0.0, 0.42 - s / 48.0))
    return colour


def ship_at(s, r, frosted, flap):
    """Colour of the ship s metres up from its base and r metres across (positive is the tiled belly), or None."""
    if s < -1.4 or s > SHIP_LEN:
        return None
    if s < 0:
        return NOZZLE if abs(r) < RADIUS * 0.8 and int(abs(r) * 1.1 + 0.4) % 2 == 0 else None
    body = RADIUS
    if s > SHIP_LEN - 15:
        body = RADIUS * (1.0 - ((s - (SHIP_LEN - 15)) / 15.0) ** 1.9)
    # the flaps on the near side, raised toward the back
    for low, high, out, taper in ((33.5, 43.5, 0.8 + 2.6 * flap, 0.55), (1.5, 14.0, 1.2 + 3.4 * flap, 0.35)):
        if low < s < high:
            edge = -(RADIUS + out) * (1.0 - taper * (s - low) / (high - low))
            if edge < r < 0.8:
                if r < edge + 0.6 or s < low + 0.7:
                    return rgb(96, 100, 112)
                return shade(FLAP, 0.9 + 0.25 * grain(int(s * 1.4), int(r * 2.2)))
    if abs(r) > body:
        return None
    if r > 0.9:  # tiles
        k = 0.84 + 0.4 * grain(int(s * 1.7), int(r * 1.7 + (int(s * 1.7) % 2) * 0.5))
        if r > body - 0.7:
            k += 0.5
        return shade(TILE, k)
    if 0.4 < r <= 0.9:  # their ragged edge
        return TILE if grain(int(s * 1.1), 9) > 0.45 else shade(steel(s, r, body, frosted), 0.7)
    if s > SHIP_LEN - 15 and s < SHIP_LEN - 13.4:
        return shade(steel(s, r, body, frosted), 0.82)
    if s < 1.4:
        return shade(SKIRT, 1.0 + 0.3 * r / RADIUS)
    return steel(s, r * 0.8 + 1.4, body, frosted)


PICTURES = {}


def picture(kind, frosted, flap=0):
    """The flat picture of a craft, made once: rows of colours (None where there is nothing), from the base up."""
    key = (kind, frosted, flap)
    rows = PICTURES.get(key)
    if rows is None:
        long = int(((BOOSTER_LEN if kind == "booster" else SHIP_LEN) + TEX_LOW + 1) * TEX_S)
        spots = [((i + 0.5) / TEX_R - TEX_HALF) for i in range(int(2 * TEX_HALF * TEX_R))]
        rows = PICTURES[key] = []
        for j in range(long):
            s = (j + 0.5) / TEX_S - TEX_LOW
            rows.append([booster_at(s, r, frosted) if kind == "booster" else ship_at(s, r, frosted, flap / 3.0) for r in spots])
    return rows


# --------------------------------------------------------------- cloud and smoke

BILLOW = 44  # cells across the picture a puff is scaled from
BILLOWS = {}


def billow(kind, way):
    """The picture of one puff: codes 8 * sunlight (0..7) + firelight (0..7), None outside.
    way: the fire lies to the left (-1), below (0) or to the right (1)."""
    key = (kind, way)
    rows = BILLOWS.get(key)
    if rows is None:
        rng = random.Random(40 + kind)
        balls = [(0.0, 0.0, 0.72, 0.0)]
        for ring, count, sizes in ((0.6, 11, (0.24, 0.36)), (0.33, 7, (0.26, 0.38))):
            for i in range(count):
                a = TAU * (i + rng.uniform(-0.35, 0.35)) / count
                out = ring * rng.uniform(0.86, 1.08)
                balls.append((out * math.cos(a), out * math.sin(a), rng.uniform(*sizes), 0.5 * (1.0 - ring)))
        sun = (-0.5, 0.68, 0.54)
        fire = {-1: (-0.8, -0.45, 0.4), 0: (0.0, -0.88, 0.47), 1: (0.8, -0.45, 0.4)}[way]
        rows = BILLOWS[key] = []
        for j in range(BILLOW):
            y = 1.0 - (j + 0.5) / BILLOW * 2.0
            row = []
            for i in range(BILLOW):
                x = (i + 0.5) / BILLOW * 2.0 - 1.0
                nx = ny = nz = total = 0.0
                for bx, by, size, lift in balls:
                    dx, dy = x - bx, y - by
                    rest = size * size - dx * dx - dy * dy
                    if rest > 0:  # the heaps run into one another instead of meeting at an edge
                        z = math.sqrt(rest)
                        w = math.exp(9.0 * (z + lift))
                        nx, ny, nz, total = nx + w * dx / size, ny + w * dy / size, nz + w * z / size, total + w
                if total == 0.0:
                    row.append(None)
                    continue
                round_ = math.sqrt(max(0.0, 1.0 - 0.9 * (x * x + y * y)))
                nx, ny, nz = 0.55 * nx / total + 0.45 * x, 0.55 * ny / total + 0.45 * y, 0.55 * nz / total + 0.45 * round_
                a = 0.16 + 0.84 * max(0.0, nx * sun[0] + ny * sun[1] + nz * sun[2])
                b = max(0.0, nx * fire[0] + ny * fire[1] + nz * fire[2])
                row.append(8 * min(7, int(a * 8.4)) + min(7, int(b * 8.6)))
            rows.append(row)
    return rows


def cut(rows, rx, ry):
    """Scale such a picture to rx, ry cells either way: [(row, first column, codes)] about its middle."""
    size = len(rows)
    wide, tall = 2 * rx + 1, 2 * ry + 1
    pick = [int((i + 0.5) * size / wide) for i in range(wide)]
    out = []
    for j in range(tall):
        source = rows[int((j + 0.5) * size / tall)]
        codes = [source[i] for i in pick]
        a, b = 0, wide
        while a < b and codes[a] is None:
            a += 1
        while b > a and codes[b - 1] is None:
            b -= 1
        if a < b:
            out.append((j - ry, a - rx, [0 if c is None else c for c in codes[a:b]]))
    return out


def cumulus(rng, wide, tall):
    """A heaped cloud with a flat foot, wide x tall cells: [(row, first column, tones 0..9)] from its foot up."""
    deep = [[None] * wide for _ in range(tall)]
    heads = [(rng.uniform(-0.55, 0.55), rng.uniform(0.6, 1.0)) for _ in range(3)]  # where it towers up
    for i in range(16 + wide // 3):
        at = rng.uniform(-0.93, 0.93)
        top = max(0.22 * (1.0 - at * at) + 0.08, max(h * math.exp(-(((at - x) / 0.3) ** 2)) for x, h in heads) * (1.0 - at ** 4))
        ry = max(0.8, tall * rng.uniform(0.13, 0.24) * (0.5 + 0.5 * top))
        rx = max(1.2, ry * rng.uniform(2.2, 3.0))
        bx, by = (at + 1.0) * wide / 2.0, max(0.0, min(tall - ry, rng.random() ** 0.6 * top * tall - ry * 0.6))
        lift = rng.uniform(0.0, 0.5)
        for j in range(max(0, int(by - ry)), min(tall, int(by + ry) + 2)):
            dy = (j + 0.5 - by) / ry
            if dy * dy >= 1.0:
                continue
            half = rx * math.sqrt(1.0 - dy * dy)
            row = deep[j]
            for c in range(max(0, int(bx - half)), min(wide, int(bx + half) + 1)):
                dx = (c + 0.5 - bx) / rx
                z = 1.0 - dx * dx - dy * dy
                if z > 0 and (row[c] is None or z + lift > row[c][0]):
                    row[c] = (z + lift, 0.5 * dy - 0.3 * dx)
    out = []
    for j, row in enumerate(deep):
        codes = [None if cell is None else max(0, min(9, int(1.2 + 6.4 * j / tall + 3.4 * cell[1] + 1.5 * grain(c, j)))) for c, cell in enumerate(row)]
        start = None
        for c in range(wide + 1):  # the sky shows between two heads; a chink of a cell or two is closed
            if c < wide and codes[c] is not None:
                if start is None:
                    start = c
                end = c + 1
            elif start is not None and (c == wide or c - end >= 2):
                out.append((-j, start - wide // 2, [int(1 + 6 * j / tall) if code is None else code for code in codes[start:end]]))
                start = None
    return out


def reach_of(points, y):
    """Where the horizontal line at y crosses a convex outline: (leftmost, rightmost), or None."""
    low = high = None
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        if (y0 <= y) != (y1 <= y):
            x = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
            if low is None:
                low = high = x
            elif x < low:
                low = x
            elif x > high:
                high = x
    return None if low is None else (low, high)


class Craft:
    """The booster or the ship: where its middle is, how it leans, what is burning."""

    def __init__(self, kind):
        self.kind = kind
        self.length = BOOSTER_LEN if kind == "booster" else SHIP_LEN
        self.x = 0.0
        self.y = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0  # radians from upright; negative leans left, toward the sea
        self.lit = 0  # engines burning
        self.burn = 0.0  # how full the flame is, 0..1, following `lit`
        self.wide = 0.0  # width of the flame in metres, following `lit`
        self.seen = False
        self.frost = 0.0
        self.flap = 0.3
        # what its side of the telemetry says
        self.speed = 0.0
        self.alt = 0.0
        self.lox = 0.0
        self.ch4 = 0.0
        self.firing = 0
        self.lean = 0.0
        self.live = False

    def base(self):
        half = self.length / 2.0
        return self.x - math.sin(self.angle) * half, self.y - math.cos(self.angle) * half


class Starship(Scene):
    name = "starship"
    keys = "click gulls  rclick vapour  n next step  t telemetry"
    wantRows = WANT_ROWS
    wantSeconds = sum(SECONDS.values())  # one whole loop

    def __init__(self, rng):
        super().__init__(rng)
        self.clock = 0.0
        self.ok = False
        self.booster = Craft("booster")
        self.ship = Craft("ship")
        self.telemetry = True
        self.pixels = False  # the host draws graphics(), and the picture is large enough for the strip
        self.bandRows = 0
        self.joined = False
        # the camera: metres it shows between the ground line and the top, and where it stands
        self.view = 0.0
        self.fitted = None
        self.shotNow = None
        self.pads = {}
        self.mr = self.mc = 1.0
        self.camXraw = self.camYraw = self.camX = self.camY = 0.0
        self.shiftCols = self.shiftRows = 0
        self.flow = (0.0, 0.0)
        self.cut = True
        self.travel = 0.0
        self.shake = 0.0
        self.jolt = (0, 0)
        # the light
        self.sun = 3.0  # degrees above the horizon, at the pad
        self.sunAt = 0.18  # across the picture
        self.lightKey = None
        self.light = Light(3.0)
        self.grades = []  # for the pad, for a craft standing in the floodlights, and for one in flight
        self.floodlit = []
        self.free = []
        self.smokes = {}
        self.fires = []
        self.backKey = ()
        self.runs, self.lines = {}, {}  # of the far view: how the curve cuts each row, and the rows laid so far
        self.back = []
        self.shapes = {}
        self.coats = {}
        # what moves
        self.puffs = []
        self.bits = []
        self.gulls = []
        self.clouds = []
        self.banks = []
        self.stars = []
        self.armY = BOOSTER_CAUGHT + BOOSTER_PIN - BOOSTER_LEN / 2
        self.spread = 1.0
        self.qd = 0.0
        self.deluge = False
        self.fire = 0.0
        self.hot = 0.0
        self.plasma = 0.0
        self.flash = 0.0
        self.alt = 0.0
        self.speed = 0.0
        self.count = None
        self.label = ""
        self.follow = self.booster
        self.phase = "coast"
        self.t = 0.0
        self.rise = 0.0
        self.enter("descent")
        self.step_phase(0.0)

    # ---------------------------------------------------------------- layout

    def resize(self, cols, rows):
        if (cols, rows, self.cell) == self.fitted:
            return
        self.cols, self.rows = cols, rows
        self.fitted = (cols, rows, self.cell)
        self.ok = cols >= 40 and rows >= 16
        self.pads, self.view = {}, 0.0
        if not self.ok:
            return
        self.pixels = bool(self.cell) and cols >= 70 and rows >= 24 and cols * self.cell[0] >= 640 and rows * self.cell[1] >= 360
        self.bandRows = max(5, int(rows * BAND + 0.5))
        # the ground shows above the strip of telemetry, so the strip never hides the launch mount
        self.groundRow = rows - (self.bandRows + max(3, rows // 17) if self.pixels else max(2, rows // 10))
        self.aspect = self.cell[0] / self.cell[1] if self.cell else 0.5
        self.origin = int(cols * 0.56)  # the column of the launch mount when the camera is home
        rng = random.Random(7)
        self.stars = [(rng.randrange(cols), int(self.groundRow * rng.random() ** 1.2), rng.uniform(0, TAU), rng.random() ** 2) for _ in range(cols * rows // 130)]
        # clouds: heaps standing over the horizon, and larger ones that go by when the camera flies
        scale = rows / 120.0
        self.banks = []
        for i in range(11):
            far = rng.random() ** 1.6
            wide = max(5, int((26 + 74 * far * rng.uniform(0.6, 1.0)) * scale * 0.5 / self.aspect))
            tall = max(2, int((3 + 13 * far * rng.uniform(0.6, 1.0)) * scale))
            self.banks.append([(i + rng.uniform(0.1, 0.9)) * cols / 11, 2 + (rows * 0.3) * far, cumulus(rng, wide, tall), 0.3 + 0.7 * far])
        self.clouds = []
        for i in range(8):
            near = rng.random()
            wide = max(8, int((50 + 100 * near) * scale * 0.5 / self.aspect))
            tall = max(3, int((9 + 17 * near) * scale))
            self.clouds.append([rng.uniform(0, cols), rng.uniform(0, rows), cumulus(rng, wide, tall), 0.45 + 0.55 * near, wide, tall])
        self.lay_earth(rng)
        self.shapes, self.coats, self.smokes = {}, {}, {}
        self.lightKey, self.backKey = None, ()
        self.cut = True
        for kind in range(3):
            for way in (-1, 0, 1):
                billow(kind, way)
        for kind, frosted, flap in (("booster", False, 0), ("booster", True, 0), ("ship", False, 1), ("ship", True, 1), ("ship", False, 2), ("ship", False, 3)):
            picture(kind, frosted, flap)
        for view in (NEAR, BASE, TALL, WIDE):
            self.set_view(view)
            self.pads[view] = self.build_pad()
        self.track(0.0)
        self.set_light()

    def set_view(self, view):
        """Show `view` metres of height above the ground line."""
        self.view = view
        self.mr = view / self.groundRow  # metres to a row
        self.mc = self.mr * self.aspect  # and to a column

    def lay_earth(self, rng):
        """The surface seen from high up, as rows of codes running down from the horizon: 0-3 sea, 4-6 land, 7 shore,
        8-10 thin to thick cloud, 11 town."""
        cols = self.cols
        self.earth = []
        broad, fine = cloth(64, 8, 21), cloth(64, 32, 22)
        wide = cols + 64
        for d in range(self.rows):
            v = 9.0 * math.log(1.0 + d * 0.16) * 120.0 / max(60, self.rows)
            shore = 0.44 + 0.05 * math.sin(v * 0.9) + 0.02 * math.sin(v * 3.1)
            swirl, small, slow = broad[int(v * 2.1) & 63], fine[int(v * 5.3) & 63], broad[int(v * 1.3 + 30) & 63]
            row = []
            stretch = 150.0 / cols
            for c in range(wide):
                at = c * stretch
                heap = 0.62 * swirl[int(at + v) & 63] + 0.38 * small[int(at * 1.7) & 63]
                x = c / cols
                if heap > 0.56:
                    code = 10 if heap > 0.7 else 9 if heap > 0.63 else 8
                elif x < shore:
                    code = int(small[int(at * 3.1) & 63] * 3.99)
                elif x < shore + 0.012:
                    code = 7
                elif rng.random() < 0.7 * max(0.0, slow[int(at * 0.8) & 63] - 0.6) * min(1.0, 0.3 + d * 0.05):
                    code = 11
                else:
                    code = 4 + int(slow[int(at * 1.3) & 63] * 2.99)
                row.append(code)
            self.earth.append(row)

    def build_pad(self):
        """Draw everything on the ground that stands still, and keep it as short runs of cells for each row."""
        cols = self.cols
        margin = cols // 4
        wide = cols + 2 * margin
        mr, mc = self.mr, self.mc
        ground = max(self.groundRow, int((TOWER_TOP + 16) / mr))  # close cameras need more rows than the screen has
        rows = ground + self.rows - self.groundRow
        zero = margin + self.origin
        pc = [[" "] * wide for _ in range(rows)]
        pf = [[0] * wide for _ in range(rows)]
        pb = [[None] * wide for _ in range(rows)]
        rng = random.Random(11)

        def col(x):
            return zero + int(math.floor(x / mc + 0.5))

        def row(y):
            return ground - int(math.floor(y / mr + 0.5))

        def fill(r, x0, x1, colour):
            a, b = max(0, col(x0)), min(wide, max(col(x1), col(x0) + 1))
            if 0 <= r < rows and a < b:
                pb[r][a:b] = [colour] * (b - a)
                pc[r][a:b] = [" "] * (b - a)

        def box(x0, x1, y0, y1, colour, lit=0.0):
            """A plain block; lit brightens the edge toward the sea and darkens the other."""
            for r in range(row(y1), max(row(y0), row(y1) + 1)):
                fill(r, x0, x1, colour)
                if lit and x1 - x0 > 3 * mc:
                    fill(r, x0, x0 + max(mc, 0.12 * (x1 - x0)), shade(colour, 1 + lit))
                    fill(r, x1 - max(mc, 0.2 * (x1 - x0)), x1, shade(colour, 1 - lit))

        def tank(x0, x1, y0, y1, base, dome):
            """A standing cylinder with a domed top."""
            a, b = col(x0), max(col(x1), col(x0) + 1)
            tones = [shade(base, 0.5 + 0.62 * math.sin(math.pi * min(1.0, 0.2 + 0.8 * (1.0 - (i + 0.5) / (b - a)))) ** 0.8) for i in range(b - a)]
            for r in range(row(y1 + dome), row(y0)):
                y = (ground - r - 0.5) * mr
                inset = 0
                if y > y1:
                    k = min(1.0, (y - y1) / max(0.01, dome))
                    inset = int((b - a) / 2 * (1.0 - math.sqrt(1.0 - k * k)) + 0.5)
                lo, hi = max(0, a + inset), min(wide, b - inset)
                if 0 <= r < rows and lo < hi:
                    line = tones[lo - a : hi - a]
                    if int(y / 5.0) != int((y + mr) / 5.0):
                        line = [shade(c, 0.88) for c in line]
                    pb[r][lo:hi] = line

        def lattice(x0, x1, y0, y1, bay, colour, leg, solid=None):
            """An open steel frame: legs, a beam every `bay` metres and crossed braces, with the sky showing through."""
            for r in range(row(y1), row(y0)):
                y = (ground - r - 0.5) * mr
                if not 0 <= r < rows:
                    continue
                f = (y % bay) / bay
                span = x1 - x0
                if solid is not None:
                    fill(r, x0, x1, solid)
                for at in (x0 + f * span, x1 - f * span):
                    fill(r, at - 0.45, at + 0.45, shade(colour, 0.8))
                if (y % bay) < mr:
                    fill(r, x0, x1, shade(colour, 1.12))
                fill(r, x0, x0 + leg, shade(colour, 1.35))
                fill(r, x1 - leg, x1, shade(colour, 0.82))

        # the ground: beach, scrub and the concrete of the pad; the sea beyond the beach is the far view's
        for r in range(ground, rows):
            depth = (r - ground) / max(1, rows - ground)
            slope = 1.0 + 0.5 * depth
            for c in range(max(0, col(-104.0 * slope)), wide):
                x = (c - zero) * mc / slope
                n = NOISE[(r * 5) & 63][int(c * 0.35) & 63]
                k = grain(c, r)
                if x < -98 + 5 * n:
                    colour = mix(rgb(226, 232, 234), SAND, 0.3 + 0.5 * k)
                elif x < -74 + 8 * n:
                    colour = shade(SAND, 0.92 + 0.1 * k)
                elif -44 < x < 60:
                    colour = shade(APRON, (0.9 if (c // max(2, int(9 / mc))) % 2 else 0.95) + 0.05 * k - 0.12 * depth)
                    if abs(x) < 16 + 10 * n:
                        colour = mix(colour, rgb(84, 78, 74), 0.55)  # scorched
                else:
                    colour = shade(mix(SAND, SCRUB, min(1.0, 0.35 + 0.9 * n)), 0.72 + 0.22 * k)
                pb[r][c] = colour
        # far off: the works where the ships are built, a second tower, all pale with distance
        for x0, x1, h in ((150, 171, 21), (173, 187, 25), (189, 205, 15), (-70, -58, 5), (-57, -50, 7)):
            box(x0, x1, 0, h, mix(HAZE, CONCRETE, 0.45), 0.1)
        lattice(208, 216, 0, 120, 10.0, mix(HAZE, TOWER, 0.5), 1.4)
        box(198, 208, 82, 85, mix(HAZE, TOWER, 0.5))
        # the tank farm, with its pipes, and the water tanks for the flame deflector on the other side
        for i, (h, w) in enumerate(((31, 9), (31, 9), (26, 9), (31, 9), (22, 11), (28, 9))):
            x0 = 68 + i * 11.6
            tank(x0, x0 + w, 3, h, rgb(226, 230, 235), 3.2)
        box(62, 141, 0, 3.4, shade(CONCRETE, 0.8), 0.1)
        for y in (6.0, 9.5):
            box(33, 68, y, y + 0.9, rgb(150, 154, 162))
        for x in (38, 47, 56, 65):
            box(x, x + 0.8, 0, 10.4, rgb(104, 108, 116))
        for x0 in (-41, -34):
            tank(x0, x0 + 6, 0, 13, rgb(188, 196, 206), 1.8)
        box(-28, -11.5, 2.6, 3.6, rgb(132, 138, 148))
        box(42, 58, 0, 5.5, rgb(170, 172, 172), 0.12)
        # masts for the floodlights
        for x in MASTS:
            box(x - 0.5, x + 0.5, 0, MAST_TOP, rgb(92, 96, 104))
            box(x - 2.4, x + 2.4, MAST_TOP - 1, MAST_TOP + 1.6, rgb(120, 124, 132))
        # the launch mount: a deck on two walls over the flame trench, with the wedge that turns the exhaust sideways
        box(-8.5, 8.5, 0, DECK_TOP - 4.5, CAVITY)
        for r in range(row(10.0), row(0)):
            half = max(0.0, (10.5 - (ground - r - 0.5) * mr) * 0.75)
            fill(r, -half, half, WEDGE)
        box(-11.5, -8.5, 0, DECK_TOP - 4.5, shade(CONCRETE, 0.8), 0.12)
        box(8.5, 11.5, 0, DECK_TOP - 4.5, shade(CONCRETE, 0.62), 0.12)
        box(-12.5, 12.5, DECK_TOP - 4.5, DECK_TOP, DECK, 0.16)
        box(-12.5, 12.5, DECK_TOP - mr, DECK_TOP, DECK_LIT)
        for i in range(-5, 6):
            box(i * 2.2 - 0.35, i * 2.2 + 0.35, DECK_TOP - 3.8, DECK_TOP - 1.8, shade(DECK, 0.66))
        # the tower: an open frame with a lift shaft up the middle, a head and a mast
        x0, x1 = TOWER_LEFT, TOWER_LEFT + TOWER_WIDE
        box(x0 - 2, x1 + 3, 0, 6.5, shade(CONCRETE, 0.55), 0.15)
        lattice(x0, x1, 6.5, TOWER_TOP, 12.0, TOWER, 1.5)
        for r in range(row(TOWER_TOP), row(6.5)):
            fill(r, x0 + 6.8, x0 + 8.4, shade(TOWER, 0.78))
        box(x0 - 0.6, x1 + 0.6, TOWER_TOP - 2.4, TOWER_TOP, shade(TOWER, 1.15))
        box(x0 + 1.5, x1 - 2, TOWER_TOP, TOWER_TOP + 4.5, shade(TOWER, 0.95), 0.2)
        box(x0 + 5.4, x0 + 6.6, TOWER_TOP + 4.5, TOWER_TOP + 14, shade(TOWER, 0.9))

        out = []
        for r in range(rows):
            spans = []
            line = pb[r]
            c = 0
            while c < wide:
                if line[c] is None:
                    c += 1
                    continue
                start = c
                while c < wide and line[c] is not None and c - start < 28:
                    c += 1
                spans.append((start - margin, line[start:c], ((start + c) / 2 - zero) * mc))
            out.append(spans)
        return out

    def col_of(self, x):
        return self.origin + int(math.floor((x - self.camX) / self.mc))

    def row_of(self, y):
        return self.groundRow - 1 - int(math.floor((y - self.camY) / self.mr))

    # ----------------------------------------------------------------- script

    def enter(self, phase):
        """Start a step of the loop, with everything where that step expects it."""
        b, s = self.booster, self.ship
        self.phase, self.t = phase, 0.0
        self.follow = b
        self.plasma = 0.0
        pin_b = BOOSTER_PIN - BOOSTER_LEN / 2
        pin_s = SHIP_PIN - SHIP_LEN / 2
        if phase == "descent":
            b.seen, s.seen = True, False
            b.lit, b.frost, s.frost = 0, 0.0, 0.0
            self.armY, self.spread, self.qd = BOOSTER_CAUGHT + pin_b, 1.0, 0.0
            self.deluge, self.fire, self.hot = False, 0.0, 0.0
            self.lift = 0.0
            self.cut = True
        elif phase == "caught":
            b.x, b.y, b.angle, b.lit = 0.0, BOOSTER_CAUGHT, 0.0, 0
            self.armY, self.spread = BOOSTER_CAUGHT + pin_b, 0.0
            self.fire = 1.0
        elif phase in ("entry", "glide", "shipfall"):  # one fall under one camera, so only its start is a cut
            b.x, b.y, b.angle, b.lit = 0.0, BOOSTER_ON_MOUNT, 0.0, 0
            s.seen, s.lit, s.frost = True, 0, 0.0
            s.burn = s.wide = 0.0
            self.armY, self.spread = SHIP_CAUGHT + pin_s, 1.0
            self.deluge, self.fire = False, 0.0
            self.follow = s
            if phase == "entry":
                self.puffs, self.bits = [], []
                self.travel = GLIDE_X - 15400.0  # the ground has this far to go by before its pattern would start over
                self.cut = True
        elif phase == "shipcatch":
            self.follow = s
        elif phase == "stack":
            s.x, s.y, s.angle, s.lit = 0.0, SHIP_CAUGHT, 0.0, 0
            self.armY, self.spread = SHIP_CAUGHT + pin_s, 0.0
            self.follow = s
            self.fire = 0.6
        elif phase in ("turn", "load", "count"):
            b.seen = s.seen = True
            b.x, b.y, b.angle, b.lit = 0.0, BOOSTER_ON_MOUNT, 0.0, 0
            s.x, s.y, s.angle, s.lit = 0.0, SHIP_STACKED, 0.0, 0
            self.armY, self.spread = QD_HEIGHT + 8.0, 1.0
            self.deluge = False
            if phase == "count":
                b.frost = s.frost = 1.0
                self.qd = 1.0
        elif phase == "ascent":
            b.vx = b.vy = 0.0
            b.lit, s.lit = 33, 0
            self.rise = 0.0
        elif phase == "boostback":
            s.seen = False
            b.angle = math.radians(72)
        elif phase == "coast":
            b.lit = 0

    def step_phase(self, dt):
        b, s = self.booster, self.ship
        self.t += dt
        t, phase = self.t, self.phase
        pin_b = BOOSTER_PIN - BOOSTER_LEN / 2
        pin_s = SHIP_PIN - SHIP_LEN / 2
        rad = math.radians
        self.count = None
        self.shake = 0.0
        self.sunAt = 0.18  # over the sea, where it rises
        if phase == "descent":
            b.y = BOOSTER_CAUGHT + BOOSTER_DROP + 340.0 * (9.0 - t)
            b.x = -110.0 - 10.0 * (9.0 - t)
            b.angle = rad(-7 + 0.8 * math.sin(self.clock * 2.3))
            self.count, self.label = 381 + t, "DESCENT"
            self.speed, self.alt = 340.0, b.y - BOOSTER_LEN / 2
            self.sun = 2.4
        elif phase == "landing":
            b.y = BOOSTER_CAUGHT + BOOSTER_DROP - covered(BOOSTER_FALL, t)
            # it aims to one side of the tower, and only slides across once it is nearly stopped
            if t < 13.5:
                b.x = along([(0, -110), (5.5, -62), (12, -38), (13.5, -38)], t)
            else:
                b.x = -38.0 + 38.0 * smooth((t - 13.5) / 6.5)
            b.angle = rad(along([(0, -7), (5.5, -4), (11, 0), (13.5, 0), (15, 3), (17, 0), (19, -3), (20.5, 0)], t))
            b.lit = 0 if t >= 23.7 else 3 if t < 0.35 or t >= 5.5 else 13
            self.spread = 1.0 - smooth((t - 15.5) / 3.5)  # the arms close round it as it slides in, and it settles onto them
            self.deluge = t > 7.0
            self.count = 390 + t
            self.label = "LANDING BURN  13 ENGINES" if t < 5.5 else "LANDING BURN  3 ENGINES" if t < 13.5 else "SLIDE TO THE TOWER" if t < 19 else "CATCH"
            self.speed, self.alt = along(BOOSTER_FALL, t), b.y - BOOSTER_LEN / 2
            self.sun = 2.4 + 0.02 * t
        elif phase == "caught":
            self.fire = max(0.0, 1.0 - t / 5.0)
            self.deluge = t < 2.0
            self.count, self.label = 414 + t, "BOOSTER CAUGHT"
            self.speed, self.alt = 0.0, b.y - BOOSTER_LEN / 2
        elif phase == "lower":
            self.fire = 0.0
            if t < 9.0:
                self.armY = BOOSTER_CAUGHT + pin_b - (BOOSTER_CAUGHT - BOOSTER_ON_MOUNT) * smooth(t / 9.0)
                b.y = self.armY - pin_b
                self.label = "LOWERING THE BOOSTER TO THE MOUNT"
            else:
                b.y = BOOSTER_ON_MOUNT
                self.spread = smooth((t - 9.0) / 2.0)
                self.armY = BOOSTER_ON_MOUNT + pin_b + (SHIP_CAUGHT + pin_s - BOOSTER_ON_MOUNT - pin_b) * smooth((t - 11.0) / 4.0)
                self.label = "ARMS UP FOR THE SHIP"
            self.count = 421 + t
            self.speed, self.alt = 0.0, b.y - BOOSTER_LEN / 2
            self.sun = 2.9 + 3.6 * smooth(t / SECONDS["lower"])
        elif phase == "entry":  # belly first into the air at 26,000 km/h, over the night side
            k = t / SECONDS["entry"]
            s.angle = rad(-27 + 1.6 * math.sin(self.clock * 0.9))
            s.x, s.y, s.vx, s.vy = GLIDE_X, GLIDE_TOP + 500.0 * (SECONDS["entry"] - t), 0.0, -500.0
            self.travel += 700.0 * dt  # the camera flies with it; the Earth goes by below
            s.flap = 0.55 + 0.25 * math.sin(self.clock * 1.1)
            self.plasma = smooth(t / 3.0) * (0.86 + 0.14 * math.sin(self.clock * 5.0) * math.sin(self.clock * 1.7))
            self.count, self.label = 2830 + t, "SHIP ENTRY  PEAK HEATING"
            self.speed, self.alt = 7250.0 - 380.0 * k, 72000.0 - 5000.0 * k
            self.sun = -14.5  # still under the edge of the world, straight ahead
        elif phase == "glide":  # on into the sunrise: the glow dies, the sky turns blue, the ship settles flat on the air
            left = SECONDS["glide"] - t
            k = 1.0 - left / SECONDS["glide"]
            self.count = 2841.0 + t + (1067.0 - SECONDS["glide"]) * smooth(k ** 0.7)  # in real time at both ends
            self.speed, self.alt = along(DOWN_SPEED, self.count), along(DOWN_HEIGHT, self.count)
            level = smooth((t - 1.0) / 9.0)
            s.angle = rad((-27 + 1.6 * math.sin(self.clock * 0.9)) * (1.0 - level) + (-90 + 2.5 * math.sin(self.clock * 1.9)) * level)
            s.flap = (0.55 + 0.25 * math.sin(self.clock * 1.1)) * (1.0 - level) + (0.8 + 0.2 * math.sin(self.clock * 3.1)) * level
            s.x, s.vx = -158.0 + 2.5 * left * left, -5.0 * left
            s.y, s.vy = GLIDE_TOP - covered(GLIDE_FALL, t), -along(GLIDE_FALL, t)
            self.travel += 0.1 * self.speed * dt
            self.plasma = smooth((self.speed - 1500.0) / 4500.0) * (0.86 + 0.14 * math.sin(self.clock * 5.0) * math.sin(self.clock * 1.7))
            self.label = "SHIP ENTRY  PEAK HEATING" if self.speed > 5000.0 else "FLAPS STEER THE FALL" if self.speed > 340.0 else "SHIP SUBSONIC"
            self.sun = -14.5 + 29.5 * smooth(k ** 1.2)
        elif phase == "shipfall":
            s.angle = rad(-90 + 2.5 * math.sin(self.clock * 1.9))
            s.y = SHIP_CAUGHT + SHIP_DROP + 80.0 * (8.0 - t)
            s.x = -70.0 - 11.0 * (8.0 - t)
            s.flap = 0.8 + 0.2 * math.sin(self.clock * 3.1)
            self.label = "SHIP RETURNS  BELLY-DOWN DESCENT"
            self.count = 3908 + t  # the ship comes home about an hour after it left
            self.speed, self.alt = 80.0, s.y
            self.sun = 15.0
        elif phase == "shipcatch":
            s.y = SHIP_CAUGHT + SHIP_DROP - covered(SHIP_FALL, t)
            # the flip: the tail swings down under three engines, a little past upright, and back
            s.angle = rad(-90 + 2.5 * math.sin(self.clock * 1.9) * (1.0 - smooth(t)) + 100 * smooth(t / 3.0) - 10 * smooth((t - 3.0) / 2.0))
            if t < 10.0:
                s.x = along([(0, -70), (9, -30), (10, -30)], t)
            else:
                s.x = -30.0 + 30.0 * smooth((t - 10.0) / 5.5)
            s.lit = 0 if t >= 17.7 else 1 if t >= 14.0 else 2 if t >= 5.0 else 3
            s.flap = max(0.3, s.flap - dt * 0.4)
            self.spread = 1.0 - smooth((t - 11.5) / 3.0)
            self.label = "LANDING FLIP  3 ENGINES" if t < 5 else "LANDING BURN  2 ENGINES" if t < 10 else "SLIDE TO THE TOWER" if t < 14.5 else "SHIP CATCH"
            self.count = 3916 + t
            self.speed, self.alt = along(SHIP_FALL, t), s.y - SHIP_LEN / 2
            self.sun = 15.0
        elif phase == "stack":
            self.fire = max(0.0, 0.6 - t / 3.0)
            if t < 8.5:
                self.armY = SHIP_CAUGHT + pin_s - (SHIP_CAUGHT - SHIP_STACKED) * smooth((t - 1.5) / 7.0)
                s.y = self.armY - pin_s
                self.label = "SHIP CAUGHT" if t < 1.5 else "STACKING THE SHIP ON THE BOOSTER"
            else:
                s.y = SHIP_STACKED
                k = smooth((t - 8.5) / 1.5)
                self.spread = k
                self.armY = SHIP_STACKED + pin_s + (QD_HEIGHT + 8.0 - SHIP_STACKED - pin_s) * k
                self.label = "STACKED"
            self.count = 3934 + t
            self.speed, self.alt = 0.0, 0.0
            self.sun = 15.0
        elif phase == "turn":  # the rest of the day in a few seconds: over the top, down behind the tanks, and night
            k = t / SECONDS["turn"]
            self.sun = along([(0, 15), (0.3, 46), (0.62, 6), (0.75, -4), (1, -20)], k)
            self.sunAt = along([(0, 0.18), (0.3, 0.5), (0.75, 0.86), (1, 0.93)], k)
            self.count, self.label = -20.0 * 3600 * (1.0 - k) - 2700.0 * k, "NEXT FLIGHT  THE SAME VEHICLE"
            self.speed, self.alt = 0.0, 0.0
        elif phase == "load":
            self.qd = smooth(t / 2.0)
            b.frost = smooth((t - 1.0) / 8.0)
            s.frost = smooth((t - 4.0) / 8.0)
            k = t / SECONDS["load"]
            self.count, self.label = -15.0 - 2685.0 * (1.0 - k) ** 2, "PROPELLANT LOAD"
            self.speed, self.alt = 0.0, 0.0
            self.sun = -20.0 + 10.0 * k * k
        elif phase == "count":
            count = self.count = -15.0 + t
            self.deluge = count >= -10.0
            self.qd = 1.0 - smooth((count + 8.0) / 2.0)
            b.lit = 33 if count >= -1.5 else 13 if count >= -2.3 else 3 if count >= -3.0 else 0
            self.label = "TERMINAL COUNT" if count < -10 else "FLAME DEFLECTOR ON" if count < -3 else "IGNITION"
            self.speed, self.alt = 0.0, 0.0
            self.shake = smooth((count + 3.0) / 2.0)
            self.sun = -10.0
        elif phase == "ascent":
            if t < 10.0:  # as it happens: slow off the mount, past the top of the tower in about eight seconds
                self.rise = 2.2 * t * t + 0.02 * t ** 3
                speed = 4.4 * t + 0.06 * t * t
                b.y = BOOSTER_ON_MOUNT + self.rise
                self.count = 2.0 + t
                self.speed, self.alt = speed, self.rise
                self.label = "LIFTOFF" if t < 4 else "CLEAR OF THE TOWER" if self.rise > TOWER_TOP - DECK_TOP else "ASCENT"
                self.shake = 1.0 - smooth((t - 2.0) / 6.0)
            else:
                k = (t - 10.0) / 13.0
                speed = 50.0 + 190.0 * smooth((t - 10.0) / 6.0)
                b.angle = rad(-38) * smooth((t - 9.0) / 14.0)
                b.vx, b.vy = math.sin(b.angle) * speed, math.cos(b.angle) * speed
                b.x += b.vx * dt
                b.y += b.vy * dt
                self.count = 12.0 + 143.0 * k
                self.alt, self.speed = along([(c, a) for c, a, _ in FLIGHT], self.count), along([(c, v) for c, _, v in FLIGHT], self.count)
                self.label = "MAX-Q" if 56 <= self.count <= 72 else "ASCENT"
            self.sun = -10.0 + 0.15 * max(0.0, t - 9.0)
            self.deluge = t < 4.0
            self.lift = SHIP_LEN / 2
            s.angle = b.angle
            s.x = b.x + math.sin(b.angle) * (BOOSTER_LEN + SHIP_LEN) / 2
            s.y = b.y + math.cos(b.angle) * (BOOSTER_LEN + SHIP_LEN) / 2
        elif phase in ("staging", "boostback", "coast"):
            if phase == "staging":
                self.count = 155.0 + 10.0 * t / SECONDS["staging"]
                b.lit = 3
                slow = 0.9 ** dt
                b.vx, b.vy = b.vx * slow, b.vy * slow
                b.x += b.vx * dt
                b.y += b.vy * dt
                if t >= 1.5:  # the ship lights while it is still attached
                    s.lit = 6
                    self.hot = max(0.0, 1.0 - (t - 1.5) / 1.0)
                if t < 2.0:
                    s.angle = b.angle
                    s.x = b.x + math.sin(b.angle) * (BOOSTER_LEN + SHIP_LEN) / 2
                    s.y = b.y + math.cos(b.angle) * (BOOSTER_LEN + SHIP_LEN) / 2
                    s.vx, s.vy = b.vx, b.vy
                else:  # and then pulls away along the line of flight
                    s.vx += math.sin(s.angle) * 46.0 * dt
                    s.vy += math.cos(s.angle) * 46.0 * dt
                    s.x += s.vx * dt
                    s.y += s.vy * dt
                b.angle = rad(-38 + 110 * smooth((t - 2.6) / 3.6))  # the flip, back over the top
                self.lift = max(0.0, SHIP_LEN / 2 * (1.0 - t / 1.5))
                self.label = "MOST ENGINES CUT OFF" if t < 1.5 else "HOT STAGING" if t < 4.0 else "BOOSTER FLIP"
                self.sun = -7.7 + 0.15 * t
            elif phase == "boostback":
                self.count = 165.0 + 56.0 * t / SECONDS["boostback"]
                b.lit = 13 if t < SECONDS["boostback"] - 0.3 else 0
                b.vx += math.sin(b.angle) * 34.0 * dt  # thrust back toward the pad
                b.vy += math.cos(b.angle) * 34.0 * dt
                self.label = "BOOSTBACK BURN  13 ENGINES"
                self.sun = -6.6 + 0.2 * t
            else:
                k = t / SECONDS["coast"]
                self.count = 221.0 + 160.0 * k
                b.angle = rad(72 - 79 * smooth(t / 4.0))  # engines down again for the fall
                b.vx += (10.0 - b.vx) * min(1.0, dt * 1.2)
                b.vy += (-340.0 - b.vy) * min(1.0, dt * 1.2)
                self.label = "COAST" if self.count < 300 else "DESCENT"
                self.sun = -5.0 + 7.4 * k
            if phase != "staging":
                b.x += b.vx * dt
                b.y += b.vy * dt
            self.alt, self.speed = along([(c, a) for c, a, _ in FLIGHT], self.count), along([(c, v) for c, _, v in FLIGHT], self.count)

        self.read()
        if self.t >= SECONDS[phase]:
            if phase == "coast":
                # back where the fall to the pad begins; with nothing but sky around, the join does not show
                self.travel += -200.0 - b.x  # the ground stays where it is
                self.camXraw += -200.0 - b.x
                self.camYraw += BOOSTER_CAUGHT + BOOSTER_DROP + 3060.0 - b.y
            self.enter(PHASES[(PHASES.index(phase) + 1) % len(PHASES)])
            if phase == "coast":
                self.cut = False
            self.step_phase(0.0)  # put everything where the new step starts

    def shot(self):
        """Which camera is on: (name, metres of height it shows, craft it follows and how high on screen, or a fixed (x, y))."""
        t, phase = self.t, self.phase
        b, s = self.booster, self.ship
        if phase == "descent":
            return "chase", CHASE, b, 0.52
        if phase in ("landing", "caught"):
            if (phase == "landing" and t >= 15.2) or (phase == "caught" and t < 3.6):
                return "catch", NEAR, None, (-4.0, 38.0)
            return "pad", WIDE, b, 0.5
        if phase in ("entry", "glide", "shipfall") or (phase == "shipcatch" and t < 10.6):
            # one camera from the edge of space to the landing burn, drawing slowly back as the ground comes up
            k = smooth(({"entry": 0.0, "glide": t, "shipfall": SECONDS["glide"] + t}.get(phase, 99.0)) / (SECONDS["glide"] + SECONDS["shipfall"]))
            return "fall", ENTRY + (WIDE - ENTRY) * k, s, 0.56 + 0.06 * k
        if phase == "shipcatch":
            return "shipcatch", NEAR, None, (-4.0, 76.0)
        if phase == "stack" and t < 2.4:
            return "shipcatch", NEAR, None, (-4.0, 76.0)
        if phase == "load" and t > 6.6:
            return "frost", NEAR, None, (0.0, 46.0)
        if phase == "count" and -4.4 < self.count < 0.4:
            return "base", BASE, None, (3.0, 0.0)
        if phase == "ascent" and t >= 9.0:
            return "climb", TALL, b, 0.55
        if phase in ("staging", "boostback", "coast"):
            return ("climb", TALL, b, 0.52) if phase == "staging" else ("chase", CHASE, b, 0.52)
        if phase in ("stack", "turn", "load", "count"):
            return "pad", WIDE, None, (0.0, 0.0)
        return "pad", WIDE, b, 0.5

    def read(self):
        """Work out each craft's side of the telemetry: speed, height, propellant, engines, lean, and whether it is live."""
        b, s = self.booster, self.ship
        phase, t, count = self.phase, self.t, self.count
        b.firing, b.lean, s.firing, s.lean = b.lit, b.angle, s.lit, s.angle
        self.joined = phase in ("turn", "load", "count", "ascent") or (phase == "staging" and t < 2.0) or (phase == "stack" and t >= 8.5)
        if phase in ("entry", "glide", "shipfall", "shipcatch", "stack"):
            b.speed, b.alt, b.live, fuel = 0.0, 0.0, False, 0.02
            s.speed, s.alt, s.live = self.speed, self.alt, phase != "stack" or t < 8.5
            shipFuel = 0.034 - 0.01 * {"entry": 0.0, "glide": 0.0, "shipfall": t / 8.0, "shipcatch": 1.0 + t / 18.0, "stack": 2.0}[phase]
        elif phase in ("turn", "load", "count"):
            b.speed = b.alt = s.speed = s.alt = 0.0
            b.live, s.live = True, False
            full = phase == "count"
            going = phase == "load"
            fuel = 1.0 if full else 0.02 + 0.98 * smooth(t / 11.0) * going
            shipFuel = 1.0 if full else 0.014 + 0.986 * smooth((t - 1.5) / 11.0) * going
        else:
            b.speed, b.alt, b.live = self.speed, self.alt, phase != "lower" or t < 11.0
            fuel = along(BOOSTER_FUEL, count)
            if phase == "ascent":
                s.speed, s.alt, s.live, shipFuel = b.speed, b.alt, False, 1.0
            else:  # the ship is on its own, and from the boostback on it is out of sight, still burning for orbit
                s.speed, s.alt = along(SHIP_SPEED, count), along(SHIP_HEIGHT, count)
                s.live = phase != "staging" or t >= 1.5
                shipFuel = along(SHIP_FUEL, count)
                if phase != "staging":
                    s.firing, s.lean = 6, math.radians(along(SHIP_LEAN, count))
        for craft, level in ((b, fuel), (s, shipFuel)):
            craft.lox = level
            craft.ch4 = level - 0.03 * math.sin(math.pi * level)

    def track(self, dt):
        """Point the camera: a cut when another one comes on, otherwise it stays with the craft it follows."""
        name, view, craft, where = self.shot()
        if name != self.shotNow:
            self.shotNow = name
            self.cut = True
        if view != self.view:
            self.set_view(view)
        lastX, lastY = self.camXraw, self.camYraw
        if craft is None:
            aimX, aimY = where
        else:
            aimY = max(0.0, craft.y + (self.lift if craft is self.booster else 0.0) - where * view)
            aimX = craft.x if aimY > 700.0 else 0.0
            if name == "fall":  # straight down with the ship, easing over to the tower as the ground comes up
                aimX = craft.x * smooth((aimY - 480.0) / 640.0)
                if self.phase in ("entry", "glide"):  # leave room for the wake
                    aimX += 18.0 * (1.0 if self.phase == "entry" else 1.0 - smooth(self.t / 9.0))
        self.camYraw = aimY
        if self.cut or name == "fall":
            self.camXraw = aimX
        else:
            self.camXraw += (aimX - self.camXraw) * min(1.0, dt * 2.0)
        if self.shake > 0.05 and dt > 0:  # the thrust shakes the camera mounts
            rng = self.rng
            if rng.random() < 0.6:
                self.jolt = (rng.choice((-1, 0, 0, 1)) if rng.random() < self.shake else 0, rng.choice((-1, 0, 1)) if rng.random() < self.shake else 0)
        else:
            self.jolt = (0, 0)
        self.shiftRows = int(round(self.camYraw / self.mr)) + self.jolt[0]
        self.shiftCols = int(round(self.camXraw / self.mc)) + self.jolt[1]
        self.camY, self.camX = self.shiftRows * self.mr, self.shiftCols * self.mc
        if self.cut or dt <= 0:
            self.flow = (0.0, 0.0)
            self.cut = False
        else:
            fx, fy = (self.camXraw - lastX) / dt, (self.camYraw - lastY) / dt
            size = math.hypot(fx, fy)
            if size > 260.0:
                fx, fy = fx * 260.0 / size, fy * 260.0 / size
            self.flow = (fx, fy)

    def set_light(self):
        """Work out the light for the sun's height, and what burns near enough to light things up."""
        # from high up the eye sees past the curve of the Earth, so the sun stands higher than at the pad
        high = max(0.0, self.alt - 700.0)  # too little to see near the ground, where the light then holds still
        self.sunHere = self.sun + math.degrees(math.sqrt(2.0 * high / 6371000.0))
        key = int(math.floor(self.sunHere * 3.0 + 0.5))
        if key != self.lightKey:
            self.lightKey = key
            self.light = light = Light(key / 3.0)
            on = light.on
            if light.dark > 0.3:  # floodlights hold the pad out of the dark
                on = tuple(max(a, a + (b - a) * light.dark) for a, b in zip(on, (0.44, 0.45, 0.50)))
            self.grades = [Grade(on, 0.15 * i) for i in range(10)]
            if light.dark > 0.3:  # they are trained on the rocket
                on = tuple(max(a, a + (b - a) * light.dark) for a, b in zip(light.on, (0.80, 0.83, 0.92)))
            self.floodlit = [Grade([v * (1.0 - 0.05 * i) for v in on], 0.13 * i) for i in range(10)]
            self.free = [Grade(light.on, 0.15 * i) for i in range(10)]
            self.smokes, self.coats = {}, {}
        self.fires = fires = []
        strong = 0.45 + 0.55 * self.light.dark
        for craft in (self.booster, self.ship):
            if craft.burn > 0.05 and craft.seen:
                x, y = craft.base()
                power = craft.burn * (3.0 + 1.25 * craft.wide) * strong
                away = craft.wide * 3.0
                x, y = x - math.sin(craft.angle) * away, y - math.cos(craft.angle) * away
                if y < 10.0:
                    y = 10.0
                fires.append((x, y, power, 1.0 / (18.0 + 5.0 * craft.wide) ** 2))
        if self.flash > 0:
            fires.append((0.0, 12.0, 9.0 * self.flash, 1.0 / 80.0 ** 2))

    def heat_at(self, x, y):
        """How strongly the flames light a spot, 0..9."""
        total = 0.0
        for fx, fy, power, fall in self.fires:
            dx, dy = x - fx, y - fy
            total += power / (1.0 + (dx * dx + dy * dy) * fall)
        return min(9, int(total))

    def step(self, dt):
        self.clock += dt
        if not self.ok:
            return
        rng = self.rng
        before = self.booster.lit
        self.step_phase(dt)
        b, s = self.booster, self.ship
        self.flash = max(0.0, self.flash - dt * 1.6)
        if b.lit > before and b.lit in (13, 33) and self.phase == "count":
            self.flash = 0.6 if b.lit == 13 else 1.0

        for craft in (b, s):
            # the flame follows the engines: quick to grow, quick to die
            aim = 1.0 if craft.lit else 0.0
            craft.burn += (aim - craft.burn) * min(1.0, dt * (7.0 if aim else 5.0))
            if craft.lit:
                if craft.kind == "booster":
                    width = 9.0 if craft.lit >= 20 else 5.6 if craft.lit >= 10 else 2.8
                else:
                    width = 8.0 if craft.lit >= 6 else 3.2 if craft.lit == 3 else 2.5 if craft.lit == 2 else 1.8
                craft.wide += (width - craft.wide) * min(1.0, dt * 6.0)

        self.track(dt)
        self.set_light()
        cols, rows = self.cols, self.rows
        fx, fy = self.flow
        for cloud in self.clouds:
            _, _, _, depth, wide, tall = cloud
            cloud[0] = (cloud[0] - (fx / self.mc * 0.4 + 1.5) * dt * depth + wide) % (cols + 2 * wide) - wide
            y = cloud[1] + fy / self.mr * dt * 0.4 * depth
            if not -tall <= y < rows + 2 * tall:
                y = -tall if y > 0 else rows + 2 * tall - 1.0
                cloud[0] = rng.uniform(-wide / 2, cols + wide / 2)
            cloud[1] = y
        pace = 40.0 if self.phase == "turn" else 0.5
        for bank in self.banks:
            bank[0] = (bank[0] + pace * bank[3] * dt + 80) % (cols + 160) - 80

        self.step_pad(dt)
        self.step_flight(dt)
        for p in self.puffs:
            p[5] += dt
            p[0] += p[2] * dt
            p[1] = max(p[4] * 0.3, p[1] + p[3] * dt)
            drag = 0.5 ** dt
            p[2] *= drag
            p[3] += (2.6 - p[3]) * min(1.0, dt * 0.8)
            p[4] += (p[7] - p[4]) * min(1.0, dt * 0.7)
        self.puffs = [p for p in self.puffs if p[5] < p[6]]
        keep = []
        for p in self.bits:
            p[4] += dt
            if p[6] == 0:
                p[3] -= 20.0 * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            if p[4] < p[5] and (p[1] > 0 or p[6] != 0):
                keep.append(p)
        self.bits = keep
        for g in self.gulls:
            g[0] += g[2] * dt
            g[1] += g[3] * dt
            g[3] += (2.0 - g[3]) * min(1.0, dt)
        self.gulls = [g for g in self.gulls if -260 < g[0] < 240 and g[1] < 260]
        if len(self.gulls) < 3 and rng.random() < 0.06 * dt and self.camYraw < 1 and self.light.dark < 0.2:
            side = rng.choice((-1, 1))
            for _ in range(rng.randint(2, 4)):
                self.gulls.append([-150.0 * side + rng.uniform(-12, 12), rng.uniform(30, 120), side * rng.uniform(9, 14), rng.uniform(-1, 1), rng.uniform(0, TAU)])

    def puff(self, x, y, vx, vy, size, life, kind, grow=None, back=False):
        """A cloud of steam (0), dust (1) or thin vapour (2), behind the craft if `back`. The oldest makes room."""
        if len(self.puffs) >= PUFFS:
            self.puffs.pop(0)
        self.puffs.append([x, y, vx, vy, size, 0.0, life, grow or size * 3.0, kind, back, self.rng.randrange(3)])

    def step_pad(self, dt):
        """Water, steam, smoke, vapour and small fires around the mount."""
        rng = self.rng
        b, s = self.booster, self.ship
        if self.camYraw > 500:
            return
        if self.deluge:
            for _ in range(int(90 * dt) + 1):
                side = rng.choice((-1, 1))
                self.bits.append([side * rng.uniform(4, 11), DECK_TOP - rng.uniform(0, 4), side * rng.uniform(12, 42), rng.uniform(2, 16), 0.0, rng.uniform(1.0, 2.6), 0])
            if rng.random() < 4 * dt:
                self.puff(rng.uniform(-14, 14), rng.uniform(2, 12), rng.uniform(-6, 6), 2.0, 4.0, rng.uniform(2, 4), 0, 9.0, rng.random() < 0.5)
        for craft in (b, s):
            if craft.burn < 0.1 or not craft.seen:
                continue
            bx, by = craft.base()
            floor = DECK_TOP if abs(bx) < 14 else 0.0
            reach = craft.wide * 22.0 * craft.burn
            if by - floor > reach or abs(bx) > 120:
                continue
            hit = craft.wide / 9.0 * (1.0 - (by - floor) / max(1.0, reach))  # how hard the flame beats on the pad
            wet = self.deluge
            big = 0.45 + 0.55 * min(1.0, hit * 1.6)
            for _ in range(int(16 * hit * dt) + (rng.random() < (16 * hit * dt) % 1)):
                side = rng.choice((-1, 1))
                fast = rng.uniform(25, 80) * (0.4 + hit)
                back = rng.random() < 0.6
                if abs(bx) < 14:  # out of the two ends of the flame trench
                    self.puff(side * 12.0, rng.uniform(2, 9), side * fast, rng.uniform(1, 13), rng.uniform(6, 9) * big, rng.uniform(5, 9), 0 if wet else 1, rng.uniform(20, 36) * big, back)
                else:
                    self.puff(bx + side * 3.0, rng.uniform(1, 5), side * fast * 0.6, rng.uniform(1, 6), rng.uniform(3, 6), rng.uniform(3, 7), 1, rng.uniform(9, 16), back)
            if abs(bx) < 14 and rng.random() < 5 * hit * dt:  # and boiling up around the deck
                self.puff(rng.uniform(-18, 18), DECK_TOP + rng.uniform(-6, 2), rng.uniform(-14, 14), rng.uniform(4, 14), rng.uniform(5, 8) * big, rng.uniform(5, 9), 0 if wet else 1, rng.uniform(16, 26) * big, True)
        if self.fire > 0:
            craft = s if self.phase == "stack" else b
            bx, by = craft.base()
            for _ in range(int(40 * self.fire * dt) + (rng.random() < (40 * self.fire * dt) % 1)):
                self.bits.append([bx + rng.uniform(-5, 5), by + rng.uniform(-1, 3), rng.uniform(-2, 2), rng.uniform(3, 10), 0.0, rng.uniform(0.3, 0.9), 2])
            if rng.random() < 4 * dt:
                self.puff(bx + rng.choice((-5, 5)), by + rng.uniform(4, 40), rng.uniform(-5, 5), 2.0, 2.5, rng.uniform(1.5, 3), 2, 6.0)
        if self.phase in ("load", "count") and b.lit == 0 and rng.random() < 9 * dt:  # tanks breathing as they fill
            craft = rng.choice((b, s))
            side = rng.choice((-1, 1))
            self.puff(side * 5.0, craft.y + rng.uniform(-6, 18), side * rng.uniform(3, 9) - 3.0, rng.uniform(-3, 1), 1.6, rng.uniform(1.5, 3.2), 2, rng.uniform(4, 7), rng.random() < 0.4)

    def step_flight(self, dt):
        """What the craft leave behind them away from the pad: a trail of cloud, exhaust from the join, gas from the jets."""
        rng = self.rng
        b, s = self.booster, self.ship
        if self.phase == "ascent" and self.t > 5.0 and self.alt < 24000 and rng.random() < 22 * dt:
            x, y = b.base()
            away = b.wide * rng.uniform(13, 20)
            self.puff(x - math.sin(b.angle) * away, y - math.cos(b.angle) * away, b.vx * 0.55 + rng.uniform(-9, 9), b.vy * 0.55 + rng.uniform(-9, 9), 6.0, rng.uniform(2.5, 4), 0, rng.uniform(18, 26), True)
        if self.hot > 0:  # the ship's exhaust blasting out of the booster's vented ring
            bx, by = b.x + math.sin(b.angle) * BOOSTER_LEN / 2, b.y + math.cos(b.angle) * BOOSTER_LEN / 2
            for _ in range(int(220 * self.hot * dt) + 1):
                side = rng.choice((-1, 1))
                fast = rng.uniform(40, 130)
                self.bits.append([bx, by, b.vx - side * math.cos(b.angle) * fast, b.vy + side * math.sin(b.angle) * fast, 0.0, rng.uniform(0.3, 0.8), 2])
        turning = (self.phase == "staging" and self.t > 2.8) or (self.phase == "coast" and self.t < 3.6)
        if turning and rng.random() < 14 * dt:  # cold gas from the top of the booster swings it round
            side = 1 if self.phase == "coast" else -1
            tx, ty = b.x + math.sin(b.angle) * 31.0, b.y + math.cos(b.angle) * 31.0
            ux, uy = math.cos(b.angle) * side, -math.sin(b.angle) * side
            self.puff(tx + ux * 5, ty + uy * 5, b.vx + ux * 60 + rng.uniform(-8, 8), b.vy + uy * 60 + rng.uniform(-8, 8), 2.0, rng.uniform(0.5, 1.0), 2, 9.0)
        if self.plasma > 0.2:  # sparks torn off into the wake
            for _ in range(int(50 * dt) + 1):
                along_ = rng.uniform(-24, 24)
                x, y = s.x + math.sin(s.angle) * along_, s.y + math.cos(s.angle) * along_
                self.bits.append([x, y, s.vx + rng.uniform(70, 160), s.vy + rng.uniform(30, 90), 0.0, rng.uniform(0.3, 0.9), 2])

    # ------------------------------------------------------------------ draw

    def paint_over(self, bgs, chars, y, x, colours):
        """Lay a run of colours on a row, clipped to the screen."""
        if 0 <= y < self.rows:
            cols = self.cols
            a, b = max(0, x), min(cols, x + len(colours))
            if a < b:
                bgs[y][a:b] = colours if b - a == len(colours) else colours[a - x : b - x]
                chars[y][a:b] = [" "] * (b - a)

    def veil(self, bgs, y, x, colours, level):
        """The same, letting what is behind show through: level 1..7 of 8 is how solid it is."""
        if not 0 <= y < self.rows:
            return
        a, b = max(0, x), min(self.cols, x + len(colours))
        if a >= b:
            return
        row, rest = bgs[y], 8 - level
        # mix() on whole colours at once, red with blue and green apart, so that it costs the same in every frame
        row[a:b] = [
            (((under & 0xFF00FF) * rest + (over & 0xFF00FF) * level) >> 3) & 0xFF00FF | (((under & 0xFF00) * rest + (over & 0xFF00) * level) >> 3) & 0xFF00
            for under, over in zip(row[a:b], colours[a - x : b - x])
        ]

    def far_line(self, d):
        """One row of the far view with its top d rows below the horizon: sky, or the sea and the land."""
        light, rows, cols = self.light, self.rows, self.cols
        fan = self.fan
        d += 0.5
        if d < 0:
            u = -d / self.groundRow / self.thick
            if u < 0.12:
                colour = mix(light.edge, light.low, u / 0.12)
            elif u < 0.45:
                colour = mix(light.low, light.high, (u - 0.12) / 0.33)
            else:
                colour = mix(light.high, light.top, min(1.0, (u - 0.45) / 0.55))
            if self.void > 0:
                colour = mix(colour, SPACE, self.void * max(0.0, min(1.0, (u - 0.1) / 0.8)))
            glow = light.glow * 0.8 * math.exp(-u * self.thick / (0.05 + 0.17 * self.thick))
            if glow < 0.03:
                return [colour] * cols
            warm = [mix(colour, self.warm, glow * g / 23.0) for g in range(24)]
            return [warm[g] for g in fan]
        haze = 0.9 * math.exp(-d / (rows * 0.05))
        near = mix(light.edge, light.low, 0.5 * smooth((self.void - 0.3) / 0.4))
        r, g, b = light.on
        codes = []
        cover = smooth((self.alt - 2500.0) / 4000.0)
        dim = Grade((r, g, b), 0.0) if light.dark < 0.98 else Grade((r * 0.7, g * 0.7, b * 0.7), 0.0)
        for i in range(12):
            if i < 4:
                colour = mix(dim[shade(SEA, 0.8 + 0.09 * i)], light.low, 0.22)
            elif i < 7:
                colour = mix(dim[shade(LAND, 0.72 + 0.14 * (i - 4))], dim[rgb(44, 62, 78)], 0.75 * self.void)
            elif i == 7:
                colour = dim[SAND]
            elif i < 11:
                under = dim[shade(SEA, 0.95)]
                colour = mix(under, mix(light.shade, light.lit, 0.35 + 0.2 * (i - 8)), cover * (0.35, 0.62, 0.86)[i - 8])
            else:
                codes.append(mix(codes[5], mix(TOWN, near, haze * 0.5), 0.85 * light.dark))
                break
            codes.append(mix(colour, near, haze))
        source = self.earth[min(int(d), len(self.earth) - 1)]
        a = self.drift
        glow = light.glow * 0.7 * math.exp(-d / (rows * 0.035))
        if glow < 0.03:
            return [codes[i] for i in source[a : a + cols]]
        warm = [[mix(colour, self.warm, glow * g / 5.0) for g in range(6)] for colour in codes]
        return [warm[i][g >> 2] for i, g in zip(source[a : a + cols], fan)]

    def far_view(self):
        """Fresh rows of colour for the sky and the Earth, kept from frame to frame while nothing about them changes."""
        rows, cols = self.rows, self.cols
        km = max(0.0, self.alt) / 1000.0
        fine = int(km * 3) / 3.0 if km < 12 else float(int(km))
        level = int(self.groundRow - rows * along([(0, 0.0), (8, 0.0), (30, 0.05), (64, 0.14), (100, 0.17)], fine))
        bend = int(rows * 0.13 * smooth((fine - 12.0) / 70.0))
        at = int(self.sunAt * 200)
        self.drift = int((self.camXraw - self.travel) * 0.004) % 64
        key = (self.lightKey, fine, level, bend, at)
        if key == self.backKey[:-1] and self.drift != self.backKey[-1]:  # only the ground moved on: the sky is kept
            self.backKey = key + (self.drift,)
            self.lines = {d: line for d, line in self.lines.items() if d < -0.5}
            self.lay_view(level)
        elif key != self.backKey[:-1]:
            self.backKey = key + (self.drift,)
            self.level, self.bend = level, bend
            self.thick = 1.0 - 0.86 * smooth((fine - 4.0) / 60.0)  # the air is a thin skin from high up
            self.void = smooth((fine - 10.0) / 40.0)
            self.warm = mix(rgb(255, 150, 74), rgb(255, 232, 186), max(0.0, min(1.0, (self.sunHere + 6.0) / 12.0)))
            self.fan = [int(23.99 * math.exp(-(((c - self.sunAt * cols) / (cols * 0.24)) ** 2))) for c in range(cols)]
            self.lines = {}
            curve = [bend * ((c - cols / 2) / (cols / 2)) ** 2 for c in range(cols)]
            self.drops = [int(drop + 0.5) for drop in curve]
            self.runs = runs = {}
            for parts in (1, 4):  # near the edge of the Earth the curve is followed to a quarter of a row
                steps = [int(drop * parts + 0.5) for drop in curve]
                runs[parts] = found = []
                start = 0
                for c in range(1, cols + 1):
                    if c == cols or steps[c] != steps[start]:
                        found.append((start, c, steps[start] / parts))
                        start = c
            self.back = []
            self.lay_view(0)
        return [row[:] for row in self.back]

    def lay_view(self, first):
        """Lay the rows of the far view from `first` down, along the curve of the Earth."""
        rows, level, bend, lines = self.rows, self.level, self.bend, self.lines
        del self.back[first:]
        above = max(rows * 0.14, min(rows * 0.4, self.groundRow * 0.8 * self.thick))  # as far up as the sky still changes
        for y in range(first, rows):
            row = []
            for a, b, drop in self.runs[4 if bend and -above < y - level - bend / 2 < rows * 0.1 + bend / 2 else 1]:
                d = y - level - drop
                line = lines.get(d)
                if line is None:
                    line = lines[d] = self.far_line(d)
                row += line[a:b]
            self.back.append(row)

    def sun_place(self):
        """Where the sun stands: column, row, and its half-height in rows."""
        size = self.rows * (0.03 - 0.013 * smooth((self.void - 0.3) / 0.4))
        col = self.sunAt * self.cols
        drop = self.drops[max(0, min(self.cols - 1, int(col)))]
        return col, self.level + drop - self.sunHere * self.rows * 0.021, size

    def draw_sky(self, chars, fgs, bgs):
        """Stars, moon and sun, clouds, and the sun's path on the water."""
        cols, rows = self.cols, self.rows
        light, level, drops = self.light, self.level, self.drops
        km = self.alt / 1000.0
        night = max(light.dark, self.void)
        if night > 0.25:
            wheel = int(self.t * 9) if self.phase == "turn" else 0
            for x, y, phase, size in self.stars:
                x = (x + wheel) % cols
                k = night * min(1.0, (level + drops[x] - y) / (rows * 0.3) - 0.1) * (0.35 + 0.65 * size) * (0.8 + 0.2 * math.sin(self.clock * 2.0 + phase))
                if k > 0.08:
                    chars[y][x] = "*" if size > 0.85 else "." if size > 0.12 else "'"
                    fgs[y][x] = mix(bgs[y][x], WHITE, min(1.0, k * 1.1))
        moon = self.moon_place()
        if moon:
            mx, my, size = moon
            for y in range(int(my - size), int(my + size) + 1):
                rest = 1.0 - ((y + 0.5 - my) / size) ** 2
                if 0 <= y < level and rest > 0:
                    half = size / self.aspect * math.sqrt(rest)
                    for x in range(int(mx - half + 0.5), int(mx + half + 0.5)):
                        if 0 <= x < cols:
                            bgs[y][x] = shade(MOON, (0.9 if grain(x // 3 - int(mx) // 3, y - int(my)) > 0.68 else 1.0) * light.dark)
                            chars[y][x] = " "
        sx, sy, size = self.sun_place()
        if self.sunHere > -3.0:
            disc = mix(rgb(255, 206, 130), rgb(255, 253, 240), max(0.0, min(1.0, self.sunHere / 8.0 + self.void)))
            for y in range(max(0, int(sy - size)), min(rows, int(sy + size) + 1)):
                rest = 1.0 - ((y + 0.5 - sy) / size) ** 2
                if rest > 0:
                    half = size / self.aspect * math.sqrt(rest)
                    for x in range(max(0, int(sx - half + 0.5)), min(cols, int(sx + half + 0.5))):
                        if y < level + drops[x]:
                            bgs[y][x] = disc
                            chars[y][x] = " "
        self.draw_glitter(bgs)
        if km < 2.6:  # heaps of cloud standing over the horizon; they sink as the camera climbs
            sink = (self.camYraw + max(0.0, self.alt - self.follow.y)) * 0.02 * rows / 120.0
            for x, up, shape, near in self.banks:
                self.draw_cloud(chars, bgs, shape, int(x), int(level - up + sink), near * 0.85, 0)
        cloudy = max(0.0, min(1.0, km * 1.4 - 0.35, (13.0 - km) / 6.0))
        if cloudy > 0.1:
            for i, (x, y, shape, near, _, _) in enumerate(self.clouds):
                if i < 8 * cloudy:
                    self.draw_cloud(chars, bgs, shape, int(x), int(y), near, 0 if cloudy > 0.8 else 1 + int(cloudy * 7.4))

    def moon_place(self):
        """The moon: column, row, half-height; None while it is not up."""
        if self.light.dark < 0.5 or self.void > 0.3 or self.phase not in ("turn", "load", "count"):
            return None
        rise = {"turn": smooth(self.t / SECONDS["turn"] * 2.2 - 1.2), "load": 1.0, "count": 1.0}[self.phase]
        return self.cols * 0.83, self.groundRow * (0.62 - 0.4 * rise), self.rows * 0.03

    def draw_glitter(self, bgs):
        """Broken light on the sea under the sun."""
        rows, cols, level = self.rows, self.cols, self.level
        if self.void > 0.4 or not (-1.0 < self.sunHere < 30.0 and self.sunAt < 0.5):
            return
        at, colour = self.sunAt * cols, mix(rgb(255, 196, 120), rgb(255, 250, 232), min(1.0, max(0.0, self.sunHere / 12.0)))
        tick = int(self.clock * 7)
        strong = 0.95 * min(1.0, (0.4 - self.void) * 4.0)
        for d in range(rows - level):
            row = bgs[level + d]
            spread = cols * (0.022 + 0.0035 * d)
            for k in range(3 + int(spread * 0.45)):
                n, m = grain(k * 7 + tick // 3, d), grain(k * 13 + d, tick)
                away = (n - 0.5) * 2.0
                x = int(at + away * spread)
                bright = strong * (0.3 + 0.7 * m) * (1.0 - away * away) * max(0.3, 1.0 - d / (rows * 0.3))
                for c in range(max(0, x), min(cols, x + 2 + int(3 * m))):
                    row[c] = mix(row[c], colour, bright)

    def draw_cloud(self, chars, bgs, shape, x, foot, near, solid):
        """One heaped cloud, lit from above by a high sun and from below by a low one. solid 1..7 lets the sky through."""
        band = int(near * 4)
        key = (id(shape), band)
        rows = self.coats.get(key)
        if rows is None:
            light = self.light
            far = mix(light.low, light.high, 0.35)
            low = self.sunHere < 1.5
            tones = []
            for i in range(10):
                k = i / 9.0
                if low:
                    k = 0.15 + 0.85 * (1.0 - k) ** 1.4  # the light comes from under the edge of the world
                tones.append(mix(mix(light.shade, light.lit, k), far, 0.62 - 0.14 * band))
            rows = self.coats[key] = [(dy, dx, [tones[c] for c in codes]) for dy, dx, codes in shape]
        for dy, dx, colours in rows:
            if solid:
                self.veil(bgs, foot + dy, x + dx, colours, solid)
            else:
                self.paint_over(bgs, chars, foot + dy, x + dx, colours)

    def draw_pad(self, chars, fgs, bgs):
        """The ground, the tanks, the launch mount and the tower, shifted by the camera and lit by what burns."""
        cols, rows = self.cols, self.rows
        dx = self.shiftCols
        pad = self.pads.get(self.view)
        if pad is None:
            pad = self.pads[self.view] = self.build_pad()
        shift = self.shiftRows + rows - len(pad)
        grades, fires = self.grades, self.fires
        plain = grades[0]
        mr = self.mr
        for i, spans in enumerate(pad):
            y = i + shift
            if y >= rows:
                break
            if y < 0:
                continue
            high = self.camY + (self.groundRow - y - 0.5) * mr
            brow, crow = bgs[y], chars[y]
            for c0, colours, mid in spans:
                a = c0 - dx
                n = len(colours)
                if a >= cols or a + n <= 0:
                    continue
                grade = grades[self.heat_at(mid, high)] if fires else plain
                if a < 0:
                    colours, a = colours[-a:], 0
                if a + len(colours) > cols:
                    colours = colours[: cols - a]
                brow[a : a + len(colours)] = [grade[c] for c in colours]
                crow[a : a + len(colours)] = [" "] * len(colours)
        # fire in the trench while engines burn on the mount
        b = self.booster
        base = b.y - BOOSTER_LEN / 2
        if b.burn > 0.1 and b.seen and abs(b.x) < 14 and base < DECK_TOP + 24.0 * b.wide * b.burn * 0.6:
            tick = int(self.clock * 40)
            near = 1.0 - max(0.0, base - DECK_TOP) / (24.0 * b.wide * 0.6)
            for r in range(max(0, self.row_of(DECK_TOP - 5.0)), min(rows, self.row_of(0.0) + 1)):
                y = self.camY + (self.groundRow - r - 0.5) * mr
                brow = bgs[r]
                weave = NOISE[(int(y * 3) + tick) & 63]
                for c in range(max(0, self.col_of(-8.5)), min(cols, self.col_of(8.5))):
                    x = self.camX + (c + 0.5 - self.origin) * self.mc
                    hot = (0.55 + 0.55 * weave[int(x * 4) & 63]) * (0.5 + 0.5 * b.burn * near) - 0.012 * x * x
                    if hot > 0.25:
                        brow[c] = FLAME[min(HEATS - 1, int(hot * HEATS))]

    def draw_lamps(self, bgs):
        """The lights that come on in the dark: on the tower, over the tanks, in the works."""
        dark = self.light.dark
        if dark < 0.25:
            return
        for x, y, colour in LAMPS:
            c, r = self.col_of(x), self.row_of(y)
            if 0 <= c < self.cols and 0 <= r < self.rows:
                bgs[r][c] = mix(bgs[r][c], colour, dark)

    def draw_arm(self, chars, fgs, bgs, near):
        """One chopstick. Open, the near one swings toward the viewer and so drops on screen; the far one rises."""
        cols, rows = self.cols, self.rows
        y0 = self.armY
        tip = y0 + (-1 if near else 1) * 11.0 * self.spread
        reach = ARM_LEN * (1.0 - 0.08 * self.spread)
        colour = ARM_NEAR if near else ARM_FAR
        c0, c1 = self.col_of(TOWER_LEFT - reach), self.col_of(TOWER_LEFT)
        thick = max(2, int(round(3.6 / self.mr)))
        bay = max(3, int(round(3.6 / self.mc)))
        for c in range(max(0, c0), min(cols, c1 + 1)):
            f = (c1 - c) / max(1, c1 - c0)
            r0 = self.row_of(y0 + (tip - y0) * f)
            grade = self.grades[self.heat_at(TOWER_LEFT - reach * f, y0)]
            for k in range(thick):
                r = r0 + k
                if 0 <= r < rows:
                    if k == 0:
                        tone = shade(RAIL, 1.0 if near else 0.72)  # the rail the pins come down on
                    elif k == thick - 1:
                        tone = shade(colour, 1.3)
                    else:  # the truss between
                        at = (c1 - c) % bay
                        tone = shade(colour, 1.35) if at == 0 or at == int(k * bay / thick) else shade(colour, 0.7)
                    bgs[r][c] = grade[tone]
                    chars[r][c] = " "

    def draw_tower_parts(self, chars, fgs, bgs):
        """The carriage the arms ride on, and the arm that feeds the ship."""
        cols, rows = self.cols, self.rows
        grade = self.grades[self.heat_at(TOWER_LEFT, self.armY)]
        for r in range(max(0, self.row_of(self.armY + 5.0)), min(rows, self.row_of(self.armY - 7.0) + 1)):
            edge = r in (self.row_of(self.armY + 5.0), self.row_of(self.armY - 7.0))
            for c in range(max(0, self.col_of(TOWER_LEFT - 2.5)), min(cols, self.col_of(TOWER_LEFT + 5.0))):
                bgs[r][c] = grade[shade(ARM_NEAR, 1.5 if edge else 1.0 if c % 3 else 1.25)]
                chars[r][c] = " "
        if self.qd > 0.02:
            grade = self.grades[self.heat_at(TOWER_LEFT - 8, QD_HEIGHT)]
            for k, r in enumerate(range(self.row_of(QD_HEIGHT + 2.0), self.row_of(QD_HEIGHT) + 1)):
                if 0 <= r < rows:
                    for c in range(max(0, self.col_of(TOWER_LEFT - 15.0 * self.qd)), min(cols, self.col_of(TOWER_LEFT))):
                        bgs[r][c] = grade[ARM_FAR if k or c % 4 else RAIL]
                        chars[r][c] = " "

    def draw_craft(self, chars, fgs, bgs, craft):
        """The booster or the ship at whatever angle it stands, cell by cell from the flat picture of it."""
        cols, rows = self.cols, self.rows
        mr, mc = self.mr, self.mc
        sinA, cosA = math.sin(craft.angle), math.cos(craft.angle)
        long, mid = craft.length, craft.length / 2.0
        booster = craft.kind == "booster"
        flap = 0 if booster else max(1, min(3, int(craft.flap * 3 + 0.5)))
        # one row of the picture for each half metre along: frosted where the tanks are cold, graded by the light there
        warm = picture(craft.kind, False, flap)
        cold = picture(craft.kind, True, 0 if booster else 1) if craft.frost > 0 else warm
        burn = craft.burn * min(6.0, 1.0 + craft.wide * 0.7) * (0.5 + 0.5 * self.light.dark)
        grades = self.floodlit if self.camYraw < 200 else self.free
        table, lit = [], []
        for j in range(len(warm)):
            s = (j + 0.5) / TEX_S - TEX_LOW
            if booster:
                icy = 3 < s < 3 + 36 * craft.frost or 42 < s < 42 + 25 * craft.frost
            else:
                icy = 3 < s < 3 + 29 * craft.frost
            table.append(cold[j] if icy else warm[j])
            heat = self.heat_at(craft.x + (s - mid) * sinA, craft.y + (s - mid) * cosA) if self.fires else 0
            lit.append(grades[min(8, int(0.6 * heat + burn * math.exp(-max(0.0, s) / 9.0)))])
        half, wide = mid + 2.0, RADIUS + 6.5
        corners = [(craft.x + e * half * sinA + f * wide * cosA, craft.y + e * half * cosA - f * wide * sinA) for e, f in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
        r0 = max(0, self.row_of(max(y for _, y in corners)))
        r1 = min(rows - 1, self.row_of(min(y for _, y in corners)))
        high, broad = len(table), len(warm[0])
        ds, da = mc * sinA * TEX_S, -mc * cosA * TEX_R
        for r in range(r0, r1 + 1):
            wy = self.camY + (self.groundRow - r - 0.5) * mr
            span = reach_of(corners, wy)
            if span is None:
                continue
            c0, c1 = max(0, self.col_of(span[0])), min(cols - 1, self.col_of(span[1]))
            dx, dy = self.camX + (c0 + 0.5 - self.origin) * mc - craft.x, wy - craft.y
            s = (dx * sinA + dy * cosA + mid + TEX_LOW) * TEX_S
            a = (dy * sinA - dx * cosA + TEX_HALF) * TEX_R
            brow, crow = bgs[r], chars[r]
            for c in range(c0, c1 + 1):
                if 0 <= s < high and 0 <= a < broad:
                    j = int(s)
                    colour = table[j][int(a)]
                    if colour is not None:
                        brow[c] = lit[j][colour]
                        crow[c] = " "
                s += ds
                a += da

    def draw_plume(self, chars, fgs, bgs, craft):
        """The flame: long and narrow with shock diamonds low down, opening into a great pale bell in thin air."""
        if craft.burn < 0.03:
            return
        cols, rows = self.cols, self.rows
        mr, mc = self.mr, self.mc
        thin = smooth((self.alt - 9000.0) / 50000.0)
        wide = craft.wide
        reach = wide * (21.0 + 3.0 * thin) * craft.burn
        spread = 0.03 + 0.5 * thin
        sinA, cosA = math.sin(craft.angle), math.cos(craft.angle)
        bx, by = craft.base()
        far = wide / 2 + spread * reach + 1.0
        ex, ey = bx - sinA * reach, by - cosA * reach  # the far end of the flame
        near = wide / 2 + 1.0
        outline = [(bx - near * cosA, by + near * sinA), (bx + near * cosA, by - near * sinA), (ex + far * cosA, ey - far * sinA), (ex - far * cosA, ey + far * sinA)]
        r0 = max(0, self.row_of(max(y for _, y in outline)))
        r1 = min(rows - 1, self.row_of(min(y for _, y in outline)))
        tick = self.clock * 46.0
        deck = by > DECK_TOP - 1.0
        last = HEATS - 1
        # the colours of this flame at each heat, and how solid each is
        style = int(thin * 6 + 0.5)
        solid = 1.0 - 0.45 * thin
        inks = [(mix(FLAME[i], VACUUM[i], style / 6.0), min(1.0, 0.1 + (1.5 - 0.7 * thin) * i / last) * solid) for i in range(HEATS)]
        tones = {}
        diamonds = max(0.0, 0.2 - 0.6 * thin) * (1.0 if craft.lit < 20 else 0.45)
        step = 2 if thin > 0.4 and self.aspect < 0.7 else 1
        weave = 0.9 / max(1.0, wide * 0.35)
        halfwide = wide / 2.0
        cos, camX, camY, origin, groundRow = math.cos, self.camX, self.camY, self.origin, self.groundRow
        for r in range(r0, r1 + 1):
            wy = camY + (groundRow - r - 0.5) * mr
            if wy < 0:
                break
            span = reach_of(outline, wy)
            if span is None:
                continue
            dy = wy - by
            c0, c1 = max(0, self.col_of(span[0])), min(cols - 1, self.col_of(span[1]))
            brow = bgs[r]
            behindDeck = deck and wy < DECK_TOP
            dx = camX + (c0 + 0.5 - origin) * mc - bx
            # how far behind the nozzles and how far off the middle, both even along a row
            d, a = -(dx * sinA + dy * cosA) - 0.6 + sinA * mc * step, dy * sinA - dx * cosA + cosA * mc * step
            for c in range(c0, c1 + 1, step):
                d -= sinA * mc * step
                a -= cosA * mc * step
                if d < 0 or d > reach:
                    continue
                if behindDeck and -12.0 < camX + (c + 0.5 - origin) * mc < 12.0:
                    continue
                n = NOISE[int(d * weave - tick) & 63][int(a * 2.2 * weave + 32) & 63]
                e = a / ((halfwide + spread * d) * (0.78 + 0.4 * n))
                e *= e
                if e >= 1.0:
                    continue
                f = d / reach * (0.78 + 0.44 * n)
                if f >= 1.0:
                    continue
                heat = (1.0 - f) * (1.0 - 0.72 * e)
                if diamonds and f < 0.6:
                    heat += diamonds * cos(d / (wide * 1.05) * TAU) * (1.0 - f)
                level = int(heat * last + 0.5)
                if level <= 0:
                    continue
                if level > last:
                    level = last
                here = brow[c]
                key = here * 32 + level
                tone = tones.get(key)
                if tone is None:
                    ink, k = inks[level]
                    tone = tones[key] = mix(here, ink, k)
                brow[c] = tone
                if step == 2 and c < cols - 1:
                    brow[c + 1] = tone
                    chars[r][c + 1] = " "
                chars[r][c] = " "

    def draw_plasma(self, chars, fgs, bgs, craft):
        """The glow of the entry: a bright cushion of air under the belly, and the torn wake streaming off behind."""
        k = self.plasma
        if k < 0.05:
            return
        cols, rows = self.cols, self.rows
        mr, mc = self.mr, self.mc
        sinA, cosA = math.sin(craft.angle), math.cos(craft.angle)
        mid = craft.length / 2.0
        tick = self.clock * 34.0
        tones = {}
        last = HEATS - 1
        r0, r1 = max(0, self.row_of(craft.y + 64)), min(rows - 1, self.row_of(craft.y - 44))
        c0, c1 = max(0, self.col_of(craft.x - 40)), min(cols - 1, self.col_of(craft.x + 110))
        lean = 0.42  # the wake drifts toward the nose as it goes back
        fades = [math.exp(-i / 76.0) for i in range(420)]  # by half metres behind the belly
        rims = [0.5 * math.exp(-i / 12.0) for i in range(400)]  # by quarter metres from a bright edge
        for r in range(r0, r1 + 1):
            wy = self.camY + (self.groundRow - r - 0.5) * mr - craft.y
            # the part of the row that can glow: between the two edges of the wake, and not ahead of the cushion
            low, high = -1e9, 1e9
            for slope, base, limit in (
                (sinA - (lean + 0.1) * cosA, wy * (cosA + (lean + 0.1) * sinA) + mid - (lean + 0.1) * RADIUS, 66.0),
                (-(sinA - (lean - 0.1) * cosA), -(wy * (cosA + (lean - 0.1) * sinA) + mid - (lean - 0.1) * RADIUS), 12.0),
                (-cosA, wy * sinA, RADIUS + 9.0),
            ):  # where slope * dx + base < limit
                if slope > 1e-6:
                    high = min(high, (limit - base) / slope)
                elif slope < -1e-6:
                    low = max(low, (limit - base) / slope)
            brow, crow = bgs[r], chars[r]
            a0, a1 = max(c0, self.col_of(craft.x + max(-999.0, low)) // 2 * 2), min(c1, self.col_of(craft.x + min(999.0, high)))
            for c in range(a0, a1 + 1, 2):
                dx = self.camX + (c + 1.0 - self.origin) * mc - craft.x
                s = dx * sinA + wy * cosA + mid
                a = wy * sinA - dx * cosA  # positive ahead of the belly
                if a > RADIUS - 1.0:  # the cushion
                    ahead = a - RADIUS
                    over = -s if s < 0.0 else s - 52.0 if s > 52.0 else 0.0
                    ahead += over * over * 0.09 + (0.0 if s < 37 else (s - 37) * 0.18)
                    if ahead > 7.5:
                        continue
                    heat = (1.0 - ahead / 7.5) * (0.75 + 0.4 * FINE[int(s * 1.5 + tick) & 63][int(ahead * 3) & 63])
                else:
                    behind = RADIUS - a
                    rise = s - lean * behind
                    spill = max(0.0, -3.0 - rise - 0.10 * behind, rise - 54.0 - 0.10 * behind)
                    if spill > 7.0:
                        continue
                    n = FINE[int(rise * 1.3) & 63][int(behind * 0.55 - tick) & 63]
                    m = NOISE[int(rise * 0.5) & 63][int(behind * 0.25 - tick * 0.6) & 63]
                    rim = min(abs(rise + 1.0), abs(rise - 52.0), abs(rise - 14.0) + 3.0, abs(rise - 38.0) + 2.0)
                    heat = (0.12 + 0.55 * n * m + rims[int(rim * 4.0)]) * fades[int(behind * 2.0)] * (1.0 - spill / 7.0)
                level = int(heat * k * last)
                if level <= 0:
                    continue
                if level > last:
                    level = last
                here = brow[c]
                key = here * 32 + level
                tone = tones.get(key)
                if tone is None:
                    tone = tones[key] = mix(here, PLASMA[level], min(1.0, 0.12 + 1.5 * level / last))
                brow[c] = tone
                crow[c] = " "
                if c < cols - 1:
                    brow[c + 1] = tone
                    crow[c + 1] = " "

    def draw_vapour(self, bgs, craft):
        """Near the speed of sound the air ahead of the fins and flaps is squeezed into cloud that flickers in and out."""
        if self.phase != "ascent" or not 48 <= self.count <= 80:
            return
        k = min(1.0, (self.count - 48) / 6.0, (80 - self.count) / 6.0) * (0.7 + 0.3 * math.sin(self.clock * 21.0))
        sinA, cosA = math.sin(craft.angle), math.cos(craft.angle)
        for low, size, out in ((66.0, 17.0, 11.0), (104.0, 14.0, 9.0)):
            mx, my = craft.x + (low - 36.0) * sinA, craft.y + (low - 36.0) * cosA
            for r in range(max(0, self.row_of(my + size)), min(self.rows - 1, self.row_of(my - size)) + 1):
                wy = self.camY + (self.groundRow - r - 0.5) * self.mr - my
                row = bgs[r]
                for c in range(max(0, self.col_of(mx - size)), min(self.cols - 1, self.col_of(mx + size)) + 1):
                    dx = self.camX + (c + 0.5 - self.origin) * self.mc - mx
                    s, a = dx * sinA + wy * cosA, abs(wy * sinA - dx * cosA)
                    if -size * 0.6 < s < size * 0.5:
                        edge = RADIUS + (out - RADIUS) * (0.5 - s / size)  # a skirt, wider toward the tail
                        if a < edge:
                            veil = k * 0.75 * (a / edge) ** 1.5 * (1.0 - abs(s) / size)
                            if veil > 0.04:
                                row[c] = mix(row[c], self.light.lit, veil)

    def smoke(self, kind, fire):
        """The colours of a puff by billow()'s codes, for steam (0), dust (1) or vapour (2), with a fire 0..9 strong on it."""
        key = (kind, fire)
        found = self.smokes.get(key)
        if found is None:
            light = self.light
            low, high = light.shade, light.lit
            if light.dark > 0.3 and self.camYraw < 400:  # the floodlights reach it too
                low, high = mix(low, rgb(92, 98, 116), 0.6 * light.dark), mix(high, rgb(196, 200, 212), 0.55 * light.dark)
            if kind == 1:
                low, high = mix(low, rgb(104, 88, 74), 0.5), mix(high, rgb(196, 174, 144), 0.6)
            found = []
            for code in range(64):
                sunny = (code >> 3) / 7.0
                colour = mix(low, high, sunny if kind != 2 else 0.5 + 0.5 * sunny)
                if fire:
                    k = fire / 9.0 * (0.26 + 0.74 * ((code & 7) / 7.0) ** 1.3)
                    colour = mix(colour, mix(rgb(214, 92, 44), rgb(255, 170, 86), sunny * 0.45 + k * 0.55), min(0.94, k * 1.2))
                    if k > 0.6:
                        colour = mix(colour, rgb(255, 236, 186), min(0.9, (k - 0.6) * 2.1))
                found.append(colour)
            self.smokes[key] = found
        return found

    def plan_puffs(self, back, cover):
        """What to draw of the billows on one side of the craft, each a shaded picture scaled to size.

        They are gone through from the front, the newest first. cover holds the stretch of each row that solid steam
        already fills, and what lies behind it is left out: there is more steam than screen at liftoff.
        """
        plan = []
        cols, rows = self.cols, self.rows
        mr, mc = self.mr, self.mc
        shapes, coats = self.shapes, self.coats
        if len(coats) > 1500:  # the oldest go; dropping all would mean making a hundred again in one frame
            for key in list(coats)[:400]:
                del coats[key]
        limit = int(self.cols * 0.11)
        for x, y, _, _, size, age, life, _, kind, behind, look in reversed(self.puffs):
            if behind != back:
                continue
            rx, ry = min(limit, int(size / mc + 0.5)), int(size / mr + 0.5)
            cx = self.origin + int((x - self.camX) / mc)
            cy = self.groundRow - int((y - self.camY) / mr)
            if rx < 1 or cx + rx < 0 or cx - rx >= self.cols or cy + ry < 0 or cy - ry >= self.rows:
                continue
            if rx > 9:
                rx -= rx % 2
            ry = max(1, min(ry, int(rx * self.aspect * 1.1) + 1))
            fire = self.heat_at(x, y) if self.fires else 0
            if kind != 2 and age < 0.4 and self.fires:
                fire = min(9, fire + int(7 * (1.0 - age / 0.4)))
            way = -1 if x > 6 else 1 if x < -6 else 0
            key = (look, way, rx, ry, kind, fire)
            coat = coats.get(key)
            if coat is None:
                shape = shapes.get(key[:4])
                if shape is None:
                    if len(shapes) > 700:
                        shapes.clear()
                    shape = shapes[key[:4]] = cut(billow(look, way), rx, ry)
                pal = self.smoke(kind, fire)
                coat = coats[key] = [(dy, dx, [pal[c] for c in codes]) for dy, dx, codes in shape]
            left = (life - age) / (life * (0.3 if kind != 2 else 0.9))
            solid = 8 if left >= 1.0 else int(left * 8)
            if kind == 2:
                solid = min(solid, 3)
            if solid <= 0:
                continue
            for dy, dx, colours in coat:
                r, left = cy + dy, cx + dx
                if not 0 <= r < rows:
                    continue
                a, b = max(0, left), min(cols, left + len(colours))
                lo, hi = cover[r]
                if lo < hi:
                    if a >= lo:
                        a = max(a, hi)
                    elif b <= hi:
                        b = min(b, lo)
                if a >= b:
                    continue
                plan.append((r, a, colours[a - left : b - left], solid))
                if solid >= 8:
                    if a <= hi and b >= lo:
                        cover[r] = (min(a, lo), max(b, hi))
                    elif b - a > hi - lo:
                        cover[r] = (a, b)
        return plan

    def draw_puffs(self, chars, bgs, plan):
        """Draw what plan_puffs() left, from the back forward."""
        for y, x, colours, solid in reversed(plan):
            if solid >= 8:
                self.paint_over(bgs, chars, y, x, colours)
            else:
                self.veil(bgs, y, x, colours, solid)

    def draw_bits(self, chars, fgs, bgs):
        """Water, sparks and gulls."""
        cols, rows = self.cols, self.rows
        last = HEATS - 1
        water = self.grades[0][WATER] if self.grades else WATER
        for x, y, _, _, age, life, kind in self.bits:
            c, r = self.col_of(x), self.row_of(y)
            if not (0 <= c < cols and 0 <= r < rows):
                continue
            f = age / life
            if kind == 0:
                chars[r][c] = "'" if f < 0.4 else "." if f < 0.8 else ","
                fgs[r][c] = water
            else:
                chars[r][c] = "*" if f < 0.5 else "."
                fgs[r][c] = (PLASMA if self.plasma > 0 else FLAME)[max(4, int(last * (1.0 - f * 0.7)))]
        for x, y, _, _, phase in self.gulls:
            c, r = self.col_of(x), self.row_of(y)
            if 0 <= c < cols and 0 <= r < rows:
                beat = math.sin(self.clock * 8 + phase)
                chars[r][c] = "v" if beat > 0.3 else "^" if beat < -0.3 else "-"
                fgs[r][c] = GULL

    def write(self, chars, fgs, col, row, text, colour):
        if 0 <= row < self.rows:
            for i, ch in enumerate(text):
                if 0 <= col + i < self.cols and ch != " ":
                    chars[row][col + i] = ch
                    fgs[row][col + i] = colour

    def clock_text(self):
        count = self.count
        if count is None:
            return ""
        whole = int(abs(count))
        return "T%s%02d:%02d:%02d" % ("-" if count < 0 else "+", whole // 3600, whole // 60 % 60, whole % 60)

    def strip(self):
        """How the telemetry is shown: "" not at all, "graphics" in pixels over a dark band, "text" in characters."""
        if not (self.telemetry and self.ok and self.cols >= 70 and self.rows >= 24):
            return ""
        return "graphics" if self.pixels else "text"

    def draw_telemetry(self, chars, fgs, bgs):
        """In a terminal: the clock, what is happening, and each craft's speed, height, propellant and lit engines."""
        if self.strip() != "text":
            return
        self.write(chars, fgs, 2, 1, self.clock_text().ljust(11) + "  " + self.label, TEXT)
        for i, craft in enumerate((self.booster, self.ship)):
            bars = "  ".join("%s %s" % (name, ("#" * int(level * 10 + 0.5)).ljust(10, ".")) for name, level in (("LOX", craft.lox), ("CH4", craft.ch4)))
            line = "%-7s  %05d KM/H  %05d KM  %s" % (craft.kind.upper(), min(99999, craft.speed * 3.6), craft.alt / 1000.0, bars)
            self.write(chars, fgs, 2, 2 + i, line, TEXT if craft.live else DIM)
        craft = self.follow
        booster = craft.kind == "booster"
        spots = BOOSTER_ENGINES if booster else SHIP_ENGINES
        cx, cy = (14, 12) if booster else (9, 9)
        self.write(chars, fgs, 2, 5, "BOOSTER  %d of 33" % craft.lit if booster else "SHIP  %d of 6" % craft.lit, DIM)
        for i, (dx, dy) in enumerate(spots):
            x, y = cx + dx, cy + dy
            if 0 <= x < self.cols and 0 <= y < self.rows:
                on = i < craft.lit
                chars[y][x] = ("O" if not booster and i >= 3 else "o") if on else "."
                fgs[y][x] = LIT if on else DIM

    # --------------------------------------------------------------- graphics

    def lights(self):
        """Soft light over whatever shines: the sun, the moon, the flames, the plasma and the lamps."""
        cellW, cellH = self.cell
        wide, tall = self.cols * cellW, self.rows * cellH
        light = self.light
        metre = cellH / self.mr  # pixels
        items = []

        def at(x, y):
            return (self.origin + (x - self.camX) / self.mc) * cellW, (self.groundRow - (y - self.camY) / self.mr) * cellH

        def glow(x, y, rx, ry, strength, r, g, b):
            strength = int(min(255, strength))
            if strength > 3 and x + rx > 0 and x - rx < wide and y + ry > 0 and y - ry < tall:
                items.append(("glow", x, y, rx, ry, (strength << 24) | (r << 16) | (g << 8) | b))

        if self.sunHere > -7.0:
            col, row, size = self.sun_place()
            x = (col + 0.5) * cellW
            limb = (self.level + self.drops[max(0, min(self.cols - 1, int(col)))]) * cellH
            y = min(row * cellH, limb)
            up = max(0.0, min(1.0, (self.sunHere + 2.5) / 3.0))
            low = max(0.35, min(1.0, 1.25 - self.sunHere / 18.0))
            air = 1.0 - 0.75 * self.void
            if air > 0.5:
                glow(x, y, 0.24 * wide, 0.3 * tall, 110 * light.glow * low * air * min(1.0, 4.0 * air - 2.0), 255, 178, 104)
            glow(x, y, 0.13 * wide, 0.17 * tall, 150 * up * low, 255, 222, 164)
            glow(x, y, size * cellH * 3.0, size * cellH * 3.0, 235 * up, 255, 246, 224)
            if self.void > 0.4:  # with no air to spread it, the sun is a point with a flare across the lens
                flare = self.void * min(1.0, 3.0 * self.void - 1.2)
                glow(x, y, 0.42 * wide * up, 0.007 * tall, 190 * up * flare, 214, 226, 255)
                glow(x, y, 0.2 * wide, 0.02 * tall, 130 * flare * max(0.3, up), 255, 196, 140)
        moon = self.moon_place()
        if moon:
            x, y, size = (moon[0] + 0.5) * cellW, moon[1] * cellH, moon[2] * cellH
            glow(x, y, size * 6, size * 6, 70 * light.dark, 206, 214, 240)
        dark = light.dark
        dark *= 1.0 - 0.75 * self.booster.burn * (self.phase in ("count", "ascent"))  # the flames and the steam drown them
        if self.camYraw < 170 and dark > 0.1:
            for i, mast in enumerate(MASTS):
                x, y = at(mast, MAST_TOP + 0.6)
                foot, head = at(0.0, 20.0), at(0.0, SHIP_STACKED + 20.0)
                items.append(("poly", [(x, y), (foot[0], foot[1]), (head[0], head[1])], (int(12 * dark) << 24) | 0xDCE6FF))
                glow(x, y, 15 * metre, 15 * metre, 210 * dark, 236, 240, 255)
            for k, (x, y, colour) in enumerate(LAMPS):
                if colour == WHITE:
                    continue
                if colour == RED:
                    if (self.clock + k * 0.35) % 1.8 > 0.9:
                        continue
                    px, py = at(x, y)
                    glow(px, py, 8 * metre, 8 * metre, 200 * dark, 255, 60, 44)
                elif k < 20:
                    px, py = at(x, y)
                    glow(px, py, 5.5 * metre, 5.5 * metre, 130 * dark, 255, 214, 150)
        for craft in (self.booster, self.ship):
            burn = craft.burn
            if burn < 0.05 or not craft.seen:
                continue
            strong = burn * (0.42 + 0.58 * max(light.dark, self.void))
            flicker = 0.92 + 0.08 * math.sin(self.clock * 31.0 + craft.length)
            size = craft.wide
            sinA, cosA = math.sin(craft.angle), math.cos(craft.angle)
            bx, by = craft.base()
            thin = smooth((self.alt - 9000.0) / 50000.0)
            hot = (255, int(150 + 50 * thin), int(78 + 130 * thin))
            for along_, reach, power in ((1.0, 6.0 + 2.6 * size, 210), (4.5, 10.0 + 5.0 * size, 130), (9.0, 26.0 + 11.0 * size, 95)):
                x, y = at(bx - sinA * along_ * size, max(4.0, by - cosA * along_ * size))
                reach = min(reach * metre, wide * (0.07, 0.12, 0.2)[power < 200 and 1 + (power < 100)])
                glow(x, y, reach, reach, power * strong * flicker * (1.0 - 0.45 * thin), *hot)
            x, y = at(bx, by - 1.0)
            glow(x, y, (3.0 + 1.3 * size) * metre, (3.0 + 1.3 * size) * metre, 240 * burn * flicker, 255, 238, 206)
        if self.flash > 0:  # the camera's exposure catches up with the light
            x, y = at(0.0, 14.0)
            glow(x, y, 0.27 * wide, 0.48 * tall, 235 * self.flash, 255, 214, 160)
        if self.hot > 0:
            b = self.booster
            x, y = at(b.x + math.sin(b.angle) * BOOSTER_LEN / 2, b.y + math.cos(b.angle) * BOOSTER_LEN / 2)
            glow(x, y, 70 * metre, 70 * metre, 210 * self.hot, 255, 206, 160)
        if self.plasma > 0.05:
            s, k = self.ship, self.plasma
            sinA, cosA = math.sin(s.angle), math.cos(s.angle)
            for ahead, up, reach, power, colour in ((6, 0, 36, 120, (255, 96, 120)), (5, 12, 20, 150, (255, 186, 140)), (5, -14, 20, 150, (255, 186, 140)), (-26, 11, 36, 80, (196, 60, 150))):
                x, y = at(s.x - cosA * ahead + sinA * up, s.y + sinA * ahead + cosA * up)
                glow(x, y, reach * metre, reach * metre, power * k, *colour)
        return items

    def say(self, items, x, middle, runs, size, align, colour=BRIGHT):
        """Add a line of text whose capitals are centred on the height `middle`. runs is a string or [(string, colour)]."""
        if isinstance(runs, str):
            runs = [(runs.replace(" ", "  "), colour)]  # the face's own space is too thin to part words at these sizes
        items.append(("text", x, middle + 0.35 * size, runs, size, align, True))

    def outline(self, items, shape, x, y, scale, lean, shift, colour, width):
        """Add a craft's outline, leaning as the craft does, turned about the point `shift` metres above its base."""
        sin, cos = math.sin(lean), math.cos(lean)
        items.append(("path", [(x + (r * cos + (s - shift) * sin) * scale, y - ((s - shift) * cos - r * sin) * scale) for r, s in shape], colour, width))

    def panel(self, items, craft, left, top, size):
        """One craft's side of the strip. left is where its captions start; everything else hangs off that."""
        booster = craft.kind == "booster"
        ink = BRIGHT if craft.live else FAINT
        em = 0.15 * size
        for caption, value, unit, at in (("SPEED", craft.speed * 3.6, "KM/H", 0.2), ("ALTITUDE", craft.alt / 1000.0, "KM", 0.385)):
            y = top + at * size
            digits = "%d" % max(0, min(99999, value))
            # five places, as on the broadcast; the empty ones show as faint zeros while the craft is live
            for i in range(5):
                place = i - (5 - len(digits))
                if place >= 0 or craft.live:
                    self.say(items, left + (1.1 - 0.083 * (4 - i)) * size, y, digits[place] if place >= 0 else "0", em, 1, ink if place >= 0 else ZERO)
            self.say(items, left, y, caption, em, 0, ink)
            self.say(items, left + 1.185 * size, y, unit, em, 0, ink)
        thick = 0.06 * size
        x0, x1 = left + 0.29 * size, left + 1.49 * size
        for caption, level, at in (("LOX", craft.lox, 0.62), ("CH4", craft.ch4, 0.78)):
            y = top + at * size
            self.say(items, left, y, caption, 0.106 * size, 0, ink)
            items.append(("line", x0, y, x1, y, TRACK, thick))
            if level > 0.004:
                items.append(("line", x0, y, x0 + (x1 - x0) * min(1.0, level), y, ink, thick))

        # the engines, seen from below: a disc for one that is lit, a ring for one that is not
        cx, cy = (left - 0.6 * size, top + 0.49 * size) if booster else (left + 2.15 * size, top + 0.575 * size)
        thin = max(1.0, 0.007 * size)
        for i, (dx, dy, r) in enumerate(BOOSTER_DOTS if booster else SHIP_DOTS):
            if i < craft.firing and craft.live:
                items.append(("disc", cx + dx * size, cy + dy * size, r * size, ink))
            else:
                items.append(("ring", cx + dx * size, cy + dy * size, r * size - thin / 2, ink, thin))

        # which way it leans, against a level line
        x, y = left + (2.25 if booster else -0.66) * size, top + 0.53 * size
        items.append(("line", x - 0.46 * size, y, x + 0.46 * size, y, HORIZON if craft.live else HORIZON_FAINT, max(1.0, 0.005 * size)))
        line = max(1.2, 0.009 * size)
        if booster and self.joined:
            scale = 0.586 * size / (BOOSTER_LEN + SHIP_LEN)
            middle = (BOOSTER_LEN + SHIP_LEN) / 2
            self.outline(items, BOOSTER_SHAPE, x, y, scale, craft.lean, middle, ink, line)
            self.outline(items, SHIP_SHAPE, x, y, scale, craft.lean, middle - BOOSTER_LEN, ink, line)
        elif booster:
            self.outline(items, BOOSTER_SHAPE, x, y, 0.52 * size / BOOSTER_LEN, craft.lean, BOOSTER_LEN / 2, ink, line)
        else:
            self.outline(items, SHIP_SHAPE, x, y, 0.55 * size / SHIP_LEN, craft.lean, SHIP_LEN / 2, ink, line)

    def graphics(self):
        """Light over the picture, then the strip of telemetry a launch broadcast shows, over a dark band."""
        if not (self.ok and self.pixels and self.back):
            return []
        items = self.lights()
        if self.strip() != "graphics":
            return items
        cellW, cellH = self.cell
        wide, tall = self.cols * cellW, self.rows * cellH
        band = self.bandRows * cellH
        size = min(band, wide * 0.1)  # the strip is laid out against this height, and narrow screens shrink it
        top = tall - band + (band - size) / 2.0
        items.append(("rect", -cellW, tall - band, wide + 2 * cellW, band + cellH, BAND_SHADE))
        self.panel(items, self.booster, 1.175 * size, top, size)
        self.panel(items, self.ship, wide - 2.69 * size, top, size)
        middle = wide / 2.0
        # the clock, one character to a place so it holds still as the digits change
        clock = self.clock_text()
        em = 0.213 * size
        places = [0.28 if ch == ":" else 0.56 for ch in clock]
        x = middle - sum(places) * em / 2.0
        for ch, place in zip(clock, places):
            self.say(items, x + place * em / 2.0, top + 0.385 * size, ch, em, 1)
            x += place * em
        self.say(items, middle, top + 0.645 * size, "STARSHIP FLIGHT TEST", 0.097 * size, 1)
        self.say(items, middle, top + 0.85 * size, self.label, 0.085 * size, 1, SOFT)
        return items

    def features(self):
        return [(Starship, name) for name in ("draw_sky", "draw_pad", "draw_arm", "draw_craft", "draw_plume", "draw_puffs", "draw_telemetry")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        cols, rows = self.cols, self.rows
        if not self.ok:
            shades = [mix(DAY_TOP, DAY_LOW, y / max(1, rows - 1)) for y in range(rows)]
            return [[" "] * cols for _ in range(rows)], [[c] * cols for c in shades], [[c] * cols for c in shades]
        bgs = self.far_view()
        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[WHITE] * cols for _ in range(rows)]
        b, s = self.booster, self.ship
        self.draw_sky(chars, fgs, bgs)
        near = self.camYraw < TOWER_TOP + 24
        if near:
            self.draw_pad(chars, fgs, bgs)
            self.draw_lamps(bgs)
            self.draw_arm(chars, fgs, bgs, False)
            self.draw_tower_parts(chars, fgs, bgs)
        cover = [(0, 0)] * rows
        front = self.plan_puffs(False, cover)
        self.draw_puffs(chars, bgs, self.plan_puffs(True, cover))
        if s.seen:
            self.draw_plasma(chars, fgs, bgs, s)
        for craft in (b, s):
            if craft.seen:
                self.draw_plume(chars, fgs, bgs, craft)
        for craft in (b, s):
            if craft.seen:
                self.draw_craft(chars, fgs, bgs, craft)
        self.draw_vapour(bgs, b)
        if near:
            self.draw_arm(chars, fgs, bgs, True)
        self.draw_puffs(chars, bgs, front)
        self.draw_bits(chars, fgs, bgs)
        self.draw_telemetry(chars, fgs, bgs)
        return chars, fgs, bgs

    # ----------------------------------------------------------------- input

    def key(self, key):
        if key in ("n", " "):
            if self.ok:
                self.t = SECONDS[self.phase]
        elif key == "t":
            self.telemetry = not self.telemetry

    def click(self, col, row, button):
        if not (0 <= col < self.cols and 0 <= row < self.rows) or not self.ok:
            return
        x = self.camX + (col + 0.5 - self.origin) * self.mc
        y = max(2.0, self.camY + (self.groundRow - row - 0.5) * self.mr)
        if button == 1:
            for _ in range(self.rng.randint(3, 6)):
                side = self.rng.choice((-1, 1))
                self.gulls.append([x + self.rng.uniform(-6, 6), y + self.rng.uniform(-3, 3), side * self.rng.uniform(9, 15), self.rng.uniform(3, 8), self.rng.uniform(0, TAU)])
        else:
            self.puff(x, y, self.rng.uniform(-4, 4), 2.0, 3.0, self.rng.uniform(2, 4), 2, 8.0)


SCENE = Starship
