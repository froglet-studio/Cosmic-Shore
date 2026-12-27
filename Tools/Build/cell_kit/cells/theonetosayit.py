"""The bedroom of a very small king, who has not got up since Sunday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "theonetosayit"
SEED = 5112
NAME = "Nobody Wants to Be the One to Say It"
DESCRIPTION = "He is not ill. They have all looked. One of the doctors has listened to him through a tube, and one of them has looked at his tongue, and there is one who has brought some leeches in a jar and keeps on holding it up hopefully. He is hot, they say, and that is because he has got nineteen blankets on. They have tried a trumpet. They have tried a pudding. There is a bishop. There is a painter in the corner, who was told that it would only take a morning. It is a very big bed, with four posts, and curtains with gold on, and nine steps up to it. His father got out of it every day for fifty-one years, and people were quite frightened of his feet. The core is the King. He is nine. He has got the crown on, because it only stays up when he is lying down. He has been thinking about it, and he has decided that if he does not get up then it will not be today, and if it is not today then he does not have to do it. There is a dog under the bed. It is the only one who has asked."
ORIGIN = {
    "maker": "nineteen blankets and one small person",
    "today": "if he is nine then ask him if he would like to go outside",
    "needs": "a huge round bedroom with a bed as big as a house, four twisted posts, heavy curtains gathered up with gold ropes and tassels, a canopy with feathers on the corners, a quilt of squares pouring down over steps, pillows in a heap, doctors in tall hats with a jar and an ear trumpet, a bishop, lords in a row with their hats in their hands, a trumpeter, a trolley of puddings, a tall painting of a frightening king, candlesticks with branches, slippers, a dog's nose and tail coming out from under the bed, and in the middle a small worried face with a crown that is much too large coming down over its ears",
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


def king(w):
    """He is nine."""
    w.part = "small king"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.32 * e, y - 0.04) < 0.17 for e in (-1, 1)):
                return None
            if any(math.hypot(x - 0.56 * e, y + 0.24) < 0.13 for e in (-1, 1)):
                return RUBY
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.32 * e, 0.04, [(92, 24, JADE), (64, 26, W.BLUE)], 512)
        p, m = spot(FACE, 0.32 * e, -0.02, 527); w.ring(p, m, 28, 30, 28, 9, JADE)
        w.rod([spot(FACE, 0.18 * e, 0.36, 522)[0], spot(FACE, 0.32 * e, 0.33, 524)[0], spot(FACE, 0.46 * e, 0.26, 520)[0]], 28, 26, 36, GOLD, normal=FACE)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.14, 522)[0], 34, UP, RUBY, 18, 14)
    w.part = "mouth"
    w.rod([spot(FACE, 0.30 * (t - 0.5), -0.40 + 0.05 * math.sin(math.pi * t) + 0.012 * math.sin(7 * math.pi * t), 520)[0] for t in np.linspace(0, 1, 9)], 28, 26, 28, RUBY, normal=FACE)
    w.part = "crown"                                                 # it only stays up when he is lying down
    ax = W.unit(UP + X * 0.16 - FACE * 0.05); u = W.unit(X - ax * (X @ ax)); v = np.cross(ax, u)
    n = 40
    for k in range(n):
        g = math.tau * k / n; d = u * math.cos(g) + v * math.sin(g)
        for q in range(2):
            w.plate(ax * (262 + 62 * q) + d * 516, d, ax, (math.tau * 516 / n * 0.92, 30, 58), GOLD if q else (RUBY if k % 4 == 0 else W.BLUE))
        if k % 5 == 0:
            for q in range(3):
                w.plate(ax * (384 + 50 * q) + d * (516 + 6 * q), d, ax, (108 - 34 * q, 28, 48), GOLD)
            ball(w, ax * 540 + d * 536, 26, UP, (RUBY, JADE)[(k // 5) % 2], 14, 12)


def bed(w):
    """His father got out of it every day for fifty-one years."""
    w.part = "quilt"
    for i in range(-8, 9):
        for j in range(0, 13):
            x = 74 * i
            s = 74 * j
            # over the edge at z = 330 and down
            if s < 330:
                y, z, nn, al = -545 + 24 * math.sin(0.02 * x) * math.cos(0.02 * s), 150 + s, UP, Z
            else:
                y, z, nn, al = -545 - (s - 330) * 0.60, 480 + (s - 330) * 0.55, W.unit(UP + Z), W.unit(Z - UP)
            p = np.array([x, y, z])
            if np.linalg.norm(p) > 1060 or np.linalg.norm(p) < 575:
                continue
            w.plate(p, nn, al, (69, 28, 69), (RUBY, W.BLUE, GOLD, W.BLUE, JADE, W.BLUE)[(i + j) % 6])
    w.part = "pillow"
    for i in range(7):
        a = math.pi * 1.5 + (i - 3) * 0.36
        c = on_(a, -430 + 90 * (i % 2), 620)
        o = -on_(a, -0.4, 1)
        for q in range(2):
            w.plate(c + UP * 100 * q, W.unit(o), on_(a + math.pi / 2, 0, 1), (120, 70, 200), W.BLUE); w.plate(c + UP * 100 * q + W.unit(o) * 38, W.unit(o), on_(a + math.pi / 2, 0, 1), (84, 14, 160), W.BLUE if q else JADE)
    for ex in (-1, 1):
        for ez in (-1, 1):
            b = np.array([610.0 * ex, 0.0, 500.0 if ez > 0 else -560.0])
            if ez > 0:
                b = np.array([690.0 * ex, 0, 400.0])
            w.part = "bed post"
            for q in range(20):
                y = -640 + 64 * q
                if np.linalg.norm(b + UP * y) > 1070:
                    continue
                for k in range(7):
                    g = math.tau * k / 7 + 0.3 * q; d = np.array([math.cos(g), 0, math.sin(g)])
                    w.plate(b + UP * y + d * 40, d, UP, (32, 15, 59), GOLD if k < 2 else W.BLUE)
            w.part = "curtain"
            for k in range(11):
                t = k / 10
                p0 = b + np.array([-ex * 30 * 0, 0, -ez * (70 + 36 * k)]) if ez < 0 or True else b
                if abs(p0[2]) < 0 or (ez > 0 and p0[2] < -60) or (ez < 0 and p0[2] > 60):
                    continue
                for q in range(9):
                    y = 560 - 118 * q
                    pinch = 1 - 0.62 * math.exp(-((y + 40) / 190) ** 2)
                    p = np.array([b[0] + ex * (40 + 24 * math.sin(2.2 * k)), y, b[2] - ez * (70 + 36 * k * pinch)])
                    if np.linalg.norm(p) > 1065 or np.linalg.norm(p) < 590:
                        continue
                    w.plate(p, W.unit(np.array([ex, 0, 0.7 * math.cos(2.2 * k)])), UP, (36 * pinch + 4, 13, 112), RUBY if k % 3 else (W.BLUE if q % 2 else RUBY))
            w.part = "gold rope"
            w.ring(np.array([b[0] + ex * 44, -40, b[2] - ez * 150]), UP, 96, 32, 20, 15, GOLD); w.rod([np.array([b[0] + ex * 44, -60, b[2] - ez * 52]), np.array([b[0] + ex * 44, -190, b[2] - ez * 40])], 36, 34, 60, GOLD, normal=X)
    w.part = "canopy"
    for i in range(-6, 7):
        for j in range(-5, 5):
            p = np.array([106.0 * i, 700 + 60 * math.cos(0.25 * i) * math.cos(0.3 * j), 106.0 * j - 40])
            if np.linalg.norm(p) < 1060:
                w.plate(p, W.unit(np.array([0.12 * i, 1, 0.12 * j])), X, (100, 16, 100), JADE if (i + j) % 2 else W.BLUE)
    for i in range(-6, 7):
        p = np.array([106.0 * i, 640.0, 520.0])
        if np.linalg.norm(p) < 1060:
            w.plate(p, Z, UP, (98, 15, 104), GOLD if i % 2 else RUBY); w.plate(p - UP * 70, Z, UP, (20, 18, 40), GOLD)


def court(w):
    A0, A1 = math.pi / 2 + 0.95, math.pi / 2 + math.tau - 0.95
    w.part = "wall"
    for q in range(9):
        y = -520 + 122 * q
        R = min(1030, math.sqrt(1115 ** 2 - (abs(y) + 60) ** 2))
        n = 30
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            w.plate(on_(a, y, R), on_(a, 0, 1), UP, ((A1 - A0) * R / n * 0.93, 13, 114), W.BLUE if k % 5 else JADE)
    w.part = "tall hat"
    for i, (x, y, z, t, h) in enumerate(((-330.0, -800.0, 560.0, JADE, 3), (330.0, -800.0, 560.0, RUBY, 4), (-160.0, -850.0, 600.0, GOLD, 5), (175.0, -850.0, 600.0, W.BLUE, 2), (-860.0, -480.0, 60.0, JADE, 3), (860.0, -480.0, 60.0, GOLD, 4), (-850.0, -480.0, -250.0, RUBY, 2), (850.0, -480.0, -250.0, JADE, 3))):
        c = np.array([x, y, z]); f = W.unit(-c * np.array([1, 0, 1])); k = 1.45 if i < 4 else 1.6
        w.part = "courtier"
        person(w, c, UP, f, t, legs=GOLD if t != GOLD else JADE, k=k, arms=((1.4 if i % 2 else 0.4, 0.4), (0.4, 0.4)))
        w.part = "tall hat"
        top = c + UP * 152 * k
        if np.linalg.norm(top) > 560:
            w.ring(top + UP * 12, UP, 44, 11, 24, 11, W.BLUE)
            for q in range(h):
                w.ring(top + UP * (30 + 30 * q), UP, 28, 29, 12, 8, W.BLUE if q % 2 else t)
        if i == 0:                                                   # and keeps on holding it up hopefully
            w.part = "jar of leeches"
            s = np.cross(UP, f); p = c + UP * 150 + s * 90 + f * 40
            for q in range(2):
                w.ring(p + UP * 34 * q, UP, 28, 32, 10, 8, JADE)
    w.part = "dog"                                                   # the only one who has asked
    c = np.array([0.0, -760.0, 690.0])
    w.rod([c - X * 160, c - X * 110], 70, 56, 46, GOLD, normal=UP); w.rod([c - X * 190, c - X * 250 - UP * 8], 46, 38, 40, GOLD, normal=UP); w.plate(c - X * 276 - UP * 4, X, UP, (24, 18, 24), JADE)
    for e in (-1, 1):
        w.rod([c - X * 130 + Z * 36 * e + UP * 20, c - X * 124 + Z * 56 * e - UP * 40], 30, 13, 36, RUBY, normal=Z)
    w.part = "candlestick"
    for e in (-1, 1):
        b = np.array([480.0 * e, -620.0, -620.0])
        w.rod([b, b + UP * 330], 24, 24, 56, GOLD, normal=Z)
        for j in range(-2, 3):
            q = b + UP * (420 - 18 * abs(j)) + X * 66 * j
            w.rod([b + UP * 320, b + UP * 330 + X * 50 * j, q - UP * 40], 13, 13, 44, GOLD, normal=Z); w.rod([q - UP * 30, q + UP * 26], 18, 18, 30, W.BLUE, normal=Z); w.plate(q + UP * 48, Z, UP, (14, 13, 34), RUBY)
    w.part = "father"
    c = np.array([0.0, 230.0, -960.0])
    for e in (-1, 1):
        w.plate(c + X * 170 * e, Z, UP, (30, 30, 470), GOLD); w.plate(c + UP * 225 * e, Z, X, (30, 30, 330), GOLD)


def build(w):
    king(w)
    bed(w)
    court(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small king", "eye", "nose", "mouth", "crown", "quilt", "pillow", "bed post", "curtain", "gold rope", "canopy", "wall", "courtier", "tall hat", "jar of leeches", "dog", "candlestick", "father")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Underthebed", "cytoplasm": ("Coronation", "rings"), "sky": "Bedroom"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
