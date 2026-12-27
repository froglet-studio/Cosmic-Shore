"""A family having its picture taken, for about the eleventh time."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "sixtythreeofthem"
SEED = 5116
NAME = "There Are Sixty-Three of Them and One Blinked"
DESCRIPTION = "They only do it once every ten years. It takes that long to get everybody to agree about the hats. They are on benches, in five rows, and the ones at the back are on a plank, and the plank is on two uncles. It has to be six seconds. Nobody can breathe for six seconds. The first time it was a sneeze. The second time it was the dog. The third time it was lovely, everybody said so, and then Great Aunt Ivy came back from the toilet. The bride is not speaking to the lady on her left, who is also in white. There are eleven babies, and they have been put in order of loudness. There is a boy who has been told that he can have the fish, and he has got it. That gentleman there is not in the family. Nobody has liked to ask. He is in the last three. The core is the camera. It has a cloth over it, and there are two legs coming out. It has got its eye wide open, and it has been ready since ten o'clock. It loves them. It sees everybody upside down, and it has never thought that there was anything wrong with that."
ORIGIN = {
    "maker": "sixty-three relations and one plank",
    "today": "if you are not in the family then smile, and stand at the end",
    "needs": "a huge half ring of people in five rows up a bank of benches, hats of every shape, ladies with feathers, men with beards and round spectacles, babies in long gowns on laps, a bride with a long veil, a boy holding up a big fish, a dog that has moved and has three heads, one man at the end who nobody knows, painted scenery behind them of pillars and clouds, tall lamps on stands, pots with palms, a flash of light, and in the middle an enormous old camera with a folding front, a big round glass lens, brass rings, and a dark cloth hanging down behind it",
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


def camera(w):
    """It loves them."""
    w.part = "camera"
    def skin_(x, y, d):
        if d @ FACE > 0.80:
            return None
        if d @ FACE > 0.1:
            k = int(math.acos(max(-1, min(1, d @ FACE))) * 11)
            return (RUBY, W.BLUE)[k % 2]                             # the folds of the front
        return JADE if abs(d[0]) < 0.1 or abs(d[1]) < 0.06 else W.BLUE
    coat(w, skin_, 1200, 490)
    w.part = "lens"
    for q, (R, t, z) in enumerate(((286, GOLD, 440), (244, GOLD, 520), (200, JADE, 548), (156, W.BLUE, 548), (112, JADE, 556), (68, W.BLUE, 560))):
        n = max(12, int(math.tau * R / 46))
        for k in range(n):
            g = math.tau * k / n; d = X * math.cos(g) + UP * math.sin(g)
            w.plate(FACE * z + d * R, W.unit(d) if q < 2 else W.unit(FACE + d * 0.3), FACE if q < 2 else np.cross(FACE, d), (math.tau * R / n * 0.92, 30, 92) if q < 2 else (38, 22, math.tau * R / n * 0.92), t)
    ball(w, FACE * 556, 36, UP, GOLD, 18, 14)
    w.part = "cloth"
    for k in range(26):
        g = -math.pi / 2 + (k - 12.5) * 0.135
        for q in range(8):
            y = 470 - 134 * q
            r = 545 + 26 * math.sin(2.2 * k) + 14 * q if q > 1 else (330, 500)[q]
            p = on_(g, y, r)
            if 555 < np.linalg.norm(p) < 1000:
                w.plate(p, W.unit(on_(g, 0.12, 1)), UP, (62, 14, 126), RUBY if k % 4 else JADE)
    w.part = "leg of somebody"
    for e in (-1, 1):
        b = np.array([70.0 * e, -640.0, -470.0]); w.rod([b, b - UP * 230], 60, 56, 58, W.BLUE, normal=Z); w.plate(b - UP * 262 - Z * -30, UP, Z, (62, 40, 120), JADE)
    w.part = "tripod"
    for g in (0.2, math.pi - 0.2, math.pi / 2 * 1):
        if abs(g - math.pi / 2) < 0.01:
            continue
        a, b = on_(g, -500, 330), on_(g, -890, 600)
        w.rod([a, b], 38, 34, 78, GOLD, normal=Z)


def family(w):
    """That gentleman there is not in the family."""
    A0, A1 = math.pi / 2 + 0.72, math.pi / 2 + math.tau - 0.72
    m = 0
    for row in range(4):
        R, Y = 760 + 58 * row, -470 + 215 * row
        R = min(R, math.sqrt(1040 ** 2 - (Y + 230) ** 2)) if Y > 0 else min(R, math.sqrt(1040 ** 2 - Y * Y))
        n = (15, 16, 16, 16)[row]
        w.part = "bench"
        N = 46
        for k in range(N):
            a = A0 + (A1 - A0) * (k + 0.5) / N
            w.plate(on_(a, Y - 16, R), UP, on_(a + math.pi / 2, 0, 1), (120, 24, (A1 - A0) * R / N * 0.93), GOLD if k % 6 == 0 else W.BLUE)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5 + 0.25 * (row % 2) - 0.12) / n
            h = math.sin(12.9898 * m + 3) * 43758.5453; h -= math.floor(h)
            f, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            kk = 1.12 + 0.22 * h
            c = on_(a, Y, R)
            t = (RUBY, JADE, GOLD, W.BLUE, JADE, RUBY)[int(h * 41) % 6]
            w.part = "relation"
            person(w, c, UP, f, t, legs=(W.BLUE, RUBY, JADE)[m % 3], k=kk, arms=((0.25, 0.3), (0.25, 0.3)))
            top = c + UP * 152 * kk
            hat = (m * 5 + row) % 6
            if hat == 0:                                             # a tall one
                w.part = "tall hat"
                w.ring(top + UP * 6, UP, 34, 8, 18, 9, JADE)
                for q in range(2):
                    w.ring(top + UP * (24 + 28 * q), UP, 22, 27, 10, 7, JADE)
            elif hat == 1:                                           # a wide one with a feather
                w.part = "wide hat"
                w.ring(top + UP * 6, UP, 40, 10, 34, 12, RUBY); ball(w, top + UP * 14, 24, UP, RUBY, 15, 10); w.rod([top + UP * 22 + s * 20, top + UP * 60 + s * 50, top + UP * 70 + s * 96], 15, 7, 32, GOLD, normal=f)
            elif hat == 2:                                           # a round one
                w.part = "round hat"
                w.ring(top + UP * 4, UP, 30, 8, 13, 9, GOLD); ball(w, top + UP * 8, 25, UP, GOLD, 15, 10)
            elif hat == 3:                                           # a beard
                w.part = "beard"
                w.plate(c + UP * 104 * kk + f * 24 * kk, f, UP, (34, 13, 52), GOLD); w.plate(c + UP * 74 * kk + f * 26 * kk, f, UP, (20, 12, 26), GOLD)
            elif hat == 4:                                           # a bow
                w.part = "bow"
                for e in (-1, 1):
                    w.plate(top + UP * 12 + s * 22 * e, f, W.unit(s * e + UP * 0.5), (28, 11, 36), RUBY)
            if m % 6 == 3:
                w.part = "baby"
                b = c + f * 52 + UP * 80; ball(w, b + UP * 22 + s * 24, 20, UP, W.BLUE, 14, 9); w.rod([b + s * 10 + UP * 12, b - s * 70 - UP * 34], 36, 22, 34, W.BLUE, normal=f, taper=lambda t: 0.8 + 0.6 * t)
            m += 1
    w.part = "bride"
    a = math.pi * 1.5
    c = on_(a, -690, 740); f, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    for q in range(5):
        w.ring(c + UP * 34 * q, UP, 96 - 15 * q, 34, 15, 14, W.BLUE)


def studio(w):
    A0, A1 = math.pi / 2 + 0.66, math.pi / 2 + math.tau - 0.66
    w.part = "boy with a fish"
    c = np.array([-430.0, -720.0, 540.0]); f = W.unit(np.array([0.3, 0, 1.0])); s = np.cross(UP, f)
    person(w, c, UP, f, GOLD, legs=RUBY, k=1.25, arms=((2.4, 0.5), (2.4, 0.5)))
    b = c + UP * 262
    w.rod([b - s * 90, b, b + s * 90], 74, 34, 48, JADE, normal=f, taper=lambda t: 0.5 + 0.7 * math.sin(math.pi * (0.15 + 0.7 * t)))
    for e in (-1, 1):
        w.plate(b - s * 122 + UP * 24 * e, f, W.unit(-s + UP * 0.8 * e), (28, 12, 56), JADE)
    w.plate(b + s * 66 + UP * 10 + f * 20, f, UP, (15, 10, 15), GOLD)
    w.part = "dog that moved"
    c = np.array([430.0, -760.0, 540.0]); f = W.unit(np.array([-0.4, 0, 1.0])); s = np.cross(UP, f)
    w.rod([c - f * 90, c + f * 30], 66, 60, 40, RUBY, normal=UP)
    for x in (-80, 20):
        for e in (-1, 1):
            w.rod([c + f * x + s * 22 * e - UP * 30, c + f * x + s * 24 * e - UP * 96], 18, 18, 32, RUBY, normal=f)
    for j, t in ((-1, W.BLUE), (0, RUBY), (1, W.BLUE)):
        h = c + f * (70 - 16 * abs(j)) + UP * 76 + s * 92 * j; ball(w, h, 36, UP, t, 20, 13); w.rod([h + f * 34, h + f * 70 - UP * 6], 26, 24, 20, t, normal=UP)
        for e in (-1, 1):
            w.plate(h + s * 30 * e + UP * 30, f, W.unit(UP + s * e * 0.7), (20, 9, 38), t)
        w.rod([c + f * 30 + UP * 20, h - UP * 30 - f * 20], 28, 26, 32, t, normal=f)
    w.part = "painted sky"
    n = 40
    for q in range(5):
        y = 330 + 108 * q
        R = math.sqrt(1125 ** 2 - (y + 54) ** 2)
        if R < 300:
            continue
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            cl = math.sin(3.1 * a * 2 + q * 0.9) + math.sin(5.3 * a + 1.7 * q)
            w.plate(on_(a, y, R), W.unit(on_(a, 0.0, 1) + UP * 0.15 * q), UP, ((A1 - A0) * R / n * 0.9, 12, 98), W.BLUE if cl > 0.4 else JADE if (k + q) % 5 == 0 else W.BLUE)
    w.part = "painted pillar"
    for a in (A0 + 0.04, A1 - 0.04):
        for q in range(9):
            y = -620 + 128 * q; r = min(960, math.sqrt(1080 ** 2 - (abs(y) + 60) ** 2)); c = on_(a, y, r)
            for j in range(-1, 2):
                w.plate(c + on_(a + math.pi / 2, 0, 1) * 42 * j, on_(a, 0, 1), UP, (36, 30 - 8 * abs(j), 118), GOLD if q in (0, 8) else (RUBY if j == 0 else GOLD))
    w.part = "palm"
    for e in (-1, 1):
        b = np.array([690.0 * e, -640.0, 470.0])
        for q in range(3):
            w.ring(b + UP * 34 * q, UP, 48 + 8 * q, 33, 15, 11, RUBY)
        for j in range(9):
            g = math.tau * j / 9; d = on_(g, 0, 1); w.rod([b + UP * 110 + d * 20, b + UP * 260 + d * 70, b + UP * 300 + d * 150, b + UP * 240 + d * 220], 28, 9, 48, JADE, normal=UP, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "flash"
    c = np.array([470.0, 640.0, 560.0]); o = W.unit(-c)
    w.rod([c - UP * 260 + X * 40, c - UP * 40], 16, 16, 60, W.BLUE, normal=Z); w.plate(c - UP * 20, UP, X, (30, 18, 170), W.BLUE)
    N = 26
    for i in range(N):
        y = 1 - (i + 0.5) / N * 1.3; r = math.sqrt(max(0, 1 - y * y)); g = 2.39996 * i; d = np.array([r * math.cos(g), y, r * math.sin(g)])
        w.rod([c + d * 40, c + d * (110 + 50 * (i % 3))], 14, 12, 40, GOLD, normal=np.cross(d, X + UP * 0.1), taper=lambda t: 1.2 - 0.7 * t)


def build(w):
    camera(w)
    studio(w)
    family(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "camera", "lens", "cloth", "leg of somebody", "tripod", "bench", "relation", "tall hat", "wide hat", "round hat", "beard", "bow", "baby", "bride", "boy with a fish", "dog that moved", "painted sky", "painted pillar", "palm", "flash")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cuckooclock", "membrane": "Nestingdolls", "cytoplasm": ("Feather", "rings"), "sky": "Lanterns"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
