"""A long round tunnel that some lava made for itself, and then left."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, angle, line

KEY = "backdoor"
SEED = 3187
NAME = "It Went Out by the Back Door"
DESCRIPTION = "It was a river once, and it was on fire. The top of it got a skin, the way that custard does, and the skin got thick, and the rest of it went on running underneath and did not notice that it was indoors. It went a long way like that. Then up at the top of the hill somebody turned it off. The last of it ran out at the bottom end, and it did not shut the door. So this is just the hole where it was. You can see how high it came. There are lines all along the wall, one for every time that it thought about stopping. It dripped off the ceiling, and the drips set. It is very quiet. There is a place where the roof fell in, and the sun comes down in a lump, and there is a wood in there. It is quite a small wood. It has a fence of dark all round it. There are some birds in it who think that that is all there is."
ORIGIN = {
    "maker": "a red-hot river, a skin on the top of it, and then nothing",
    "today": "a place can be the shape of something that is not there any more",
    "needs": "a round tunnel running straight away from you with lines along both its walls, stone drips on the roof, a floor in ropes like a rucked-up rug, a red glow a long way down it, and one hole with sun and ferns in it",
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

R = 820.0
SKY_Z, SKY_A = 60.0, 0.95                                      # where the roof fell in
rng = np.random.default_rng(17)


def shape(a, z):
    """How far the wall is from the middle of the tunnel."""
    low = 0.0
    if -2.3 < a < -0.84:
        low = 150 * min(1.0, 4 * min(a + 2.3, -0.84 - a))
    return R + 26 * math.sin(z / 170 + 2 * a) - low


def sunny(a, z):
    return ((a - SKY_A) * R / 235) ** 2 + ((z - SKY_Z) / 250) ** 2


def tunnel(w):
    """One for every time that it thought about stopping."""
    na = 66
    for i in range(-15, 11):
        z = 76 * i
        for k in range(na):
            a = -math.pi + math.tau * (k + 0.5) / na
            r = shape(a, z)
            p = np.array([r * math.cos(a), r * math.sin(a), z + 38 * (k % 2)])
            if not 560 < np.linalg.norm(p) < 1165 or sunny(a, z) < 1 or W.unit(p) @ Z > 0.80:
                continue
            o = np.array([math.cos(a), math.sin(a), 0])
            bench = k % 4 == 0 and math.sin(a) < 0.62 and not -2.3 < a < -0.84
            floor_ = -2.3 < a < -0.84
            w.part = "tide line" if bench else "tube"
            if floor_:
                continue
            w.plate(p - o * (24 if bench else 0), -o, Z, (62 if bench else 73, 52 if bench else 16, 72), (GOLD, RUBY, JADE)[(k // 4) % 3] if bench else W.BLUE)
    w.part = "rope floor"                                       # like a rucked-up rug
    for i in range(-24, 17):
        for x in range(-9, 10):
            t = x / 9
            z = 48 * i + 150 * (1 - t * t)
            p = np.array([x * 58.0, -690 + 60 * t * t + 14 * (i % 2), z])
            if np.linalg.norm(p) < 1150 and W.unit(p) @ Z < 0.80:
                go = W.unit(np.array([1.0, 0.0, -5.2 * t * 0.5]))
                w.plate(p, UP, go, (36, 26, 60), JADE if i % 7 == 0 else (RUBY if i % 7 == 3 else W.BLUE))
    w.part = "glow"                                             # the back door
    for d in W.fibonacci(760):
        if d @ -Z > 0.80:
            t = angle(d, -Z)
            w.plate(d * 1130, d, np.cross(d, X), (74, 12, 74), RUBY if t > 0.40 else GOLD if t > 0.2 else JADE)


def drips(w):
    """It dripped off the ceiling, and the drips set."""
    w.part = "drip"
    for _ in range(150):
        a = rng.uniform(0.35, math.pi - 0.35)
        z = rng.uniform(-820, 560)
        if sunny(a, z) < 1.7:
            continue
        r = shape(a, z) - 12
        p = np.array([r * math.cos(a), r * math.sin(a), z])
        tall = rng.uniform(50, 130)
        if np.linalg.norm(p) < 1130 and np.linalg.norm(p - UP * tall) > 520:
            limb(w, [p, p - UP * tall], 15, GOLD if rng.random() < 0.3 else W.BLUE, 42, lambda t: 1.3 - 0.95 * t)


def wood(w):
    """It is quite a small wood."""
    o = np.array([math.cos(SKY_A), math.sin(SKY_A), 0.0])
    c = o * R + Z * SKY_Z
    s = np.cross(Z, o)
    w.part = "sun"
    for k in range(20):
        f = math.tau * k / 20
        top = c + s * 170 * math.cos(f) + Z * 180 * math.sin(f)
        for j in range(8):
            p = top + (-UP) * (90 * j + 20)
            if np.linalg.norm(p) > 500:
                w.plate(p, W.unit(s * math.cos(f) + Z * math.sin(f)), UP, (12, 6, 78), GOLD)
    w.part = "fern"
    for k in range(26):
        f = math.tau * k / 26
        e = W.unit(s * math.cos(f) + Z * math.sin(f))
        b = c + s * 225 * math.cos(f) + Z * 240 * math.sin(f) - o * 12
        for j in range(5):
            t = j / 4
            p = b - e * 85 * t - UP * 120 * t * t
            g = W.unit(-e - UP * 2.4 * t)
            w.plate(p, UP + e * t, g, (9, 7, 28), JADE)
            for q in (-1, 1):
                h = np.cross(UP, e) * q
                w.plate(p + h * (30 - 16 * t), UP + e * t, W.unit(h + g * 0.5), (15, 6, 50 - 28 * t), JADE)
    m = np.array([c[0] + 40, -600.0, SKY_Z])                     # what has come up on the heap
    w.part = "heap"
    for q in W.fibonacci(260):
        if q[1] > 0.1:
            w.plate(m + q * np.array([210, 90, 200]), q, line(q, 9 * q[0]), (44, 24, 48), W.BLUE if int(30 * q[0]) % 3 else GOLD)
    w.part = "tree"
    for x, z, tall in ((0, 0, 300), (-95, 60, 220), (90, 50, 240), (30, -110, 200)):
        b = m + np.array([x, 82, z])
        limb(w, [b, b + UP * tall * 0.7], 12, RUBY, 34)
        for q in W.fibonacci(34):
            w.plate(b + UP * tall * 0.86 + q * np.array([72, 58, 72]), q, line(q, 5 * q[1]), (38, 9, 38), JADE)


def build(w):
    wood(w)
    drips(w)
    tunnel(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: RUBY if d @ FACE < -0.30 else GOLD if abs(math.sin(9 * d[1] + 1.3 * math.sin(4 * d[0]))) > 0.94 else JADE if d[1] > 0.80 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        w.sow(np.array([(-1) ** k * 470.0, -625, -560 + 90 * (k // 2)]), UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sun", "fern", "tree", "heap", "drip", "tide line")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Volcano", "membrane": "Crazing", "cytoplasm": ("Ash", "streams"), "sky": "Mostofithere"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Cicada", "element": "Time", "count": 4},
    {"species": "Macaw", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
