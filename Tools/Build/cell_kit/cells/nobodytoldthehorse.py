"""A boating lake and a big wheel, four hundred feet down, in a salt mine."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, seen, stare, turned, line

KEY = "nobodytoldthehorse"
SEED = 4073
NAME = "Nobody Told the Horse"
DESCRIPTION = "They dug it for two thousand years, and then they stopped, because you can get it in a shop. So there was a hole. It was a very big hole, shaped like a bell, with stripes. Somebody said, what about a big wheel. Now there is a big wheel. There is a lake with rowing boats, and a mini golf, and a man who hires out blankets, because it is always eleven degrees. Children go round and lick the walls. You are not supposed to, but it is a very old wall and it has been licked before. The core is the horse. He went down when he was four, and he turned the winch, and he went round and round and the salt went up. They forgot to say that it had finished. He has seen the wheel going round. He would like to know who is doing it, and whether they get an apple."
ORIGIN = {
    "maker": "two thousand years of salt, and a hole that had to be used for something",
    "today": "if you leave a big enough hole then somebody will bring a wheel",
    "needs": "the inside of a vast striped salt mine shaped like a bell, bands of salt waving all the way round the walls, a big wheel with people in the cabins, a lake with rowing boats and an island and a round bridge, tall lamps hanging down in clusters like icicles, a lift tower with a zigzag stair round it, a mini golf, crystals of salt growing in the corners, and a horse in the middle",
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


LAKE = -500.0


def stripes(w):
    """With stripes."""
    w.part = "stripe"
    rows = 23
    for i in range(rows):
        la0 = -0.40 + 1.72 * (i + 0.5) / rows
        n = int(math.tau * 1130 * math.cos(la0) / 104)
        tm = (W.BLUE, W.BLUE, JADE, W.BLUE, W.BLUE, GOLD, W.BLUE, W.BLUE, RUBY)[i % 9]
        for k in range(n):
            a = math.tau * (k + 0.5 * (i % 2)) / n
            b = lambda a: la0 + 0.075 * math.sin(3 * a + 0.22 * i) + 0.035 * math.sin(7 * a - 0.5 * i)
            d, e = at(b(a), a), at(b(a + 0.05), a + 0.05)
            if d @ Z < 0.80:
                w.plate(d * 1134, d, W.unit(e - d), (72, 18, 98), tm)


def wheel(w):
    """What about a big wheel."""
    c = np.array([-735.0, 70.0, 60.0])
    n = W.unit(np.array([0.75, 0.0, 0.62]))
    s = np.cross(UP, n)
    R = 268
    w.part = "rim"
    for e in (-1, 1):
        w.ring(c + n * 34 * e, n, R, 24, 22, 34, GOLD)
        w.ring(c + n * 34 * e, n, R * 0.56, 18, 18, 22, GOLD)
    w.part = "spoke"
    for k in range(12):
        g = math.tau * k / 12
        d = s * math.cos(g) + UP * math.sin(g)
        for e in (-1, 1):
            w.rod([c + n * 34 * e + d * 30, c + n * 34 * e + d * (R - 16)], 13, 13, 74, W.BLUE, normal=n)
    w.part = "cabin"
    for k in range(12):
        g = math.tau * k / 12
        q = c + (s * math.cos(g) + UP * math.sin(g)) * R
        if np.linalg.norm(q) > 1080 or np.linalg.norm(q) < 520:
            continue
        t = (RUBY, JADE)[k % 2]
        w.plate(q - UP * 58, UP, s, (72, 14, 66), t)
        for e in (-1, 1):
            w.plate(q - UP * 34 + n * 36 * e, n, s, (40, 10, 66), t)
        w.plate(q + UP * 14, UP, s, (78, 12, 74), GOLD if k % 3 == 0 else t)
    w.part = "leg"
    for e in (-1, 1):
        for f in (-1, 1):
            w.rod([c + n * 58 * e, np.array([c[0], LAKE + 10, c[2]]) + n * 92 * e + s * 150 * f], 26, 26, 72, GOLD, normal=n)


def lamps(w):
    """Hanging down in clusters like icicles."""
    r = np.random.default_rng(3)
    for i in range(34):
        a = 2.4 * i
        m = 250 + 640 * math.sqrt(i / 34)
        o = np.array([m * math.cos(a), 0, m * math.sin(a)])
        top = math.sqrt(1100 ** 2 - m * m)
        low = max(top - r.uniform(240, 520), 90 if m > 560 else 560)
        if W.unit(o + UP * low) @ Z > 0.72 or top - low < 90:
            continue
        w.part = "cable"
        w.rod([o + UP * top, o + UP * (low + 124)], 7, 7, 66, W.BLUE, normal=X)
        w.part = "lamp"
        w.rod([o + UP * (low + 118), o + UP * low], 24, 24, 58, GOLD if i % 3 else JADE, normal=W.unit(o))


def lift(w):
    """A lift tower with a zigzag stair round it."""
    c = np.array([760.0, 0.0, -20.0])
    w.part = "tower"
    for x in (-1, 1):
        for z in (-1, 1):
            w.rod([c + np.array([62.0 * x, LAKE, 62.0 * z]), c + np.array([62.0 * x, 640, 62.0 * z])], 20, 20, 84, GOLD, normal=Z)
    w.part = "stair"
    C = [np.array([94.0, 0, 94.0]), np.array([-94.0, 0, 94.0]), np.array([-94.0, 0, -94.0]), np.array([94.0, 0, -94.0])]
    y = LAKE + 10
    for k in range(18):
        p, q = c + C[k % 4] + UP * y, c + C[(k + 1) % 4] + UP * (y + 60)
        for i in range(5):
            m = p + (q - p) * (i + 0.5) / 5
            if np.linalg.norm(m) < 1110:
                w.plate(m, UP, q - p, (44, 9, 34), JADE)
        y += 60
        if k % 3 == 1:
            person(w, q + UP * 8, UP, W.unit((q - p) * np.array([1, 0, 1])), (RUBY, GOLD)[k % 2], k=1.1)
            w.part = "stair"
    w.part = "cage"
    for y in (-180.0, 260.0):
        for q in (-1, 1):
            w.plate(c + UP * (y + 46 * q), UP, X, (96, 14, 96), RUBY)
            w.plate(c + UP * y + X * 46 * q, X, UP, (90, 10, 80), RUBY)


def lake(w):
    w.part = "water"
    for ix in range(-13, 14):
        for iz in range(-13, 14):
            q = np.array([ix * 80.0 + (iz % 2) * 40, LAKE - 18, iz * 80.0])
            r_ = math.hypot(q[0], q[2])
            if r_ < 1010:
                ripple = math.sin(r_ / 52)
                w.plate(q + UP * 7 * ripple, W.unit(UP + X * 0.05 * ripple), X, (72, 14, 72), JADE if (ix * ix + iz * iz) % 9 == 4 else W.BLUE)
    for i, (x, z, t, turn) in enumerate(((-250, 690, RUBY, 0.5), (300, 760, GOLD, -0.7), (540, 520, RUBY, 1.8), (-560, 560, JADE, 2.6), (160, -760, GOLD, 0.2), (-420, -700, RUBY, 1.2))):
        c = np.array([float(x), LAKE + 14, float(z)])
        f = np.array([math.cos(turn), 0, math.sin(turn)])
        s = np.cross(UP, f)
        w.part = "boat"
        for e in (-1, 1):
            w.rod([c + f * 104, c + f * 46 + s * 38 * e, c - f * 46 + s * 38 * e, c - f * 88 + s * 20 * e], 14, 44, 46, t, normal=s)
        w.plate(c - UP * 14, UP, f, (56, 10, 128), t)
        w.part = "oar"
        for e in (-1, 1):
            w.rod([c + s * 34 * e + UP * 30, c + s * 122 * e + UP * 4 - f * 26], 10, 10, 44, GOLD if t != GOLD else JADE, normal=UP)
        person(w, c - f * 16, UP, f, JADE if t != JADE else GOLD, k=1.35, arms=((0.8, 0.3), (0.9, -0.2)))
    w.part = "bridge"
    for k in range(17):
        t = (k + 0.5) / 17
        q = np.array([-170.0 + 340 * t, LAKE + 20 + 118 * math.sin(math.pi * t), 575.0])
        d = W.unit(np.array([340.0, 118 * math.pi * math.cos(math.pi * t), 0]))
        w.plate(q, np.cross(d, Z), d, (74, 13, 21), GOLD)
        if k % 3 == 1:
            for e in (-1, 1):
                w.rod([q + Z * 36 * e, q + Z * 36 * e + UP * 44], 9, 9, 40, GOLD, normal=X)


def crystals(w):
    r = np.random.default_rng(8)
    w.part = "salt"                                                  # salt grows in cubes
    for a0 in (0.55, 2.55, 3.7, 4.7, 5.75):
        for i in range(11):
            a = a0 + r.normal(0, 0.09)
            big = r.uniform(26, 66)
            c = on_(a, LAKE + 16 + 26 * (i % 4) + big / 2, 985 - 24 * (i % 4))
            if np.linalg.norm(c) < 1105:
                n = W.unit(UP + r.normal(0, 0.28, 3))
                w.plate(c, n, W.unit(r.normal(0, 1, 3)), (big, big, big), (W.BLUE, RUBY, W.BLUE)[i % 3])


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def horse(w):
    """They forgot to say that it had finished."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.36 * e, 0.20, [(16, JADE, 31), (47, W.BLUE, 27), (76, GOLD, 25)], lid=0.45, colour=GOLD)
    w.part = "blaze"
    for q in range(7):
        p, n = spot(FACE, 0.0, 0.50 - 0.12 * q, 488)
        w.plate(p, n, UP, (48 + 9 * q, 20, 52), JADE)
    w.part = "nose"
    for e in (-1, 1):
        p, n = spot(FACE, 0.13 * e, -0.38, 502)
        w.ring(p, n, 25, 23, 22, 10, RUBY)
    arc(w, FACE, UP, [(-0.24, -0.53), (-0.12, -0.58), (0.0, -0.59), (0.12, -0.58), (0.24, -0.53)], 24, 20, RUBY, lift=492)
    w.part = "ear"
    for e in (-1, 1):
        d = W.unit(UP * 0.92 + s * 0.40 * e + FACE * 0.20)
        for x in (-1, 1):
            w.rod([d * 480 + s * 30 * x, d * 560 + s * 40 * x, d * 660 + s * 6 * x], 44, 20, 56, GOLD, normal=FACE, taper=lambda t: 1.0 - 0.5 * t)
    w.part = "mane"
    for k in range(9):
        p, n = spot(FACE, 0.045 * (k - 4), 0.70 - 0.018 * abs(k - 4), 500)
        w.plate(p + n * 6, n, W.unit(UP + s * 0.13 * (k - 4)), (30, 26, 128), RUBY)
    w.part = "bridle"                                                # and he turned the winch
    for y in (-126.0, ):
        w.ring(UP * y, UP, math.sqrt(503 ** 2 - y * y), 27, 24, 42, GOLD)
    for e in (-1, 1):
        w.ring(W.unit(FACE * 0.62 + s * 0.78 * e - UP * 0.26) * 528, s, 32, 16, 16, 10, JADE)


def build(w):
    horse(w)
    wheel(w)
    lift(w)
    lake(w)
    lamps(w)
    crystals(w)
    stripes(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "blaze", "nose", "face", "ear", "mane", "bridle", "cabin", "rim", "spoke", "leg", "tower", "stair", "cage", "lamp", "cable", "boat", "oar", "bridge", "salt", "stripe")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Horseshoes", "cytoplasm": ("Salt", "layers"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Heron", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
