"""A painted cave, at a quarter past nine in the evening, when the last bus has left."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "theygetdown"
SEED = 5071
NAME = "They Get Down When Everybody Has Gone"
DESCRIPTION = "There were four hundred people in here today, forty at a time. They were told not to breathe very much. They all looked up, and somebody said that it was as if they were moving, and the guide said yes, everybody says that. Then the lights went out and the big door went clunk. You have to give it a minute. Then there is a sort of peeling noise. The horses get down first. They have been galloping in the same place for seventeen thousand years and they like to stand still for a bit. The deer have a drink. One of the bulls has only got three legs, because the man ran out of wall, and the others let him lean. There is a small fat pony at the back whom nobody has ever noticed, and he does a dance. They are all back up by nine in the morning, and they are very careful about it, but if you go twice you will see that the pony is not quite where he was. The core is the oldest bull. He is having a yawn. He has been holding it since the bus from Lyon."
ORIGIN = {
    "maker": "a man with a lamp and some red earth and not quite enough wall",
    "today": "if you look away then look back quickly",
    "needs": "a long low rock hall with wavy ledges, great bulls and horses and deer painted on it from end to end in red and in yellow, some with a head and one leg out of the wall already, some gone and only the shape left behind, six of them walking about on the floor, a fat pony standing on its back legs, a rope on posts that says keep behind this, a guide's hat and lamp on a hook, footprints of paint, dots and squares that nobody understands, and in the middle the head of a very old bull with wide horns having a yawn",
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


BEASTS = {
    "bull": ("..........G...G.", "...GG......GGG..", "..GGGGGGGGGGGG..", ".GGGGGGGGGGGWGG.", ".GGGGGGGGGGGGGGG", "G.GGGGGGGGGGG.G.", "G.GGGGGGGGGG....", "..GG.GG..GG.G...", "..G...G...G..G..", ".GG...GG..GG.GG."),
    "horse": ("...........GG...", "..........GGGG..", ".........GGGWGG.", ".GG.....GGGGGGGG", "GGGGGGGGGGGG..G.", "G.GGGGGGGGGG....", "..GGGGGGGGG.....", "..GG.....GGG....", ".GG.......G.GG..", "GG........G...G."),
    "deer": ("..........G.G.G.", "...........GGG..", "............GG..", "...........GWGG.", "..........GGG.G.", "..GGGGGGGGGG....", ".GGGGGGGGGG.....", "..G.GG..G.GG....", "..G..G..G..G....", "..G..G..G..G...."),
}


def oldest(w):
    """He has been holding it since the bus from Lyon."""
    w.part = "head"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.50 * e, y - 0.26) < 0.13 for e in (-1, 1)):
                return None
            if (x / 0.30) ** 2 + ((y + 0.40) / 0.34) ** 2 < 1:
                return None
            if (x / 0.50) ** 2 + ((y + 0.30) / 0.50) ** 2 < 1:
                return W.BLUE
            if math.hypot(x, y - 0.46) < 0.17:
                return W.BLUE                                        # a star
        return GOLD if d[2] < -0.3 and math.sin(9 * d[0] + 4 * d[1]) > 0.3 else RUBY
    coat(w, skin_, 1300, 490)
    w.part = "horn"
    for e in (-1, 1):
        P = [X * 330 * e + UP * 400, X * 500 * e + UP * 480, X * 660 * e + UP * 520 + Z * 30, X * 760 * e + UP * 640 + Z * 40, X * 740 * e + UP * 790 + Z * 20]
        w.rod(P, 74, 66, 54, GOLD, normal=Z, taper=lambda t: 1.15 - 0.85 * t)
        P = [X * 470 * e + UP * 240, X * 590 * e + UP * 250 + Z * 10, X * 690 * e + UP * 190]
        w.rod(P, 110, 26, 50, RUBY, normal=Z, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * t * 0.9) - 0.4 * t)
    w.part = "eye"
    for e in (-1, 1):                                                # shut, as they go when you yawn
        for h in (0, 1):
            P = [spot(FACE, 0.50 * e + 0.15 * math.cos(g), 0.25 + 0.05 * h - 0.075 * math.sin(g) * (1 if h == 0 else 0.4), 514)[0] for g in np.linspace(0, math.pi, 7)]
            w.rod(P, 24, 24, 30, JADE if h == 0 else W.BLUE, normal=FACE)
    w.part = "yawn"
    n = 26
    for q in range(n):
        g = math.tau * q / n
        p, m = spot(FACE, 0.31 * math.cos(g), -0.40 + 0.35 * math.sin(g), 512)
        w.plate(p, m, X * -math.sin(g) + UP * math.cos(g), (38, 34, 46), GOLD)
    for q in range(5):
        p, m = spot(FACE, (q - 2) * 0.085, -0.60 + 0.03 * abs(q - 2), 512)
        w.plate(p, m, UP, (33, 24, 44), W.BLUE)
    P = [spot(FACE, 0, -0.56 + 0.24 * t, 440 + 60 * math.sin(math.pi * t) + 40 * (1 - t))[0] for t in np.linspace(0, 1, 5)]
    w.rod(P, 100, 26, 40, JADE, normal=FACE)
    for e in (-1, 1):
        p, m = spot(FACE, 0.17 * e, 0.06, 516)
        w.ring(p, m, 32, 25, 20, 8, JADE)


def painted(w):
    """Some of them have got down already."""
    A0, A1 = math.pi / 2 + 0.70, math.pi / 2 + math.tau - 0.70
    n, rows, r = 128, 27, 1020
    P = [("bull", 3, 2, RUBY), ("horse", 22, 11, GOLD), ("bull", 40, 1, GOLD), ("deer", 57, 12, RUBY), ("horse", 58, 0, RUBY), ("bull", 76, 9, RUBY), ("deer", 93, 0, GOLD), ("horse", 96, 12, GOLD), ("bull", 111, 1, RUBY), ("deer", 4, 14, JADE), ("deer", 39, 14, GOLD)]
    gone = {1, 5}
    w.part = "rock"
    for q in range(rows):
        y = -560 + 1130 * (q + 0.5) / rows
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            t, lift = W.BLUE, 0
            for j, (b, x0, y0, c) in enumerate(P):
                i, h = k - x0, 9 - (q - y0)
                if 0 <= i < 16 and 0 <= h < 10:
                    m = BEASTS[b][h][15 - i if j % 2 else i]
                    if m != ".":
                        if j in gone:                                # only the shape is left
                            t = None
                        else:
                            t = c if m == "G" else W.BLUE
                            lift = 34 if j % 3 == 0 else 12
            if t is None:
                continue
            R = min(r + 26 * math.sin(5 * a + 0.5 * q) + 14 * math.sin(1.1 * q), math.sqrt(max(1, 1112 ** 2 - y * y)))
            dn = W.unit(on_(a, 0.16 * math.cos(1.1 * q), 1))
            w.plate(on_(a, y, R - lift), dn, UP, ((A1 - A0) * R / n * 0.86, 16 + (4 if lift else 0), 1130 / rows * 0.84), t)
    w.part = "sign"                                                  # that nobody understands
    for i in range(7):
        a = A0 + (A1 - A0) * (0.11 + 0.135 * i)
        c = on_(a, 480 + 30 * math.sin(3 * i), 900)
        c = c * min(1, 1010 / np.linalg.norm(c))
        v = on_(a + math.pi / 2, 0, 1)
        if i % 2:
            for q in range(9):
                w.plate(c + v * (q % 3 - 1) * 40 + UP * (q // 3 - 1) * 40, on_(a, 0, 1), UP, (22, 14, 22), JADE)
        else:
            w.ring(c, on_(a, 0, 1), 62, 26, 15, 14, JADE); w.rod([c - v * 50, c + v * 50], 18, 15, 32, JADE, normal=on_(a, 0, 1))


def walker(w, c, f, k, t, kind, up=UP):
    """Down off the wall, and glad of it."""
    s = W.unit(np.cross(up, f))
    u = np.cross(f, s)
    B = [c + u * 118 * k - f * 120 * k, c + u * 126 * k - f * 40 * k, c + u * 130 * k + f * 40 * k, c + u * 150 * k + f * 104 * k]
    w.rod(B, 92 * k, 62 * k, 50 * k, t, normal=s, taper=lambda x: 0.85 + 0.30 * math.sin(math.pi * x))
    h = c + u * (196 if kind != "bull" else 158) * k + f * 172 * k
    w.rod([c + u * 158 * k + f * 116 * k, h], 58 * k, 46 * k, 36 * k, t, normal=s)
    w.rod([h, h + f * 60 * k - u * 26 * k, h + f * 96 * k - u * 50 * k], 48 * k, 38 * k, 38 * k, t, normal=s, taper=lambda x: 1.1 - 0.4 * x)
    for e in (-1, 1):
        w.plate(h + f * 26 * k + s * 24 * e * k + u * 6 * k, s, f, (10 * k, 9, 14 * k), JADE)
        if kind == "bull":
            w.rod([h + u * 20 * k + s * 14 * e * k, h + u * 50 * k + s * 56 * e * k, h + u * 96 * k + s * 50 * e * k], 17 * k, 16 * k, 30 * k, W.BLUE, normal=f, taper=lambda x: 1.2 - 0.7 * x)
        elif kind == "deer":
            w.rod([h + u * 22 * k + s * 12 * e * k, h + u * 80 * k + s * 44 * e * k - f * 26 * k, h + u * 150 * k + s * 40 * e * k], 12 * k, 11 * k, 30 * k, W.BLUE, normal=f)
            w.rod([h + u * 84 * k + s * 44 * e * k - f * 24 * k, h + u * 106 * k + s * 86 * e * k], 11 * k, 10 * k, 24 * k, W.BLUE, normal=f)
        else:
            w.plate(h + u * 34 * k + s * 15 * e * k, f, u, (13 * k, 11 * k, 28 * k), t)
    for i, (x, e) in enumerate(((-104, -1), (-84, 1), (70, -1), (92, 1))):
        if kind == "bull" and i == 1:
            continue                                                 # the man ran out of wall
        a = c + u * 84 * k + f * x * k + s * 24 * e * k
        w.rod([a, a - u * 50 * k + f * 12 * (-1) ** i * k, a - u * 92 * k + f * 6 * (-1) ** i * k], 24 * k, 23 * k, 30 * k, t, normal=s, taper=lambda x: 1.1 - 0.35 * x)
    w.rod([c + u * 140 * k - f * 146 * k, c + u * 120 * k - f * 178 * k, c + u * 60 * k - f * 184 * k], 15 * k, 13 * k, 34 * k, W.BLUE, normal=s)
    if kind == "horse":
        for q in range(5):
            w.plate(c + u * (178 + 11 * q) * k + f * (92 + 18 * q) * k, s, u, (17 * k, 14 * k, 36 * k), GOLD if t != GOLD else RUBY)


def night(w):
    w.part = "walker"
    for x, z, g, k, t, kind in ((-520, 560, 0.4, 1.25, GOLD, "horse"), (560, 480, 2.6, 1.35, RUBY, "bull"), (90, 760, 0.1, 0.8, JADE, "deer"), (-760, 60, 1.2, 1.2, GOLD, "horse"), (780, -130, 1.9, 1.1, GOLD, "deer"), (-420, -680, 0.2, 1.3, RUBY, "bull")):
        walker(w, np.array([float(x), -620.0 + (40 if abs(x) > 700 else 0), float(z)]), on_(g, 0, 1), k, t, kind)
    w.part = "pony"                                                  # nobody has ever noticed him
    c = np.array([430.0, -470.0, -700.0])
    walker(w, c, W.unit(UP * 0.9 + X * 0.45), 1.0, JADE, "horse", up=W.unit(X * -0.9 + UP * 0.45))
    w.part = "rope"
    A = [math.pi / 2 + 0.80 + (math.tau - 1.60) * i / 12 for i in range(13)]
    for i, a in enumerate(A):
        c = on_(a, -520, 880)
        w.rod([c - UP * 70, c + UP * 90], 18, 18, 40, W.BLUE, normal=X)
        ball(w, c + UP * 104, 17, UP, GOLD, 15, 9)
        if i < 12:
            b = on_(A[i + 1], -520, 880)
            w.rod([c + UP * 78 + (b - c) * t - UP * 60 * math.sin(math.pi * t) for t in np.linspace(0.04, 0.96, 7)], 21, 21, 44, JADE, normal=UP)


def build(w):
    oldest(w)
    night(w)
    painted(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "head", "horn", "eye", "yawn", "rock", "sign", "walker", "pony", "rope", "floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Gaslights", "cytoplasm": ("Umbrella", "whorl"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
