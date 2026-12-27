"""The inside of a wasps' nest, which is made of everybody's fence."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "stripewastheshed"
SEED = 4243
NAME = "That Stripe Was the Shed"
DESCRIPTION = "A wasp goes to a fence, and she scrapes a bit off, and chews it, and flies home with it under her chin, and lays it down in one thin stripe. Then she goes and gets another one. This is all paper. They were doing it a very long time before anybody else. You can see where they have been. The pale ones are the fence. The green one is Mr Okafor's gate. That red stripe was the shed. There is a bit on the third floor, by the stairs, that used to be a deckchair, and if you look closely it says PROP, and next to it, ERTY O. Nobody is in charge, but every room has got six sides, and they all fit. The core is where it began. The queen made that herself in April, all on her own, in the cold, with twelve small rooms and a roof. They have built five thousand on to it since. She still says that it was cosier."
ORIGIN = {
    "maker": "one queen, a cold April and a fence",
    "today": "if everybody brings one stripe then there will be a house",
    "needs": "the inside of a big round paper nest, its walls in overlapping scallops like fish scales and every scallop made of thin curved stripes in cream, green, red and gold, wide floors of six-sided cells hanging one under another from little pillars, some cells with white caps on and some with a grub looking out, striped wasps walking about and one flying in with a roll of paper under her chin, a round door in the bottom with daylight in it, and in the middle one small old round nest",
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


def scallops(w, R, rows, size, rings, wide, thick, part, inside=False, lo=-1.38, hi=1.42, skip=None):
    """Every scallop is made of thin curved stripes, one mouthful to a stripe."""
    w.part = part
    for j, la in enumerate(np.linspace(hi, lo, rows)):
        m = max(3, int(round(math.tau * R * math.cos(la) / (size * 1.72))))
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m + 0.21 * j
            d = at(la, a)
            if skip and skip(d):
                continue
            s = W.unit(np.cross(UP, d))
            v = np.cross(d, s)
            v = v if v @ UP > 0 else -v
            who = (5 * j + 3 * k) % 7                                # whose fence it was
            for q in range(rings):
                r = size * (1 - q / rings) - wide * 0.5
                n = max(3, int(2.5 * r / (size * 0.36)))
                t = ((W.BLUE, JADE), (W.BLUE, RUBY), (GOLD, W.BLUE), (W.BLUE, W.BLUE), (JADE, W.BLUE), (W.BLUE, GOLD), (RUBY, W.BLUE))[who][q % 2]
                for i in range(n):
                    g = -math.pi / 2 + 2.5 * ((i + 0.5) / n - 0.5)
                    p = d * R + (s * math.cos(g) + v * math.sin(g)) * r
                    p = W.unit(p) * (R + (-1 if inside else 1) * (thick * 0.4 * (rings - q) * 0.0 + 9 * (1 - q / rings)))
                    w.plate(p, W.unit(p), -s * math.sin(g) + v * math.cos(g), (wide * 0.84, thick, 2.5 * r / n * 0.93), t)


def old(w):
    """The queen made that herself in April."""
    scallops(w, 494, 9, 118, 4, 29, 15, "first", skip=lambda d: d[1] < -0.62)
    w.part = "stalk"
    w.rod([UP * 500, UP * 600, UP * 700, UP * 1060], 46, 46, 80, RUBY, normal=Z, taper=lambda t: 1.3 - 0.5 * t)
    w.part = "firstroom"                                             # twelve small rooms
    for x in range(-2, 3):
        for z in range(-2, 3):
            q = X * (96 * x + 48 * (z % 2)) + Z * 83 * z
            if np.linalg.norm(q) < 215:
                w.ring(q - UP * (math.sqrt(500 ** 2 - q @ q) + 26), UP, 44, 58, 11, 6, GOLD if (x + z) % 2 else JADE)


FLOORS = ((330.0, 575, 940, 0), (30.0, 640, 960, 1), (-270.0, 585, 930, 2), (-600.0, 60, 760, 3))


def floors(w):
    """Every room has got six sides, and they all fit."""
    r = np.random.default_rng(11)
    pitch = 104
    for y, lo, hi, j in FLOORS:
        for x in range(-11, 12):
            for z in range(-12, 13):
                q = X * pitch * (x + 0.5 * (z % 2)) + Z * pitch * 0.866 * z
                m = np.linalg.norm(q)
                c = q + UP * y
                if not lo < m < hi or W.unit(c) @ Z > 0.60 or np.linalg.norm(c) < 580 or (j == 3 and m < 260):
                    continue
                if j == 1 and 1.9 < math.atan2(q[2], q[0]) % math.tau < 3.0:
                    continue                                         # this floor is not finished
                w.part = "room"
                kind = r.integers(0, 6)
                w.ring(c, UP, 50, 62, 10, 6, (W.BLUE, JADE, W.BLUE, GOLD)[j] if (x + 2 * z) % 5 else RUBY)
                if kind == 0:
                    w.part = "cap"
                    w.plate(c - UP * 38, UP, X, (56, 12, 56), GOLD)
                elif kind == 1:                                      # a grub, looking out
                    w.part = "grub"
                    w.plate(c - UP * 30, UP, X, (44, 34, 44), W.BLUE)
                    for e in (-1, 1):
                        w.plate(c - UP * 50 + X * 11 * e, UP, X, (9, 7, 9), RUBY)
        w.part = "pillar"
        for k in range(9):
            a = math.tau * k / 9 + 0.4 * j
            q = on_(a, y, (lo + hi) / 2 if j < 3 else 520)
            if W.unit(q) @ Z < 0.58:
                w.rod([q + UP * 40, q + UP * 120, q + UP * 226], 26, 26, 56, RUBY, normal=X, taper=lambda t: 1.0 + 0.9 * (2 * t - 1) ** 2)


def wasp(w, c, f, u, k, fly=False, paper=None):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    w.part = "wasp"
    for q, big in enumerate((9, 21, 29, 31, 26, 17)):                # from the sting forwards
        w.ring(c - f * (122 - 19 * q) * k - u * (20 - 4 * q) * k, f, big * k, 18 * k, 12 * k, 8, GOLD if q % 2 else RUBY)
    w.rod([c - f * 122 * k - u * 22 * k, c - f * 150 * k - u * 32 * k], 6, 6, 28 * k, RUBY, normal=u)
    ball(w, c, 27 * k, u, RUBY, 21 * k, 9 * k)
    h = c + f * 50 * k
    ball(w, h, 21 * k, u, GOLD, 17 * k, 8 * k)
    for e in (-1, 1):
        w.plate(h + s * 19 * k * e + f * 9 * k + u * 6 * k, W.unit(s * e + f * 0.5), u, (17 * k, 8, 25 * k), JADE)
        w.rod([h + u * 18 * k + s * 7 * k * e, h + u * 34 * k + f * 24 * k + s * 18 * k * e, h + u * 24 * k + f * 54 * k + s * 28 * k * e], 6, 6, 27 * k, RUBY, normal=s)
        for q in (-1, 0, 1):
            p = c + f * 15 * q * k + s * 22 * k * e
            w.rod([p, p + s * 42 * k * e + u * 16 * k + f * 14 * q * k, p + s * 62 * k * e - u * 40 * k + f * 32 * q * k], 7, 7, 38 * k, GOLD, normal=f)
        w.part = "waspwing"
        out = W.unit(s * e + u * 0.35 - f * 0.5) if fly else W.unit(-f + s * 0.34 * e + u * 0.10)
        for x in (0, 1):
            root = c + u * 24 * k + s * 12 * k * e - f * 13 * k * x
            w.rod([root, root + out * 70 * k - f * 20 * k * x, root + out * (150 - 40 * x) * k - f * 40 * k * x], (40 - 10 * x) * k, 6, 52 * k, W.BLUE, normal=np.cross(out, f) if fly else u, taper=lambda t: 0.6 + 0.6 * math.sin(math.pi * min(0.95, t + 0.1)))
        w.part = "wasp"
    if paper is not None:                                            # under her chin
        w.part = "mouthful"
        w.rod([h + f * 24 * k - u * 20 * k - s * 32 * k, h + f * 24 * k - u * 20 * k + s * 32 * k], 24 * k, 24 * k, 21 * k, paper, normal=u)


def staff(w):
    for i, (la, lo, r, k, pap) in enumerate(((0.16, 0.86, 800, 1.25, RUBY), (-0.10, 2.36, 800, 1.15, JADE), (0.60, 2.2, 800, 1.0, GOLD), (0.05, 3.9, 800, 1.1, None), (-0.72, 1.18, 860, 1.1, W.BLUE), (0.70, 0.5, 840, 1.0, None))):
        c = at(la, lo) * r
        wasp(w, c, W.unit(np.cross(UP, c) * (-1 if i % 2 else 1) + UP * 0.1), UP, k, fly=True, paper=pap)
    for i in range(12):
        y, lo, hi, j = FLOORS[i % 4]
        a = 2.39996 * i + 0.9
        q = on_(a, y - 72, 0.5 * (lo + hi) + 60 * math.sin(3.0 * i))
        if W.unit(q) @ Z < 0.56 and np.linalg.norm(q) > 640:
            wasp(w, q, on_(a + 1.2 * i, 0, 1), -UP, 0.82, paper=(JADE, None, GOLD)[i % 3])


def door(w):
    d = at(-0.86, 1.42)                                              # with daylight in it
    w.part = "door"
    for q, (big, t) in enumerate(((150, RUBY), (128, GOLD), (112, JADE))):
        w.ring(d * (1086 - 24 * q), d, big, 36, 28, 22 - 2 * q, t)


def build(w):
    old(w)
    staff(w)
    door(w)
    floors(w)
    scallops(w, 1096, 15, 168, 5, 33, 14, "scallop", inside=True, skip=lambda d: d @ Z > 0.88 or d @ at(-0.86, 1.42) > 0.985)
    w.part = "paper"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=130, wide=170)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "scallop", "first", "firstroom", "stalk", "room", "cap", "grub", "pillar", "wasp", "waspwing", "mouthful", "door")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Hivehall", "cytoplasm": ("Barb", "streams"), "sky": "Skeps"}
FLORA = [
    {"species": "Milkweed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.44},
    {"species": "Coneflower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Wasp", "element": "Mass", "count": 3},
    {"species": "Hornet", "element": "Time", "count": 4},
    {"species": "Ichneumon", "element": "Charge", "count": 3},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
