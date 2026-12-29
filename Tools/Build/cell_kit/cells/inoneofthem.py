"""A cave with its walls all covered in little stone boxes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "inoneofthem"
SEED = 4259
NAME = "There Is Something in One of Them"
DESCRIPTION = "The rock cracked, a long time ago, in all directions, and something harder got into the cracks. Then the rock went away, quite slowly, and the something did not. So now there are only the cracks. They stand out from the wall like the insides of an egg box, thousands and thousands of them, no two the same, as thin as a biscuit and every one of them empty. A boy came down here with a candle and a ball of string. He went to look in all of them. He did it every day for three years, and he wrote it down, and at the end of it he wrote that he had given up the idea of finding the end of it. The core has not given up. It is covered in the same boxes itself, and it has done those. It has a feeling about the others. There is something in one of them. It is not very big, and it is still there, and it is gold."
ORIGIN = {
    "maker": "some rock that cracked and then went away",
    "today": "if you take away everything that is not a crack then you will have some shelves",
    "needs": "the inside of a cave whose walls and roof and floor are all covered in thin standing blades that meet in threes and make thousands of little empty boxes, no two alike, in patches of gold and red and green on dark blue, larger boxes and tiny ones, great thin fins of it hanging down, a boy with a candle and a ball of string winding right round the cave, a wooden ladder, one bat, and in one box only a small gold crown",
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


def cracks(n, seed, loose=0.42, squeeze=None):
    """Where the rock cracked: the edges between a lot of points on a ball, each with the middle of a box beside it."""
    from scipy.spatial import SphericalVoronoi
    r = np.random.default_rng(seed)
    P = []
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        P.append(W.unit(d + r.normal(0, loose / math.sqrt(n), 3) * 1.9))
    P = np.array(P)
    v = SphericalVoronoi(P, 1.0, np.zeros(3))
    v.sort_vertices_of_regions()
    out = {}
    for k, reg in enumerate(v.regions):
        for a, b in zip(reg, reg[1:] + reg[:1]):
            out.setdefault((min(a, b), max(a, b)), []).append(k)
    return P, [(v.vertices[a], v.vertices[b], ks) for (a, b), ks in out.items()]


def patch(d):
    q = math.sin(2.3 * d[0] + 1.7 * d[1] + 0.6) + math.sin(2.9 * d[2] - 1.4 * d[1] + 1.1) + 0.6 * math.sin(4.1 * d[1] + 2.2 * d[0])
    return GOLD if q > 0.95 else RUBY if q < -1.05 else JADE if abs(q) < 0.24 else W.BLUE


def blades(w, edges, lo, hi, thick, skip=None, colour=patch):
    """As thin as a biscuit."""
    for a, b, ks in edges:
        mid = W.unit(a + b)
        L = np.linalg.norm(b - a) * (lo + hi) / 2
        if L < 16 or (skip and skip(mid)):
            continue
        along = W.unit(b - a)
        n = W.unit(np.cross(mid, along))
        m = max(1, int(round(L / 92)))
        tall = (hi - lo) * (0.72 + 0.28 * math.sin(9 * mid[0] + 7 * mid[1]))
        for q in range(m):
            p = W.unit(a + (b - a) * (q + 0.5) / m)
            r = hi - tall / 2
            w.plate(p * r, n, along, (tall, thick, L / m * 0.94), colour(mid))


def build(w):
    P, E = cracks(640, 5)
    prize = min(range(len(P)), key=lambda k: np.linalg.norm(P[k] - at(-0.52, 2.16)))
    seen_ = lambda d: d @ Z > 0.90
    w.part = "crown"                                                 # it is gold
    c = P[prize] * 1052
    u = -P[prize]
    t1, t2 = W.tangent_pair(u)
    w.ring(c, u, 27, 18, 9, 10, GOLD)
    for k in range(5):
        g = math.tau * k / 5
        d = t1 * math.cos(g) + t2 * math.sin(g)
        w.plate(c + u * 23 + d * 27, d, u, (12, 8, 24), GOLD)
        w.plate(c + u * 41 + d * 27, d, u, (9, 9, 9), RUBY)
    w.part = "own"                                                   # it has done those
    _, E2 = cracks(230, 9)
    blades(w, E2, 484, 540, 11, colour=lambda d: {GOLD: RUBY, RUBY: JADE, JADE: GOLD, W.BLUE: GOLD}[patch(d)])
    w.part = "box"
    blades(w, [e for e in E if prize not in e[2]], 985, 1100, 12, skip=seen_)
    w.part = "prizebox"
    blades(w, [e for e in E if prize in e[2]], 985, 1100, 15, colour=lambda d: JADE)
    w.part = "tiny"                                                  # smaller ones, inside the larger
    _, E3 = cracks(2100, 12)
    mine = [e for e in E3 if patch(W.unit(e[0] + e[1])) in (RUBY, GOLD) and math.sin(5 * e[0][0] + 6 * e[0][2] + 4 * e[0][1]) > 0.1 and W.unit(e[0] + e[1]) @ P[prize] < 0.985]
    blades(w, mine, 1050, 1100, 7, skip=seen_, colour=lambda d: W.BLUE if patch(d) == GOLD else GOLD)
    w.part = "fin"                                                   # great thin fins of it hanging down
    for i, (la, lo) in enumerate(((0.62, 0.35), (0.86, 2.0), (0.55, 2.9), (0.78, 4.2), (0.60, 5.3))):
        d = at(la, lo)
        s = W.unit(np.cross(d, UP))
        v = W.unit(np.cross(s, d))
        for x in range(-3, 4):
            for q in range(4 - abs(x) // 2):
                r = 960 - 66 * q
                p = W.unit(d + s * 0.074 * x) * r
                t = (GOLD, RUBY, JADE)[i % 3]
                w.plate(p, v, W.unit(p), (68, 11, 62), t if (x + q) % 3 else W.BLUE)
                if (x + q) % 2:
                    for e in (-1, 1):
                        w.plate(p + v * 30 * e, s, W.unit(p), (48, 9, 58), t)
    boy(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1154, tall=118, wide=156)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)


def boy(w):
    """With a candle and a ball of string."""
    c = np.array([-330.0, -560.0, 700.0])
    up = W.unit(UP - c / 2600)
    f = W.unit(np.array([0.55, 0.1, 0.45]))
    person(w, c, up, f, RUBY, k=2.7, arms=((0.8, 0.9), (0.9, 0.3)))
    s = np.cross(up, f)
    w.part = "candle"
    h = c + up * 168 + f * 74 - s * 40
    w.rod([h - up * 26, h + up * 20], 15, 15, 23, W.BLUE, normal=f)
    for q, big in enumerate((9, 15, 9)):
        w.ring(h + up * (32 + 18 * q), up, big, 17, 9, 6, GOLD)
    w.part = "string"                                                # right round the cave
    pts = []
    for t in np.linspace(0, 1, 120):
        a = 1.98 + 6.9 * t
        la = -0.62 + 0.62 * t + 0.16 * math.sin(3.1 * a)
        pts.append(at(la, a) * (900 + 24 * math.sin(5 * a)))
    pts = [q for q in pts if W.unit(q) @ Z < 0.88]
    run = [pts[0]]
    for q in pts[1:] + [None]:
        if q is not None and np.linalg.norm(q - run[-1]) < 130:
            run.append(q)
            continue
        if len(run) > 3:
            w.rod(run, 10, 10, 56, JADE, normal=lambda q: W.unit(q))
        run = [q]
    w.part = "ball"
    ball(w, c + up * 40 + f * 96 + s * 60, 40, W.unit(up + s), JADE, 17, 9)
    w.part = "ladder"
    o = on_(0.92, 0, 1)
    s = np.cross(UP, o)
    for e in (-1, 1):
        w.rod([on_(0.92, -640, 760) + s * 46 * e, on_(0.92, 240, 900) + s * 46 * e], 18, 18, 74, GOLD, normal=o)
    for q in range(13):
        t = (q + 0.5) / 13
        w.plate(on_(0.92, -640 + 880 * t, 760 + 140 * t), o, s, (16, 16, 78), GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crown", "own", "box", "prizebox", "tiny", "fin", "string", "candle", "ball", "ladder")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Honeycomb", "cytoplasm": ("Splinter", "even"), "sky": "Overhang"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "WhipSpider", "element": "Time", "count": 4},
    {"species": "Scutiger", "element": "Charge", "count": 2},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
