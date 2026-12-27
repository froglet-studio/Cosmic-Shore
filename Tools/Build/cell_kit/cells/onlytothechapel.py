"""The inside of the walls of a very old house."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "onlytothechapel"
SEED = 5137
NAME = "The Fourth Panel from the Left"
DESCRIPTION = "The house is on that side. You can hear them having their dinner. In here it is as wide as a person who has not had any. There is a stair that goes up between the library and the blue bedroom, and there is a ladder down behind the clock, and there are eyes in the third duke, if you stand on the box. You press the rose, and not that rose. There is a very small chapel with one candle. A man came in here on a Tuesday in 1588, because there were soldiers in the hall, and somebody pushed him a pie in through the bread oven, and told him to stay where he was until they came to say that it was all right. They meant to. They have changed the wallpaper eleven times. He has got a mouse. He knows everybody's secrets as far down as the war, and he has not told anybody one of them, and he does rather wish that somebody would ask. The core is the chimney. All of the passages go round it, because it is warm. There is a door in the bricks, as big as a tea tray, and he sleeps behind it, and there is a light under it, and his shoes are outside. He puts them out every night to be cleaned. In four hundred years nobody has ever cleaned them, but it would be rude to give up."
ORIGIN = {
    "maker": "a carpenter who could keep his mouth shut",
    "today": "if you knock twice then he will think that it is all right",
    "needs": "the narrow dark space behind the walls of a great house, with the backs of wooden panels and laths and beams and a crooked stair of small steps climbing round and round, ladders going down holes, two round peepholes with light coming through and the back of a portrait, a panel standing open on a hinge with a rose carved on it, the backs of fireplaces, the back of a tall clock with its pendulum, bell wires running round corners to little bells, cobwebs, mice on a beam, a tiny chapel with one candle and a kneeler, and in the middle a colossal round chimney stack of brick with a very small door in it, light round the edge, and one pair of buckled shoes",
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


def chimney(w):
    """There is a light under it, and his shoes are outside."""
    w.part = "brick"
    def skin_(x, y, d):
        if d @ FACE > 0 and abs(x) < 0.24 and -0.42 < y < 0.10:
            return None
        return W.BLUE if d[1] > 0.93 else RUBY
    n_ = 15
    for q in range(n_):                                              # laid in courses, like a wall
        th = -1.33 + 2.66 * q / (n_ - 1); r = 502 * math.cos(th); m = max(6, int(math.tau * r / 112))
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m; d = np.array([math.cos(th) * math.cos(a), math.sin(th), math.cos(th) * math.sin(a)])
            x, y = d @ X, d[1]
            if d @ FACE > 0 and abs(x) < 0.29 and -0.46 < y < 0.12:
                continue
            h = math.sin(12.9898 * k + 78.233 * q) * 43758.5453; h -= math.floor(h); up_ = W.unit(np.array([-math.sin(th) * math.cos(a), math.cos(th), -math.sin(th) * math.sin(a)]))
            w.plate(d * (500 + 12 * h), d, up_, (math.tau * r / m * 0.90, 40, 80), RUBY if h < 0.72 else (W.BLUE if h < 0.90 else GOLD))
    w.part = "very small door"
    for i in range(3):
        for j in range(5):
            p, m = spot(FACE, -0.15 + 0.15 * i, -0.36 + 0.10 * j, 494); w.plate(p, m, UP, (70, 20, 49), JADE if i != 1 else W.BLUE)
    p, m = spot(FACE, 0.15, -0.14, 520); w.ring(p, m, 17, 15, 10, 8, GOLD)
    w.part = "light round the edge"
    for x0, y0, x1, y1 in ((-0.25, -0.44, 0.25, -0.44), (0.25, -0.44, 0.25, 0.11), (0.25, 0.11, -0.25, 0.11), (-0.25, 0.11, -0.25, -0.44)):
        w.rod([spot(FACE, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 520)[0] for t in np.linspace(0, 1, 7)], 24, 26, 40, GOLD, normal=FACE)
    w.part = "ledge"
    for k in range(-4, 5):
        g = math.pi / 2 + 0.105 * k; w.plate(on_(g, -262, 540), UP, on_(g, 0, 1), (56, 20, 116), W.BLUE)
    w.part = "pair of buckled shoes"
    for e in (-1, 1):
        c = np.array([34.0 * e - 6, -236.0, 566.0]); w.plate(c, UP, Z, (40, 24, 82), JADE); w.plate(c + UP * 22 - Z * 22, UP, Z, (38, 22, 36), JADE); w.plate(c + UP * 26 + Z * 6, W.unit(UP + Z), X, (22, 10, 34), GOLD)
    w.part = "top of the chimney"
    for q in range(4):
        w.ring(UP * (520 + 74 * q), UP, 250 - 16 * q + (36 if q == 3 else 0), 66, 40, 16, RUBY if q < 3 else W.BLUE)
    w.part = "smoke"
    w.rod([np.array([60 * math.sin(3 * t), 810 + 240 * t, 60 * math.cos(3 * t)]) for t in np.linspace(0, 1, 7)], 70, 24, 40, W.BLUE, normal=Z, taper=lambda t: 0.6 + t)


def behind(w):
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60; n = 13
    def bay(k):
        a = A0 + (A1 - A0) * (k + 0.5) / n; return a, -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    w.part = "beam"
    for k in range(n + 1):
        a = A0 + (A1 - A0) * k / n; w.rod([on_(a, y, min(960, math.sqrt(1090 ** 2 - y * y) - 40)) for y in (-640, -400, -200, 0, 200, 400, 620)], 54, 62, 104, GOLD if k % 3 == 0 else W.BLUE, normal=on_(a, 0, 1))
    for y in (-420, -90, 240, 540):
        R = min(960, math.sqrt(1090 ** 2 - y * y) - 40); w.rod([on_(a, y, R) for a in np.linspace(A0, A1, 60)], 46, 50, 110, W.BLUE, normal=UP)
    w.part = "lath"
    for k in range(n):
        a, o, s = bay(k)
        for q in range(17):
            y = -610 + 72 * q
            if (k, q) in ((2, 8), (2, 9), (9, 9), (9, 10), (9, 8), (9, 7), (9, 6)):
                continue
            R = min(1004, math.sqrt(1125 ** 2 - y * y) - 26); h = math.sin(12.9898 * k + 78.233 * q) * 43758.5453; h -= math.floor(h)
            w.plate(on_(a, y, R), o, W.unit(s + UP * 0.03 * (h - 0.5)), (42, 13, (A1 - A0) * R / n * (0.93 if h > 0.12 else 0.5)), W.BLUE if h < 0.90 else JADE)
    w.part = "crooked stair"
    N = 84
    for k in range(N):
        t = k / (N - 1); a = math.pi / 2 + 0.70 + math.tau * 1.55 * t; y = -610 + 1180 * t
        if math.sin(a) > 0.80 and abs(y) < 470:
            continue
        R = min(800, math.sqrt(1000 ** 2 - y * y)); w.plate(on_(a, y, R), W.unit(UP + on_(a, 0, 0.05 * math.sin(3 * k))), on_(a, 0, 1), (68, 18, 150), JADE if k % 2 else W.BLUE)
        if k % 4 == 0:
            w.rod([on_(a, y + 12, R - 66), on_(a, y + 118, R - 66)], 11, 11, 52, GOLD, normal=on_(a, 0, 1))


def secrets(w):
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60; n = 13
    def at(k, y, r=930):
        a = A0 + (A1 - A0) * (k + 0.5) / n; return on_(a, y, r), -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    w.part = "eyes in the third duke"                                # if you stand on the box
    for k, y in ((1, 90), (6, 60), (11, 110)):
        c, o, s = at(k, y)
        for e in (-1, 1):
            w.rod([c + s * 104 * e - UP * 130, c + s * 104 * e + UP * 130], 24, 20, 64, GOLD, normal=o); w.rod([c - s * 92 + UP * 130 * e, c + s * 92 + UP * 130 * e], 24, 20, 62, GOLD, normal=o); w.ring(c + s * 34 * e + UP * 30 + o * 12, o, 21, 12, 13, 10, RUBY)
            w.part = "light through a peephole"; w.rod([c + s * 34 * e + UP * 30 + o * 40, c + s * 40 * e + UP * 6 + o * 270], 13, 13, 54, GOLD, normal=UP, taper=lambda t: 0.6 + 1.2 * t); w.part = "eyes in the third duke"
        w.plate(c - UP * 210 + o * 40, UP, s, (110, 90, 120), W.BLUE)
    w.part = "panel with a rose on it"
    c, o, s = at(2, -60, 940); d = W.unit(o * 0.75 + s * 0.5); nn = np.cross(d, UP)
    for i in range(3):
        for j in range(4):
            w.plate(c + s * -110 + d * (34 + 62 * i) + UP * (-110 + 74 * j), nn, UP, (58, 18, 70), JADE if (i + j) % 2 else W.BLUE)
    for j in range(6):
        g = math.tau * j / 6; w.plate(c + s * -110 + d * 96 - nn * 20 + (d * math.cos(g) + UP * math.sin(g)) * 30, nn, d * math.cos(g) + UP * math.sin(g), (28, 13, 26), RUBY)
    w.part = "back of a clock"
    c, o, s = at(4, -200, 910)
    for e in (-1, 1):
        w.rod([c + s * 74 * e - UP * 200, c + s * 74 * e + UP * 180], 24, 40, 64, GOLD, normal=o)
    w.ring(c + UP * 250, o, 92, 40, 24, 20, GOLD); w.ring(c + UP * 250 + o * 16, o, 50, 13, 13, 15, JADE); w.rod([c + UP * 170, c + s * 26 - UP * 60], 11, 9, 50, W.BLUE, normal=o); w.ring(c + s * 28 - UP * 90, o, 26, 13, 26, 11, RUBY)
    w.part = "tiny chapel"
    c, o, s = at(9, -30, 960)
    for g in np.linspace(0, math.pi, 9):
        w.plate(c + (s * math.cos(g) + UP * math.sin(g)) * 130 + UP * 120, o, W.unit(-s * math.sin(g) + UP * math.cos(g)), (28, 50, 48), GOLD)
    for e in (-1, 1):
        w.rod([c + s * 130 * e - UP * 180, c + s * 130 * e + UP * 110], 28, 50, 70, GOLD, normal=o)
    w.plate(c - UP * 90, UP, s, (110, 60, 180), W.BLUE); w.rod([c - UP * 58, c + UP * 30], 24, 24, 40, W.BLUE, normal=o); w.plate(c + UP * 56, o, UP, (20, 18, 42), GOLD); w.plate(c + UP * 160, o, UP, (17, 12, 110), RUBY); w.plate(c + UP * 176 + o * 13, o, s, (17, 12, 70), RUBY)
    w.part = "bell wire"
    for q, y in enumerate((610, 640)):
        R = math.sqrt(1080 ** 2 - y * y) - 160; w.rod([on_(a, y, R) for a in np.linspace(A0, A1, 40)], 6, 6, 90, W.BLUE, normal=UP)
    for k in range(18):
        a = A0 + (A1 - A0) * (k + 0.5) / 18; c = on_(a, 560, 720); w.rod([c + UP * 70, c + UP * 34 + X * 10, c + UP * 24], 7, 7, 30, W.BLUE, normal=Z); w.ring(c, UP, 22, 26, 9, 8, (GOLD, RUBY, JADE)[k % 3]); w.ring(c - UP * 22, UP, 33, 14, 9, 10, (GOLD, RUBY, JADE)[k % 3])
    w.part = "cobweb"
    for (k, y) in ((0, 430), (5, 440), (8, -340), (12, 420), (3, 450)):
        c, o, s = at(k, y, 850)
        if np.linalg.norm(c) > 1040:
            c = c * 1020 / np.linalg.norm(c)
        for j in range(8):
            g = math.tau * j / 8; dd = s * math.cos(g) + UP * math.sin(g); w.rod([c + dd * 12, c + dd * 98], 4, 4, 42, W.BLUE, normal=o)
        for r in (34, 62, 88):
            w.ring(c + o * 5, o, r, 4, 4, 16, W.BLUE)
    w.part = "mouse"
    for i in range(7):
        a = A0 + (A1 - A0) * (0.12 + 0.11 * i); c = on_(a, (-376, -46, 284)[i % 3], 905); s = on_(a + math.pi / 2, 0, 1); w.rod([c, c + s * 38], 28, 26, 21, JADE if i % 2 else RUBY, normal=UP); w.plate(c + s * 52, s, UP, (15, 20, 15), JADE if i % 2 else RUBY); w.rod([c - s * 14, c - s * 60 - UP * 22], 7, 7, 26, GOLD, normal=UP)
        for e in (-1, 1):
            w.plate(c + s * 40 + UP * 24 - on_(a, 0, 11 * e), s, UP, (14, 7, 16), JADE if i % 2 else RUBY)
    w.part = "ladder down a hole"
    for x, z in ((-430, 480), (520, 400)):
        b, t = np.array([float(x), -740.0, float(z)]), np.array([x * 1.05, -60.0, z * 1.05]); s = W.unit(np.cross(t - b, Z))
        for e in (-1, 1):
            w.rod([b + s * 44 * e, t + s * 44 * e], 16, 16, 80, GOLD, normal=Z)
        for q in range(10):
            w.plate(b + (t - b) * (q + 0.5) / 10, Z, s, (14, 14, 78), GOLD)
    w.part = "floor board"
    for i in range(-7, 8):
        z0 = 700 * math.sqrt(max(0, 1 - (i / 7.8) ** 2))
        if i not in (-4, 5):
            w.rod([np.array([98.0 * i, -742.0, -z0]), np.array([98.0 * i, -742.0, z0])], 86, 18, 170, W.BLUE if i % 4 else JADE, normal=UP)


def build(w):
    chimney(w)
    secrets(w)
    behind(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brick", "very small door", "light round the edge", "ledge", "pair of buckled shoes", "top of the chimney", "smoke", "beam", "lath", "crooked stair", "eyes in the third duke", "light through a peephole", "panel with a rose on it", "back of a clock", "tiny chapel", "bell wire", "cobweb", "mouse", "ladder down a hole", "floor board")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Chaseindoors", "cytoplasm": ("Endgame", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
