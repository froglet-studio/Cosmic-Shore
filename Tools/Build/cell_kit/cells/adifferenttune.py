"""A cavern full of fans, in the middle of a mountain, on top of a very long road."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "adifferenttune"
SEED = 5078
NAME = "Number Four Is Humming a Different Tune"
DESCRIPTION = "Down below there is a road that goes under the mountain for ten miles, and the people in the cars would like to breathe. So there is a room above it that nobody tells them about. There are six fans in here in a ring, and each is as big as a church, and they pull the sky down through a hole two thousand feet long and push it along to a lady in a small red car. They hum. It is a B flat, and you do not hear it with your ears, you hear it with your teeth. Magnus has looked after them for thirty-one years. He does not look at the dials. He puts one end of a screwdriver on the fan and the other end in his ear, and he shuts his eyes, and he says, she has got a cold. He has never been wrong. This morning he went round, one, two, three, and then he stood at number four for a long time, and then he sat down. It is not a cold. It is a tune. It is quite a good one. The marmots think so too. They used to come in for the warm. The core is number four. She has wanted to do this for years."
ORIGIN = {
    "maker": "a road that was too long to hold your breath in, and a man with a screwdriver",
    "today": "if she changes key then put your ear to it",
    "needs": "a great round cavern blasted out of rough rock with ribs of iron holding it up, five round fans with curved blades standing against the wall each with its number on it in bars, thick pipes of air curling into them like snail shells and going up into the roof, a yellow crane on rails across the top with a hook, an iron walkway, a panel of dials that nobody looks at, a man with a screwdriver to his ear, a round hole in the wall with six marmots sitting in it, notes going up, and in the middle a wheel of blades that is singing with its eyes shut",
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


def number_four(w):
    """She has wanted to do this for years."""
    w.part = "shell"
    def skin_(x, y, d):
        if d @ FACE > 0.30:
            return None if math.hypot(x, y) < 0.86 else GOLD
        return JADE if (int((d[1] + 2) * 10)) % 5 == 0 else W.BLUE
    coat(w, skin_, 1100, 490)
    u = W.unit(np.cross(UP, FACE)); v = np.cross(FACE, u)
    w.part = "blade"
    N = 17
    for j in range(N):
        for q in range(6):
            t = q / 5
            g = math.tau * j / N + 0.95 * t ** 1.3
            R = 262 + 178 * t
            d = u * math.cos(g) + v * math.sin(g)
            s = np.cross(FACE, d)
            f = W.unit(d + s * (0.35 + 0.75 * t))
            p = d * R + FACE * math.sqrt(max(1, 520 ** 2 - R * R)) * 1.02
            w.plate(p, W.unit(np.cross(f, FACE) + FACE * 0.55), f, (74 - 20 * t, 15, 46), RUBY if j % 2 else W.BLUE)
    w.part = "rim"
    for R, z, t, wd in ((478, 262, GOLD, 50), (520, 214, W.BLUE, 44), (560, 150, GOLD, 50)):
        m = int(math.tau * R / 66)
        for k in range(m):
            g = math.tau * (k + 0.5) / m
            d = u * math.cos(g) + v * math.sin(g)
            w.plate(d * R + FACE * z, W.unit(d + FACE * 0.8), np.cross(FACE, d), (wd, 26, 58), t)
    for k in range(24):
        g = math.tau * k / 24
        d = u * math.cos(g) + v * math.sin(g)
        w.plate(d * 566 + FACE * 196, FACE, d, (24, 34, 24), JADE)
    w.part = "face"                                                  # with her eyes shut
    for q, R in enumerate((0, 60, 120, 180, 232)):
        m = max(1, int(math.tau * R / 54))
        for k in range(m):
            g = math.tau * (k + 0.5 * (q % 2)) / m
            d = u * math.cos(g) + v * math.sin(g)
            x, y = R * math.cos(g), R * math.sin(g)
            if math.hypot(x / 62, (y + 92) / 72) < 1:
                continue
            w.plate(d * R + FACE * (560 - 0.0011 * R * R), W.unit(FACE + d * R / 700), W.unit(np.cross(FACE, d) if R else u), (54, 22, 50), GOLD if q == 4 else W.BLUE)
    for e in (-1, 1):
        w.rod([FACE * 588 + u * (100 * e + 58 * math.cos(g)) + v * (52 + 34 * math.sin(g)) for g in np.linspace(0.1, math.pi - 0.1, 7)], 34, 24, 30, JADE, normal=FACE)
        for g in (0.5, 1.57, 2.64):
            w.rod([FACE * 592 + u * (100 * e + 66 * math.cos(g)) + v * (52 + 42 * math.sin(g)), FACE * 600 + u * (100 * e + 92 * math.cos(g)) + v * (52 + 70 * math.sin(g))], 13, 12, 26, JADE, normal=FACE)
        w.ring(FACE * 578 + u * 172 * e - v * 34, FACE, 18, 26, 14, 7, RUBY)
    for k in range(15):
        g = math.tau * k / 15
        w.plate(FACE * 578 + u * 62 * math.cos(g) + v * (-92 + 72 * math.sin(g)), FACE, W.unit(-u * 62 * math.sin(g) + v * 72 * math.cos(g)), (32, 30, 26), RUBY)


def machine(w, a, y, i):
    """One of the ones that is only humming."""
    c = on_(a, y, 800)
    o = -on_(a, 0, 1); u = on_(a + math.pi / 2, 0, 1); v = UP
    t = (JADE, RUBY, GOLD)[i % 3]
    w.part = "machine"
    for j in range(13):
        for q in range(3):
            g = math.tau * j / 13 + 0.30 * q
            d = u * math.cos(g) + v * math.sin(g)
            f = W.unit(d + np.cross(o, d) * 0.7)
            w.plate(c + d * (62 + 38 * q) + o * 18, W.unit(np.cross(f, o) + o * 0.7), f, (42, 11, 37), t)
    w.ring(c + o * 24, o, 172, 44, 34, 22, GOLD if t != GOLD else JADE)
    w.ring(c + o * 40, o, 26, 40, 34, 7, W.BLUE)
    w.part = "pipe"                                                  # curling in like a snail shell
    P = []
    for s in np.linspace(0, 1, 16):
        g = -0.5 + 4.9 * s
        R = 212 + 66 * s
        P.append(c + (u * math.cos(g) + v * math.sin(g)) * R - o * 24)
    e = P[-1]
    P += [e + UP * 90 + u * 34, on_(a + 0.20, min(y + 640, 760), 800)]
    P = [p * min(1, 1040 / np.linalg.norm(p)) for p in P]
    w.rod(P, 84, 72, 52, W.BLUE, normal=o, taper=lambda s: 0.45 + 0.75 * min(1, s * 1.5))
    w.part = "number"
    m = (1, 2, 3, 5, 6)[i]
    for q in range(m):
        w.plate(c + UP * 262 + u * (q - (m - 1) / 2) * 27 + o * 40, o, UP, (15, 14, 50), GOLD)


def hall(w):
    A = [2.62, 3.62, 4.71, 5.80, 6.80]
    for i, a in enumerate(A):
        machine(w, a, -200, i)
    A0, A1 = math.pi / 2 + 0.66, math.pi / 2 + math.tau - 0.66
    w.part = "rock"
    n, rows = 62, 11
    for q in range(rows):
        y = -600 + 1200 * (q + 0.5) / rows
        for k in range(n):
            a = A0 + (A1 - A0) * (k + 0.5) / n
            if abs(k - 9) <= 1 and q in (3, 4):
                continue                                             # the round one
            h = math.sin(12.9 * k + 78.2 * q) * 43758.5
            h -= math.floor(h)
            R = min(1000 + 20 * math.sin(0.7 * k + q) + 34 * h if k % 6 else 966, math.sqrt(1112 ** 2 - y * y))
            if k % 6 and h > 0.93:
                continue
            w.plate(on_(a, y, R), W.unit(on_(a, 0, 1) + (0.75 * (h - 0.5) * on_(a + math.pi / 2, 0, 1) + UP * 0.5 * math.sin(9 * h) if k % 6 else 0)), UP, ((A1 - A0) * R / n * 0.88, 20, 1200 / rows * 0.88), JADE if k % 6 == 0 else RUBY if (k * 7 + q * 5) % 31 == 0 else W.BLUE)
    w.part = "marmot"                                                # they used to come in for the warm
    a = A0 + (A1 - A0) * 9.5 / n
    o, u = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
    y0 = -600 + 1200 * 4 / rows
    w.ring(on_(a, y0, 984), o, 132, 30, 26, 20, GOLD)
    for i in range(6):
        c = on_(a, y0 - 76 + 78 * (i // 3), 985 + 24 * (i // 3)) + u * ((i % 3) - 1) * 66
        t = RUBY if i % 2 else JADE
        w.rod([c - UP * 30, c + UP * 24], 46, 38, 28, t, normal=o)
        w.plate(c + UP * 42 + o * 8, o, UP, (36, 30, 28), t)
        w.plate(c + UP * 38 + o * 28, o, UP, (17, 12, 13), W.BLUE)
        for e in (-1, 1):
            w.plate(c + UP * 62 + u * 13 * e, o, UP, (11, 11, 11), GOLD)
    w.part = "crane"
    for e in (-1, 1):
        w.rod([np.array([-830.0, 610.0, 70.0 * e - 60]), np.array([830.0, 610.0, 70.0 * e - 60])], 62, 32, 88, GOLD, normal=UP)
    for k in range(13):
        x = -780 + 130 * k
        w.rod([np.array([x, 610.0, -112.0 if k % 2 else -8.0]), np.array([x + 130, 610.0, -8.0 if k % 2 else -112.0])], 16, 14, 44, GOLD, normal=UP)
    c = np.array([-420.0, 610.0, -60.0])
    w.rod([c, c - UP * 260], 13, 13, 50, W.BLUE, normal=X)
    w.rod([c - UP * 262, c - UP * 330, c - UP * 372 + X * 46, c - UP * 330 + X * 88, c - UP * 296 + X * 80], 32, 28, 34, RUBY, normal=Z)
    w.part = "walkway"
    m = 64
    for k in range(m):
        a = A0 + (A1 - A0) * (k + 0.5) / m
        w.plate(on_(a, -486, 700), UP, on_(a + math.pi / 2, 0, 1), (112, 12, 58), JADE if k % 4 else W.BLUE)
        w.plate(on_(a, -392, 648), on_(a, 0, 1), on_(a + math.pi / 2, 0, 1), (13, 12, 58), GOLD)
        if k % 3 == 0:
            w.rod([on_(a, -474, 648), on_(a, -400, 648)], 12, 12, 34, GOLD, normal=on_(a, 0, 1))
    w.part = "magnus"                                                # it is not a cold
    c = np.array([-500.0, -478.0, 500.0])
    f = W.unit(np.array([0.7, 0.0, -0.6]))
    person(w, c, UP, f, RUBY, legs=JADE, k=2.3, arms=((1.5, 1.2), (0.3, -0.4)))
    s = np.cross(UP, f)
    h = c + UP * 228
    w.rod([h + f * 40, h + f * 130], 15, 15, 40, W.BLUE, normal=UP)
    w.rod([h + f * 134, h + f * 200], 32, 32, 34, GOLD, normal=UP)
    w.part = "dial"                                                  # that nobody looks at
    c = np.array([540.0, -350.0, 540.0]); o = W.unit(np.array([-0.35, 0.15, 0.8])); u = W.unit(np.cross(UP, o)); v = np.cross(o, u)
    for i in range(3):
        for j in range(3):
            p = c + u * (i - 1) * 88 + v * (j - 1) * 88
            w.plate(p - o * 14, o, v, (82, 12, 82), W.BLUE)
            w.ring(p + o * 4, o, 29, 13, 14, 10, (GOLD, JADE, RUBY)[(i + j) % 3])
            w.rod([p + o * 6, p + o * 6 + (u * math.cos(i + 2 * j) + v * math.sin(i + 2 * j)) * 25], 8, 9, 20, GOLD, normal=o)
    for e in (-1, 1):
        w.rod([c - v * 138 + u * 100 * e, c - v * 138 + u * 100 * e - UP * 130], 24, 24, 46, JADE, normal=o)
    w.part = "note"
    for i in range(11):
        g = 2.25 + 0.42 * i
        c = UP * (330 + 26 * i) + on_(g, 0, 520 - 14 * i)
        if np.linalg.norm(c) < 560:
            continue
        o = W.unit(c); u = W.unit(np.cross(UP, o))
        t = (GOLD, RUBY, JADE)[i % 3]
        w.plate(c, o, W.unit(u + UP * 0.4), (32, 18, 46), t)
        w.rod([c + u * 20 + UP * 12, c + u * 20 + UP * 108], 10, 10, 36, t, normal=o)
        w.rod([c + u * 26 + UP * 106, c + u * 58 + UP * 74], 15, 10, 30, t, normal=o)


def build(w):
    number_four(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shell", "blade", "rim", "face", "machine", "pipe", "number", "rock", "marmot", "crane", "walkway", "magnus", "dial", "note")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Peacock", "membrane": "Cliffmonastery", "cytoplasm": ("Tracks", "streams"), "sky": "Poplars"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
