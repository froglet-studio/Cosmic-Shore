"""A hedge in India in 1870, higher than two men and too thick for a snake."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "hedgeacross"
SEED = 5296
NAME = "They Grew a Hedge Right across India"
DESCRIPTION = "It was about the salt. There was a tax on it, and it was cheap on one side and dear on the other, and so people carried it over at night. They could have built a wall. But there was not a lot of stone about, and somebody thought of thorns. So they planted them, all the way from the mountains to the middle of the country and round the corner, and it took thirty years. It was twelve feet high and fourteen feet thick, and there was prickly pear in the gaps. White ants ate it. So did fire, and rats, and in one place a storm of sand went right over the top of it and stayed there. There were twelve thousand men who walked up and down beside it all night with a lamp. People threw bags of salt over the top to their cousins. Then one day somebody moved the tax, and everybody went home. It went back to being bushes. Nobody could remember that it had been there, and it was as long as the road from London to the far side of Turkey. A man read about it in an old book that he had bought for next to nothing, and went to look for it, and looked for three years. He found a bit. It was a bank with some thorn trees on. The core is the salt."
ORIGIN = {
    "maker": "someone in an office with a map and a ruler",
    "today": "if you cannot find a stone then plant a bush",
    "needs": "a great lump of salt made of hundreds of clean square crystals, big ones and small ones growing out of each other, a very thick high hedge that winds round it and away over the hills with thorns sticking out of the top, a path beside it, guards with lamps and long sticks, a gate with a striped pole and a hut, two men on the two sides of the hedge with a bag of salt going over between them, a cart with two oxen, a sand drift over one place in the hedge, prickly pears with round flat leaves, ants in a line who are carrying bits of it away, a tree on a hill, a map on a table with a ruler, and an old book lying open",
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


def height(x, z):
    return 34 * math.sin(0.0075 * x + 0.6) + 26 * math.sin(0.010 * z + 0.004 * x)


def on_ground(x, z, y=0.0):
    return np.array([x, FL + height(x, z) + y, z])


def salt(w):
    """square crystals on a ball, each block turned its own way, small ones on the shoulders of the big ones"""
    r = np.random.default_rng(1870); n = 230
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); a = 2.39996 * i; d = np.array([q * math.cos(a), y, q * math.sin(a)]); s = W.unit(np.cross(d, W.unit(r.normal(size=3)))); k = r.uniform(62, 104); out = r.uniform(0, 34); w.part = "salt crystal"; T = JADE if r.random() < 0.16 else W.BLUE
        nn = W.unit(d + 0.34 * r.normal(size=3)); s = W.unit(np.cross(nn, s)); u = np.cross(nn, s); c = d * (488 + out)
        for v in range(3):
            w.plate(c + nn * (18 * v - 4), nn, s, (k * (1 - 0.24 * v), 16, k * (1 - 0.24 * v)), T if v < 2 else (GOLD if T == JADE else JADE))
        if i % 2:
            w.part = "small salt crystal"; p = d * (556 + out) + s * k * 0.55 + u * k * 0.40; w.plate(p, W.unit(nn + 0.4 * s), W.unit(u + 0.3 * nn), (24, 24, 24), W.BLUE if i % 4 == 1 else RUBY)


def hedge_way(t):
    a = 2.75 + 5.9 * t; R = 700 + 60 * math.sin(5 * t); return on_ground(R * math.cos(a), R * math.sin(a))


def hedge(w):
    r = np.random.default_rng(12); n = 104
    for i in range(n):
        t = i / n; A, B = hedge_way(t), hedge_way((i + 1) / n); c = (A + B) / 2; d = W.unit(B - A); s = W.unit(np.cross(UP, d)); L = float(np.linalg.norm(B - A))
        if 0.846 < t < 0.884:
            continue
        low = 3 if 0.66 < t < 0.95 else 5; w.part = "thick hedge"
        for q in range(low):
            for e in (-1, 1):
                w.plate(c + s * (34 + r.uniform(-5, 6)) * e + UP * (24 + 44 * q), W.unit(s * e + 0.16 * r.normal(size=3)), W.unit(d + 0.18 * r.normal() * UP), (45, 22, L * 0.92), JADE if (i + q) % 4 else W.BLUE)
        w.plate(c + UP * (18 + 44 * low), W.unit(UP + 0.2 * r.normal(size=3)), d, (66, 20, L * 0.88), JADE if i % 6 else W.BLUE); w.part = "thorn"
        for q in range(4):
            p = c + s * r.uniform(-26, 26) + d * r.uniform(-0.4, 0.4) * L + UP * (34 + 44 * low); v = W.unit(UP + 0.6 * r.normal(size=3)); w.plate(p + v * 20, W.unit(np.cross(v, d)), v, (6, 6, r.uniform(28, 50)), RUBY)
        w.part = "path beside the hedge"; w.plate(c + s * 104 + UP * 2, UP, d, (54, 12, L * 0.95), GOLD)
    w.part = "gate with a striped pole"; c = hedge_way(0.867); d = W.unit(hedge_way(0.872) - hedge_way(0.862)); s = W.unit(np.cross(UP, d))
    for e in (-1, 1):
        w.plate(c + d * 58 * e + UP * 80, s, UP, (24, 24, 150), RUBY)
    for q in range(6):
        w.plate(c + d * (-46 + 18.4 * q) + UP * 74, s, d, (13, 13, 17), GOLD if q % 2 else W.BLUE)
    w.part = "sand drift over the hedge"; t0 = 0.50
    for i in range(9):
        for j in range(7):
            p = hedge_way(t0 + 0.012 * i); d = W.unit(hedge_way(t0 + 0.012 * i + 0.004) - p); s = W.unit(np.cross(UP, d)); x = -170 + 57 * j; h = 262 * math.exp(-(x / 120) ** 2 - ((i - 4) / 3.2) ** 2); w.plate(p + s * x + UP * (h + 14), W.unit(UP + s * x / 120 * h / 170), d, (62, 12, 52), GOLD if (i + j) % 4 else W.BLUE)


def hills(w):
    w.part = "dry hill"
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 84.0 * i, 84.0 * j + 42 * (i % 2)
            if x * x + z * z < 900 ** 2:
                p = on_ground(x, z, -26); e = 6.0; g = np.array([-(height(x + e, z) - height(x - e, z)) / 2 / e, 1.0, -(height(x, z + e) - height(x, z - e)) / 2 / e]); w.plate(p, W.unit(g), Z, (84, 18, 84), W.BLUE if (i * 3 + j * 7) % 13 else RUBY)
    w.part = "tree on a hill"
    for a, R in ((0.12, 940.0), (3.05, 950.0), (4.3, 900.0)):
        b = on_(a, FL + 20, R); w.rod([b, b + UP * 110, b + UP * 190 + X * 20], 30, 30, 60, RUBY, normal=Z); r = np.random.default_rng(int(R))
        for q in range(22):
            v = W.unit(r.normal(size=3) * np.array([1.0, 0.5, 1.0])); w.plate(b + UP * 236 + v * np.array([110, 56, 110]), W.unit(v + 0.3 * r.normal(size=3)), W.unit(np.cross(v, UP) + 0.01), (54, 14, 54), JADE if q % 4 else GOLD)


def folk(w):
    f = lambda p: W.unit(np.array([-p[0], 0, -p[2]])); w.part = "guard with a lamp"
    for t in (0.05, 0.36, 0.69, 0.82):
        c = hedge_way(t); d = W.unit(hedge_way(t + 0.01) - hedge_way(t - 0.01)); s = W.unit(np.cross(UP, d)); p = c + s * 104 + UP * 10; man(w, p, d, RUBY, 0.80, GOLD, ((0.7, 0.5), (0.2, 0.3)), W.BLUE); w.rod([p + d * 58 + UP * 6, p + d * 58 + UP * 176], 7, 7, 56, W.BLUE, normal=s); w.ring(p - d * 42 + UP * 74, UP, 14, 26, 8, 8, GOLD)
    w.part = "hut by the gate"; p = hedge_way(0.945); d = W.unit(hedge_way(0.95) - hedge_way(0.94)); s = W.unit(np.cross(UP, d)); c = p + s * 175
    for q in range(3):
        for e in (-1, 1):
            w.plate(c + d * 52 * e + UP * (24 + 42 * q), d, s, (39, 12, 88), W.BLUE)
        w.plate(c + s * 48 + UP * (24 + 42 * q), s, d, (39, 12, 88), W.BLUE)
    for e in (-1, 1):
        w.plate(c + d * 34 * e + UP * 158, W.unit(UP + d * 0.7 * e), s, (84, 12, 130), GOLD)
    w.part = "bag of salt going over"; c = hedge_way(0.765); d = W.unit(hedge_way(0.77) - hedge_way(0.76)); s = W.unit(np.cross(UP, d)); top = c + UP * 236; w.plate(top, W.unit(UP + 0.4 * d), W.unit(s + 0.3 * UP), (46, 38, 54), W.BLUE); w.plate(top + s * 34 + UP * 12, s, UP, (18, 16, 20), RUBY); w.part = "man throwing it"; man(w, c + s * 116 + UP * 8, -s, GOLD, 0.84, GOLD, ((0.4, 1.4), (0.4, 1.4)), JADE); w.part = "his cousin, catching it"; man(w, c - s * 116 + UP * 8, s, RUBY, 0.84, GOLD, ((0.5, 1.3), (0.5, 1.3)), JADE)
    w.part = "cart with two oxen"; c = on_ground(-250.0, 520.0, 14); f1 = W.unit(np.array([1.0, 0, 0.25])); s = W.unit(np.cross(UP, f1)); w.plate(c + UP * 56, UP, f1, (84, 14, 130), GOLD)
    for e in (-1, 1):
        w.plate(c + s * 42 * e + UP * 78, s, f1, (30, 8, 130), RUBY); w.ring(c + s * 56 * e + UP * 40, s, 38, 18, 10, 12, RUBY); b = c + f1 * 150 + s * 34 * e; w.plate(b + UP * 66, UP, f1, (42, 44, 94), W.BLUE); w.plate(b + UP * 82 + f1 * 66, UP, f1, (28, 30, 34), W.BLUE)
        for v in (-1, 1):
            w.plate(b + UP * 106 + f1 * 62 + s * 14 * v, f1, W.unit(UP + s * 0.5 * v), (7, 7, 30), GOLD)
            for x in (-34, 34):
                w.plate(b + f1 * x + s * 13 * v + UP * 20, s, UP, (11, 11, 44), W.BLUE)
        w.plate(b - f1 * 92 + UP * 62, UP, f1, (8, 8, 74), GOLD)
    for q in range(3):
        w.plate(c + f1 * (-40 + 40 * q) + UP * 84, UP, s, (36, 34, 60), JADE)
    w.part = "prickly pear"; r = np.random.default_rng(3)
    for x, z in ((330.0, 560.0), (400.0, 480.0), (-470.0, 420.0), (190.0, 540.0)):
        b = on_ground(x, z, 4); n_ = W.unit(np.array([0.3 * r.normal(), 0, 1.0])); s = np.cross(UP, n_); P = [(0, 34, 0), (-26, 86, 0.5), (28, 84, -0.5), (-52, 132, 0.8), (6, 140, 0.0), (58, 128, -0.8)]
        for q, (xx, y, l) in enumerate(P):
            c = b + s * xx + UP * y + n_ * 7 * (q % 3 - 1); v = W.unit(UP - s * l * 0.7); w.plate(c, n_, v, (38, 13, 52), JADE); w.plate(c + v * 32, n_, v, (22, 11, 10), RUBY)
    w.part = "ant with a bit of the hedge"
    for i in range(9):
        c = on_ground(-330.0 + 58 * i, 690.0 + 22 * math.sin(i), 12); w.plate(c, UP, X, (17, 15, 20), RUBY); w.plate(c + X * 19, UP, X, (13, 12, 14), RUBY); w.plate(c - X * 20, UP, X, (14, 13, 17), RUBY); w.plate(c + UP * 26 + X * 8, W.unit(Z + 0.3 * X), W.unit(UP + 0.4 * X), (30, 5, 34), JADE)
        for e in (-1, 1):
            w.plate(c + Z * 14 * e - UP * 3, UP, W.unit(Z + 0.5 * X * e), (4, 4, 16), RUBY)
    w.part = "table with a map and a ruler"; c = on_ground(120.0, 800.0, 6); w.plate(c + UP * 62, UP, X, (104, 12, 170), RUBY); w.plate(c + UP * 72, UP, X, (90, 5, 150), W.BLUE)
    for q in range(6):
        w.plate(c + np.array([-52.0 + 21 * q, 78, -22 + 24 * math.sin(0.8 * q)]), UP, W.unit(X + Z * 0.7 * math.cos(0.8 * q)), (7, 5, 20), JADE)
    w.plate(c + np.array([4.0, 80, 34.0]), UP, W.unit(X + 0.12 * Z), (15, 8, 120), GOLD)
    for x in (-74, 74):
        for z in (-42, 42):
            w.plate(c + X * x + Z * z + UP * 28, X, UP, (12, 12, 54), RUBY)
    w.part = "old book lying open"; c = on_ground(-90.0, 830.0, 22)
    for e in (-1, 1):
        w.plate(c + X * 34 * e, W.unit(UP - X * 0.22 * e), Z, (62, 12, 88), W.BLUE); w.plate(c + X * 34 * e - UP * 13, W.unit(UP - X * 0.22 * e), Z, (68, 7, 96), RUBY)
        for q in range(5):
            w.plate(c + X * 34 * e + UP * 11 + Z * (-30 + 15 * q), W.unit(UP - X * 0.22 * e), W.unit(X + UP * 0.22 * e), (5, 5, 44), JADE)


def build(w):
    salt(w)
    folk(w)
    hedge(w)
    hills(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "salt crystal", "small salt crystal", "thick hedge", "thorn", "path beside the hedge", "gate with a striped pole", "sand drift over the hedge", "dry hill", "tree on a hill", "guard with a lamp", "hut by the gate", "bag of salt going over", "man throwing it", "his cousin, catching it", "cart with two oxen", "prickly pear", "ant with a bit of the hedge", "table with a map and a ruler", "old book lying open")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Wicker", "cytoplasm": ("Charmed", "streams"), "sky": "Neitherletgo"}
FLORA = [
    {"species": "PricklyPear", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Acacia", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Bamboo", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Cobra", "element": "Mass", "count": 2},
    {"species": "Mantid", "element": "Time", "count": 2},
    {"species": "Peafowl", "element": "Charge", "count": 2},
    {"species": "Ant", "element": "Space", "count": 4},
]
HIVES = []
