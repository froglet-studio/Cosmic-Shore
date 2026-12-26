"""A hole under a motor museum, at a quarter to six in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, angle, line

KEY = "alleightwereclean"
SEED = 4391
NAME = "All Eight Were Very Clean"
DESCRIPTION = "There is a museum of very fast cars, and nobody is allowed to touch them. They are polished every night. They stand on a big shiny floor with a rope round them, and a small notice. Nobody knew that there was a cave under the floor. It had been there for a good deal longer than the cars had. At a quarter to six in the morning, when there was only the camera looking, the floor sat down. Eight of them went in, one after another, nose first, quite slowly, with their lights on. The rope went too. Nobody was hurt. The man who does the polishing came in at eight, and stood on the edge for some time with his cloth. The core is a wheel. It came off the oldest one, and it is the only part of her that is still going round. And do you know, twice as many people come now. They have left two of them down there, and they are not allowed to clean them."
ORIGIN = {
    "maker": "some rainwater, some soft rock and a very heavy hobby",
    "today": "if the floor sounds hollow then do not put anything shiny on it",
    "needs": "a deep raw hole with layers of floor tiles and earth broken off all round the top of it, eight low shiny sports cars in three colours lying at every angle on slabs and heaps with their headlights still on, one of them hanging over the edge by its back wheels, brass posts and a red rope trailing down, broken floor like big biscuits, a man at the top with a cloth, and one huge wire wheel in the middle with its tyre on",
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


def wheel(w):
    """The only part of her that is still going round."""
    s = np.cross(UP, FACE)
    w.part = "tyre"
    rows = 27
    for i in range(rows):
        th = math.pi * (i + 0.5) / rows
        if th < 0.98 or th > math.pi - 0.98:
            continue
        n = int(math.tau * math.sin(th) * 497 / 60)
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            o = s * math.cos(g) + UP * math.sin(g)
            d = FACE * math.cos(th) + o * math.sin(th)
            wall_ = th < 1.12 or th > math.pi - 1.12
            t = GOLD if wall_ else RUBY if (k + i // 2 * 2) % 4 else JADE
            f = np.cross(d, o)
            w.plate(d * (500 + (16 if (k + i) % 2 and not wall_ else 0)), d, W.unit(f + 0.45 * (-1) ** i * np.cross(d, f)), (57, 22, 48), t)
    w.part = "rim"
    for e in (-1, 1):
        c = FACE * 292 * e
        w.ring(c, FACE, 398, 46, 30, 44, GOLD)
        w.ring(FACE * 400 * e, FACE, 270, 30, 22, 30, JADE)
    w.part = "spoke"
    for k in range(48):
        g = math.tau * k / 48
        o = s * math.cos(g) + UP * math.sin(g)
        g2 = g + 0.34 * (-1) ** k
        q = s * math.cos(g2) + UP * math.sin(g2)
        A, B = FACE * 502 + q * 92, FACE * 330 + o * 380
        pts = [A, A * 0.5 + B * 0.5, B]
        pts = [p * max(1, 505 / np.linalg.norm(p)) for p in pts]
        w.rod(pts, 13, 11, 62, W.BLUE if k % 2 else GOLD, normal=FACE)
    w.part = "hub"
    for R, h, t in ((104, 510, GOLD), (74, 534, RUBY), (42, 556, GOLD)):
        w.ring(FACE * h, FACE, R, 34, 28, max(9, int(R / 6)), t)
    for k in range(3):                                               # with two ears, to spin it off
        g = math.tau * k / 3 + math.pi / 2
        o = s * math.cos(g) + UP * math.sin(g)
        w.rod([FACE * 566 + o * 40, FACE * 578 + o * 130], 36, 22, 42, JADE, normal=FACE, taper=lambda t: 0.8 + 0.5 * t)


def car(w, c, f, u, k, t, t2):
    """Low, and very fast."""
    p, f, u, s = loose(c, u, f)
    P = lambda x, y, z=0: p(x * k, y * k, z * k)
    prof = [(-150, 40), (-142, 62), (-112, 74), (-80, 80), (-50, 104), (-14, 112), (16, 104), (44, 78), (92, 66), (136, 50), (152, 34)]
    w.part = "body"
    for (x0, y0), (x1, y1) in zip(prof, prof[1:]):
        a, b = P(x0, y0), P(x1, y1)
        d = W.unit(b - a)
        n = np.cross(s, d) * -1
        if n @ u < 0:
            n = -n
        glass = 0 <= x0 + 60 < 80 or (16 <= x0 < 44)
        wide = 96 if y0 + y1 > 190 else 124
        for z in (-1, 0, 1):
            w.plate((a + b) / 2 + s * z * wide / 3 * k, n, d, (wide / 3 * k * 0.93, 12, np.linalg.norm(b - a) * 0.92), W.BLUE if glass and y0 + y1 > 175 else t2 if z == 0 else t)
    for e in (-1, 1):
        for x0, x1, y0, y1 in ((-150, -112, 26, 64), (-66, -24, 22, 72), (-24, 18, 22, 72), (18, 62, 22, 68), (118, 152, 22, 46)):
            w.plate(P((x0 + x1) / 2, (y0 + y1) / 2, 64 * e), s * e, f, ((y1 - y0) * k * 0.92, 9, (x1 - x0) * k * 0.92), t)
        w.part = "carwheel"
        for x in (-89, 90):
            for R, b, tt in ((30, 13, W.BLUE), (15, 13, GOLD)):
                w.ring(P(x, 26, 62 * e), s * e, R * k, 25 * k, b * k * 0.8, 13 if R > 20 else 7, tt)
        w.part = "lamp"
        c2 = P(153, 45, 42 * e)
        w.ring(c2, f, 13 * k, 12, 9 * k, 8, GOLD)
        for q in range(2):
            for z in (-1, 1):
                w.plate(P(190 + 46 * q, 45, 42 * e + (9 + 7 * q) * z), s, W.unit(f + s * 0.16 * z), (9, 6, 40), GOLD)
        w.part = "body"
    w.part = "bumper"
    for x in (-160, 160):
        w.rod([P(x, 28, -60), P(x + 4 * np.sign(x), 28, 0), P(x, 28, 60)], 15, 12, 44, GOLD, normal=u)


CARS = [  # place, nose, roof, size
    ((490, -330, 590), (-0.93, -0.22, 0.20), (-0.15, 0.85, 0.5), 1.55, RUBY, GOLD),
    ((-570, -190, 520), (0.85, 0.38, 0.2), (-0.38, 0.8, 0.45), 1.5, JADE, GOLD),
    ((-90, -760, 420), (0.95, 0.10, 0.2), (0.05, 0.85, 0.5), 1.5, GOLD, RUBY),
    ((690, -430, -80), (0.1, -0.5, 0.9), (-0.7, 0.6, 0.2), 1.20, JADE, GOLD),
    ((-720, -330, -200), (0.3, 0.75, 0.6), (0.6, 0.4, -0.5), 1.20, RUBY, W.BLUE),
    ((160, -700, -520), (-0.8, 0.45, 0.1), (0.3, 0.8, 0.3), 1.25, GOLD, JADE),
    ((-160, 60, -830), (0.6, -0.7, 0.1), (0.3, 0.3, 0.8), 1.25, RUBY, JADE)]


def floor_up_there(w):
    """The floor sat down."""
    r = np.random.default_rng(6)
    w.part = "tile"
    for ring_, y in enumerate((735, 700, 664, 628)):
        R1 = math.sqrt(1092 ** 2 - y * y)
        for k in range(46):
            a = math.tau * k / 46
            depth = 110 + 58 * math.sin(3 * a + 1) + 34 * math.sin(7 * a) - 26 * ring_
            for q in range(max(1, int(depth / 62))):
                R = R1 - 30 - 62 * q
                w.plate(on_(a, y, R), UP, np.cross(UP, on_(a, 0, 1)), (57, 24, math.tau * R / 46 * 0.92), ((GOLD if (k + q) % 2 else W.BLUE), RUBY, W.BLUE, JADE)[ring_])
    w.part = "post"                                                  # the rope went too
    P = []
    for i in range(7):
        a = 0.9 - 0.42 * i
        y = 770 - (0 if i < 4 else 190 * (i - 3))
        R = math.sqrt(1092 ** 2 - y * y) - (90 if i < 4 else 170)
        c = on_(a, y, R)
        up = UP if i < 4 else W.unit(UP * 0.5 + on_(a + 1, 0, 1))
        w.rod([c, c + up * 104], 17, 17, 38, GOLD, normal=X)
        ball(w, c + up * 118, 17, up, GOLD, 18, 8)
        w.ring(c, up, 30, 12, 14, 9, GOLD)
        P.append(c + up * 92)
    w.part = "rope"
    for a, b in zip(P, P[1:]):
        w.rod([a, a * 0.75 + b * 0.25 - UP * 42, (a + b) / 2 - UP * 58, a * 0.25 + b * 0.75 - UP * 42, b], 17, 17, 40, RUBY, normal=UP)
    a = 2.25                                                         # nearly in
    c = on_(a, 742, 640)
    car(w, c, W.unit(-on_(a, 0, 1) * 0.8 - UP * 0.62), W.unit(UP * 0.8 - on_(a, 0, 1) * 0.6), 1.20, JADE, RUBY)
    g = on_(0.72, 760, 690)
    person(w, g, UP, W.unit(-g * np.array([1, 0, 1])), RUBY, k=1.7, arms=((0.9, -0.2), (0.4, -0.9)))
    w.part = "cloth"
    w.plate(g + W.unit(-g * np.array([1, 0, 1])) * 70 + UP * 84, UP + X * 0.2, X, (34, 7, 40), GOLD)
    for i in range(16):                                              # daylight
        a = math.tau * i / 16
        for q in range(4):
            w.part = "light"
            w.plate(on_(a, 930 - 78 * q, 235 + 26 * q), on_(a, 0, 1), W.unit(on_(a, -1, 0.33)), (12, 6, 52), GOLD)


def rubble(w):
    r = np.random.default_rng(13)
    for i in range(260):
        a, R = 2.39996 * i, 900 * math.sqrt((i + 0.5) / 260)
        y = -math.sqrt(1092 ** 2 - R * R) + 60 + 95 * max(0, math.sin(2 * a + 1)) * R / 900
        c = on_(a, y, R)
        if np.linalg.norm(c) < 560:
            continue
        w.part = "slab"
        big = r.uniform(46, 96)
        n = W.unit(UP + r.normal(0, 0.42, 3))
        al = on_(r.uniform(0, 6), 0, 1)
        w.plate(c, n, al, (big, 18, big * r.uniform(0.7, 1.2)), (W.BLUE, W.BLUE, GOLD, W.BLUE, RUBY)[i % 5])
    w.part = "slab"
    for c, f, u, k, t, t2 in CARS:
        c, u = np.array(c, float), W.unit(np.array(u, float))
        f = W.unit(np.array(f) - u * (np.array(f) @ u))
        s = np.cross(u, f)
        for x in (-1, 0, 1):
            for z in (-1, 1):
                w.plate(c - u * 26 + f * 118 * x * k + s * 58 * z * k, u, f, (108 * k, 26, 108 * k), W.BLUE)


def build(w):
    wheel(w)
    for c, f, u, k, t, t2 in CARS:
        car(w, np.array(c, float), np.array(f, float), W.unit(np.array(u, float)), k, t, t2)
    floor_up_there(w)
    rubble(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138, hole=lambda d: d[1] > 0.955)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tyre", "rim", "spoke", "hub", "body", "carwheel", "lamp", "bumper", "tile", "post", "rope", "light", "cloth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Stitches", "cytoplasm": ("Ash", "streams"), "sky": "Hush"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Cockroach", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
