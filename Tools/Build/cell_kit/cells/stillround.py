"""A cliff by the sea, on the morning after a storm."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, angle, line

KEY = "stillround"
SEED = 3931
NAME = "Its Eye Was Still Round"
DESCRIPTION = "The dog found it. The dog has never been given any credit. A piece of the cliff had come down in the night, and there was a head in it, as long as a door, and it was smiling. It had two hundred teeth. It had an eye with a ring of little bones round it, like a daisy. The girl was twelve, and she had a hammer, and a bonnet, and nobody at home had any money. She dug for a year. It went on, and on, ribs, and ribs, and paddles made of a hundred pebbles, and some very clever men came down from London in the wrong shoes, and stood in front of it, and said that it was a crocodile. She said that it was not. It is in a museum now. There is a card, and the card has a man's name on it. The core is the eye. It remembers who was looking when it was opened."
ORIGIN = {
    "maker": "a girl, a dog and a hammer",
    "today": "if nobody has seen it before then somebody has to go first",
    "needs": "the inside of a sea cliff in wavy bands, with the whole skeleton of a sea dragon lying round the room, a long smiling beak full of teeth, a ring of little bones round the eye, ribs like a boat, paddles made of pebbles, coiled shells in the rock, a girl in a bonnet with a hammer, and a dog",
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


def way(t):
    """How it lies: out of the head on the left, down round the back of the room, and up again to the tail."""
    a = -0.10 - 3.75 * t
    y = -90 - 330 * math.sin(math.pi * min(1.0, 1.25 * t)) + 620 * max(0.0, t - 0.62)
    r = math.sqrt(870.0 ** 2 - min(y * y, 500 ** 2))
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def bones(w):
    """It went on, and on."""
    n = 46
    P = [way(k / (n - 1)) for k in range(n)]
    for k in range(1, n - 1):
        d = W.unit(P[k + 1] - P[k - 1])
        o = W.unit(P[k])
        s = np.cross(d, o)
        big = 48 * (1 - 0.68 * abs(k / n - 0.28) ** 0.8)
        if P[k] @ Z > 900:
            continue
        w.part = "backbone"
        w.ring(P[k], d, big * 0.72, big * 0.85, 34, 8, GOLD)
        w.rod([P[k] + s * big * 0.9, P[k] + s * (big * 0.9 + 66 * (1 - k / n))], 24, 17, 42, GOLD, normal=o)
        if 3 < k < 23:
            w.part = "rib"
            long = 250 * math.sin(math.pi * min(1.0, (k - 1) / 24)) ** 0.6
            for e in (-1, 1):
                pts = [P[k] - s * (long * t) + o * e * 92 * math.sin(math.pi * min(1, 0.12 + t * 0.80)) for t in np.linspace(0.12, 1, 6)]
                w.rod([q for q in pts if 545 < np.linalg.norm(q) < 1075], 19, 17, long / 6.6, JADE if e > 0 else GOLD, normal=o, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "tail"
    d = W.unit(P[-1] - P[-4])
    o = W.unit(P[-1])
    s = np.cross(d, o)
    for e in (-1, 1):
        w.rod([P[-3] + s * 20 * e, P[-1] + d * 60 + s * 110 * e, P[-1] + d * 90 + s * 230 * e], 62, 18, 58, RUBY, normal=o, taper=lambda t: 1.1 - 0.75 * t)


def paddle(w, c, way_, o, k, team):
    """Made of a hundred pebbles."""
    w.part = "paddle"
    s = np.cross(o, way_)
    for i in range(9):
        m = 6 if 1 < i < 6 else (4 if i < 8 else 3)
        for j in range(m):
            q = c + way_ * (46 + 41 * i) * k + s * ((j - (m - 1) / 2) * 34 + 1.4 * i * i) * k
            if 545 < np.linalg.norm(q) < 1085:
                w.ring(q, o, 9.5 * k, 13 * k, 20, 5, team if (i + j) % 4 else GOLD)


def head(w):
    """As long as a door, and it was smiling."""
    s = np.cross(UP, FACE)
    w.part = "eyering"
    for k in range(17):
        a = math.tau * k / 17
        p, n = spot(FACE, 0.36 * math.cos(a), 0.36 * math.sin(a), 484)
        w.plate(p, W.unit(n + 0.22 * (s * math.cos(a + 1.5) + UP * math.sin(a + 1.5))), W.unit(s * math.cos(a) + UP * math.sin(a)), (62, 22, 112), GOLD)
    w.part = "socket"
    for q, (r, tm) in enumerate(((0.62, RUBY), (0.76, RUBY))):
        n = 30 + 6 * q
        for k in range(n):
            a = math.tau * (k + 0.5 * q) / n
            p, o = spot(FACE, r * math.cos(a), r * math.sin(a), 480)
            w.plate(p, o, W.unit(-s * math.sin(a) + UP * math.cos(a)), (58, 22, 58), tm)
    w.part = "beak"                                                  # out to the left as you come in
    for e, tm in ((1, GOLD), (-1, GOLD)):
        pts = []
        for t in np.linspace(0, 1, 15):
            a = 0.92 - 0.10 * t
            q = np.array([470 + 545 * t, 40 * e - 60 + (92 * e * (1 - t) ** 1.2) + 60 * math.sin(math.pi * t) * -0.6, 300 - 210 * t])
            pts.append(q * max(1.0, 560 / np.linalg.norm(q)))
        w.rod(pts, 74, 40, 50, tm, normal=W.unit(np.array([0.35, 0, 1.0])), taper=lambda t: 1.35 - 0.95 * t)
        w.part = "tooth"
        for i in range(1, 27):
            t = i / 27
            j = min(13, int(t * 14))
            q = pts[j] + (pts[j + 1] - pts[j]) * (t * 14 - j)
            big = 74 * (1.35 - 0.95 * t) / 2
            w.rod([q - UP * e * big, q - UP * e * (big + 34 - 10 * t)], 15, 14, 34, JADE, normal=Z, taper=lambda t: 1.15 - 0.8 * t)
        w.part = "beak"


def finders(w):
    """The dog has never been given any credit."""
    foot = np.array([-560.0, -560.0, 420.0])
    k = 2.3
    fwd = W.unit(np.array([0.75, 0, 0.35]))
    person(w, foot, UP, fwd, RUBY, legs=RUBY, k=k, arms=((0.9, 0.9), (0.7, -0.5)))
    p0, f, u, s = loose(foot, UP, fwd)
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "bonnet"
    for g in np.linspace(-1.9, 1.9, 9):
        w.plate(p(0, 88) + (u * math.cos(g) + s * math.sin(g)) * 22 * k + f * 3 * k, u * math.cos(g) + s * math.sin(g), f, (13 * k, 5 * k, 32 * k), JADE)
    w.part = "skirt"
    w.ring(p(0, 25), u, 19 * k, 34 * k, 8 * k, 10, RUBY)
    w.part = "hammer"
    h = p(38, 95, -13)
    w.rod([h - u * 16 * k, h + u * 34 * k], 6 * k, 6 * k, 25 * k, GOLD, normal=f)
    w.plate(h + u * 38 * k, u, f, (13 * k, 13 * k, 36 * k), W.BLUE)
    w.part = "dog"
    p0, f, u, s = loose(np.array([-395.0, -560.0, 560.0]), UP, W.unit(np.array([0.9, 0, 0.25])))
    p = lambda a, b, d=0.0: p0(a * 2.0, b * 2.0, d * 2.0)
    limb(w, [p(-30, 34), p(0, 36), p(26, 44)], 27, W.BLUE, 34)
    ball(w, p(44, 62), 30, u, W.BLUE, 24, 10)
    w.rod([p(56, 58), p(76, 54)], 27, 24, 36, GOLD, normal=u)
    limb(w, [p(-34, 42), p(-50, 62), p(-48, 82)], 8, GOLD, 22)
    for e in (-1, 1):
        w.rod([p(40, 76, 12 * e), p(34, 56, 22 * e)], 24, 11, 44, GOLD, normal=W.unit(s * e))
        for a in (-26, 22):
            limb(w, [p(a, 26, 9 * e), p(a, 4, 10 * e)], 9, W.BLUE, 22)


def shells(w):
    """Coiled up in the rock."""
    w.part = "shell"
    r = np.random.default_rng(4)
    done = []
    for d in W.fibonacci(260):
        if d @ Z > 0.66 or any(angle(d, q) < 0.42 for q in done) or r.random() < 0.35 or d[1] < -0.45:
            continue
        done.append(d)
        s = W.unit(np.cross(d, W.unit(UP + X * 0.3)))
        v = np.cross(d, s)
        big = r.uniform(82, 150)
        pts = []
        for t in np.linspace(0, 1, 40):
            a = 2.6 * math.tau * t + len(done)
            pts.append(d * 1080 + (s * math.cos(a) + v * math.sin(a)) * big * (0.14 + 0.86 * t ** 1.3))
        w.rod(pts, 30, 22, 36, (RUBY, GOLD, JADE)[len(done) % 3], normal=d, taper=lambda t: 0.45 + 0.75 * t)


def strata(d, i, k):
    q = (i + int(round(1.6 * math.sin(math.tau * k / 40.0)))) % 9
    return JADE if q == 2 else (RUBY if q == 6 else W.BLUE)


def build(w):
    head(w)
    bones(w)
    for t, e, tm in ((0.10, 1, RUBY), (0.44, 1, RUBY)):
        c = way(t)
        o = W.unit(c)
        d = W.unit(way(t + 0.02) - way(t - 0.02))
        s = np.cross(d, o)
        paddle(w, c - s * 40, W.unit(-s + d * 0.75), W.unit(o), 1.0 if t < 0.3 else 0.75, tm)
    finders(w)
    shells(w)
    w.part = "beach"
    r = np.random.default_rng(3)
    for d in W.fibonacci(760):
        c = np.array([d[0] * 1000, -575 + 13 * math.sin(6 * d[0] + 9 * d[2]), d[2] * 1000])
        if d[1] < 0 and 640 < np.linalg.norm(c) < 1100:
            w.plate(c, W.unit(UP + r.normal(0, 0.12, 3)), X, (62, 22, 72), W.BLUE)
    w.part = "strata"
    courses(w, strata, base=1140, tall=70, wide=118, thick=18, bump=lambda d: 26 * max(0, math.sin(9 * d[1])))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eyering", "socket", "beak", "tooth", "backbone", "rib", "paddle", "tail", "bonnet", "hammer", "skirt", "dog", "shell")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Breakers", "cytoplasm": ("Seafront", "layers"), "sky": "Spiral"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Ammon", "element": "Mass", "count": 4},
    {"species": "Gull", "element": "Time", "count": 4},
    {"species": "Crab", "element": "Charge", "count": 4},
    {"species": "Trilobite", "element": "Space", "count": 2},
]
HIVES = []
