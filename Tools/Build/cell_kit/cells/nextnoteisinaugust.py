"""A very old stone church in Halberstadt, in Germany, somewhere near the beginning of a piece of music."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "nextnoteisinaugust"
SEED = 5269
NAME = "The Next Note Is in August"
DESCRIPTION = "There was a man who wrote a piece of music for the organ and at the top he wrote, as slow as possible. Then he died. So some other people sat down and thought about that. A piano stops when you have hit it, but an organ goes on for as long as you hold the key down, so it is a matter of how long you have got. They have got six hundred and thirty-nine years. It started in 2001. It starts with a rest, so for the first year and a half there was nothing, only the bellows, and people came to listen to that as well. Nobody sits at it. There are little bags of sand hung on the keys. When it is time for a different note then somebody puts on some white gloves and lifts one off, and hundreds of people come from all over the world, and they stand on chairs, and it goes from that to that, and everybody claps, and they go home. The next one is in August. It finishes in 2640. None of the people who are doing it will hear the end. They all know that. They have made a list of who is going to look after it, and most of the names on it have not been born. The core is the note that is on now. It is quite a nice one. You get used to it."
ORIGIN = {
    "maker": "somebody who wrote as slow as possible and did not say how slow",
    "today": "if you are not going to hear the end then pick a good bit in the middle",
    "needs": "a round church with old stone arches one on top of another, and five lines that go right round it like wires, with very few notes on them and a long way in between, a small wooden organ with only a few pipes, keys with bags of sand hanging on them, big bellows breathing in and out in a box, somebody in white gloves on a step with one arm up, people standing on chairs to see, one who has fallen asleep, rows of metal plates round the wall that people have paid for with a year on each one, a pigeon on a note, a mouse, candles, and in the middle a very big round note that is hollow",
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


def note(w):
    """the core is a whole note: a fat gold ring that leans, with nothing in the middle"""
    w.part = "note that is on now"; u = np.array([math.sin(0.45), math.cos(0.45), 0.0]); s = np.array([math.cos(0.45), -math.sin(0.45), 0.0])
    for d in W.fibonacci(1150):
        a, b = float(d @ s) / 0.40, float(d @ u) / 0.66; h = a * a + b * b; T = W.BLUE if h < 1 and d[2] > 0 else RUBY if h < 1.45 and d[2] > 0 else GOLD; lift = 0 if h < 1 and d[2] > 0 else 14
        w.plate(d * (482 + lift), d, W.unit(np.cross(UP, d) + 1e-3 * X), (47, 17, 62), T)
    w.part = "sound"
    for q in range(4):
        R = 600 + 62 * q; m = 40 + 4 * q
        for i in range(m):
            a = math.tau * i / m; t = 0.30 * math.sin(3 * a + q * 0.8)
            if i % 5 != 4 and math.sin(a) < 0.93:
                w.plate(on_(a, 74 * math.sin(3 * a + q * 0.8) + 20, R), on_(a, 0, 1), W.unit(on_(a + 1.5708, 0, 1) + UP * t), (15 - 2 * q, 9, math.tau * R / m * 0.9), JADE)


def church(w):
    n = 12
    for j, (y, h, T) in enumerate(((-560, 330, W.BLUE), (-120, 290, W.BLUE), (270, 230, W.BLUE))):
        for i in range(n):
            a = math.tau * (i + 0.5) / n - 0.2618 + 0.2618; R = min(960, math.sqrt(1125 ** 2 - max(abs(y), abs(y + h + 90)) ** 2)); half = math.tau * R / n * 0.5; s = on_(a + 1.5708, 0, 1); o = -on_(a, 0, 1); c = on_(a, y, R)
            if math.sin(a) > 0.80:
                continue
            w.part = "stone pillar"
            for e in (-1, 1):
                for q in range(4):
                    w.plate(c + s * half * 0.80 * e + UP * (h * 0.62) * (q + 0.5) / 4, o, UP, (half * 0.36, 44, h * 0.62 / 4 * 0.96), W.BLUE)
                w.plate(c + s * half * 0.80 * e + UP * (h * 0.62 + 10) + o * 9, UP, s, (62, 19, half * 0.46), RUBY)
            w.part = "stone arch"; r = half * 0.66
            for q in range(9):
                g = math.pi * (q + 0.5) / 9; w.plate(c + UP * (h * 0.62 + 22) + (s * math.cos(g) + UP * math.sin(g)) * r, s * math.cos(g) + UP * math.sin(g), W.unit(-s * math.sin(g) + UP * math.cos(g)), (46, 38, r * 0.34), (RUBY if i % 2 else JADE) if q == 4 else W.BLUE)
            w.part = "metal plate with a year on it"
            if j == 0:
                for q in range(6):
                    w.plate(on_(a, y + 70 + 34 * (q % 3), R + 42) + s * (-26 + 52 * (q // 3)), o, s, (24, 12, 42), (JADE, GOLD, JADE, RUBY, JADE, RUBY)[(i + q) % 6])
    w.part = "church floor"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 104.0 * i, 104.0 * j
            if x * x + z * z < 890 ** 2:
                w.plate(np.array([x, FL - 10, z]), UP, Z, (99, 18, 99), RUBY if (i + j) % 4 == 0 and (i - j) % 4 == 0 else W.BLUE)


def staves(w):
    """five lines all the way round, and seven notes"""
    w.part = "five lines"; n = 60
    for k in range(5):
        for i in range(n):
            a = math.tau * (i + 0.5) / n; y = 455 + 44 * k; R = math.sqrt(1050 ** 2 - y * y)
            if math.sin(a) < 0.70:
                w.plate(on_(a, y + 26 * math.sin(2 * a), R), on_(a, 0.6, 1), W.unit(on_(a + 1.5708, 0, 1) + UP * 52 * math.cos(2 * a) / R), (10, 10, math.tau * R / n * 0.98), W.BLUE)
    for i, (a, k) in enumerate(((0.52, 1.5), (-0.28, 3), (-1.15, 0.5), (-2.05, 2), (math.pi - 0.50, 2.5), (math.pi + 0.24, 1))):
        y = 455 + 44 * k + 26 * math.sin(2 * a); R = math.sqrt(1050 ** 2 - (455 + 44 * k) ** 2) - 22; o = -on_(a, 0.0, 1); s = on_(a + 1.5708, 0, 1); c = on_(a, y, R); w.part = "note that is a long way off"; T = (GOLD, RUBY, JADE)[i % 3]
        for q in range(10):
            g = math.tau * q / 10; v = W.unit(s) * math.cos(g) * 40 + UP * (math.sin(g) * 27 + 11 * math.cos(g)); w.plate(c + v, o, W.unit(-s * math.sin(g) * 40 + UP * (math.cos(g) * 27 - 11 * math.sin(g))), (17, 19, 25), T)
        if i % 2:
            w.rod([c + s * 38 + UP * 8, c + s * 38 + UP * 150], 12, 12, 48, T, normal=o)
    w.part = "pigeon"; c = on_(-0.28, 455 + 132 + 26 * math.sin(-0.56) + 164, math.sqrt(1050 ** 2 - 587 ** 2) - 70); ball(w, c * 0.97, 19, UP, RUBY, 14, 11)


def organ(w):
    c = np.array([340.0, FL + 4, 640.0]); o = W.unit(np.array([-0.45, 0, 0.72])); s = np.cross(UP, o); w.part = "small organ"
    for e in (-1, 1):
        for q in range(3):
            w.rod([c + s * 104 * e + o * (-44 + 44 * q), c + s * 104 * e + o * (-44 + 44 * q) + UP * 236], 17, 17, 48, GOLD, normal=o)
        w.plate(c + s * 104 * e + UP * 236, UP, o, (22, 17, 112), GOLD)
    w.plate(c + UP * 112, UP, s, (90, 16, 196), GOLD); w.plate(c + UP * 238, UP, s, (92, 16, 200), GOLD); w.part = "pipe that is on"
    for q in range(7):
        h = 190 - 21 * abs(q - 2.4); w.ring(c + s * (-78 + 26 * q) + UP * (124 + h * 0.5), UP, 10, h, 8, 7, JADE if q in (1, 4, 5) else W.BLUE); w.plate(c + s * (-78 + 26 * q) + o * 12 + UP * 148, o, s, (15, 8, 17), RUBY)
    w.part = "key with a bag of sand on it"
    for q in range(7):
        k = c + s * (-78 + 26 * q) + o * 74 + UP * 104; w.plate(k, UP, o, (21, 10, 58), W.BLUE)
        if q in (1, 4, 5):
            w.rod([k - UP * 6 + o * 18, k - UP * 42 + o * 18], 8, 8, 28, GOLD, normal=o); ball(w, k - UP * 62 + o * 18, 19, UP, RUBY, 13, 11)
    w.part = "bellows in a box"; b = np.array([-370.0, FL + 6, 620.0]); f = W.unit(np.array([0.5, 0, 0.7])); s = np.cross(UP, f)
    for i in range(3):
        p = b + s * (-92 + 92 * i); up = (118, 74, 96)[i]
        for q in range(5):
            w.plate(p + UP * (14 + up * q / 4), UP, s, (124 - (22 if q % 2 else 0), 12, 80 - (18 if q % 2 else 0)), JADE if q % 2 else GOLD)
        w.plate(p + UP * (up + 34), UP, s, (44, 26, 44), RUBY)
    for e in (-1, 1):
        for q in (-1, 1):
            w.rod([b + s * 150 * e + f * 74 * q, b + s * 150 * e + f * 74 * q + UP * 186], 13, 13, 48, W.BLUE, normal=f)
        w.plate(b + f * 74 * e + UP * 186, UP, s, (13, 13, 300), W.BLUE)


def people(w):
    w.part = "somebody in white gloves"; c = np.array([190.0, FL + 40, 760.0]); f = W.unit(np.array([0.7, 0, -0.35])); w.plate(c - UP * 22, UP, f, (84, 34, 74), GOLD); man(w, c, f, RUBY, 0.78, GOLD, ((0.75, 0.35), (0.2, 1.1)), JADE); s = np.cross(UP, f)
    for q in (c + f * 78 + UP * 122 + s * 26, c + f * 12 + UP * 196 - s * 52):
        w.plate(q, f, UP, (24, 20, 28), W.BLUE)
    w.part = "somebody standing on a chair"
    for i, (x, z) in enumerate(((-150, 640), (-90, 760), (-200, 820), (10, 680), (40, 830), (-300, 780), (-560, 420), (-620, 200), (600, 330), (650, 100))):
        c = np.array([float(x), FL + 4, float(z)]); f = W.unit(np.array([300.0 - x, 0, 560.0 - z])) if abs(x) < 400 else W.unit(np.array([-float(x), 0, 200.0])); s = np.cross(UP, f); T = (JADE, RUBY, GOLD)[i % 3]
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + f * 20 * a + s * 20 * b + UP * 24, f, UP, (9, 9, 46), W.BLUE)
        w.plate(c + UP * 51, UP, f, (52, 9, 52), GOLD if T != GOLD else JADE); w.plate(c - f * 24 + UP * 82, f, s, (44, 8, 48), GOLD if T != GOLD else JADE); man(w, c + UP * 58, f, T, 0.48, GOLD if T != GOLD else JADE, ((0.1, 1.0), (0.5, 0.2)) if i % 2 else ((0.4, 0.3), (0.4, 0.3)), W.BLUE)
    w.part = "somebody who has fallen asleep"; c = np.array([500.0, FL + 6, 520.0]); w.plate(c + UP * 34, UP, X, (58, 14, 150), W.BLUE); w.plate(c + UP * 62 - X * 10, UP, X, (40, 36, 92), JADE); ball(w, c + UP * 66 + X * 62, 24, UP, GOLD, 15, 10)
    w.part = "mouse"; c = np.array([-20.0, FL + 16, 900.0]); ball(w, c, 17, UP, RUBY, 13, 10); w.plate(c + X * 20 + UP * 6, X, UP, (17, 16, 18), RUBY); w.rod([c - X * 16, c - X * 44 + Z * 12], 8, 8, 24, RUBY, normal=UP)
    w.part = "candle"
    for i in range(11):
        a = 0.62 - 0.4385 * i
        if math.sin(a) < 0.7:
            c = on_(a, FL + 6, 800); w.ring(c + UP * 40, UP, 9, 76, 8, 6, W.BLUE); w.plate(c + UP * 5, UP, X, (44, 11, 44), GOLD); w.rod([c + UP * 82, c + UP * 116], 20, 16, 17, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1 - 0.7 * t)
    w.part = "when it finishes"; write_(w, "2640", np.array([0.0, 330, -900.0]), Z, UP, 13.0, 14, GOLD)


def build(w):
    note(w)
    organ(w)
    people(w)
    staves(w)
    church(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "note that is on now", "sound", "stone pillar", "stone arch", "metal plate with a year on it", "church floor", "five lines", "note that is a long way off", "pigeon", "small organ", "pipe that is on", "key with a bag of sand on it", "bellows in a box", "somebody in white gloves", "somebody standing on a chair", "somebody who has fallen asleep", "mouse", "candle", "when it finishes")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Carillon", "cytoplasm": ("Dust", "streams"), "sky": "Steeples"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "BarnOwl", "element": "Mass", "count": 4},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Swift", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
