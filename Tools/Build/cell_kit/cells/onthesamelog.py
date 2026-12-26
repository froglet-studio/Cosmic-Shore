"""Sea lilies, who took a ship when they were small and never got off it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onthesamelog"
SEED = 4283
NAME = "They All Went on the Same Log"
DESCRIPTION = "A tree fell into the sea, a hundred and eighty million years ago, and it did not sink. Somebody very small got hold of it and hung on. Then so did her sister. They were only going to see what it was like. Most of their family live on the bottom, and stand in the mud, and wait for something to come by. These ones hung upside down from a log, by a stalk as long as a bus, with their arms wide open, and went round the whole of the world, and everything came by. They did it for twenty years. There were mussels on the log as well, and they got heavier, and nobody liked to say. The core is the middle of the log, where the first one took hold. It can feel them all, every one, pulling a little bit, all the same way. It knows that it is going down. It has not told them. It is going to do it very slowly, and very late at night."
ORIGIN = {
    "maker": "a log, a long time and nowhere special to be",
    "today": "if you all hold on to the same thing then you will all see the same things",
    "needs": "a dark sea with one enormous log lying right across the top of the cell, hung with dozens of sea lilies on long jointed stalks like strings of coins, each with a crown of feathery arms spread open and every one of them streaming the same way, tiny young ones between them, heaps of mussels along the log, coiled ammonites and long fish going past, a snowfall of crumbs, and a black mud floor far below with one that has already let go",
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


FLOW = W.unit(np.array([-0.55, 0.0, -0.84]))                         # every one of them, the same way


def lily(w, top, long, k, a, b, sway, n=10):
    """A stalk as long as a bus, and its arms wide open."""
    m = max(5, int(long / 37))
    pts = []
    for q in range(m + 1):
        t = q / m
        pts.append(top - UP * long * (t - 0.10 * t * t) + FLOW * long * 0.36 * t ** 1.7 + np.cross(UP, FLOW) * 26 * math.sin(2.6 * t + sway))
    pts = [p * max(1.0, 585 / np.linalg.norm(p)) for p in pts]
    if np.linalg.norm(pts[-1]) > 1000 or W.unit(pts[-1]) @ Z > 0.74:
        return False
    w.part = "stalk"
    for q in range(m):
        d = W.unit(pts[q + 1] - pts[q])
        w.ring((pts[q] + pts[q + 1]) / 2, d, (14 if q % 4 else 19) * k, 28, 11 * k, 5, a if q % 4 else b)
    c, d = pts[-1], W.unit(W.unit(pts[-1] - pts[-2]) + FLOW * 0.3)
    w.part = "cup"
    for q, big in enumerate((18, 26, 33)):
        w.ring(c + d * 21 * q * k, d, big * k, 20 * k, 13 * k, 9, b)
    t1, t2 = W.tangent_pair(d)
    for i in range(n):
        g = math.tau * i / n + sway
        o = t1 * math.cos(g) + t2 * math.sin(g)
        arm = [c + d * 60 * k + o * 34 * k, c + d * 112 * k + o * 84 * k, c + d * 142 * k + o * 142 * k + FLOW * 12 * k, c + d * 146 * k + o * 200 * k + FLOW * 40 * k, c + d * 122 * k + o * 246 * k + FLOW * 74 * k]
        w.part = "arm"
        w.rod(arm, 15 * k, 11 * k, 48 * k, a, normal=d, taper=lambda t: 1.2 - 0.7 * t)
        w.part = "feather"
        s = np.cross(d, o)
        for q in range(1, 5):
            p = arm[q] if q < 4 else (arm[3] + arm[4]) / 2
            for e in (-1, 1):
                w.plate(p + s * 27 * e * k + o * 10 * k, d, W.unit(s * e + o * 0.6), (19 * k, 5, 42 * k), b if q % 2 else a)
    return True


SECOND, AX2 = np.array([0.0, 640.0, 470.0]), W.unit(np.array([1.0, -0.06, -0.10]))


def log(w):
    """It is going to do it very slowly."""
    w.part = "bark"
    ax = W.unit(np.array([1.0, 0.10, 0.16]))
    c0 = UP * 620
    for q in list(range(-13, 14)) + list(range(100, 120)):           # and another log, that nobody has mentioned
        near = q >= 100
        q = q - 110 if near else q
        c = (SECOND if near else c0) + (AX2 if near else ax) * 78 * q - UP * 0.00012 * (78 * q) ** 2
        big = (92 if near else 128) - 2.2 * abs(q) + 7 * math.sin(1.9 * q)
        n = 15
        for k in range(n):
            g = math.tau * (k + 0.5 * (q % 2)) / n
            t1 = W.unit(np.cross(ax, Z))
            t2 = np.cross(ax, t1)
            o = t1 * math.cos(g) + t2 * math.sin(g)
            p = c + o * big
            if 560 < np.linalg.norm(p) < 1110 and (k * 3 + q) % 11:
                w.plate(p, o, ax, (math.tau * big / n * 0.9, 20, 74), RUBY if (k + q // 3) % 4 else GOLD)
    w.part = "mussel"
    r = np.random.default_rng(6)
    for i in range(150):
        x = r.uniform(-900, 900)
        g = r.uniform(0.3, 2.9) + math.pi
        c = c0 + ax * x - UP * 0.00012 * x * x
        o = UP * math.sin(g) * 1.0 + np.cross(ax, UP) * math.cos(g)
        p = c + W.unit(o) * r.uniform(142, 172)
        if np.linalg.norm(p) > 565 and np.linalg.norm(p) < 1090:
            for e in (-1, 1):
                w.plate(p + ax * 7 * e, W.unit(ax * e + o * 0.3), W.unit(o + ax * 0.2), (24, 6, 42), JADE if i % 3 else W.BLUE)
    w.part = "first"                                                 # where the first one took hold
    for j, la in enumerate((1.16, 0.96, 0.76, 0.56, 0.36, 0.16)):
        n = max(6, int(math.tau * 497 * math.cos(la) / 78))
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            d = at(la - 0.10 * math.sin(3 * a), a)
            w.plate(d * 496, d, W.unit(np.cross(UP, d)), (66, 18, 72), RUBY if (k + 2 * j) % 5 else GOLD)
    for k in range(13):
        a = math.tau * k / 13
        L = 5 + (3 * k) % 4
        w.part = "firststalk"
        for q in range(L * 2):
            d = at(0.04 - 0.088 * q, a + 0.03 * q)
            w.ring(d * 503, W.unit(np.cross(np.cross(UP, d), d)), 19 if q % 4 else 25, 38, 14, 6, JADE if q % 4 else GOLD)


def crowd(w):
    r = np.random.default_rng(12)
    ax = W.unit(np.array([1.0, 0.10, 0.16]))
    s = W.unit(np.cross(ax, UP))
    n = 0
    for i in range(42):
        x = -960 + 1920 * ((i * 0.6180) % 1.0)
        z = 95 * (1 if i % 2 else -1)
        top = UP * 620 + ax * x + s * z - UP * (0.00012 * x * x + 104)
        if i % 3 == 0:
            x *= 0.80
            top = SECOND + AX2 * x - UP * (0.00012 * x * x + 84)
        if np.linalg.norm(top) < 590 or np.linalg.norm(top) > 1070:
            continue
        long = (620, 300, 820, 440, 700, 180)[i % 6] * r.uniform(0.85, 1.1)
        k = (1.25, 0.72, 1.05, 1.1, 1.0, 0.5)[i % 6]
        a, b = ((GOLD, RUBY), (JADE, GOLD), (RUBY, GOLD))[i % 3]
        n += lily(w, top, long, k, a, b, i * 1.3, n=10 if k > 0.6 else 7)
    for i, (la, lo) in enumerate(((-0.35, 0.42), (-0.55, 2.7), (0.02, 3.6), (-0.2, 5.6), (-0.15, 2.3))):     # ammonites
        c = at(la, lo) * 850
        f = W.unit(np.cross(UP, c) + UP * 0.2)
        nn = W.unit(-c + UP * 200)
        f = W.unit(f - nn * (f @ nn))
        v = np.cross(nn, f)
        w.part = "ammonite"
        pts = [c + (f * math.cos(g) + v * math.sin(g)) * 20 * math.exp(0.155 * g) for g in np.linspace(0, 13.6, 52)]
        w.rod(pts, 30, 40, 27, (JADE, GOLD, RUBY)[i % 3], normal=nn, taper=lambda t: 0.35 + 1.0 * t)
        e = pts[-1]
        d = W.unit(pts[-1] - pts[-2])
        for q in range(6):
            w.rod([e + d * 14, e + d * 52 + v * 11 * (q - 2.5), e + d * 98 + v * 17 * (q - 2.5) - FLOW * 8], 8, 8, 34, W.BLUE, normal=nn)
    w.part = "fish"
    for i in range(44):
        t = i / 44
        a = 0.2 + 5.6 * t
        c = on_(a, -260 + 120 * math.sin(2.2 * a) + 26 * math.sin(5.0 * i), 880 + 40 * math.sin(3.0 * i))
        if W.unit(c) @ Z > 0.76:
            continue
        f = np.cross(UP, on_(a, 0, 1))
        o = on_(a, 0, 1)
        w.plate(c, o, f, (23, 13, 60), W.BLUE if i % 4 else JADE)
        w.plate(c - f * 44, o, UP, (18, 6, 38), JADE)


def bottom(w):
    """Black mud, and one that has already let go."""
    w.part = "mud"
    for la in np.arange(-1.5, -0.70, 0.088):
        n = max(5, int(math.tau * 1070 * math.cos(la) / 98))
        for k in range(n):
            d = at(la, math.tau * (k + 0.37 * int(la * 11.36)) / n)
            w.plate(d * (1066 + 10 * math.sin(7 * d[0] + 5 * d[2])), W.unit(d + UP * 0.12 * math.sin(9 * d[0])), np.cross(UP, d), (92, 18, 92), W.BLUE)
    w.part = "stalk"
    pts = [np.array([-420 + 58.0 * q, -905 + 0.00030 * (58.0 * q - 420) ** 2, 330 + 80 * math.sin(0.5 * q)]) for q in range(12)]
    for q in range(11):
        d = W.unit(pts[q + 1] - pts[q])
        for h in (0.25, 0.75):
            w.ring(pts[q] + (pts[q + 1] - pts[q]) * h, d, 16, 22, 11, 6, GOLD if q % 3 else RUBY)
    c, d = pts[-1], W.unit(pts[-1] - pts[-2])
    s = W.unit(np.cross(UP, d))
    for i in range(9):
        g = -1.4 + 2.8 * i / 8
        o = d * math.cos(g) + s * math.sin(g)
        w.part = "arm"
        w.rod([c + o * 20, c + o * 100 + UP * 14, c + o * 190 + UP * 4], 16, 10, 46, GOLD, normal=UP, taper=lambda t: 1.2 - 0.7 * t)


def build(w):
    log(w)
    crowd(w)
    bottom(w)
    w.part = "water"
    courses(w, lambda d, i, k: W.BLUE, base=1154, tall=110, wide=150)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bark", "mussel", "first", "firststalk", "stalk", "cup", "arm", "feather", "ammonite", "fish")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Kelp", "cytoplasm": ("Snowflake", "layers"), "sky": "River"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Archimedes", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Charnia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.72},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Orthocone", "element": "Mass", "count": 3},
    {"species": "Ichthyosaur", "element": "Time", "count": 4},
    {"species": "Copepod", "element": "Charge", "count": 3},
    {"species": "HorseshoeCrab", "element": "Space", "count": 2},
]
HIVES = []
