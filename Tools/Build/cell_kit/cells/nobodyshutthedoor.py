"""A very grand house in a desert, that has been let to some sand."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "nobodyshutthedoor"
SEED = 4229
NAME = "Somebody Did Not Shut the Door"
DESCRIPTION = "There were diamonds here, just lying about, and people picked them up at night on their hands and knees, by the moon. So they built a town. It had a ballroom, and an ice factory, and a swimming bath, and a lemonade cart that called at every door. Then there were better diamonds further down the coast, and they all went in one week, and they left the doors open. The sand had been waiting outside for forty years. It came in quite politely. It has done the hall and the dining room, and it is half way up the stairs. It is up to the third drawer. It takes its time, and it leaves everything very smooth, and it has never broken a cup. The core is the ball on the bottom of the banisters. It has been polished by every hand in the house. It has worked out that the sand will be up to its chin in about nine years, and it has asked if somebody could pop down and shut the door."
ORIGIN = {
    "maker": "some diamonds, a wind and a door",
    "today": "if you go off and leave it then something will move in",
    "needs": "the inside of a grand old house with striped wallpaper in two colours and rows of tall doorways one behind another, every doorway with a smooth slope of golden sand pouring in through it, a curving staircase half buried, a bath full of sand, a piano up to its keys, a crooked chandelier, a window with its shutters hanging, a chest of drawers, a snake's track across a dune, a gecko, and in the middle the round polished ball at the foot of the banisters",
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


DOORS = [math.pi / 2 + math.tau * (k + 0.5) / 9 for k in range(9)]


def sand(x, z):
    """How high it has got: a slope comes in at every door."""
    m, a = math.hypot(x, z), math.atan2(z, x)
    y = -560.0 + 40 * math.sin(0.006 * x + 0.004 * z)
    for i, b in enumerate(DOORS):
        t = (a - b + math.pi) % math.tau - math.pi
        y += (235 + 60 * math.sin(2.3 * i)) * math.exp(-(t / 0.17) ** 2) * max(0, (m - 420) / 640) ** 1.4
    return y


def ballend(w):
    """It has been polished by every hand in the house."""
    s = np.cross(UP, FACE)
    w.part = "knob"
    for j, la in enumerate(np.linspace(-1.3, 1.3, 13)):
        m = max(6, int(38 * math.cos(la)))
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m
            d = at(la, a)
            x, y = d @ s, d @ UP
            if d @ FACE > 0 and (abs(x) < 0.42 and -0.40 < y < 0.36):
                continue
            t = GOLD if j in (6,) else RUBY if j in (2, 3, 9, 10) else JADE if j in (0, 12) else None
            if t is not None:
                w.plate(d * 494, d, np.cross(UP, d), (88, 18, math.tau * 494 * math.cos(la) / m * 0.92), t)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.20 * e, 0.06, [(15, W.BLUE, 30), (44, JADE, 27), (72, GOLD, 24)])
        w.part = "brow"
        arc(w, FACE, UP, [(0.08 * e, 0.33), (0.21 * e, 0.32), (0.35 * e, 0.24)], 24, 19, RUBY, lift=496)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.13, -0.26), (-0.04, -0.22), (0.05, -0.24), (0.14, -0.27)], 24, 19, RUBY, lift=490)
    w.part = "post"
    for q in range(4):
        w.ring(-UP * (505 + 40 * q), UP, (140, 100, 118, 130)[q], 37, 34, (20, 15, 17, 19)[q], (GOLD, RUBY, GOLD, RUBY)[q])


def dunes(w):
    w.part = "sand"
    step = 66
    for ix in range(-17, 18):
        for iz in range(-17, 18):
            x, z = ix * step + (iz % 2) * step / 2, iz * step
            y = sand(x, z)
            p = np.array([x, y, z])
            if np.linalg.norm(p) > 1108 or np.linalg.norm(p) < 575:
                continue
            gx, gz = (sand(x + 8, z) - y) / 8, (sand(x, z + 8) - y) / 8
            n = W.unit(np.array([-gx, 1, -gz]))
            ripple = math.sin(0.045 * (x * 0.6 + z * 0.8) + 0.02 * y)
            w.plate(p, n, W.unit(np.cross(n, np.array([0.8, 0, -0.6]))), (54, 14, 63), GOLD if y > -535 or ripple > 0.1 else W.BLUE)
    w.part = "track"                                                 # a snake has been across
    pts = []
    for t in np.linspace(0, 1, 40):
        x, z = 640 - 1000 * t, 700 + 130 * math.sin(17 * t) * 0.6 - 60 * t
        pts.append(np.array([x, sand(x, z) + 15, z]))
    pts = [p for p in pts if np.linalg.norm(p) > 590]
    w.rod(pts, 17, 9, 32, RUBY, normal=UP)


def walls(w):
    """Striped wallpaper, and rows of tall doorways."""
    for i, b in enumerate(DOORS):
        o = on_(b, 0, 1)
        s = np.cross(UP, o)
        if W.unit(on_(b, 0, 1000)) @ Z > 0.86:
            continue
        for depth, big in ((1010, 1.0), (1075, 0.86)):
            c = o * depth
            w.part = "doorway"
            t = JADE if depth < 1050 else GOLD
            top = 170 * big if depth < 1050 else 110
            for e in (-1, 1):
                w.rod([c + s * 132 * big * e - UP * 380, c + s * 132 * big * e + UP * top], 34, 44, 62, t, normal=o)
            pts = [c + s * 132 * big * math.cos(g) + UP * (top + 92 * big * math.sin(g)) for g in np.linspace(0, math.pi, 9)]
            if np.linalg.norm(pts[4]) < 1130:
                w.rod(pts, 34, 44, 54, t, normal=o)
        w.part = "door"
        lean = W.unit(s * -0.12 - o)
        for q in range(4):                                           # they left the doors open
            for x in range(2):
                p = o * 985 - s * 150 + lean * (38 + 62 * x) + UP * (-190 + 100 * q)
                w.plate(p, np.cross(UP, lean), UP, (54, 16, 90), RUBY if (q + x) % 2 else GOLD)
    m = 72
    for k in range(m):                                               # the paper
        a = math.tau * (k + 0.5) / m
        near = min(abs((a - b + math.pi) % math.tau - math.pi) for b in DOORS)
        for q in range(8):
            y = -330 + 88 * q
            R = math.sqrt(1088 ** 2 - y * y)
            p = on_(a, y, R)
            if near < 0.17 and y < 290 or W.unit(p) @ Z > 0.90 or y < sand(p[0] * 0.95, p[2] * 0.95) - 30:
                continue
            w.part = "paper"
            w.plate(p, on_(a, 0, 1), UP, (58, 12, 84), (JADE, W.BLUE, RUBY, W.BLUE)[k % 4])
    w.part = "cornice"
    for y, t in ((420.0, GOLD), (470.0, RUBY)):
        R = math.sqrt(1080 ** 2 - y * y)
        n = int(math.tau * R / 76)
        for k in range(n):
            a = math.tau * k / n
            p = on_(a, y, R)
            if W.unit(p) @ Z < 0.9:
                w.plate(p, on_(a, 0, 1), UP, (68, 34, 44), t)
    w.part = "ceiling"
    for j, la in enumerate(np.arange(0.62, 1.5, 0.105)):
        n = max(6, int(math.tau * 1085 * math.cos(la) / 118))
        for k in range(n):
            if (5 * k + 3 * j) % 17 in (0, 1) and j > 2:
                continue                                             # the plaster has come down
            d = at(la, math.tau * (k + 0.5 * (j % 2)) / n)
            w.plate(d * 1088, d, np.cross(UP, d), (104, 12, 108), W.BLUE if j not in (4, 8) else JADE if k % 2 else GOLD)


def furniture(w):
    w.part = "stair"                                                 # it is half way up the stairs
    for q in range(26):
        a, y = 2.55 + 0.082 * q, -430 + 34 * q
        R = 830
        o = on_(a, 0, 1)
        p = on_(a, y, R)
        w.plate(p, UP, o, (72, 18, 190), W.BLUE if q % 2 else JADE)
        if q % 2 == 0:
            w.rod([on_(a, y + 10, R - 92), on_(a, y + 118, R - 92)], 15, 15, 54, RUBY, normal=o)
    w.part = "banister"
    w.rod([on_(2.55 + 0.082 * q, -430 + 34 * q + 134, 738) for q in range(-1, 27)], 32, 24, 66, GOLD, normal=UP)
    w.part = "chandelier"
    c = np.array([120.0, 690.0, 420.0])
    lean = W.unit(UP + X * 0.35)
    t1, t2 = W.tangent_pair(lean)
    w.rod([c + lean * 60, c + lean * 210, c + UP * 330], 10, 10, 50, GOLD, normal=Z)
    for R, h, n in ((150, 0, 20), (92, 58, 13)):
        w.ring(c + lean * h, lean, R, 18, 18, n, GOLD)
        for k in range(n // 2):
            g = math.tau * k / (n // 2)
            d = t1 * math.cos(g) + t2 * math.sin(g)
            w.rod([c + lean * (h + 12) + d * R, c + lean * (h + 56) + d * R], 13, 13, 22, JADE, normal=d)
            if k % 3:
                w.plate(c + lean * (h - 30) + d * R, d, UP, (12, 8, 40), W.BLUE)
    c = np.array([-560.0, 0, 640.0])                                 # a bath full of sand
    c[1] = sand(c[0], c[2]) + 60
    w.part = "bath"
    f = W.unit(np.array([0.8, 0.05, 0.6]))
    for q in range(11):
        t = (q - 5) / 5
        big = 72 * math.sqrt(max(0.12, 1 - 0.75 * t ** 4))
        for g in np.linspace(math.pi, math.tau, 7):
            d = np.cross(UP, f) * math.cos(g) + UP * math.sin(g)
            w.plate(c + f * 125 * t + d * big, d, f, (34, 11, 25), W.BLUE if q % 5 else JADE)
        w.plate(c + f * 125 * t - UP * (4 - 12 * math.cos(2 * t)), UP, f, (110 * big / 72, 12, 24), GOLD)
    c = np.array([560.0, 0, 640.0])                                  # a piano up to its keys
    c[1] = sand(c[0], c[2]) + 66
    f = W.unit(-c * np.array([1, 0, 0.7]))
    s = np.cross(UP, f)
    w.part = "piano"
    for x in range(-3, 4):
        for y in range(3):
            w.plate(c - f * 34 + s * 44 * x + UP * (30 + 58 * y), f, UP, (41, 20, 55), RUBY)
        w.plate(c - f * 60 + s * 44 * x + UP * 184, UP, f, (42, 14, 84), GOLD)
    for x in range(20):
        w.plate(c + f * 20 + s * (x - 9.5) * 15.4 + UP * (24 + (6 if x % 7 in (1, 3, 5) else 0)), UP, f, (12, 10, 62 if x % 7 not in (1, 3, 5) else 36), W.BLUE if x % 7 not in (1, 3, 5) else JADE)
    w.part = "gecko"
    c = np.array([-120.0, 0, 850.0])
    c[1] = sand(c[0], c[2]) + 26
    f = W.unit(np.array([1, 0, 0.35]))
    s = np.cross(UP, f)
    w.rod([c - f * 118 + s * 44, c - f * 70 + s * 6, c - f * 34, c + f * 34, c + f * 70 - s * 8], 30, 22, 34, JADE, normal=UP, taper=lambda t: 0.4 + 0.75 * math.sin(math.pi * min(0.86, t * 0.9 + 0.08)))
    for e in (-1, 1):
        ball(w, c + f * 70 + s * 17 * e + UP * 17, 11, UP, GOLD, 11, 6)
        for q in (-1, 1):
            w.rod([c + f * 32 * q + s * 14 * e, c + f * 42 * q + s * 50 * e, c + f * 62 * q + s * 58 * e - UP * 8], 10, 8, 26, JADE, normal=UP)


def build(w):
    ballend(w)
    furniture(w)
    walls(w)
    dunes(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=112, wide=150)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "knob", "eye", "brow", "mouth", "post", "sand", "track", "doorway", "door", "paper", "cornice", "stair", "banister", "chandelier", "bath", "piano", "gecko", "ceiling")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Strata", "cytoplasm": ("Grain", "streams"), "sky": "Sunburst"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Sidewinder", "element": "Mass", "count": 3},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Solifuge", "element": "Charge", "count": 3},
    {"species": "Scarab", "element": "Space", "count": 2},
]
HIVES = []
