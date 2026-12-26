"""The room of a man who draws maps, with a captain in it who has come back."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "leftthatbitblank"
SEED = 5113
NAME = "He Has Left That Bit Blank"
DESCRIPTION = "He has never been anywhere. He gets seasick in the bath. People go, and they come back, and they tell him, and he draws it. He has done all of the coast, with the little rivers, and he has done the mountains by putting a lot of small hills in. Where nobody was sure he has put a sea monster. He has got very good at sea monsters. The captain has come back about one of them. He says that there was nothing there at all. He went eleven hundred miles to look at it, and he had told the men. He would like a word. The parrot has already had one. There is a compass as big as a door, and there is a pair of dividers walking across the sea by itself, and there are ships, and there is a fat face in the corner blowing. The core is the bit that nobody has been to. It has not got anything on it. He has sharpened the pen for it nine times. He keeps on nearly starting. His wife says to put a whale. He would rather leave it. It is the only part of the whole thing that he is quite sure is right."
ORIGIN = {
    "maker": "everybody who came back, and told it a bit bigger",
    "today": "if you have been there then come in and tell him, and he will draw it",
    "needs": "a round room with one enormous old map going all the way round the walls, wiggly coasts of bright land and a flat dark sea, lines of small mountains, rivers, forests of little trees, a sea serpent in five loops, a giant octopus round a ship, a whale spouting, sailing ships, a great compass star with eight points, straight lines crossing from it, a wind with puffed cheeks, brass dividers walking, rolled charts in a rack, a tall desk with a small man with a pen, a cross captain with a big hat, a parrot, and in the middle a perfectly plain pale ball with a dotted line round it",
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


def blank(w):
    """It has not got anything on it."""
    w.part = "the blank bit"
    coat(w, lambda x, y, d: W.BLUE, 1000, 490)
    w.part = "dotted line"
    for q, (tl, n) in enumerate(((0.34, 34), (-0.5, 34))):
        ax = W.unit(UP + X * tl + FACE * 0.25); u = W.unit(np.cross(ax, Z)); v = np.cross(ax, u)
        for k in range(n):
            g = math.tau * k / n; d = u * math.cos(g) + v * math.sin(g)
            w.plate(d * 522, d, np.cross(ax, d), (17, 15, 52), (GOLD, RUBY)[q])
    w.part = "pen"                                                   # he keeps on nearly starting
    p, m = spot(FACE, 0.10, 0.02, 545); d = W.unit(FACE * 0.55 + X * 0.55 + UP * 0.75)
    w.rod([p, p + d * 60], 20, 16, 30, JADE, normal=X, taper=lambda t: 0.5 + 0.8 * t)
    w.rod([p + d * 62, p + d * 250], 16, 16, 62, GOLD, normal=X)
    for q in range(7):
        c = p + d * (120 + 34 * q); s = W.unit(np.cross(d, FACE))
        for e in (-1, 1):
            w.plate(c + s * e * 38, FACE, W.unit(s * e + d * 0.9), (30, 8, 66 - 4 * abs(q - 3)), RUBY if q % 3 else W.BLUE)


def land(a, y):
    """how far inside a coast, about -1 to 1"""
    v = 0.0
    for (ca, cy, ra, ry, k) in ((2.95, 200, 0.52, 270, 5), (4.05, -240, 0.62, 230, 7), (5.05, 260, 0.50, 220, 6), (6.05, -130, 0.52, 260, 5), (6.75, 330, 0.30, 130, 4), (2.70, -430, 0.34, 120, 4)):
        dx, dy = (a - ca) / ra / 1.32, (y - cy) / ry / 1.4
        g = math.atan2(dy, dx); r = math.hypot(dx, dy)
        v = max(v, 1.0 + 0.16 * math.sin(k * g) + 0.10 * math.sin((2 * k + 1) * g + 1) - r)
    return v


def wallmap(w):
    A0, A1 = math.pi / 2 + 0.60, math.pi / 2 + math.tau - 0.60
    for q in range(17):
        y = -640 + 80 * q
        R = min(930, math.sqrt(1090 ** 2 - (abs(y) + 40) ** 2))
        n = int((A1 - A0) * R / 86)
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            v = land(a, y)
            o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
            if v > 0.16:
                w.part = "land"
                t = JADE if v < 0.35 else (GOLD if (k * 7 + q * 3) % 7 else JADE)
                w.plate(on_(a, y, R) + o * 26, o, s, (72, 40, 78), t)
                if v > 0.48 and (k + q) % 2 == 0:
                    w.part = "mountain"
                    for j in range(3):
                        w.plate(on_(a, y - 14 + 20 * j, R) + o * 60, o, s, (18, 26, 66 - 21 * j), W.BLUE if j == 2 else RUBY)
                elif v > 0.34 and (k * 3 + q) % 4 == 0:
                    w.part = "tree"
                    w.plate(on_(a, y + 8, R) + o * 62, o, UP, (26, 24, 40), JADE); w.plate(on_(a, y - 24, R) + o * 56, o, UP, (9, 14, 20), GOLD)
            else:
                w.part = "sea"
                w.plate(on_(a, y, R + 16), o, s, (66, 12, 78), W.BLUE)
                if (k * 5 + q * 7) % 11 == 0:
                    w.part = "little wave"
                    for e in (-1, 1):
                        w.plate(on_(a + e * 0.018, y, R - 6), o, W.unit(s * e + UP * 0.6), (8, 9, 30), JADE)


def monsters(w):
    def P(a, y, r=850):
        return on_(a, y, min(r, math.sqrt(1030 ** 2 - y * y)))
    w.part = "sea serpent"
    for i in range(5):
        a0 = 3.32 + 0.155 * i
        pts = [P(a0 + 0.06 * (1 - math.cos(math.pi * t)), 60 + 110 * math.sin(math.pi * t) - 30 * i * 0.4, 830) for t in np.linspace(0, 1, 7)]
        w.rod(pts, 46 - 5 * i, 44 - 5 * i, 44, RUBY, normal=UP)
    h = P(3.24, 160, 800)
    w.rod([P(3.29, 50, 830), P(3.27, 120, 820), h], 46, 44, 44, RUBY, normal=UP); o = -W.unit(h * np.array([1, 0, 1]))
    ball(w, h + UP * 20, 44, UP, RUBY, 24, 15); w.rod([h + UP * 14 + o * 40, h + UP * 4 + o * 100], 40, 28, 30, RUBY, normal=UP); w.plate(h + UP * 36 + o * 40, o, UP, (22, 12, 22), GOLD); w.rod([h + o * 104, h + o * 150 - UP * 10], 10, 8, 24, JADE, normal=UP)
    w.part = "octopus"
    c = P(4.60, 40, 800)
    ball(w, c + UP * 40, 74, UP, RUBY, 28, 17, tall=1.25)
    o, s = -on_(4.60, 0, 1), on_(4.60 + math.pi / 2, 0, 1)
    for e in (-1, 1):
        w.plate(c + UP * 50 + o * 72 + s * 28 * e, o, UP, (28, 14, 34), GOLD)
    for j in range(8):
        g = math.pi * (1.02 + 0.96 * j / 7)
        w.rod([c + (s * math.cos(g) + UP * math.sin(g)) * (60 + 200 * t) + UP * (150 * t * t * (1 if j in (0, 1, 6, 7) else 0.2)) + s * 34 * math.sin(5 * t + j) for t in np.linspace(0, 1, 8)], 28, 24, 30, RUBY, normal=o, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "ship"
    for (a, y, r, k) in ((4.60, -210, 760, 1.0), (3.45, -110, 820, 0.9), (5.55, 20, 800, 1.0), (2.36, 60, 820, 0.8), (5.60, 480, 700, 0.7)):
        c = P(a, y, r); o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for j in range(3):
            w.plate(c - UP * 24 * k * j, o, s, (22 * k, (44 - 8 * j) * k, (170 - 34 * j) * k), GOLD)
        for j in (-1, 0, 1):
            m = c + s * 52 * k * j; w.rod([m + UP * 14 * k, m + UP * (150 - 20 * abs(j)) * k], 9 * k, 9 * k, 44 * k, GOLD, normal=o)
            for q in range(2):
                w.plate(m + UP * (56 + 48 * q) * k + o * 12 * k, W.unit(o + UP * 0.15), s, (40 * k, 7 * k, (50 - 8 * q) * k), W.BLUE if (j + q) % 2 else JADE)
    w.part = "whale"
    c = P(5.62, -350, 780); o, s = -on_(5.62, 0, 1), on_(5.62 + math.pi / 2, 0, 1)
    w.rod([c - s * 150, c - s * 60 + UP * 14, c + s * 40 + UP * 10, c + s * 130], 110, 96, 48, JADE, normal=UP, taper=lambda t: 0.45 + 0.8 * math.sin(math.pi * (0.1 + 0.6 * t)))
    for e in (-1, 1):
        w.plate(c - s * 176 + UP * 26 + o * 30 * e, W.unit(UP - s * 0.5), W.unit(o * e - s * 0.4), (44, 13, 76), JADE); w.rod([c + s * 70 + UP * 66, c + s * (70 + 20 * e) + UP * 130, c + s * (70 + 62 * e) + UP * 120], 11, 10, 34, W.BLUE, normal=o)


def desk(w):
    w.part = "compass star"
    c = np.array([-430.0, 640.0, 470.0]); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    w.ring(c, o, 118, 13, 14, 26, W.BLUE); w.ring(c, o, 158, 11, 11, 30, GOLD)
    for j in range(8):
        g = math.tau * j / 8; d = s * math.sin(g) + u * math.cos(g); L = 210 if j % 2 == 0 else 140
        for q in range(4):
            w.plate(c + d * (24 + L * (q + 0.5) / 4) + o * 14, o, d, ((46 if j % 2 == 0 else 32) * (1 - q / 4.4), 15, L / 4 * 0.95), (RUBY, GOLD)[j % 2])
    w.part = "straight line"
    for g in np.linspace(0.3, 5.9, 9):
        d = s * math.sin(g) + u * math.cos(g)
        P_ = [c + d * r_ - o * 60 for r_ in np.linspace(240, 560, 6)]; w.rod([p for p in P_ if 560 < np.linalg.norm(p) < 1060], 6, 6, 60, GOLD, normal=o)
    w.part = "wind with cheeks"
    c = np.array([520.0, 560.0, 560.0]); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    ball(w, c, 88, UP, W.BLUE, 30, 17)
    for e in (-1, 1):
        ball(w, c + o * 64 + s * 46 * e - u * 20, 36, UP, RUBY, 20, 13); w.rod([c + o * 84 + s * (18 + 20 * t) * e + u * (34 + 10 * math.sin(3 * t)) for t in np.linspace(0, 1, 4)], 9, 9, 14, JADE, normal=o)
        for q in range(3):
            w.plate(c + u * (70 + 14 * q) + s * e * (20 + 34 * q), o, W.unit(s * e + u * 0.4), (40, 30, 48), GOLD)
    w.ring(c + o * 102 - u * 26, o, 15, 12, 9, 7, JADE)
    for j in (-1, 0, 1):
        w.rod([c + o * 130 - u * 30 + (s * 0.5 * j - X * 0.6 - UP * 0.4) * t for t in np.linspace(0, 190, 5)], 9, 9, 40, W.BLUE, normal=o)
    w.part = "dividers"                                              # walking across the sea by itself
    c = np.array([600.0, -330.0, 480.0])
    for e in (-1, 1):
        w.rod([c + UP * 190, c + X * 84 * e + Z * 30 * e - UP * 130], 22, 18, 64, GOLD, normal=Z, taper=lambda t: 1.25 - 0.7 * t)
    w.ring(c + UP * 206, Z, 26, 26, 17, 9, GOLD)
    w.part = "roll of chart"
    for i in range(15):
        x = -300 + 150 * (i % 5) + 75 * ((i // 5) % 2); y = -850 + 66 * (i // 5)
        z = 470 + 20 * (i % 3)
        c = np.array([x, y, z])
        if np.linalg.norm(c) < 1050:
            for q in range(3):
                w.ring(c - Z * 70 * q, Z, 34, 66, 12, 8, RUBY if q == 1 else W.BLUE)
    w.part = "map maker"
    c = np.array([-560.0, -560.0, 520.0]); f = W.unit(np.array([1.0, 0, 0.2]))
    person(w, c, UP, f, JADE, legs=RUBY, k=1.6, arms=((1.3, 0.3), (0.7, 0.4)))
    w.part = "tall desk"
    w.plate(c + f * 120 + UP * 120, W.unit(UP - f * 0.5), Z, (130, 16, 180), GOLD); w.plate(c + f * 116 + UP * 134, W.unit(UP - f * 0.5), Z, (92, 9, 130), W.BLUE); w.rod([c + f * 130 - UP * 60, c + f * 130 + UP * 96], 40, 40, 52, GOLD, normal=Z)
    w.part = "captain"                                               # he would like a word
    c = np.array([560.0, -620.0, 160.0]) + np.array([60, 0, 90]); f = W.unit(np.array([-0.4, 0, 1.0]))
    c = np.array([-840.0, -470.0, 300.0]); f = W.unit(np.array([0.9, 0, 0.5]))
    person(w, c, UP, f, RUBY, legs=W.BLUE, k=1.75, arms=((1.5, 0.3), (0.3, 0.5)))
    s = np.cross(UP, f)
    w.part = "big hat"
    for j in (-1, 0, 1):
        w.plate(c + UP * (272 + (14 if j == 0 else 0)) + s * 40 * j, f, W.unit(s + UP * 0.35 * j), (40, 44, 48), GOLD if j else JADE)
    w.part = "parrot"
    q_ = c + UP * 230 + s * 96
    w.rod([q_ - UP * 60, q_, q_ + UP * 26], 34, 32, 34, JADE, normal=f); w.plate(q_ + UP * 30 + f * 24, f, UP, (15, 18, 20), GOLD); w.plate(q_ - UP * 96, f, UP, (20, 11, 46), RUBY)


def build(w):
    blank(w)
    desk(w)
    monsters(w)
    wallmap(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "the blank bit", "dotted line", "pen", "land", "mountain", "tree", "sea", "little wave", "sea serpent", "octopus", "ship", "whale", "compass star", "straight line", "wind with cheeks", "dividers", "roll of chart", "map maker", "tall desk", "captain", "big hat", "parrot")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Constellation", "cytoplasm": ("Feather", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
