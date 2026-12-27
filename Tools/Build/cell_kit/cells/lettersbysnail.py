"""A flat in Paris, up a lot of stairs, in the afternoon on the second of October 1850."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "lettersbysnail"
SEED = 5246
NAME = "If You Poke One Here the Other One Jumps in America"
DESCRIPTION = "He had noticed something about snails. When two of them have been very fond of each other, he said, there is a sort of thread between them afterwards. You can not see it. It does not get any thinner, however far you take one of them away, and if you poke one then the other one feels it. So all you had to do was to find twenty four pairs, and write a letter of the alphabet by each one, and keep one lot in Paris and send the other lot to America. Then if you wanted to say hello you poked H. A man who owned a gymnasium was paying for it. He had been paying for it for about a year. He came to see. It was all in one room, which was the first thing. There was a big frame of wood, like a scaffold, with a wheel lying flat inside it, and twenty four little zinc bowls, with a bit of blue cloth in each one, and a snail glued on. There was another one just the same on the other side of a curtain. The inventor kept walking from one to the other, to see how they were getting on. It did get some of the letters. The man who owned the gymnasium asked to have it done again with nobody walking about, and the inventor said yes, of course, and went out to get something. The core is the snail for A. She has not felt anything."
ORIGIN = {
    "maker": "a man who thought the best of snails",
    "today": "if they were ever fond of each other then it will work",
    "needs": "a big untidy room with striped wallpaper and tall windows, two great wooden frames with a wheel lying flat in each one, and round each wheel little bowls with a snail in, and a letter over every one, a snail as big as a house in the middle with a shell that goes round and round and four horns, a curtain on a rail between the two, a man in slippers who is tiptoeing from one side to the other, a man with a moustache and very big arms who is looking at his watch, a boy who writes the letters down, a lettuce, books in heaps, a globe with a string from Paris to America, silver trails that go up the wall and over the ceiling, and one bowl with nobody in it",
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


def snail(w, c, f, k, up=UP, body=JADE, shell=GOLD, line=RUBY):
    f = W.unit(f); up = W.unit(up - f * float(up @ f)); s = np.cross(up, f); b = lambda x, y, z: c + (f * x + up * y + s * z) * k
    for i in range(5):
        w.plate(b(-46 + 24 * i, 7, 0), up, f, (24 * k, 13 * k, 23 * k), body)
    w.plate(b(72, 22, 0), W.unit(up - f * 0.7), W.unit(f + up * 0.8), (22 * k, 16 * k, 34 * k), body)
    for e in (-1, 1):
        w.plate(b(88, 48, 8 * e), s, W.unit(up + f * 0.4 + s * 0.25 * e), (5 * k, 5 * k, 30 * k), body); w.plate(b(94, 66, 12 * e), s, up, (9 * k, 9 * k, 9 * k), line)
    for q in range(3):
        r = (40, 26, 12)[q]; w.ring(b(-10, 48, 0), s, r * k, (30 + 10 * q) * k, 13 * k, (12, 9, 6)[q], line if q == 1 else shell)


def big(w):
    w.part = "shell that goes round and round"
    P = lambda g: (1.30 * math.exp(-0.135 * g), g)
    for g in np.arange(0.0, 15.0, 0.105):
        rr = P(g)[0] * 1.02; wd = 132 * math.exp(-0.135 * g)
        if wd < 16:
            break
        for h in (-1, 1):
            rr2 = rr * (1 + 0.23 * h * 0.9)
            a, y = rr2 * math.cos(-g), rr2 * math.sin(-g); th = math.hypot(a, y)
            if th > 1.62:
                continue
            d = np.array([math.sin(th) * a / th, math.sin(th) * y / th, math.cos(th)]); tn = np.array([-y, a, 0]); tn = W.unit(tn - d * float(tn @ d)); L = max(24, 505 * math.sin(th) * 0.105 * 1.04); w.plate(d * (506 + 26 * (1 - h) / 2), W.unit(d), tn, (wd * 0.86, 20, L), GOLD if h < 0 else (RUBY if int(g / 0.21) % 2 else GOLD))
    coat(w, lambda x, y, d: GOLD if d[2] < 0.05 else RUBY, 1500, 474)
    w.part = "snail for A"
    for i in range(16):
        x = 640 - 84.0 * i; h = 1 - max(0, 5 - i) * 0.02
        for e in (-1, 0, 1):
            if x * x + 560 ** 2 < 1090 ** 2:
                w.plate(np.array([x, -566 - 6 * abs(e), 160 + 118.0 * e]), W.unit(UP + Z * 0.35 * e), X, (112, 62, 80), JADE)
    N = [np.array([-600.0, -540, 160]), np.array([-745.0, -400, 185]), np.array([-770.0, -210, 210]), np.array([-740.0, -50, 250])]
    for a, b in zip(N, N[1:]):
        d = W.unit(b - a); L = float(np.linalg.norm(b - a))
        for i in range(2):
            for e in (-1, 1):
                w.plate(a + d * L * (i + 0.5) / 2 + Z * 52 * e, W.unit(Z * e + np.cross(d, Z) * 0.2), d, (138, 60, L / 2 * 0.96), JADE)
    h = N[-1]; ball(w, h + UP * 40, 122, UP, JADE, 58, 20)
    w.part = "horn with an eye on it"
    for e in (-1, 1):
        a = h + UP * 140 + Z * 50 * e; b = a + np.array([-46.0, 190, 34.0 * e]); w.rod([a, b], 26, 26, 46, JADE, normal=X); ball(w, b + UP * 26, 36, UP, W.BLUE, 22, 12); w.plate(b + np.array([-10.0, 28, 40]), W.unit(Z - X * 0.2), UP, (22, 10, 22), RUBY); q = h + np.array([-88.0, 0, 34.0 * e]); w.rod([q, q + np.array([-66.0, -26, 16 * e])], 18, 18, 34, JADE, normal=UP)
    w.part = "zinc bowl"
    for k in range(34):
        g = math.tau * k / 34; w.plate(np.array([(700) * math.cos(g), -640, 160 + 330 * math.sin(g)]), W.unit(np.array([math.cos(g) * 0.5, -0.35, math.sin(g)])), W.unit(np.array([-700 * math.sin(g), 0, 330 * math.cos(g)])), (74, 16, 100), W.BLUE)


def frame(w, cx, cz, letters, empty=-1):
    c = np.array([cx, -520.0, cz]); w.part = "wooden frame"; R = 208
    for a in (-1, 1):
        for b in (-1, 1):
            q = c + X * 212 * a + Z * 212 * b
            for j in range(5):
                w.plate(q + UP * (-130 + 118 * j), X, UP, (26, 26, 114), JADE)
    for y in (-60.0, 380.0):
        for e in (-1, 1):
            w.plate(c + UP * y + Z * 212 * e, UP, X, (24, 22, 396), JADE); w.plate(c + UP * y + X * 212 * e, UP, Z, (24, 22, 396), JADE)
    w.part = "wheel lying flat"; w.ring(c + UP * 44, UP, R - 24, 40, 14, 26, RUBY)
    for i in range(3):
        g = math.pi * i / 3; w.plate(c + UP * (44 + 0.1 * i), UP, on_(g, 0, 1), (18, 10 + 5 * i, 2 * R - 90), RUBY)
    n = len(letters)
    for i, ch in enumerate(letters):
        g = math.tau * i / n + 0.26; o = on_(g, 0, 1); p = c + UP * 64 + o * (R - 4); w.part = "little bowl"; w.ring(p, UP, 34, 22, 7, 9, W.BLUE)
        if i != empty:
            w.part = "snail in a bowl"; snail(w, p + UP * 6, on_(g + 1.2, 0, 1), 0.52)
        w.part = "letter"; f = W.unit(np.array([0.0 - 0.2 * p[0] / 700, 0.1, 1.0])); write_(w, ch, p + UP * 118, f, UP, 13.0, 12, GOLD)


def people(w):
    w.part = "curtain on a rail"
    for i in range(9):
        z = -330 - 62.0 * i
        for j in range(4):
            y = -590 + 150 * j
            if math.sqrt(z * z + y * y) < 1080 and math.sqrt(z * z + y * y) > 580:
                w.plate(np.array([14.0 * (-1) ** i, y, z]), W.unit(X + Z * 0.45 * (-1) ** i), UP, (62, 10, 144), RUBY)
    w.part = "man in slippers who is tiptoeing"
    p, f, u, s = man(w, np.array([20.0, -690.0, 730.0]), W.unit(np.array([0.95, 0, 0.1])), RUBY, 0.80, GOLD, ((0.5, 1.6), (0.9, 1.2)), JADE)
    for e in (-1, 1):
        w.plate(p(20, 8, 30 * e), u, f, (42, 18, 84), GOLD)
    w.part = "man with very big arms"
    p, f, u, s = man(w, np.array([-150.0, -690.0, 830.0]), W.unit(np.array([0.5, 0, -0.8])), JADE, 0.88, GOLD, ((0.7, 0.7), (0.2, -0.6)), RUBY); w.ring(p(96, 226, 30), W.unit(f - u * 0.4), 17, 9, 8, 9, GOLD)
    for e in (-1, 1):
        w.plate(p(4, 196, 84 * e), u, W.unit(s * e + f * 0.2), (56, 58, 60), JADE); w.plate(p(62, 254, 24 * e), f, W.unit(s * e + u * 0.35), (15, 12, 44), RUBY)
    w.part = "boy who writes the letters down"
    p, f, u, s = man(w, np.array([190.0, -690.0, 800.0]), W.unit(np.array([0.1, 0, -1])), GOLD, 0.56, RUBY, ((0.9, 0.7), (0.9, 0.7)), JADE); w.plate(p(96, 220, 0), W.unit(f - u * 0.9), s, (74, 9, 96), W.BLUE)
    w.part = "lettuce"
    c = np.array([-60.0, -655.0, 890.0])
    for i in range(11):
        g = 2.39996 * i; w.plate(c + on_(g, 8 + 3 * i, 40 - 2.6 * i), W.unit(on_(g, 0.5, 1)), W.unit(UP + on_(g, 0, 0.5)), (42, 7, 50), JADE)
    w.part = "globe with a string on it"
    c = np.array([330.0, -560.0, 800.0]); ball(w, c, 62, UP, JADE, 28, 11, skip=lambda d: math.sin(3 * d[0] + 4 * d[2] + 2 * d[1]) > 0.3); ball(w, c, 60, UP, GOLD, 28, 11, skip=lambda d: math.sin(3 * d[0] + 4 * d[2] + 2 * d[1]) <= 0.3); w.plate(c - UP * 94, UP, X, (60, 18, 60), RUBY)
    for i in range(7):
        g = 0.5 + 0.30 * i; w.plate(c + np.array([math.cos(g), 0.35 * math.sin(g), math.sin(g)]) * 82, Z, W.unit(np.array([-math.sin(g), 0.3 * math.cos(g), math.cos(g)])), (6, 6, 24), RUBY)
    w.part = "heap of books"
    r = np.random.default_rng(18)
    for x, z, n in ((-760.0, 330.0, 9), (780.0, 250.0, 7), (-330.0, 780.0, 5)):
        for i in range(n):
            w.plate(np.array([x, -672 + 27 * i, z]), W.unit(UP), on_(r.uniform(0, 3), 0, 1), (74, 22, 100), (RUBY, GOLD, JADE, W.BLUE)[i % 4])


def flat(w):
    w.part = "striped wallpaper"; n = 40
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        window = k % 10 in (3, 4) and math.sin(a) > -0.95
        for j in range(8):
            y = -640 + 150 * j; R = min(955, math.sqrt(1125 ** 2 - (abs(y) + 76) ** 2))
            if window and 2 <= j <= 5:
                w.part = "tall window"; o = on_(a, 0, 1); w.plate(on_(a, y, R), o, UP, (12, 14, 146), GOLD); w.plate(on_(a, y + 70, R - 22), o, on_(a + 1.57, 0, 1), (12, 14, math.tau * R / n * 0.96), GOLD); w.part = "striped wallpaper"; continue
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / n * 0.95, 11, 146), JADE if k % 4 == 0 else W.BLUE)
    w.part = "floor board"
    for i in range(-8, 9):
        x = 98.0 * i; half = math.sqrt(max(0, 850 ** 2 - x * x)); m = max(1, int(2 * half / 200))
        for j in range(m):
            w.plate(np.array([x, -704, -half + 2 * half * (j + 0.5) / m]), UP, Z, (92, 18, 2 * half / m * 0.96), W.BLUE)
    w.part = "silver trail"
    for q in range(4):
        for i in range(34):
            t = i / 34; a = (0.3, 2.6, -2.2, -0.9)[q] + 0.45 * math.sin(5 * t + q); y = -600 + 1300 * t; R = min(930, math.sqrt(1120 ** 2 - (abs(y) + 76) ** 2) - 22); w.plate(on_(a, y, R), on_(a, 0, 1), W.unit(UP + on_(a + 1.57, 0, 0.9 * math.cos(5 * t + q))), (13, 7, 37), GOLD)
        w.part = "snail in a bowl"; snail(w, on_(a, y + 40, R - 8), W.unit(UP + on_(a + 1.57, 0, 0.3)), 0.8, up=-on_(a, 0, 1)); w.part = "silver trail"


def build(w):
    big(w)
    frame(w, 570.0, 520.0, "ABCDEFGHIKLM")
    frame(w, -570.0, 520.0, "NOPQRSTUVXYZ", 4)
    people(w)
    flat(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shell that goes round and round", "snail for A", "horn with an eye on it", "zinc bowl", "wooden frame", "wheel lying flat", "little bowl", "snail in a bowl", "letter", "curtain on a rail", "man in slippers who is tiptoeing", "man with very big arms", "boy who writes the letters down", "lettuce", "globe with a string on it", "heap of books", "striped wallpaper", "tall window", "floor board", "silver trail")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Casements", "cytoplasm": ("Scriptorium", "rings"), "sky": "Rooftops"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Glaucus", "element": "Mass", "count": 2},
    {"species": "Salamander", "element": "Time", "count": 4},
    {"species": "VelvetWorm", "element": "Charge", "count": 4},
    {"species": "Tadpole", "element": "Space", "count": 4},
]
HIVES = []
