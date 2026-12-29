"""A hall with a pool in it, where the whole city keeps its time."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "theboynoddedoff"
SEED = 4201
NAME = "The Boy Nodded Off"
DESCRIPTION = "There is a bronze bowl with a small hole in it, and it floats on the pool. The water comes in through the hole. When the bowl goes down with a clonk, a boy hits the gong, and puts an empty one on the water, and that is how it gets to be later. It has worked for six hundred years. It is a warm room, though, and it is very quiet, and there is the sound of water. So the boy has nodded off. Three bowls have gone down. All over the city it is still ten past four. The queen is on her ninth cup of tea. The market has not shut, and a man who was to be hanged at half past has got out a pack of cards. The core is the gong. It has seen the bowls go. It is not able to do it by itself. It is looking at the boy, and humming, as loudly as it dares."
ORIGIN = {
    "maker": "a bowl with a hole in it, a pool and a boy",
    "today": "if nobody says that it is later then it is not",
    "needs": "the inside of a great round wooden hall with red pillars and rings of beams, a round pool of green water in rings of ripples with bronze bowls floating in it, some tipping and three sunk to the bottom, a stair of four big water tanks each pouring into the next, a wooden tower with little men who come out with signs, a boy asleep against a post with his mallet, a cat fishing, and in the middle a huge gong hung on a red frame",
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


G = -400.0
DEEP = -690.0


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def gong(w):
    """Humming, as loudly as it dares."""
    s = np.cross(UP, FACE)
    w.part = "gong"
    for F in (FACE, -FACE):
        c = np.cross(UP, F)
        for R, m, t, high in ((0.0, 1, GOLD, 60), (0.13, 7, GOLD, 58), (0.27, 13, RUBY, 44), (0.43, 20, GOLD, 48), (0.60, 26, JADE, 40), (0.76, 32, GOLD, 48)):
            for k in range(m):
                g = math.tau * k / m
                p, n = spot(F, R * math.cos(g), R * math.sin(g), 500 + (26 if R < 0.2 else 0))
                w.plate(p, n, -c * math.sin(g) + UP * math.cos(g), (high, 22, 500 * R * math.tau / m * 0.9 if m > 1 else 60), t)
        w.part = "boss"
        for k in range(16):
            g = math.tau * (k + 0.5) / 16
            p, n = spot(F, 0.52 * math.cos(g), 0.52 * math.sin(g), 516)
            w.ring(p, n, 15, 22, 13, 7, RUBY)
        w.part = "gong"
    w.part = "frame"
    for e in (-1, 1):
        for x in (590, 650):
            w.rod([s * x * e + UP * (G - 60), s * x * e + UP * 610], 40, 40, 66, RUBY, normal=FACE)
        for y in (-240, 60, 360):
            w.plate(s * 620 * e + UP * y, UP, s, (44, 30, 100), GOLD)
        w.rod([s * 150 * e + UP * 470, s * 180 * e + UP * 620], 18, 18, 50, GOLD, normal=FACE)
        pts = [s * e * x + UP * y for x, y in ((640, 640), (740, 650), (800, 700), (790, 770), (730, 775))]
        w.rod(pts, 50, 40, 52, GOLD, normal=FACE, taper=lambda t: 1.1 - 0.6 * t)
    for y, h in ((640, 40), (706, 28)):
        w.rod([-s * 690 + UP * y, UP * (y + 26), s * 690 + UP * y], 48, h, 76, RUBY if y < 700 else GOLD, normal=UP)


def bowl(w, c, up, k, t=GOLD):
    w.part = "bowl"
    for q, (big, h) in enumerate(((30, -52), (58, -34), (80, -6), (90, 24))):
        w.ring(c + up * h * k, up, big * k, 30 * k, 16 * k, 9 + 3 * q, t if q != 3 else RUBY)


def pool(w):
    """A bronze bowl with a small hole in it."""
    w.part = "water"
    R = 560
    while R < 900:
        m = int(math.tau * R / 70)
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 44) % 2)) / m
            near = min(math.hypot(R * math.cos(a) - B[0], R * math.sin(a) - B[1]) for B in FLOAT)
            if near > 104:
                w.plate(on_(a, G + 7 * math.sin(0.09 * near), R), UP, np.cross(UP, on_(a, 0, 1)), (26, 9, 62), JADE if near % 66 < 40 else W.BLUE)
        R += 42
    for i, (x, z) in enumerate(FLOAT):
        lean = W.unit(UP + X * (0, 0.5, 0.1, 0, 0.8, 0.1, 0.3)[i] + Z * 0.1)
        bowl(w, np.array([x, G + (24, -4, 20, 26, -20, 22, 12)[i], z]), lean, 1.0)
    for a, r in ((1.05, 760), (1.85, 700), (4.1, 740)):              # three have gone down
        bowl(w, on_(a, DEEP + 60, r), W.unit(UP + X * 0.5), 0.9, JADE)
        w.part = "bubble"
        for q in range(5):
            w.ring(on_(a + 0.03 * (q % 2), DEEP + 130 + 34 * q, r), UP, 8 + 2 * q, 10, 7, 6, W.BLUE)
    w.part = "rim"
    for r, y, t in ((925, G + 12, RUBY), (985, G + 12, GOLD)):
        m = int(math.tau * r / 84)
        for k in range(m):
            a = math.tau * k / m
            w.plate(on_(a, y, r), UP, np.cross(UP, on_(a, 0, 1)), (52, 26, 78), t)
    w.part = "bed"
    for la in np.arange(-1.45, -0.42, 0.115):
        m = max(5, int(math.tau * 1040 * math.cos(la) / 104))
        for k in range(m):
            d = at(la, math.tau * k / m)
            w.plate(d * 1050, d, np.cross(UP, d), (92, 14, 88), W.BLUE if (k + int(la * 9)) % 5 else JADE)


FLOAT = ((-420, 610), (430, 640), (760, 60), (-770, -60), (520, -560), (-480, -600), (10, -760))


def hall(w):
    m = 14
    for k in range(m):                                               # red pillars
        a = math.tau * (k + 0.5) / m + math.pi / 2
        o = on_(a, 0, 1)
        if W.unit(on_(a, 100, 1010)) @ Z > 0.84:
            continue
        w.part = "pillar"
        for q in range(8):
            w.ring(on_(a, G + 50 + 78 * q, 985), UP, 31, 74, 18, 8, RUBY)
        w.part = "bracket"
        for q in range(3):
            w.plate(on_(a, 262 + 40 * q, 965 - 22 * q), UP, np.cross(UP, o), (36, 26, 90 + 64 * q), (GOLD, JADE, GOLD)[q])
            w.plate(on_(a, 262 + 40 * q, 940 - 30 * q), UP, o, (32, 22, 100 + 50 * q), (JADE, GOLD, JADE)[q])
        w.part = "rafter"
        pts = [on_(a, y, r) for r, y in ((930, 400), (760, 560), (560, 740), (340, 900), (150, 1010))]
        w.rod(pts, 34, 40, 78, RUBY, normal=UP)
    w.part = "beam"
    for r, y, t in ((900, 440, GOLD), (700, 640, JADE), (480, 810, GOLD), (270, 950, JADE)):
        n = int(math.tau * r / 82)
        for k in range(n):
            a = math.tau * k / n
            q = on_(a, y, r)
            if W.unit(q) @ Z < 0.8:
                w.plate(q, W.unit(on_(a, 1.0, 0.9)), np.cross(UP, on_(a, 0, 1)), (44, 30, 78), t)
    w.part = "coffer"
    for j, (r, y) in enumerate(((900, 580), (690, 770), (470, 920))):
        n = int(math.tau * r / 130)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            q = W.unit(on_(a, y, r)) * 1088
            if W.unit(q) @ Z < 0.78:
                for h in (0, 1):
                    w.plate(q - W.unit(q) * 16 * h, W.unit(q), np.cross(UP, on_(a, 0, 1)), ((92, 12, 92), (46, 12, 46))[h], (W.BLUE, (RUBY, GOLD, JADE)[(j + k) % 3])[h])


def tanks(w):
    """Each pours into the next."""
    for q in range(4):
        a = 2.55 + 0.30 * q
        c = on_(a, -190 + 128 * q, 850)
        o = on_(a, 0, 1)
        s = np.cross(UP, o)
        w.part = "tank"
        for h in (-34, 24):
            for x in (-1, 1):
                for g in (-0.5, 0.5):
                    w.plate(c + s * 74 * x + o * 72 * g + UP * h, s, o, (54, 18, 68), GOLD if h > 0 else RUBY)
                    w.plate(c + o * 74 * x + s * 72 * g + UP * h, o, s, (54, 18, 68), GOLD if h > 0 else RUBY)
        w.plate(c + UP * 38, UP, s, (124, 9, 124), JADE)
        w.part = "leg"
        for x in (-1, 1):
            for z in (-1, 1):
                w.rod([c + s * 66 * x + o * 66 * z - UP * 66, c + s * 66 * x + o * 66 * z + UP * (G + 26 - c[1])], 22, 22, 64, RUBY, normal=o)
        w.part = "pour"
        if q:
            p = c - UP * 18 + (on_(a - 0.30, 0, 850) - on_(a, 0, 850)) * 0.36
            e = on_(a - 0.30, -190 + 128 * (q - 1) + 50, 850) - (on_(a - 0.30, 0, 850) - on_(a, 0, 850)) * 0.16
            w.rod([p, p + (e - p) * 0.5 + UP * 44, e], 17, 17, 40, JADE, normal=o)


def tower(w):
    """Little men who come out with signs."""
    c = on_(0.38, 0, 840)
    f = W.unit(-c * 0.7 + Z * 500)
    s = np.cross(UP, f)
    for j in range(4):
        y, big = G + 60 + 158 * j, 118 - 17 * j
        w.part = "tower"
        for g in range(4):
            d = f * math.cos(g * math.pi / 2) + s * math.sin(g * math.pi / 2)
            t = np.cross(UP, d)
            for e in (-1, 1):
                w.plate(c + UP * y + d * big + t * big * 0.72 * e, d, UP, (big * 0.44, 18, 104), RUBY)
            w.plate(c + UP * (y + 64) + d * (big + 26), W.unit(UP + d * 0.55), t, (76, 15, big * 2.3), GOLD if j % 2 else JADE)
        person(w, c + UP * (y - 50) + f * (big - 10), UP, f, GOLD if j % 2 == 0 else JADE, k=1.5, arms=((0.7, 0.9), (0.7, 0.9)))
        w.part = "sign"
        w.plate(c + UP * (y + 14) + f * (big + 26), f, UP, (44, 8, 58), W.BLUE)
        for q in range(j + 1):
            w.plate(c + UP * (y + 32 - 13 * q) + f * (big + 34), f, s, (6, 6, 30), RUBY)


def boy(w):
    """So the boy has nodded off."""
    c = np.array([-300.0, G + 24, 905.0])
    f = W.unit(np.array([0.4, 0, 0.75]))
    s = np.cross(UP, f)
    w.part = "boy"
    limb(w, [c + UP * 34 - f * 34, c + UP * 90 - f * 30, c + UP * 140 - f * 8], 34, JADE, 26)
    ball(w, c + UP * 186 + f * 22, 38, UP, GOLD, 24, 11)
    w.ring(c + UP * 206 + f * 14, UP, 36, 20, 14, 10, W.BLUE)
    for e in (-1, 1):
        limb(w, [c + UP * 26 + s * 20 * e, c + UP * 62 + f * 64 + s * 30 * e, c + UP * 8 + f * 104 + s * 34 * e], 16, RUBY, 26)
        limb(w, [c + UP * 128 + s * 34 * e, c + UP * 78 + f * 24 + s * 52 * e, c + UP * 58 + f * 62 + s * 16 * e], 13, JADE, 24)
        w.plate(c + UP * 186 + f * 62 + s * 15 * e, f, s, (6, 6, 20), RUBY)
    w.part = "mallet"
    w.rod([c + f * 80 + s * 90 + UP * 14, c + f * 40 + s * 200 + UP * 20], 12, 12, 60, GOLD, normal=UP)
    ball(w, c + f * 36 + s * 214 + UP * 26, 30, UP, RUBY, 24, 10)
    w.part = "zed"
    for q in range(3):
        z, big = c + UP * (270 + 62 * q) + f * 30 + s * 24 * q, 15 + 7 * q
        w.rod([z - s * big + UP * big, z + s * big + UP * big, z - s * big - UP * big, z + s * big - UP * big], 8, 8, big * 1.9, GOLD, normal=f)
    w.part = "cat"
    c = np.array([330.0, G + 26, 890.0])
    f = W.unit(np.array([0.1, 0, -1.0]))
    s = np.cross(UP, f)
    limb(w, [c - f * 40 + UP * 30, c + UP * 62, c + f * 34 + UP * 92], 29, RUBY, 26)
    ball(w, c + f * 54 + UP * 120, 28, UP, RUBY, 20, 9)
    for e in (-1, 1):
        w.plate(c + f * 48 + UP * 152 + s * 18 * e, f, UP, (16, 8, 26), RUBY)
    w.rod([c + f * 40 + UP * 66, c + f * 84 + UP * 36, c + f * 104 - UP * 30], 15, 15, 32, GOLD, normal=s)
    w.rod([c - f * 60 + UP * 20, c - f * 100 + UP * 60, c - f * 84 + UP * 116], 14, 14, 34, RUBY, normal=s)


def build(w):
    gong(w)
    boy(w)
    pool(w)
    tanks(w)
    tower(w)
    hall(w)
    w.part = "plank"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.42, base=1150, tall=92, wide=74)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "gong", "boss", "frame", "bowl", "rim", "pillar", "bracket", "rafter", "beam", "coffer", "tank", "pour", "tower", "sign", "boy", "mallet", "zed", "cat", "water")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Pendulums", "cytoplasm": ("Threeatonce", "streams"), "sky": "Galleries"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "WaterStrider", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Backswimmer", "element": "Space", "count": 4},
]
HIVES = []
