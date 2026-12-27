"""A mine at the top of the mountains, which is where the blue comes from."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "thebluemine"
SEED = 4909
NAME = "They Walked Here for Six Thousand Years for the Blue"
DESCRIPTION = "There is one valley. You go up it until there is no more valley, and then there is a ladder. Everybody who ever wanted a proper blue has had to send somebody here. They light a fire against the rock until it is hot, and then they throw cold water on it, and it goes bang, and there is the blue. It has little gold specks in it. Then it goes down on a donkey. It takes the donkey nine days, and then there is another donkey. It went to a king who wore it on his eyelids in the grave. It went to a painter, who waited for two years. He got one spoonful. He looked at it for a week. Then he did the sky in something cheaper and kept the spoon for one coat, on one lady, and people still stop in front of it and do not know why they have stopped. The donkey would like it to be known that it was him. The core is the biggest piece that they ever found. They have left it where it was. It has got the whole night in it, and nobody could think who to send it to."
ORIGIN = {
    "maker": "a mountain that had an afternoon to spare",
    "today": "if it goes bang then hold your donkey",
    "needs": "dark rock walls with wide bright seams of blue running round and up them full of gold specks, fires stacked against the rock with tall flames and smoke, men throwing buckets of water, cracks, a ladder of notched logs, a file of donkeys with full baskets going down a path that goes round the wall, a painter on a stool holding out one spoon, a king asleep with blue on his eyelids, stars through the hole in the roof, and in the middle one great round stone with a night sky in it",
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


STARS = [(-0.62, 0.52), (-0.16, 0.66), (0.30, 0.48), (0.66, 0.12), (0.16, 0.02), (-0.34, 0.10), (-0.74, -0.22), (-0.24, -0.42), (0.24, -0.62), (0.62, -0.42)]


def stone(w):
    """It has got the whole night in it."""
    w.part = "stone"
    def skin_(x, y, d):
        if d @ FACE > 0.42:
            return W.BLUE
        v = math.sin(4.2 * d[0] + 2.6 * d[1] + 1.2 * math.sin(3 * d[2])) + 0.5 * math.sin(7 * d[1] - 3 * d[2])
        if abs(v) < 0.13:
            return RUBY
        return JADE if v > 0.80 else W.BLUE
    coat(w, skin_, 1500, 486)
    w.part = "fleck"
    for i in range(170):
        z = 1 - 2 * (i + 0.5) / 170
        a = 2.399 * i
        d = np.array([math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a)])
        if d @ FACE > 0.42:
            continue
        k = 13 + 11 * abs(math.sin(5.3 * i))
        s, v = W.tangent_pair(d)
        w.plate(d * 512, d, W.unit(s * math.cos(i) + v * math.sin(i)), (k, 13, k), GOLD)
    w.part = "star"
    for i, (x, y) in enumerate(STARS):
        p, n = spot(FACE, x, y, 522)
        s, v = W.tangent_pair(n)
        L = 104 if i in (0, 4, 8) else 76
        for q in range(8):
            g = math.tau * q / 8
            o = s * math.cos(g) + v * math.sin(g)
            w.rod([p + o * 13, p + o * (L if q % 2 == 0 else L * 0.6)], 24, 13, 30, GOLD, normal=n, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "line"
    for i in range(len(STARS) - 1):
        a, b = STARS[i], STARS[i + 1]
        P = [spot(FACE, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 520)[0] for t in np.linspace(0.33, 0.67, 3)]
        w.rod(P, 15, 13, 30, RUBY, normal=FACE)


def seam(d):
    """The blue in the rock."""
    a = math.atan2(d[2], d[0])
    v = d[1] - 0.34 * math.sin(2 * a + 0.6) - 0.10 * math.sin(5 * a)
    return min(abs(v - 0.02), abs(v - 0.62), abs(v + 0.62))


def rock(w):
    w.part = "rock"
    courses(w, lambda d, i, k: JADE if seam(d) < 0.050 else W.BLUE, lo=-1.40, hi=1.12, base=1140, tall=70, wide=74, bump=lambda d: -26 if seam(d) < 0.050 else 14 * math.sin(13 * d[0] + 7 * d[1] + 4 * d[2]))
    w.part = "speck"
    n = 0
    for i in range(2400):
        z = 1 - 2 * (i + 0.5) / 2400
        a = 2.399963 * i
        d = np.array([math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a)])
        if seam(d) < 0.047 and d @ Z < 0.78 and d[1] < 0.88 and n < 330:
            n += 1
            k = 16 + 12 * abs(math.sin(3.7 * i))
            s, v = W.tangent_pair(d)
            w.plate(d * 1078, d, W.unit(s * math.cos(i) + v * math.sin(i)), (k, 12, k), GOLD)
    w.part = "sky"
    for i in range(40):
        g = math.tau * i / 40
        c = on_(g, 1000 + 22 * math.sin(5 * g), 470 + 26 * math.sin(3 * g))
        w.plate(c, W.unit(UP + on_(g, 0, 0.5)), on_(g, 0, 1), (62, 40, 68), W.BLUE)


def fires(w):
    w.part = "fire"
    for a, y in ((0.05, -520), (2.86, -500), (4.35, -540), (5.35, -500)):
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, y, 830)
        for q in range(9):
            x = (q - 4) * 30
            L = 250 - 34 * abs(q - 4) + 30 * math.sin(3 * q + a)
            P = [c + s * (x + 20 * math.sin(4 * t + q)) + UP * L * t + o * 40 * t for t in np.linspace(0, 1, 6)]
            w.rod(P, 38, 20, 44, GOLD if q % 2 else RUBY, normal=o, taper=lambda t: 1.2 - 0.95 * t)
        for q in range(5):
            g = W.unit(s * math.cos(0.7 * q - 1.4) + UP * 0.1)
            w.rod([c - o * 46 - g * 100 - UP * (20 - 8 * q), c - o * 46 + g * 100 - UP * (20 - 8 * q)], 24, 24, 50, RUBY, normal=UP)
        for q in range(3):
            P = [c + o * 60 + s * ((q - 1) * 50 + 36 * math.sin(5 * t + q)) + UP * (270 + 420 * t) for t in np.linspace(0, 1, 9)]
            w.rod(P, 34, 14, 58, W.BLUE, normal=o, taper=lambda t: 0.6 + 0.6 * t)
    w.part = "miner"
    for i, (a, y) in enumerate(((0.36, -560), (2.56, -540), (4.66, -580))):
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, y - 60, 740)
        g = W.unit(s * (-1 if a < 1 or a > 4 else 1) + o * 0.3)
        person(w, c, UP, g, JADE, legs=RUBY, k=1.9, arms=((1.5, 0.2), (1.6, 0.4)))
        b = c + g * 104 + UP * 116
        w.ring(b, g, 27, 34, 9, 10, GOLD)
        for q in range(9):
            w.plate(b + g * (36 + 16 * q) + UP * (18 - 3 * (q - 2) ** 2 * 0.7) + np.cross(g, UP) * 12 * math.sin(2 * q), g, UP, (15, 24, 15), W.BLUE)


def donkey(w, c, f, k, t, b):
    s = W.unit(np.cross(UP, f))
    p = lambda x, y, z=0.0: c + f * x * k + UP * y * k + s * z * k
    w.rod([p(-58, 84), p(0, 80), p(52, 86)], 56 * k, 50 * k, 38 * k, t, normal=UP)
    w.rod([p(58, 98), p(92, 142)], 34 * k, 30 * k, 34 * k, t, normal=s)
    w.rod([p(96, 148), p(146, 120)], 30 * k, 27 * k, 32 * k, t, normal=s, taper=lambda x: 1.2 - 0.3 * x)
    for e in (-1, 1):
        w.rod([p(90, 166, 13 * e), p(78, 226, 24 * e)], 17 * k, 10 * k, 32 * k, b, normal=f, taper=lambda x: 1.2 - 0.6 * x)
        for x in (-46, 44):
            w.rod([p(x, 54, 19 * e), p(x + 9 * e, 2, 19 * e)], 17 * k, 17 * k, 28 * k, t, normal=f)
        for q in range(3):
            w.plate(p(-4, 62 + 25 * q, 46 * e), s, f, (62 * k, 32 * k, 22 * k), GOLD)
        for q in range(4):
            w.plate(p(-26 + 16 * q, 140 + 9 * (q % 2), 42 * e), UP, f, (17 * k, 17 * k, 15 * k), JADE)
    w.rod([p(-62, 96), p(-86, 52)], 8 * k, 8 * k, 26 * k, b, normal=s)


def path(w):
    w.part = "path"
    N = 128
    for i in range(N):
        a = 2.55 + 4.30 * i / N
        y = 300 - 560 * i / N
        w.plate(on_(a, y, 940), UP, on_(a + math.pi / 2, 0, 1), (120, 18, 4.30 * 940 / N * 0.9), RUBY if i % 6 == 0 else W.BLUE)
    w.part = "donkey"
    for i in range(8):
        t = (i + 0.4) / 8
        a, y = 2.55 + 4.30 * t, 300 - 560 * t
        donkey(w, on_(a, y + 12, 920), W.unit(on_(a + math.pi / 2, -0.13, 1)), 1.35, (W.BLUE, RUBY)[i % 2], (RUBY, W.BLUE)[i % 2])
    w.part = "painter"
    c = np.array([-420.0, -735.0, 600.0])
    g = W.unit(np.array([0.7, 0, 0.7]))
    person(w, c, UP, g, RUBY, legs=W.BLUE, k=2.3, arms=((1.4, 0.0), (0.4, 0.8)))
    b = c + UP * 118 + g * 120
    w.rod([b - g * 20, b + g * 76], 12, 10, 34, GOLD, normal=UP)
    w.ring(b + g * 108, UP, 29, 15, 13, 11, GOLD)
    ball(w, b + g * 108 + UP * 15, 19, UP, JADE, 14, 9)
    w.part = "king"
    p, f, u, s = loose(np.array([440.0, -745.0, 560.0]), UP, W.unit(np.array([-0.8, 0, 0.45])))
    for q in range(5):
        w.plate(p(-120 + 58 * q, 20), u, f, (110 + 16 * math.sin(math.pi * q / 4), 38, 54), GOLD if q % 2 else RUBY)
    ball(w, p(182, 36), 58, u, GOLD, 25, 14)
    for e in (-1, 1):
        w.plate(p(196, 96, 22 * e), W.unit(u + f * 0.2), s, (30, 12, 20), JADE)
    for q in range(6):
        w.plate(p(238 + 10 * (q % 2), 20 + 9 * q, 0), f, s, (110 - 14 * q, 12, 11), JADE if q % 2 else GOLD)


def build(w):
    stone(w)
    path(w)
    fires(w)
    rock(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stone", "fleck", "star", "line", "rock", "speck", "sky", "fire", "miner", "path", "donkey", "painter", "king")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Goldmine", "cytoplasm": ("Procession", "rays"), "sky": "Rime"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
