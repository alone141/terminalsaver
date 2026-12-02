"""Kitten on a train: a tabby in big white headphones nods along on a patterned seat.

The countryside slides past the window, notes drift up from the headphones, and
now and then the kitten sings, glances out or blinks. Left click pets it (or
sends a burst of notes when you miss), right click tosses a treat. Up and down
change the tempo, s changes the song, t sends the train through a tunnel, m or
space makes it meow.
"""

import math

from engine import Scene, mix, rgb, shade

TAU = math.tau
TEMPOS = [66, 84, 104, 124, 146]  # beats a minute
DEFAULT_TEMPO = 2
MAX_NOTES = 60
TUNNEL_SECONDS = 5.0
PORTAL_SECONDS = 0.35

WALL_TOP = rgb(44, 36, 42)
WALL_LOW = rgb(28, 24, 30)
WALL_BANDS = 4
FLOOR = rgb(22, 20, 28)
FLOOR_FLECK = rgb(52, 48, 64)
FRAME = rgb(150, 152, 160)
FRAME_DARK = rgb(96, 98, 108)
GLARE = rgb(236, 240, 244)

SKY_TOP = rgb(132, 178, 216)
SKY_LOW = rgb(232, 218, 184)
SKY_BANDS = 4
CLOUD = rgb(246, 246, 240)
HILL_FAR = rgb(126, 154, 150)
HILL_MID = rgb(96, 140, 92)
FIELD = rgb(124, 156, 78)
BLUR = rgb(52, 92, 52)
POLE = rgb(46, 40, 40)
TUNNEL = rgb(10, 10, 14)
LAMP = rgb(250, 214, 120)

SEAT = rgb(26, 42, 142)
SEAT_TOP = rgb(40, 60, 172)
SEAT_EDGE = rgb(16, 26, 92)
CUSHION = rgb(34, 52, 158)
CUSHION_LIP = rgb(50, 72, 186)
DOODLE = rgb(206, 216, 255)
DOODLES = ["*", "<>", "/\\", "[]", "~~", "+", "o", "^^", "::", "<3", "/\\/", "#", "()", "=="]
DOODLE_TINTS = [DOODLE, DOODLE, DOODLE, rgb(255, 170, 200), rgb(150, 230, 170), rgb(255, 226, 140)]

BAG = rgb(184, 144, 98)
BAG_DARK = rgb(140, 106, 70)
BAG_LINE = rgb(108, 80, 54)
SPRIG = rgb(96, 168, 92)

FUR = rgb(206, 152, 94)
STRIPE = rgb(156, 104, 60)
CREAM = rgb(240, 218, 186)
EAR_IN = rgb(238, 160, 160)
EYE = rgb(34, 28, 30)
NOSE = rgb(226, 120, 130)
MOUTH = rgb(236, 104, 148)
PHONES = rgb(238, 238, 244)
PHONES_SHADE = rgb(186, 188, 202)
HEART = rgb(255, 120, 160)
TREAT = rgb(236, 190, 110)
# note colours, one list per song
SONGS = [
    [rgb(255, 150, 200), rgb(255, 226, 140), rgb(150, 220, 255)],
    [rgb(170, 240, 180), rgb(255, 240, 200), rgb(120, 200, 255)],
    [rgb(255, 170, 110), rgb(255, 120, 150), rgb(250, 230, 120)],
    [rgb(200, 170, 255), rgb(150, 230, 240), rgb(255, 190, 230)],
]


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
        self.blink = 0.0
        self.nextBlink = rng.uniform(2.0, 5.0)
        self.notes = []
        self.nextNote = 0.5
        self.side = 1
        self.treat = None
        self.tunnel = 0.0  # seconds of tunnel left
        self.nextTunnel = rng.uniform(40.0, 80.0)
        self.streaks = "".join(rng.choice("    --==-  ") for _ in range(211))
        self.clouds = [(rng.uniform(0, 400), rng.uniform(0.05, 0.3), rng.randint(5, 11)) for _ in range(6)]
        self.hillPhase = [rng.uniform(0, TAU) for _ in range(4)]

    # ---- the still parts

    def resize(self, cols, rows):
        self.cols, self.rows = cols, rows
        rng = self.rng
        chars = [[" "] * cols for _ in range(rows)]
        fgs = [[0] * cols for _ in range(rows)]
        bgs = []
        floorY = self.floorY = max(1, int(rows * 0.88))
        for y in range(rows):
            if y < floorY:
                c = mix(WALL_TOP, WALL_LOW, int(y / floorY * WALL_BANDS) / (WALL_BANDS - 1))
            else:
                c = FLOOR
            bgs.append([c] * cols)
        for y in range(floorY, rows):
            for x in range(cols):
                if rng.random() < 0.08:
                    chars[y][x] = rng.choice(".,:")
                    fgs[y][x] = FLOOR_FLECK

        # Window, with the corners cut to round it.
        self.win = (int(cols * 0.05), max(1, int(rows * 0.08)), max(4, int(cols * 0.36)), max(3, int(rows * 0.42)))
        wx, wy, ww, wh = self.win
        for y in range(wy - 1, wy + wh + 1):
            for x in range(wx - 2, wx + ww + 2):
                if not (0 <= x < cols and 0 <= y < rows):
                    continue
                corner = (x in (wx - 2, wx + ww + 1)) and (y in (wy - 1, wy + wh))
                if not corner:
                    bgs[y][x] = FRAME_DARK if y == wy + wh or x >= wx + ww else FRAME
                    chars[y][x] = " "
        self.glare = []
        for k in range(2):
            gx = wx + int(ww * (0.18 + 0.5 * k))
            for i in range(max(2, wh // 3)):
                self.glare.append((gx + (max(2, wh // 3) - i), wy + 1 + i + k * (wh // 3)))

        # Seat: a tall back and a cushion that juts out toward the aisle.
        sx0, sx1 = int(cols * 0.5), max(int(cols * 0.5) + 2, int(cols * 0.94))
        top = max(0, int(rows * 0.1))
        seatY = self.seatY = max(top + 1, min(floorY - 1, int(rows * 0.64)))
        thick = max(1, int(rows * 0.11))
        cx0 = max(0, sx0 - int(cols * 0.07))
        self.seat = (sx0, sx1, top, seatY)
        for y in range(top, min(rows, floorY)):
            for x in range(cx0, min(cols, sx1)):
                inBack = x >= sx0 and y < seatY
                if inBack:
                    if y == top and (x < sx0 + 2 or x >= sx1 - 2):
                        continue
                    c = SEAT_TOP if y < top + max(1, (seatY - top) // 5) else SEAT
                    if x < sx0 + 1 or x >= sx1 - 1:
                        c = SEAT_EDGE
                elif seatY <= y < seatY + thick:
                    c = CUSHION_LIP if y == seatY else CUSHION
                elif y >= seatY + thick and x >= cx0 + 2:
                    c = SEAT_EDGE
                else:
                    continue
                bgs[y][x] = c
        for _ in range((sx1 - cx0) * (seatY + thick - top) // 16):
            motif = rng.choice(DOODLES)
            x, y = rng.randrange(cx0, max(cx0 + 1, sx1 - len(motif))), rng.randrange(top, min(rows, seatY + thick))
            tint = rng.choice(DOODLE_TINTS)
            for i, ch in enumerate(motif):
                if 0 <= x + i < cols and bgs[y][x + i] in (SEAT, SEAT_TOP, CUSHION) and chars[y][x + i] == " ":
                    chars[y][x + i] = ch
                    fgs[y][x + i] = mix(tint, bgs[y][x + i], 0.25)

        # Paper bags on the floor by the window.
        for bx, bw, bh, colour in (
            (int(cols * 0.2), max(5, cols // 11), max(3, rows // 6), BAG_DARK),
            (int(cols * 0.07), max(6, cols // 9), max(4, rows // 4), BAG),
        ):
            bagTop = min(rows - 1, floorY + 1) - bh
            for y in range(max(0, bagTop), min(rows, bagTop + bh)):
                for x in range(bx, min(cols, bx + bw)):
                    bgs[y][x] = shade(colour, 0.85) if x >= bx + bw - 2 else colour
                    chars[y][x] = "|" if x == bx + bw - 2 else ("_" if y == bagTop and x % 2 else " ")
                    fgs[y][x] = BAG_LINE
            if colour == BAG and bagTop >= 2 and bw >= 8:
                # a plant poking out of the big bag
                for dy, art in ((-2, " \\|/ "), (-1, "\\\\|//")):
                    for i, ch in enumerate(art):
                        if ch != " " and 0 <= bx + 2 + i < cols:
                            chars[bagTop + dy][bx + 2 + i] = ch
                            fgs[bagTop + dy][bx + 2 + i] = SPRIG
            elif bagTop >= 1:
                for x0 in (bx + 1, bx + bw - 5):
                    for i, ch in enumerate(",--."):
                        if 0 <= x0 + i < cols:
                            chars[bagTop - 1][x0 + i] = ch
                            fgs[bagTop - 1][x0 + i] = BAG_LINE
        self.base = (chars, fgs, bgs)

        # The kitten: sizes in columns; heights use the same unit with two per row.
        self.unit = max(0.45, min(2.0, rows / 30.0, cols / 72.0))
        self.kx = (sx0 + sx1) / 2.0 - cols * 0.03
        self.notes = []
        self.treat = None

    # ---- things that happen

    def set_mood(self, mood, seconds):
        self.mood = mood
        self.moodTime = seconds

    def head(self):
        """Centre of the head in columns and half-rows, with the nod and sway applied."""
        u = self.unit
        phase = self.beat * TAU
        nod = 0.9 * u * math.sin(phase)
        sway = 0.8 * u * math.sin(phase / 2.0)
        x, y = self.kx, self.seatY * 2 - 13.5 * u
        if self.mood == "sing":
            nod = 1.3 * u * math.sin(phase)
            y -= 0.6 * u
        elif self.mood == "look":
            nod *= 0.3
            sway = -1.2 * u
        elif self.mood == "purr":
            nod *= 0.4
        elif self.mood == "munch":
            nod = 0.4 * u * math.sin(self.clock * 14.0)
            sway = -1.5 * u
            y += 3.0 * u
        return x + sway, y + nod

    def add_note(self, big=False, heart=False):
        if len(self.notes) >= MAX_NOTES or not self.cols:
            return
        rng = self.rng
        u = self.unit
        hx, hy = self.head()
        self.side = -self.side
        x = hx + self.side * (6.5 * u + rng.uniform(0, 2))
        text = "<3" if heart else rng.choice(("d", "b", "*", "dd") if not big else ("dd", "bb", "d*"))
        colour = HEART if heart else rng.choice(SONGS[self.song])
        self.notes.append(
            [x, hy / 2.0 - 1.0, self.side * rng.uniform(0.5, 2.5), rng.uniform(2.2, 3.6), 0.0, rng.uniform(2.5, 4.5), text, colour]
        )

    def pet(self):
        self.set_mood("purr", 3.5)
        for _ in range(3):
            self.add_note(heart=True)

    def meow(self):
        self.set_mood("sing", 2.0)
        for _ in range(4):
            self.add_note(big=True)

    def toss_treat(self, col=None):
        if self.treat is not None or not self.cols:
            return
        u = self.unit
        landX = self.kx - 7.0 * u
        self.treat = [float(col if col is not None else landX), 0.0, landX, False]

    def enter_tunnel(self):
        if self.tunnel <= 0:
            self.tunnel = TUNNEL_SECONDS
            self.set_mood("look", 1.8)

    def step(self, dt):
        rng = self.rng
        self.clock += dt
        self.beat += dt * TEMPOS[self.tempo] / 60.0
        self.travel += 40.0 * dt

        self.moodTime -= dt
        if self.mood != "bob" and self.moodTime <= 0:
            self.mood = "bob"
        self.nextMood -= dt
        if self.nextMood <= 0:
            self.nextMood = rng.uniform(6.0, 14.0)
            if self.mood == "bob":
                if rng.random() < 0.65:
                    self.set_mood("sing", rng.uniform(3.0, 6.0))
                else:
                    self.set_mood("look", rng.uniform(2.0, 4.0))
        self.blink -= dt
        self.nextBlink -= dt
        if self.nextBlink <= 0:
            self.nextBlink = rng.uniform(2.5, 6.0)
            self.blink = 0.16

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
            if not treat[3]:
                treat[1] += 26.0 * dt
                treat[0] += (treat[2] - treat[0]) * min(1.0, 3.0 * dt)
                if treat[1] >= self.seatY - 1:
                    treat[1], treat[0], treat[3] = float(self.seatY - 1), treat[2], True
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

    def blob(self, frame, cx, cy, rx, ry, colour, ch=" ", fg=0):
        """Fill an ellipse. cx and rx are in columns; cy and ry in half-rows.

        colour is a packed colour, or a function of (dx / rx, dy / ry) returning one.
        """
        chars, fgs, bgs = frame
        cols, rows = self.cols, self.rows
        rx, ry = max(rx, 0.6), max(ry, 1.0)
        for y in range(max(0, int((cy - ry) // 2)), min(rows, int((cy + ry) // 2) + 1)):
            dy = (y * 2 + 1 - cy) / ry
            if abs(dy) > 1.0:
                continue
            for x in range(max(0, math.floor(cx - rx)), min(cols, math.floor(cx + rx) + 1)):
                dx = (x + 0.5 - cx) / rx
                if dx * dx + dy * dy <= 1.0:
                    bgs[y][x] = colour(dx, dy) if callable(colour) else colour
                    chars[y][x] = ch
                    fgs[y][x] = fg

    def mark(self, frame, x, y, ch, fg):
        """Write a character over whatever colour is already at column x, half-row y."""
        x, y = int(math.floor(x)), int(y // 2)
        if 0 <= x < self.cols and 0 <= y < self.rows:
            frame[0][y][x] = ch
            frame[1][y][x] = fg

    def draw_window(self, chars, fgs, bgs):
        wx, wy, ww, wh = self.win
        cols, rows = self.cols, self.rows
        travel = self.travel
        left = self.tunnel
        # The tunnel mouth sweeps across the glass on the way in and on the way out.
        if left > TUNNEL_SECONDS - PORTAL_SECONDS:
            darkFrom, darkTo = ww * (1.0 - (TUNNEL_SECONDS - left) / PORTAL_SECONDS), ww
        elif left > PORTAL_SECONDS:
            darkFrom, darkTo = 0, ww
        elif left > 0:
            darkFrom, darkTo = 0, ww * left / PORTAL_SECONDS
        else:
            darkFrom = darkTo = -1
        horizon = int(wh * 0.55)
        p = self.hillPhase
        for i in range(ww):
            x = wx + i
            if not 0 <= x < cols:
                continue
            if darkFrom <= i < darkTo:
                lamp = wh // 4
                gap = (i + int(travel * 2.2)) % 46
                for j in range(wh):
                    y = wy + j
                    if 0 <= y < rows:
                        bgs[y][x] = TUNNEL
                        chars[y][x] = "=" if j == lamp and gap < 5 else " "
                        fgs[y][x] = LAMP
                continue
            far = horizon - 1 - int(wh * 0.07 * (1.0 + math.sin((i + travel * 0.05) * 0.05 + p[0]) + 0.5 * math.sin((i + travel * 0.05) * 0.13 + p[1])))
            mid = horizon + 1 - int(wh * 0.05 * (1.0 + math.sin((i + travel * 0.22) * 0.08 + p[2])))
            pole = (i + int(travel * 1.7)) % 37 == 0
            streak = self.streaks[(i + int(travel)) % len(self.streaks)]
            for j in range(wh):
                y = wy + j
                if not 0 <= y < rows:
                    continue
                ch, fg = " ", 0
                if j >= wh - max(1, wh // 6):
                    c = BLUR
                    ch, fg = streak, shade(BLUR, 0.6 if (i + j) % 2 else 1.5)
                elif j >= mid + 2:
                    c = FIELD
                    if (i + int(travel * 0.6) + j * 7) % 23 == 0:
                        ch, fg = "-", shade(FIELD, 0.8)
                elif j >= mid:
                    c = HILL_MID
                elif j >= far:
                    c = HILL_FAR
                else:
                    c = mix(SKY_TOP, SKY_LOW, int(j / max(1, horizon) * SKY_BANDS) / SKY_BANDS)
                if pole:
                    ch, fg = "|", POLE
                elif j == max(1, wh // 5) + (1 if 8 < (i + int(travel * 1.7)) % 37 < 29 else 0):
                    ch, fg = "-", POLE
                bgs[y][x] = c
                chars[y][x] = ch
                fgs[y][x] = fg
        if darkFrom < 0:
            for start, height, length in self.clouds:
                y = wy + int(height * wh)
                first = int((start - travel * 0.03) % (ww + 40)) - 20
                for i in range(first, first + length):
                    if 0 <= i < ww and 0 <= y < rows and 0 <= wx + i < cols and chars[y][wx + i] == " " and wy + int(height * wh) < wy + horizon // 2:
                        bgs[y][wx + i] = CLOUD
            for x, y in self.glare:
                if 0 <= x < cols and 0 <= y < rows and wx <= x < wx + ww and chars[y][x] == " ":
                    chars[y][x] = "/"
                    fgs[y][x] = mix(GLARE, bgs[y][x], 0.55)

    def draw_kitten(self, chars, fgs, bgs):
        frame = (chars, fgs, bgs)
        u = self.unit
        kx = self.kx
        seat = self.seatY * 2
        hx, hy = self.head()
        clock = self.clock

        # shadow on the cushion, then the tail curling out to the right
        self.blob(frame, kx + u, seat + 0.6, 9.0 * u, 1.0, shade(CUSHION, 0.6))
        for i in range(9):
            t = i / 8.0
            swish = math.sin(clock * 2.2 + t * 2.5) * 1.6 * u * t
            self.blob(frame, kx + 5.5 * u + 6.5 * u * t, seat - 1.6 * u - 4.0 * u * t * t + swish, 1.5 * u, 1.3 * u, STRIPE if i % 3 == 2 or i == 8 else FUR)

        def coat(dx, dy):
            if abs(dx) < 0.42 and dy > -0.5:
                return CREAM
            return STRIPE if abs(dx) > 0.35 and math.sin(dy * 5.0 + abs(dx) * 3.0) > 0.45 else FUR

        self.blob(frame, kx, seat - 5.0 * u, 6.5 * u, 5.4 * u, coat)
        for side in (-1, 1):
            self.blob(frame, kx + side * 2.3 * u, seat - 1.0 * u, 1.7 * u, 1.1 * u, CREAM)

        # ears, drawn before the head so only the tips show
        for side in (-1, 1):
            for i in range(5):
                t = i / 4.0
                self.blob(frame, hx + side * (3.2 + 1.0 * t) * u, hy - (3.8 + 3.6 * t) * u, (2.2 - 1.7 * t) * u, 1.2 * u, EAR_IN if i < 3 else FUR)
            self.blob(frame, hx + side * 4.6 * u, hy - 5.2 * u, 0.8 * u, 2.2 * u, FUR)

        def face(dx, dy):
            if abs(dx) < 0.16 and dy < -0.45:
                return STRIPE
            if 0.3 < abs(dx) < 0.42 and dy < -0.55:
                return STRIPE
            return FUR

        self.blob(frame, hx, hy, 5.6 * u, 5.0 * u, face)
        self.blob(frame, hx, hy + 2.3 * u, 2.7 * u, 1.9 * u, CREAM)

        # headphones: band over the top, a cup on each side
        steps = max(8, int(14 * u))
        for i in range(steps + 1):
            a = math.pi * (1.08 + 0.84 * i / steps)
            self.blob(frame, hx + math.cos(a) * 5.9 * u, hy + math.sin(a) * 5.5 * u, 0.9 * u, 1.0 * u, PHONES)
        for side in (-1, 1):
            self.blob(frame, hx + side * 5.9 * u, hy + 0.4 * u, 1.9 * u, 3.0 * u, PHONES)
            self.blob(frame, hx + side * 6.3 * u, hy + 0.4 * u, 0.8 * u, 1.6 * u, PHONES_SHADE)

        # face
        mood = self.mood
        if self.blink > 0 and mood == "look":
            eye = "-"
        elif mood == "look":
            eye = "o"
        elif mood == "munch":
            eye = "-"
        else:
            eye = "^"
        shift = -0.8 * u if mood == "look" else 0.0
        for side in (-1, 1):
            ex = hx + side * 2.3 * u + shift
            self.mark(frame, ex, hy - 0.4 * u, eye, EYE)
            if u >= 1.3 and eye != "o":
                self.mark(frame, ex + 1, hy - 0.4 * u, eye, EYE)
        self.mark(frame, hx, hy + 1.3 * u, "v", NOSE)
        opened = mood == "sing" and math.sin(self.beat * TAU) > -0.3
        if opened:
            self.blob(frame, hx, hy + 3.0 * u, 1.3 * u, 1.1 * u, MOUTH, "o" if u < 1.3 else " ", shade(MOUTH, 0.6))
        elif mood == "munch":
            self.mark(frame, hx, hy + 2.8 * u, "wm"[int(clock * 8) % 2], EYE)
        else:
            self.mark(frame, hx, hy + 2.8 * u, "w", EYE)
        if u >= 1.0:
            for side in (-1, 1):
                self.mark(frame, hx + side * 3.4 * u, hy + 2.2 * u, "=", CREAM)

        # sound coming off the cups, pulsing with the beat
        pulse = int(self.beat * 2) % 2
        for side in (-1, 1):
            self.mark(frame, hx + side * (8.4 * u + pulse), hy + 0.4 * u, ")" if side > 0 else "(", SONGS[self.song][0])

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
            self.meow()
        elif key == "t":
            self.enter_tunnel()
        elif key in ("m", " "):
            self.meow()

    def click(self, col, row, button):
        if button != 1:
            self.toss_treat(col)
            return
        u = self.unit
        hx, hy = self.head()
        if abs(col - self.kx) < 9.0 * u and hy / 2.0 - 4.0 * u < row <= self.seatY:
            self.pet()
        else:
            for _ in range(5):
                self.add_note(big=True)


SCENE = TrainKitten
