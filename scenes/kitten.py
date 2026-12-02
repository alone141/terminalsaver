"""Kitten on a train: a kitten in big white headphones and heart glasses nods along on a seat.

A dark carriage: warm light flickers through the window as the train moves, the
kitten nods to the beat on a blue patterned seat, and notes drift up from the
headphones. Left click pets it (or sends a burst of notes when you miss), right
click tosses a treat. Up and down change the tempo, s changes the song, t sends
the train through a tunnel, m or space makes it sing.

Every shape is placed in the coordinates of the 211x374 picture the scene was
drawn from ("picture pixels"), and view() maps those onto the screen, so the
layout holds at any size and simply runs off the edges like the original shot.
"""

import math

from engine import Scene, mix, rgb

TAU = math.tau
TEMPOS = [66, 84, 104, 124, 146]  # beats a minute
DEFAULT_TEMPO = 2
MAX_NOTES = 60
TUNNEL_SECONDS = 5.0
PORTAL_SECONDS = 0.35

# The view: picture pixels per column on a 54-row screen, and the picture point
# that sits at CENTRE of the screen (as fractions of its width and height).
ZOOM = 2.0
ANCHOR = (137.0, 200.0)
CENTRE = (0.57, 0.5)
MIN_SPAN = 170.0  # never show less of the picture's width than this
PANE_RIGHT = 84.0  # picture column where the glass meets its frame

WALL = rgb(30, 16, 14)
WALL_DARK = rgb(12, 8, 10)
FLOOR = rgb(8, 6, 8)
FRAME = rgb(196, 192, 204)
FRAME_DARK = rgb(110, 102, 112)
GLASS = [rgb(84, 74, 58), rgb(122, 104, 84), rgb(178, 146, 120), rgb(236, 204, 168), rgb(255, 244, 220)]
TUNNEL = rgb(14, 10, 12)
LAMP = rgb(250, 214, 120)

SEAT = rgb(38, 48, 168)
SEAT_LIT = rgb(50, 64, 190)
SEAT_SHADE = rgb(26, 32, 122)
SEAT_FOLD = rgb(32, 40, 146)
NAVY = rgb(16, 20, 84)
BAG = rgb(178, 130, 98)
BAG_SHADE = rgb(134, 96, 72)
BAG_LINE = rgb(98, 70, 54)

FUR_LIGHT = rgb(234, 204, 168)
FUR = rgb(170, 136, 110)
FUR_DARK = rgb(108, 86, 74)
CHEST = rgb(226, 180, 158)
NOSE = rgb(62, 44, 44)
MOUTH = rgb(214, 96, 120)
PHONES = rgb(244, 244, 248)
PHONES_SHADE = rgb(196, 200, 220)
BAND_UNDER = rgb(118, 128, 180)
GLASSES = rgb(240, 112, 172)
GLASSES_LIT = rgb(255, 176, 214)
HEART = rgb(255, 120, 170)
TREAT = rgb(240, 196, 120)
# note colours, one list per song
SONGS = [
    [rgb(255, 150, 200), rgb(255, 226, 140), rgb(150, 220, 255)],
    [rgb(170, 240, 180), rgb(255, 240, 200), rgb(120, 200, 255)],
    [rgb(255, 170, 110), rgb(255, 120, 150), rgb(250, 230, 120)],
    [rgb(200, 170, 255), rgb(150, 230, 240), rgb(255, 190, 230)],
]

# Doodles on the seat fabric, one letter per cell.
INK = {
    "#": rgb(232, 232, 242),
    "g": rgb(96, 200, 96),
    "G": rgb(52, 150, 70),
    "p": rgb(214, 84, 150),
    "c": rgb(244, 226, 190),
    "o": rgb(236, 150, 84),
}
DOODLES = {
    "ring": [" ## ", "#  #", " ## "],
    "gem": ["  g  ", " ggG ", "gggGG", " ggG ", "  g  "],
    "cup": ["#  #", "#  #", " ## ", " ## ", "####"],
    "cake": [" o o ", " ccc ", "#####", "ccccc", "#####"],
    "crown": ["p p p", "ppppp", "ppppp"],
    "knot": [" ## ", "#  #", "# ##", " ## "],
    "star": [" # ", "###", " # "],
    "house": [" # ", "###", "# #", "###"],
    "wave": ["## #", " ## "],
    "tick": ["#  ", "###"],
    "bow": ["# #", " # "],
}
# where the big ones sit on the seat back, in picture pixels (left, top)
BACK_DOODLES = [
    ("gem", 128, 98),
    ("cup", 143, 92),
    ("cake", 190, 92),
    ("ring", 111, 134),
    ("ring", 167, 128),
    ("crown", 186, 152),
    ("knot", 198, 204),
    ("house", 232, 110),
    ("star", 222, 176),
    ("ring", 250, 148),
    ("cup", 262, 196),
    ("star", 150, 60),
    ("house", 180, 48),
    ("wave", 216, 60),
]


def cushion_top(px):
    """Height of the cushion's back edge at a picture column: it slants down to a tip at the left."""
    return 236.0 if px >= 100 else 236.0 + (100 - px) * 0.33


def cushion_front(px):
    return 276.0 + (px - 22) * 0.24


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
        self.glint = 0.0
        self.tunnel = 0.0  # seconds of tunnel left
        self.nextTunnel = rng.uniform(40.0, 80.0)
        self.scale = 1.0
        self.x0 = self.y0 = 0.0
        self.lampRow = 0

    # ---- picture pixels <-> cells

    def view(self, cols, rows):
        """Set the scale: a column is `scale` picture pixels wide, a row twice that tall."""
        self.scale = max(ZOOM * 54.0 / rows, MIN_SPAN / cols)
        self.x0 = ANCHOR[0] - CENTRE[0] * cols * self.scale
        self.y0 = ANCHOR[1] - CENTRE[1] * rows * 2.0 * self.scale

    def col(self, px):
        return int(math.floor((px - self.x0) / self.scale))

    def row(self, py):
        return int(math.floor((py - self.y0) / (2.0 * self.scale)))

    # ---- the still parts

    def backdrop(self, px, py):
        """Colour of the carriage at a picture pixel, and whether it is window glass."""
        # paper bags on the floor
        if 6 <= px <= 90 and py >= 304 - (px - 6) * 0.09:
            return (BAG_SHADE if px > 70 else BAG), False
        if px >= 150 and py >= 338 + (px - 150) * 0.05:
            return (BAG_SHADE if px < 158 else BAG), False
        # cushion: a lit top, then its front face
        if px >= 20:
            top, front = cushion_top(px), cushion_front(px)
            if top <= py < front:
                return (SEAT_LIT if py < top + (front - top) * 0.45 else SEAT), False
            if front <= py < front + 13:
                return NAVY, False
        # seat back, leaning a little, darker low on the right where it folds
        edge = 118 - (py - 45) * 0.105
        if px >= edge and 45 - (px - 118) * 0.08 <= py < 240:
            if px < edge + 5:
                return SEAT_SHADE, False
            if px > 172 + (236 - py) * 0.5 and py > 150:
                return SEAT_FOLD, False
            return (SEAT_LIT if py < 80 else SEAT), False
        # window: glass, then its pale frame, rounded at the lower right
        sill = 152 - 0.11 * px
        if px < PANE_RIGHT - max(0.0, py - 122) * 0.45 and py < sill:
            return GLASS[0], True
        if px < 96 - max(0.0, py - 126) * 0.5 and py < sill + 9:
            return (FRAME if px < 91 - max(0.0, py - 126) * 0.5 and py < sill + 5 else FRAME_DARK), False
        if py > 300:
            return FLOOR, False
        return mix(WALL, WALL_DARK, min(1.0, max(0.0, int((py - 150) / 30.0) / 5.0))), False

    def resize(self, cols, rows):
        self.cols, self.rows = cols, rows
        rng = self.rng
        self.view(cols, rows)
        scale = self.scale
        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]
        bgs = []
        self.glass = []  # (column, row, picture x, picture y) of every pane cell
        for y in range(rows):
            py = self.y0 + (y + 0.5) * 2.0 * scale
            line = []
            for x in range(cols):
                px = self.x0 + (x + 0.5) * scale
                colour, glass = self.backdrop(px, py)
                line.append(colour)
                if glass:
                    self.glass.append((x, y, px, py))
            bgs.append(line)
        if self.glass:
            self.lampRow = sorted(y for _, y, _, _ in self.glass)[len(self.glass) // 3]

        # doodles: the big ones where the original has them, small ones scattered on the cushion
        fabric = (SEAT, SEAT_LIT)
        placed = [(name, self.col(px), self.row(py)) for name, px, py in BACK_DOODLES]
        for _ in range(cols * rows // 260):
            px = self.x0 + rng.uniform(0, cols) * scale
            py = rng.uniform(cushion_top(px) + 4, max(cushion_top(px) + 5, cushion_front(px) - 6))
            placed.append((rng.choice(("wave", "tick", "bow", "ring", "star")), self.col(px), self.row(py)))
        for name, x0, y0 in placed:
            art = DOODLES[name]
            cells = [(x0 + i, y0 + j, ink) for j, line in enumerate(art) for i, ink in enumerate(line) if ink != " "]
            if all(0 <= x < cols and 0 <= y < rows and bgs[y][x] in fabric for x, y, _ in cells):
                for x, y, ink in cells:
                    bgs[y][x] = INK[ink]

        # bag details: a rim, a fold and handles
        y = self.row(306)
        for i in range(max(0, self.col(10)), min(cols, self.col(70))):
            if 0 <= y < rows and bgs[y][i] == BAG:
                chars[y][i], fgs[y][i] = "_", BAG_LINE
        fold = self.col(70)
        for j in range(max(0, y + 1), rows):
            if 0 <= fold < cols and bgs[j][fold] in (BAG, BAG_SHADE):
                chars[j][fold], fgs[j][fold] = "|", BAG_LINE
        for handle in (self.col(22), self.col(46)):
            for i, ch in enumerate(",--."):
                if 0 <= handle + i < cols and 0 <= y - 1 < rows and bgs[y - 1][handle + i] not in (BAG, BAG_SHADE):
                    chars[y - 1][handle + i], fgs[y - 1][handle + i] = ch, BAG_LINE
        self.base = (chars, fgs, bgs)
        self.notes = []
        self.treat = None

    # ---- things that happen

    def set_mood(self, mood, seconds):
        self.mood = mood
        self.moodTime = seconds

    def nod(self):
        """How far the head is from rest this frame, in picture pixels: (across, down)."""
        up = -3.2 * max(0.0, math.sin(self.beat * TAU))
        if self.mood == "sing":
            return 3.0 * math.sin(self.beat * math.pi), up * 1.4 - 1.0
        if self.mood == "look":
            return -3.0, 0.0
        if self.mood == "purr":
            return 0.0, -2.0 * max(0.0, math.sin(self.beat * math.pi))
        if self.mood == "munch":
            return -3.0, 6.0 + 1.5 * math.sin(self.clock * 14.0)
        return 0.0, up

    def add_note(self, big=False, heart=False):
        if len(self.notes) >= MAX_NOTES or not self.cols:
            return
        rng = self.rng
        self.side = 1 - self.side
        px, py = ((102, 168), (172, 170))[self.side]
        drift = (-1 if self.side == 0 else 1) * rng.uniform(0.5, 2.5)
        text = "<3" if heart else rng.choice(("dd", "bb", "d*") if big else ("d", "b", "*", "dd"))
        colour = HEART if heart else rng.choice(SONGS[self.song])
        self.notes.append(
            [self.col(px) + rng.uniform(-1, 1), float(self.row(py)), drift, rng.uniform(2.2, 3.6), 0.0, rng.uniform(2.5, 4.5), text, colour]
        )

    def pet(self):
        self.set_mood("purr", 3.5)
        self.glint = 1.2
        for _ in range(3):
            self.add_note(heart=True)

    def sing(self):
        self.set_mood("sing", 3.0)
        for _ in range(4):
            self.add_note(big=True)

    def toss_treat(self, col=None):
        if self.treat is not None or not self.cols:
            return
        landX = float(self.col(112))
        self.treat = [float(col if col is not None else landX), 0.0, landX, False]

    def enter_tunnel(self):
        if self.tunnel <= 0:
            self.tunnel = TUNNEL_SECONDS
            self.set_mood("look", 1.8)

    def step(self, dt):
        rng = self.rng
        self.clock += dt
        self.beat += dt * TEMPOS[self.tempo] / 60.0
        self.travel += dt
        self.glint = max(0.0, self.glint - dt)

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
            if rng.random() < 0.5:
                self.glint = 1.0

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
            landY = float(self.row(246))
            if not treat[3]:
                treat[1] += max(8.0, self.rows * 0.5) * dt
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

    def blob(self, frame, px, py, rx, ry, colour, ch=" ", fg=0):
        """Fill an ellipse given in picture pixels.

        colour is a packed colour, or a function of the offset from the centre
        (each from -1 to 1) returning one.
        """
        chars, fgs, bgs = frame
        scale = self.scale
        rx, ry = max(rx, 0.55 * scale), max(ry, 1.05 * scale)
        for y in range(max(0, self.row(py - ry)), min(self.rows, self.row(py + ry) + 1)):
            dy = (self.y0 + (y + 0.5) * 2.0 * scale - py) / ry
            if abs(dy) > 1.0:
                continue
            for x in range(max(0, self.col(px - rx)), min(self.cols, self.col(px + rx) + 1)):
                dx = (self.x0 + (x + 0.5) * scale - px) / rx
                if dx * dx + dy * dy <= 1.0:
                    bgs[y][x] = colour(dx, dy) if callable(colour) else colour
                    chars[y][x] = ch
                    fgs[y][x] = fg

    def mark(self, frame, px, py, ch, fg):
        """Write a character over the colour already at a picture pixel."""
        x, y = self.col(px), self.row(py)
        if 0 <= x < self.cols and 0 <= y < self.rows:
            frame[0][y][x] = ch
            frame[1][y][x] = fg

    def draw_window(self, chars, fgs, bgs):
        """Light through the glass: soft bright patches sliding past, brighter higher up."""
        left = self.tunnel
        width = PANE_RIGHT - self.x0
        # The tunnel mouth crosses the pane from the right on the way in and leaves to the left.
        if left <= 0:
            darkFrom, darkTo = 1e9, 1e9
        elif left > TUNNEL_SECONDS - PORTAL_SECONDS:
            darkFrom, darkTo = PANE_RIGHT - width * (TUNNEL_SECONDS - left) / PORTAL_SECONDS, 1e9
        elif left > PORTAL_SECONDS:
            darkFrom, darkTo = -1e9, 1e9
        else:
            darkFrom, darkTo = -1e9, self.x0 + width * left / PORTAL_SECONDS
        slide = self.travel * 62.0
        lamp = int(self.travel * 40.0)
        for x, y, px, py in self.glass:
            if darkFrom <= px < darkTo:
                bgs[y][x] = TUNNEL
                chars[y][x] = "=" if y == self.lampRow and (x + lamp) % 29 < 4 else " "
                fgs[y][x] = LAMP
                continue
            s = px + slide
            v = (
                0.5 * (math.sin(s * 0.045 + py * 0.012) + 0.7 * math.sin(s * 0.021 - py * 0.03 + 1.7) + 0.4 * math.sin(s * 0.11))
                + max(0.0, min(1.0, (150.0 - py) / 110.0)) * 1.25
            )
            bgs[y][x] = GLASS[4 if v > 1.5 else 3 if v > 1.1 else 2 if v > 0.7 else 1 if v > 0.3 else 0]
            chars[y][x] = " "

    def draw_kitten(self, chars, fgs, bgs):
        frame = (chars, fgs, bgs)
        blob = self.blob
        clock = self.clock
        ax, ay = self.nod()

        # lit from the window on the left: light, mid and shadowed fur
        def fur(dx, dy):
            t = dx * 0.7 + dy * 0.45
            return FUR_LIGHT if t < -0.25 else (FUR if t < 0.4 else FUR_DARK)

        def coat(dx, dy):
            return FUR if dx * 0.8 + dy * 0.3 < 0.25 else FUR_DARK

        # shadow on the cushion, then the tail hooking up behind on the right
        blob(frame, 142, 247, 26, 3, SEAT)
        for i in range(10):
            t = i / 9.0
            a = -0.9 + 2.6 * t
            sway = math.sin(clock * 2.0 + t * 2.0) * 2.0 * t
            blob(frame, 160 + 11 * math.cos(a) + sway, 226 - 13.5 * math.sin(a) - 4 * t, 4.6, 4.6, FUR_DARK if i > 6 else FUR)

        # body, chest and front legs
        blob(frame, 140, 222, 23, 24, coat)
        blob(frame, 131, 217, 11, 17, CHEST)
        blob(frame, 126, 237, 5.5, 9, FUR_LIGHT)
        blob(frame, 141, 239, 5.5, 8, FUR)
        blob(frame, 133.5, 240, 1.6, 6, FUR_DARK)

        # head, tipped back to look up
        hx, hy = 137 + ax, 188 + ay
        blob(frame, hx, hy, 26, 24, fur)
        blob(frame, hx - 5, hy + 9, 13, 11, lambda dx, dy: FUR_LIGHT if dx < 0.2 else FUR)

        # headphones: the band and its underside over the top, then a cup on each side
        for i in range(25):
            a = math.pi * (1.1 + 0.8 * i / 24.0)
            blob(frame, hx + math.cos(a) * 25, hy - 2 + math.sin(a) * 26, 3.4, 3.4, BAND_UNDER)
        for i in range(29):
            a = math.pi * (1.06 + 0.88 * i / 28.0)
            blob(frame, hx + math.cos(a) * 30.5, hy - 2 + math.sin(a) * 33, 4.6, 4.6, PHONES)
        blob(frame, hx - 31, hy - 2, 9.5, 18, PHONES)
        blob(frame, hx + 30, hy, 11.5, 19, lambda dx, dy: PHONES if dx < 0.25 else PHONES_SHADE)

        # heart glasses, tilted with the head: two bumps and a point each, joined by a bridge
        flash = self.glint > 0 and int(self.glint * 8) % 2
        for cx, cy, size in ((hx - 11, hy - 14, 1.3), (hx + 9, hy - 5, 1.35)):
            blob(frame, cx - 3.4 * size, cy - 2.2 * size, 4.2 * size, 4.0 * size, GLASSES_LIT if flash else GLASSES)
            blob(frame, cx + 3.4 * size, cy - 2.2 * size, 4.2 * size, 4.0 * size, GLASSES)
            blob(frame, cx, cy + 2.4 * size, 4.6 * size, 4.6 * size, GLASSES)
            self.mark(frame, cx - 3.4 * size, cy - 2.6 * size, "'", GLASSES_LIT)
        blob(frame, hx - 0.5, hy - 10.5, 2.4, 2.2, GLASSES)

        # nose and mouth, low on the upturned face
        blob(frame, hx - 5, hy + 4.5, 3.0, 2.2, NOSE)
        if self.mood == "sing" and math.sin(self.beat * TAU) > -0.3:
            blob(frame, hx - 4, hy + 12, 3.6, 4.2, MOUTH)
        elif self.mood == "munch":
            self.mark(frame, hx - 4, hy + 11, "wm"[int(clock * 8) % 2], NOSE)
        else:
            self.mark(frame, hx - 4, hy + 10.5, "w", NOSE)

        # sound coming off the cups, pulsing with the beat
        pulse = (int(self.beat * 2) % 2) * self.scale
        self.mark(frame, hx - 44 - pulse, hy - 2, "(", SONGS[self.song][0])
        self.mark(frame, hx + 45 + pulse, hy, ")", SONGS[self.song][0])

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
        return [(TrainKitten, "draw_kitten"), (TrainKitten, "draw_window"), (TrainKitten, "draw_notes")]

    def compose(self):
        """Return three row lists: characters, foreground colours, background colours."""
        chars = [row[:] for row in self.base[0]]
        fgs = [row[:] for row in self.base[1]]
        bgs = [row[:] for row in self.base[2]]
        if self.cols and self.rows:
            self.draw_window(chars, fgs, bgs)
            self.draw_kitten(chars, fgs, bgs)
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
        elif self.col(98) <= col <= self.col(180) and self.row(150) <= row <= self.row(248):
            self.pet()
        else:
            for _ in range(5):
                self.add_note(big=True)


SCENE = TrainKitten
