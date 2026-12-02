"""Kitten on a train: a kitten in big white headphones nods along on a patterned seat.

The picture is a still frame turned into character cells (see kitten_art.py),
zoomed in on the kitten until it fills the screen. On top of it the head nods to
the beat, the view slides past whatever is showing of the window and notes drift
up from the headphones. Left click pets the kitten (or sends a burst
of notes when you miss), right click tosses a treat. Up and down change the
tempo, s changes the song, t sends the train through a tunnel, m or space makes
it sing.
"""

import math

from engine import Scene, mix, rgb, shade

from .kitten_art import HEIGHT, PALETTE, PIXELS, WIDTH

TAU = math.tau
TEMPOS = [66, 84, 104, 124, 146]  # beats a minute
DEFAULT_TEMPO = 2
MAX_NOTES = 60
TUNNEL_SECONDS = 5.0
PORTAL_SECONDS = 0.35

# A cell whose pixels differ by more than this in brightness gets a character
# in the lighter colour over the darker one; the ramp says how much of it is light.
CONTRAST = 46.0
RAMP = ".:-=+*"
SOFTEN = 0.3  # how far a character's colour is pulled toward its cell, to calm the speckle
FILL = 1.0  # 0 shows the whole picture, 1 zooms until it fills the screen
FOCUS = (136, 192)  # the picture pixel kept in the middle when zoomed
GAMMA = 0.8  # below 1 lifts the dark picture
SIDE_GRID = (5, 7)  # the dim backdrop beside the picture is this many blocks
SIDE_SHADE = 0.28

# Places in the picture, in its own pixels.
HEAD = (98, 146, 177, 214)  # left, top, right, bottom of the head and headphones
BODY = (95, 146, 182, 248)
CUPS = ((104, 184), (169, 184))
TREAT_SPOT = (112, 246)
WINDOW_RIGHT = 84
WINDOW_BOTTOM = 152

TUNNEL = rgb(14, 10, 12)
LAMP = rgb(250, 214, 120)
HEART = rgb(255, 120, 170)
TREAT = rgb(240, 196, 120)
# note colours, one list per song
SONGS = [
    [rgb(255, 150, 200), rgb(255, 226, 140), rgb(150, 220, 255)],
    [rgb(170, 240, 180), rgb(255, 240, 200), rgb(120, 200, 255)],
    [rgb(255, 170, 110), rgb(255, 120, 150), rgb(250, 230, 120)],
    [rgb(200, 170, 255), rgb(150, 230, 240), rgb(255, 190, 230)],
]

RED = [255.0 * (((c >> 16) & 255) / 255.0) ** GAMMA for c in PALETTE]
GREEN = [255.0 * (((c >> 8) & 255) / 255.0) ** GAMMA for c in PALETTE]
BLUE = [255.0 * ((c & 255) / 255.0) ** GAMMA for c in PALETTE]
LIGHT = [0.3 * r + 0.59 * g + 0.11 * b for r, g, b in zip(RED, GREEN, BLUE)]


def average(indices):
    """Mean colour of some palette indices, rounded a little so near-equal cells match."""
    n = len(indices)
    r = int(sum(RED[k] for k in indices) / n) & 0xF8
    g = int(sum(GREEN[k] for k in indices) / n) & 0xF8
    b = int(sum(BLUE[k] for k in indices) / n) & 0xF8
    return (r << 16) | (g << 8) | b


def in_window(x, y):
    """Whether a picture pixel is glass: left of the frame and above the sill."""
    edge = WINDOW_RIGHT - max(0.0, y - 122) * 0.45
    return x < edge and y < WINDOW_BOTTOM - 0.11 * x


class TrainKitten(Scene):
    name = "kitten on a train"
    keys = "up/dn tempo  click pet  rclick treat  s song  t tunnel"

    def __init__(self, rng):
        self.rng = rng
        self.cols = 0
        self.rows = 0
        self.clock = 0.0
        self.beat = 0.0
        self.tempo = DEFAULT_TEMPO
        self.song = 0
        self.travel = 0.0
        self.mood = "bob"
        self.moodTime = 0.0
        self.nextMood = rng.uniform(5.0, 10.0)
        self.notes = []
        self.nextNote = 0.5
        self.side = 0
        self.treat = None
        self.tunnel = 0.0  # seconds of tunnel left
        self.nextTunnel = rng.uniform(40.0, 80.0)

    # ---- the still picture, converted once per size

    def resize(self, cols, rows):
        self.cols, self.rows = cols, rows
        # Picture pixels per column (a cell is twice as tall as it is wide): somewhere between
        # showing the whole picture and filling the screen, then cut out around the kitten.
        whole = max(WIDTH / cols, HEIGHT / (rows * 2.0))
        full = min(WIDTH / cols, HEIGHT / (rows * 2.0))
        scale = whole ** (1.0 - FILL) * full**FILL
        wide = self.wide = max(1, min(cols, round(WIDTH / scale)))
        high = self.high = max(1, min(rows, round(HEIGHT / (scale * 2.0))))
        left = self.left = (cols - wide) // 2
        top = self.top = (rows - high) // 2
        spanX, spanY = min(float(WIDTH), wide * scale), min(float(HEIGHT), high * scale * 2.0)
        viewX = self.viewX = min(max(0.0, FOCUS[0] - spanX / 2), WIDTH - spanX)
        viewY = self.viewY = min(max(0.0, FOCUS[1] - spanY / 2), HEIGHT - spanY)
        self.spanX, self.spanY = spanX, spanY

        # Beside the picture: a few big dim blocks of its own colours.
        gridW, gridH = SIDE_GRID
        blocks = []
        for j in range(gridH):
            y0, y1 = j * HEIGHT // gridH, (j + 1) * HEIGHT // gridH
            row = []
            for i in range(gridW):
                x0, x1 = i * WIDTH // gridW, (i + 1) * WIDTH // gridW
                sample = [PIXELS[y * WIDTH + x] for y in range(y0, y1, 4) for x in range(x0, x1, 4)]
                row.append(shade(average(sample), SIDE_SHADE))
            blocks.append(row)
        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]
        bgs = [[blocks[y * gridH // rows][x * gridW // cols] for x in range(cols)] for y in range(rows)]

        for j in range(high):
            y0 = min(HEIGHT - 1, int(viewY + j * spanY / high))
            y1 = min(HEIGHT, max(y0 + 1, int(viewY + (j + 1) * spanY / high)))
            for i in range(wide):
                x0 = min(WIDTH - 1, int(viewX + i * spanX / wide))
                x1 = min(WIDTH, max(x0 + 1, int(viewX + (i + 1) * spanX / wide)))
                cell = []
                for y in range(y0, y1):
                    cell.extend(PIXELS[y * WIDTH + x0 : y * WIDTH + x1])
                mean = sum(LIGHT[k] for k in cell) / len(cell)
                light = [k for k in cell if LIGHT[k] > mean]
                dark = [k for k in cell if LIGHT[k] <= mean]
                x, y = left + i, top + j
                if (
                    not light
                    or not dark
                    or sum(LIGHT[k] for k in light) / len(light) - sum(LIGHT[k] for k in dark) / len(dark) < CONTRAST
                ):
                    bgs[y][x] = average(cell)
                    continue
                part = len(light) / len(cell)
                if part > 0.5:
                    light, dark, part = dark, light, 1.0 - part
                bgs[y][x] = average(dark)
                fgs[y][x] = mix(average(light), bgs[y][x], SOFTEN)
                chars[y][x] = RAMP[min(len(RAMP) - 1, int(part * 2 * len(RAMP)))]
        self.base = (chars, fgs, bgs)

        # The glass, as runs of cells: the view is slid along each run.
        self.pane = []
        for j in range(high):
            py = viewY + (j + 0.5) * spanY / high
            run = [left + i for i in range(wide) if in_window(viewX + (i + 0.5) * spanX / wide, py)]
            if run:
                self.pane.append((top + j, run))
        # Zoomed in, part of the head can lie off the screen; keep the box on it.
        self.headBox = (
            max(0, self.cell_x(HEAD[0])),
            max(0, self.cell_y(HEAD[1])),
            min(cols, self.cell_x(HEAD[2])),
            min(rows, self.cell_y(HEAD[3])),
        )
        self.notes = []
        self.treat = None

    def cell_x(self, px):
        return self.left + int((px - self.viewX) * self.wide / self.spanX)

    def cell_y(self, py):
        return self.top + int((py - self.viewY) * self.high / self.spanY)

    # ---- things that happen

    def set_mood(self, mood, seconds):
        self.mood = mood
        self.moodTime = seconds

    def nod(self):
        """How far the head is moved this frame, in cells: (across, down)."""
        up = -1 if (self.beat % 1.0) < 0.5 else 0
        if self.mood == "sing":
            return (1 if int(self.beat) % 4 < 2 else -1), up
        if self.mood == "look":
            return -1, 0
        if self.mood == "purr":
            return 0, -1 if (self.beat % 2.0) < 1.0 else 0
        if self.mood == "munch":
            return 0, 1 if int(self.clock * 6) % 2 else 0
        return 0, up

    def add_note(self, big=False, heart=False):
        if len(self.notes) >= MAX_NOTES or not self.cols:
            return
        rng = self.rng
        self.side = 1 - self.side
        cup = CUPS[self.side]
        drift = (-1 if self.side == 0 else 1) * rng.uniform(0.4, 2.2) * self.wide / 60.0
        text = "<3" if heart else rng.choice(("dd", "bb", "d*") if big else ("d", "b", "*", "dd"))
        colour = HEART if heart else rng.choice(SONGS[self.song])
        self.notes.append(
            [
                self.cell_x(cup[0]) + rng.uniform(-1, 1),
                float(self.cell_y(cup[1]) - 1),
                drift,
                rng.uniform(2.0, 3.4) * max(0.4, self.high / 54.0),
                0.0,
                rng.uniform(2.5, 4.5),
                text,
                colour,
            ]
        )

    def pet(self):
        self.set_mood("purr", 3.5)
        for _ in range(3):
            self.add_note(heart=True)

    def sing(self):
        self.set_mood("sing", 3.0)
        for _ in range(4):
            self.add_note(big=True)

    def toss_treat(self, col=None):
        if self.treat is not None or not self.cols:
            return
        landX = float(self.cell_x(TREAT_SPOT[0]))
        self.treat = [float(col if col is not None else landX), float(self.top), landX, False]

    def enter_tunnel(self):
        if self.tunnel <= 0:
            self.tunnel = TUNNEL_SECONDS
            self.set_mood("look", 1.8)

    def step(self, dt):
        rng = self.rng
        self.clock += dt
        self.beat += dt * TEMPOS[self.tempo] / 60.0
        self.travel += dt

        self.moodTime -= dt
        if self.mood != "bob" and self.moodTime <= 0:
            self.mood = "bob"
        self.nextMood -= dt
        if self.nextMood <= 0:
            self.nextMood = rng.uniform(6.0, 14.0)
            if self.mood == "bob":
                if rng.random() < 0.7:
                    self.set_mood("sing", rng.uniform(3.0, 6.0))
                else:
                    self.set_mood("look", rng.uniform(2.0, 4.0))

        self.nextNote -= dt
        if self.nextNote <= 0 and self.mood != "munch":
            gap = 60.0 / TEMPOS[self.tempo]
            self.nextNote = gap * (0.5 if self.mood == "sing" else 1.0) * rng.choice((1, 1, 2))
            self.add_note(big=self.mood == "sing" and rng.random() < 0.4, heart=self.mood == "purr")
        for note in self.notes:
            note[4] += dt
            note[0] += (note[2] + 1.4 * math.sin(note[4] * 3.0)) * dt
            note[1] -= note[3] * dt
        self.notes = [n for n in self.notes if n[4] < n[5] and n[1] > -1]

        if self.treat is not None:
            treat = self.treat
            landY = float(self.cell_y(TREAT_SPOT[1]))
            if not treat[3]:
                treat[1] += max(8.0, self.high * 0.5) * dt
                treat[0] += (treat[2] - treat[0]) * min(1.0, 3.0 * dt)
                if treat[1] >= landY:
                    treat[1], treat[0], treat[3] = landY, treat[2], True
                    self.set_mood("munch", 2.4)
            elif self.mood != "munch" or self.moodTime < 0.9:
                self.treat = None
                self.pet()

        self.nextTunnel -= dt
        if self.nextTunnel <= 0:
            self.nextTunnel = rng.uniform(50.0, 110.0)
            self.enter_tunnel()
        self.tunnel = max(0.0, self.tunnel - dt)

    # ---- drawing

    def draw_window(self, chars, fgs, bgs):
        """Slide the view along each run of glass, mirrored at the ends so it never jumps."""
        baseChars, baseFgs, baseBgs = self.base
        left = self.tunnel
        if left > TUNNEL_SECONDS - PORTAL_SECONDS:
            darkFrom, darkTo = 1.0 - (TUNNEL_SECONDS - left) / PORTAL_SECONDS, 1.0
        elif left > PORTAL_SECONDS:
            darkFrom, darkTo = 0.0, 1.0
        elif left > 0:
            darkFrom, darkTo = 0.0, left / PORTAL_SECONDS
        else:
            darkFrom = darkTo = -1.0
        shift = int(self.travel * self.wide * 0.11)
        lampRow = self.pane[len(self.pane) // 4][0] if self.pane else -1
        for y, run in self.pane:
            n = len(run)
            for i, x in enumerate(run):
                if darkFrom <= i / n < darkTo:
                    bgs[y][x] = TUNNEL
                    chars[y][x] = "=" if y == lampRow and (i + shift * 3) % 23 < 4 else " "
                    fgs[y][x] = LAMP
                    continue
                k = (i + shift) % (2 * n)
                source = run[k if k < n else 2 * n - 1 - k]
                chars[y][x] = baseChars[y][source]
                fgs[y][x] = baseFgs[y][source]
                bgs[y][x] = baseBgs[y][source]

    def draw_head(self, chars, fgs, bgs):
        """Redraw the head a cell away from where the picture has it, to nod and sway."""
        across, down = self.nod()
        if not (across or down):
            return
        baseChars, baseFgs, baseBgs = self.base
        x0, y0, x1, y1 = self.headBox
        cols, rows = self.cols, self.rows
        reach = max(1, round((y1 - y0) / 14.0))  # a bigger head moves further
        across, down = across * reach, down * reach
        for y in range(max(0, y0 - reach), min(rows, y1 + reach)):
            for x in range(max(0, x0 - reach), min(cols, x1 + reach)):
                fromX, fromY = x - across, y - down
                inside = x0 <= x < x1 and y0 <= y < y1
                if not (x0 <= fromX < x1 and y0 <= fromY < y1):
                    if not inside:
                        continue
                    # a cell the head moved off: repeat its edge, which is seat or neck
                    fromX = min(max(fromX, x0), x1 - 1)
                    fromY = min(max(fromY, y0), y1 - 1)
                chars[y][x] = baseChars[fromY][fromX]
                fgs[y][x] = baseFgs[fromY][fromX]
                bgs[y][x] = baseBgs[fromY][fromX]

    def draw_notes(self, chars, fgs, bgs):
        cols, rows = self.cols, self.rows
        for nx, ny, _, _, age, life, text, colour in self.notes:
            y = int(ny)
            if not 0 <= y < rows:
                continue
            fade = max(0.0, (age / life - 0.6) / 0.4)
            for i, ch in enumerate(text):
                x = int(nx) + i
                if 0 <= x < cols:
                    chars[y][x] = ch
                    fgs[y][x] = mix(colour, bgs[y][x], fade)
        if self.treat is not None:
            x, y = int(self.treat[0]), int(self.treat[1])
            if 0 <= x < cols and 0 <= y < rows:
                chars[y][x] = "*"
                fgs[y][x] = TREAT

    def features(self):
        return [(TrainKitten, "draw_head"), (TrainKitten, "draw_window"), (TrainKitten, "draw_notes")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        chars = [row[:] for row in self.base[0]]
        fgs = [row[:] for row in self.base[1]]
        bgs = [row[:] for row in self.base[2]]
        self.draw_window(chars, fgs, bgs)
        self.draw_head(chars, fgs, bgs)
        self.draw_notes(chars, fgs, bgs)
        return chars, fgs, bgs

    def key(self, key):
        if key in ("up", "+", "="):
            self.tempo = min(len(TEMPOS) - 1, self.tempo + 1)
        elif key in ("down", "-", "_"):
            self.tempo = max(0, self.tempo - 1)
        elif key == "s":
            self.song = (self.song + 1) % len(SONGS)
            self.sing()
        elif key == "t":
            self.enter_tunnel()
        elif key in ("m", " "):
            self.sing()

    def click(self, col, row, button):
        if button != 1:
            self.toss_treat(col)
        elif self.cell_x(BODY[0]) <= col <= self.cell_x(BODY[2]) and self.cell_y(BODY[1]) <= row <= self.cell_y(BODY[3]):
            self.pet()
        else:
            for _ in range(5):
                self.add_note(big=True)


SCENE = TrainKitten
