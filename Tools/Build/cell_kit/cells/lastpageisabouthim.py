"""A bookbinder's shop, very late, with one lamp on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "lastpageisabouthim"
SEED = 5105
NAME = "The Last Page Is About Him"
DESCRIPTION = "They come in as a heap of paper and they go out as a book. He folds them, and he hits them with a hammer, and he sews them with a needle and a thread that has been pulled through a candle. There is glue, made of rabbit. There is leather hanging up like washing. There is gold, in leaves so thin that if you say the letter P near one it goes behind the cupboard. There is a tray of water with colours floating on it, and you comb them, and you lay a sheet of paper on the top, and it comes up looking like the inside of a shell. A lady brought him a heap of paper in a ribbon. It was a diary. She said, please do not read it. He said, madam, I never read them. He has been doing this for forty years and he never has. He only wanted to see that the pages were in order. She comes in every Thursday, it says, and she does not need any books. The core is the diary. It has got a small gold lock on, and it is keeping its mouth shut, and it is looking straight at him. He has glued his sleeve to the table."
ORIGIN = {
    "maker": "somebody who bought a great many books on Thursdays",
    "today": "if there is a ribbon round it then only look at the numbers",
    "needs": "a round shop with shelf over shelf of books, fat ones and thin ones with gold bands on their backs, some leaning and some lying flat, two great presses with iron screws and a wheel on the top, skins of leather hanging from a rail, sheets of marbled paper on strings with waves of colour combed through them, a frame with cords for sewing, leaves of gold drifting in the air, a pot of glue on a stove, a hammer, a row of small tools, a man with his head in his hands and one sleeve stuck, one lamp, and in the middle a round fat book in tooled leather with a lock for a mouth and two eyes looking sideways",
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


def diary(w):
    """It is keeping its mouth shut."""
    w.part = "diary"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.36 * e, y - 0.20) < 0.16 for e in (-1, 1)):
                return None
            if abs(x) < 0.20 and abs(y + 0.36) < 0.18:
                return None
        if abs(d[0]) > 0.86:
            return W.BLUE                                            # the edges of the pages
        for b in (0.74, -0.74):
            if abs(d[1] - b) < 0.06:
                return GOLD
        return RUBY
    coat(w, skin_, 1300, 490)
    w.part = "eye"
    for e in (-1, 1):                                                # looking straight at him
        round_eye(w, 0.36 * e, 0.20, [(98, 24, GOLD), (70, 26, W.BLUE)], 512)
        p, m = spot(FACE, 0.36 * e + 0.075, 0.17, 526); w.ring(p, m, 28, 29, 28, 8, JADE)
        w.rod([spot(FACE, 0.36 * e + (t - 0.5) * 0.42, 0.43 + 0.05 * math.sin(math.pi * t) - 0.05 * e * (t - 0.5) * 2, 524)[0] for t in np.linspace(0, 1, 6)], 34, 30, 36, GOLD, normal=FACE)
    w.part = "gold tooling"
    for s in (-1, 1):
        for e in (-1, 1):
            for j in range(3):
                g0 = 0.2 + 0.5 * j
                w.rod([spot(FACE, e * (0.80 - 0.09 * j) * math.cos(g), s * (0.86 - 0.05 * j) * math.sin(g), 508)[0] for g in np.linspace(0.75, 1.15, 5)], 13, 16, 34, GOLD, normal=FACE)
            p, m = spot(FACE, 0.60 * e, 0.62 * s - 0.06, 512)
            for k in range(5):
                g = math.tau * k / 5; d = X * math.cos(g) + UP * math.sin(g); w.plate(p + d * 30, m, d, (22, 14, 36), GOLD)
    w.part = "lock"
    c = FACE * 520 - UP * 178
    for q in range(3):
        w.plate(c + UP * (q - 1) * 54, FACE, X, (50, 40, 190 - 26 * abs(q - 1)), GOLD)
    w.ring(c + FACE * 28 + UP * 12, FACE, 22, 22, 15, 9, JADE); w.plate(c + FACE * 26 - UP * 34, FACE, UP, (17, 16, 48), JADE)
    for e in (-1, 1):
        w.rod([c + X * 110 * e, c + X * 210 * e - FACE * 26, c + X * 320 * e - FACE * 90, c + X * 400 * e - FACE * 190], 70, 26, 52, GOLD, normal=FACE)
        for k in range(3):
            w.plate(c + X * (140 + 70 * k) * e - FACE * (4 + 22 * k) + FACE * 20, FACE, UP, (18, 14, 18), RUBY)
    w.part = "ribbon"
    w.rod([UP * -505 + FACE * 60, UP * -600 + FACE * 120 + X * 30, UP * -690 + FACE * 130 - X * 10, UP * -790 + FACE * 180 + X * 40], 58, 9, 48, JADE, normal=FACE)


def books(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    C = (W.BLUE, RUBY, W.BLUE, JADE, W.BLUE, GOLD, W.BLUE)
    for q in range(7):
        y = -520 + 176 * q
        r = min(900, math.sqrt(1075 ** 2 - (abs(y) + 90) ** 2) - 24)
        w.part = "shelf"
        n = int((A1 - A0) * r / 124)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            w.plate(on_(a, y - 78, r), UP, on_(a + math.pi / 2, 0, 1), (118, 16, (A1 - A0) * r / n * 0.95), W.BLUE)
        a = A0 + 0.02
        i = 0
        while a < A1 - 0.03:
            h0 = math.sin(12.9898 * i + 78.233 * q) * 43758.5453; h0 -= math.floor(h0)
            h1 = math.sin(39.346 * i + 11.135 * q) * 24634.6345; h1 -= math.floor(h1)
            i += 1
            if h1 > 0.90:                                            # lying flat
                L = 128
                b = a + L / 2 / r
                w.part = "book"
                for j in range(3):
                    w.plate(on_(b, y - 54 + 33 * j, r - 6), on_(b, 0, 1), on_(b + math.pi / 2, 0, 1), (28, 70, L * (0.95 - 0.1 * j)), C[(i + j) % 7])
                a += (L + 8) / r
                continue
            t = 25 + 25 * h0; H = 92 + 48 * h1
            b = a + t / 2 / r
            lean = 0.20 if h1 < 0.07 else 0
            u = W.unit(UP + on_(b + math.pi / 2, 0, lean))
            c = on_(b, y - 68 + H / 2, r - 6)
            t_ = C[(i * 3 + int(i / 5)) % 7]
            w.part = "book"
            w.plate(c, on_(b, 0, 1), u, (t * 0.92, 74, H), t_)
            if h0 > 0.35:
                w.part = "gold band"
                for z in (-0.28, 0.30):
                    w.plate(c - on_(b, 0, 41) + u * H * z, on_(b, 0, 1), u, (t * 0.84, 7, 9), GOLD if t_ != GOLD else RUBY)
            a += (t + 3 + 24 * lean * 4) / r


def shop(w):
    for (x, z, e) in ((600.0, 330.0, 1), (-620.0, 300.0, -1)):
        b = np.array([x, -560.0, z]); f = W.unit(np.array([-x, 0, 380.0])); s = np.cross(UP, f)
        w.part = "press"
        for j in (-1, 1):
            w.rod([b + s * 118 * j - UP * 70, b + s * 118 * j + UP * 330], 38, 38, 58, JADE, normal=f)
        w.plate(b + UP * 344, UP, s, (92, 46, 290), JADE); w.plate(b - UP * 78, UP, s, (110, 44, 290), JADE)
        for q in range(3):
            w.plate(b - UP * (30 - 38 * q), UP, s, (96, 32, 170 - 8 * q), (GOLD, W.BLUE, RUBY)[q])
        w.plate(b + UP * 92, UP, s, (104, 34, 206), W.BLUE)
        for q in range(7):
            w.ring(b + UP * (126 + 32 * q) + s * 0, W.unit(UP + s * 0.16), 25, 23, 17, 8, W.BLUE if q % 2 else GOLD)
        w.ring(b + UP * 412, UP, 112, 27, 24, 22, GOLD)
        for j in range(3):
            g = math.pi * j / 3; d = s * math.cos(g) + f * math.sin(g); w.rod([b + UP * 412 - d * 100, b + UP * 412 + d * 100], 20, 20, 50, GOLD, normal=UP)
    w.part = "leather"
    for i, a in enumerate((2.50, 2.86, 3.46, 4.06, 5.30, 5.92, 6.54, 6.90)):
        c, o, v = on_(a, 640, 690), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for q in range(5):
            for k in range(3):
                wd = (86, 116, 128, 104, 62)[q]
                if q == 4 and k == 1:
                    continue
                w.plate(c - UP * 62 * q + v * (k - 1) * wd / 2 * 1.06 + o * 9 * math.cos(1.6 * k + q), W.unit(o + v * 0.16 * (k - 1)), UP, (wd / 2 * 0.98, 11, 60), (GOLD, RUBY, W.BLUE)[i % 3])
    w.rod([on_(a, 684, 690) for a in np.linspace(2.3, 7.1, 60)], 18, 18, 56, W.BLUE, normal=UP)
    w.part = "marbled paper"                                         # like the inside of a shell
    for i, (x, y, z, tl) in enumerate(((-380, 330, 640, 0.2), (430, 440, 590, -0.2), (-560, 60, 560, 0.35), (560, 160, 520, -0.4))):
        c = np.array([x, y, z], float); o = W.unit(np.array([-x * 0.4, 0, 500.0])); v = np.cross(UP, o); u = W.unit(UP + v * tl * 0.3); v = np.cross(u, o)
        if i == 3:
            c = np.array([640.0, 60.0, 330.0]) + np.array([90.0, 0, 0])
        for a in range(7):
            for b in range(5):
                g = 1.4 * a + 1.1 * math.sin(1.5 * b)
                w.plate(c + v * (a - 3) * 27 + u * (b - 2) * 33 + o * 10 * math.sin(0.7 * a), o, u, (25, 8, 31), (RUBY, W.BLUE, JADE, GOLD)[int(g / 1.2) % 4])
    w.part = "gold leaf"
    for i in range(22):
        g = 2.39996 * i; r = 610 + 14 * (i % 9)
        c = np.array([r * math.cos(g), -300 + 34 * i, r * math.sin(g)])
        if np.linalg.norm(c - np.array([560, 0, 480])) < 220 or np.linalg.norm(c) > 1000:
            continue
        n = W.unit(np.array([math.sin(3 * i), 1.2 * math.cos(2 * i), math.cos(5 * i)])); w.plate(c, n, W.unit(np.cross(n, UP + 0.1 * X)), (52, 5, 52), GOLD)
    w.part = "binder"                                                # he has glued his sleeve to the table
    b = np.array([-260.0, -660.0, 640.0])
    w.plate(b + UP * 60 + X * 90 + Z * 10, UP, X, (170, 26, 330), W.BLUE); w.plate(b + UP * 20 + X * 220, X, UP, (150, 26, 70), W.BLUE)
    person(w, b - X * 130 - UP * 60, UP, X, JADE, legs=RUBY, k=1.6, arms=((2.3, 1.5), (1.3, 0.2)))
    w.part = "lamp"
    c = b + X * 200 + UP * 80
    w.rod([c, c + UP * 90], 15, 15, 44, GOLD, normal=Z)
    for q in range(3):
        w.ring(c + UP * (150 - 26 * q), UP, 26 + 19 * q, 27, 11, 8 + 2 * q, GOLD)


def build(w):
    diary(w)
    shop(w)
    books(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "diary", "eye", "gold tooling", "lock", "ribbon", "shelf", "book", "gold band", "press", "leather", "marbled paper", "gold leaf", "binder", "lamp")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Books", "membrane": "Compasses", "cytoplasm": ("Scriptorium", "streams"), "sky": "Library"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
