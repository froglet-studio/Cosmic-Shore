"""A cave, on the evening when somebody first played a tune."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, turned, line

KEY = "dothatagain"
SEED = 4079
NAME = "Do That Again"
DESCRIPTION = "It was a bone. It was off a vulture, and it was hollow, and he had been bored, because it was raining and it was the Ice Age. So he made a hole in it. Then he made four more. Then he blew down the end, to get the bits out. Everybody stopped. The dog stopped. A woman who had been telling the same story about an elk since the spring stopped. Nobody had ever heard anything like it, because there had never been anything like it. There had only been birds, and they never take requests. It went up and round the roof and came back down on the other side, and it was still nice. The core is the baby. She has been screaming since Thursday. She has just stopped, with her mouth still open, and forty people are looking at the man with the bone, and they are all thinking the same three words."
ORIGIN = {
    "maker": "a wet evening, a hollow bone and a bored man",
    "today": "if you blow down it then everything stops",
    "needs": "a painted cave at night with everybody round a fire, one long bone flute with five holes, five ribbons of sound coming out of it and winding right round the cave with notes on them, animals painted on the walls that have all turned their heads to listen, a mammoth looking in at a hole, hanging stone, a dog with one ear up, and a baby who has stopped crying",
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


GROUND = -480.0


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def baby(w):
    """She has just stopped, with her mouth still open."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e, 0.05, [(15, W.BLUE, 30), (44, JADE, 26), (74, GOLD, 25)])
    w.part = "mouth"
    p, n = spot(FACE, 0.0, -0.31, 492)
    w.ring(p, n, 52, 30, 26, 14, RUBY)
    w.part = "tear"
    for e in (-1, 1):
        for q in range(3):
            p, n = spot(FACE, (0.40 + 0.02 * q) * e, -0.18 - 0.11 * q, 500)
            w.plate(p, n, UP, (24 - 3 * q, 20, 34 - 4 * q), JADE)
    w.part = "curl"
    for k in range(9):                                               # one curl
        g = 0.75 * k
        c = UP * (548 + 5 * k) + FACE * (130 + (56 - 5.0 * k) * math.cos(g)) + UP * (56 - 5.0 * k) * math.sin(g)
        w.plate(c, np.cross(s, FACE * -math.sin(g) + UP * math.cos(g)), s, (30, 17, 34), GOLD)
    w.part = "hood"
    for j, (big, tm) in enumerate(((1.05, RUBY), (1.24, RUBY), (1.43, GOLD))):
        n_ = int(math.tau * 500 * math.sin(big) / 80)
        for k in range(n_):
            g = math.tau * (k + 0.5 * (j % 2)) / n_
            e = s * math.cos(g) + UP * math.sin(g)
            d = FACE * math.cos(big) + e * math.sin(big)
            w.plate(d * (506 + (15 if j == 0 else 0)), d, W.unit(e * math.cos(big) - FACE * math.sin(big)), (72, 36 if j == 0 else 24, 86), tm)


FLUTE = (np.array([-560.0, -150.0, 640.0]), np.array([-800.0, 40.0, 250.0]))


def tune(w):
    a, b = FLUTE
    d = W.unit(b - a)
    n = W.unit(-(a + b))
    w.part = "bone"
    L = np.linalg.norm(b - a)
    for q in range(9):
        t = (q + 0.5) / 9
        w.ring(a + (b - a) * t, d, 34 + 15 * abs(2 * t - 1) ** 3, L / 9 * 0.93, 15, 10, GOLD)
    w.part = "hole"
    s = np.cross(d, n)
    for q in range(5):
        w.ring(a + (b - a) * (0.30 + 0.12 * q) + n * 52, n, 13, 12, 16, 7, RUBY)
    w.part = "sound"                                                 # it went up and round the roof and came back down on the other side
    for k in range(5):
        pts = []
        for t in np.linspace(0, 1, 74):
            g = 2.80 + 8.2 * t
            la = 0.05 + 0.62 * math.sin(1.35 * math.pi * t) + 0.028 * math.sin(26 * t)
            open_ = min(1.0, 5 * t)
            q = at(la + (k - 2) * 0.052 * open_, g) * (850 + 70 * math.sin(5 * t))
            pts.append(b + (q - b) * min(1.0, 9 * t) if t < 0.112 else q)
        run = []
        for q in pts + [None]:
            if q is not None and W.unit(q) @ Z < 0.70:
                run.append(q)
                continue
            if len(run) > 3:
                w.rod(run, 14, 8, 58, (JADE, JADE, GOLD, JADE, JADE)[k], normal=lambda q: W.unit(q))
            run = []
    w.part = "note"
    for i in range(24):
        t = 0.14 + 0.035 * i
        g = 2.80 + 8.2 * t
        la = 0.05 + 0.62 * math.sin(1.35 * math.pi * t) + ((i * 2) % 5 - 2) * 0.052
        q = at(la, g) * (812 + 70 * math.sin(5 * t))
        o = W.unit(q)
        if o @ Z > 0.68:
            continue
        e = W.unit(np.cross(UP, o))
        w.ring(q, o, 15, 21, 18, 8, RUBY)
        w.rod([q + e * 24 + UP * 6, q + e * 24 + UP * 104], 11, 13, 46, RUBY, normal=o)
        if i % 2:
            w.rod([q + e * 26 + UP * 100, q + e * 58 + UP * 66], 19, 13, 34, RUBY, normal=o)


def people(w):
    r = np.random.default_rng(6)
    a, b = FLUTE
    d = W.unit(b - a)
    foot = np.array([a[0], GROUND, a[2]]) - d * np.array([1, 0, 1]) * 70
    person(w, foot, UP, W.unit(d * np.array([1, 0, 1])), RUBY, k=2.9, arms=((0.8, 1.0), (0.9, 0.9)))
    for i in range(34):                                              # and they are all thinking the same three words
        g = 0.55 + 0.185 * i
        m = 720 + 105 * (i % 3)
        q = on_(g, GROUND, m)
        if np.linalg.norm(q - foot) < 190 or np.linalg.norm(q) > 1110:
            continue
        look = W.unit((foot - q) * np.array([1, 0, 1]))
        person(w, q, UP, look, (JADE, GOLD, W.BLUE)[i % 3], k=1.7 if i % 4 else 1.15, arms=((0.7, -0.5), (0.8, -0.4)))
    c = np.array([420.0, GROUND, 690.0])
    w.part = "dog"
    f = W.unit((foot - c) * np.array([1, 0, 1]))
    s = np.cross(UP, f)
    limb(w, [c - f * 40 + UP * 24, c + UP * 58, c + f * 26 + UP * 104], 30, GOLD, 26)
    ball(w, c + f * 42 + UP * 140, 27, UP, GOLD, 19, 9)
    w.rod([c + f * 66 + UP * 134, c + f * 98 + UP * 126], 26, 22, 32, JADE, normal=UP)
    w.rod([c + f * 34 + UP * 164 + s * 16, c + f * 30 + UP * 204 + s * 22], 20, 9, 36, RUBY, normal=f)
    w.rod([c + f * 34 + UP * 160 - s * 22, c + f * 34 + UP * 128 - s * 40], 20, 9, 36, RUBY, normal=f)
    for i, g in enumerate((0.9, 3.9, 5.2)):
        w.part = "log"
        c = on_(g, GROUND + 14, 640)
        for q in range(3):
            h = X * math.cos(q * 1.05) + Z * math.sin(q * 1.05)
            w.rod([c - h * 62 + UP * 5 * q, c + h * 62 + UP * 5 * q], 22, 22, 58, W.BLUE, normal=UP)
        w.part = "fire"
        for q in range(6):
            h = X * math.cos(q * 1.05) + Z * math.sin(q * 1.05)
            pts = [c + UP * 28 + h * 28, c + UP * 86 + h * (30 if q % 2 else 12), c + UP * (150 + 34 * (q % 3))]
            w.rod(pts, 34, 13, 40, GOLD if q % 2 else RUBY, normal=h, taper=lambda t: 1.15 - 0.95 * t)


def paint(w, la, a, k, tm, horn):
    """They have all turned their heads to listen."""
    d = at(la, a)
    if d @ Z > 0.70:
        return
    p, n = d * 1078, -d
    s = W.unit(np.cross(UP, d))
    v = W.unit(np.cross(d, s))
    f = lambda x, y: p + (s * x + v * y) * k
    w.part = "beast"
    w.rod([f(-100, 6), f(-50, 14), f(10, 14), f(66, 34)], 76 * k, 16, 46 * k, tm, normal=n, taper=lambda t: 0.75 + 0.45 * math.sin(math.pi * t))
    for x, y in ((-88, -112), (-58, -96), (38, -108), (68, -92)):
        w.rod([f(x * 0.92, -26), f(x, y)], 19 * k, 14, 40 * k, tm, normal=n)
    w.rod([f(-112, 14), f(-140, -34)], 11 * k, 12, 30 * k, tm, normal=n)
    w.part = "listening"
    h = f(92, 84) + n * 16
    w.ring(h, n, 18 * k, 32 * k, 20, 9, tm)
    for e in (-1, 1):
        w.plate(h + (s * 15 * e + v * 6) * k + n * 16, n, v, (10 * k, 10, 13 * k), GOLD if tm != GOLD else RUBY)
        w.rod([h + (s * 30 * e + v * 10) * k, h + (s * 52 * e + v * 28) * k], 19 * k, 11, 26 * k, tm, normal=n)
        q = [(18, 30), (44, 74), (30, 124)] if horn == 0 else [(16, 32), (30, 90), (62, 132), (50, 170)] if horn == 1 else [(22, 30), (58, 40), (70, 74)]
        w.part = "horn"
        w.rod([h + (s * x * e + v * y) * k for x, y in q], 15 * k, 13, 34 * k, GOLD if tm != GOLD else JADE, normal=n, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "listening"


def wall(w):
    i = 0
    for la, m, k in ((0.12, 9, 1.35), (0.50, 7, 1.15), (0.84, 5, 1.0)):
        for q in range(m):
            paint(w, la, math.tau * (q + 0.5 * (i % 2)) / m + 0.3, k, (RUBY, GOLD, RUBY, JADE)[(q + i) % 4], (q + i) % 3)
        i += 1
    r = np.random.default_rng(2)
    w.part = "drip"
    for i in range(44):
        d = at(r.uniform(0.78, 1.45), r.uniform(0, math.tau))
        if d @ Z > 0.66:
            continue
        c = d * 1110
        L = r.uniform(70, 230)
        w.rod([c, c - UP * L], 36, 36, 46, W.BLUE, normal=Z, taper=lambda t: 1.1 - 0.85 * t)
    w.part = "ground"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 86.0 + (iz % 2) * 43, GROUND - 16 + 7 * math.sin(ix * 1.7 + iz), iz * 86.0])
            if np.linalg.norm(q) < 1105 and math.hypot(q[0], q[2]) > 250:
                w.plate(q, W.unit(UP + X * 0.07 * math.sin(3 * ix) + Z * 0.07 * math.cos(2 * iz)), X, (79, 20, 79), W.BLUE)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1146, tall=88, wide=126, bump=lambda d: 26 * math.sin(4 * d[0] + 5 * d[1]) * math.cos(4 * d[2]))


def build(w):
    baby(w)
    tune(w)
    people(w)
    wall(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "tear", "curl", "hood", "hole", "bone", "note", "sound", "dog", "fire", "log", "listening", "horn", "beast", "drip", "stone")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Herds", "cytoplasm": ("Plucked", "streams"), "sky": "Recitals"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Fox", "element": "Space", "count": 4},
]
HIVES = []
