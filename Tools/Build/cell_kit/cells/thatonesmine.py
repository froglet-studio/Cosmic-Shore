"""The warm end of a cave in June, where three thousand mothers have all left their babies in the same place."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "thatonesmine"
SEED = 4691
NAME = "No, That One's Mine"
DESCRIPTION = "There is a warm bit at the top, and that is where you leave them. They go upside down in a heap, and they keep each other hot, and then everybody goes out to supper. There are three thousand of them and they are all bald and they are all shouting. Then the mothers come back. It is as dark as a cupboard. You would think that anybody might be handed the wrong one. But she comes in over the top of all of them with her mouth full of moth, and she calls out once, and three thousand of them call back, and she says, no, no, no, no, that one is mine. She has got it right every night so far. They can tell by the voice, and also by the smell, and he has always got one ear folded over. The core is one of them. He has got the one ear folded over. He is the only one who has not shouted at all. He is waiting. He has got his eyes shut, because it is easier to hear like that, and he is very nearly smiling. She has just come round the corner."
ORIGIN = {
    "maker": "a warm roof and a great many mothers",
    "today": "if you hear yours then say yes",
    "needs": "the domed end of a cave with rows and rows of bats hanging by their feet from every ledge, wrapped up in their own wings like umbrellas, a stream of mothers coming in along a curling line, one very big one close by with her wings spread right out and every finger bone showing and a moth in her mouth, more moths, a few bats stretched and yawning, one hanging by one foot, and in the middle one very large bald baby face the wrong way up, with a round snout, eyes shut and enormous ears hanging down, one of them folded over",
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


def heap(w):
    """He can hear her."""
    side = np.cross(UP, FACE)
    w.part = "face"
    def bald(x, y, d):
        f = d @ FACE
        if f > 0.2 and math.hypot(x, y - 0.10) < 0.17:                 # a snout goes here
            return None
        if f > 0.2 and (math.hypot(abs(x) - 0.44, y + 0.12) < 0.27 or (abs(x) < 0.40 and 0.30 < y < 0.62)):
            return W.BLUE
        if y > 0.80 or f < -0.25:
            return W.BLUE
        return RUBY if math.sin(16 * y + 2.2 * math.cos(5 * x)) > -0.80 else GOLD
    coat(w, bald, 1150, 492)
    w.part = "snout"
    for R, z, b, t in ((86, 520, 36, GOLD), (50, 552, 36, GOLD)):
        w.ring(FACE * z + UP * 50, FACE, R, 34, b, int(math.tau * R / 46), t)
    for e in (-1, 1):
        w.ring(FACE * 584 + UP * 52 + side * 25 * e, FACE, 11, 14, 11, 7, RUBY)
        for q in range(6):                                           # he is only waiting
            t = q / 5
            p, n = spot(FACE, e * (0.03 + 0.30 * t), 0.50 - 0.13 * t * t, 530)
            p2, _ = spot(FACE, e * (0.03 + 0.30 * (t + 0.05)), 0.50 - 0.13 * (t + 0.05) ** 2, 530)
            w.plate(p, n, p2 - p, (34, 18, 29), JADE)
        w.part = "eye"
        for q in range(9):                                           # shut
            t = (q - 4) / 4
            p, n = spot(FACE, e * (0.44 + 0.21 * t), -0.06 - 0.14 * (1 - t * t), 526)
            p2, _ = spot(FACE, e * (0.44 + 0.21 * (t + 0.05)), -0.06 - 0.14 * (1 - (t + 0.05) ** 2), 526)
            w.plate(p, n, p2 - p, (44, 18, 30), JADE)
        w.part = "ear"                                               # upside down, and one of them folded over
        o = W.unit(-UP + side * 0.62 * e)
        s = W.unit(np.cross(o, FACE))
        for q in range(8):
            wide = 190 * math.sin(math.pi * (0.20 + 0.78 * q / 8)) + 12
            if e < 0 or q < 4:
                c = o * (500 + 41 * q) + FACE * 60
                nn = FACE
            else:
                c = o * (500 + 41 * 4 + 14 - 34 * (q - 4)) + FACE * (60 + 58)
                nn = -FACE
            for z in (-1, 1):
                w.plate(c + s * wide * 0.5 * z, W.unit(nn + s * 0.35 * z), o, (wide * 0.94, 15, 37), RUBY if (e < 0 or q < 4) else JADE)
            if (e < 0 and 0 < q < 6) or (e > 0 and q in (1, 2)):
                w.plate(c + FACE * 26, FACE, o, (wide * 0.7, 10, 36), GOLD)
        w.part = "snout"


def bat(w, c, down, f, t, k, wrap=True):
    s = np.cross(down, f)
    w.plate(c - down * 58 * k, f, down, (9 * k, 9 * k, 30 * k), W.BLUE)
    if wrap:                                                         # like umbrellas
        for q in range(3):
            g = (q - 1) * 1.15
            o = f * math.cos(g) + s * math.sin(g)
            w.plate(c + o * 22 * k, W.unit(o - down * 0.12), down, (31 * k, 9 * k, 92 * k), t)
    else:
        w.plate(c, f, down, (34 * k, 24 * k, 70 * k), t)
        for e in (-1, 1):
            w.plate(c + s * 58 * e * k - down * 6 * k, W.unit(f + s * 0.3 * e), s, (62 * k, 7 * k, 74 * k), t)
    w.plate(c + down * 62 * k + f * 8 * k, f, down, (28 * k, 24 * k, 26 * k), GOLD if t != GOLD else RUBY)
    for e in (-1, 1):
        w.plate(c + down * 82 * k + s * 13 * e * k + f * 10 * k, f, W.unit(down + s * 0.4 * e), (10 * k, 6 * k, 24 * k), t)


def roost(w):
    n = 0
    for j, la in enumerate((0.14, 0.38, 0.62, 0.86, 1.10)):
        y = 1090 * math.sin(la)
        R = 1090 * math.cos(la)
        w.part = "ledge"
        m = max(6, int(math.tau * R / 150))
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m
            if on_(a, y, R) @ Z > 0.78 * 1090:
                continue
            w.plate(on_(a, y, R), W.unit(on_(a, y * 0.6, R)), on_(a + math.pi / 2, 0, 1), (54, 40, 140), W.BLUE)
        w.part = "bat"
        m = max(5, int(math.tau * (R - 50) / 104))
        for k in range(m):
            a = math.tau * (k + 0.25) / m
            c = on_(a, y - 138, R - 62)
            if c @ Z > 0.76 * 1060 or np.linalg.norm(c) < 640:
                continue
            n += 1
            bat(w, c, -UP, W.unit(-on_(a + 0.3 * math.sin(3.3 * n), 0, 1)), (RUBY, JADE, W.BLUE, JADE, W.BLUE)[n % 5], 1.0 + 0.12 * math.sin(2.1 * n), n % 13 != 0)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE if (3 * i + 5 * k) % 23 else RUBY, base=1150, tall=112, wide=150, hole=lambda d: d[1] < -0.80)


def mother(w):
    """No, no, no, no, that one is mine."""
    c = np.array([-560.0, -150.0, 560.0])
    f = W.unit(np.array([0.75, 0.05, -0.35]))
    n = W.unit(np.array([0.30, 0.20, 0.95]))
    s = W.unit(np.cross(n, UP * 0.9 + X * 0.2))
    u = np.cross(s, n)
    u = u if u[1] > 0 else -u
    w.part = "mother"
    ball(w, c, 52, u, RUBY, 27, 13, tall=1.45)
    ball(w, c + u * 104 + n * 14, 39, u, RUBY, 23, 11)
    for e in (-1, 1):
        w.plate(c + u * 160 + s * 28 * e + n * 14, n, W.unit(u + s * 0.35 * e), (32, 10, 66), GOLD)
        w.ring(c + u * 114 + s * 16 * e + n * 54, n, 7, 7, 7, 6, JADE)
        w.part = "wing"
        elbow = c + s * 116 * e + u * 92
        wrist = c + s * 210 * e + u * 150
        w.rod([c + s * 40 * e + u * 40, elbow, wrist], 15, 13, 52, GOLD, normal=n)
        tips = [wrist + s * e * x + u * y for x, y in ((150, 10), (138, -96), (72, -196), (-30, -236))]
        for t_ in tips:
            w.rod([wrist, (wrist + t_) / 2 + u * 10, t_], 10, 11, 56, GOLD, normal=n, taper=lambda t: 1.1 - 0.5 * t)
        for a, b in zip(tips, tips[1:]):
            for q in range(1, 4):
                p1, p2 = wrist + (a - wrist) * q / 3.6, wrist + (b - wrist) * q / 3.6
                L = np.linalg.norm(p2 - p1)
                w.plate((p1 + p2) / 2 - n * 12, n, p2 - p1, (54, 7, max(10, L - 22)), RUBY)
        w.part = "mother"
    m = c + u * 82 + n * 62
    w.part = "moth"
    for k, (q, z) in enumerate(((m, 1.0), (np.array([430.0, -330.0, 640.0]), 1.6), (np.array([620.0, -60.0, 520.0]), 1.4), (np.array([-300.0, -560.0, 620.0]), 1.5))):
        for e in (-1, 1):
            w.plate(q + s * 25 * e * z + u * 8 * z, W.unit(n + s * 0.4 * e), W.unit(s * e + u * 0.5), (34 * z, 7, 46 * z), JADE)
            w.plate(q + s * 18 * e * z - u * 19 * z, W.unit(n + s * 0.4 * e), W.unit(s * e - u * 0.7), (24 * z, 7, 32 * z), GOLD)
        w.plate(q + n * 8, n, u, (11 * z, 12 * z, 46 * z), W.BLUE)
    w.part = "stream"                                                # everybody coming back from supper
    for i in range(34):
        t = i / 33
        a = -0.4 - 5.2 * t
        p = on_(a, -620 + 640 * t, 790 - 120 * t)
        if p[2] > 560 and abs(p[0]) < 330 or np.linalg.norm(p) < 640:
            continue
        g = W.unit(on_(a - math.pi / 2, 0.14, 1))
        o = on_(a, 0, 1)
        flap = 0.55 * math.sin(1.9 * i)
        w.plate(p, UP, g, (22, 20, 58), RUBY if i % 3 else GOLD)
        for e in (-1, 1):
            w.plate(p + o * 48 * e + UP * 22 * flap, W.unit(UP - o * flap * e), o, (44, 7, 70), RUBY if i % 3 else GOLD)
            w.plate(p + o * 106 * e + UP * 40 * flap - g * 14, W.unit(UP - o * flap * e * 0.4), W.unit(o * e - g * 0.5), (30, 7, 56), RUBY if i % 3 else GOLD)


def build(w):
    heap(w)
    mother(w)
    roost(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "snout", "ear", "eye", "ledge", "bat", "stone", "mother", "wing", "moth", "stream")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Batroost", "membrane": "Goldmine", "cytoplasm": ("Feather", "streams"), "sky": "Cavemouth"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
