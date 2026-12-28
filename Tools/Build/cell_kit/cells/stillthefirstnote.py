"""A temple in a cave, half way up the highest mountains in the world, at five in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "stillthefirstnote"
SEED = 5082
NAME = "They Are Still on the First Note"
DESCRIPTION = "It is so low that you do not hear it start. You think that somebody has moved a cupboard. It is forty men in red blankets, sitting in rows with their eyes shut, and they are all singing one note, and it is the lowest one there is. They began on Thursday. Underneath it there are two horns, and each is as long as a bus, and the end of it has to rest on a small boy's shoulder. That is his job. He can feel it in his teeth, and in his socks. When you have been in here for an hour the butter lamps start to look as though they are nodding. The wheels go round. The masks on the wall have stopped being angry and they look as if they are trying to remember a name. Everybody in here is thinking about nothing, very hard, except one novice, who is thinking about dumplings. Then it got lower. They all opened one eye. It was not any of them. It was coming from the door. The core is the yak. He only came in to get out of the wind. He has been waiting all his life for somebody to sing one that he knew."
ORIGIN = {
    "maker": "people who had found the best note and did not see why they should go on to another",
    "today": "if you know this one then join in",
    "needs": "a painted hall in the rock with red pillars and long silk banners hanging down in rows, forty monks sitting on steps in lines, two enormous long brass horns running right across the room with their ends on the shoulders of small boys, a great gong, rows of brass prayer wheels all round the wall, hundreds of little lamps, masks with teeth and three eyes, a tower of butter sculpture, tea in a tall pot, one boy looking the wrong way, snow blowing in, and in the middle the huge woolly head of a yak with his mouth in a round O",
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


def yak(w):
    """He knew this one."""
    w.part = "yak"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.42 * e, y - 0.10) < 0.14 for e in (-1, 1)):
                return None
            if (x / 0.20) ** 2 + ((y + 0.46) / 0.19) ** 2 < 1:
                return None
            if (x / 0.44) ** 2 + ((y + 0.42) / 0.40) ** 2 < 1:
                return W.BLUE
        return RUBY if math.sin(11 * d[0] + 4 * d[2]) > 0.55 else JADE if d[1] < -0.8 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "wool"                                                  # down over his eyes, and all round
    for i in range(17):
        x = -0.72 + 0.09 * i
        P = [spot(FACE, x, 0.76 - 0.4 * abs(x), 520)[0], spot(FACE, x * 1.03, 0.52 - 0.3 * abs(x), 556)[0], spot(FACE, x * 1.05, 0.26 - 0.22 * abs(x) + 0.07 * math.sin(4 * i), 574)[0]]
        w.rod(P, 50, 26, 50, RUBY if i % 3 else GOLD, normal=FACE, taper=lambda t: 1.15 - 0.6 * t)
    for i in range(38):
        g = math.pi * (0.94 + 1.12 * i / 37)
        d = W.unit(X * math.cos(g) + UP * math.sin(g) * 0.9 + Z * (0.25 if i % 2 else -0.2))
        L = 170 + 60 * math.sin(2.3 * i)
        w.rod([d * 508, d * 540 - UP * 70, d * 540 - UP * L + X * 14 * math.sin(i)], 46, 24, 50, RUBY if i % 3 else W.BLUE, normal=W.unit(d * np.array([1, 0, 1]) + Z * 0.01), taper=lambda t: 1.15 - 0.65 * t)
    w.part = "yak horn"
    for e in (-1, 1):
        P = [X * 330 * e + UP * 420, X * 540 * e + UP * 470, X * 700 * e + UP * 560 + Z * 40, X * 730 * e + UP * 740 + Z * 40, X * 640 * e + UP * 860]
        w.rod(P, 76, 68, 56, GOLD, normal=Z, taper=lambda t: 1.15 - 0.85 * t)
        w.rod([X * 460 * e + UP * 260, X * 590 * e + UP * 220 + Z * 20, X * 690 * e + UP * 130], 104, 26, 50, RUBY, normal=Z, taper=lambda t: 0.7 + 0.7 * math.sin(math.pi * 0.9 * t) - 0.3 * t)
    w.part = "eye"                                                   # shut, for the low ones
    for e in (-1, 1):
        w.rod([spot(FACE, 0.42 * e + 0.15 * math.cos(g), 0.07 + 0.09 * math.sin(g), 520)[0] for g in np.linspace(0.1, math.pi - 0.1, 7)], 30, 26, 30, JADE, normal=FACE)
    w.part = "O"
    for q, (R, t) in enumerate(((0.205, GOLD), (0.275, RUBY))):
        n = 20 + 5 * q
        for k in range(n):
            g = math.tau * k / n
            p, m = spot(FACE, R * math.cos(g), -0.46 + 0.95 * R * math.sin(g), 522 - 6 * q)
            w.plate(p, m, X * -math.sin(g) + UP * math.cos(g), (36, 32, 40), t)
    for e in (-1, 1):
        p, m = spot(FACE, 0.13 * e, -0.10, 522)
        w.ring(p, m, 30, 24, 20, 8, JADE)


def monk(w, c, f, k, look=0):
    s = np.cross(UP, f)
    for q, (R, t) in enumerate(((84, RUBY), (70, RUBY), (54, GOLD), (40, RUBY))):
        w.ring(c + UP * (14 + 34 * q) * k, UP, R * k, 48 * k, 16 * k, 11 - q, t)
    h = c + UP * 168 * k
    ball(w, h, 34 * k, UP, W.BLUE, 21 * k, 12 * k)
    if look:
        for e in (-1, 1):
            w.ring(h + f * 38 * k + s * 14 * e * k, f, 9 * k, 9 * k, 8, 5, JADE)


def temple(w):
    w.part = "monk"
    A0, A1 = math.pi / 2 + 0.80, math.pi / 2 + math.tau - 0.80
    for q in range(3):
        n = 13 + q
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            y, r = -600 + 112 * q, 650 + 125 * q
            f = -on_(a, 0, 1) if (q, k) != (0, 2) else W.unit(Z)
            monk(w, on_(a, y, r), f, 0.80, look=(q, k) == (0, 2))
    w.part = "step"
    for q in range(4):
        y, r = -616 + 112 * q, 650 + 125 * q
        n = int(math.tau * r / 116)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            if math.sin(a) > 0.88 or math.hypot(y, r + 60) > 1130:
                continue
            w.plate(on_(a, y, r), UP, on_(a, 0, 1), (102, 14, 112), W.BLUE if (k + q) % 7 else JADE)
    w.part = "long horn"
    for e in (-1, 1):
        a, b = np.array([e * 840.0, -90.0, -330.0]), np.array([e * 560.0, -420.0, 760.0])
        f = W.unit(b - a)
        for q in range(15):
            t = (q + 0.5) / 15
            R = 15 + 26 * t + 58 * max(0, t - 0.82) / 0.18
            w.ring(a + (b - a) * t, f, R, np.linalg.norm(b - a) / 15 * 0.90, 13, 6 + int(R / 9), GOLD if q % 4 else RUBY)
        w.part = "small boy"                                         # that is his job
        person(w, b - f * 130 - UP * 158 + X * 34 * e, UP, W.unit(np.array([-e * 0.8, 0, 0.4])), RUBY, legs=GOLD, k=1.15, arms=((1.5, 1.2), (1.4, 1.0)))
        w.part = "long horn"
    w.part = "pillar"
    for i in range(8):
        a = A0 + (A1 - A0) * i / 7
        for q in range(9):
            y = -300 + 100 * q
            if math.hypot(y, 905) > 1110:
                continue
            w.ring(on_(a, y, 900), UP, 44, 92, 16, 7, GOLD if q in (0, 8) else RUBY)
        for e in (-1, 1):
            for q in range(3):
                w.plate(on_(a, 470 + 34 * q, 900 - 20 * q) + on_(a + math.pi / 2, 0, 1) * e * (40 + 44 * q), UP, on_(a + math.pi / 2, 0, 1), (54, 28, 82), (JADE, GOLD, JADE)[q])
    w.part = "banner"
    for i in range(14):
        a = A0 + (A1 - A0) * (i + 0.5) / 14
        o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for q in range(7):
            for j in (-1, 0, 1):
                y = 640 - 76 * q
                R = min(800, math.sqrt(1080 ** 2 - y * y))
                w.plate(on_(a, y, R) + v * 40 * j + o * 12 * math.sin(1.1 * q + i), W.unit(o + 0.3 * UP * math.cos(1.1 * q + i)), UP, (35, 9, 68), (RUBY, JADE, GOLD)[i % 3] if j == 0 else W.BLUE if q % 3 else (GOLD, RUBY, JADE)[i % 3])
        w.plate(on_(a, 690, 790), UP, v, (14, 14, 140), GOLD)
    w.part = "prayer wheel"
    n = 26
    for k in range(n):
        a = A0 + (A1 - A0) * (k + 0.5) / n
        for q in range(3):
            w.ring(on_(a, -110 + 36 * q, 985), UP, 42, 33, 13, 9, GOLD if q != 1 else (JADE, RUBY)[k % 2])
        w.rod([on_(a, -150, 985), on_(a, 20, 985)], 12, 12, 56, W.BLUE, normal=X)
    w.part = "rock"
    n, rows = 48, 10
    for q in range(rows):
        y = -260 + 960 * (q + 0.5) / rows
        if -170 < y < 40:
            continue
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5 * (q % 2)) / n
            h = math.sin(12.9898 * k + 78.233 * q) * 43758.5453; h -= math.floor(h)
            R = min(1040 + 40 * h, math.sqrt(1112 ** 2 - y * y))
            w.plate(on_(a, y, R), W.unit(on_(a, 0, 1) + 0.5 * (h - 0.5) * on_(a + math.pi / 2, 0, 1)), UP, ((A1 - A0) * R / n * 0.86, 22, 84), W.BLUE)
    w.part = "butter lamp"
    for i in range(34):
        a = A0 + (A1 - A0) * (i + 0.5) / 34
        c = on_(a, -596, 555)
        w.ring(c, UP, 21, 21, 24, 7, GOLD)
        w.rod([c + UP * 16, c + UP * 58], 17, 15, 20, RUBY if i % 2 else W.BLUE, normal=X, taper=lambda t: 1.2 - 0.9 * t)
    w.part = "gong"
    c = np.array([-690.0, 130.0, 470.0]) * 1.02
    o = W.unit(np.array([0.6, 0.0, 0.55])); u = W.unit(np.cross(UP, o))
    for q, R in enumerate((30, 78, 126, 172)):
        w.ring(c + o * (24 - 7 * q), o, R, 44, 18, max(5, int(math.tau * R / 50)), (RUBY, GOLD, W.BLUE, GOLD)[q])
    for e in (-1, 1):
        w.rod([c + u * 214 * e - UP * 280, c + u * 214 * e + UP * 240], 26, 26, 62, JADE, normal=o)
    w.rod([c - u * 250 + UP * 250, c + u * 250 + UP * 250], 34, 30, 62, JADE, normal=o)


def build(w):
    yak(w)
    temple(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "yak", "wool", "yak horn", "eye", "O", "monk", "step", "long horn", "small boy", "pillar", "banner", "prayer wheel", "rock", "butter lamp", "gong")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Fiveroofs", "membrane": "Starbear", "cytoplasm": ("Billygoat", "streams"), "sky": "Colossi"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
