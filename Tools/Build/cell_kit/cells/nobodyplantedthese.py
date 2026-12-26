"""A dry cave where the walls have come out in flowers."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "nobodyplantedthese"
SEED = 4111
NAME = "Nobody Planted These"
DESCRIPTION = "There is no soil. There is no light and there is no rain, and it has not been spring in here at all. They come out of the wall like toothpaste. They push from the bottom, and one side goes faster than the other side, so they curl, and split, and curl again, and there is a lily. Nobody told it about lilies. It takes a hundred years to do a petal, and if you touch one it goes brown and that is the end of it, and there is a handprint on the third one along, from 1841, and it says sorry underneath. The core is a bee. It came in on somebody's hat. It has been to every flower in the place, and it has been very polite, and it has got nothing at all. It thinks that it must be doing it wrong."
ORIGIN = {
    "maker": "a dry wall with too much in it",
    "today": "if one side goes faster than the other then you will be a flower",
    "needs": "a dry cave with stone flowers bursting out of the walls everywhere, lilies and roses and curled ferns and ropes of white stone, each made of ribbed petals that bend right back on themselves, tiny ones filling the gaps, a floor of fallen petals and needles, one little lamp and a sign, one handprint, and a huge puzzled bee hanging in the middle with its feet out",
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


def bloom(w, d, big, petals, tm, heart, curl, turn=0.0, rows=1, wide=1.0):
    """They push from the bottom, and one side goes faster than the other side."""
    if d @ Z > 0.72:
        return
    p, n = d * 1105, -d
    s = W.unit(np.cross(UP, d))
    v = np.cross(d, s)
    for j in range(rows):
        k_ = petals - 2 * j
        for k in range(k_):
            g = turn + math.tau * (k + 0.5 * j) / k_
            e = s * math.cos(g) + v * math.sin(g)
            c = curl * (0.86 + 0.3 * math.sin(2.7 * k + 5 * turn))
            pts, q, t_ = [], p + e * 10 * (rows - j) + n * 8 * j, 0.25 + 0.5 * j / rows
            for i in range(9):                                       # up out of the wall, over, and right back round
                h = 1.38 * (1 - 0.32 * (rows - 1 - j)) - c * (i / 8) ** 1.25
                q = q + (e * math.cos(h) + n * math.sin(h)) * big * (0.185 - 0.05 * j)
                pts.append(q)
            w.part = "petal"
            w.rod(pts, big * 0.34 * wide, 13, big * 0.19, tm, normal=np.cross(e, np.cross(n, e)) + e * 0.4, taper=lambda t: 0.62 + 0.62 * math.sin(math.pi * (0.15 + 0.78 * t)))
    w.part = "heart"
    for k in range(5):
        g = math.tau * k / 5 + turn
        e = s * math.cos(g) + v * math.sin(g)
        w.rod([p + n * 12 + e * 7, p + n * big * 0.42 + e * big * 0.12, p + n * big * 0.66 + e * big * 0.27], 12, 12, big * 0.24, heart, normal=e)


def rope(w, la, a, big, tm, seed):
    """And curl again."""
    d = at(la, a)
    if d @ Z > 0.72:
        return
    p, n = d * 1100, -d
    s = W.unit(np.cross(UP, d))
    v = np.cross(d, s)
    w.part = "horn"
    for e in range(3):
        pts = []
        for i in range(17):
            g = seed + 2.1 * e + 0.42 * i
            R = big * (0.95 - 0.052 * i)
            c = p + (s * math.cos(seed + 2.1 * e) + v * math.sin(seed + 2.1 * e)) * big * 0.5
            pts.append(c + (s * math.cos(g) + v * math.sin(g)) * R * 0.62 + n * (8 + 8.5 * i))
        w.rod(pts, 21, 19, 34, tm, normal=n, taper=lambda t: 1.35 - 0.9 * t)


def garden(w):
    r = np.random.default_rng(17)
    spots = []
    for i in range(700):
        d = W.unit(r.normal(0, 1, 3))
        if d[1] < -0.50 or d @ Z > 0.74:
            continue
        gap = 0.40 if len(spots) < 24 else 0.215
        if all(d @ q[0] < math.cos((gap + q[1]) / 2) for q in spots):
            spots.append((d, gap))
    for i, (d, gap) in enumerate(spots):
        t = (JADE, RUBY, GOLD, W.BLUE)[i % 4]
        h = (GOLD, JADE, RUBY, GOLD)[i % 4]
        if gap > 0.3:
            if i % 4 == 3:
                rope(w, math.asin(d[1]), math.atan2(d[2], d[0]), 128, (JADE, RUBY)[i // 4 % 2], i)
            else:
                bloom(w, d, 236, (6, 8, 7)[i % 3], t, h, (3.3, 4.1, 2.7)[i % 3], 0.7 * i, rows=2 if i % 3 == 1 else 1, wide=(1.25, 0.82, 1.0)[i % 3])
        else:
            bloom(w, d, 104, 5 + i % 2, t, h, 3.0 + 0.5 * (i % 3), 0.9 * i)


def below(w):
    r = np.random.default_rng(4)
    w.part = "fallen"
    for i in range(210):
        a, m = r.uniform(0, math.tau), 1000 * math.sqrt(r.uniform(0.12, 1))
        q = np.array([m * math.cos(a), -500 + r.uniform(0, 26), m * math.sin(a)])
        if np.linalg.norm(q) > 560:
            w.plate(q, W.unit(UP + r.normal(0, 0.35, 3)), r.normal(0, 1, 3), (22, 10, r.uniform(48, 88)), (JADE, W.BLUE, RUBY, W.BLUE, GOLD)[i % 5])
    w.part = "sand"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 88.0 + (iz % 2) * 44, -536 + 12 * math.sin(0.9 * ix) * math.cos(0.8 * iz), iz * 88.0])
            if np.linalg.norm(q) < 1110:
                w.plate(q, UP, X, (82, 18, 82), W.BLUE)
    c = np.array([-420.0, -500.0, 700.0])
    w.part = "sign"
    w.rod([c, c + UP * 150], 15, 15, 48, GOLD, normal=Z)
    for q in (-1, 0, 1):
        w.plate(c + UP * (178 + 34 * q), Z, X, (31, 13, 150), GOLD if q else RUBY)
    person(w, np.array([430.0, -510.0, 690.0]), UP, W.unit(np.array([-0.5, 0, -0.8])), JADE, k=2.0, arms=((0.8, 0.8), (0.9, -0.3)))
    w.part = "lamp"
    q = np.array([360.0, -350.0, 660.0])
    for j in (-1, 0, 1):
        w.ring(q + UP * 22 * j, UP, 17 if j else 23, 20, 13, 8, GOLD)
    w.part = "handprint"                                             # and it says sorry underneath
    d = at(-0.36, 2.28)
    s = W.unit(np.cross(UP, d))
    v = np.cross(d, s)
    p = d * 1096
    w.plate(p, -d, v, (70, 14, 66), GOLD)
    for k in range(5):
        g = 0.35 + 0.60 * k
        e = s * math.cos(g) + v * math.sin(g)
        w.rod([p + e * 44, p + e * 104], 19, 14, 30, GOLD, normal=d)


def bee(w):
    """It thinks that it must be doing it wrong."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.12, [(17, W.BLUE, 32), (50, JADE, 28), (82, GOLD, 26)])
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.17, -0.27), (-0.06, -0.22), (0.06, -0.26), (0.17, -0.21)], 25, 20, RUBY, lift=490)
    w.part = "stripe"
    for j, big in enumerate((1.02, 1.24, 1.46, 1.68, 1.90, 2.12)):
        n = int(math.tau * 494 * math.sin(big) / 82)
        for k in range(n):
            g = math.tau * (k + 0.5 * (j % 2)) / n
            e = s * math.cos(g) + UP * math.sin(g)
            d = FACE * math.cos(big) + e * math.sin(big)
            w.plate(d * 496, d, W.unit(e * math.cos(big) - FACE * math.sin(big)), (76, 22, 92), GOLD if j % 2 == 0 else RUBY)
    w.part = "antenna"
    for e in (-1, 1):
        d = W.unit(UP * 0.86 + s * 0.30 * e + FACE * 0.42)
        pts = [d * 490, d * 560 + s * 20 * e, d * 610 + s * 66 * e + FACE * 40, d * 610 + s * 116 * e + FACE * 86]
        w.rod(pts, 20, 20, 40, RUBY, normal=FACE)
        ball(w, pts[-1] + s * 18 * e, 20, UP, GOLD, 19, 7)
    w.part = "wing"
    for e in (-1, 1):
        for q, (up, long) in enumerate(((0.62, 300), (0.18, 220))):
            d = W.unit(s * e + UP * up - FACE * 0.35)
            v = W.unit(np.cross(d, FACE))
            for k in range(-1, 2):
                pts = [d * 505 + v * 16 * k, d * (505 + long * 0.5) + v * 66 * k, d * (505 + long) + v * 40 * k]
                w.rod(pts, 60, 9, 52, JADE if k else W.BLUE, normal=np.cross(d, v), taper=lambda t: 0.7 + 0.5 * math.sin(math.pi * min(1, 0.15 + 0.8 * t)))
    w.part = "foot"
    for e in (-1, 1):
        for q in range(3):
            d = W.unit(-UP * 0.9 + s * 0.45 * e + FACE * (0.5 - 0.4 * q))
            limb(w, [d * 480, d * 560 + s * 34 * e, d * 600 + s * 22 * e - UP * 46], 12, RUBY, 28)


def build(w):
    bee(w)
    below(w)
    garden(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1150, tall=90, wide=124)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "stripe", "antenna", "wing", "foot", "petal", "heart", "horn", "fallen", "sign", "lamp", "handprint", "sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Scales", "cytoplasm": ("Petal", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Lacewing", "element": "Mass", "count": 4},
    {"species": "Butterfly", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
]
HIVES = []
