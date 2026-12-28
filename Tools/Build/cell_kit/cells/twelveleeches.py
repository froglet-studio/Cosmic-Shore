"""The front room of a doctor in Whitby, by the sea, in the winter of 1850, with some leeches in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "twelveleeches"
SEED = 5306
NAME = "Three of Them Rang So It Is Going to Be a Bad One"
DESCRIPTION = "Every doctor had leeches. They were for putting on people. But he had kept his in a jar on the window sill, and he had noticed that when there was a storm coming they all went up to the top. So he made them something to do. It had twelve glass bottles, in a ring, so that they could see one another and would not be lonely. There was one leech in each, with an inch and a half of rain water. When it came over bad they climbed up into the neck of the bottle, and there was a bit of whalebone there, and they pushed it, and it let go of a little hammer, and that hit the bell. If one of them rang then it might be nothing. If it was three or more you got your boat in. He called them his jury of philosophers. He wrote a letter each time to say what they thought, before the storm, so that nobody could say afterwards that he had made it up, and he had twenty-eight right. He took it to the Great Exhibition, and it had gold all over it. He wanted the government to put one on every bit of the coast. They put in a barometer instead. The leeches had it right again on Tuesday. The core is the bell."
ORIGIN = {
    "maker": "a doctor who was good at noticing",
    "today": "if you would like to know then ask twelve of them",
    "needs": "a great golden bell with patterned bands and a loop at the top, twelve tall glass bottles that stand round it in a ring with a leech in each one, some low in the water and three right up in the neck, thin chains that go from the bottles to small hammers all round the bell, a round table with carved legs, a doctor at a desk who is writing a letter as fast as he can, a pile of letters with seals, a big window with waves coming over the harbour wall and forked lightning, fishing boats with brown sails who are running in, a ruined abbey on a cliff with nothing in its arches, a barometer on the wall that says fair, a fire in the grate, a cat with its fur up, an umbrella stand, and a lady holding her hat on",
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

FL = -590.0
WC = 0.10


def bell(w):
    w.part = "golden bell"

    def skin(x, y, d):
        a = math.atan2(d[2], d[0]); q = d[1]
        if 0.50 < q < 0.56 or -0.10 < q < -0.05 or -0.52 < q < -0.47:
            return RUBY
        if -0.05 < q < 0.50:
            u = (a / math.tau * 12) % 1; v = (q + 0.05) / 0.55; return JADE if abs(u - 0.5) * 2 < 0.62 * (1 - v) and abs(u - 0.5) * 2 > 0.62 * (1 - v) - 0.30 else GOLD
        return GOLD if q > -0.95 else W.BLUE
    coat(w, skin, 1700, 486, size=(40, 22, 40)); w.part = "lip of the bell"
    for q, (R, y) in enumerate(((486, -300), (512, -336), (540, -372))):
        w.ring(UP * y, UP, R, 34, 26, 60, GOLD if q != 1 else RUBY)
    w.part = "loop at the top of the bell"; w.plate(UP * 516, UP, X, (120, 30, 120), RUBY); w.ring(UP * 590, Z, 58, 34, 26, 16, GOLD)
    for i in range(12):
        a = math.tau * (i + 0.5) / 12; w.part = "small hammer"; d = on_(a, 0, 1); w.plate(d * 566 + UP * -372, d, on_(a + 1.57, 0, 1), (28, 34, 28), RUBY); w.rod([d * 590 - UP * 372, d * 622 - UP * 330, d * 640 - UP * 250], 9, 9, 40, RUBY, normal=on_(a + 1.57, 0, 1))


def bottles(w):
    up = {2, 6, 10}
    for i in range(12):
        a = math.tau * (i + 0.5) / 12; c = on_(a, FL + 90, 735); w.part = "glass bottle"; sk = i in up
        if abs(((a - math.pi / 2 + math.pi) % math.tau) - math.pi) < 0.1:
            continue
        for q in range(12):
            b = math.tau * q / 12; o = on_(b, 0, 1)
            w.plate(c + UP * 92 + o * 58, o, UP, (8, 7, 176), W.BLUE); w.rod([c + UP * 182 + o * 56, c + UP * 214 + o * 36, c + UP * 236 + o * 24], 8, 7, 28, W.BLUE, normal=on_(b + 1.57, 0, 1))
        for y, R in ((4, 58), (92, 60), (180, 58), (240, 25), (296, 25)):
            w.ring(c + UP * y, UP, R, 9, 9, 14 if R > 30 else 9, JADE if y == 296 else W.BLUE)
        for q in range(6):
            w.plate(c + UP * 268 + on_(math.tau * q / 6, 0, 24), on_(math.tau * q / 6, 0, 1), UP, (7, 6, 46), W.BLUE)
        w.part = "rain water in the bottle"; w.plate(c + UP * 26, UP, on_(a, 0, 1), (78, 34, 78), JADE); w.part = "leech"; r = 26.0
        if sk:
            P = [c + UP * 150 + on_(a, 0, 14), c + UP * 200 - on_(a, 0, 12), c + UP * 250, c + UP * 320 + on_(a, 0, 4), c + UP * 344 - on_(a, 0, 22)]
        else:
            P = [c + UP * (62 + 5 * v) + on_(a + 1.1 * v + i, 0, r) for v in range(5)]
        for v in range(4):
            k = (20, 25, 22, 14)[v] * (0.72 if sk else 1); w.rod([P[v], P[v + 1]], k, k, 24, RUBY, normal=on_(a + 1.57, 0, 1))
        w.part = "thin chain"; A = c + UP * 330; B = on_(a, -250, 646)
        for v in range(8):
            p = A + (B - A) * (v + 0.5) / 8 - UP * 16 * math.sin(math.pi * (v + 0.5) / 8); w.plate(p, np.cross(W.unit(B - A), on_(a + 1.57, 0, 1)), W.unit(B - A), (6, 6, 17), GOLD)
        w.part = "leaf of gold on a stand"; o = on_(a, 0, 1)
        for e in (-1, 1):
            w.plate(c - UP * 22 + on_(a + 1.57, 0, 44 * e), o, UP, (18, 18, 40), GOLD)
    w.part = "round table"
    for j, R in enumerate((590, 650, 710, 770, 826)):
        n = int(math.tau * R / 88)
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n; w.plate(on_(a, FL + 38, R), UP, on_(a, 0, 1), (56, 18, math.tau * R / n * 0.96), W.BLUE if j < 4 else (RUBY if i % 2 else JADE))


def storm(w):
    r = np.random.default_rng(28); w.part = "wall of the front room"; win = lambda a: abs(((a - WC + math.pi) % math.tau) - math.pi) < 0.78
    for j in range(9):
        y = FL + 92 + 92 * j; n = 44
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            if math.sin(a) > 0.74 or (win(a) and 1 <= j <= 7) or y * y + 1010 ** 2 > 1165 ** 2:
                continue
            w.plate(on_(a, y, 975), on_(a, 0, 1), UP, (math.tau * 975 / n * 0.95, 20, 88), W.BLUE if i % 4 else JADE)
    w.part = "bar of the big window"
    for i in range(7):
        a = WC - 0.80 + 1.60 * i / 6
        for q in range(7):
            w.plate(on_(a, FL + 184 + 92 * q, 960), on_(a, 0, 1), UP, (18, 24, 88), RUBY)
    w.part = "wave over the harbour wall"
    for i in range(22):
        a = WC - 0.74 + 1.48 * i / 21; h = 60 + 120 * abs(math.sin(2.3 * i))
        for q in range(4):
            t = q / 3; w.plate(on_(a, FL + 176 + h * t, 1024 - 34 * t * t), W.unit(-on_(a, 0, 1) + UP * (1.1 - 0.8 * t)), on_(a + 1.57, 0, 1), (h / 3.2, 12, 64), (JADE, JADE, W.BLUE, GOLD)[q])
    w.part = "forked lightning"
    for a0, y0 in ((WC - 0.39, 300.0), (WC + 0.36, 330.0)):
        P = [on_(a0, y0, 1000)]
        for q in range(6):
            P.append(P[-1] + on_(a0 + 1.57, 0, 44 * (-1) ** q + 10) - UP * 62)
        w.rod(P, 15, 9, 54, GOLD, normal=on_(a0, 0, 1)); w.rod([P[2], P[2] + on_(a0 + 1.57, -50, 60), P[2] + on_(a0 + 1.57, -96, 54)], 11, 8, 40, GOLD, normal=on_(a0, 0, 1))
    w.part = "fishing boat running in"
    for a, y in ((WC - 0.21, -120.0), (WC + 0.24, -90.0), (WC + 0.62, -110.0)):
        c = on_(a, y, 985); s = on_(a + 1.57, 0, 1); o = on_(a, 0, 1); w.rod([c - s * 62 + UP * 18, c - s * 24, c + s * 30, c + s * 66 + UP * 24], 26, 22, 36, W.BLUE, normal=o); w.plate(c + UP * 74, o, UP, (7, 7, 120), GOLD)
        for q in range(3):
            w.plate(c + UP * (40 + 32 * q) + s * 8, o, W.unit(s + UP * 0.3), (28, 7, 84 - 18 * q), RUBY)
    w.part = "abbey on the cliff"; c = on_(WC - 0.60, 60, 1000); s = on_(WC - 0.60 + 1.57, 0, 1); o = -on_(WC - 0.60, 0, 1)
    for i in range(5):
        for q in range(3):
            w.plate(c + s * (-120 + 60 * i) + UP * (20 + 42 * q), o, UP, (15, 18, 40), GOLD)
        if i < 4:
            w.rod([c + s * (-114 + 60 * i) + UP * 128, c + s * (-90 + 60 * i) + UP * 168, c + s * (-66 + 60 * i) + UP * 128], 12, 16, 30, GOLD, normal=o)


def room_things(w):
    f = lambda p: W.unit(np.array([-p[0], 0, -p[2]])); c = np.array([-170.0, FL + 48, 800.0]); w.part = "desk"; w.plate(c + UP * 62, UP, X, (70, 10, 150), RUBY)
    for x in (-62, 62):
        w.plate(c + X * x + UP * 29, X, UP, (60, 12, 54), RUBY)
    w.part = "doctor writing as fast as he can"; p = c - Z * 66; w.plate(p + UP * 92, Z, UP, (54, 34, 62), JADE); w.plate(p + UP * 142, Z, UP, (30, 28, 32), GOLD); w.plate(p + UP * 162 - Z * 4, UP, X, (34, 12, 36), W.BLUE); w.rod([p + X * 32 + UP * 110, p + X * 44 + UP * 82 + Z * 24, p + X * 14 + UP * 78 + Z * 52], 14, 13, 34, JADE, normal=UP); w.plate(p + X * 12 + UP * 100 + Z * 58, X, W.unit(UP + X * 0.4), (13, 5, 48), W.BLUE); w.part = "letter with a seal"
    r = np.random.default_rng(12)
    for i in range(14):
        q = c + np.array([-54.0 + 18 * (i % 7), 71 + 5 * (i // 7), 6 + 16 * (i % 2)]); w.plate(q, W.unit(UP + 0.05 * r.normal(size=3)), X, (24, 4, 34), W.BLUE if i % 2 else GOLD)
        if i % 2:
            w.plate(q + UP * 5, UP, X, (7, 5, 7), RUBY)
    w.part = "lady holding her hat on"; c = np.array([230.0, FL + 50, 800.0]); g = f(c); s = np.cross(UP, g)
    for q in range(3):
        w.ring(c + UP * (16 + 32 * q), UP, 52 - 13 * q, 31, 10, 11, RUBY)
    w.plate(c + UP * 118, g, UP, (36, 26, 46), JADE); w.plate(c + UP * 158, g, UP, (26, 25, 28), GOLD); w.ring(c + UP * 176, UP, 26, 7, 22, 11, JADE); w.plate(c + UP * 184, UP, g, (28, 14, 28), RUBY); w.rod([c + s * 20 + UP * 134, c + s * 50 + UP * 160, c + s * 34 + UP * 188], 11, 11, 32, JADE, normal=g); w.rod([c - s * 20 + UP * 134, c - s * 46 + UP * 110, c - s * 30 + UP * 84], 11, 11, 32, JADE, normal=g)
    w.part = "cat with its fur up"; c = np.array([40.0, FL + 50, 850.0]); w.rod([c + X * 34 + UP * 36, c + X * 12 + UP * 58, c - X * 14 + UP * 56, c - X * 34 + UP * 34], 26, 24, 26, W.BLUE, normal=Z); w.plate(c + X * 48 + UP * 40, X, UP, (24, 24, 24), W.BLUE); w.rod([c - X * 38 + UP * 46, c - X * 50 + UP * 84, c - X * 44 + UP * 118], 17, 17, 34, W.BLUE, normal=Z)
    for x in (-32, -20, 22, 34):
        w.plate(c + X * x + UP * 13, Z, UP, (8, 9, 28), W.BLUE)
    for q in range(6):
        w.plate(c + X * (-26 + 11 * q) + UP * (74 - 0.02 * (q * 11 - 28) ** 2), Z, W.unit(UP + X * 0.1 * (q - 2.5)), (5, 5, 16), GOLD)
    for e in (-1, 1):
        w.plate(c + X * 48 + Z * 8 * e + UP * 57, X, UP, (8, 6, 12), W.BLUE); w.plate(c + X * 62 + Z * 7 * e + UP * 42, X, UP, (5, 4, 5), JADE)
    w.part = "barometer that says fair"; a = 2.72; c = on_(a, -60, 940); o = -on_(a, 0, 1); w.ring(c, o, 62, 20, 16, 18, RUBY); w.plate(c, o, UP, (94, 10, 94), W.BLUE); w.plate(c + UP * 118, o, UP, (30, 16, 120), RUBY); w.plate(c - UP * 88, o, UP, (26, 16, 44), RUBY); write_(w, "FAIR", c + UP * 22 + o * 9, o, UP, 3.0, 6, GOLD); w.plate(c + o * 13 - UP * 10, o, W.unit(UP + np.cross(UP, o) * 0.6), (6, 6, 54), JADE)
    w.part = "fire in the grate"; a = 4.71; c = on_(a, FL + 60, 930); o = -on_(a, 0, 1); s = np.cross(UP, o)
    for e in (-1, 1):
        w.plate(c + s * 92 * e + UP * 70, o, UP, (36, 46, 176), RUBY)
    w.plate(c + UP * 172, o, s, (34, 60, 236), RUBY); r = np.random.default_rng(3)
    for i in range(12):
        w.plate(c + s * (-52 + 9.5 * i) + UP * (32 + 34 * r.random()) + o * 6 * (i % 3), W.unit(o + 0.3 * r.normal(size=3)), W.unit(UP + s * 0.4 * r.normal()), (14, 8, 56), GOLD if i % 3 else JADE)
    w.part = "umbrella stand"; c = np.array([420.0, FL + 48, 690.0]); w.ring(c + UP * 34, UP, 26, 66, 9, 10, JADE)
    for q in range(3):
        v = W.unit(UP + on_(2.1 * q, 0, 0.16)); w.plate(c + v * 84 + on_(2.1 * q, 0, 9), np.cross(v, X), v, (15, 15, 120), (RUBY, GOLD, W.BLUE)[q])


def build(w):
    bell(w)
    bottles(w)
    room_things(w)
    storm(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "golden bell", "lip of the bell", "loop at the top of the bell", "small hammer", "glass bottle", "rain water in the bottle", "leech", "thin chain", "leaf of gold on a stand", "round table", "wall of the front room", "bar of the big window", "wave over the harbour wall", "forked lightning", "fishing boat running in", "abbey on the cliff", "desk", "doctor writing as fast as he can", "letter with a seal", "lady holding her hat on", "cat with its fur up", "barometer that says fair", "fire in the grate", "umbrella stand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Lightning", "cytoplasm": ("Onthestoop", "streams"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "Bladderwrack", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Horsetail", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Triturus", "element": "Mass", "count": 2},
    {"species": "Backswimmer", "element": "Time", "count": 4},
    {"species": "Macrochelys", "element": "Charge", "count": 2},
    {"species": "Gerris", "element": "Space", "count": 3},
]
HIVES = []
