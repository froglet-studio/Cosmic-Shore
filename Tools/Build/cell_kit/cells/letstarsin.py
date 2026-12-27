"""A Turkish bath, five hundred years old, with a big warm stone in the middle and stars cut in the roof."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, angle, line

KEY = "letstarsin"
SEED = 3221
NAME = "There Is No Hurry at All"
DESCRIPTION = "You leave your shoes with a man. You leave your watch with him too. Then there is a small door, and then there is another small door, and then it is all warm. There is one great round stone, and it is hot right the way through, and you lie down on it. That is all that you have to do. Up over you there is a roof like half an orange, and somebody has cut stars in it, hundreds of them, and put a bottle end in each one. The sun comes in at them in sticks. The sticks go across the floor, ever so slowly, and people tell the time by them, and then forget to. Water runs somewhere. There is a big man with a bag of soap, and he makes it into a cloud and drops the cloud on you. You had come in to think about something. It was quite important. It will be in your shoes."
ORIGIN = {
    "maker": "hot stone, water, and a roof with holes in it",
    "today": "people can be put right by being warm and having nowhere to be",
    "needs": "a great dome with rings of cut stars in it, and sticks of light coming down from them, arches all round with basins under them, patterned tiles in bands, and a round hot stone for the core",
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

SPRING = -40.0


def star(w, c, n, r, team):
    """Somebody has cut stars in it."""
    u, v = W.tangent_pair(n)
    w.plate(c, n, u, (r * 0.80, 9, r * 0.80), team)
    for k in range(8):
        f = math.tau * k / 8
        o = u * math.cos(f) + v * math.sin(f)
        w.plate(c + o * r * 0.74, n, o, (r * 0.27, 9, r * 0.60), team)


STARS = [(at(la, math.tau * (k + off) / n), r) for la, n, off, r in ((0.24, 22, 0.0, 52), (0.52, 18, 0.5, 50), (0.80, 13, 0.0, 47), (1.08, 8, 0.5, 43), (1.34, 4, 0.0, 38), (1.57, 1, 0, 60)) for k in range(n)]
STARS = [(d, r) for d, r in STARS if d @ Z < 0.76]


def dome(w):
    for i, (d, r) in enumerate(STARS):
        w.part = "star"
        star(w, d * 1126, -d, r, (JADE, GOLD)[int(d[1] * 5) % 2])
        if i % 3 == 0 and d[1] > 0.4:
            w.part = "stick"                                    # the sun comes in at them in sticks
            go = W.unit(-d + X * 0.25 - UP * 0.35)
            for j in range(1, 9):
                p = d * 1090 + go * 74 * j
                if np.linalg.norm(p) > 490:
                    w.plate(p, np.cross(go, Z), go, (13, 6, 68), GOLD)
    w.part = "dome"
    rows = 21
    for a in range(rows):
        la = 0.08 + (math.pi / 2 - 0.08) * (a + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1130 / 84))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ Z > 0.80 or min(angle(d, s) * 1130 - r * 1.12 for s, r in STARS) < 38:
                continue
            w.plate(d * 1140, d, np.cross(UP, d), (82 * 0.97, 14, math.tau * math.cos(la) * 1130 / n * 0.95), W.BLUE if a % 5 else RUBY)


def arches(w):
    """Arches all round, with basins under them."""
    n = 14
    for k in range(n):
        f = math.tau * (k + 0.5) / n
        o = X * math.cos(f) + Z * math.sin(f)
        s = np.cross(UP, o)
        if o @ Z > 0.80:
            continue
        w.part = "arch"
        half = 172.0
        pts = [o * 1010 + s * half * math.cos(b) + UP * (SPRING - 200 + 215 * math.sin(b) ** 0.8) for b in np.linspace(0.0, math.pi, 34)]
        w.rod(pts, 46, 24, 44, lambda j, m: GOLD if j % 2 else RUBY, normal=o, fill=0.95)
        w.part = "pillar"
        foot = W.unit(X * math.cos(f + math.pi / n) + Z * math.sin(f + math.pi / n))
        turned(w, foot * 1000 + UP * -565, UP, [(0, 44), (22, 42), (26, 26), (290, 23), (296, 40), (322, 46)], lambda t, g: GOLD if t < 0.1 or t > 0.88 else W.BLUE, 48, 34, 10)
        w.part = "basin"
        c = o * 950 + UP * -520
        turned(w, c, UP, [(0, 30), (30, 34), (56, 66), (70, 74)], lambda t, g: W.BLUE if t < 0.5 else JADE, 26, 32, 10)
        for j in range(5):
            w.plate(c + o * 34 + UP * (92 + 34 * j), o, UP, (11, 6, 30), JADE)
        w.part = "niche"
        for a in range(-3, 4):
            for b in range(-4, 7):
                p = o * 1086 + s * 52 * a + UP * (SPRING - 215 + 52 * b)
                if (a / 3.4) ** 2 + (max(0, b) / 6.4) ** 2 < 1 and np.linalg.norm(p) < 1150:
                    w.plate(p, o, UP, (48, 10, 48), (RUBY if (a + b) % 2 else JADE) if b < 0 else (JADE if (a * a + b * b) % 5 == 0 else W.BLUE))


def ground(w):
    w.part = "tile"
    for r in range(520, 1000, 56):
        n = int(math.tau * r / 72)
        for k in range(n):
            f = math.tau * (k + 0.5 * (r // 56 % 2)) / n
            o = X * math.cos(f) + Z * math.sin(f)
            p = o * r - UP * 586
            if np.linalg.norm(p) < 1140:
                w.plate(p, UP, o, (68 * 0.92, 11, 50), JADE if (k + r // 56) % 6 == 0 else RUBY if (k - r // 56) % 6 == 3 else W.BLUE)


def people(w):
    """He makes it into a cloud and drops the cloud on you."""
    for f, coat, arms, look in ((0.62, RUBY, ((1.0, 1.3), (1.0, 0.8)), -1), (2.45, W.BLUE, ((0.5, -0.6), (0.7, -0.4)), 1), (4.0, W.BLUE, ((0.5, -0.6), (1.0, 0.3)), 1)):
        o = X * math.cos(f) + Z * math.sin(f)
        w.part = "person"
        person(w, o * 780 - UP * 578, UP, W.unit(np.cross(UP, o) * look + Z * 0.3), coat, k=1.7, arms=arms)
    o = X * math.cos(0.62) + Z * math.sin(0.62)
    c = o * 780 - UP * 420 - np.cross(UP, o) * 120
    w.part = "soap"
    for q in W.fibonacci(90):
        w.plate(c + q * np.array([92, 62, 82]) * (1 + 0.16 * math.sin(7 * q[0]) * math.sin(6 * q[1])), q, line(q, 0.4), (27, 11, 27), JADE if int(9 * q[1] + 20) % 3 == 0 else W.BLUE)


def build(w):
    people(w)
    dome(w)
    arches(w)
    ground(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] > 0.93 else (RUBY if int(math.atan2(d[2], d[0]) / math.tau * 16 + 32) % 2 else JADE) if 0.70 < d[1] < 0.88 else GOLD if abs(d[1] - 0.10) < 0.07 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        f = math.tau * (k + 0.5) / 28
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z < 0.75:
            w.sow(o * (700 + 180 * (k % 2)) - UP * 575, UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "person", "soap", "star", "stick", "arch", "pillar", "basin")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Moons", "cytoplasm": ("Bathnight", "even"), "sky": "Allatsea"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Peafowl", "element": "Mass", "count": 2},
]
HIVES = []
