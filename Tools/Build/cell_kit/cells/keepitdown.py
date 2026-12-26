"""Underneath a perfectly ordinary field."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "keepitdown"
SEED = 4001
NAME = "Twenty Thousand of Us, So Keep It Down"
DESCRIPTION = "Up there is a field with a goat in it. That is what the soldiers saw. They rode about on it for a week. They said to each other, there was a town here, you could smell the bread. It was eighteen floors down. Everybody was in it. They had brought the cows. There was a school, and a place for making wine, and a church in the shape of a cross, and a hole all the way down from the top so that you could breathe, and nobody was to drop anything in it. At every corner there was a stone as big as a cartwheel, standing up in a slot, and you could shut it with one finger from the inside, and from the outside you could not shut it, or open it, at all. The baby was the difficulty. The core is the well. It is the only thing in the place that goes the whole way up, so it knows about the weather."
ORIGIN = {
    "maker": "some soldiers, a soft hill and a lot of spoons",
    "today": "if everybody is very quiet then there is nobody here",
    "needs": "a whole town cut down into soft rock, with floor under floor of small round rooms, and a lamp and somebody busy in every one, cows in a stable, big stone wheels to shut the doors with, ladders, tunnels that go from one to the next, a church, jars, a field with a goat and soldiers overhead, and a long shaft to breathe through",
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


FLOORS = (-760.0, -575.0, -390.0, -205.0, -20.0, 165.0, 350.0, 535.0)


def on(a, y, R=1040.0):
    r = math.sqrt(max(1.0, R * R - y * y))
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def rooms(w):
    """Everybody was in it."""
    r = np.random.default_rng(21)
    n = 0
    for j, y in enumerate(FLOORS):
        R = math.sqrt(1040.0 ** 2 - y * y)
        m = int(math.tau * R / 292)
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m
            c = on(a, y)
            o = W.unit(c * np.array([1, 0, 1]))
            if W.unit(c) @ Z > 0.80:
                continue
            s = np.cross(UP, o)
            team = (GOLD, RUBY, JADE)[(j * 2 + k) % 3]
            f = c - o * 30
            w.part = "arch"
            for q in range(9):
                b = math.pi * (q + 0.5) / 9
                w.plate(f + s * 84 * math.cos(b) + UP * (4 + 84 * math.sin(b)), o, -s * math.sin(b) + UP * math.cos(b), (25, 54, 27), team)
            for e in (-1, 1):
                w.plate(f + s * 84 * e - UP * 32, o, UP, (25, 54, 58), team)
            w.part = "ledge"
            w.plate(f - UP * 68 - o * 26, UP, s, (120, 15, 190), W.BLUE)
            kind = n % 7
            n += 1
            b = f - UP * 58 - o * 30
            other = JADE if team != JADE else GOLD
            if kind in (0, 3, 5):
                person(w, b + s * 18, UP, W.unit(-o + s * r.uniform(-0.8, 0.8)), other, k=0.95, arms=((0.8, r.uniform(-0.5, 0.9)), (0.7, r.uniform(-0.5, 0.6))))
            if kind == 1:                                            # they had brought the cows
                w.part = "cow"
                limb(w, [b - s * 34 + UP * 42, b + s * 26 + UP * 44], 22, other, 20)
                ball(w, b + s * 52 + UP * 58, 15, UP, other, 13, 8)
                for e in (-1, 1):
                    w.rod([b + s * 28 * e + UP * 24, b + s * 28 * e], 13, 13, 24, other, normal=o)
                    w.rod([b + s * 50 + UP * 72 - o * 8 * e, b + s * 48 + UP * 88 - o * 18 * e], 7, 7, 20, W.BLUE, normal=s)
            if kind in (2, 5):
                w.part = "jar"
                for q in (-1, 0, 1) if kind == 2 else (-1,):
                    for h, z in ((13, 15), (24, 34), (20, 52), (11, 66)):
                        w.ring(b + s * 48 * q + UP * z, UP, h * 0.9, 17, 12, 7, other)
            if kind in (0, 4):
                w.part = "lamp"
                g = b - s * 40 + UP * 8
                w.ring(g, UP, 13, 13, 12, 7, W.BLUE)
                w.rod([g + UP * 12, g + UP * 44], 17, 10, 32, GOLD if team != GOLD else RUBY, normal=o, taper=lambda t: 1.1 - 0.8 * t)
            if kind in (4, 6):
                w.part = "wheel"
                g = f - o * 58 + s * (62 if kind == 4 else 0) - UP * 4
                w.ring(g, o, 40, 42, 26, 10, W.BLUE, face="axis")
                w.ring(g, o, 14, 15, 28, 6, other, face="axis")


def ways(w):
    """Tunnels, from one to the next."""
    w.part = "stair"
    r = np.random.default_rng(2)
    for i in range(16):
        j = i % 7
        a = 0.25 + 0.393 * i + 1.9
        lo, hi = FLOORS[j] - 60, FLOORS[j + 1] - 62
        p, q = on(a, lo, 985), on(a + 0.30 * (1 if i % 2 else -1), hi, 985)
        if max(W.unit(p) @ Z, W.unit(q) @ Z) > 0.80:
            continue
        o = W.unit((p + q) / 2)
        d = W.unit(q - p)
        s = W.unit(np.cross(d, o))
        for e in (-1, 1):
            w.rod([p + s * 21 * e, q + s * 21 * e], 12, 12, 60, GOLD, normal=o)
        for t in np.linspace(0.1, 0.9, 7):
            w.plate(p + (q - p) * t, o, s, (12, 13, 34), GOLD)


def field(w):
    """A field with a goat in it."""
    w.part = "field"
    for ix in range(-7, 8):
        for iz in range(-7, 8):
            c = np.array([ix * 88.0, 800 + 12 * math.sin(ix + 0.7 * iz), iz * 88.0])
            if math.hypot(c[0], c[2]) > 150 and np.linalg.norm(c) < 1085:
                w.plate(c, UP, X, (82, 16, 82), JADE)
    w.part = "goat"
    p0, f, u, s = loose(np.array([-250.0, 812.0, 300.0]), UP, W.unit(np.array([0.9, 0, 0.3])))
    p = lambda a, b, d=0.0: p0(a * 1.35, b * 1.35, d * 1.35)
    limb(w, [p(-32, 44), p(30, 46)], 27, W.BLUE, 26)
    ball(w, p(52, 72), 19, u, W.BLUE, 16, 9)
    for e in (-1, 1):
        w.rod([p(48, 86, 8 * e), p(34, 112, 14 * e), p(16, 116, 18 * e)], 10, 10, 22, GOLD, normal=f)
        for a in (-26, 24):
            w.rod([p(a, 26, 12 * e), p(a, 0, 12 * e)], 11, 11, 32, W.BLUE, normal=f)
    w.part = "soldier"
    for x, z, t in ((250.0, 330.0, RUBY), (380.0, 150.0, RUBY), (-420.0, -60.0, RUBY)):
        person(w, np.array([x, 812.0, z]), UP, W.unit(np.array([-x, 0, 100.0])), t, k=1.25, arms=((0.8, 0.8), (0.4, -0.6)))
        w.part = "spear"
        w.rod([np.array([x + 26, 812.0, z + 36]), np.array([x + 26, 985.0, z + 36])], 9, 9, 42, GOLD, normal=Z)


def well(w):
    """It is the only thing in the place that goes the whole way up."""
    w.part = "wellstone"
    for j in range(-4, 5):
        la = 0.205 * j
        w.ring(UP * 480 * math.sin(la), UP, 480 * math.cos(la), 76, 22 + 9 * (j % 2), 38 if abs(j) < 3 else 32, (RUBY if j in (-4, 4) else GOLD) if j % 2 == 0 and abs(j) > 1 else (JADE if j == 0 else W.BLUE))
    w.part = "shaft"
    for y in range(520, 860, 56):
        w.ring(UP * y, UP, 118, 60, 50, 11, RUBY if (y // 56) % 2 else W.BLUE)
    w.part = "bucket"
    w.rod([UP * 505 + Z * 160, UP * 505 - Z * 160], 20, 20, 60, GOLD, normal=UP)
    c = FACE * 560 + UP * 40
    w.rod([UP * 500 + Z * 150, c + UP * 80], 11, 11, 60, JADE, normal=X)
    for q in range(3):
        w.ring(c + UP * (18 - 28 * q), UP, 40 - 4 * q, 27, 13, 10, GOLD if q % 2 else RUBY)


def build(w):
    well(w)
    rooms(w)
    ways(w)
    field(w)
    w.part = "rock"
    skin(w, lambda d: W.BLUE, count=2150, size=(86, 16, 92), rough=0.07, base=1142)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wellstone", "bucket", "cow", "lamp", "wheel", "jar", "stair", "arch", "goat", "soldier", "spear", "field", "shaft")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Columns", "cytoplasm": ("Grain", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
