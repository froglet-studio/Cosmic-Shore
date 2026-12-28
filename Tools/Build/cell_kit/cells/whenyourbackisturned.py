"""A mushroom farm in some old stone quarries, underneath a big city."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "whenyourbackisturned"
SEED = 5043
NAME = "They Only Do It When You Are Not Looking"
DESCRIPTION = "They dug the stone out to build the city with, and it left a lot of holes, and nobody could think what to do with them. Then in the time of the last king but two, a gardener came down here with a barrow of old straw and left it, because it was raining. He came back on the Friday. Well. There are eleven miles of them now. It is dark, it is a little bit damp, and it is always the same day. The people who pick them have a lamp each and a small sharp knife, and they talk quietly. What nobody has done, in two hundred years, is see one grow. You can sit and look at it all night. You can get the special chair. It will be just as big as it was. Then you sneeze. The core is the biggest one in the place. She was as small as a button at dinner time. Everybody has got their back to her now, on purpose, and they are counting to a hundred. She has got her eyes shut. She is trying not to laugh."
ORIGIN = {
    "maker": "a gardener who left a barrow of straw behind",
    "today": "if you turn round then it has already happened",
    "needs": "low stone tunnels with thick square pillars and arches cut by hand, long beds in shelves one over another and all of them covered in round white caps in rows and in heaps, great clusters on the pillars like steps, people with lamps on their heads and baskets, all of them with their backs turned and their hands over their eyes, a special chair, a barrow of straw, and in the middle one enormous mushroom with a spotted cap down over her ears and her eyes shut, trying not to laugh",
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


def biggest(w):
    """She was as small as a button at dinner time."""
    w.part = "stalk"
    def skin_(x, y, d):
        if d[1] > 0.30:
            return None
        if d @ FACE > 0:
            if any(math.hypot(x - 0.36 * e, y - 0.05) < 0.13 for e in (-1, 1)):
                return None
        k = math.atan2(d[2], d[0]) * 11 / math.pi
        return GOLD if d[1] < -0.70 or (abs(k - round(k)) < 0.12 and d @ FACE < 0.3) else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "cap"
    dots = [(0.35, 1.25), (0.42, 1.95), (0.80, 1.60), (0.30, 2.75), (0.62, 2.35), (0.62, 0.62), (0.28, 0.35), (0.35, 3.6), (0.7, 3.2), (0.4, 4.5), (0.75, 4.6), (0.3, 5.4), (0.7, 5.6)]
    for q in range(13):
        la = 0.06 + 1.44 * (q + 0.5) / 13
        lift = 640 - 60 * math.sin(la)
        R = lift * math.cos(la) * 1.02
        n = max(6, int(math.tau * R / 74))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            d = at(la, a)
            hit = any(math.acos(max(-1, min(1, d @ at(l, b)))) < 0.155 for l, b in dots)
            c = np.array([d[0] * lift * 1.02, 128 + d[1] * 500, d[2] * lift * 1.02])
            w.plate(c + d * (14 if hit else 0), d, np.cross(UP, d), (68, 22, math.tau * R / n * 0.86), GOLD if hit else RUBY)
    w.part = "gill"
    for k in range(64):
        a = math.tau * k / 64
        w.plate(on_(a, 138, 578), on_(a + math.pi / 2, 0, 1), on_(a, 0, 1), (54, 11, 104), JADE if k % 2 else W.BLUE)
    w.part = "eye"
    for e in (-1, 1):
        A = [spot(FACE, (0.20 + 0.32 * t) * e, 0.02 + 0.10 * math.sin(math.pi * t), 516)[0] for t in np.linspace(0, 1, 8)]
        w.rod(A, 30, 26, 32, RUBY, normal=FACE)
        for q in range(4):
            p, n = spot(FACE, (0.24 + 0.08 * q) * e, 0.02 - 0.02 * (q in (1, 2)) - 0.05, 516)
            w.plate(p, n, UP + X * 0.3 * e * (q - 1.5), (13, 16, 34), RUBY)
        p, n = spot(FACE, 0.58 * e, -0.22, 506)
        for R in (50, 26):
            w.ring(p, n, R, 26, 17, max(6, int(math.tau * R / 28)), RUBY)
    w.part = "mouth"                                                 # trying not to
    A = [spot(FACE, x, -0.30 + 0.55 * x * x + 0.018 * math.sin(26 * x), 514)[0] for x in np.linspace(-0.34, 0.34, 13)]
    w.rod(A, 28, 26, 32, RUBY, normal=FACE)
    for e in (-1, 1):
        ball(w, spot(FACE, 0.40 * e, -0.20, 498)[0], 44, UP, W.BLUE, 24, 12)


def cap(w, c, u, R, t):
    """One of eleven million."""
    s = W.unit(np.cross(u, Z) + 1e-3 * X)
    w.plate(c + u * R * 0.35, s, u, (R * 0.6, R * 0.6, R * 0.95), W.BLUE)
    n = 6
    w.ring(c + u * R * 0.95, u, R * 0.62, R * 0.72, R * 0.62, n, t)
    w.plate(c + u * R * 1.42, u, s, (R * 0.86, R * 0.40, R * 0.86), t)


def farm(w):
    A = [math.pi / 2 + 0.74 + (math.tau - 1.48) * k / 12 for k in range(13)]
    w.part = "pillar"
    for k, a in enumerate(A):
        if k % 2:
            continue
        o, v = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for q in range(13):
            y = -560 + 86 * q
            for e in (-1, 1):
                w.plate(on_(a, y, 940) + v * (42 if (q % 2) else 34) * e + o * 7 * math.sin(3 * q + k), -o, v, (78, 60, 72) if q % 2 else (78, 60, 60), RUBY if q in (0, 11) else JADE if (q * 5 + k + e) % 17 == 0 else W.BLUE)
        w.part = "steps"
        for q in range(6):
            c = on_(a, -330 + 130 * q, 890) + v * 40 * math.sin(2.2 * q + k)
            w.plate(c, W.unit(UP - o * 0.2), v, (62, 18, 96), GOLD)
            w.plate(c - o * 34 + UP * 3, W.unit(UP - o * 0.3), v, (30, 14, 66), RUBY)
        w.part = "pillar"
    w.part = "arch"
    for k in range(12):
        a0, a1 = A[k], A[k + 1]
        if k % 2:
            continue
        a2 = A[k + 2]
        for lift, r, t in ((0, 940, GOLD if k % 4 else JADE), (62, 930, W.BLUE)):
            for q in range(15):
                g = math.pi * (q + 0.5) / 15
                m, h = (a0 + a2) / 2, (a2 - a0) / 2
                a = m - h * math.cos(g)
                y = 470 + (190 + lift) * math.sin(g)
                R = min(r, math.sqrt(max(1, 1090 ** 2 - y * y)))
                f = W.unit(on_(a + math.pi / 2, 0, 1) * math.sin(g) * h * 940 + UP * 190 * math.cos(g))
                w.plate(on_(a, y, R), W.unit(np.cross(f, on_(a, 0, 1))), f, (90, 44, 56), t)
    w.part = "shelf"
    i = 0
    for k in range(12):
        a = (A[k] + A[k + 1]) / 2
        for y in (-500, -290, -80, 130, 340):
            o, v = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            c = on_(a, y, 900)
            w.part = "shelf"
            for q in range(4):
                w.plate(c + v * (q - 1.5) * 92, UP, v, (170, 17, 86), RUBY if (k + q) % 4 == 0 else W.BLUE)
            w.part = "mushroom"
            for q in range(7):                                       # small ones in front
                x = ((q - 1.5) * 92 if q < 4 else (q - 5) * 118) + 14 * math.sin(3 * q + i)
                z = -44 if q < 4 else 44
                R = (27 if q < 4 else 46) + 13 * math.sin(2.3 * q + 1.1 * i)
                cap(w, c + v * x + o * z + UP * 10, W.unit(UP + 0.2 * v * math.sin(q + i)), R, (W.BLUE, GOLD, JADE, RUBY, GOLD, W.BLUE, JADE)[(i + q * (1 if q > 3 else 0)) % 7])
            i += 1


def pickers(w):
    w.part = "picker"                                                # on purpose
    for i, (x, z, k) in enumerate(((-560, 500, 2.3), (-200, 690, 2.0), (250, 680, 2.2), (590, 470, 2.4), (-690, 120, 2.3), (700, 60, 2.1))):
        c = np.array([float(x), -650.0 + 30 * (abs(x) > 500), float(z)])
        g = W.unit(np.array([c[0], 0, c[2]]))
        person(w, c, UP, g, (RUBY, JADE, GOLD)[i % 3], legs=(JADE, GOLD, RUBY)[i % 3], k=k, arms=((0.5, 0.8), (0.5, 0.8)))
        h = c + UP * 104 * k
        w.ring(h, W.unit(UP + g * 0.2), 24 * k * 0.6, 19, 13, 8, GOLD)
        b = c + np.cross(UP, g) * 100 + UP * 20
        for q in range(2):
            w.ring(b + UP * 28 * q, UP, 40 + 8 * q, 26, 12, 11, GOLD if q else RUBY)
        for q in range(4):
            cap(w, b + UP * 26 + on_(1.6 * q, 0, 20), UP, 17, W.BLUE)
    w.part = "chair"                                                 # the special one
    c = np.array([-420.0, -600.0, -560.0])
    for q in range(3):
        w.plate(c + UP * 100 + X * (q - 1) * 52, UP, Z, (48, 18, 130), GOLD)
        w.plate(c + UP * 190 + X * (q - 1) * 52 - Z * 66, Z, UP, (44, 16, 150), GOLD)
    for e in (-1, 1):
        for f in (-1, 1):
            w.rod([c + UP * 86 + X * 64 * e + Z * 54 * f, c - UP * 60 + X * 70 * e + Z * 60 * f], 18, 18, 46, RUBY, normal=X)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)


def build(w):
    biggest(w)
    pickers(w)
    farm(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stalk", "cap", "gill", "eye", "mouth", "pillar", "steps", "arch", "shelf", "mushroom", "picker", "chair", "floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Masonry", "cytoplasm": ("Digdeep", "layers"), "sky": "Forthebirds"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Isopod", "element": "Mass", "count": 2},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
