"""The black water underneath a very old cathedral."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "byhand"
SEED = 3917
NAME = "He Did It Six Hours a Day"
DESCRIPTION = "It was sinking. It is the longest one in the country, and it was eight hundred years old, and somebody had stood it on some trees, in a bog. There were cracks in it that an owl lived in. They dug down to have a look, and the hole filled up with water. So they sent for a diver. His name was William. He went down in a big brass hat, and it was so black that there was no use in a lamp, and he did it all by feeling. He put down bags of cement, one at a time, for six years. He put down twenty-five thousand of them. He took his hat off for his lunch, and he had a pipe, and at the weekend he went home on his bicycle, which was seventy miles. The core is the cathedral. It says that it felt somebody take the weight. It never saw who."
ORIGIN = {
    "maker": "a bog, some trees, and a man called William",
    "today": "if you put down one bag at a time then you can hold up a cathedral",
    "needs": "the flooded foundations of a great church, with stone columns going up into pointed arches overhead and cracks running through them, long walls of cement bags stacked like bricks, a diver in a round brass helmet with a bag in his arms and an air hose winding up to men at a pump, bubbles, and old tree trunks",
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


GROUND = -560.0


def nave(w):
    """It is the longest one in the country."""
    n = 10
    feet = []
    for k in range(n):
        lo = math.tau * (k + 0.5) / n - math.pi / 2
        feet.append(X * math.cos(lo) + Z * math.sin(lo))
    for k, o in enumerate(feet):
        if o @ Z > 0.88:
            continue
        w.part = "column"
        for q in range(13):
            y = 34 + 52 * q - 260
            big = q in (0, 12)
            c = o * 905 + UP * y
            r = 92 if big else 66
            if (q * 3 + k) % 13 == 5:
                c = c + X * 9
            w.ring(c, UP, r, 48, 22, 11, GOLD if big else (JADE if q % 4 else W.BLUE))
        w.part = "arch"
        top = UP * 1010.0
        for e in (-1, 0, 1):
            s = np.cross(UP, o)
            a = o * 890 + UP * 440 + s * 50 * e
            m = W.unit(o * 0.62 + UP * 0.80 + s * 0.20 * e) * 985
            pts = [a * (1 - t) ** 2 + 2 * (o * 860 + UP * 830 + s * 130 * e) * t * (1 - t) + (UP * 960 + o * 120 + s * 40 * e) * t * t for t in np.linspace(0, 1, 12)]
            w.rod([q for q in pts if np.linalg.norm(q) < 1120], 34, 28, 74, RUBY if e else GOLD, normal=lambda q: -W.unit(q))


def bags(w):
    """Twenty-five thousand of them."""
    w.part = "bag"
    for k in range(5):
        lo0 = (0.02, 1.02 * math.pi, 1.27 * math.pi, 1.73 * math.pi, 1.5 * math.pi)[k]
        high = (5, 5, 6, 6, 4)[k]
        for j in range(high):
            m = 9 - j
            for i in range(m):
                lo = lo0 + 0.098 * (i - (m - 1) / 2)
                o = X * math.cos(lo) + Z * math.sin(lo)
                for r in ((770, 850) if j < 2 else (800,)):
                    w.plate(o * r + UP * (GROUND + 26 + 41 * j), UP, o, (70, 35, 74), (GOLD, W.BLUE, GOLD, RUBY)[(i * 3 + j + k) % 4])


def william(w, c, fwd, k):
    """He did it all by feeling."""
    p0, f, u, s = loose(c, UP, fwd)
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "suit"
    for y, r in ((58, 29), (80, 34), (102, 32)):
        w.ring(p(0, y), u, r * k, 21 * k, 15, 11, JADE)
    for e in (-1, 1):
        limb(w, [p(0, 52, 16 * e), p(12, 28, 19 * e), p(0, 8, 19 * e)], 14 * k, JADE, 19 * k)
        w.plate(p(9, 5, 19 * e), u, f, (24 * k, 14 * k, 42 * k), GOLD)
        limb(w, [p(4, 102, 34 * e), p(32, 84, 36 * e), p(54, 88, 24 * e)], 11 * k, JADE, 20 * k)
    w.part = "helmet"
    ball(w, p(2, 146), 33 * k, u, GOLD, 21 * k, 15)
    w.ring(p(0, 116), u, 33 * k, 12 * k, 20, 11, RUBY, face="axis")
    for g in (0, 1, -1):
        v = W.unit(f + s * 1.3 * g)
        w.ring(p(2, 148) + v * 38 * k, v, 13 * k, 13 * k, 14, 8, RUBY)
    w.part = "held"
    w.plate(p(66, 92), W.unit(u + f * 0.2), s, (46 * k, 25 * k, 74 * k), W.BLUE)
    return p(-26, 162)


def hose(w):
    """At a pump."""
    a = william(w, np.array([-700.0, GROUND + 20, 210.0]), W.unit(np.array([0.45, 0, 0.9])), 2.15)
    b = william(w, np.array([690.0, GROUND + 20, -40.0]), W.unit(np.array([-0.5, 0, 0.8])), 1.8)
    w.part = "hose"
    for h, e in ((a, -1), (b, 1)):
        end = np.array([e * 250.0, 800.0, 560.0 if e < 0 else -520.0])
        pts = []
        for t in np.linspace(0, 1, 42):
            q = h + (end - h) * t
            q = q + X * 80 * e * math.sin(math.pi * t) + (X * math.cos(15 * t) + Z * math.sin(15 * t)) * 46 * math.sin(math.pi * t)
            R = np.linalg.norm(q)
            pts.append(q * max(1.0, 590 / R))
        w.rod(pts, 21, 19, 48, RUBY, normal=lambda q: W.unit(q))
        w.part = "bubble"
        for i in range(12):
            c = h + UP * (56 + 62 * i) + X * 26 * math.sin(2.1 * i) - Z * 40
            if 560 < np.linalg.norm(c) < 1070:
                w.ring(c, W.unit(Z + X * 0.2 * e), 12 + 2.3 * (i % 5), 13, 11, 7, W.BLUE)
        w.part = "hose"


def church(w):
    """It says that it felt somebody take the weight."""
    s = np.cross(UP, FACE)
    w.part = "rose"
    for r, n, tm in ((0.95, 24, GOLD), (0.70, 0, RUBY)):
        if n:
            for k in range(n):
                a = math.tau * k / n
                p, o = spot(FACE, r * math.cos(a), r * math.sin(a) * 0.98, 482)
                w.plate(p, o, W.unit(-s * math.sin(a) + UP * math.cos(a)), (31, 20, 84), tm if k % 2 else RUBY)
    w.part = "face"
    for e in (-1, 1):
        for q in range(4):                                       # two pointed windows for eyes
            pass
        arc(w, FACE, UP, [(0.13 * e, 0.02), (0.13 * e, 0.17), (0.215 * e, 0.29), (0.30 * e, 0.17), (0.30 * e, 0.02), (0.13 * e, 0.02)], 21, 18, GOLD, lift=486)
    arc(w, FACE, UP, [(-0.16, -0.17), (-0.07, -0.23), (0.07, -0.23), (0.16, -0.17)], 23, 18, GOLD, lift=488)
    w.part = "crack"
    arc(w, FACE, UP, [(0.44, 0.66), (0.36, 0.52), (0.46, 0.42), (0.40, 0.30)], 15, 17, JADE, lift=486)


def build(w):
    church(w)
    hose(w)
    bags(w)
    nave(w)
    w.part = "trunk"
    r = np.random.default_rng(2)
    for k in range(22):
        lo = math.tau * (k + 0.5) / 22
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * r.uniform(500, 640)
        limb(w, [c + UP * (GROUND - 40), c + UP * -930 + X * r.uniform(-30, 30)], 36, (JADE, GOLD)[k % 2], 62)
    w.part = "ground"
    for ix in range(-11, 12):
        for iz in range(-11, 12):
            c = np.array([ix * 88.0, GROUND - 12 * (1 + math.sin(ix * 1.7 + iz)), iz * 88.0])
            if 540 < np.linalg.norm(c) < 1108:
                w.plate(c, UP, X, (83, 15, 83), W.BLUE)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1142, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "crack", "rose", "helmet", "held", "suit", "hose", "bubble", "bag", "arch", "column", "trunk")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Carillon", "cytoplasm": ("Vespers", "pillars"), "sky": "Undercroft"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Pike", "element": "Mass", "count": 4},
    {"species": "Crayfish", "element": "Time", "count": 4},
    {"species": "Eel", "element": "Charge", "count": 3},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
