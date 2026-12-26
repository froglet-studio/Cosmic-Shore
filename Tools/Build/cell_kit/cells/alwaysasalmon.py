"""The inside of a dam, where the fish have a staircase of their own."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "alwaysasalmon"
SEED = 4241
NAME = "It Is Always a Salmon"
DESCRIPTION = "When they built the dam they forgot about the salmon, and then they remembered, and they were very sorry, and they put in stairs. There are ninety steps. Each one is a pool with a gap in it, and the water comes down, and the salmon go up. They have been at sea for four years. They are going home, to the very same bend in the very same river, and nobody has told them that there is a wall. Half way up there is a window. A woman called Maureen sits behind it with a clicker and a flask, and she counts them. Click. She has done four hundred thousand and six. It is always a salmon. The core is one who has stopped at the window. He is not tired. It is just that he has been swimming for nine hundred miles, and nobody has looked at him the whole way, and she waved."
ORIGIN = {
    "maker": "a dam, some salmon and somebody who was sorry",
    "today": "if you put a wall across a river then you owe somebody some stairs",
    "needs": "the inside of a great concrete dam with a long staircase of water winding up round the wall, step after step of square pools with green water pouring from each into the next, red salmon leaping between them, three tall round turbines like flowers far below, a round window of yellow light with a woman with a clicker and a flask, a huge number board, pipes, an iron walkway, and in the middle the big pink and silver face of a salmon with a hooked chin",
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


STEPS = 56


def step(k):
    return 1.95 + 0.262 * k, -640.0 + 25.0 * k                       # two turns and a bit


def reach(y):
    return min(900.0, math.sqrt(1068 ** 2 - y * y) - 92)


def salmon(w):
    """She waved."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.42 * e, 0.24, [(17, W.BLUE, 34), (46, GOLD, 29), (74, JADE, 24)])
    w.part = "scale"
    for j, y in enumerate(np.linspace(-0.88, 0.94, 15)):
        n = int(26 * math.sqrt(1 - y * y)) + 4
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            q = math.sqrt(1 - y * y)
            d = W.unit(s * q * math.cos(a) + FACE * q * math.sin(a) + UP * y)
            x = abs(d @ s)
            if d @ FACE > 0 and (math.hypot(x - 0.42, y - 0.24) < 0.21 or (x < 0.36 and -0.54 < y < 0.20)):
                continue
            t = JADE if y > 0.42 else RUBY if y > -0.30 else W.BLUE
            w.plate(d * 496, W.unit(d + UP * 0.2), -UP + d * (d @ UP), (math.tau * 496 * q / n * 0.84, 15, 64), t)
    w.part = "jaw"
    for q, (y, wide, lift) in enumerate(((0.10, 190, 512), (0.02, 170, 548), (-0.07, 140, 574), (-0.15, 104, 584), (-0.22, 66, 572))):
        p, n = spot(FACE, 0, y, lift)
        for x in range(4):
            w.plate(p + s * (x - 1.5) * wide / 4, n, s, (46, 28, wide / 4 * 0.94), JADE if q < 2 else RUBY)
    pts = []
    for x, y, lift in ((-0.30, -0.24, 508), (-0.20, -0.38, 532), (0.0, -0.46, 552), (0.20, -0.38, 532), (0.30, -0.24, 508)):
        pts.append(spot(FACE, x, y, lift)[0])
    w.rod(pts, 44, 34, 50, RUBY, normal=FACE)
    p, n = spot(FACE, 0, -0.42, 566)                                 # a hooked chin
    w.rod([p, p + n * 30 + UP * 44, p + n * 26 + UP * 92], 36, 30, 34, GOLD, normal=n, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "freckle"
    r = np.random.default_rng(7)
    for i in range(15):
        x, y = r.uniform(-0.55, 0.55), r.uniform(0.42, 0.74)
        if x * x + y * y < 0.8:
            p, n = spot(FACE, x, y, 520)
            w.ring(p, n, 12, 14, 14, 6, GOLD)
    w.part = "fin"
    for e in (-1, 1):
        for q in range(5):
            p = W.unit(s * e - UP * (0.30 + 0.09 * q) + FACE * (0.12 - 0.12 * q)) * 505
            w.rod([p, p + s * e * (150 - 16 * q) - UP * (40 + 26 * q)], 36, 9, 52, GOLD if q % 2 else JADE, normal=FACE)


def ladder(w):
    """There are ninety steps."""
    for k in range(STEPS):
        a, y = step(k)
        R = reach(y)
        if W.unit(on_(a, y, R)) @ Z > 0.80:
            continue
        o = on_(a, 0, 1)
        s = np.cross(UP, o)
        wide = 0.262 * R
        c = on_(a, y, R)
        w.part = "pool"
        for x in (-1, 0, 1):
            w.plate(c + s * wide * 0.33 * x + UP * 6, UP, o, (wide * 0.30, 11, 150), JADE)
            for e in (-1, 1):
                w.plate(c + s * wide * 0.33 * x + o * 88 * e - UP * 12, o, s, (72 if e < 0 else 90, 22, wide * 0.31), W.BLUE if e > 0 else GOLD)
        w.part = "weir"
        for e in (-1, 1):                                            # a gap in it
            w.plate(c - s * wide * 0.5 + o * 48 * e + UP * 44, s, o, (52, 9, 46), RUBY)
        w.part = "fall"
        for x in (-1, 1):
            w.rod([c - s * wide * 0.5 + o * 12 * x + UP * 16, c - s * wide * 0.60 + o * 12 * x - UP * 2, c - s * wide * 0.64 + o * 14 * x - UP * 38], 22, 11, 27, JADE if x > 0 else W.BLUE, normal=o)
        if k % 3 == 0 and 0 < k < STEPS - 1:
            hop = 62 + 30 * (k % 4) / 2
            b = c - s * wide * 0.40 + UP * (30 + hop)
            leaper(w, b, W.unit(s + UP * (0.75 if k % 4 else 0.25)), o, 0.92)
        elif k % 6 == 1:
            leaper(w, c + UP * 34, s, o, 0.72)


def leaper(w, c, f, side, k):
    """They are going home."""
    u = W.unit(np.cross(side, f))
    u = u if u @ UP > 0 else -u
    w.part = "leaper"
    for q, big in enumerate((13, 23, 28, 27, 21, 12)):
        x = 66 - 25 * q
        bend = u * (-10 * ((q - 2.5) / 2.5) ** 2) * k
        w.ring(c + f * x * k + bend, f, big * k, 24 * k, 12 * k, 8, RUBY if q else JADE)
    for e in (-1, 1):
        w.plate(c - f * 88 * k + u * 18 * e * k - u * 14 * k, side, W.unit(u * e - f * 0.6), (22 * k, 8, 44 * k), JADE)
        w.plate(c + f * 54 * k + side * 17 * k * e + u * 6 * k, side, f, (10 * k, 6, 10 * k), GOLD)
    w.plate(c + u * 36 * k, side, W.unit(u - f * 0.7), (26 * k, 7, 34 * k), JADE)
    for q in range(3):
        w.plate(c - f * (120 + 18 * q) * k - u * (26 + 16 * q) * k + side * (16 * (q - 1)), u, f, (9, 7, 13), W.BLUE)


def window(w):
    """It is always a salmon."""
    d = at(0.10, 0.62)
    c, n = d * 1020, -d
    s = W.unit(np.cross(UP, d))
    up = W.unit(np.cross(n, s))
    up = up if up @ UP > 0 else -up
    w.part = "window"
    for big, back, t in ((176, 0, RUBY), (150, -12, GOLD)):
        w.ring(c + n * back, n, big, 34, 40, 26, t)
    for x in range(-3, 4):
        for y in range(-3, 4):
            if x * x + y * y < 11:
                w.plate(c - n * 56 + s * 42 * x + up * 42 * y, n, up, (38, 9, 38), GOLD if (x + y) % 2 else W.BLUE)
    w.part = "maureen"
    b = c - n * 6 - up * 66
    limb(w, [b - up * 16, b + up * 30, b + up * 68], 36, JADE, 24)
    ball(w, b + up * 104, 31, up, GOLD, 20, 10)
    for q in range(7):
        g = math.pi * q / 6
        ball(w, b + up * (112 + 28 * math.sin(g)) + s * 32 * math.cos(g) - n * 8, 14, up, RUBY, 14, 6)
    for e in (-1, 1):
        w.plate(b + up * 108 + n * 31 + s * 11 * e, n, up, (8, 7, 11), RUBY)
    limb(w, [b + up * 60 + s * 34, b + up * 76 + s * 68 + n * 14, b + up * 124 + s * 74 + n * 20], 12, JADE, 22)     # she waved
    ball(w, b + up * 142 + s * 76 + n * 20, 13, up, GOLD, 13, 6)
    limb(w, [b + up * 60 - s * 34, b + up * 24 - s * 58 + n * 16, b + up * 40 - s * 30 + n * 40], 12, JADE, 22)
    w.plate(b + up * 46 - s * 26 + n * 50, n, up, (22, 14, 26), RUBY)
    w.part = "flask"
    for q, t in enumerate((GOLD, RUBY, RUBY, GOLD)):
        w.ring(c - up * (104 - 22 * q) + s * 92 + n * 18, up, 17 - 2 * (q == 3), 20, 9, 8, t)
    w.part = "digit"                                                 # four hundred thousand and six
    seg = {"4": "bcfg", "0": "abcdef", "6": "acdefg"}
    for q, ch in enumerate("400006"):
        d2 = at(0.36, 0.62 + 0.40 - 0.16 * q)
        p, m = d2 * 1064, -d2
        t1 = -W.unit(np.cross(UP, d2))
        v = np.cross(d2, t1)
        v = v if v @ UP > 0 else -v
        for g, (x, y, tall) in dict(a=(0, 1, 0), b=(1, 0.5, 1), c=(1, -0.5, 1), d=(0, -1, 0), e=(-1, -0.5, 1), f=(-1, 0.5, 1), g=(0, 0, 0)).items():
            if g in seg[ch]:
                w.plate(p - t1 * 40 * x * (1 if t1 @ s > 0 else -1) * -1 + v * 58 * y, m, v if tall else t1, (15, 14, 52 if tall else 58), RUBY)


def works(w):
    """Far below, three tall round turbines like flowers."""
    for i, (x, z) in enumerate(((-250, 130), (250, 130), (0, -290))):
        c = np.array([float(x), -760.0, float(z)])
        w.part = "turbine"
        for big, h, t in ((168, 0, JADE), (182, -44, GOLD)):
            w.ring(c + UP * h, UP, big, 40, 28, 30, t)
        for k in range(9):
            g = math.tau * k / 9 + 0.2 * i
            o = on_(g, 0, 1)
            t = np.cross(UP, o)
            w.rod([c + o * 48, c + o * 98 + t * 20, c + o * 142 + t * 62], 62, 13, 44, RUBY if k % 3 else GOLD, normal=W.unit(UP + t * 0.7))
        ball(w, c + UP * 14, 40, UP, GOLD, 26, 11)
    w.part = "pipe"
    for i, a0 in enumerate((0.05, 3.05, 4.7)):
        pts = [at(la, a0 + 0.35 * math.sin(2.4 * la)) * 1040 for la in np.linspace(1.35, 0.92, 8)]
        w.rod(pts, 92, 92, 58, (GOLD, JADE, RUBY)[i], normal=lambda q: W.unit(q))
    w.part = "seam"                                                  # great blocks of concrete
    for k in range(12):
        a = math.tau * (k + 0.5) / 12
        pts = [at(la, a) * 1106 for la in np.linspace(-1.0, 1.42, 26)]
        for i, q in enumerate(pts):
            if W.unit(q) @ Z < 0.86:
                w.plate(q, W.unit(q), np.cross(W.unit(np.cross(UP, q)), W.unit(q)), (18, 16, 88), RUBY if k % 3 == 0 else W.BLUE)
    w.part = "crane"
    for y, R in ((720.0, 700), (872.0, 520)):
        n = int(math.tau * R / 74)
        for k in range(n):
            a = math.tau * k / n
            w.plate(on_(a, y, R), UP, np.cross(UP, on_(a, 0, 1)), (40, 24, 68), GOLD if y < 800 else JADE)
    for k in range(18):
        a = math.tau * k / 18
        w.rod([on_(a, 720, 700), on_(a, 872, 520)], 15, 15, 74, W.BLUE if k % 3 else RUBY, normal=UP)


def build(w):
    salmon(w)
    window(w)
    ladder(w)
    works(w)
    w.part = "concrete"
    courses(w, lambda d, i, k: W.BLUE, base=1154, tall=118, wide=156)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "jaw", "scale", "freckle", "fin", "pool", "weir", "fall", "leaper", "window", "maureen", "flask", "digit", "turbine", "pipe", "crane", "seam")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Veins", "cytoplasm": ("Minnow", "streams"), "sky": "River"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Kingfisher", "element": "Time", "count": 4},
    {"species": "Crayfish", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
