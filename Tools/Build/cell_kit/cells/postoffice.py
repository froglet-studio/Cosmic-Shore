"""A village at the bottom of a lake, which is not where it used to be."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "postoffice"
SEED = 4957
NAME = "There Is a Pike in the Post Office"
DESCRIPTION = "They needed the water in the city. So they built a wall across the end of the valley, and they gave everybody a new house up the road with a proper bath, and they shut the gate, and it came up over the cabbages. It took a year and a half. Mrs. Tuck stayed until it was in at the door. She had some stamps to count. It is all still down there. There is a bus stop with a timetable. There is a red telephone box with perch in it, and washing line posts, and an orchard with no leaves on, and the church, which has got its spire just under the top so that boats have to know. On a very still night, people say, you can hear the bell. That is not the bell. It is the post office door. It has got a little bell on it, for customers. The core is the pike. He came for the minnows and he has stopped on. He is as long as a bath and he has a look at everybody that comes in over the top of the counter. He has never actually refused anybody. But they have not got any parcels, and he does not see why they are in here."
ORIGIN = {
    "maker": "a city that wanted a bath",
    "today": "if the door goes ding then look busy",
    "needs": "a street of small stone houses with chimneys and doors going round the bottom, a church with a tall spire, a telephone box, a bus stop with a bench, a post box, a humped bridge with nothing under it, bare apple trees, gate posts, an old car, ribbons of weed, shoals of minnows all turning together, light coming down in shafts, the top of the water high up with ripples on it, the bottom of a rowing boat with a fishing line hanging down, the great curved wall of the dam at the back, and in the middle the long flat face of a pike with far too many teeth",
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


def pike(w):
    """He does not see why they are in here."""
    w.part = "skin"
    def skin_(x, y, d):
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot(x - 0.52 * e, y - 0.40) < 0.17:
                    return None
            if abs(x) < 0.86 - 0.5 * abs(y + 0.30) and -0.50 < y < -0.10 + 0.05 * math.cos(3 * x):
                return None                                          # open, slightly
        if y < -0.45:
            return W.BLUE
        return GOLD if math.sin(9 * d[0] + 4 * d[2]) * math.sin(9 * d[1] - 5 * d[2]) > 0.42 else JADE
    coat(w, skin_, 1450, 490)
    w.part = "mouth"
    for i in range(-11, 12):
        for q in range(4):
            x = 0.074 * i
            y = -0.46 + 0.09 * q
            if abs(x) < 0.80 - 0.4 * abs(y + 0.30):
                p, n = spot(FACE, x, y, 440)
                w.plate(p, n, UP, (33, 14, 40), RUBY)
    w.part = "lip"
    for s0, y0, k in ((1, -0.06, -0.10), (-1, -0.53, 0.16)):
        P = [spot(FACE, 0.90 * x, y0 + k * x * x, 512)[0] for x in np.linspace(-1, 1, 23)]
        w.rod(P, 46, 32, 42, JADE if s0 > 0 else GOLD, normal=FACE)
    w.part = "tooth"
    for i in range(15):
        x = -0.72 + 0.103 * i
        for e in (-1, 1):
            y0 = (-0.10 - 0.10 * x * x) if e > 0 else (-0.49 + 0.16 * x * x)
            p, n = spot(FACE, x + 0.03 * e, y0, 524)
            L = 74 if (i + (e > 0)) % 3 == 0 else 46
            w.rod([p, p - UP * L * 0.55 * e + n * 10, p - UP * L * e + n * 4], 25, 18, 26, W.BLUE, normal=FACE, taper=lambda t: 1.2 - 0.9 * t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.52 * e, 0.40, [(96, 22, GOLD), (66, 20, RUBY), (36, 18, W.BLUE)], 512)
    w.part = "nostril"
    for e in (-1, 1):
        p, n = spot(FACE, 0.16 * e, 0.20, 512)
        w.ring(p, n, 25, 18, 13, 9, RUBY)
    w.part = "cap"                                                   # it was on the counter
    c = W.unit(UP + FACE * 0.30) * 530
    g = W.unit(UP + FACE * 0.42)
    for q, (R, t) in enumerate(((150, RUBY), (158, RUBY), (150, GOLD), (110, RUBY), (56, RUBY))):
        w.ring(c + g * (6 + 30 * q), g, R, 27, 24, int(math.tau * R / 40), t)
    for q in range(9):
        h = -0.9 + 0.225 * q
        o = W.unit(FACE - g * (FACE @ g))
        s = np.cross(g, o)
        w.plate(c + o * 196 * math.cos(h) + s * 190 * math.sin(h) - g * 8, W.unit(g + o * 0.3), o * math.cos(h) + s * math.sin(h), (44, 14, 66), RUBY)


def house(w, a, i):
    o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    B, D, H = 172, 120, 130
    c = on_(a, -520 + 14 * math.sin(3 * i), 850)
    t = (RUBY, GOLD, JADE)[i % 3]
    w.part = "house"
    for q in range(3):
        for k in range(5):
            x = -B / 2 + B * (k + 0.5) / 5
            if (k == 2 and q < 2) or (k in (0, 4) and q == 1):
                continue
            w.plate(c - o * D / 2 + s * x + UP * (22 + 43 * q), o, UP, (31, 18, 39), W.BLUE)
        for e in (-1, 1):
            for k in range(3):
                w.plate(c + s * (B / 2 + 8) * e + o * (k - 1) * 38 + UP * (22 + 43 * q), s, UP, (34, 18, 39), W.BLUE)
    for e in (-1, 1):
        for q in range(4):
            y = H + 12 + 27 * q
            z = (D / 2 + 26) * (1 - q / 4.2)
            for k in range(5):
                w.plate(c + o * z * e + s * (-B / 2 - 12 + (B + 24) * (k + 0.5) / 5) + UP * y, W.unit(UP * 0.72 + o * 0.7 * e), s, (31, 13, 36), t if (q + k) % 4 else W.BLUE)
    w.part = "door"
    w.plate(c - o * (D / 2 + 4) + UP * 40, o, UP, (30, 15, 76), t)
    for e in (-1, 1):
        w.ring(c - o * (D / 2 + 2) + s * 69 * e + UP * 65, o, 15, 14, 8, 8, GOLD)
    w.part = "chimney"
    for q in range(3):
        w.plate(c + s * 62 + UP * (232 + 27 * q), UP, s, (34, 25, 34), RUBY if q == 2 else W.BLUE)


def church(w):
    w.part = "church"
    a = 4.05
    o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    c = on_(a, -540, 800)
    for q in range(9):
        for k in range(12):
            g = math.tau * k / 12
            n = o * math.cos(g) + s * math.sin(g)
            r = 74 / max(abs(math.cos(g)), abs(math.sin(g)))
            m = o if abs(math.cos(g)) > abs(math.sin(g)) else s
            if q == 6 and k % 3 == 0:
                continue
            w.plate(c + UP * (30 + 50 * q) + n * r, m, UP, (38, 22, 45), GOLD if q in (5, 8) else W.BLUE)
    for q in range(10):
        r = 70 * (1 - q / 10.5)
        w.ring(c + UP * (496 + 42 * q), UP, r, 38, 16, max(5, int(math.tau * r / 34)), RUBY if q % 3 else GOLD)
    w.rod([c + UP * 920, c + UP * 985], 11, 11, 30, GOLD, normal=o)
    w.ring(c + UP * 330 - o * 90, o, 44, 14, 14, 15, GOLD)


def street(w):
    A = [0.42, 0.08, -0.28, -0.66, -1.04, -1.46, 3.58, 3.24, 2.88, 2.54]
    for i, a in enumerate(A):
        house(w, a, i)
    church(w)
    w.part = "road"
    for i in range(3):
        for k in range(70):
            a = math.tau * k / 70
            w.plate(on_(a, -596 - 8 * i, 690 - 62 * i), UP, on_(a, 0, 1), (58, 15, (690 - 62 * i) * math.tau / 70 * 0.9), W.BLUE if (i + k) % 6 else JADE)
    w.part = "box"                                                   # with perch in it
    c = np.array([-470.0, -590.0, 600.0])
    for q in range(5):
        for e in (-1, 1):
            for h in (-1, 1):
                w.plate(c + np.array([42.0 * e, 24 + 46 * q, 42.0 * h]), Z, UP, (18, 18, 43), RUBY)
            w.plate(c + np.array([0, 46 * q + 4, 44.0 * e]), Z, X, (12, 12, 62), RUBY)
    w.plate(c + UP * 246, UP, X, (112, 26, 112), RUBY)
    w.plate(c + UP * 274, UP, X, (78, 20, 78), RUBY)
    for q in range(4):
        w.rod([c + UP * (50 + 46 * q) - X * 20, c + UP * (52 + 46 * q) + X * 20], 21, 12, 20, GOLD, normal=Z)
    w.part = "bus stop"
    c = np.array([470.0, -596.0, 590.0])
    w.rod([c, c + UP * 230], 14, 14, 46, JADE, normal=Z)
    w.ring(c + UP * 268, Z, 38, 16, 22, 12, RUBY)
    w.plate(c + UP * 268, Z, X, (15, 14, 74), W.BLUE)
    w.plate(c + UP * 130 + Z * 14, Z, UP, (48, 10, 66), GOLD)
    for q in range(2):
        w.plate(c + np.array([-120.0, 42 + 34 * q, -20.0 * q]), UP if q == 0 else Z, X, (40, 13, 150), GOLD)
    w.part = "tree"
    for i, a in enumerate((0.72, 2.24, 0.98)):
        c = on_(a, -590, 620 + 30 * i)
        w.rod([c, c + UP * 90 + X * 8, c + UP * 170], 26, 26, 44, GOLD, normal=Z, taper=lambda t: 1.2 - 0.4 * t)
        for k in range(7):
            g = 2.399 * k + i
            b = c + UP * (110 + 11 * k)
            e = b + on_(g, 74, 84)
            w.rod([b, (b + e) / 2 + UP * 8, e, e + on_(g + 0.7, 40, 34)], 14, 13, 34, GOLD, normal=UP + X * 0.1, taper=lambda t: 1.1 - 0.6 * t)


def lake(w):
    w.part = "top"                                                   # of the water
    for i in range(7):
        R = 120 + 122 * i
        y = 690 + 0 * i
        n = int(math.tau * R / 66)
        for k in range(n):
            g = math.tau * k / n
            h = y + 16 * math.sin(5 * g + 2 * i)
            c = on_(g, h, R)
            if np.linalg.norm(c) < 1120:
                w.plate(c, W.unit(UP + on_(g, 0, 0.25 * math.sin(3 * g + i))), on_(g, 0, 1), (54, 12, 58), JADE if i % 2 else W.BLUE)
    w.part = "boat"
    p, f, u, s = loose(np.array([430.0, 640.0, 420.0]), UP, W.unit(np.array([0.8, 0, -0.5])))
    for q in range(4):
        for e in (-1, 1):
            w.rod([p(-150, 18 * q, 5 * e), p(-70, 18 * q - 8, (18 + 17 * q) * e), p(50, 18 * q - 8, (20 + 17 * q) * e), p(156, 20 * q + 8, 5 * e)], 22, 12, 52, RUBY if q % 2 else GOLD, normal=u)
    b = p(170, 60, 0)
    w.rod([b, b - UP * 200, b - UP * 420], 7, 7, 46, W.BLUE, normal=Z)
    w.rod([b - UP * (430 + 34 * math.sin(h)) + X * 26 * (1 - math.cos(h)) for h in np.linspace(0, math.pi, 7)], 9, 9, 20, GOLD, normal=Z)
    w.part = "shaft"
    for i in range(9):
        a = 2.3 + 0.62 * i
        b = on_(a, 650, 560)
        e = on_(a + 0.10, -120, 700)
        if math.sin(a) > 0.7:
            continue
        w.rod([b + (e - b) * t for t in np.linspace(0, 1, 12)], 40, 8, 58, W.BLUE, normal=on_(a, 0, 1), taper=lambda t: 1.1 - 0.7 * t)
    w.part = "minnow"
    for j, (a0, y0, r0) in enumerate(((0.25, 180, 820), (2.9, 260, 800), (4.8, 120, 780), (5.7, 330, 760))):
        for i in range(44):
            t = i / 44
            a = a0 + 0.72 * (t - 0.5) + 0.05 * math.sin(7 * i)
            c = on_(a, y0 + 120 * math.sin(2 * math.pi * t) + 46 * math.sin(2.4 * i), r0 + 60 * math.sin(1.7 * i))
            f = W.unit(on_(a + math.pi / 2, 0.75 * math.cos(2 * math.pi * t), 1))
            w.rod([c - f * 22, c + f * 22], 16, 8, 21, (JADE, GOLD, RUBY, JADE)[j], normal=on_(a, 0, 1), taper=lambda x: 0.6 + 0.6 * x)
    w.part = "dam"
    for q in range(12):
        y = -470 + 74 * q
        for k in range(25):
            a = -math.pi / 2 - 0.62 + 1.24 * k / 24
            c = on_(a, y, 1050 - 0.05 * abs(y))
            if np.linalg.norm(c) < 1140:
                w.plate(c, on_(a, 0, 1), UP, (50, 30, 67), RUBY if q == 11 or (q % 4 == 0 and k % 6 == 0) else W.BLUE)
    w.part = "weed"
    for i in range(24):
        a = 0.13 + math.tau * i / 24
        if math.sin(a) > 0.80:
            continue
        c = on_(a, -560, 1000)
        P = [c + UP * 96 * j + on_(a + math.pi / 2, 0, 30 * math.sin(0.9 * j + i)) - on_(a, 0, 5 * j) for j in range(6 + i % 4)]
        w.rod(P, 34, 9, 56, JADE, normal=on_(a, 0, 1), taper=lambda t: 1.1 - 0.7 * t)


def build(w):
    pike(w)
    street(w)
    lake(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "skin", "mouth", "lip", "tooth", "eye", "nostril", "cap", "house", "door", "chimney", "church", "road", "box", "bus stop", "tree", "top", "boat", "shaft", "minnow", "dam", "weed")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Shoal", "cytoplasm": ("Mailroom", "streams"), "sky": "Steeples"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
