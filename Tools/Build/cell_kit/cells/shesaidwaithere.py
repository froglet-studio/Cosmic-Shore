"""A dry hole under a very big rock, with three kittens in it who are not to go outside."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "shesaidwaithere"
SEED = 4657
NAME = "She Said Wait Here"
DESCRIPTION = "She has gone out to get something. She said, wait here. She said it to each one of them in turn. She has got tufts on her ears and feet like snow shoes, and when she goes away over the snow she does not make any noise at all, and that is the bit that they do not like. So one of them is looking at the door. One of them has caught her own tail and is not going to let go. One of them is only as big as a boot and has gone to have a look outside, just the front half. That does not count. It is snowing. There is a print by the door as big as a plate and he has sat down in it. He fits. The core is the one who is looking at the door. She can hear a mouse under two feet of snow and a leaf coming off a tree on the other side of the hill. She has not heard anything. She is listening again. And that, just there, was that a foot?"
ORIGIN = {
    "maker": "one big rock, one mother and a lot of snow",
    "today": "if she said wait here then wait here",
    "needs": "a low den with round boulders over it and pale roots hanging through, a bright hole for a door with snow falling outside it and pine trees, a line of round paw prints going away over a white bank, a grown lynx coming home between the trees with a hare, a kitten rolled up in a ring with its own tail in its mouth, half a kitten sticking out of the door, a bed of moss and feathers, a chewed antler, and in the middle a wide spotted face with great round eyes, a ruff, and long black tufts on its ears",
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


def listening(w):
    """And that, just there, was that a foot?"""
    w.part = "fur"
    def fur(x, y, d):
        f = d @ FACE
        if f > 0.2 and math.hypot(abs(x) - 0.38, y - 0.12) < 0.31:
            return None
        if f > 0.2 and math.hypot(x, (y + 0.30) * 1.1) < 0.26:
            return W.BLUE
        v = math.sin(15 * d[0] + 2 * d[1]) * math.sin(13 * d[1] + 1) * math.sin(14 * d[2] + 2 * d[0])
        if v > 0.42:
            return RUBY
        if f > 0.2 and 0.44 < y < 0.95 and abs(abs(x) - 0.16) < 0.055:
            return RUBY
        return GOLD if f > -0.4 else W.BLUE
    coat(w, fur, 1250, 492, (35, 13, 49), along=lambda d: UP + 1e-3 * X)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.38 * e, 0.12, ((132, 26, RUBY), (100, 36, JADE), (62, 32, JADE)), 512)
        round_eye(w, 0.38 * e, 0.12, ((30, 24, RUBY),), 526)
        p, n = spot(FACE, 0.38 * e + 0.10, 0.21, 546)
        w.plate(p, n, UP, (28, 14, 28), W.BLUE)
    w.part = "ear"
    side = np.cross(UP, FACE)
    for e in (-1, 1):
        o = W.unit(UP + side * 0.52 * e)
        b = o * 470 + FACE * 40
        s = W.unit(np.cross(o, FACE))
        for q in range(6):
            wide = 128 * (1 - q / 6.4)
            for z in (-1, 1):
                w.plate(b + o * (44 * q + 34) + s * wide * 0.52 * z, W.unit(FACE + s * 0.45 * z), o, (wide * 0.98, 20, 41), GOLD if q < 5 else RUBY)
            if q < 4:
                w.plate(b + o * (44 * q + 34) + FACE * 34, FACE, o, (wide * 0.8, 12, 40), W.BLUE)
        for z in (-1, 0, 1):                                         # tufts
            w.rod([b + o * 292 + s * 5 * z, b + o * 360 + s * 14 * z, b + o * 440 + s * 34 * z + side * 20 * e], 14, 12, 38, RUBY, normal=FACE, taper=lambda t: 1.2 - 0.9 * t)
    w.part = "nose"
    for q, (b, y) in enumerate(((78, -0.17), (52, -0.225), (24, -0.275))):
        p, n = spot(FACE, 0, y, 528)
        w.plate(p, n, side, (25, 26, b), RUBY)
    for e in (-1, 1):
        for q in range(6):
            t = q / 5
            p, n = spot(FACE, e * (0.03 + 0.20 * t), -0.36 - 0.07 * math.sin(math.pi * t * 0.8), 524)
            w.plate(p, n, side + UP * (-0.3 + 0.5 * t) * e, (13, 16, 22), RUBY)
        for q in range(3):                                           # whiskers
            p, n = spot(FACE, 0.30 * e, -0.27 - 0.07 * q, 524)
            w.rod([p, p + side * e * 130 + n * 66 + UP * (22 - 26 * q), p + side * e * 250 + n * 40 + UP * (26 - 52 * q)], 7, 7, 50, W.BLUE, normal=n)
        for q in range(7):                                           # a ruff
            g = -0.30 - 0.15 * q
            p, n = spot(FACE, e * (1.02 - 0.075 * q), g, 512)
            w.plate(p + n * 18, W.unit(n + UP * 0.2), W.unit(-UP + side * e * (0.8 - 0.1 * q) + n * 0.2), (46, 15, 118), JADE if q % 2 else W.BLUE)


DOOR = at(0.18, 0.42)


def den(w):
    w.part = "rock"
    r = np.random.default_rng(4)
    n = 0
    for i, d in enumerate(W.fibonacci(46)):
        if d @ Z > 0.74 or d @ DOOR > 0.90 or d[1] < -0.55:
            continue
        n += 1
        c = d * 1050
        a, b = W.tangent_pair(d)
        R = 158 + 22 * math.sin(2.7 * i)
        for ring_, m in ((0.0, 1), (0.36, 6), (0.70, 12), (0.98, 16)):
            for k in range(m):
                g = math.tau * (k + 0.5 * (m > 6)) / m
                o = a * math.cos(g) + b * math.sin(g)
                rr = R * ring_
                h = 74 * math.sqrt(max(0, 1 - (ring_ * 0.96) ** 2))
                nn = W.unit(-d * (0.35 + h / 74) + o * ring_ * 1.2)
                w.plate(c + o * rr - d * h, nn, np.cross(nn, o) if m > 1 else a, (R * 0.32, 20, max(60, math.tau * rr / m * 0.9)), W.BLUE if n % 4 else (JADE, RUBY)[(n // 4) % 2])
    w.part = "root"
    for i in range(12):
        a = math.tau * (i + 0.4) / 12
        if math.sin(a) > 0.82:
            continue
        R = 640 + 90 * math.sin(3 * i)
        y = math.sqrt(1000 ** 2 - R * R)
        pts = [on_(a, y, R)] + [on_(a + 0.05 * math.sin(1.9 * q + i), y - 74 * q, R + 22 * math.sin(1.3 * q + i)) for q in range(1, 6)]
        w.rod(pts, 25, 22, 50, JADE if i % 3 else GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.3 - 1.1 * t)


def outside(w):
    a, b = W.tangent_pair(DOOR)
    w.part = "door"
    for R, t in ((372, JADE), (418, W.BLUE)):
        m = int(math.tau * R / 86)
        for k in range(m):
            g = math.tau * k / m
            o = a * math.cos(g) + b * math.sin(g)
            c = DOOR * 960 + o * R
            w.plate(c * min(1, 1090 / np.linalg.norm(c)), W.unit(DOOR * -1 + o * 0.5), np.cross(DOOR, o), (36, 26, 78), t)
    s = W.unit(np.cross(UP, DOOR))
    w.part = "snow"
    for i in range(-3, 4):
        for j in range(3):
            c = DOOR * 1040 + s * 92 * i - UP * (150 + 62 * j) - DOOR * 40 * j
            w.plate(c, W.unit(UP - DOOR * 0.8), s, (66, 15, 86), W.BLUE)
    w.part = "pine"
    for i, x in enumerate((-250, -120, 210, 300)):
        c = DOOR * 1090 + s * x - UP * 90
        for q in range(5):
            w.plate(c + UP * (50 * q + 20), -DOOR, s, (46, 12, 132 - 24 * q), JADE)
    w.part = "mother"                                                # with a hare
    p, f, u, v = loose(DOOR * 985 + s * 40 - UP * 96, UP, W.unit(-s - DOOR * 0.3))
    limb(w, [p(-86, 92), p(0, 86), p(84, 100)], 34, GOLD, 30)
    ball(w, p(128, 128), 37, u, GOLD, 24, 11)
    for e in (-1, 1):
        w.plate(p(124, 182, 24 * e), f, u, (18, 10, 44), RUBY)
        for x in (-78, 74):
            limb(w, [p(x, 74, 20 * e), p(x + 12 * e, 6, 20 * e)], 16, GOLD, 26)
            w.plate(p(x + 12 * e + 8, -6, 20 * e), u, f, (32, 13, 44), W.BLUE)
    w.plate(p(-128, 104), v, f, (20, 20, 38), RUBY)
    w.rod([p(166, 118, -50), p(172, 108), p(166, 100, 60)], 23, 23, 38, W.BLUE, normal=u)
    for z in (0, 10):
        w.plate(p(176, 104 - z, 98), u, W.unit(v - u * 0.3), (9, 8, 52), W.BLUE)


def paw(w, c, n, f, k, t):
    s = np.cross(n, f)
    w.plate(c, n, f, (44 * k, 11, 36 * k), t)
    for q in range(4):
        g = (q - 1.5) * 0.52
        w.plate(c + (f * math.cos(g) + s * math.sin(g)) * 42 * k, n, f, (17 * k, 11, 24 * k), t)


def brothers(w):
    w.part = "print"
    for i in range(19):
        t = i / 18
        a = 0.75 - 4.9 * t
        d = at(-0.62 + 0.05 * (-1) ** i, a)
        if d @ Z > 0.78:
            continue
        paw(w, d * 1010, -d, W.unit(np.cross(d, UP)), 1.35, RUBY)
    w.part = "tail"                                                  # not going to let go
    c = np.array([-470.0, -520.0, 560.0])
    p, f, u, s = loose(c, W.unit(np.array([0.25, 0.75, 0.6])), X)
    m = 15
    for k in range(m):
        g = math.tau * k / m
        o = f * math.cos(g) + s * math.sin(g)
        R = 104
        thick = 54 if k < 10 else 26
        w.ring(c + o * R + u * 20, np.cross(u, o), thick * 0.72, 42, 19, 8, GOLD if k % 3 else RUBY)
    ball(w, c + f * 108 + u * 48, 58, u, GOLD, 29, 13)
    for e in (-1, 1):
        w.plate(c + f * 118 + u * 112 + s * 33 * e, s, u, (32, 12, 52), RUBY)
        w.ring(c + f * 128 + u * 74 + s * 26 * e + Z * 40, W.unit(u + Z), 13, 12, 13, 7, JADE)
    w.part = "half"                                                  # that does not count
    q = W.unit(np.cross(UP, DOOR))
    c = DOOR * 850 - UP * 330 - q * 230
    p, f, u, s = loose(c, UP, W.unit(DOOR * np.array([1, 0, 1])))
    ball(w, p(0, 62), 62, f, GOLD, 30, 13, tall=1.3)
    for e in (-1, 1):
        limb(w, [p(-46, 30, 34 * e), p(-56, -24, 36 * e)], 20, GOLD, 26)
        w.plate(p(-52, -42, 36 * e), u, f, (36, 14, 50), W.BLUE)
    w.rod([p(-78, 92), p(-112, 128), p(-116, 168)], 22, 22, 30, RUBY, normal=s)
    w.part = "antler"
    p, f, u, s = loose(np.array([360.0, -640.0, 560.0]), W.unit(np.array([0, 0.9, 0.5])), X)
    w.rod([p(-150, 0), p(-60, 10), p(40, 0, 20), p(130, 10, 70)], 24, 24, 48, W.BLUE, normal=u)
    for x, z in ((-60, 90), (20, 104), (90, 116)):
        w.rod([p(x, 6, 10), p(x + 24, 26, z)], 17, 17, 40, W.BLUE, normal=u)


def build(w):
    listening(w)
    brothers(w)
    outside(w)
    den(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fur", "eye", "ear", "nose", "rock", "root", "door", "snow", "pine", "mother", "print", "tail", "half", "antler")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Keys", "cytoplasm": ("Catflap", "streams"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
