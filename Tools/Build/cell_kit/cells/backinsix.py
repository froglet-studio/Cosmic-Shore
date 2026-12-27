"""A sea cave with the tide out, where everything that lives in it has shut its door."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, angle, line

KEY = "backinsix"
SEED = 3461
NAME = "Everybody Hold On to Something"
DESCRIPTION = "It has gone out again. It does this. One minute there is a whole sea in here, and everybody has got their arms out and is having lunch, and then somebody shouts, and it goes off down the beach and leaves you. So you pull your arms in. You shut the lid. You keep one mouthful of water back, because you are not a fool. Six hours, that is all it is. The ones at the top say that you get used to it. The ones at the bottom say that they would never live up there, the noise, the birds. There is one mussel who has not shut, and everybody is telling him. The core is a sea anemone, and it has put itself away so well that it looks like a sweet somebody has sucked. A small child has come in with a bucket. Nobody move. It is only going to look. It says hello, one at a time, to all of them."
ORIGIN = {
    "maker": "a hole that the waves made, and a moon that will not make up its mind",
    "today": "if the good thing goes away twice a day then you learn to keep a bit back",
    "needs": "bands round the walls, one on top of another, of shut mussels and barnacles and stars and jelly red blobs, a bright doorway with the sun low in it, pools on the floor, and one child with a bucket",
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

SEA = W.unit(np.array([0.16, 0.10, -1.0]))


def rock(w):
    w.part = "rock"
    rows = 40
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1120 / 86))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z > 0.80 or angle(d, SEA) < 0.40:
                continue
            w.plate(d * (1128 - 16 * math.sin(7 * d[0] + 4 * d[1] + 3 * d[2])), d, np.cross(UP, d), (76, 16, 80), W.BLUE)


def mussel(w, c, d, r, open_=False):
    """You shut the lid."""
    up = W.unit(-d + r.normal(0, 0.18, 3))
    s = W.unit(np.cross(up, r.normal(0, 1, 3)))
    f = np.cross(s, up)
    for e in (-1, 1):
        lean = (0.62 if open_ else 0.24) * e
        w.plate(c + up * 28 + s * 12 * e * (2.0 if open_ else 1), W.unit(s * e - up * abs(lean)), W.unit(up + s * lean), (34, 10, 60), JADE)
        w.plate(c + up * 62 + s * (4 if not open_ else 26) * e, W.unit(s * e + up * 0.4), f, (22, 9, 22), JADE)


def blob(w, c, d, k, team):
    """It has put itself away so well."""
    ball(w, c - d * 10 * k, 38 * k, -d, team, 22 * k, 10, skip=lambda o: o @ -d < -0.15, tall=0.85)
    w.ring(c - d * 45 * k, -d, 13 * k, 13, 11, 6, GOLD if team != GOLD else JADE, face="axis")


def star(w, c, d, k, spin):
    u, v = W.tangent_pair(d)
    for a in range(5):
        f = math.tau * a / 5 + spin
        o = u * math.cos(f) + v * math.sin(f)
        s = np.cross(d, o)
        for j, wide in enumerate((40, 30, 19)):
            bend = o + s * 0.16 * j
            w.plate(c - d * (12 - 3 * j) + W.unit(bend) * (26 + 38 * j) * k, W.unit(-d + o * 0.12 * j), W.unit(bend), (wide * k, 15, 36 * k), GOLD)


def bands(w):
    """The ones at the bottom say that they would never live up there."""
    r = np.random.default_rng(17)
    for i, la in enumerate(np.linspace(-0.62, 0.70, 15)):
        tall = la + 0.0
        what = "barnacle" if tall > 0.40 else "mussel" if tall > 0.02 else "blob" if tall > -0.34 else "star"
        gap = {"barnacle": 74, "mussel": 62, "blob": 150, "star": 230}[what]
        n = int(math.tau * math.cos(la) * 1090 / gap)
        for k in range(n):
            wave = 0.05 * math.sin(3 * math.tau * k / n)
            d = at(la + wave + r.uniform(-0.02, 0.02), math.tau * (k + 0.5 * (i % 2) + r.uniform(-0.15, 0.15)) / n)
            if d @ Z > 0.79 or angle(d, SEA) < 0.46:
                continue
            w.part = what
            c = d * 1096
            if what == "barnacle":
                w.ring(c, d, 21, 24, 11, 6, W.BLUE if (i + k) % 3 else GOLD, fill=0.9)
            elif what == "mussel":
                mussel(w, c, d, r)
            elif what == "blob":
                blob(w, c, d, r.uniform(0.8, 1.35), RUBY)
            else:
                star(w, c, d, r.uniform(0.9, 1.3), r.uniform(0, 1.2))


def door(w):
    """It goes off down the beach and leaves you."""
    u, v = W.tangent_pair(SEA)
    w.part = "way out"
    for j, (r, team) in enumerate(((420, RUBY), (384, W.BLUE))):
        n = int(math.tau * r / 66)
        for k in range(n):
            f = math.tau * k / n
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(SEA * (1020 + 24 * j) + o * (r + 16 * math.sin(5 * f)), W.unit(o - SEA * 0.4), np.cross(SEA, o), (52, 22, 60), team)
    w.part = "sun"
    e = W.unit(np.cross(UP, SEA))
    c = SEA * 1130 + UP * 60
    for y in range(-3, 4):
        half = math.sqrt(max(0, 130 ** 2 - (y * 38) ** 2))
        for x in range(-3, 4):
            if abs(x * 42) < half:
                w.plate(c + UP * y * 38 + e * x * 42, SEA, UP, (38, 12, 34), GOLD)
    w.part = "sea"
    for y in range(5):
        for x in range(-4, 5):
            if abs(x) * 80 < 350 - 30 * y:
                w.plate(SEA * 1110 - UP * (96 + 42 * y) + e * (x * 80 + 40 * (y % 2)), SEA, e, (17, 12, 72), JADE if (x + y) % 2 else W.BLUE)


def ground(w):
    w.part = "sand"
    for ix in range(-10, 11):
        for iz in range(-11, 10):
            x, z = ix * 84.0, iz * 84.0
            p = np.array([x, -640 + 10 * math.sin(ix * 0.9 + iz * 1.7), z])
            if np.linalg.norm(p) > 1090 or W.unit(p) @ Z > 0.80:
                continue
            pool = min(math.hypot(x - a, (z - b) * 1.3) - c for a, b, c in ((-330, 380, 150), (360, 90, 170), (-240, -420, 180)))
            w.part = "pool" if pool < 0 else "sand"
            w.plate(p - UP * (14 if pool < 0 else 0), UP, X, (79, 14, 79), JADE if pool < 0 else GOLD if pool < 70 else W.BLUE)
    w.part = "child"
    foot = np.array([190.0, -626, 520])
    person(w, foot, UP, W.unit(np.array([0.7, 0, 0.35])), GOLD, RUBY, 2.0, arms=((0.6, 1.0), (0.3, -0.9)))
    w.part = "bucket"
    for k, r in ((18, 27), (48, 33)):
        w.ring(foot + X * 86 + Z * 50 + UP * k, UP, r, 28, 10, 8, RUBY, fill=0.93)
    limb(w, [foot + X * 86 + Z * 50 + UP * 62 + X * 34 * s + UP * h for s, h in ((-1, 0), (-0.6, 36), (0.6, 36), (1, 0))], 5, GOLD, 24)


def build(w):
    w.part = "late one"
    r = np.random.default_rng(1)
    d = W.unit(np.array([-0.66, 0.30, 0.42]))
    s = W.tangent_pair(d)[0]
    for e in (-1, 1):
        w.plate(d * 980 + s * 58 * e, W.unit(s * e + d * 0.5), W.unit(-d + s * e * 0.5), (104, 15, 150), GOLD)
    ball(w, d * 1000, 34, -d, RUBY, 20, 9)
    door(w)
    bands(w)
    ground(w)
    rock(w)
    w.part = "tentacle"
    for k in range(30):
        f = math.tau * k / 30
        u, v = np.cross(FACE, X), X
        o = u * math.cos(f) + v * math.sin(f)
        a = W.unit(FACE * math.cos(0.30) + o * math.sin(0.30))
        w.plate(a * 474, W.unit(a), o, (30, 40, 74), GOLD if k % 2 else JADE)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: RUBY if angle(d, FACE) > 0.42 and angle(d, FACE) < 2.2 and int(math.atan2(d @ X, d @ np.cross(FACE, X)) * 16 / math.pi) % 2 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "late one", "child", "bucket", "sun", "tentacle", "star", "blob", "mussel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sandcastle", "membrane": "Shoal", "cytoplasm": ("Tideline", "streams"), "sky": "Wishingwells"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Crayfish", "element": "Mass", "count": 4},
    {"species": "Starfish", "element": "Time", "count": 3},
    {"species": "Gull", "element": "Charge", "count": 4},
    {"species": "Octopus", "element": "Space", "count": 4},
    {"species": "Seahorse", "element": "Mass", "count": 2},
]
HIVES = []
