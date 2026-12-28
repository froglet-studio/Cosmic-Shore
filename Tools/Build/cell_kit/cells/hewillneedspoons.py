"""A ship under a hill, a long way from the water, with everything in it that a king might need."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "hewillneedspoons"
SEED = 4783
NAME = "He Will Want His Spoons"
DESCRIPTION = "They dragged it up from the river, all forty oars of it, with ropes and a great deal of shouting. Then they dug a hole the shape of a ship and put the ship in. Then they stood round and thought about what he would want. He will want his sword. He will want his other sword. He will want a pot as big as a cow, in case people come, and a harp, and the bottle that leaks. He has to pay the ones who row, so there is one gold penny for each of them, and one over. Has anybody packed his spoons? They went back for the spoons. Then they put the hill on. That was thirteen hundred years ago. All of the wood has gone. There is only the mark that it left in the sand, every plank, as thin as a shadow, and the nails, in rows, exactly where they always were, not holding anything. Today there is a woman up there with a small brush. The core is his helmet. It has got its own eyebrows. It has been ready to go this whole time."
ORIGIN = {
    "maker": "forty people who were fond of him",
    "today": "if he is going a long way then pack",
    "needs": "the inside of a long ship with curved planks and rows of nails, ribs, a tall curling stem at each end, oars laid along both sides, a wooden room in the middle with hangings, a round shield with a dragon, a harp, a huge pot on a long chain, two swords, spoons, a heap of gold pennies, drinking horns, a gold buckle and a gaming board, a hill of turf and earth over it all with a trench cut in and a woman kneeling with a brush, and in the middle a great iron helmet with a crest, gold eyebrows, a gold nose and a moustache",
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


def helmet(w):
    """It has got its own eyebrows."""
    w.part = "iron"
    def iron(x, y, d):
        if d @ FACE > 0.2:
            for e in (-1, 1):
                if math.hypot((x - 0.36 * e) / 0.21, (y - 0.10) / 0.13) < 1:
                    return None
        g = int((x + 9) / 0.30)
        h = int((y + 9) / 0.30)
        if abs(((x + 9) / 0.30) % 1 - 0.5) > 0.42 or abs(((y + 9) / 0.30) % 1 - 0.5) > 0.42:
            return JADE if y > 0.30 or abs(x) > 0.95 else W.BLUE
        return W.BLUE
    coat(w, iron, 1200, 492)
    w.part = "crest"
    P = [W.unit(FACE * math.cos(t) + UP * math.sin(t)) * 540 for t in np.linspace(0.42, 2.75, 22)]
    w.rod(P, 58, 74, 56, GOLD, normal=X)
    w.part = "brow"                                                  # a bird, if you look at it for long enough
    for e in (-1, 1):
        P = [spot(FACE, x * e, 0.28 + 0.15 * math.sin(2.6 * x) - 0.12 * x * x, 524)[0] for x in np.linspace(0.05, 0.86, 9)]
        w.rod(P, 66, 46, 46, GOLD, normal=FACE)
        for q in range(6):
            p, n = spot(FACE, (0.13 + 0.12 * q) * e, 0.20 + 0.15 * math.sin(2.6 * (0.13 + 0.12 * q)) - 0.12 * (0.13 + 0.12 * q) ** 2, 540)
            w.plate(p, n, UP, (28, 20, 22), RUBY)
        p, n = spot(FACE, 0.92 * e, 0.24, 526)
        ball(w, p, 32, UP, GOLD, 20, 9)
    w.part = "eyehole"
    for e in (-1, 1):
        for k in range(16):
            g, h = math.tau * k / 16, math.tau * (k + 0.4) / 16
            p, n = spot(FACE, (0.36 + 0.23 * math.cos(g)) * e, 0.09 + 0.145 * math.sin(g), 512)
            p2, _ = spot(FACE, (0.36 + 0.23 * math.cos(h)) * e, 0.09 + 0.145 * math.sin(h), 512)
            w.plate(p, n, p2 - p, (20, 26, 36), JADE)
    w.part = "nose"
    P = [spot(FACE, 0, y, 522 + 34 * (0.30 - y))[0] for y in np.linspace(0.32, -0.26, 7)]
    w.rod(P, 62, 48, 46, GOLD, normal=FACE, taper=lambda t: 0.75 + 0.55 * t)
    w.part = "moustache"
    for e in (-1, 1):
        P = [spot(FACE, x * e, -0.35 - 0.16 * x + 0.24 * max(0, x - 0.32) ** 1.0 * 1.6, 522)[0] for x in np.linspace(0.04, 0.60, 7)]
        w.rod(P, 58, 38, 44, RUBY, normal=FACE, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "lip"
    for q in range(5):
        p, n = spot(FACE, -0.16 + 0.08 * q, -0.56, 516)
        w.plate(p, n, X, (30, 28, 38), GOLD)
    w.part = "cheek"
    for e in (-1, 1):
        for y in (-0.16, -0.42, -0.68):
            p, n = spot(FACE, 0.84 * e, y, 516)
            w.plate(p, n, UP, (118, 26, 112), RUBY if y != -0.42 else JADE)


KEEL = W.unit(np.array([1.0, 0, 0.0]))


def ship(w):
    """As thin as a shadow, and the nails exactly where they always were."""
    r = np.random.default_rng(4)
    def side(e, t, h):
        """t along from -1 to 1, h from the keel at 0 to the rail at 1."""
        wide = 900 * (1 - abs(t) ** 3.2)
        x = 1000 * t
        z = e * wide * math.sin(h * math.pi / 2) ** 0.8
        y = -900 + 560 * h ** 1.7 + 330 * abs(t) ** 3 * (0.4 + 0.6 * h)
        p = np.array([x, y, z])
        L = np.linalg.norm(p)
        return p if L < 1140 else p * 1140 / L
    w.part = "plank"
    rows, cols = 9, 26
    for e in (-1, 1):
        for i in range(rows):
            for j in range(cols):
                t = -0.94 + 1.88 * (j + 0.5 * (i % 2)) / cols
                h = (i + 0.5) / rows
                c = side(e, t, h)
                if e > 0 and c[2] > 700 and abs(c[0]) < 330 and c[1] > -560:
                    continue
                g = side(e, t + 0.03, h) - side(e, t - 0.03, h)
                v = side(e, t, min(1, h + 0.05)) - side(e, t, h - 0.05)
                n = W.unit(np.cross(g, v))
                L = min(84.0, 0.5 * 1.88 / cols * np.linalg.norm(g) / 0.06 * 1.85)
                w.plate(c, n, g, (min(110, np.linalg.norm(v) / 0.10 / rows * 0.80), 13, L), W.BLUE if i != rows - 1 else RUBY)
                w.part = "nail"
                if np.linalg.norm(c) > 640:
                    w.plate(c - W.unit(c) * 24 + W.unit(v) * 34, W.unit(c), g, (15, 15, 15), GOLD)
                w.part = "plank"
    w.part = "rib"
    for j in range(9):
        t = -0.80 + 0.2 * j
        for e in (-1, 1):
            P = [side(e, t, h) * 0.955 for h in np.linspace(0.12, 0.98, 6)]
            if e > 0 and abs(t) < 0.3:
                P = P[:4]
            w.rod(P, 32, 26, 80, RUBY if j % 2 else JADE, normal=X)
    w.part = "stem"
    for e in (-1, 1):
        P = [np.array([900 * e, -540, 0]), np.array([1000 * e, -330, 0]), np.array([1040 * e, -110, 0]), np.array([1010 * e, 110, 0]), np.array([900 * e, 240, 0]), np.array([790 * e, 200, 0]), np.array([800 * e, 100, 0]), np.array([870 * e, 110, 0])]
        w.rod(P, 58, 50, 62, GOLD, normal=Z)
    w.part = "oar"
    for i in range(20):
        x = -760 + 80 * i
        if abs(x) > 760:
            continue
        z = -(660 - 0.0003 * x * x)
        w.rod([np.array([x * 1.0, -560, z]), np.array([x * 1.03, -330, z - 120]), np.array([x * 1.06, -60, z - 170])], 16, 16, 70, JADE if i % 2 else W.BLUE, normal=X)
        w.plate(np.array([x * 1.07, 40, z - 180]), Z, UP, (40, 12, 120), GOLD if i % 2 else RUBY)


def things(w):
    w.part = "shield"
    p, f, u, s = loose(np.array([-700.0, 60.0, 420.0]), UP, W.unit(np.array([0.80, 0, 0.25])))
    for R, n, t in ((165, 24, RUBY), (128, 19, W.BLUE), (92, 14, W.BLUE), (56, 9, JADE)):
        w.ring(p(0, 0), f, R, 15, 33, n, t)
    ball(w, p(10, 0), 32, u, GOLD, 20, 9)
    w.rod([p(26, -80, -96), p(26, -30, -60), p(26, -70, -10), p(26, -96, 40), p(26, -50, 90), p(26, 10, 80)], 24, 15, 34, GOLD, normal=f)
    w.part = "harp"
    p, f, u, s = loose(np.array([660.0, -90.0, 460.0]), W.unit(np.array([-0.12, 1, 0])), W.unit(np.array([-0.8, 0, 0.25])))
    for e in (-1, 1):
        w.rod([p(0, -190, 70 * e), p(0, -40, 72 * e), p(0, 110, 88 * e), p(0, 190, 78 * e)], 32, 28, 56, GOLD, normal=f)
    w.rod([p(0, 208, -78), p(0, 226, 0), p(0, 208, 78)], 34, 28, 46, RUBY, normal=f)
    for q in range(4):
        w.plate(p(0, -180 + 38 * q), f, s, (33, 22, 104), RUBY if q % 2 else GOLD)
    for q in range(6):
        w.rod([p(20, -110, -32 + 13 * q), p(20, 200, -55 + 22 * q)], 5, 5, 78, W.BLUE, normal=f)
    w.part = "pot"                                                   # as big as a cow
    c = np.array([-560.0, -330.0, 560.0])
    for y, R in ((-90, 62), (-58, 104), (-22, 126), (14, 130), (50, 122), (84, 126)):
        w.ring(c + UP * y, UP, R, 33, 14, int(math.tau * R / 40), JADE)
    for e in (-1, 1):
        w.ring(c + X * 130 * e + UP * 96, Z, 32, 14, 12, 9, GOLD)
    w.part = "chain"
    for q in range(13):
        a = c + UP * (170 + 58 * q) + Z * -4 * q
        if np.linalg.norm(a) < 1090:
            w.ring(a, X if q % 2 else Z, 28, 14, 11, 8, GOLD)
    w.part = "sword"
    for i, (c, g, t) in enumerate(((np.array([400.0, -560.0, 620.0]), np.array([0.9, 0.1, -0.5]), W.BLUE), (np.array([350.0, -600.0, 700.0]), np.array([0.9, 0.1, -0.35]), W.BLUE))):
        g = W.unit(g)
        w.rod([c, c + g * 330], 34, 11, 74, t, normal=UP, taper=lambda q: 1.1 - 0.4 * q)
        w.plate(c - g * 12, g, np.cross(UP, g), (22, 20, 104), GOLD)
        w.rod([c - g * 28, c - g * 84], 20, 20, 28, RUBY, normal=UP)
        w.plate(c - g * 100, g, np.cross(UP, g), (26, 24, 44), GOLD)
    w.part = "spoon"                                                 # they went back for them
    for i in range(2):
        c = np.array([-60.0 + 110 * i, -760.0, 640.0])
        g = W.unit(np.array([0.2 - 0.4 * i, 0.1, -1.0]))
        w.rod([c, c + g * 130 * -1], 13, 11, 40, GOLD, normal=UP)
        w.plate(c + g * 36, UP, g, (50, 11, 72), GOLD)
    w.part = "penny"
    r = np.random.default_rng(12)
    for i in range(38):                                              # and one over
        a, q = r.uniform(0, math.tau), 120 * math.sqrt(r.uniform(0, 1))
        c = np.array([190 + q * math.cos(a), -790 + 0.32 * (120 - q), 560 + q * math.sin(a)])
        n = W.unit(UP + r.normal(0, 0.3, 3))
        w.plate(c, n, X, (24, 8, 24), GOLD)
    w.part = "horn"
    for i in range(3):
        c = np.array([-210.0 - 60 * i, -720.0, 560.0 - 40 * i])
        P = [c + X * -46 * math.cos(t) * 1.4 + UP * (74 * math.sin(t)) for t in np.linspace(0.1, 2.6, 6)]
        w.rod(P, 32, 32, 30, (RUBY, W.BLUE, JADE)[i], normal=Z, taper=lambda t: 1.2 - 0.95 * t)
        w.ring(P[0], W.unit(P[1] - P[0]), 24, 14, 9, 8, GOLD)
    w.part = "hanging"
    for k in range(7):
        x = -330 + 110 * k
        for q in range(4):
            w.plate(np.array([x * 1.0, 420 - 104 * q, -900 + 0.0006 * x * x - 16 * (k % 2)]), Z, UP, (98, 12, 99), (RUBY, W.BLUE, GOLD, JADE)[(k + q) % 4])


def hill(w):
    cut = W.unit(np.array([0.55, 0.80, 0.10]))
    w.part = "earth"
    def soil(d, i, k):
        y = d[1] + 0.03 * math.sin(7 * math.atan2(d[2], d[0]))
        if y > 0.86:
            return JADE
        return W.BLUE
    courses(w, soil, lo=-0.02, base=1142, tall=86, wide=88, bump=lambda d: 24 * math.sin(9 * d[0] + 5 * d[2]) + 24, hole=lambda d: d @ cut > 0.955)
    w.part = "stone"
    r = np.random.default_rng(6)
    for d in W.fibonacci(420):
        if d[1] > 0.06 and d @ Z < 0.8 and d @ cut < 0.93 and r.random() < 0.28:
            w.plate(d * 1078, W.unit(d + r.normal(0, 0.3, 3)), line(d, r.uniform(0, 6)), (40, 26, 52), (RUBY, W.BLUE, JADE, W.BLUE)[r.integers(4)])
    w.part = "root"
    for i in range(9):
        a = 0.4 + math.tau * i / 9
        d = at(1.02, a)
        w.rod([d * 1080, d * 1010 + X * 20 * math.sin(i), d * 930 + Z * 24 * math.cos(2 * i)], 17, 15, 50, JADE, normal=X, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "trench"
    a, b = W.tangent_pair(cut)
    for k in range(20):
        g = math.tau * k / 20
        o = a * math.cos(g) + b * math.sin(g)
        w.plate(cut * 1080 + o * 310, o, np.cross(cut, o), (74, 22, 88), GOLD if k % 2 else W.BLUE)
    w.part = "digger"                                                # with a small brush
    d = W.unit(cut + a * 0.0 - UP * 0.10)
    c = W.unit(cut - UP * 0.36 + X * 0.05) * 980
    person(w, c, UP, W.unit(np.array([-0.7, 0, 0.5])), RUBY, legs=JADE, k=2.2, arms=((1.2, -0.7), (1.0, -0.3)))
    w.rod([c + UP * 170, c + UP * 250], 78, 78, 40, GOLD, normal=X, taper=lambda t: 1.3 - 1.0 * t)


def build(w):
    helmet(w)
    things(w)
    ship(w)
    hill(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "iron", "crest", "brow", "eyehole", "nose", "moustache", "lip", "cheek", "plank", "nail", "rib", "stem", "oar", "shield", "harp", "pot", "chain", "sword", "spoon", "penny", "horn", "hanging", "earth", "stone", "root", "trench", "digger")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Ribcage", "membrane": "Skulls", "cytoplasm": ("Barb", "layers"), "sky": "Everythingup"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Centipede", "element": "Time", "count": 2},
    {"species": "Longhorn", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
