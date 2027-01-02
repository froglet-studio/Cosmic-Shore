"""A workshop in Mainz in 1454, with the shutters closed."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "everyletterbackwards"
SEED = 5275
NAME = "Every Letter Has to Be Backwards"
DESCRIPTION = "Before this, if you wanted a book then somebody had to sit down and write it, and it took about two years, and they had a cough. This man used to make mirrors. He had the idea that you could make an A, one good one, in metal, and then pour as many as you liked. You would need a lot. He made two hundred and ninety different ones, because there are big ones and little ones and he was fussy. Then you stand them in a row, and dab them with ink, and lay a sheet of paper on and pull the handle, and it was a machine for squashing grapes, and still smelled of it. And there is a page. Then you do it again and it is the same page. Nobody had ever seen that. A man took some to Paris to sell and they thought that he was in league with the devil, because all of the a's were exactly alike. The only thing is that you have to learn to read backwards. After a week they could all do it. After a month they could not do the other. He did a hundred and eighty bibles, and on the day that they were ready the man who had lent him the money asked for it back, and took the lot. The core is all of the letters. They are ready to go. They say whatever you like, as long as you come at it from the other side."
ORIGIN = {
    "maker": "a man who had been making mirrors",
    "today": "if you want it to come out right then do it the wrong way round",
    "needs": "a round dark workshop with a big wooden press in it with a long handle and a man pulling, another man with two round ink pads like mushrooms, a boy asleep under a table, tall sloping cases with a little box for each letter, big sheets of paper hung on lines all the way round and all the way up like washing, every one with two rows of lines on and one big coloured letter at the top, a fire with a ladle of melted metal in it, a cat with ink on its feet and where it has been, a man at the door with a bag who has lent the money, and in the middle a ball made of hundreds of metal blocks each with a letter on, and every one is backwards",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH[ch]
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e

FL = -580.0


def letters(w):
    w.part = "metal"; coat(w, lambda x, y, d: W.BLUE, 420, 470, size=(66, 14, 84)); r = np.random.default_rng(1454); T = "ABCDEFGHIKLMNOPRSTUVEAIOUSTREN"; k = 0
    for j in range(-5, 6):
        th = j * 0.262; R = 500 * math.cos(th); m = max(1, int(math.tau * R / 136))
        for i in range(m):
            a = 1.5708 + math.tau * (i + 0.5 * (j % 2)) / m; d = W.unit(on_(a, math.tan(th), 1)); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); h = r.uniform(0, 26); team = (GOLD, GOLD, JADE, GOLD, RUBY)[int(r.integers(5))]; w.part = "block with a letter on it"
            for e in (-1, 1):
                w.plate(d * (510 + h) + s * 31 * e, d, u, (57, 46, 116), W.BLUE)
            w.part = "letter, the wrong way round"; write_(w, T[k % len(T)], d * (545 + h), -d, u, 10.8, 28, team); k += 1


def sheet(w, c, n, k, i):
    """a printed page: two rows of lines and one big letter"""
    s = W.unit(np.cross(UP, n)); r = np.random.default_rng(i); w.part = "printed page"; w.plate(c, n, UP, (150 * k, 7, 205 * k), W.BLUE); w.part = "line of print"
    for e in (-1, 1):
        for q in range(8):
            if e < 0 and q < 3:
                continue
            L = 52 * k * r.uniform(0.7, 1.0); w.plate(c + n * 9 + s * (e * 33 * k - (52 * k - L) / 2) + UP * (76 - 21 * q) * k, n, s, (10 * k, 8, L), JADE if (i + q) % 7 else RUBY)
    w.part = "big coloured letter"; write_(w, "PATERNOSVQDI"[i % 12], c + n * 11 - s * 33 * k + UP * 54 * k, n, UP, 7.6 * k, 9, GOLD if i % 2 else RUBY)


def washing(w):
    n = 20
    for j, (y, R) in enumerate(((-250, 900), (30, 930), (310, 880), (560, 760))):
        m = int(n * R / 930); w.part = "line to hang things on"
        for i in range(m * 2):
            a = math.tau * (i + 0.5) / (m * 2)
            if math.sin(a) < 0.80:
                w.plate(on_(a, y + 122 + 7 * math.cos(math.tau * i / 2), R), UP, on_(a + 1.5708, 0, 1), (8, 8, math.tau * R / (m * 2) * 0.98), GOLD)
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            if math.sin(a) > 0.76:
                continue
            sheet(w, on_(a, y, R), W.unit(-on_(a + 0.13 * math.sin(i * 1.9 + j), 0.10 * math.sin(i * 2.7), 1)), 1.18, i + 20 * j); w.part = "peg"
            for e in (-1, 1):
                w.plate(on_(a, y + 134, R - 20) + on_(a + 1.5708, 0, 62 * e), on_(a, 0, 1), UP, (11, 13, 34), RUBY)


def press(w):
    w.part = "press"; c = np.array([340.0, FL + 6, 630.0]); f = W.unit(np.array([-0.42, 0, 0.80])); s = np.cross(UP, f)
    for e in (-1, 1):
        w.rod([c + s * 92 * e, c + s * 92 * e + UP * 290], 34, 38, 58, GOLD, normal=f); w.plate(c + s * 92 * e - UP * 2, UP, f, (52, 16, 116), GOLD)
    for y in (288, 206, 66):
        w.plate(c + UP * y, UP, s, (46, 34, 214), GOLD)
    for q in range(5):
        w.ring(c + UP * (130 + 15 * q), UP, 17, 13, 10 + 6 * (q % 2), 9, RUBY)
    w.plate(c + UP * 116, UP, s, (92, 18, 128), RUBY); w.plate(c + UP * 90 + f * 40, UP, f, (104, 13, 210), JADE); w.plate(c + UP * 101 + f * 94, UP, f, (82, 7, 92), W.BLUE); w.part = "long handle"; w.rod([c + UP * 160 + f * 14, c + UP * 158 + f * 92 + s * 130], 14, 14, 42, JADE, normal=UP)
    w.part = "man pulling the handle"; man(w, c + f * 66 + s * 186, W.unit(-s + f * 0.2), JADE, 0.84, GOLD, ((0.8, 0.25), (0.8, 0.2)), RUBY)
    w.part = "man with two ink pads"; p = np.array([110.0, FL + 6, 740.0]); g = W.unit(np.array([0.6, 0, 0.5])); man(w, p, g, RUBY, 0.80, GOLD, ((0.6, 0.6), (0.5, 0.1)), W.BLUE); t = np.cross(UP, g)
    for e, y in ((-1, 168), (1, 118)):
        q = p + g * 74 + t * 42 * e + UP * y; w.rod([q, q + UP * 32], 11, 11, 32, GOLD, normal=g); ball(w, q - UP * 14, 27, UP, JADE, 18, 13)


def shop(w):
    w.part = "case with a box for each letter"
    for (x, z) in ((-360.0, 600.0), (-540.0, 380.0)):
        c = np.array([x, FL + 6, z]); f = W.unit(np.array([-x, 0, 260.0])); s = np.cross(UP, f); u = W.unit(UP - f * 0.55); n = W.unit(np.cross(s, u)); n = n if n @ f > 0 else -n; o = c + UP * 164
        for e in (-1, 1):
            for q in (-1, 1):
                w.rod([c + s * 104 * e + f * 34 * q, c + s * 104 * e + f * 34 * q + UP * 104], 13, 13, 50, GOLD, normal=f)
        for i in range(7):
            for j in range(4):
                w.plate(o + s * (-96 + 32 * i) + u * (-54 + 36 * j), n, s, (31, 10, 27), W.BLUE); w.plate(o + s * (-96 + 32 * i) + u * (-36 + 36 * j) + n * 11, u, s, (13, 6, 31), GOLD)
                if (i * 3 + j * 5) % 4:
                    w.plate(o + s * (-96 + 32 * i) + u * (-54 + 36 * j) + n * 14, n, s, (14, 13, 16), JADE if (i + j) % 2 else RUBY)
    w.part = "boy asleep under a table"; c = np.array([-210.0, FL + 8, 760.0]); w.plate(c + UP * 96, UP, X, (92, 12, 190), GOLD)
    for e in (-1, 1):
        for q in (-1, 1):
            w.plate(c + X * 84 * e + Z * 36 * q + UP * 46, X, UP, (12, 12, 88), GOLD)
    w.plate(c + UP * 22 + X * 16, UP, X, (40, 34, 96), RUBY); ball(w, c + UP * 24 - X * 54, 23, UP, GOLD, 14, 10)
    w.part = "fire with a ladle in it"; r = np.random.default_rng(5)
    for (x, z) in ((600.0, 330.0),):
        c = np.array([x, FL + 6, z]); f = W.unit(np.array([-0.9, 0, 0.4])); s = np.cross(UP, f)
        for e in (-1, 1):
            for j in range(3):
                w.plate(c + s * 78 * e + UP * (30 + 56 * j), s, f, (54, 36, 110), W.BLUE if j != 1 else RUBY)
        w.plate(c + UP * 184, UP, s, (118, 34, 196), W.BLUE)
        for q in range(6):
            p = c + s * (-44 + 18 * q) + f * (10 * (-1) ** q); w.rod([p, p + UP * 40 + s * 8, p + UP * r.uniform(70, 120)], 26, 14, 26, GOLD if q % 2 else RUBY, normal=f, taper=lambda t: 1.05 - 0.9 * t)
        w.rod([c + UP * 96 + f * 20, c + UP * 118 + f * 128], 10, 10, 36, JADE, normal=s); w.ring(c + UP * 90 + f * 12, UP, 20, 17, 10, 9, JADE)
    w.part = "cat with ink on its feet"; c = np.array([70.0, FL + 6, 890.0]); f = W.unit(np.array([-1.0, 0, 0.2])); s = np.cross(UP, f); w.plate(c + UP * 34, UP, f, (26, 28, 62), W.BLUE); ball(w, c + f * 40 + UP * 56, 19, UP, W.BLUE, 14, 10); w.rod([c - f * 32 + UP * 44, c - f * 56 + UP * 84, c - f * 44 + UP * 112], 9, 9, 26, W.BLUE, normal=s)
    for e in (-1, 1):
        w.plate(c + f * 40 + s * 11 * e + UP * 78, f, UP, (11, 8, 17), W.BLUE)
        for x in (-24, 24):
            w.plate(c + f * x + s * 10 * e + UP * 11, f, UP, (10, 10, 21), JADE)
    for q in range(13):
        w.plate(c - f * (48 + 30 * q) + s * (13 * (-1) ** q + 34 * math.sin(q * 0.5)) - UP * 3, UP, f, (12, 6, 16), JADE)
    w.part = "man at the door with a bag"; c = np.array([-640.0, FL + 6, 120.0]); f = W.unit(np.array([0.9, 0, 0.5])); man(w, c, f, JADE, 0.88, GOLD, ((0.7, 0.2), (0.1, -0.7)), RUBY); ball(w, c + np.cross(UP, f) * 52 + UP * 54, 25, UP, GOLD, 17, 12)
    w.part = "floor of the workshop"
    for i in range(-8, 9):
        for j in range(-4, 5):
            x, z = 104.0 * i, 208.0 * j + 104 * (i % 2)
            if x * x + z * z < 850 ** 2:
                w.plate(np.array([x, FL - 10, z]), UP, Z, (98, 18, 202), W.BLUE)


def build(w):
    letters(w)
    press(w)
    shop(w)
    washing(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "metal", "block with a letter on it", "letter, the wrong way round", "printed page", "line of print", "big coloured letter", "line to hang things on", "peg", "press", "long handle", "man pulling the handle", "man with two ink pads", "case with a box for each letter", "boy asleep under a table", "fire with a ladle in it", "cat with ink on its feet", "man at the door with a bag", "floor of the workshop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Thebottomline", "cytoplasm": ("Scriptorium", "layers"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
