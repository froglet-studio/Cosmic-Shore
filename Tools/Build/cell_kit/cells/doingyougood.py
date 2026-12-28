"""A hotel in a cave, with mud in it, and nobody is to talk."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "doingyougood"
SEED = 4967
NAME = "This Is Doing You Good"
DESCRIPTION = "You get into the bath and it is full of mud. It has come up from a long way down and it is as warm as a cat. They told you to lie back. You lay back, and it held you up. Somebody has put a slice of cucumber on each of your eyes, so that is the end of looking about. It has got minerals in it. Nobody has ever said which. The Countess comes every September for her knees. Mr. Abel comes for his back. There is a man at the end who was only looking for the station. They have all been told not to talk, and there is a sort of blop, now and then, and nobody says whose it was. In the last bath there is a hippopotamus. She got here on the Tuesday, and she got in, and she shut her eyes. The girl with the towels has thought about it, and has gone to get some more cucumber. The core is the Countess. She has been in for forty minutes. She feels a great deal better, and she would like somebody to get her out."
ORIGIN = {
    "maker": "a warm hill and a person with a bucket",
    "today": "if it goes blop then look at the ceiling",
    "needs": "round stone baths all round the walls on two steps each with a head sticking out of the mud in a towel with cucumber on its eyes, a very large hippopotamus in one of them, mud running from spouts in the shape of lions, bubbles coming up and going pop, a girl with a tower of towels, slippers in pairs, a row of robes on hooks, arches with tiles, steam, potted palms, a clock that says ten to three, a bell to ring, and in the middle the great calm face of a countess with a towel round her head and mud up to her chin",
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


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)


def countess(w):
    """She would like somebody to get her out."""
    w.part = "skin"
    def skin_(x, y, d):
        if d[1] > 0.44 or d[1] < -0.62:
            return None
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot(x - 0.36 * e, y - 0.14) < 0.20:
                    return None
                if math.hypot(x - 0.58 * e, y + 0.22) < 0.13:
                    return RUBY
        return W.BLUE
    coat(w, skin_, 1100, 490)
    w.part = "towel"                                                 # wound round and round
    for q in range(9):
        P = []
        for t in np.linspace(0, 1, 40):
            a = math.tau * t + 0.5 * q
            la = 0.50 + 0.115 * q + 0.10 * math.sin(a + 0.8)
            P.append(at(min(1.5, la), a) * (512 + 22 * math.sin(0.35 * q * 3)))
        w.rod(P, 58, 30, 54, (W.BLUE, GOLD, RUBY)[q % 3], normal=lambda p: W.unit(p))
    p = at(1.12, math.pi / 2) * 600
    ball(w, p, 74, UP, W.BLUE, 28, 14)
    w.part = "cucumber"
    for e in (-1, 1):
        p, n = spot(FACE, 0.36 * e, 0.14, 520)
        a, b = W.tangent_pair(n)
        w.ring(p, n, 92, 24, 14, 24, JADE)
        for R, m in ((68, 17), (44, 11)):
            w.ring(p, n, R, 18, 21, m, W.BLUE)
        for k in range(8):
            g = math.tau * k / 8
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(p + o * 57 + n * 15, n, o, (11, 10, 27), JADE)
        w.ring(p, n, 18, 18, 16, 6, JADE)
    w.part = "nose"
    p, n = spot(FACE, 0, -0.10, 524)
    ball(w, p, 48, UP, W.BLUE, 22, 10, tall=1.2)
    w.part = "mouth"
    for s0, k in ((1, 0.05), (-1, -0.06)):
        P = [spot(FACE, 0.24 * x, -0.42 + 0.05 * x * x + k * (1 - x * x) * (1 - 0.45 * math.cos(6 * x) * (s0 > 0)), 514)[0] for x in np.linspace(-1, 1, 11)]
        w.rod(P, 25, 22, 27, RUBY, normal=FACE)
    w.part = "mud"                                                   # up to her chin
    for q in range(5):
        R = 486 + 54 * q
        n = int(math.tau * R / 74)
        for k in range(n):
            g = math.tau * (k + 0.5 * (q % 2)) / n
            c = on_(g, -372 - 9 * q + 11 * math.sin(4 * g + 1.3 * q), R - 100)
            w.plate(c, UP, on_(g, 0, 1), (47, 24, 65), GOLD if q in (1, 4) else JADE)


def bath(w, c, o, i, big=False):
    s = W.unit(np.cross(UP, o))
    k = 1.55 if big else 1.0
    t = (RUBY, JADE, GOLD)[i % 3]
    w.part = "bath"
    for q in range(3):
        R = (76 + 9 * q) * k
        w.ring(c + UP * 34 * q * k, UP, R, 31 * k, 17, int(math.tau * R / 42), t if q == 2 else W.BLUE)
    w.ring(c + UP * 66 * k, UP, 56 * k, 13, 34 * k, int(math.tau * 56 * k / 40), GOLD if t != GOLD else RUBY)
    if big:
        return
    w.part = "guest"
    h = c + UP * 112 + o * 12
    ball(w, h, 36, UP, W.BLUE, 20, 10)
    for q in range(3):
        w.ring(h + UP * (24 + 17 * q), UP, 39 - 9 * q, 16, 13, 10 - 2 * q, (GOLD, RUBY, JADE)[(i + 1) % 3])
    for e in (-1, 1):
        w.plate(h - o * 37 + s * 15 * e + UP * 5, o, UP, (17, 9, 17), JADE)


def baths(w):
    for lay, (y, r, n) in enumerate(((-520, 860, 17), (-190, 960, 19))):
        for i in range(n):
            a = 2.30 + 4.95 * i / (n - 1) - 0.06
            if math.sin(a) > 0.70:
                continue
            if lay == 0 and i == 1:
                continue
            bath(w, on_(a, y, r), on_(a, 0, 1), i + lay)
        w.part = "step"
        for k in range(74):
            a = math.tau * k / 74
            if math.sin(a) > 0.80 and lay:
                continue
            for q_ in (-49, 49):
                w.plate(on_(a, y - 34, r - 8 + q_), UP, on_(a, 0, 1), (90, 15, math.tau * (r - 53 + q_) / 74 * 0.93), W.BLUE if k % 5 else RUBY)
    w.part = "hippo"
    c = np.array([-560.0, -560.0, 520.0])
    o = W.unit(np.array([-0.5, 0, -0.85]))
    bath(w, c, o, 1, big=True)
    w.part = "hippo"
    f, s = -o, W.unit(np.cross(UP, -o))
    ball(w, c + UP * 150 - f * 20, 92, UP, RUBY, 33, 17, tall=0.8)
    h = c + UP * 172 + f * 84
    ball(w, h, 66, UP, RUBY, 29, 14, tall=0.85)
    ball(w, h + f * 62 - UP * 16, 58, UP, RUBY, 28, 13, tall=0.75)
    for e in (-1, 1):
        w.ring(h + f * 104 + UP * 26 + s * 26 * e, W.unit(f + UP * 0.7), 14, 12, 9, 7, GOLD)
        w.plate(h + UP * 54 + s * 32 * e + f * 28, W.unit(f * 0.8 + UP), s, (34, 11, 34), JADE)
        w.ring(h - f * 24 + UP * 66 + s * 42 * e, W.unit(f + s * e * 0.4), 17, 11, 11, 8, GOLD)


def about(w):
    w.part = "girl"
    c = np.array([520.0, -620.0, 560.0])
    g = W.unit(np.array([-0.55, 0, 0.8]))
    person(w, c, UP, g, JADE, legs=GOLD, k=2.4, arms=((1.45, 0.2), (1.45, 0.2)))
    for q in range(9):
        w.plate(c + UP * (124 + 29 * q) + g * 92 + X * 5 * math.sin(2 * q), UP, g, (70, 24, 98), (W.BLUE, RUBY, W.BLUE, GOLD)[q % 4])
    w.part = "slipper"
    for i in range(14):
        a = 2.3 + 0.38 * i
        for e in (-1, 1):
            c = on_(a, -574, 690) + on_(a + math.pi / 2, 0, 22 * e)
            w.plate(c, UP, on_(a, 0, 1), (54, 12, 26), GOLD if i % 2 else JADE)
            w.plate(c + UP * 15 - on_(a, 0, 12), UP, on_(a, 0, 1), (22, 13, 28), RUBY)
    w.part = "arch"
    for i in range(15):
        a = math.tau * (i + 0.5) / 15
        if math.sin(a) > 0.86:
            continue
        s = on_(a + math.pi / 2, 0, 1)
        for k in range(15):
            g = math.pi * k / 14
            w.plate(on_(a, 210 + 178 * math.sin(g), 1025 - 60 * math.sin(g)) + s * 186 * math.cos(g), on_(a, 0, 1), s * math.sin(g) - UP * math.cos(g), (34, 34, 38), (RUBY, GOLD)[k % 2])
        w.part = "lion"
        c = on_(a, 156, 1010)
        o = on_(a, 0, 1)
        ball(w, c, 34, UP, GOLD, 18, 9)
        for k in range(10):
            g = math.tau * k / 10
            w.plate(c + (s * math.cos(g) + UP * math.sin(g)) * 47 + o * 4, o, s * math.cos(g) + UP * math.sin(g), (26, 13, 22), RUBY)
        w.rod([c - o * 32 - UP * 12, c - o * 62 - UP * 50, c - o * 70 - UP * 150, c - o * 72 - UP * 260], 27, 20, 44, JADE, normal=s)
        w.part = "arch"
    w.part = "bubble"
    for i in range(34):
        a = 2.399 * i
        c = on_(a, -250 + 24 * (i % 19), 610 + 60 * math.sin(3 * i))
        if c[2] > 480 and abs(c[0]) < 300:
            continue
        R = 15 + 14 * abs(math.sin(2.3 * i))
        w.ring(c, UP, R, 13, 11, max(6, int(math.tau * R / 15)), JADE if i % 2 else W.BLUE)
        w.ring(c, X, R, 13, 11, max(6, int(math.tau * R / 15)), JADE if i % 2 else W.BLUE)
    w.part = "roof"
    courses(w, lambda d, i, k: W.BLUE if (i + k // 3) % 7 else RUBY, lo=0.42, hi=1.36, base=1140, tall=84, wide=88, bump=lambda d: 14 * math.sin(10 * d[0]) * math.sin(9 * d[2]))
    w.part = "drip"
    for i in range(17):
        a = 2.399 * i
        c = on_(a, 880, 180 + 26 * i)
        if np.linalg.norm(c) > 1080:
            c = c * 1070 / np.linalg.norm(c)
        L = 110 + 90 * abs(math.sin(1.9 * i))
        w.rod([c, c - UP * L * 0.5, c - UP * L], 44, 40, 48, W.BLUE if i % 3 else GOLD, normal=X, taper=lambda t: 1.2 - 1.0 * t)


def build(w):
    countess(w)
    about(w)
    baths(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skin", "towel", "cucumber", "nose", "mouth", "mud", "bath", "guest", "step", "hippo", "girl", "slipper", "arch", "lion", "bubble", "roof", "drip")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Foam", "cytoplasm": ("Splashing", "clumps"), "sky": "Pigsmight"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
