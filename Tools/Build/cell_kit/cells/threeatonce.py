"""The stop at the edge of the Sea of Showers, outbound."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "threeatonce"
SEED = 5585
NAME = "She Says There Will Be Three at Once"
DESCRIPTION = "There are three people in the queue who have walked on the moon, and she is in front of them. The core is the earth, which is just coming up. She has got a string bag with a cauliflower in it, and a hat with a pin, and she has been here since twenty past. It is the number nine that you want. The nineteen only goes round the back. The commander has got a very large watch on the outside of his sleeve, and he has looked at it four times, and she has told him that it does not help. It is quite true that you can see it coming for a long way up here. There is a light on the hill that might be it. She has got her money ready in her glove. They had been told that there was nobody up here at all, and they had a speech ready about that. She said that it was very nice, dear, and was he sure that he was in the right queue."
ORIGIN = {
    "maker": "the lady at the front of the queue",
    "today": "who has been here since twenty past",
    "needs": "the earth with land, sea and clouds, a bus shelter with a roof and a bench, a stop with the number nine and a time table, an old lady with a hat, a coat and a string bag with a cauliflower, three astronauts in a queue with round helmets, packs and a large watch, a bus with lit windows on a hill, craters, hills of the moon, foot prints and a flag on a pole",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH.get(ch, "0" * 35)
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e
GROUND = -590.0


def earth(w):
    r = np.random.default_rng(21); w.part = "cloud over the earth"
    for a, v, L in ((1.0, 0.75, 5), (2.0, 0.42, 6), (0.9, -0.05, 5), (1.9, -0.45, 6), (1.2, -0.8, 4), (2.6, 0.05, 4)):
        for q in range(L):
            b, u = a + 0.115 * q / max(0.5, math.cos(v)), v + 0.035 * math.sin(q * 1.4); d = np.array([math.cos(b) * math.cos(u), math.sin(u), math.sin(b) * math.cos(u)]); w.plate(d * 510, d, np.array([-math.sin(b), 0.2, math.cos(b)]), (30 + 12 * math.sin(math.pi * (q + 0.5) / L), 12, 52), W.BLUE)
    L = [(np.array(c, float), s) for c, s in (((-0.35, 0.55, 0.75), 0.42), ((-0.62, 0.30, 0.72), 0.30), ((0.35, 0.60, 0.72), 0.36), ((0.55, 0.40, 0.73), 0.30), ((0.38, -0.12, 0.92), 0.40), ((0.30, -0.45, 0.84), 0.30), ((-0.42, -0.35, 0.83), 0.30), ((-0.36, -0.62, 0.70), 0.24), ((0.75, -0.50, 0.42), 0.24), ((0.0, -1.0, 0.0), 0.36), ((0.0, 1.0, 0.1), 0.26), ((-0.7, 0.2, -0.6), 0.6), ((0.7, 0.1, -0.7), 0.6))]
    for m in range(18):
        v = -1.45 + 0.1706 * m; R = 486 * math.cos(v); n = max(5, int(2 * math.pi * R / 82)); w.part = "land and sea"
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); land = any(np.linalg.norm(d - W.unit(c)) < s + 0.04 * math.sin(9 * a + 7 * v) for c, s in L); ice = abs(math.sin(v)) > 0.94; w.plate(d * (480 + (6 if land else 0)), d, np.array([-math.sin(a), 0, math.cos(a)]), (78, 14, 2 * math.pi * R / n - 5), W.BLUE if ice else GOLD if land else JADE)


def astronaut(w, c, f, k, t, watch):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); h = c + UP * 330 * k; w.part = "face of an astronaut"
    for e in (-1, 1):
        w.ring(h + (f * 62 + s * 18 * e + UP * 8) * k, f, 12 * k, 11, 10, 8, W.BLUE); w.plate(h + (f * 66 + s * 18 * e + UP * 8) * k, f, UP, (8, 8, 10), RUBY)
    for q in (-1, 0, 1):
        w.plate(h + (f * 50 + UP * 34 * q) * k, f, s, (32 * k, 9, (96 if q == 0 else 78) * k), GOLD)
    w.part = "helmet of an astronaut"; w.ring(h + f * 44 * k, f, 72 * k, 22, 20 * k, 18, t)
    for m in range(3):
        w.ring(h - f * (10 + 34 * m) * k, f, (76, 68, 40)[m] * k, 32 * k, 14, (15, 13, 8)[m], W.BLUE)
    w.part = "astronaut"; w.ring(h - UP * 82 * k, UP, 54 * k, 22, 18, 13, t)
    for m in range(4):
        w.ring(h - UP * (112 + 38 * m) * k, UP, (72, 78, 76, 72)[m] * k, 35 * k, 18, 14, W.BLUE if m != 3 else t)
    for e in (-1, 1):
        w.rod([h + (-UP * 112 + s * 80 * e) * k, h + (-UP * 168 + s * 112 * e + f * 16) * k, h + (-UP * 200 + s * 84 * e + f * 76) * k], 38 * k, 36, 54 * k, W.BLUE, normal=f)
        for m in range(2):
            w.ring(c + UP * (64 - 32 * m) * k + s * 38 * e * k, UP, 32 * k, 30 * k, 16, 9, W.BLUE)
        w.rod([c + UP * 14 * k + s * 38 * e * k - f * 14 * k, c + UP * 14 * k + s * 38 * e * k + f * 48 * k], 44 * k, 24, 44 * k, t, normal=UP)
    for q in range(3):
        w.plate(h + (f * 86 - UP * 128 + s * (24 * q - 24)) * k, f, UP, (18 * k, 10, 18 * k), (GOLD, RUBY, JADE)[q])
    w.part = "pack of an astronaut"; w.plate(h - UP * 140 * k - f * 110 * k, f, UP, (120 * k, 40, 140 * k), t)
    if watch:
        w.part = "large watch"; p = h + (-UP * 176 + s * 106 * -1 + f * 50) * k; w.ring(p + f * 24, W.unit(f + UP * 0.4), 26, 14, 12, 11, GOLD); w.plate(p + f * 26, W.unit(f + UP * 0.4), UP, (32, 9, 32), RUBY)


def stop(w):
    w.part = "old lady"; h = np.array([235.0, -300.0, 660.0]); f = W.unit(np.array([-0.20, 0.36, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 46 + s * 19 * e + u * 4, f, 16, 11, 9, 11, JADE); w.plate(h + f * 46 + s * 19 * e + u * 4, f, u, (13, 9, 13), W.BLUE)
    w.plate(h + f * 46 - u * 24, f, s, (9, 8, 24), RUBY); orb(w, h, 41, 16, GOLD, 10); w.part = "hat with a pin"; k = h + u * 48 - f * 10; w.ring(k, u, 64, 11, 32, 15, RUBY); w.ring(k + u * 24, u, 40, 34, 15, 11, RUBY); w.plate(k + u * 44, u, s, (46, 11, 46), RUBY); orb(w, k + u * 22 + f * 48 + s * 20, 13, 6, W.BLUE, 7); w.part = "old lady"
    for m in range(6):
        w.ring(h - UP * (62 + 34 * m), UP, (44, 58, 62, 68, 74, 78)[m], 32, 17, 14, JADE if m else W.BLUE)
        if m:
            w.plate(h - UP * (62 + 34 * m) + W.unit(np.array([-0.2, 0, 1])) * ((44, 58, 62, 68, 74, 78)[m] + 14), Z, UP, (13, 9, 13), GOLD)
    w.rod([h - UP * 80 - s * 60, h - UP * 134 - s * 92 + f * 12, h - UP * 176 - s * 100 + f * 40], 25, 23, 48, JADE, normal=f); w.part = "string bag"; b = h - UP * 236 - s * 108 + f * 44
    for q in range(8):
        a = 2 * math.pi * q / 8; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([b + UP * 44, b + d * 40 + UP * 8, b + d * 36 - UP * 34], 6, 6, 40, W.BLUE, normal=d)
    w.part = "cauliflower"; orb(w, b - UP * 10, 23, 9, GOLD, 9)
    for q in range(5):
        a = 1.2566 * q; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(b + d * 26 - UP * 38, d, UP, (22, 8, 30), JADE)
    astronaut(w, np.array([440.0, GROUND + 14, 560.0]), (-0.35, 0.22, 0.9), 0.98, RUBY, False); astronaut(w, np.array([660.0, GROUND + 14, 400.0]), (-0.42, 0.14, 0.9), 1.08, GOLD, True); astronaut(w, np.array([835.0, GROUND + 14, 170.0]), (-0.5, 0.08, 0.86), 1.1, JADE, False)
    w.part = "stop with the number nine"; c = np.array([-40.0, -330.0, 700.0]); c = np.array([-190.0, -190.0, 640.0]); n = W.unit(np.array([0.08, 0.12, 1.0])); w.rod([np.array([c[0], y, c[2]]) for y in np.linspace(GROUND + 20, -290, 5)], 18, 18, 66, W.BLUE, normal=Z); write_(w, "9", c + n * 18, n, UP, 17, 16, GOLD); w.ring(c, n, 78, 26, 16, 18, RUBY); w.plate(c, n, UP, (112, 12, 112), W.BLUE); w.part = "time table"; p = c - UP * 150; w.plate(p + n * 14, n, UP, (62, 10, 86), GOLD)
    for v in (-24, -8, 8, 24):
        w.plate(p + n * 26 + UP * v, n, X, (6, 6, 42), RUBY)
    w.part = "bus shelter"
    for x in (-360.0, -720.0):
        for z in (560.0, 380.0):
            if abs(x) < 700 or z < 500:
                w.rod([np.array([x, y, z]) for y in np.linspace(GROUND + 20, -120, 7)], 20, 20, 74, JADE, normal=Z)
    for i in range(5):
        for j in range(3):
            w.plate(np.array([-330.0 - 98 * i, -70.0 + 12 * j, 590.0 - 98 * j - 14 * i]), W.unit(np.array([0, 1, 0.12])), X, (94, 15, 94), RUBY if (i + j) % 2 else JADE)
    for i in range(4):
        for m in range(3):
            w.plate(np.array([-400.0 - 98 * i, -480 + 128.0 * m, 350.0]), Z, UP, (90, 9, 120), W.BLUE if m else JADE)
        w.plate(np.array([-400.0 - 98 * i, -492.0, 440.0]), UP, X, (62, 16, 92), GOLD)
    w.part = "bus on the hill"; c = np.array([-735.0, 285.0, -250.0]); d = W.unit(np.array([0.80, -0.12, 0.60])); n = W.unit(np.cross(UP, d)); n = n if n[2] > 0 else -n; u = np.cross(n, d); u = u if u[1] > 0 else -u
    for e in (-1, 1):
        for q in range(4):
            for y, t, hh in ((30, RUBY, 52), (88, GOLD, 54), (142, RUBY, 44), (196, GOLD, 54), (244, RUBY, 34)):
                w.plate(c + d * (74 * q - 111) + n * 62 * e + u * y, n, u, (70 if t == RUBY else 56, 12, hh), t)
        for y, t, hh in ((30, RUBY, 52), (88, W.BLUE, 54), (142, RUBY, 44), (196, W.BLUE, 54), (244, RUBY, 34)):
            w.plate(c + d * 156 * e + u * y, d, u, (108, 12, hh), t)
        w.ring(c + d * 96 * e + n * 66 - u * 8, n, 24, 18, 20, 11, W.BLUE); w.ring(c + d * 168 + n * 36 * e + u * 22, d, 12, 12, 12, 8, GOLD)
    for q in range(4):
        w.plate(c + d * (74 * q - 111) + u * 268, u, d, (124, 12, 70), W.BLUE)
    w.part = "crater"
    for x, z, r in ((60.0, 760.0, 50), (-520.0, 700.0, 70), (620.0, 660.0, 66), (330.0, -640.0, 90), (-200.0, -700.0, 80)):
        w.ring(np.array([x, GROUND + 26, z]), UP, r, 24, 24, 14, GOLD)
    w.part = "foot print"
    for q in range(7):
        w.plate(np.array([330.0 + 62 * q + 0.0, GROUND + 19, 760.0 - 36 * q + 26 * (q % 2)]), UP, W.unit(np.array([-0.8, 0, 0.5])), (24, 9, 46), RUBY)
    w.part = "flag on a pole"; c = np.array([880.0, 100.0, -200.0]); w.rod([np.array([c[0], y, c[2]]) for y in np.linspace(-420, 250, 10)], 12, 12, 72, W.BLUE, normal=Z)
    for q in range(4):
        for m in range(3):
            w.plate(np.array([850.0 - 46 * q, 240.0 - 42 * m, -196.0 + 9 * (q % 2)]), Z, X, (38, 9, 43), RUBY if (q + m) % 2 else W.BLUE)
    w.part = "ground of the moon"; r = np.random.default_rng(4)
    for i in range(-8, 9):
        for j in range(14):
            x, z = i * 118.0 + (59 if j % 2 else 0), 800.0 - 118 * j; far = max(0.0, math.hypot(x, z) - 620); y = GROUND + 0.0 * far + (0 if z > 200 else 26 * math.sin(i * 1.1 + j)); p = np.array([x, y, z])
            if np.linalg.norm(p) < 1052:
                w.plate(p, W.unit(np.array([0.05 * math.sin(i * 2.0), 1, 0.05 * math.cos(j * 1.7)])), X, (112, 15, 112), W.BLUE if (i * 3 + j * 5) % 4 else RUBY)
    w.part = "hill of the moon"
    for cx, cz, R, H in ((-720.0, -260.0, 255.0, 790.0), (700.0, -380.0, 230.0, 460.0)):
        for m in range(7):
            q0 = m / 7.0; rr = R * (1 - q0 * 0.78); n2 = max(6, int(2 * math.pi * rr / 105))
            for q in range(n2):
                a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; d2 = np.array([math.cos(a), 0, math.sin(a)]); p = np.array([cx, GROUND + 50 + H * q0, cz]) + d2 * rr
                if 520 < np.linalg.norm(p) < 1055:
                    w.plate(p, W.unit(d2 + UP * 0.42), UP, (2 * math.pi * rr / n2 - 7, 14, H / 7 + 4), W.BLUE if (q + m) % 3 else RUBY)


def build(w):
    earth(w)
    stop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cloud over the earth", "land and sea", "face of an astronaut", "helmet of an astronaut", "astronaut", "pack of an astronaut", "large watch", "old lady", "hat with a pin", "string bag", "cauliflower", "stop with the number nine", "time table", "bus shelter", "bus on the hill", "crater", "foot print", "flag on a pole", "ground of the moon", "hill of the moon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Antcity", "cytoplasm": ("Envelope", "rays"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
