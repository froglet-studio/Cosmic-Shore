"""A beach that boils, and who has buried their tea in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "anotherelevenhours"
SEED = 4343
NAME = "It Wants Another Eleven Hours"
DESCRIPTION = "It is a black beach beside a lake, and if you put your hand on it you will take it off again. People have been cooking on it for ever. You make the dough. You put it in a pot, and you put the lid on, and you tie a cloth over the lid, and then you dig a hole and you bury it, and put a stone on the top so that you know which one is yours. Then you go home for twenty four hours. The hot water comes up underneath and does all the rest. It comes out very dark and rather sweet. Everybody's grandmother does it a little bit differently, and everybody's grandmother is right. The core is a loaf. It is the big one, for the wedding. It has been in for thirteen hours, and it wants another eleven, and somebody has already been and had a look at it, and will not say who."
ORIGIN = {
    "maker": "a hot spring, some rye and everybody's grandmother",
    "today": "if you keep on looking at it then it will not rise",
    "needs": "a hollow in dark steaming sand with a great round loaf in the middle with slashes in its crust and one slice already gone, iron pots with lids and knotted cloths sunk in holes all round the walls each with a flat stone on top, curls of steam standing up from every one, spades, a net of eggs hanging in a boiling pool, three grandmothers with different ideas, and a dish of butter as big as a boat",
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


def loaf(w):
    """Somebody has already been and had a look at it."""
    s = np.cross(UP, FACE)
    w.part = "crust"
    x, y = s, UP
    rows = 24
    for i in range(rows):
        th = math.pi * (i + 0.5) / rows
        n = max(3, int(math.tau * math.sin(th) * 495 / 68))
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            d = FACE * math.cos(th) + o * math.sin(th)
            cut = min(abs(math.sin(th) * math.sin(g + 0.5) - c) for c in (-0.52, 0.0, 0.52))
            if th < 1.35 and cut < 0.075 and abs(math.sin(th) * math.cos(g + 0.5)) < 0.8:
                continue
            w.plate(d * (496 + 10 * math.sin(6 * th)), d, W.unit(np.cross(d, o) if i else s), (60, 16, 62), RUBY if (i // 2) % 3 == 0 and th > 0.9 else GOLD)
    w.part = "slash"
    e1 = s * math.cos(-0.5) + UP * math.sin(-0.5)
    e2 = -s * math.sin(-0.5) + UP * math.cos(-0.5)
    for c in (-0.52, 0.0, 0.52):
        L = 0.78 * math.sqrt(1 - c * c)
        pts = []
        for q in np.linspace(-L, L, 13):
            d = e1 * q + e2 * c
            pts.append(d * 486 + FACE * 486 * math.sqrt(max(0, 1 - q * q - c * c)))
        w.rod(pts, 38, 14, 62, JADE, normal=lambda q: W.unit(q), taper=lambda t: 0.35 + 0.75 * math.sin(math.pi * t))
    w.part = "seed"
    for i in range(110):
        d = W.unit(FACE * 0.55 + np.array([math.cos(2.39996 * i), math.sin(2.39996 * i), 0]) * 1.1 * math.sqrt((i + 0.5) / 110))
        w.plate(d * 522, d, W.unit(np.cross(d, at(0.3, 1.7 * i))), (11, 8, 24), RUBY if i % 3 else W.BLUE)


def steam(w, c, L, t, k):
    w.part = "steam"
    b, _ = W.tangent_pair(UP)
    for q in range(2):
        g = k + math.pi * q
        o = X * math.cos(g) + Z * math.sin(g)
        pts = [c + UP * L * u + o * (24 + (13 + 26 * u) * math.sin(2.2 * math.tau * u * 0.6 + 1.0)) for u in np.linspace(0, 1, 9)]
        w.rod(pts, 40, 10, L / 7, t if q else W.BLUE, normal=o, taper=lambda u: 1.15 - 0.85 * u)


def pot(w, d, k, col, cloth, i):
    """You tie a cloth over the lid, and put a stone on the top."""
    n = -d
    a, b = W.tangent_pair(n)
    c = d * 1080
    w.part = "pot"
    for q, (r, h) in enumerate(((74, 0), (86, 34), (84, 68))):
        w.ring(c + n * h, n, r * k, 30, 13, 15, col)
    for e in (-1, 1):
        w.rod([c + n * 62 + a * 88 * k * e, c + n * 74 + a * 116 * k * e, c + n * 40 + a * 112 * k * e], 14, 14, 32, col, normal=b)
    w.part = "cloth"
    w.ring(c + n * 88, n, 88 * k, 12, 18, 16, cloth)
    for q, r in enumerate((62, 34)):
        w.ring(c + n * (102 + 9 * q), W.unit(n), r * k, 10, 25, max(7, int(r * k / 5)), cloth if q else W.BLUE)
    for e in (-1, 1):
        w.rod([c + n * 118, c + n * 146 + b * 34 * e, c + n * 122 + b * 72 * e], 24, 9, 36, cloth, normal=a, taper=lambda t: 0.7 + 0.5 * t)
    w.part = "stone"
    w.plate(c + n * 172, n, a, (54, 24, 66), W.BLUE)


def beach(w):
    i = 0
    for row, la in enumerate((-0.92, -0.50, -0.08, 0.36, 0.80)):
        m = (5, 8, 9, 8, 5)[row]
        for k in range(m):
            a = math.tau * (k + 0.5 * (row % 2)) / m + 0.3 * row
            d = at(la, a)
            if d @ Z > 0.80:
                continue
            col = (RUBY, JADE, RUBY)[i % 3]
            pot(w, d, 1.12, col, (GOLD, GOLD, JADE)[i % 3], i)
            steam(w, d * 900 + UP * 26, 150 + 40 * (i % 3), (JADE, RUBY)[i % 2], i)
            i += 1
    w.part = "ripple"                                                # the raked sand between
    for row in range(-7, 8):
        la = row * 0.19 + 0.09
        n = int(math.tau * math.cos(la) * 1100 / 96)
        for k in range(n):
            a = math.tau * k / n
            d = at(la + 0.035 * math.sin(6 * a + row), a)
            if d @ Z < 0.88 and (k + row) % 9:
                w.plate(d * 1106, d, np.cross(UP, d), (16, 14, 76), W.BLUE if row % 2 else JADE)


def people(w):
    """And everybody's grandmother is right."""
    for q, (a, t) in enumerate(((0.44, RUBY), (0.74, JADE), (2.50, GOLD))):
        c = on_(a, -330, 760)
        o = W.unit(on_(a, 0, 1))
        s = np.cross(UP, o)
        w.part = "ledge"
        for i in range(-1, 2):
            for j in range(-1, 2):
                w.plate(c + o * 62 * i + s * 62 * j - UP * 14, UP, o, (58, 22, 58), W.BLUE)
        f = W.unit(-o + s * (0.9 if q == 0 else -0.9) + Z * 0.3)
        person(w, c, UP, f, t, k=1.7, arms=((1.0, 0.8 if q else 0.2), (0.6, -0.3)))
        w.part = "skirt"
        for h in range(3):
            w.ring(c + UP * (18 + 22 * h), UP, 42 - 7 * h, 19, 9, 11, t)
        w.part = "spade"
        g = c + f * 74
        w.rod([g + UP * 4, g + UP * 176], 9, 9, 58, GOLD if t != GOLD else JADE, normal=f)
        w.plate(g + UP * 0, f, UP, (44, 9, 58), RUBY if t != RUBY else JADE)
        w.plate(g + UP * 182, f, s, (12, 12, 48), RUBY)


def eggs(w):
    c = np.array([430.0, 330.0, 560.0])
    w.part = "egg"
    for i in range(8):
        d = at(-0.5 + 0.9 * (i % 2), math.tau * i / 8)
        ball(w, c + d * 54, 30, UP, W.BLUE if i % 2 else GOLD, 22, 8, tall=1.3)
    w.part = "net"
    for k in range(8):
        a = math.tau * k / 8
        o = on_(a, 0, 1)
        w.rod([c + UP * 190, c + UP * 118 + o * 60, c + UP * 30 + o * 104, c - UP * 60 + o * 88, c - UP * 112 + o * 20], 7, 7, 46, RUBY if k % 2 else JADE, normal=o)
    w.ring(c + UP * 118, UP, 62, 9, 9, 14, GOLD)
    w.rod([c + UP * 195, c * 1.0 + UP * 420], 9, 9, 60, GOLD, normal=X)


def butter(w):
    c = np.array([-440.0, 300.0, 600.0])
    w.part = "dish"
    for r, h in ((120, 0), (96, -13), (60, -20)):
        w.ring(c + UP * h, UP, r, 10, 28, max(9, int(r / 6)), JADE if r > 100 else RUBY)
    w.part = "butter"
    for i in range(3):
        for h in range(2):
            if (i, h) != (0, 1):
                w.plate(c + X * (42 * i - 42) + UP * (24 + 32 * h), UP, X, (74, 29, 39), GOLD)
    w.part = "knife"
    w.rod([c + UP * 62 + X * 130 + Z * 60, c + UP * 40 - X * 20 + Z * 62], 26, 6, 52, W.BLUE, normal=UP)


def build(w):
    loaf(w)
    beach(w)
    people(w)
    eggs(w)
    butter(w)
    w.part = "sand"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=100, wide=134)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crust", "slash", "seed", "steam", "pot", "cloth", "ripple", "skirt", "spade", "egg", "net", "dish", "butter", "knife")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Kites", "cytoplasm": ("Teatime", "streams"), "sky": "Sunburst"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Gull", "element": "Charge", "count": 4},
    {"species": "Fennec", "element": "Space", "count": 2},
]
HIVES = []
