"""The dark place on top of a cathedral's ceiling, which is mostly trees."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "notsupposedtosee"
SEED = 4583
NAME = "Nobody Was Supposed to See This Bit"
DESCRIPTION = "Down there it is all gold and singing. Up here is the other side of it. It took two hundred and twelve oak trees, and somebody had gone round the wood and picked every one, for its bend. They are all still up here, and they still creak in the spring when the other oaks are putting their leaves out. The stone humps on the floor are the ceiling. You may walk in the dips. The carpenters have left a wheel, as big as a mill, which they walked in to pull the stones up, and nobody could get it down again afterwards. It is a very good wheel. One of them cut his name, and one of them cut his foot, all the way round with a knife, to show how big it was. One of them cut a very rude face of the bishop. The core is the great bell. It lives at one end, and it is asleep, with its mouth open. The jackdaws have left some sticks in it. It has let them think that it has not noticed."
ORIGIN = {
    "maker": "two hundred and twelve oak trees and some carpenters",
    "today": "if you have done something well then it does not matter if nobody sees it",
    "needs": "great curved ribs of oak crossing overhead like the inside of a ship upside down, with braces and pegs, round humps of stone for a floor like eggs in a box, a huge wooden walking wheel with a rope and a hook, a row of jackdaws on a beam, bundles of sticks, a carved face with its tongue out, a carved foot, a carpenter's saw and mallet and dinner left on a plank, small round windows with light coming through in bars, bats, and an enormous bell in the middle with bands of letters and a clapper",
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


def bell(w):
    """It is asleep, with its mouth open."""
    prof = [(-478, 0.86), (-430, 0.90), (-360, 0.93)]
    w.part = "bronze"
    for i in range(27):
        la = -1.05 + (math.pi / 2 + 1.05) * (i + 0.5) / 27
        R = 497 + 44 * max(0, (-0.62 - la) / 0.43)
        m = max(6, int(math.tau * math.cos(la) * 497 / 72))
        band = la > 0.52 and la < 0.80 or -0.80 < la < -0.62
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / m)
            w.plate(d * R, d, np.cross(UP, d) + 1e-3 * X, (47, 16, 65), W.BLUE if band else GOLD)
    w.part = "lipring"
    for q, (y, R) in enumerate(((-486, 300), (-478, 352))):
        w.ring(UP * y, UP, R, 34, 40, int(math.tau * R / 56), RUBY)
    w.part = "letter"
    for j, la in enumerate((0.66, -0.71)):
        m = 26 if j == 0 else 28
        for k in range(m):
            a = math.tau * k / m
            d = at(la, a)
            s = np.cross(UP, d)
            s = W.unit(s)
            v = np.cross(d, s)
            c = d * 519
            for q in ((-13, 0, 1), (13, 0, 1), (0, 20, 0), (0, -2, 0), (0, -22, 0)):
                if (k * 7 + q[0] + q[1] * 3 + j) % 4 == 1:
                    continue
                w.plate(c + s * q[0] + v * q[1], d, v if q[2] else s, (7, 14, 46 if q[2] else 19), RUBY)
    w.part = "face"                                                  # a small sun with its eyes shut
    p, n = spot(FACE, 0, -0.02, 526)
    s = np.cross(UP, n)
    w.ring(p, n, 118, 16, 19, 22, RUBY)
    for e in (-1, 1):
        w.rod([p + s * (46 * e - 27) + UP * 26, p + s * 46 * e + UP * 9, p + s * (46 * e + 27) + UP * 26], 13, 16, 27, RUBY, normal=n)
    w.ring(p - UP * 46, n, 21, 18, 11, 9, RUBY)
    w.part = "clapper"
    w.rod([UP * -440, UP * -640], 38, 38, 50, JADE, normal=X)
    for q, (y, R) in enumerate(((-664, 44), (-700, 58), (-736, 40))):
        w.ring(UP * y, UP, R, 34, 26, 9, JADE)
    w.part = "crown"
    for k in range(4):
        o = on_(math.tau * k / 4 + 0.4, 0, 1)
        w.rod([UP * 500 + o * 84, UP * 580 + o * 98, UP * 640 + o * 40], 38, 38, 44, RUBY, normal=np.cross(UP, o))


def vault(w):
    """The stone humps on the floor are the ceiling."""
    w.part = "hump"
    n = 0
    for x in range(-3, 4):
        for z in range(-3, 4):
            c = np.array([260.0 * x, 0, 260.0 * z])
            if np.linalg.norm(c) > 880:
                continue
            y0 = -math.sqrt(1080 ** 2 - c @ c * 0.98) + 60
            for q, (R, h) in enumerate(((112, 0), (84, 42), (48, 66))):
                m = int(math.tau * R / 52)
                for k in range(m):
                    a = math.tau * (k + 0.5 * (q % 2)) / m
                    o = on_(a, 0, 1)
                    w.plate(c + UP * (y0 + h) + o * R, W.unit(UP + o * (0.9 - 0.35 * q)), np.cross(UP, o), (43, 14, math.tau * R / m * 0.92), W.BLUE if (x + z) % 2 else JADE)
            n += 1


def oak(w):
    """The inside of a ship upside down."""
    for i in range(9):
        z = -840 + 200 * i
        half = math.sqrt(max(0, 1070 ** 2 - z * z))
        if z > 700:
            continue
        t = GOLD if i % 2 else RUBY
        w.part = "rib"
        for e in (-1, 1):
            pts = [np.array([e * half * math.cos(g), half * math.sin(g), z]) for g in np.linspace(-0.30, 1.52, 11)]
            w.rod(pts, 64, 46, 92, t, normal=Z)
            for g0, g1 in ((0.30, 0.85), (0.80, 1.30)):              # braces
                a = np.array([e * half * math.cos(g0), half * math.sin(g0), z])
                b = np.array([e * half * math.cos(g1), half * math.sin(g1), z])
                m = (a + b) / 2 * 0.86
                w.rod([a * 0.95, m, b * 0.95], 34, 30, 66, JADE, normal=Z)
        y = half * 0.80
        x = math.sqrt(max(0, half ** 2 - y * y)) - 40
        if y > 560:
            w.rod([np.array([-x, y, z]), np.array([x, y, z])], 48, 40, 88, t, normal=Z)
            w.part = "peg"
            for e in (-1, 1):
                w.plate(np.array([e * (x - 26), y, z + 38]), Z, UP, (20, 26, 20), JADE)
    w.part = "long"
    for g in (0.05, 0.52, 1.02, math.pi - 0.05, math.pi - 0.52, math.pi - 1.02):
        pts = []
        for z in np.linspace(-800, 640, 17):
            R = math.sqrt(1010 ** 2 - z * z)
            pts.append(np.array([R * math.cos(g), R * math.sin(g), z]))
        w.rod(pts, 40, 34, 90, W.BLUE, normal=lambda q: W.unit(q))


def left(w):
    c = np.array([-560.0, -90.0, 330.0])                             # a wheel as big as a mill
    n = W.unit(np.array([0.80, 0.0, 0.60]))
    a = W.unit(np.cross(UP, n))
    for e in (-1, 1):
        w.part = "wheel"
        w.ring(c + n * 64 * e, n, 250, 30, 32, 30, GOLD)
        for k in range(4):
            g = math.pi * k / 4 + 0.2
            o = a * math.cos(g) + UP * math.sin(g)
            for z in (-1, 1):
                w.rod([c + n * 64 * e + o * 46 * z, c + n * 64 * e + o * 230 * z], 24, 20, 62, RUBY, normal=n)
    w.part = "tread"
    for k in range(34):
        g = math.tau * k / 34
        o = a * math.cos(g) + UP * math.sin(g)
        w.plate(c + o * 270, o, n, (41, 12, 132), JADE if k % 2 else W.BLUE)
    w.part = "rope"
    w.rod([c - n * 120, c + n * 120], 44, 44, 60, RUBY, normal=UP)
    w.rod([c + n * 130 + UP * 20, c + n * 190 + UP * 400, c + n * 330 + UP * 380, c + n * 330 - UP * 130], 13, 13, 58, W.BLUE, normal=a)
    h = c + n * 330 - UP * 140
    w.rod([h, h - UP * 40, h - UP * 66 + a * 24, h - UP * 40 + a * 46], 15, 15, 26, JADE, normal=n)
    w.part = "bird"                                                  # a row of jackdaws on a beam
    A, B = np.array([200.0, 420.0, 640.0]), np.array([760.0, 400.0, 340.0])
    w.rod([A, B], 34, 34, 90, GOLD, normal=UP)
    f = W.unit(np.cross(B - A, UP))
    f = f if f @ Z > 0 else -f
    for i in range(8):
        p = A + (B - A) * (i + 0.6) / 8.2 + UP * 48
        s = W.unit(B - A)
        w.plate(p, s, W.unit(UP - f * -0.35), (32, 30, 58), RUBY if i % 3 else JADE)
        w.plate(p + UP * 40 + f * 20, s, W.unit(f + s * 0.8 * (-1) ** i), (25, 23, 30), RUBY if i % 3 else JADE)
        w.plate(p + UP * 38 + W.unit(f + s * 0.8 * (-1) ** i) * 46, s, W.unit(f + s * 0.8 * (-1) ** i), (8, 9, 22), GOLD)
        w.plate(p - UP * 40 - f * 26, s, W.unit(-UP - f * 0.5), (17, 9, 50), RUBY if i % 3 else JADE)
    p, f, u, s = loose(np.array([330.0, -560.0, 720.0]), W.unit(np.array([0, 0.9, 0.44])), np.array([-1.0, 0, 0.1]))
    w.part = "plank"                                                 # saw and mallet and dinner
    for z in (-1, 0, 1):
        for x in (-1, 0, 1):
            w.plate(p(108 * x, 0, 44 * z), u, f, (41, 15, 102), W.BLUE)
    w.part = "tool"
    for q in range(6):
        w.plate(p(-130 + 27 * q, 15, -44 + 2 * q), u, f, (46 - 4 * q, 7, 24), JADE)
        w.plate(p(-130 + 27 * q, 15, -44 + 2 * q + 27 - 2 * q), u, s, (11, 7, 11), JADE)
    w.ring(p(-172, 17, -44), u, 21, 9, 13, 8, RUBY)
    w.rod([p(40, 22, 30), p(120, 22, 40)], 13, 13, 30, GOLD, normal=u)
    w.plate(p(20, 32, 28), u, s, (38, 40, 62), RUBY)
    w.ring(p(100, 16, -40), u, 28, 9, 12, 10, GOLD)
    w.plate(p(100, 24, -40), u, f, (30, 22, 38), RUBY)
    c = np.array([560.0, -190.0, 620.0])                             # a very rude face of the bishop
    n = W.unit(np.array([-0.42, 0.1, 0.9]))
    s = np.cross(UP, n)
    w.part = "carving"
    w.plate(c - n * 14, n, UP, (190, 18, 250), W.BLUE)
    w.ring(c - UP * 14, n, 62, 16, 13, 15, GOLD)
    for e in (-1, 1):
        w.plate(c + s * 24 * e + UP * 4, n, UP, (13, 16, 15), RUBY)
        w.plate(c + s * 34 * e + UP * 84, n, W.unit(UP - s * 0.62 * e), (13, 16, 86), GOLD)
    w.plate(c - UP * 40, n, s, (11, 16, 50), RUBY)
    w.plate(c - UP * 68 + n * 6, n, UP, (25, 16, 46), RUBY)


def light(w):
    """Light coming through in bars."""
    for i, d in enumerate((at(0.42, 0.42), at(0.50, 2.72), at(0.30, 3.9), at(0.34, 5.5), at(0.36, 4.7))):
        w.part = "window"
        w.ring(d * 1070, d, 84, 40, 25, 15, GOLD)
        w.ring(d * 1074, d, 40, 26, 14, 10, RUBY)
        w.part = "ray"
        a, b = W.tangent_pair(d)
        to = W.unit(-d - UP * 0.75)
        for q in range(4):
            g = math.tau * q / 4
            o = (a * math.cos(g) + b * math.sin(g)) * 38
            s0 = d * 1040 + o
            L = 330 + 50 * math.sin(3 * q + i)
            if np.linalg.norm(s0 + to * L) > 610:
                w.rod([s0, s0 + to * L], 18, 8, 84, JADE if q % 2 else W.BLUE, normal=np.cross(to, UP))


def build(w):
    bell(w)
    left(w)
    oak(w)
    vault(w)
    light(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bronze", "lipring", "letter", "face", "clapper", "crown", "hump", "rib", "peg", "wheel", "tread", "rope", "bird", "tool", "carving", "window", "ray")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Beads", "cytoplasm": ("Carpentry", "streams"), "sky": "Attic"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Longhorn", "element": "Space", "count": 4},
]
HIVES = []
