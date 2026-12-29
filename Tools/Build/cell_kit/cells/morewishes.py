"""The inside of a magic lamp, with the genie at home and somebody rubbing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "morewishes"
SEED = 1109
NAME = "More Wishes Is Not Allowed"
DESCRIPTION = "The inside of a lamp. It is bigger than you would think, and it has been done up nicely, a bit at a time. The core is the genie. He was in the bath. There has been somebody rubbing at the outside since ten past four, and he knows exactly what it is going to be, because it is always a million pounds, and then something about an ex, and then it goes quiet, and then a clever voice says, what if I wished for more wishes. In three thousand years one person has asked him if there was anything he wanted. He said he would have to think about it. He has got as far as a window."
ORIGIN = {
    "maker": "a tinsmith, and a wizard who wanted the last word",
    "today": "a cell is a home that nobody is shut in; this one has a spout",
    "needs": "a carpet to follow, a bath, a lot of cushions, and the only way out is up a spout",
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

FACE = W.unit(Z + UP * 0.10)
SPOUT = W.unit(X * 0.88 + UP * 0.44 + Z * 0.16)


def genie(w):
    """What is it NOW. Yes, master. What is it now, master."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        c = W.unit(FACE + side * e * 0.30 + UP * 0.12) * 488
        n = W.unit(c)
        for j, (r, team) in enumerate(((20, RUBY), (52, GOLD))):
            many = (5, 11)[j]
            for k in range(many):
                g = math.tau * k / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
                w.plate(c + n * (10 - 5 * j) + o * r, n, o, (math.tau * r / many * 0.9, 20, 32), team)
        w.rod([spot(FACE, e * x, y, 516)[0] for x, y in ((0.12, 0.34), (0.28, 0.40), (0.44, 0.37), (0.58, 0.28))], 34, 24, 42, JADE, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "nose"
    limb(w, [spot(FACE, 0, 0.06, 474)[0], spot(FACE, 0, -0.10, 560)[0], spot(FACE, 0, -0.20, 516)[0]], 32, GOLD, 28)
    w.part = "tash"
    for e in (-1, 1):
        pts = [spot(FACE, e * x, y, r)[0] for x, y, r in ((0.05, -0.27, 512), (0.24, -0.31, 520), (0.46, -0.24, 526), (0.62, -0.06, 540), (0.58, 0.05, 550))]
        limb(w, pts, 27, JADE, 27, lambda t: 1.15 - 0.85 * t)
    w.part = "mouth"
    for k in range(-2, 3):
        q, m = spot(FACE, 0.08 * k, -0.45 - 0.0 * k, 476)
        w.plate(q, m, UP, (38, 22, 26), RUBY)
    w.part = "beard"
    p = spot(FACE, 0, -0.66, 500)[0]
    limb(w, [p, p - UP * 90 + FACE * 70, p - UP * 190 + FACE * 150, p - UP * 230 + FACE * 240], 58, JADE, 32, lambda t: 1.1 - 0.95 * t)
    w.part = "turban"
    for a in range(5):
        y, r = 330 + 56 * a, (372, 402, 372, 292, 168)[a]
        n = int(round(math.tau * r / 74))
        for k in range(n):
            g = math.tau * (k + 0.5 * (a % 2)) / n
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * r + UP * (y + 13 * math.sin(3 * g + a)), W.unit(o + UP * (0.05 + 0.26 * a)), W.unit(np.cross(UP, o) + UP * 0.35), (58, 30, math.tau * r / n * 0.92), GOLD if a % 2 else RUBY)
    ball(w, Z * 424 + UP * 420, 48, Z, JADE, 25, 13)
    for k in range(5):                                          # the good feather
        w.plate(Z * (430 - 18 * k) + UP * (492 + 46 * k), W.unit(Z + UP * 0.2), W.unit(UP - Z * 0.4), (46 - 5 * abs(k - 2), 12, 43), GOLD if k % 2 else JADE)
    w.part = "arm"                                              # folded. He was in the BATH
    for e, y in ((-1, -230), (1, -300)):
        a = W.unit(X * e * 0.95 + Z * 0.30 - UP * 0.35) * 500
        b = X * e * 560 + Z * 440 - UP * (330 if e > 0 else 270)
        h = -X * e * 160 + Z * 640 + UP * (y - 40)
        limb(w, [a, b, h], 50, GOLD, 42, lambda t: 1.15 - 0.4 * t)
        ball(w, h, 42, UP, GOLD, 25, 13)
        w.part = "bangle"
        w.ring(b + W.unit(h - b) * 300, W.unit(h - b), 58, 44, 20, 14, RUBY, fill=0.95)
        w.part = "arm"


def carpet(w):
    """Runs on its own. It likes to go round."""
    w.part = "carpet"
    n = 52
    for k in range(n):
        t = k / (n - 1)
        lo = 2.75 + 4.3 * t
        d = at(-0.34 - 0.12 * math.sin(2 * lo), lo)
        c = d * (880 + 34 * math.sin(9 * t * math.tau / 2))
        nx = at(-0.34 - 0.12 * math.sin(2 * lo + 0.1), lo + 0.05) * (880 + 34 * math.sin(9 * (t + 0.0116) * math.tau / 2))
        go = W.unit(nx - c)
        side = W.unit(np.cross(UP, go))
        up = W.unit(np.cross(go, side))
        for j in range(-2, 3):
            team = RUBY if abs(j) == 2 else ((GOLD if (k + j) % 3 == 0 else JADE) if abs(j) == 1 else (RUBY if k % 4 < 2 else GOLD))
            w.plate(c + side * 56 * j, up, go, (52, 14, 67), team)
        if k in (0, n - 1):
            for j in range(-5, 6):
                w.plate(c + side * 25 * j + go * (62 if k else -62), up, go, (9, 9, 50), GOLD)


def flat(w):
    w.part = "bath"                                             # still warm
    c = -X * 560 - Z * 560 - UP * 330
    p, f, u, s = loose(c, UP, X * 0.75 - Z * 0.65)
    n = 26
    for a in range(4):
        r = (0.72, 0.90, 1.0, 1.08)[a]
        for k in range(n):
            g = math.tau * (k + 0.5 * (a % 2)) / n
            q = p(205 * r * math.cos(g), -70 + 46 * a, 118 * r * math.sin(g))
            o = W.unit(f * math.cos(g) / 205 + s * math.sin(g) / 118)
            tang = W.unit(-f * math.sin(g) * 205 + s * math.cos(g) * 118)
            size = float(np.linalg.norm(-f * math.sin(g) * 205 + s * math.cos(g) * 118)) * r * math.tau / n
            w.plate(q, W.unit(o - u * 0.35), tang, (43, 15, size * 0.92), GOLD if a == 3 else W.BLUE)
    for x in (-1, 1):
        for z in (-1, 1):
            ball(w, p(140 * x, -108, 66 * z), 27, u, GOLD, 18, 11)
    w.part = "bubble"
    for k in range(24):
        g = k * 2.4
        q = p(160 * math.sqrt((k % 12) / 12) * math.cos(g), 62 + (70 + 26 * (k - 12) if k > 12 else 14 * math.sin(k)), 82 * math.sqrt((k % 12) / 12) * math.sin(g))
        ball(w, q, 24 + 9 * math.sin(k * 1.7), u, JADE, 17, 9)
    w.part = "duck"
    q = p(60, 118, 10)
    ball(w, q, 30, u, GOLD, 17, 11)
    ball(w, q + f * 27 + u * 30, 19, u, GOLD, 13, 9)
    w.plate(q + f * 52 + u * 28, f, s, (10, 18, 20), RUBY)
    w.part = "cushion"
    for k, (la, lo, team, trim) in enumerate(((-0.72, 0.55, RUBY, GOLD), (-0.80, 1.35, GOLD, RUBY), (-0.70, 2.2, JADE, GOLD), (-0.84, 2.9, RUBY, JADE), (-0.86, 4.9, GOLD, JADE), (-0.74, 5.6, JADE, RUBY))):
        d = at(la, lo)
        c = d * 990
        a, b = W.tangent_pair(d)
        g = k * 0.9
        a, b = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
        for i in range(-2, 3):
            for j in range(-2, 3):
                h = 56 * (1 - (i * i + j * j) / 9.5)
                nn = W.unit(-d + a * i * 0.22 + b * j * 0.22)
                w.plate(c - d * h + a * 54 * i + b * 54 * j, nn, a, (52, 16, 52), trim if i == j or i == -j else team)
        for i in (-1, 1):
            for j in (-1, 1):
                w.rod([c + (a * i + b * j) * 134, c + (a * i + b * j) * 172 - d * 14], 24, 20, 48, trim, normal=d, fill=0.94)
    w.part = "lantern"
    for k in range(7):
        d = at(0.62 + 0.10 * math.sin(k * 2), math.tau * k / 7 + 0.5)
        if d @ SPOUT > 0.80:
            continue
        c = d * 890
        turned(w, c, UP, [(-74, 8), (-48, 40), (0, 56), (44, 36), (62, 14)], lambda t, q: (GOLD, JADE, RUBY)[k % 3], course=26, pane=26, thick=12)
        q = c + UP * 84
        while np.linalg.norm(q) < 1090:
            w.plate(q, d, UP, (9, 9, 34), GOLD)
            q = q + UP * 40
    w.part = "window"                                           # he has drawn one, for now
    A = ("JJJJJJJJJ", "JWWWJWWWJ", "JWGWJWWWJ", "JWWWJWWWJ", "JJJJJJJJJ", "JWWWJWWWJ", "JWWWJRRWJ", "JRRRJRRRJ", "JJJJJJJJJ")
    mosaic(w, on_wall(at(0.12, -1.85), 1085, UP), A, 42, TEAM, thick=18, fill=0.93)


def spout(w):
    """Mind your head. And your shoulders. And then it is fine."""
    w.part = "spout"
    for j in range(6):
        r = 285 - 26 * j
        c = SPOUT * (960 + 38 * j)
        if (c @ c) ** 0.5 + 24 > 1168:
            break
        w.ring(c, SPOUT, r, 36, 22, max(12, int(r / 8.4)), GOLD if j % 2 == 0 else RUBY, fill=0.95)
    w.part = "thumb"                                            # the cloth, going past
    side = W.unit(np.cross(UP, SPOUT))
    v = W.unit(np.cross(SPOUT, side))
    for k in range(-2, 3):
        w.plate(SPOUT * 1140 + side * 44 * k + v * (40 + 10 * math.sin(k * 2)), W.unit(SPOUT + v * 0.2 * math.sin(k * 1.7)), v, (40, 13, 110), JADE)


def blue(d):
    if d[1] < -0.42:
        return RUBY if int(math.floor(math.atan2(d[2], d[0]) / 0.26)) % 2 else GOLD
    if -0.42 <= d[1] < -0.30:
        return GOLD
    for e in (-1, 1):
        if d @ spot(FACE, e * 0.62, -0.20, 1)[1] > 0.980:
            return RUBY
    return JADE if d[1] > 0.52 else None


def build(w):
    genie(w)
    spout(w)
    flat(w)
    carpet(w)
    wall(w, hole=lambda d: d @ SPOUT > 0.968, team=lambda d: GOLD if abs(d[1] - 0.80) < 0.03 or abs(d[1] + 0.02 * math.sin(12 * math.atan2(d[2], d[0]))) < 0.028 else W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, blue)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and d[1] < 0.5:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.88, 0.30)[k % 2], math.tau * (k + 0.25) / 18)
        if d @ SPOUT < 0.85:
            w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "tash", "mouth", "beard", "turban", "bangle", "arm", "duck", "bath", "bubble", "carpet", "lantern", "cushion", "window", "thumb", "spout")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 - X * 300 + UP * 210, UP * 10, UP, 110),
    "genie": eye(FACE * 1010 + UP * 20, UP * 20, UP, 90),
    "bath": eye(-X * 180 - Z * 800 + UP * 90, -X * 570 - Z * 560 - UP * 300, UP, 92),
    "spout": eye(Z * 640 + X * 200 + UP * 60, SPOUT * 1060, UP, 108),
    "carpet": eye(at(-0.05, 5.9) * 700, at(-0.36, 5.2) * 890, UP, 108),
    "window": eye(at(0.10, -1.55) * 590, at(0.10, -1.85) * 1085, UP, 96),
}
PARTS = {"nucleus": "Bud", "membrane": "Wicker", "cytoplasm": ("Threewishes", "streams"), "sky": "Upwelling"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Camel", "element": "Mass", "count": 4},
    {"species": "Peafowl", "element": "Time", "count": 2},
    {"species": "Leopard", "element": "Charge", "count": 4},
    {"species": "Scarab", "element": "Space", "count": 2},
    {"species": "Macaw", "element": "Mass", "count": 3},
]
HIVES = []
