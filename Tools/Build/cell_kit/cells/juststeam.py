"""The inside of one of those great round towers with a waist, that you can see from the motorway."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "juststeam"
SEED = 3331
NAME = "It Is Only a Cloud Machine"
DESCRIPTION = "The children in the back always say that it is where the clouds are made. Their mother says no, it is only steam. She has said it for years. But go in at the bottom, between the legs, and stand in the warm rain and look up. It goes up and in, and then it goes up and out, like a lady in a long dress, and there is a round piece of sky at the top. It is as thin as an egg for its size. It is made of straight lines, every bit of it, all leaning, one lot this way and one lot that way. There is nobody working in it. There is no engine. Warm water runs down, and cold air comes in at the feet and goes up, and that is all, and where they meet it goes white, and it climbs, and it leans over the top and it goes off to Lincolnshire. There is one going now. It is a rabbit. They were quite right."
ORIGIN = {
    "maker": "warm water, cold air, and a tall thing to go up",
    "today": "sometimes the simple answer that the children gave was the right one",
    "needs": "a huge pinched tower from the inside made of two sets of leaning straight lines crossing each other, a round hole of sky, puffs of cloud climbing up the middle and leaning over the top, one of them a rabbit, rain, and slanting legs",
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

rng = np.random.default_rng(88)
WAIST, NECK, SLOPE = 330.0, 600.0, 0.70


def wide(y):
    """Like a lady in a long dress."""
    return NECK * math.sqrt(1 + ((y - WAIST) * SLOPE / NECK * 1.45) ** 2)


def straight(w):
    """It is made of straight lines, every bit of it, all leaning."""
    n = 40
    s = SLOPE * 1.45
    for e, team in ((1, GOLD), (-1, RUBY)):
        w.part = "line one way" if e > 0 else "line the other way"
        for k in range(n):
            f = math.tau * (k + (0.5 if e < 0 else 0)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            side = np.cross(UP, o) * e
            r = NECK + (0 if e > 0 else 26)
            pts = []
            for y in np.arange(-760, 960, 58):
                p = o * r + side * (y - WAIST) * s + UP * y
                if 480 < np.linalg.norm(p) < 1140 and W.unit(p) @ Z < 0.80:
                    pts.append(p)
                elif len(pts) > 2:
                    break
            if len(pts) > 3:
                w.rod(pts, 17, 13, 62, team if k % 2 else W.BLUE, normal=lambda q: W.unit(np.array([q[0], 0, q[2]])), fill=0.95)
    w.part = "skin"
    for j in range(24):
        y = -520 + 62 * j
        r = wide(y) + 62
        if r * r + y * y > 1160 ** 2:
            continue
        m = int(math.tau * r / 84)
        for k in range(m):
            f = math.tau * (k + 0.5 * (j % 2)) / m
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * r + UP * y
            if W.unit(p) @ Z < 0.80:
                w.plate(p, o, UP, (math.tau * r / m * 0.93, 12, 58), JADE if j == 23 or j == 14 else W.BLUE)
    w.part = "leg"
    for k in range(26):
        f = math.tau * (k + 0.5) / 26
        o = X * math.cos(f) + Z * math.sin(f)
        side = np.cross(UP, o)
        if o @ Z > 0.80:
            continue
        for e in (-1, 1):
            a, b = o * 930 + side * 96 * e - UP * 560, o * 905 - UP * 760
            limb(w, [a, b], 17, JADE if k % 2 else GOLD, 40)


def puff(w, c, r, i, part="cloud"):
    w.part = part
    for q in W.fibonacci(max(16, int(r * r / 105))):
        bump = 1 + 0.18 * math.sin(4 * q[0] + i) * math.sin(5 * q[1] + 2 * i) + 0.10 * math.sin(7 * q[2] + i)
        w.plate(c + q * r * bump, q, line(q, 0.4 * i), (34, 11, 34), JADE if q[1] > 0.45 else W.BLUE)


def clouds(w):
    """They were quite right."""
    for i, (x, y, z, r) in enumerate(((-250, 560, 170, 82), (190, 690, 90, 92), (-90, 850, -60, 106), (110, 980, 120, 90), (-520, 120, 260, 74), (470, 260, 240, 70), (-420, 380, -240, 84), (380, 470, -280, 80), (0, 560, -350, 88))):
        c = np.array([x, y, z], float)
        if 500 + r < np.linalg.norm(c) < 1150 - r:
            puff(w, c, r, i)
            for e in (-1, 1):
                puff(w, c + X * r * 0.95 * e - UP * r * 0.32, r * 0.62, i + 5)
    c = np.array([560.0, 30.0, 520.0])                           # it is a rabbit
    puff(w, c, 92, 1, "rabbit")
    puff(w, c + X * -88 + UP * 74, 56, 2, "rabbit")
    puff(w, c + X * 96 - UP * 8, 28, 3, "rabbit")
    for e in (0, 1):
        a = c + X * (-92 + 40 * e) + UP * 128
        limb(w, [a, a + UP * 66 + X * 14, a + UP * 132 + X * 46], 17, GOLD if e else JADE, 24, lambda t: 1.0 + 0.3 * math.sin(math.pi * t) - 0.4 * t)
    w.plate(c + np.array([-122, 86, 44]), Z, UP, (14, 9, 14), RUBY)


def rain(w):
    w.part = "rain"
    for i in range(330):
        f, r = rng.uniform(0, math.tau), 850 * math.sqrt(rng.uniform(0.1, 1))
        p = np.array([r * math.cos(f), rng.uniform(-680, -120), r * math.sin(f)])
        if 490 < np.linalg.norm(p) < 1080 and W.unit(p) @ Z < 0.85:
            w.plate(p, Z, UP, (8, 8, 42), JADE if i % 2 else W.BLUE)
    w.part = "pond"
    for r in range(520, 830, 58):
        n = int(math.tau * r / 80)
        for k in range(n):
            f = math.tau * (k + 0.5 * (r // 58 % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * r - UP * 780
            if np.linalg.norm(p) < 1130:
                w.plate(p, UP, np.cross(UP, o), (50, 9, 74), JADE if (k + r // 58) % 5 == 0 else W.BLUE)


def build(w):
    clouds(w)
    straight(w)
    rain(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if abs(math.remainder(math.atan2(d[2], d[0]) + 1.1 * d[1], math.tau / 12)) < 0.06 and abs(d[1]) < 0.85 else RUBY if abs(math.remainder(math.atan2(d[2], d[0]) - 1.1 * d[1], math.tau / 12)) < 0.06 and abs(d[1]) < 0.85 else JADE if d[1] > 0.88 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        f = math.tau * (k + 0.5) / 28
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z < 0.75:
            w.sow(o * 640 - UP * 768 if k % 2 else o * (wide(120) - 30) + UP * 120, UP if k % 2 else -o, (W.LEDGE, W.WATER)[k % 2])
    Q.first(w, "rabbit", "cloud", "line one way", "line the other way", "leg")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Planets", "cytoplasm": ("Pappus", "globes"), "sky": "Cloudtops"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Starling", "element": "Time", "count": 4},
    {"species": "Hare", "element": "Charge", "count": 4},
    {"species": "Kestrel", "element": "Space", "count": 4},
    {"species": "Dragonfly", "element": "Mass", "count": 3},
]
HIVES = []
