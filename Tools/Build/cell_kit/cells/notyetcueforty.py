"""The place under the stage of a theatre, where the wizard is standing on a small square of wood."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, hull, line

KEY = "notyetcueforty"
SEED = 3533
NAME = "Wait for the Green Light"
DESCRIPTION = "It is very dark and it smells of paint. You can hear them all up there, stamping, and somebody has got the hiccups. This is where things come from. The wizard comes from here, and the beanstalk, and the sea. The sea is on those rollers, and it takes four people to do a storm. The core is the wizard. He is standing on a square of wood with a big weight on the other end of the rope, and when the green light goes on they will all let go, and he will be in front of nine hundred people with his arms up, in a bang. He has done it a hundred times. He has got his arms in now, because of his cousin. The light is red. It has been red for a long time. He has just thought, is it the green one or is it the red one? Somebody has left a sandwich on the thunder."
ORIGIN = {
    "maker": "a big room above, a big room below, and somebody who liked surprises",
    "today": "there is always somebody underneath, holding the rope",
    "needs": "wooden frames and wheels and drums with ropes on them all round, long blue rollers that make waves, a square of light coming down through a hole in the boards overhead, rows of feet, a red lamp and a green lamp, and a beanstalk folded up in a corner",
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


STAGE, LOW, SIDE = 560.0, -500.0, 720.0


def boards(w):
    # This is where things come from.
    for ix in range(-12, 13):
        for iz in range(-10, 9):
            x, z = ix * 78.0, iz * 104.0 + 52 * (ix % 2)
            p = np.array([x, STAGE + 40, z])
            if np.linalg.norm(p) > 1120 or W.unit(p) @ Z > 0.84 or (abs(x) < 170 and abs(z) < 190):
                continue
            w.part = "boards"
            w.plate(p, UP, Z, (73, 16, 98), W.BLUE if (ix * 3 + iz) % 11 else GOLD)
    w.part = "trap"
    for k in range(4):
        o = (X, Z, -X, -Z)[k]
        s = (Z, X, Z, X)[k]
        for a in range(-2, 3):
            w.plate(o * 184 + s * 74 * a + UP * (STAGE + 10), o, s, (54, 22, 69), JADE)
    w.part = "beam"
    for z in (-760, -430, 430, 700):
        w.rod([np.array([-SIDE, STAGE - 6, z + 0.0]), np.array([SIDE, STAGE - 6, z + 0.0])], 54, 40, 98, RUBY, normal=UP)
    w.part = "feet"
    for i, (x, z) in enumerate(((-470, 560), (-330, 540), (330, 560), (480, 540), (-560, 100), (560, 60), (-400, -240), (430, -260))):
        for e in (-1, 1):
            hull(w, np.array([x + 30.0 * e, STAGE + 86, z + 0.0]), Z, UP, [(-50, 22, 20, 0), (0, 22, 22, 0), (54, 12, 15, -8)], (GOLD, JADE, RUBY)[i % 3], 28, 10)
            limb(w, [np.array([x + 30.0 * e, STAGE + 110, z - 30.0]), np.array([x + 30.0 * e, min(760.0, STAGE + 250), z - 30.0])], 19, (GOLD, JADE, RUBY)[i % 3], 34)


def drum(w, c, axis, r, wide, coat, rim):
    # It takes four people to do a storm.
    u, v = W.tangent_pair(axis)
    w.part = "drum"
    n = max(10, int(math.tau * r / 44))
    m = max(1, int(wide / 62))
    for j in range(m):
        w.ring(c + axis * wide * ((j + 0.5) / m - 0.5), axis, r, wide / m * 0.92, 13, n, coat if j % 2 == 0 else W.BLUE, fill=0.92)
    w.part = "wheel"
    for e in (-1, 1):
        q = c + axis * e * (wide / 2 + 24)
        w.ring(q, axis, r * 1.55, 26, 24, int(n * 1.3), rim, fill=0.92)
        for k in range(6):
            f = math.tau * k / 6
            o = u * math.cos(f) + v * math.sin(f)
            w.rod([q + o * 14, q + o * r * 1.45], 17, 15, 48, rim, normal=axis)


def works(w):
    for x, y, z, r, wide, a, b in ((-600, 250, 300, 74, 230, GOLD, RUBY), (610, 230, 280, 74, 230, GOLD, RUBY), (-660, 210, -260, 84, 240, GOLD, JADE), (660, 230, -280, 84, 240, GOLD, JADE), (0, 260, -790, 90, 330, RUBY, GOLD)):
        c = np.array([x, y, z], float)
        drum(w, c, X if x == 0 else Z, r, wide, a, b)
        w.part = "rope"
        for e in (-1, 1):
            top = c + (X if x == 0 else Z) * 60 * e
            w.rod([top + UP * r, np.array([top[0], STAGE - 40, top[2]])], 9, 9, 60, W.BLUE, normal=Z if x == 0 else X)
    w.part = "post"
    for x in (-SIDE, -430, 430, SIDE):
        for z in (-690, -90, 470):
            q = [np.array([x, y, z + 0.0]) for y in np.linspace(LOW, STAGE - 40, 12)]
            q = [p for p in q if np.linalg.norm(p) < 1110 and W.unit(p) @ Z < 0.80 and np.linalg.norm(p) > 500]
            if len(q) > 5:
                w.rod(q, 42, 42, 92, W.BLUE, normal=X)


def sea(w):
    # The sea is on those rollers.
    w.part = "sea"
    for j, z in enumerate((640, 520, 400)):
        for x in range(-9, 10):
            if abs(x) < 2:
                continue
            f = x * 0.9 + j * 2.0
            for q in range(5):
                g = math.tau * q / 5
                c = np.array([x * 62.0, LOW + 96 + 24 * math.sin(f), z + 0.0]) + (UP * math.cos(g) + Z * math.sin(g)) * (30 + 9 * math.cos(f))
                if W.unit(c) @ Z < 0.84:
                    w.plate(c, UP * math.cos(g) + Z * math.sin(g), X, (30, 10, 57), JADE if (q + x) % 5 < 3 else W.BLUE)


def rest(w):
    w.part = "lamp"
    for x, team in ((-420, RUBY), (420, JADE)):
        c = np.array([x, 330.0, 560])
        ball(w, c, 46 if team == RUBY else 34, UP, team, 24, 10)
        w.ring(c + Z * 10, Z, 66, 24, 14, 13, GOLD, face="axis")
        w.rod([c + UP * 70, np.array([x, STAGE - 40, 560.0])], 11, 11, 44, W.BLUE, normal=Z)
    w.part = "beanstalk"
    c = np.array([-560.0, LOW + 20, -520])
    pts = [c + np.array([110 * math.cos(1.9 * t), 62 * t, 110 * math.sin(1.9 * t)]) for t in np.arange(0, 11, 0.45)]
    w.rod(pts, 26, 22, 44, JADE, normal=UP)
    for i, p in enumerate(pts[1::2]):
        o = W.unit(np.array([p[0] - c[0], 30.0, p[2] - c[2]]))
        w.plate(p + o * 46, W.unit(UP + o * 0.2), o, (40, 10, 62), JADE)
    w.part = "thunder"                                          # somebody has left a sandwich on the thunder
    for a in range(-3, 4):
        for b in range(3):
            w.plate(np.array([590.0, LOW + 130 + 76 * b, -540 + 62 * a]) + X * 12 * math.sin(a * 2), X, UP, (57, 11, 71), RUBY if b == 1 else W.BLUE)
    w.part = "sandwich"
    q = np.array([588.0, LOW + 330, -540])
    for j, team in enumerate((GOLD, JADE, GOLD)):
        for a in (-1, 1):
            w.plate(q + UP * 20 * j + Z * 32 * a, UP, Z, (74, 15, 58), team)
    w.part = "hand"
    for x, z, t, coat in ((-560, 470, 0.7, JADE), (560, 440, -0.7, JADE), (-330, -520, 1.2, GOLD), (320, -540, -1.2, GOLD)):
        person(w, np.array([x, LOW + 12, z + 0.0]), UP, W.unit(X * t + Z * 0.7), coat, W.BLUE, 2.0, arms=((0.6, 1.9), (0.6, 1.7)))
        w.part = "rope"
        w.rod([np.array([x, LOW + 250, z + 0.0]) + W.unit(X * t + Z * 0.7) * 44, np.array([x, 120.0, z + 0.0]) + W.unit(X * t + Z * 0.7) * 44], 10, 10, 58, W.BLUE, normal=Z)
        w.part = "hand"
    w.part = "ground"
    for ix in range(-10, 11):
        for iz in range(-11, 10):
            p = np.array([ix * 84.0, LOW, iz * 84.0])
            if np.linalg.norm(p) < 1110 and W.unit(p) @ Z < 0.82:
                w.plate(p, UP, Z, (79, 15, 79), W.BLUE)


def build(w):
    w.part = "wizard"
    for j in range(5):
        r = 260 - 54 * j
        w.ring(UP * (404 + 66 * j) - Z * 5 * j * j, UP, r, 64, 15, max(8, int(r / 11)), RUBY, fill=0.93)
    w.part = "eyes"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e, 0.12, ((22, RUBY, 42), (58, W.BLUE, 32), (84, JADE, 22)))
    w.part = "beard"
    for i in range(5):
        for x in range(-3 + i // 2, 4 - i // 2):
            c, o = spot(FACE, 0.15 * x, -0.28 - 0.15 * i, 470 + 8 * i)
            w.plate(c, o, UP, (60, 22, 66), GOLD if (x + i) % 2 else W.BLUE)
    rest(w)
    works(w)
    sea(w)
    boards(w)
    w.part = "side"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.42, hi=0.42, base=1130)
    w.part = "light"
    for x in (-120, 0, 120):
        for z in (-130, 130):
            w.rod([np.array([x, STAGE + 60, z]), np.array([x * 1.1, 800.0, z * 1.1])], 14, 14, 78, GOLD, normal=X, fill=0.8)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d[1] > 0.60 else JADE if d[1] < -0.80 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wizard", "eyes", "lamp", "sandwich", "hand", "beanstalk", "feet", "sea", "wheel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Festmasks", "cytoplasm": ("Pirouette", "layers"), "sky": "Curtainup"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
    {"species": "Raccoon", "element": "Mass", "count": 3},
]
HIVES = []
