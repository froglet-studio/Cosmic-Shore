"""A room made of stones under a green hill, before the pyramids, on the shortest day of the year."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "elevenminutes"
SEED = 5088
NAME = "Only for Eleven Minutes"
DESCRIPTION = "It took them thirty years. They had no wheels. They dragged the stones up from the river, and the white ones from forty miles off, and they stood them in a ring and leaned them in until they met at the top, and there has not been a drip since. Then they put a hole over the door. It is about the size of a loaf. All year round it does nothing at all. But on one morning, in the very middle of the winter, the sun comes up over the hill at ten to nine, and it looks in. It comes along the passage. It is as thick as your arm, and it goes over the floor very slowly, like somebody who has dropped something. It gets as far as the core. It stays for eleven minutes. Then it is dark again for a year. The core does not say much about it. It has been awake since four, and it has combed its hair."
ORIGIN = {
    "maker": "people who sang while they were pulling, and a very old sum about the sun",
    "today": "if it is still dark then wait",
    "needs": "a high round room of flat stones stacked in rings that lean in to one stone at the top, tall standing slabs round the bottom carved all over with curls and zigzags and diamonds, three little side rooms with a wide stone bowl in each, a long low passage with a bar of gold light coming down it and across the floor, people kneeling in rows with lamps that are out, a dog, a baby, a wren that got in, and in the middle a huge round stone with two great spirals for eyes and a third one for a mouth",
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


def spiral(w, c, n, R, turns, t, width=24, s=1, g0=0.0):
    n = W.unit(n); u = W.unit(np.cross(UP, n)); v = np.cross(n, u)
    P = []
    m = int(turns * 15)
    for i in range(m + 1):
        q = i / m
        g = g0 + s * math.tau * turns * q
        r = R * (0.10 + 0.90 * q)
        P.append(c + (u * math.cos(g) + v * math.sin(g)) * r)
    w.rod(P, width, 24, 34, t, normal=n)


def the_stone(w):
    """To see who has grown."""
    w.part = "stone"
    def skin_(x, y, d):
        if d @ FACE > 0.1:
            if y > 0.66 or y < -0.80:
                return GOLD if int((x + 2) * 9) % 2 else W.BLUE       # diamonds
            return W.BLUE
        return RUBY if (int((d[1] + 1) * 8) + int((math.atan2(d[2], d[0]) + 4) * 5)) % 7 == 0 else W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "curl"
    def bent(cx, cy, R, turns, t, s, wd):
        m = int(turns * 17)
        P = []
        for i in range(m + 1):
            q = i / m
            g = s * math.tau * turns * q + (0 if s > 0 else math.pi)
            r = R * (0.07 + 0.93 * q)
            P.append(spot(FACE, cx + r * math.cos(g), cy + r * math.sin(g), 524)[0])
        w.rod(P, wd, 36, 32, t, normal=FACE)
    for e in (-1, 1):
        bent(0.40 * e, 0.20, 0.345, 3.1, GOLD, e, 32)
    bent(0.0, -0.47, 0.27, 2.5, RUBY, 1, 30)
    for e in (-1, 1):
        P = [spot(FACE, e * (0.42 + 0.09 * j), -0.42 + 0.07 * (-1) ** j - 0.0 * j, 520)[0] for j in range(5)]
        w.rod(P, 22, 30, 34, JADE, normal=FACE)


def chamber(w):
    w.part = "slab"                                                  # nobody has ever used any glue
    prof = []
    y, r = -150.0, 900.0
    for q in range(15):
        prof.append((y, r))
        y += 66
        r = 900 * math.sqrt(max(0.012, 1 - ((q + 1) / 15.2) ** 2.1))
    for q, (y, r) in enumerate(prof):
        n = max(6, int(math.tau * r / 150))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if math.sin(a) > 0.80 and y < 420:
                continue
            h = math.sin(12.9898 * k + 78.233 * q) * 43758.5453; h -= math.floor(h)
            c = on_(a, y + 6 * h, r + 26 * h)
            if np.linalg.norm(c) > 1115:
                c = c * 1115 / np.linalg.norm(c)
            w.plate(c, W.unit(UP - on_(a, 0.0, 0.14)), on_(a, 0, 1), (math.tau * r / n * (0.84 + 0.10 * h), 46, 132), GOLD if h > 0.96 else JADE if h < 0.05 else W.BLUE)
    w.part = "last stone"
    w.ring(UP * 880, UP, 60, 110, 34, 7, RUBY)
    w.part = "standing stone"
    A0, A1 = math.pi / 2 + 0.72, math.pi / 2 + math.tau - 0.72
    n = 19
    for k in range(n):
        a = A0 + (A1 - A0) * (k + 0.5) / n
        o, v = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        if k in (4, 9, 14):
            w.part = "bowl"                                          # a little side room
            c = on_(a, -520, 880)
            for q in range(3):
                w.ring(c + UP * 24 * q, UP, 70 + 26 * q, 46, 24, 12 + 3 * q, RUBY)
            for e in (-1, 1):
                w.plate(on_(a, -390, 960) + v * 104 * e, v, UP, (150, 26, 330), W.BLUE)
            w.plate(on_(a, -205, 930), UP, v, (150, 36, 260), GOLD)
            w.part = "standing stone"
            continue
        H = 400 + 40 * math.sin(3 * k)
        for q in range(4):
            for j in (-1, 1):
                w.plate(on_(a, -590 + H * (q + 0.5) / 4, 880) + v * 58 * j, W.unit(o + 0.10 * j * v), UP, (112, 34, H / 4 * 0.95), W.BLUE)
        w.part = "carving"
        c = on_(a, -470, 850)
        kind = k % 3
        if kind == 0:
            spiral(w, c, o, 84, 2.4, (GOLD, RUBY, JADE)[k % 5 % 3], 19)
            spiral(w, c + UP * 184, o, 74, 2.1, (GOLD, RUBY, JADE)[k % 5 % 3], 19, s=-1)
        elif kind == 1:
            for q in range(4):
                w.rod([c + UP * (-60 + 74 * q) + v * (-90 + 36 * j) + UP * 28 * (j % 2) + o * 6 for j in range(6)], 18, 22, 36, (JADE, GOLD)[q % 2], normal=o)
        else:
            for q in range(4):
                for j in range(3):
                    if (q + j) % 2 == 0:
                        w.plate(c + UP * (-60 + 74 * q) + v * (j - 1) * 66 + o * 5, o, W.unit(UP + v), (50, 20, 50), RUBY)
        w.part = "standing stone"


def morning(w):
    w.part = "light"                                                 # the colour of toast
    P0, P1 = np.array([330.0, -560.0, 980.0]), np.array([60.0, -560.0, 560.0])
    f = W.unit(P1 - P0); s = np.cross(UP, f)
    for q in range(8):
        for j in range(4):
            c = np.array([-420.0 + 0 * q, -596.0, 0]) * 0 + np.array([400.0 - 34 * q, -600.0, 930.0 - 96 * q]) + s * (j - 1.5) * 34
            if np.linalg.norm(c) > 1115 or np.linalg.norm(c) < 560:
                continue
            w.plate(c, UP, W.unit(np.array([-34.0, 0, -96.0])), (31, 11, 94), GOLD if j in (1, 2) else W.BLUE)
    for q in range(9):
        c = np.array([410.0 - 40 * q, -540.0 + 52 * q, 900.0 - 34 * q])
        if np.linalg.norm(c) < 1110:
            for j in (-1, 0, 1):
                w.plate(c + X * 26 * j, W.unit(np.array([0, 0.8, 0.5])), W.unit(np.array([-40.0, 52.0, -34.0])), (12, 9, 66), GOLD)
    w.part = "passage"
    for q in range(4):
        z = 640 + 100 * q
        for e in (-1, 1):
            c = np.array([420.0 + 40 * (q - 1) * 0.3 + 120 * e, -470.0, z])
            if np.linalg.norm(c) < 1110:
                w.plate(c, X * e, UP, (92, 30, 210), W.BLUE if q % 2 else JADE)
        c = np.array([420.0, -345.0, z])
        if np.linalg.norm(c) < 1100:
            w.plate(c, UP, X, (92, 34, 300), W.BLUE if q % 2 else RUBY)
    w.part = "somebody"
    for i in range(13):
        a = 2.55 + 0.415 * i
        if math.sin(a) > 0.62:
            continue
        c = on_(a, -590, 640 + 50 * (i % 2)); f = W.unit(Z * 0.9 - on_(a, 0, 0.6)); s = np.cross(UP, f)
        t = (RUBY, JADE, GOLD)[i % 3]
        k = 1.0 if i % 5 else 0.6
        w.rod([c - f * 40 * k + UP * 20, c + UP * 70 * k, c + f * 14 * k + UP * 140 * k], 92 * k, 66 * k, 38 * k, t, normal=s, taper=lambda q: 1.2 - 0.4 * q)
        ball(w, c + f * 26 * k + UP * 186 * k, 36 * k, UP, W.BLUE, 22 * k, 12 * k)
        w.ring(c + f * 20 * k + UP * 190 * k, f, 45 * k, 24 * k, 26 * k, 10, t)
        for e in (-1, 1):
            w.rod([c + UP * 116 * k + s * 44 * e * k, c + f * 70 * k + UP * 80 * k + s * 20 * e * k, c + f * 84 * k + UP * 116 * k + s * 8 * e * k], 25 * k, 22 * k, 34 * k, t, normal=UP)
    w.part = "wren"
    c = np.array([-560.0, 330.0, 520.0]); f = W.unit(np.array([0.8, 0.2, 0.3])); s = np.cross(UP, f)
    ball(w, c, 44, UP, GOLD, 24, 12); w.rod([c - f * 40, c - f * 70 + UP * 74], 32, 13, 34, RUBY, normal=f)
    w.rod([c + f * 40 + UP * 14, c + f * 84 + UP * 12], 14, 13, 28, W.BLUE, normal=UP)
    for e in (-1, 1):
        w.rod([c + s * 40 * e, c + s * 130 * e + UP * 60], 66, 13, 42, RUBY, normal=UP)


def build(w):
    the_stone(w)
    morning(w)
    chamber(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stone", "curl", "slab", "last stone", "bowl", "standing stone", "carving", "light", "passage", "somebody", "wren")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Hourglasses", "cytoplasm": ("Snowday", "rays"), "sky": "Clockface"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Harvestman", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
