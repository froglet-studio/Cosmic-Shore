"""The space under the floor of a very grand bath house, two thousand years ago."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "somebodystokes"
SEED = 3851
NAME = "Somebody Has to Stoke It"
DESCRIPTION = "Upstairs it is marble. They come in at the front, and they give their sandals to a man, and they sit, and they say that it is lovely and warm, and is it not clever. Nobody asks. Well, this is why. The floor is not on the ground. It is standing on four hundred little piles of tiles, and there is a gap, and it is about as high as a boy. There is a fire at one end, and all of the hot goes along under here between the piles, and up inside the walls, and out at the roof. And somebody has to crawl along with a brush and get the soot out. He is nine. He is called Marcus. He knows every pile. He has got a cat. The core is the warm. It comes through every day, on its hands and knees, and it says good morning to him, and it goes up through the floor and gets no thanks at all."
ORIGIN = {
    "maker": "a floor on legs",
    "today": "if you are comfortable then somebody is underneath",
    "needs": "a low dark space between two floors, with hundreds of short pillars of square tiles standing in rows into the distance, a roaring arch of fire at the far end and tongues of heat winding between the pillars, a small boy crawling with a brush, a cat, and overhead the great room with its pool and its bathers",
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


LOW, HIGH = -462.0, 462.0


def piles(w):
    """He knows every pile."""
    for ix in range(-6, 7):
        for iz in range(-6, 7):
            x, z = ix * 170.0, iz * 170.0
            R = math.hypot(x, z)
            if R < 545 or R > 985 or (abs(ix) < 2 and iz > 0) or (abs(ix) < 2 and iz < 0 and False):
                continue
            w.part = "pile"
            team = (GOLD, RUBY)[(ix + iz) % 2]
            n = 17
            tall = (HIGH - LOW) / n
            for q in range(n):
                y = LOW + (q + 0.5) * tall
                s = 104 if q in (0, n - 1) else (82 if q in (1, n - 2) else 64)
                w.plate(np.array([x, y, z]), UP, W.unit(X * math.cos(0.09 * math.sin(q * 2.0 + ix)) + Z * math.sin(0.09 * math.sin(q * 2.0 + ix))), (s, tall * 0.80, s), W.BLUE if q % 4 == 3 else team)


def floors(w):
    w.part = "slab"
    for y, m in ((LOW - 14, 0), (HIGH + 14, 1)):
        for ix in range(-12, 13):
            for iz in range(-12, 13):
                c = np.array([ix * 86.0, y, iz * 86.0])
                if not 545 < np.linalg.norm(c) < 1105:
                    continue
                if m and (abs(ix + 5) < 2 and abs(iz) < 2 or abs(ix - 5) < 2 and abs(iz) < 2):
                    continue                                     # where the warm goes up
                w.plate(c, UP, X, (81, 15, 81), JADE if m and (ix + iz) % 4 == 0 else W.BLUE)


def fire(w):
    """There is a fire at one end."""
    r = np.random.default_rng(3)
    w.part = "arch"
    for q in range(19):
        a = math.pi * q / 18
        c = np.array([400 * math.cos(a), LOW + 120 + 560 * math.sin(a), -900.0 + 60 * math.sin(a)])
        w.plate(c, Z, W.unit(np.array([math.cos(a), 1.4 * math.sin(a), 0])), (92, 60, 106), JADE)
    w.part = "flame"
    for k in range(54):
        x = r.uniform(-330, 330)
        z = r.uniform(-880, -700)
        long = r.uniform(170, 460) * (1.1 - abs(x) / 480)
        a = np.array([x, LOW + 10, z])
        w.rod([a + UP * long * t + X * 26 * math.sin(4 * t + k) for t in np.linspace(0, 1, 6)], 50, 14, 52, (GOLD, RUBY)[k % 2], normal=Z, taper=lambda t: 0.5 + 0.9 * math.sin(math.pi * min(1.0, 0.25 + 0.72 * t)))


def warm(w):
    """It comes through every day, on its hands and knees."""
    w.part = "warmth"
    for e in (-1, 1):
        for j, y in enumerate((-330, -130, 90, 300)):
            pts = []
            for t in np.linspace(0, 1, 40):
                lo = -math.pi / 2 + e * (0.35 + 2.2 * t)
                R = 640 + 62 * math.sin(6.5 * t + j)
                pts.append(X * R * math.cos(lo) + Z * R * math.sin(lo) + UP * (y + 34 * math.sin(9 * t + 2 * j)))
            w.rod(pts, 34, 11, 62, (GOLD, RUBY, GOLD, RUBY)[j], normal=UP, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "face"
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.13 * e, 0.13), (0.22 * e, 0.19), (0.31 * e, 0.13)], 25, 18, RUBY, lift=488)
    arc(w, FACE, UP, [(-0.17, -0.10), (-0.07, -0.17), (0.07, -0.17), (0.17, -0.10)], 24, 18, RUBY, lift=488)


def marcus(w):
    """He is nine."""
    w.part = "boy"
    for x, z, k, coat, look in ((-395, 420, 1.9, JADE, -1), (430, -420, 1.6, RUBY, 1)):
        p0, f, u, s = loose(np.array([float(x), LOW + 2, float(z)]), UP, W.unit(np.array([look * 0.9, 0, 0.35])))
        p = lambda a, b, c=0.0: p0(a * k, b * k, c * k)
        limb(w, [p(-34, 46), p(30, 54)], 21 * k, coat, 22 * k)
        ball(w, p(56, 70), 20 * k, u, GOLD, 15 * k, 10)
        for e in (-1, 1):
            limb(w, [p(24, 46, 17 * e), p(34, 4, 19 * e)], 8 * k, GOLD, 21 * k)
            limb(w, [p(-34, 40, 13 * e), p(-30, 6, 15 * e), p(-70, 6, 15 * e)], 9 * k, W.BLUE, 22 * k)
        w.rod([p(36, 6, 19), p(92, 14, 24)], 8 * k, 8, 28 * k, W.BLUE, normal=u)
        w.plate(p(104, 14, 25), f, s, (34 * k, 24 * k, 26 * k), RUBY if coat != RUBY else JADE)
    w.part = "cat"
    p0, f, u, s = loose(np.array([395.0, LOW + 2, 420.0]), UP, W.unit(np.array([-0.4, 0, 0.9])))
    k = 1.7
    p = lambda a, b, c=0.0: p0(a * k, b * k, c * k)
    for y, r in ((14, 24), (36, 21), (56, 15)):
        w.ring(p(0, y), u, r * k, 22 * k, 12, 9, JADE)
    ball(w, p(8, 82), 19 * k, u, JADE, 14 * k, 10)
    for e in (-1, 1):
        w.plate(p(4, 104, 12 * e), f, u, (13 * k, 9, 18 * k), JADE)
        w.plate(p(27, 86, 8 * e), f, u, (7 * k, 9, 7 * k), GOLD)
    w.rod([p(-20, 6), p(-46, 10, 10), p(-58, 40, 14), p(-48, 66, 10)], 10 * k, 10, 24 * k, JADE, normal=s)


def bathers(w):
    """They say that it is lovely and warm."""
    w.part = "bather"
    for k in range(11):
        lo = math.tau * k / 11 + 0.2
        o = X * math.cos(lo) + Z * math.sin(lo)
        c = o * 690 + UP * (HIGH + 28)
        person(w, c, UP, -o, (RUBY, JADE, GOLD)[k % 3], (GOLD, RUBY, JADE)[k % 3], 1.5, ((0.5, -0.4), (0.4, 0.2)))
    w.part = "column"
    for k in range(9):
        lo = math.tau * (k + 0.5) / 9
        o = X * math.cos(lo) + Z * math.sin(lo)
        for q in range(6):
            w.ring(o * 850 + UP * (HIGH + 52 + 46 * q), UP, 34 if 0 < q < 5 else 50, 41, 14, 8, JADE if 0 < q < 5 else RUBY)


def build(w):
    warm(w)
    marcus(w)
    fire(w)
    bathers(w)
    piles(w)
    floors(w)
    w.part = "wall_"
    courses(w, lambda d, i, k: W.BLUE, base=1140, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "boy", "cat", "flame", "warmth", "bather", "arch", "column", "pile")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Shoal", "cytoplasm": ("Bathnight", "streams"), "sky": "Undercroft"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Salamander", "element": "Space", "count": 4},
]
HIVES = []
