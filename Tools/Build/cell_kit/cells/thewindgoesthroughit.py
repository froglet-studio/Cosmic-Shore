"""The middle of a wall on a hill, made of nothing but stones, and full."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "thewindgoesthroughit"
SEED = 4591
NAME = "The Wind Goes Straight Through It"
DESCRIPTION = "There is no glue in it. A man picked up each stone and turned it round once and put it down, and it stayed. That is all he did. He did it for four miles. If a wall has got no holes in it then the wind knocks it over, so he left the holes in, and now you cannot get a room there. There is a wren at the front, and a toad in the wet bit, and a stoat who is only passing. There are eleven snails who have sealed up their doors and gone to sleep until something happens. The lizard has got the south side. She paid extra. There is a mouse, who has been round to everybody to say that she is having a few friends in. The core is the stone that he kept until last. He turned it round once, and it did not go. He turned it round again. It is the only one that he ever turned round twice, and it has told them all, and they are very tired of hearing about it."
ORIGIN = {
    "maker": "stones, a hill, a steady wind and one careful man",
    "today": "if you leave some gaps then you will still be standing in the morning",
    "needs": "the inside of a dry stone wall with huge round and flat boulders fitted all round and bright gaps of sky between them, moss and stars of lichen on the stones, a wren singing on a ledge with her tail up, a fat toad, a stoat bending between two stones, a lizard in the sun, sealed snails in a cluster, ferns in the cracks, a mouse with a lantern and a very small table laid for six, tufts of wool, wind going through in long curling lines, and one great lumpy stone in the middle with a groove round it",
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


def boulder(w, c, size, n, t, seed, part="stone"):
    """One stone: a rounded lump, size = (across, up, through)."""
    r = np.random.default_rng(seed)
    u = W.unit(UP - n * (UP @ n) + W.tangent_pair(n)[0] * r.normal(0, 0.22))
    s = np.cross(u, n)
    w.part = part
    m = int(0.0021 * (size[0] * size[1] + size[1] * size[2] + size[0] * size[2])) + 14
    ph = r.uniform(0, 6, 3)
    for i in range(m):
        y = 1 - 2 * (i + 0.5) / m
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        q = np.sign(d) * np.abs(d) ** 0.72                          # squarer than an egg
        q = q * (1 + 0.07 * math.sin(3 * d[0] + ph[0]) * math.sin(3 * d[1] + ph[1]))
        p = c + s * q[0] * size[0] + u * q[1] * size[1] + n * q[2] * size[2]
        if p @ W.unit(c) > np.linalg.norm(c) + 46 and part == "stone":
            continue
        nn = W.unit(s * d[0] / size[0] + u * d[1] / size[1] + n * d[2] / size[2])
        e = math.sqrt(4 * math.pi / m) * (abs(d[0]) * math.sqrt(size[1] * size[2]) + abs(d[1]) * math.sqrt(size[0] * size[2]) + abs(d[2]) * math.sqrt(size[0] * size[1])) * 0.74
        w.plate(p, nn, W.unit(s - nn * (s @ nn) + 1e-3 * u), (e * 0.94, 18, e * 1.06), t)


def last(w):
    """The only one that he ever turned round twice."""
    w.part = "last"
    for i in range(1200):
        y = 1 - 2 * (i + 0.5) / 1200
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        lump = 0.5 + 0.5 * math.sin(3.1 * d[0] + 1) * math.sin(2.7 * d[1] + 2) * math.sin(3.3 * d[2])
        z = d[1] + 0.34 * d[0] + 0.07 * math.sin(4 * d[2])
        if abs(z) < 0.045:
            continue
        w.plate(d * (490 + 48 * lump), d, W.unit(np.cross(d, UP + X * 0.34) + 1e-3 * Z), (36, 15, 52), GOLD if abs(z) < 0.15 else JADE if lump > 0.60 else W.BLUE if lump > 0.42 else RUBY)


def stones(w):
    """He turned it round once and put it down."""
    n = 0
    rows = (-0.95, -0.58, -0.22, 0.13, 0.48, 0.86)
    for j, la in enumerate(rows):
        m = max(5, int(math.tau * math.cos(la) * 1010 / 410))
        off = 0.37 * j
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m + off * 0.2 + 0.05 * math.sin(5.1 * n)
            d = at(la + 0.035 * math.sin(3.7 * n), a)
            n += 1
            if d @ Z > 0.80:
                continue
            wide = math.tau * math.cos(la) * 1010 / m
            size = (wide * (0.445 + 0.03 * math.sin(2.3 * n)), 172 + 20 * math.sin(1.9 * n), 112 + 30 * math.sin(3.1 * n))
            boulder(w, d * 1040, size, -d, W.BLUE if n % 5 else (RUBY, GOLD, JADE)[(n // 5) % 3], 100 + n)
    for i in range(34):                                              # little ones to wedge them
        d = at(-0.76 + 1.55 * ((i * 0.618) % 1), 2.39996 * i)
        if d @ Z > 0.80:
            continue
        boulder(w, d * 1000, (52, 30, 40), -d, (GOLD, RUBY, JADE)[i % 3], 400 + i, "wedge")
    w.part = "lichen"
    for i in range(46):
        d = at(-0.7 + 1.5 * ((i * 0.618 + 0.3) % 1), 2.39996 * i + 1.2)
        if d @ Z > 0.78:
            continue
        a, b = W.tangent_pair(d)
        for q in range(9):
            g = math.tau * q / 9
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(d * 906 + o * 27, d, o, (13, 8, 30), (GOLD, JADE)[i % 2])
        w.plate(d * 906, d, a, (18, 9, 18), RUBY)


def wind(w):
    """It goes straight through."""
    w.part = "wind"
    for i in range(7):
        y0, z0 = -430 + 150 * i, -320 + 90 * ((i * 3) % 7)
        pts = []
        for t in np.linspace(-1, 1, 25):
            x = 900 * t
            c = np.array([x, y0 + 70 * math.sin(2.6 * t + i) , z0 + 60 * math.cos(3 * t + i)])
            R = math.hypot(c[1], c[2])
            k = max(0, 1 - (x / 640) ** 2)
            if np.linalg.norm(c) < 680:
                o = W.unit(np.array([0, c[1], c[2]]) + 1e-3 * UP)
                c = np.array([x, 0, 0]) + o * math.sqrt(max(R * R, 680 ** 2 - x * x))
            pts.append(c)
        w.rod(pts, 25, 9, 62, W.BLUE if i % 2 else JADE, normal=UP, taper=lambda t: 0.35 + 0.9 * math.sin(math.pi * t))
        e = pts[-1]
        for k in range(12):                                          # curling at the end
            g = 0.55 * k
            r_ = 84 - 5.6 * k
            w.plate(e + UP * (84 - r_ * math.cos(g)) + X * -(r_ * math.sin(g)) * -1 * 0.8 - X * 30, Z, X * math.cos(g) + UP * math.sin(g), (20, 9, 0.55 * r_ + 8), W.BLUE if i % 2 else JADE)


def lodgers(w):
    p, f, u, s = loose(np.array([-520.0, 170.0, 560.0]), UP, W.unit(np.array([0.85, 0, 0.5])))
    w.part = "wren"                                                  # singing with her tail up
    for i in range(46):
        y = 1 - 2 * (i + 0.5) / 46
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        v = f * d[0] * 1.25 + u * d[1] + s * d[2] * 0.9
        w.plate(p(0, 74) + v * 62, W.unit(v), W.unit(-f - v * (-f @ v)), (28, 11, 34), GOLD if d[1] < -0.2 else RUBY)
    for i in range(20):
        y = 1 - 2 * (i + 0.5) / 20
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        w.plate(p(64, 128) + (f * d[0] + u * d[1] + s * d[2]) * 36, W.unit(f * d[0] + u * d[1] + s * d[2]), W.tangent_pair(d)[0], (23, 10, 24), RUBY)
    for e in (-1, 1):
        w.plate(p(124, 140 + 13 * e), s, W.unit(f + u * 0.42 * e), (10, 11, 58), GOLD)
        w.ring(p(76, 140, 33 * e), s, 8, 8, 8, 6, JADE)
        w.plate(p(-16, 78, 60 * e), s, W.unit(-f - u * 0.35), (42, 10, 88), JADE)
        w.rod([p(6, 14, 16 * e), p(14, -30, 18 * e)], 9, 9, 24, GOLD, normal=s)
    for q in (-1, 0, 1):
        w.plate(p(-88, 136, 15 * q), f, W.unit(u - f * 0.35 + s * 0.12 * q), (14, 9, 96), RUBY if q else GOLD)
    w.part = "ledge"
    for i in range(-1, 2):
        w.plate(p(64 * i, -44), u, f, (120, 24, 60), W.BLUE)
    p, f, u, s = loose(np.array([370.0, -560.0, 640.0]), W.unit(np.array([-0.1, 0.9, 0.4])), np.array([-0.5, 0, 0.8]))
    w.part = "toad"
    for i in range(80):
        y = 1 - 2 * (i + 0.5) / 80
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        v = f * d[0] * 1.1 + u * d[1] * 0.72 + s * d[2] * 1.15
        w.plate(p(0, 40) + v * 92, W.unit(v), W.tangent_pair(W.unit(v))[0], (31, 13 + 7 * (i % 4 == 0), 33), JADE if d[1] > -0.25 else GOLD)
    for e in (-1, 1):
        w.ring(p(62, 104, 50 * e), W.unit(f + s * e), 19, 20, 15, 8, GOLD)
        w.plate(p(66, 104, 54 * e), W.unit(f + s * e), s, (22, 13, 9), RUBY)
        w.rod([p(50, 10, 88 * e), p(96, -10, 118 * e), p(120, -34, 100 * e)], 26, 20, 38, JADE, normal=u)
        w.rod([p(-60, 14, 90 * e), p(-10, 0, 150 * e), p(-66, -34, 150 * e)], 34, 24, 44, JADE, normal=u)
    w.rod([p(92, 56, -58), p(110, 48), p(92, 56, 58)], 9, 12, 34, RUBY, normal=u)
    w.part = "stoat"                                                 # only passing
    P = [on_(0.42 - 0.052 * k, 360 + 54 * math.sin(0.8 * k), 830 + 26 * math.sin(0.8 * k + 1)) for k in range(10)]
    limb(w, P, 32, GOLD, 26, taper=lambda t: 0.62 + 0.55 * math.sin(math.pi * min(1, 0.1 + t)))
    h, f = P[0], W.unit(P[0] - P[1])
    s = W.unit(np.cross(UP, f))
    limb(w, [h, h + f * 50 + UP * 18, h + f * 84 + UP * 10], 27, GOLD, 24, taper=lambda t: 1.0 - 0.45 * t)
    for e in (-1, 1):
        w.ring(h + f * 34 + UP * 42 + s * 17 * e, W.unit(UP + f), 9, 8, 8, 6, RUBY)
        for q in (1, 6):
            w.rod([P[q] + s * 22 * e, P[q] - UP * 54 + s * 26 * e], 13, 13, 30, GOLD, normal=f)
    w.rod([P[-1], P[-1] - f * 80 + UP * 20, P[-1] - f * 150 + UP * 44], 19, 19, 34, RUBY, normal=UP)
    w.part = "snail"                                                 # sealed up their doors
    c0 = at(0.30, 2.95) * 900
    n = W.unit(-c0)
    a, b = W.tangent_pair(n)
    for i in range(11):
        g, R = 2.39996 * i, 62 * math.sqrt(i + 0.3)
        c = c0 + a * R * math.cos(g) + b * R * math.sin(g)
        t = (RUBY, GOLD, JADE)[i % 3]
        for k in range(17):
            z = 0.62 * k
            r_ = 42 * (1 - k / 19)
            w.plate(c + (a * math.cos(z) + b * math.sin(z)) * r_ + n * 2.6 * k, W.unit(n + (a * math.cos(z) + b * math.sin(z)) * 0.6), W.unit(-a * math.sin(z) + b * math.cos(z)), (17 * (1 - k / 28), 14, 0.62 * r_ + 5), t)
    p, f, u, s = loose(at(-0.25, 0.05) * 860, W.unit(-at(-0.25, 0.05)), W.unit(UP + Z * 0.6))
    w.part = "lizard"                                                # the south side
    P = [p(150, 14), p(96, 20), p(30, 22), p(-40, 18, 14), p(-110, 14, 0), p(-180, 12, -34), p(-240, 10, -10), p(-290, 10, 40)]
    limb(w, P, 24, JADE, 24, taper=lambda t: 0.85 + 0.35 * math.sin(3.6 * min(t, 0.5)) - 0.9 * max(0, t - 0.35))
    for x, z in ((80, 1), (80, -1), (-46, 1), (-46, -1)):
        w.rod([p(x, 16, 18 * z), p(x + 22, 22, 58 * z), p(x + 50, 4, 74 * z)], 14, 12, 28, JADE, normal=u)
    c = np.array([-190.0, -620.0, 660.0])                            # a very small table laid for six
    p, f, u, s = loose(c, W.unit(np.array([0, 0.9, 0.44])), X)
    w.part = "table"
    for x in range(-2, 3):
        w.plate(p(46 * x, 0), u, s, (42, 13, 110), RUBY)
    for x in (-90, 90):
        for e in (-1, 1):
            w.plate(p(x, -34, 44 * e), f, u, (12, 12, 54), RUBY)
    w.part = "plate"
    for i in range(6):
        w.ring(p(-66 + 66 * (i % 3), 12, 32 * (1 if i < 3 else -1)), u, 13, 8, 13, 8, GOLD if i % 2 else JADE)
    w.part = "mouse"
    q = p(-170, 0)
    w.plate(q + u * 14, W.unit(u + f * 0.2), f, (44, 40, 58), GOLD)
    w.plate(q + u * 46 + f * 26, W.unit(u + f * 0.2), f, (27, 25, 36), GOLD)
    for e in (-1, 1):
        w.ring(q + u * 74 + f * 14 + s * 20 * e, f, 15, 9, 12, 7, RUBY)
    w.rod([q - f * 34, q - f * 80 + u * 14, q - f * 110 + u * 60], 8, 8, 34, GOLD, normal=s)
    w.rod([q + f * 56 + u * 60, q + f * 56 + u * 24], 7, 7, 18, W.BLUE, normal=s)
    w.ring(q + f * 56 + u * 6, u, 13, 26, 9, 7, JADE)


def green(w):
    w.part = "fern"
    for i in range(13):
        d = at(-0.62 + 1.2 * ((i * 0.618 + 0.15) % 1), 2.39996 * i + 0.8)
        if d @ Z > 0.74:
            continue
        c = d * 930
        s = W.unit(np.cross(UP, d))
        for e in (-1, 0, 1):
            pts = [c, c - d * 60 + UP * 80 + s * 50 * e, c - d * 130 + UP * 96 + s * 120 * e, c - d * 180 + UP * 50 + s * 170 * e]
            w.rod(pts, 9, 9, 40, JADE, normal=s)
            for q in range(8):
                t = (q + 1) / 9 * 3
                j = min(2, int(t))
                p = pts[j] + (pts[j + 1] - pts[j]) * (t - j)
                o = W.unit(pts[j + 1] - pts[j])
                v = W.unit(np.cross(o, UP) + 1e-3 * s)
                L = 54 * (1 - 0.085 * q)
                for z in (-1, 1):
                    w.plate(p + v * z * (L / 2 + 6), W.unit(np.cross(o, v)), W.unit(v * z + o * 0.3), (12, 7, L), JADE)


def build(w):
    last(w)
    lodgers(w)
    wind(w)
    stones(w)
    green(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "last", "stone", "wedge", "lichen", "wind", "wren", "toad", "stoat", "snail", "lizard", "table", "plate", "mouse", "fern")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Constellation", "cytoplasm": ("Feather", "whorl"), "sky": "Dawn"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Centipede", "element": "Mass", "count": 2},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
