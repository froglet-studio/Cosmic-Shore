"""The laundry under a very big hotel, at the bottom of the chute."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, line, Big

KEY = "halfpastnine"
SEED = 5033
NAME = "The Sheets Come Down at Half Past Nine"
DESCRIPTION = "There are four hundred rooms up there. At half past nine somebody opens a small door on every floor, and pushes. You hear it before you see it. Then it all comes down at once, sheets and sheets, and pillow cases, and a hundred and sixty towels, and it makes a noise like a big bird sitting down. Mrs. Oyelaran has been here for thirty years. She can tell you what sort of a night they have had on every floor. She has found a set of teeth, and a trumpet, and four rings, and a letter that she did not read, and a boy from room 212 who said that it was the best thing in the hotel. They let him go again. The machines all have names. The core is Big Doris. She is the oldest one, and she walks when she is spinning, so there are two men whose job it is to lean on her. She has eaten nine hundred socks. It is only ever the one. She has not got anything to say about it, and her mouth is full."
ORIGIN = {
    "maker": "a hotel, and a great many people who have had breakfast in bed",
    "today": "if you hear it coming then stand to one side",
    "needs": "a wide square chute coming down out of the roof with white sheets pouring out of it and opening like big slow birds, walls of round washing machines with coloured washing going round in every one, a rail of shirts going past with nobody in them, baskets on wheels heaped up, copper pipes and steam, two people folding a sheet between them, somebody ironing, a boy coming out of the chute with his arms up, and in the middle a huge old washing machine with two dials for eyes and a round glass door for a mouth and socks going round in it",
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


def doris(w):
    """She has not got anything to say about it."""
    w.part = "drum"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if math.hypot(x, y + 0.24) < 0.60:
                return None
            for e in (-1, 1):
                if math.hypot(x - 0.42 * e, y - 0.60) < 0.17:
                    return None
        if abs(d[1] + 0.86) < 0.05 or abs(d[2] + 0.35) < 0.045:
            return GOLD
        return RUBY if d[2] < -0.40 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "door"
    a = W.unit(FACE * math.cos(-0.24) + UP * math.sin(-0.24))
    s1 = np.cross(UP, a); s1 = W.unit(s1)
    s2 = np.cross(a, s1)
    for R, q, t in ((292, 426, GOLD), (250, 446, RUBY)):
        w.ring(a * q, a, R, 60, 34, int(math.tau * R / 50), t)
    w.rod([a * 440 - s1 * 330 + s2 * 60, a * 470 - s1 * 350, a * 440 - s1 * 330 - s2 * 60], 40, 34, 44, RUBY, normal=a)
    w.part = "washing"                                               # it is only ever the one
    for j in range(5):
        for q in range(9):
            t = q / 8
            g = math.tau * j / 5 + 2.3 * t
            R = 34 + 172 * t
            c = a * (math.sqrt(478 ** 2 - R * R) + 10 * math.sin(3 * g)) + s1 * R * math.cos(g) + s2 * R * math.sin(g)
            f = -s1 * math.sin(g + 0.5) + s2 * math.cos(g + 0.5)
            w.plate(c, W.unit(a + 0.3 * math.sin(q) * f), f, (26 + 40 * t, 17, 36), (JADE, RUBY, GOLD, JADE, RUBY)[j])
    w.part = "dial"
    for e in (-1, 1):
        round_eye(w, 0.42 * e, 0.60, [(76, 20, GOLD), (50, 20, W.BLUE)], 508)
        p, n = spot(FACE, 0.42 * e, 0.60, 524)
        u = W.unit(np.cross(n, X) * -1 + X * 0.8 * e)
        w.rod([p - u * 34, p + u * 40], 18, 18, 36, RUBY, normal=n)
    for q in range(4):
        p, n = spot(FACE, -0.135 + 0.09 * q, 0.66, 512)
        w.plate(p, n, UP, (28, 20, 28), (JADE, GOLD, RUBY, JADE)[q])
    w.part = "foot"
    for i in range(4):
        b = on_(math.pi / 4 + math.pi / 2 * i, -420, 270)
        w.rod([b, b - UP * 90, b - UP * 160], 50, 50, 52, GOLD, normal=X)
        w.ring(b - UP * 176, UP, 56, 34, 26, 11, RUBY)
    w.part = "leaning"
    for e in (-1, 1):
        c = np.array([640.0 * e, -570.0, 40.0])
        person(w, c, W.unit(UP - X * 0.32 * e), -X * e, RUBY if e > 0 else JADE, legs=GOLD, k=2.9, arms=((1.3, 0.3), (1.3, 0.3)))


def machine(w, a, y, i):
    c = on_(a, y, 1000)
    f = W.unit(-c * np.array([1, 0.55, 1]))
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    t = (JADE, RUBY, GOLD)[i % 3]
    for e in (-1, 1):
        w.plate(c + s * 128 * e, s, u, (90, 18, 250), W.BLUE)
        w.plate(c + u * 134 * e, u, s, (90, 18, 250), W.BLUE)
    w.ring(c + f * 48, f, 92, 37, 22, 15, GOLD if t != GOLD else JADE)
    w.ring(c + f * 40, f, 66, 28, 14, 13, W.BLUE)
    for j in range(3):
        for q in range(3):
            g = math.tau * j / 3 + 0.75 * q + i
            R = 14 + 17 * q
            w.plate(c + f * 24 + s * R * math.cos(g) + u * R * math.sin(g), f, -s * math.sin(g + 0.4) + u * math.cos(g + 0.4), (17 + 5 * q, 13, 20), (JADE, RUBY, GOLD)[(i + j) % 3])
    for q in range(3):
        w.plate(c + f * 50 + u * 106 + s * (70 - 34 * q), f, u, (22, 14, 20), (GOLD, JADE, RUBY)[q])


def sheet(w, c, f, i, k=1.0):
    """One sheet, opening."""
    s = W.unit(np.cross(UP, f) + 1e-3 * X)
    n = W.unit(np.cross(f, s))
    for p in range(6):
        for q in range(5):
            x, y = (p - 2.5) * 46 * k, (q - 2) * 50 * k
            z = 34 * k * math.sin(0.9 * p + 0.8 * q + i) - 0.0011 * (x * x + y * y) / k
            g = W.unit(n - s * 0.55 * math.cos(0.9 * p + 0.8 * q + i) + s * x * 0.002 + f * y * 0.002)
            w.plate(c + s * x + f * y + n * z, g, f, (43 * k, 11, 46 * k), (JADE, RUBY, GOLD)[i % 3] if q % 2 == 0 else W.BLUE)


def laundry(w):
    w.part = "machine"
    i = 0
    for y in (-300, -20, 260):
        for k in range(14):
            a = math.pi / 2 + 0.86 + (math.tau - 1.72) * k / 13
            machine(w, a, y, i)
            i += 1
        i += 1
    w.part = "chute"
    c = np.array([0.0, 0.0, -160.0])
    for q in range(8):
        y = 640 + 58 * q
        for j in range(4):
            o = on_(math.pi / 2 * j, 0, 1)
            v = on_(math.pi / 2 * j + math.pi / 2, 0, 1)
            for p in range(5):
                w.plate(c + o * 250 + v * (p - 2) * 100 + UP * y, o, UP, (92, 20, 52), GOLD if q in (0, 1) else (RUBY if (q + p) % 4 == 0 else W.BLUE))
    w.part = "sheet"
    for i, (x, y, z) in enumerate(((-60, 900, -190), (90, 740, -130), (-330, 610, 190), (360, 600, 120), (60, 610, 330), (-560, 430, -330), (600, 380, -280), (-640, 330, 330), (650, 300, 390), (-120, 560, -560), (330, 500, -620))):
        sheet(w, np.array([x, y, z], float), W.unit(np.array([math.sin(2.1 * i), 0.45 * math.sin(1.3 * i), math.cos(2.1 * i)])), i, 0.95)
    w.part = "boy"
    person(w, np.array([-250.0, 760.0, 250.0]), W.unit(np.array([0.3, 1, 0.2])), Z, GOLD, legs=RUBY, k=1.7, arms=((0.2, 1.2), (0.2, 1.2)))
    w.part = "shirt"                                                 # with nobody in them
    P = [on_(a, 500, 830) for a in np.linspace(math.pi - 0.40, math.tau + 0.40, 44)]
    w.rod(P, 17, 17, 72, GOLD, normal=UP)
    for i in range(17):
        a = math.pi - 0.36 + (math.pi + 0.72) * i / 16
        c = on_(a, 420, 830)
        o, v = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        t = (RUBY, JADE)[i % 2]
        for q in range(3):
            w.plate(c - UP * 34 * q, W.unit(v + 0.1 * o), o, (32, 24, 82), t)
        for e in (-1, 1):
            w.rod([c + o * 46 * e + UP * 8, c + o * 66 * e - UP * 50], 26, 20, 32, t, normal=v)
        w.ring(c + UP * 46, v, 20, 16, 9, 7, GOLD)
    w.part = "basket"
    for i, a in enumerate((0.62, 0.16, -0.34, -0.95, -1.57, -2.20, -2.82, 2.96, 2.52)):
        c = on_(a, -560, 800)
        for q in range(3):
            w.ring(c + UP * 34 * q, UP, 66 + 9 * q, 32, 14, 15, GOLD if q % 2 == 0 else RUBY)
        for q in range(9):
            g = 2.4 * q
            w.plate(c + on_(g, 96 + 34 * math.cos(0.5 * q), 13 * math.sqrt(q)) , W.unit(on_(g, 1.5, 1)), on_(g + 1, 0.2, 1), (46, 16, 50), W.BLUE if q % 3 else JADE)
    w.part = "folding"
    for e in (-1, 1):
        c = np.array([-170.0 + 190 * e, -640.0, 700.0])
        person(w, c, UP, -X * e, (JADE, RUBY)[(e + 1) // 2], legs=W.BLUE, k=1.9, arms=((1.5, 0.2), (1.5, 0.2)))
    for q in range(5):
        w.plate(np.array([-170.0 + (q - 2) * 48, -486 - 26 * math.sin(math.pi * (q + 0.5) / 5), 700.0]), UP + X * 0.3 * (q - 2) / 2, X, (120, 12, 45), W.BLUE)
    w.part = "pipe"
    for i in range(9):
        a = math.pi - 0.3 + (math.pi + 0.6) * i / 8
        w.rod([on_(a, 440, 960), on_(a, 560, 930), on_(a + 0.14, 650, 860), on_(a + 0.14, 790, 740)], 34, 34, 56, RUBY if i % 2 else GOLD, normal=on_(a, 0, 1))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)


def build(w):
    doris(w)
    laundry(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "drum", "door", "washing", "dial", "foot", "leaning", "machine", "chute", "sheet", "boy", "shirt", "basket", "folding", "pipe", "floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Washing", "cytoplasm": ("Linen", "clumps"), "sky": "Allofithis"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
