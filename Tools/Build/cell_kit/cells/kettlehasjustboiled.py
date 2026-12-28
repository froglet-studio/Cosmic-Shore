"""A fire station, one second after the bell."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "kettlehasjustboiled"
SEED = 5115
NAME = "The Kettle Has Just Boiled"
DESCRIPTION = "It always does it. They have been sitting here since breakfast, and they have polished the hose. They have polished the dog. Nobody has rung up about anything since a week last Tuesday, and that was a tortoise. So Brian put the kettle on, and he got eight mugs out, and he found the good biscuits, that somebody had hidden behind the bandages. And it boiled, and it clicked, and that was that. Now there are three of them on the pole at once. There is one with his trousers on and nothing else, and one with everything on except for his trousers. They stand the boots inside the trousers, all ready, in a row, so that you can jump in, and today somebody has jumped in the wrong ones, and they both have, and there is a leg in there that nobody is owning up to. The dog is in the front seat. He has got his hat on. He is always the first. The core is the bell. It has a very loud voice, and it feels awful about it. It has only ever wanted to say that dinner is ready. It is a cat. She is up a tree. She went up when she heard the engine."
ORIGIN = {
    "maker": "a week and a half of polishing",
    "today": "if the kettle clicks then get your boots on",
    "needs": "a tall round brick hall on two floors with a hole in the ceiling and a shining pole coming down through it with three firemen sliding, an old fire engine with big spoked wheels and a long ladder and a spotted dog at the wheel in a helmet, empty trousers standing up in boots in a row with braces hanging, coats and helmets on hooks all round the wall, hoses hung in long loops from a tower to dry, axes, buckets, a table with eight mugs and a steaming kettle, playing cards in the air, and in the middle an enormous brass bell with a worried face, with sound coming off it in rings",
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


def bell(w):
    """It has only ever wanted to say that dinner is ready."""
    w.part = "bell"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.30 * e, y - 0.12) < 0.14 for e in (-1, 1)) or (abs(x) < 0.30 and -0.54 < y < -0.18):
                return None
        if -0.62 < d[1] < -0.5 or 0.66 < d[1] < 0.74:
            return RUBY
        return GOLD
    coat(w, skin_, 1300, 490)
    w.part = "lip of the bell"
    for q in range(3):
        R = (500, 548, 600)[q]; n = 44
        for k in range(n):
            g = math.tau * k / n; d = on_(g, 0, 1); w.plate(d * R + UP * (-330 - 46 * q), W.unit(d + UP * 0.8), W.unit(-UP + d * 0.9), (math.tau * R / n * 0.92, 24, 62), GOLD if q < 2 else (RUBY if k % 2 else GOLD))
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.30 * e, 0.12, [(82, 24, W.BLUE), (54, 26, W.BLUE)], 512)
        p, m = spot(FACE, 0.30 * e, 0.10, 528); w.ring(p, m, 26, 30, 30, 9, JADE)
        w.rod([spot(FACE, 0.14 * e, 0.40, 524)[0], spot(FACE, 0.30 * e, 0.39, 526)[0], spot(FACE, 0.46 * e, 0.31, 522)[0]], 32, 28, 38, JADE, normal=FACE)
    w.part = "mouth"
    p, m = spot(FACE, 0, -0.35, 512); w.ring(p, m, 108, 28, 26, 20, RUBY); w.ring(p, m, 70, 26, 28, 14, JADE)
    w.part = "sound"
    for i, R in enumerate((640, 700)):
        for k in range(48):
            g = math.tau * k / 48
            if k % 4 == 3:
                continue
            d = X * math.cos(g) + UP * math.sin(g); p = d * R - FACE * 60 * 0 + FACE * (20 + 60 * i)
            w.plate(p, FACE, np.cross(FACE, d), (13, 11, math.tau * R / 48 * 0.8), JADE)


def hall(w):
    A0, A1 = math.pi / 2 + 0.62, math.pi / 2 + math.tau - 0.62
    w.part = "brick"
    for q in range(10):
        y = -600 + 128 * q
        R = min(1000, math.sqrt(1105 ** 2 - (abs(y) + 62) ** 2))
        n = 40
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5 * (q % 2) + 0.25) / n
            if (k * 7 + q * 3) % 23 == 0:
                continue
            w.plate(on_(a, y, R), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (118, 18, (A1 - A0) * R / n * 0.92), RUBY if (k * 3 + q * 5) % 9 == 0 else W.BLUE)
    w.part = "upstairs floor"
    for k in range(40):
        a = math.tau * (k + 0.5) / 40
        for q in range(2):
            r = (640, 800)[q]
            if math.sin(a) > 0.80:
                continue
            w.plate(on_(a, 470, r), UP, on_(a, 0, 1), (math.tau * r / 40 * 0.9, 22, 150), W.BLUE if (k + q) % 4 else JADE)
    w.part = "coat and helmet"
    for k in range(17):
        a = A0 + 0.1 + (A1 - A0 - 0.2) * (k + 0.5) / 17
        c = on_(a, 250, 920); o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        t = (JADE, RUBY)[k % 2]
        w.plate(c, o, UP, (92, 34, 150), t); w.plate(c - UP * 14 + o * 20, o, s, (15, 9, 88), GOLD); w.plate(c - UP * 54 + o * 20, o, s, (13, 9, 88), GOLD)
        for e in (-1, 1):
            w.plate(c + s * 62 * e - UP * 8, o, W.unit(UP - s * 0.16 * e), (27, 26, 130), t)
        ball(w, c + UP * 116 + o * 12, 36, UP, GOLD, 22, 13, skip=lambda d: d[1] < -0.1); w.plate(c + UP * 106 + o * 24, UP, o, (90, 9, 96), GOLD)
    w.part = "hose"
    for k in range(9):
        a = A0 + 0.25 + (A1 - A0 - 0.5) * (k + 0.5) / 9
        o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        P = []
        for t in np.linspace(0, 1, 40):
            u = t * 4
            P.append(on_(a, 820 - 0 - 210 * abs(math.sin(math.pi * u / 1.0 * 0.5)) , 600) + s * (-90 + 180 * t))
        P = [p for p in P if np.linalg.norm(p) < 1070]
        w.rod(P, 22, 14, 44, W.BLUE if k % 2 else GOLD, normal=o)


def crew(w):
    w.part = "pole"
    c0 = np.array([-470.0, 0.0, 560.0])
    w.rod([c0 - UP * 760, c0 + UP * 720], 30, 30, 74, GOLD, normal=Z)
    w.part = "hole in the ceiling"
    w.ring(c0 + UP * 480, UP, 124, 30, 28, 20, RUBY)
    w.part = "fireman"
    for i, y in enumerate((-360.0, 0.0, 330.0)):
        g = 2.1 * i; d = on_(g, 0, 1)
        person(w, c0 + UP * y + d * 54, UP, -d, (JADE, RUBY, JADE)[i], legs=W.BLUE, k=1.35, arms=((2.3, 0.15), (1.9, 0.15)))
        ball(w, c0 + UP * (y + 214) + d * 54, 36, UP, GOLD, 20, 12, skip=lambda q: q[1] < 0)
    w.part = "trousers in boots"
    for i in range(9):
        a = math.pi / 2 + (i - 4) * 0.155 + 0.10
        c = on_(a, -760, 640); f = on_(a, 0, 1); s = np.cross(UP, f)
        for e in (-1, 1):
            w.plate(c + s * 24 * e + f * 14, UP, f, (36, 32, 66), RUBY); w.rod([c + s * 24 * e + UP * 24, c + s * 21 * e + UP * 116], 38, 34, 46, (JADE, W.BLUE)[i % 2], normal=f, taper=lambda t: 1.2 - 0.2 * t); w.rod([c + s * 22 * e + UP * 122, c + s * 54 * e + UP * 96, c + s * 58 * e + UP * 40], 8, 7, 34, RUBY, normal=f)
        w.ring(c + UP * 124, UP, 36, 17, 9, 9, GOLD)
    w.part = "fire engine"
    c = np.array([600.0, -430.0, 470.0]); f = W.unit(np.array([-0.55, 0, 0.75])); s = np.cross(UP, f)
    for x in range(-3, 4):
        for y in range(2):
            w.plate(c + f * 72 * x + UP * 64 * y, s, f, (60, 150, 68), RUBY if y == 0 or abs(x) > 1 else W.BLUE)
    w.plate(c + f * 262 + UP * 10, f, UP, (124, 34, 120), GOLD)
    for x in (-150, 170):
        for e in (-1, 1):
            h = c + f * x - UP * 60 + s * 96 * e; w.ring(h, s, 72, 24, 18, 18, JADE)
            for q in range(4):
                g = math.pi * q / 4; d = f * math.cos(g) + UP * math.sin(g); w.rod([h - d * 60, h + d * 60], 11, 11, 60, GOLD, normal=s)
    for e in (-1, 1):
        w.rod([c - f * 330 + UP * 170 + s * 32 * e, c + f * 260 + UP * 210 + s * 32 * e], 15, 15, 72, GOLD, normal=UP); w.plate(c + f * 284 + UP * 44 + s * 52 * e, f, UP, (38, 26, 38), W.BLUE)
    for q in range(12):
        w.plate(c - f * (310 - 48 * q) + UP * (172 + 3.2 * q), UP, s, (11, 11, 56), GOLD)
    w.part = "dog in the front seat"                                 # he is always the first
    h = c + f * 130 + UP * 262
    ball(w, h, 50, UP, W.BLUE, 24, 15); w.rod([h + f * 48 - UP * 10, h + f * 96 - UP * 16], 36, 32, 26, W.BLUE, normal=UP); w.plate(h + f * 112 - UP * 10, f, UP, (22, 14, 20), JADE)
    for e in (-1, 1):
        w.rod([h + s * 48 * e + UP * 24, h + s * 66 * e - UP * 30], 32, 13, 34, JADE, normal=s); w.plate(h + f * 44 + s * 22 * e + UP * 12, f, UP, (13, 14, 16), JADE)
    w.ring(h + UP * 46, UP, 52, 12, 28, 14, GOLD); ball(w, h + UP * 56, 40, UP, GOLD, 20, 13, skip=lambda d: d[1] < 0)
    w.part = "table with mugs"
    c = np.array([0.0, -880.0, 400.0])
    w.plate(c, UP, X, (170, 22, 400), W.BLUE)
    for i in range(8):
        m = c + X * (-160 + 104 * (i % 4)) + Z * (-44 + 88 * (i // 4)) + UP * 34; w.ring(m, UP, 20, 40, 9, 7, (JADE, RUBY, GOLD)[i % 3])
    k_ = c + np.array([230.0, 60.0, 60.0])
    for q in range(3):
        w.ring(k_ + UP * 32 * q, UP, (52, 48, 34)[q], 31, 14, 12, JADE)
    w.rod([k_ + X * 56 + UP * 10, k_ + X * 100 + UP * 56], 18, 16, 30, JADE, normal=Z); w.rod([k_ - X * 40 + UP * 86, k_ + UP * 130, k_ + X * 40 + UP * 86], 13, 13, 34, GOLD, normal=Z)
    w.part = "playing card"
    for i in range(16):
        h = math.sin(12.9898 * i) * 43758.5453; h -= math.floor(h); v = math.sin(78.233 * i) * 43758.5453; v -= math.floor(v)
        p = np.array([-330 + 640 * h, -740 + 330 * v * (1 if abs(h - 0.5) > 0.3 else 0.3), 640.0 + 60 * v]); nn = W.unit(np.array([h - 0.5, v - 0.2, 0.6]))
        w.plate(p, nn, W.unit(np.cross(nn, X * v + UP)), (32, 5, 46), (W.BLUE, RUBY, W.BLUE, JADE)[i % 4])


def build(w):
    bell(w)
    crew(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bell", "lip of the bell", "eye", "mouth", "sound", "brick", "upstairs floor", "coat and helmet", "hose", "pole", "hole in the ceiling", "fireman", "trousers in boots", "fire engine", "dog in the front seat", "table with mugs", "playing card")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Firestation", "cytoplasm": ("Ringing", "streams"), "sky": "Notontheboilnow"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
