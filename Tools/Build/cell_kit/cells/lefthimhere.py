"""A cave that you can only get into from the beach, and only until about four."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "lefthimhere"
SEED = 3967
NAME = "I Left Him Right Here"
DESCRIPTION = "She was gone for ten minutes. She went to get a fish. When she went he was here, by the third rock, and he was told to stay by the third rock, and now there are eleven of them and every one is round, and white, and looks at her as if she was their mother. The sea has come up to the second rock. This is what the noise is about. She will go and smell them. It does not take long, because one of them smells of him, and the others smell of somebody else's fish. He has not moved. He says that it is the rock that moved. The core is the biggest one, and it is nobody's mother any more. It has got whiskers down to here. It says that they all get found. It has never told anybody what it did with the first one, which was to look for him for an hour, and he was behind her."
ORIGIN = {
    "maker": "a beach with a roof on it, and somebody who only went for a fish",
    "today": "if you stay by the rock then somebody will come",
    "needs": "a sea cave with ribs of rock like the inside of a whale, a beach of round stones, fat white seal pups lying about like cushions, a mother with a fish coming up out of green waves, long weed on the walls, a crab, an arch at the back with the sea and the light in it, and a big whiskered face",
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


GROUND = -500.0


def beach(x, z):
    return GROUND + 60 * math.sin(0.5 * (z / 500.0 + 1.0)) - 45 * max(0.0, (-z - 200) / 400.0)


def seal(w, x, z, turn, k, coat, up=0.0, fish=False, roll=0.0):
    """Round, and white, and it looks at her as if she was its mother."""
    foot = np.array([x, beach(x, z) + 28 * k + up, z])
    fwd = np.array([math.cos(turn), 0, math.sin(turn)])
    p0, f, u, s = loose(foot, W.unit(UP + np.cross(UP, fwd) * roll), fwd)
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "seal"
    for a, r, y in ((-92, 13, -14), (-72, 21, -8), (-48, 29, -2), (-22, 35, 4), (6, 36, 9), (32, 32, 18)):
        w.ring(p(a, y), W.unit(f + u * (0.05 if a < 0 else 0.25)), r * k, 26 * k, 13 * k, 10, coat)
    h = p(58, 40)
    ball(w, h, 29 * k, u, coat, 18 * k, 11)
    other = W.BLUE if coat != RUBY else JADE
    w.part = "flipper"
    for e in (-1, 1):
        w.rod([p(18, -4, 34 * e), p(12, -20, 58 * e), p(0, -26, 78 * e)], 28 * k, 11 * k, 27 * k, other, normal=u, taper=lambda t: 1.1 - 0.4 * t)
        w.rod([p(-100, -14, 6 * e), p(-126, -8, 22 * e), p(-146, 2, 30 * e)], 24 * k, 10 * k, 25 * k, other, normal=u, taper=lambda t: 0.8 + 0.4 * t)
    w.part = "nose"
    w.plate(h + (f * 33 - u * 4) * k, f, u, (13 * k, 12 * k, 17 * k), other)
    for e in (-1, 1):
        w.plate(h + (f * 27 + u * 10 + s * 15 * e) * k, W.unit(f + s * 0.5 * e), u, (12 * k, 10 * k, 12 * k), W.BLUE if coat != W.BLUE else RUBY)
        for q in (-1, 0, 1):
            a = h + (f * 32 - u * (8 - 3 * q) + s * 9 * e) * k
            w.rod([a, a + (s * 34 * e + f * 6 + u * 7 * q) * k], 4 * k, 4 * k, 30 * k, other, normal=u)
    if fish:
        w.part = "fish"
        c = h + (f * 46 - u * 12) * k
        w.rod([c - s * 52 * k, c - s * 10 * k, c + s * 34 * k], 27 * k, 14 * k, 27 * k, GOLD, normal=f, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * min(0.9, t + 0.15)))
        w.plate(c + s * 58 * k, f, u, (34 * k, 9 * k, 24 * k), GOLD)


def family(w):
    """Now there are eleven of them."""
    for x, z, t, k, c, r in ((-560, 470, 1.9, 1.55, JADE, 0), (-740, 330, 1.2, 1.3, GOLD, 0.3), (560, 500, 1.2, 1.5, GOLD, 0), (735, 330, 2.1, 1.35, JADE, -0.3), (-800, 60, 0.7, 1.35, JADE, 0),
                             (800, 90, 2.5, 1.45, GOLD, 0), (-610, -170, 0.9, 1.3, GOLD, 0.4), (640, -190, 2.2, 1.3, JADE, 0), (-840, -240, 0.5, 1.2, JADE, 0), (860, -230, 2.7, 1.2, GOLD, 0.3), (-300, 730, 1.4, 1.1, GOLD, 0)):
        seal(w, x, z, t, k, c, roll=r)
    seal(w, -190, -760, 1.15, 2.5, RUBY, up=70, fish=True)
    seal(w, 330, -660, 1.9, 2.0, RUBY, up=20)


def rocks(w):
    """By the third rock."""
    w.part = "rock"
    r = np.random.default_rng(6)
    for x, z, big in ((-445, 590, 60), (420, 640, 66), (-690, 190, 80), (700, 200, 74), (560, -420, 84), (-540, -430, 76)):
        c = np.array([x, beach(x, z) + big * 0.35, z], float)
        ball(w, c, big, W.unit(UP + X * 0.2), W.BLUE, 40, 20, tall=0.75)
    w.part = "pebble"
    for d in W.fibonacci(1150):
        if d[1] > 0:
            continue
        x, z = d[0] * 1030, d[2] * 1030
        c = np.array([x, beach(x, z), z])
        if 545 < np.linalg.norm(c) < 1112 and z > -520:
            n = W.unit(UP + r.normal(0, 0.16, 3))
            w.plate(c, n, W.unit(r.normal(0, 1, 3) * np.array([1, 0, 1])), (52, 24, 62), W.BLUE if r.random() < 0.90 else GOLD)
    w.part = "crab"
    c = np.array([-120.0, beach(0, 800) + 26, 800.0])
    w.ring(c, UP, 19, 24, 24, 9, RUBY, face="axis")
    for e in (-1, 1):
        for q in range(3):
            limb(w, [c + X * 26 * e + Z * (q - 1) * 16, c + X * 50 * e + Z * (q - 1) * 26 + UP * 14, c + X * 66 * e + Z * (q - 1) * 32 - UP * 18], 7, RUBY, 20)
        limb(w, [c + X * 24 * e + Z * 26, c + X * 40 * e + Z * 56, c + X * 22 * e + Z * 74 + UP * 10], 12, RUBY, 20)


def tide(w):
    """The sea has come up to the second rock."""
    w.part = "wave"
    for j in range(9):
        z = -430.0 - 62 * j
        for q in range(-15, 16):
            x = q * 62.0
            y = GROUND - 26 + 9 * j + 26 * math.sin(0.9 * j + 0.004 * x) + 14 * math.sin(0.013 * x + j)
            c = np.array([x, y, z])
            if 560 < np.linalg.norm(c) < 1100:
                w.plate(c, W.unit(UP + Z * 0.55 * math.cos(0.9 * j + 0.004 * x)), X, (60, 14, 58), JADE if j % 3 else W.BLUE)
    w.part = "arch"                                                  # the sea, and the light in it
    for j, r in enumerate((300, 252, 206)):
        n = 21 - 3 * j
        for k in range(n):
            b = math.pi * (k + 0.5) / n
            c = np.array([r * 1.15 * math.cos(b), -330 + r * 1.5 * math.sin(b), -940.0 - 26 * j])
            w.plate(c, Z, W.unit(np.array([-1.15 * math.sin(b), 1.5 * math.cos(b), 0])), (46, 34, math.pi * r * 1.32 / n * 0.92), GOLD)


def ribs(w):
    """Like the inside of a whale."""
    w.part = "rib"
    for i, z in enumerate(np.linspace(-760, 620, 8)):
        R = math.sqrt(1085.0 ** 2 - z * z)
        pts = []
        for b in np.linspace(-0.40, math.pi + 0.40, 48):
            sway = 40 * math.sin(5 * b + i * 1.3)
            pts.append(np.array([(R - 26) * math.cos(b), (R - 26) * math.sin(b), z + sway]))
        w.rod(pts, 60 + 16 * (i % 2), 50, 66, (W.BLUE, RUBY, W.BLUE, JADE)[i % 4], normal=lambda q: -W.unit(q * np.array([1, 1, 0.01])), taper=lambda t: 0.75 + 0.5 * math.sin(math.pi * t))
    w.part = "weed"
    for k in range(26):
        e = -1 if k % 2 else 1
        z = -640 + 50 * k
        a = np.array([e * (930 - 0.00045 * z * z), 60 + 90 * math.sin(k * 2.3), z])
        if abs(z) > 560 and z > 0:
            continue
        pts = [a + UP * -34 * q + X * e * -14 * math.sin(0.8 * q + k) + Z * 12 * math.sin(0.6 * q + 2 * k) for q in range(9)]
        w.rod(pts, 27, 11, 46, JADE if k % 3 else GOLD, normal=lambda q: W.unit(q), taper=lambda t: 1.15 - 0.6 * t)


def core(w):
    """It has got whiskers down to here."""
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e, 0.17, [(20, RUBY, 38), (0.135 * 480 - 4, JADE, 30)])
    s = np.cross(UP, FACE)
    w.part = "muzzle"
    for e in (-1, 1):
        c, o = spot(FACE, 0.13 * e, -0.14, 494)
        for r in (0.26, 0.62, 0.98):
            n = max(5, int(17 * r))
            for k in range(n):
                a = math.tau * k / n
                q = c + (s * math.cos(a) + UP * math.sin(a)) * 68 * r
                q = W.unit(q) * (498 + 22 * (1 - r))
                w.plate(q, W.unit(q), UP, (24, 22, 24), GOLD)
    w.part = "snout"
    arc(w, FACE, UP, [(-0.10, 0.03), (0.0, -0.01), (0.10, 0.03)], 44, 26, RUBY, lift=506)
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(4):
            arc(w, FACE, UP, [((0.26 + 0.12 * t) * e, -0.08 - 0.06 * q - (0.018 + 0.014 * q) * t * t) for t in np.linspace(0, 5, 7)], 12, 14, W.BLUE if q % 2 else GOLD, lift=500)
    w.part = "spot"
    r = np.random.default_rng(9)
    for k in range(46):
        a, q = r.uniform(0, math.tau), r.uniform(0.62, 1.7)
        d = W.unit(FACE * math.cos(q) + (s * math.cos(a) + UP * math.sin(a)) * math.sin(q))
        if d @ UP > -0.35:
            w.ring(d * 482, d, 15 + 9 * r.random(), 17, 16, 6, RUBY)


def build(w):
    core(w)
    family(w)
    rocks(w)
    tide(w)
    ribs(w)
    w.part = "cave"
    skin(w, lambda d: W.BLUE, bump=lambda d: 14 * math.sin(9 * d[2]), count=2500, hole=lambda d: d @ Z > 0.80 or (d @ -Z > 0.90 and d[1] > -0.4))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "snout", "muzzle", "whisker", "spot", "fish", "nose", "seal", "flipper", "crab", "rock", "wave", "arch", "weed", "rib")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Kites", "cytoplasm": ("Rockpool", "streams"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Seal", "element": "Mass", "count": 4},
    {"species": "Gull", "element": "Time", "count": 4},
    {"species": "Crab", "element": "Charge", "count": 4},
    {"species": "Penguin", "element": "Space", "count": 3},
]
HIVES = []
