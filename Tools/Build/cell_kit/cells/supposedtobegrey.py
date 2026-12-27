"""A cave in a cliff with a submarine in it, and the wrong tin of paint."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, hull, line

KEY = "supposedtobegrey"
SEED = 4519
NAME = "It Was Supposed to Be Grey"
DESCRIPTION = "You need a good deal of paint to do a submarine. They had half enough red, and they had half enough white. So they put them both in the bath, and stirred it with an oar, and thought that it would probably dry darker. It has not dried darker. She is hiding in a cave under a cliff until it gets dark or somebody finds some grey. She is a hundred paces long. She has got washing out from one end of her to the other, because it was a nice morning, and there are sixty pairs of socks. There is a hen on the periscope. The cook is fishing off the back. The core is the big mine that she came in here to get away from. It followed her in. It has been bobbing about in the doorway with its horns out ever since, and nobody has liked to say anything to it. The boy did its horns with what was left in the bath."
ORIGIN = {
    "maker": "half a tin of red, half a tin of white and a cave in a cliff",
    "today": "if you have not got enough of anything then use all of it",
    "needs": "a sea cave with a long violet submarine lying in it all down one side with her tower and two rails, a line of washing from end to end with sixty socks, a hen on the periscope, sailors on ladders with long brushes, a bath of paint with an oar in it, a man fishing off the back, waves of green water in sheets, a stone quay with bollards and barrels, sea birds sitting along a ledge, and a huge round mine in the middle with horns all over it and a chain",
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


def mine(w):
    """Nobody has liked to say anything to it."""
    w.part = "shell"
    rows = 23
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        m = max(6, int(math.tau * math.cos(la) * 496 / 82))
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / m)
            if abs(la) < 0.09:
                continue
            w.plate(d * 496, d, np.cross(UP, d) + 1e-3 * X, (62, 15, 75), JADE if i % 4 in (1, 2) else W.BLUE)
    w.part = "belt"
    for j in range(2):
        for k in range(42):
            d = at(0.045 * (2 * j - 1), math.tau * (k + 0.5 * j) / 42)
            w.plate(d * 512, d, np.cross(UP, d), (40, 26, 68), GOLD)
    w.part = "rivet"
    for k in range(42):
        for e in (-1, 1):
            d = at(0.15 * e, math.tau * k / 42)
            w.plate(d * 512, d, UP, (17, 15, 17), GOLD)
    w.part = "spike"
    for i, d in enumerate([spot(FACE, x, y, 1)[0] for x, y in ((0, 0.42), (0.62, 0.36), (-0.62, 0.36), (0.34, -0.40), (-0.34, -0.40), (0.95, -0.36), (-0.95, -0.36), (0.33, 0.92), (-0.33, 0.92), (0, -0.92))] + [q for q in W.fibonacci(28) if q @ FACE < 0.15]):
        a, b = W.tangent_pair(d)
        w.ring(d * 506, d, 50, 32, 24, 9, W.BLUE)
        w.ring(d * 540, d, 34, 40, 20, 7, RUBY)
        w.ring(d * 580, d, 25, 36, 20, 6, RUBY)
        w.plate(d * 606, a, d, (30, 30, 24), GOLD)
    w.part = "chain"
    for q in range(12):
        c = UP * (-545 - 42 * q)
        n = X if q % 2 else Z
        for g in range(8):
            t = math.tau * g / 8
            o = UP * math.cos(t) * 34 + np.cross(UP, n) * math.sin(t) * 20
            w.plate(c + o, n, np.cross(n, W.unit(o)), (11, 13, 23), GOLD if q % 3 else W.BLUE)


def hull(t):
    """Middle line of the ship: down the left side and round the back."""
    a = 1.02 - 2.55 * t
    return on_(a, -300 + 14 * math.sin(3 * t), 800)


def boat(w):
    """It has not dried darker."""
    n = 40
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a, b = hull(t0), hull(t1)
        f = W.unit(b - a)
        o = np.cross(f, UP)
        s = W.unit(o)
        u = np.cross(s, f)
        c = (a + b) / 2
        r_ = 104 * min(1, 0.22 + 2.6 * (t0 + 0.012), 0.10 + 3.0 * (1 - t0))
        w.part = "hull"
        m = 10
        for k in range(m):
            g = math.tau * (k + 0.5) / m
            d = u * math.cos(g) + s * math.sin(g)
            w.plate(c + d * r_, d, f, (math.tau * r_ / m * 0.92, 15, np.linalg.norm(b - a) * 0.93), W.BLUE if d @ u < -0.8 else RUBY)
        if 5 < i < 34:
            w.part = "deck"
            w.plate(c + u * (r_ + 14), u, f, (74, 12, np.linalg.norm(b - a) * 0.9), GOLD)
            if i % 3 == 0:
                for e in (-1, 1):
                    w.plate(c + u * (r_ + 44) + s * 44 * e, s, u, (8, 8, 52), JADE)
        if 14 <= i <= 18:                                            # her tower
            w.part = "tower"
            for q in range(3):
                for e in (-1, 1):
                    w.plate(c + u * (r_ + 40 + 48 * q) + s * 42 * e, W.unit(s * e + u * 0.12), f, (45, 14, np.linalg.norm(b - a) * 0.93), RUBY)
            if i in (14, 18):
                for q in range(3):
                    w.plate(c + u * (r_ + 40 + 48 * q) + f * (18 if i == 18 else -18), f, s, (45, 14, 76), RUBY)
        if i in (15, 17):
            w.part = "scope"
            w.rod([c + u * (r_ + 100), c + u * (r_ + 260 + 40 * (i == 15))], 17, 17, 48, JADE, normal=s)
            if i == 15:                                              # a hen on the periscope
                h = c + u * (r_ + 322)
                w.part = "hen"
                w.plate(h, s, W.unit(f + u * 0.3), (42, 34, 50), GOLD)
                w.plate(h + u * 36 + f * 26, s, u, (24, 20, 38), GOLD)
                w.plate(h + u * 62 + f * 28, s, f, (12, 9, 22), RUBY)
                w.plate(h + u * 14 - f * 38, s, W.unit(u - f * 0.4), (26, 12, 50), GOLD)
        if i == 0:
            w.part = "fin"
            for d in (u, -u, s, -s):
                w.plate(a + d * 58, np.cross(d, f), d, (56, 12, 80), JADE)
    w.part = "line"
    P = [hull(t) + UP * (300 - 90 * math.sin(math.pi * ((4 * t) % 1))) for t in np.linspace(0.06, 0.94, 49)]
    w.rod(P, 7, 7, 40, W.BLUE, normal=UP)
    w.part = "washing"                                               # sixty pairs of socks
    for i in range(1, len(P) - 1):
        f = W.unit(P[i + 1] - P[i - 1])
        s = W.unit(np.cross(f, UP))
        t = (GOLD, JADE, RUBY)[(i * 5) % 3]
        if i % 5 == 0:
            w.plate(P[i] - UP * 50, s, UP, (58, 9, 84), t)
            for e in (-1, 1):
                w.plate(P[i] - UP * 26 + f * 40 * e, s, W.unit(f * e - UP * 0.5), (24, 9, 34), t)
        else:
            for e in (-1, 1):
                q = P[i] + f * 9 * e
                w.plate(q - UP * 27, s, UP, (13, 9, 38), t)
                w.plate(q - UP * 50 + f * 8, s, f, (12, 9, 24), t)
    for i, t in enumerate((0.20, 0.62, 0.80)):                       # with long brushes
        c = hull(t)
        o = W.unit(c * np.array([1, 0, 1]))
        q = c - o * 178 - UP * 150
        f = np.cross(UP, o)
        w.part = "ladder"
        for e in (-1, 1):
            w.rod([q + f * 26 * e, q + f * 26 * e + UP * 190 + o * 50], 10, 10, 60, GOLD, normal=f)
        for k in range(6):
            w.plate(q + (UP * 190 + o * 50) * (k + 0.5) / 6, o, f, (9, 9, 44), GOLD)
        person(w, q + UP * 96 - o * 4, UP, o, (JADE, GOLD, JADE)[i], k=1.35, arms=((1.2, 0.8), (0.9, 0.2)))
        w.part = "brush"
        w.plate(q + UP * 222 + o * 58, f, o, (24, 14, 46), RUBY)


def cave(w):
    w.part = "water"
    for j, z in enumerate((-860, -640, -420, -190, 60)):
        half = math.sqrt(1080 ** 2 - z * z)
        n = int(2 * half / 70)
        for i in range(n):
            x = -half + 70 * (i + 0.5)
            y = -560 + 30 * math.sin(x * 0.012 + 1.3 * j) - 20 * j
            if x * x + y * y + z * z > 1080 ** 2:
                continue
            w.plate(np.array([x, y, z]), W.unit(Z + UP * 0.35), W.unit(X + UP * 0.36 * math.cos(x * 0.012 + 1.3 * j)), (58, 13, 65), JADE if j % 2 else W.BLUE)
    c0 = lambda a: on_(a, -470, 830)
    for k in range(17):                                              # a stone quay
        a = 2.05 + 1.75 * k / 16
        o, tan = on_(a, 0, 1), np.cross(UP, on_(a, 0, 1))
        w.part = "quay"
        for q in range(3):
            w.plate(on_(a, -470 - 60 * q, 760), o, tan, (55, 30, 86), W.BLUE)
        w.plate(on_(a, -436, 860), UP, o, (92, 20, 200), W.BLUE)
        if k % 4 == 1:
            w.part = "bollard"
            w.ring(on_(a, -406, 790), UP, 19, 44, 14, 7, RUBY)
            w.ring(on_(a, -378, 790), UP, 26, 14, 16, 7, RUBY)
        if k % 5 == 3:
            w.part = "barrel"
            b = on_(a, -390, 880)
            for q, R in enumerate((30, 37, 30)):
                w.ring(b + UP * 28 * (q - 0.0), UP, R, 25, 12, 9, (GOLD, RUBY, GOLD)[q])
    b = on_(2.42, -400, 800)                                         # a bath of paint with an oar in it
    p, f, u, s = loose(b, UP, W.unit(np.cross(UP, on_(2.42, 0, 1))))
    w.part = "bath"
    for q in range(3):
        for k in range(14):
            g = math.tau * k / 14
            o = f * math.cos(g) * 1.6 + s * math.sin(g)
            R = 40 + 7 * q
            w.plate(p(0, 8 + 23 * q) + o * R, W.unit(o - u * 0.25), np.cross(u, W.unit(f * math.cos(g) + s * math.sin(g) * 1.6)), (22, 11, math.tau * R * 1.3 / 14 * 0.86), GOLD)
    for k in range(9):
        g, R = 2.39996 * k, 13 * math.sqrt(k + 0.5)
        w.plate(p(R * 1.5 * math.cos(g), 60, R * math.sin(g)), u, f, (20, 8, 28), RUBY)
    w.rod([p(20, 40, 6), p(-60, 190, 24)], 12, 12, 48, JADE, normal=s)
    c = hull(0.955) + UP * 90                                        # fishing off the back
    o = W.unit(hull(0.99) - hull(0.9))
    person(w, c, UP, o, JADE, k=1.4, arms=((1.0, 0.4), (1.0, 0.4)))
    w.part = "rod"
    w.rod([c + UP * 92 + o * 40, c + UP * 170 + o * 150, c + UP * 190 + o * 230], 8, 8, 50, GOLD, normal=UP)
    w.rod([c + UP * 186 + o * 232, c - UP * 140 + o * 240], 5, 6, 60, W.BLUE, normal=o)
    w.part = "bird"                                                  # sitting along a ledge
    for i in range(24):
        a = math.tau * (i + 0.5) / 24
        if math.sin(a) > 0.78:
            continue
        o, tan = on_(a, 0, 1), np.cross(UP, on_(a, 0, 1))
        y = 380 + 60 * math.sin(2 * a)
        w.part = "ledge"
        w.plate(on_(a, y - 34, 990), UP, tan, (110, 18, math.tau * 990 / 24 * 0.92), W.BLUE)
        w.part = "bird"
        for e in (-1, 1):
            if (i + e) % 7 == 0:
                continue
            c = on_(a, y, 955) + tan * 62 * e
            w.plate(c + UP * 4, tan, W.unit(UP - o * 0.25), (30, 26, 54), GOLD if (i + e) % 3 else JADE)
            w.plate(c + UP * 40 - o * 10, tan, o, (20, 18, 25), GOLD)
            w.plate(c + UP * 38 - o * 34, tan, o, (8, 8, 22), RUBY)


def build(w):
    mine(w)
    boat(w)
    cave(w)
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
    Q.first(w, "shell", "belt", "rivet", "spike", "chain", "hull", "deck", "tower", "scope", "hen", "fin", "line", "washing", "ladder", "brush", "water", "bollard", "barrel", "bath", "rod", "bird")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Divingbell", "membrane": "Girders", "cytoplasm": ("Studio", "streams"), "sky": "Portholes"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Gull", "element": "Mass", "count": 4},
    {"species": "Flyingfish", "element": "Time", "count": 4},
    {"species": "Harlequin", "element": "Charge", "count": 4},
    {"species": "Crab", "element": "Space", "count": 4},
]
HIVES = []
