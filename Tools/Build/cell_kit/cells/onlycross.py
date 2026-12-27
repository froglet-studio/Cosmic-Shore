"""A great cliff that leans out over a valley, and the biggest bees in the world live under the lean."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onlycross"
SEED = 3733
NAME = "They Are Only Cross for a Day"
DESCRIPTION = "It is his turn this year. His uncle did it before, and his uncle's uncle did it before that. You get a ladder made of grass, three hundred feet of it, and you tie it to a tree at the top, and it had better be a good tree. Then you go down over the edge, with no shoes on, and two long poles, and a basket. Your cousins light a fire at the bottom, and the smoke goes up, and the bees go off in one great black sheet and hang about in the air and say what they think of you. And you swing in, and you cut off the bottom half, and you leave them the top. That is the rule. That is why there is always some next year. The core is the biggest comb of all. It has been in the same place since before the village. It only wants to know if he has remembered to say thank you."
ORIGIN = {
    "maker": "a cliff, a rope, and an uncle who got too old",
    "today": "if you leave them the top half then they will put up with you",
    "needs": "huge hanging half moons of honeycomb in rows under a leaning cliff, each with bands of gold and dark, a long grass ladder swinging down with a man on it holding a pole, baskets on ropes, smoke going up in curls, and bees in streams",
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


def comb(w, d, R, turn=0.0):
    """You cut off the bottom half, and you leave them the top."""
    out = -W.unit(d)
    top = W.unit(d) * 1112
    face = W.unit(np.cross(UP, W.unit(np.array([d[0], 0, d[2]]))) * math.sin(turn) - np.array([d[0], 0, d[2]]) * math.cos(turn))
    s = W.unit(np.cross(UP, face))
    pane = 40.0
    n = int(R / pane)
    for j in range(n):
        for i in range(-n, n + 1):
            x = (i + 0.5 * (j % 2)) * pane
            y = j * pane * 0.92
            r = math.hypot(x, y * 1.08)
            if r > R:
                continue
            c = top + out * 34 + s * x - UP * (y + 14) + face * 8 * math.cos(x / 60)
            if np.linalg.norm(c) > 1120 or np.linalg.norm(c) < 640:
                continue
            w.part = "honey" if r > R * 0.80 else "comb"
            w.plate(c, face, UP, (pane * 0.90, 30, pane * 0.83), GOLD if r > R * 0.78 else (JADE if r > R * 0.52 else (RUBY if r > R * 0.26 else JADE)))


def combs(w):
    """The biggest bees in the world live under the lean."""
    k = 0
    for la, m in ((0.98, 6), (0.58, 9), (0.14, 10), (-0.30, 7)):
        for i in range(m):
            lo = math.tau * (i + 0.5 * (k % 2)) / m
            d = at(la, lo)
            if d @ Z < 0.70:
                comb(w, d, (345, 290, 320, 260)[(i + k) % 4], 0.35 * math.sin(2.3 * i + k))
        k += 1


def ladder(w):
    """Three hundred feet of it."""
    w.part = "ladder"
    top = np.array([-560.0, 900.0, 260.0])
    pts = [top + np.array([90 * math.sin(2.4 * t), -1500.0 * t, 260 * math.sin(math.pi * t)]) for t in np.linspace(0, 1, 34)]
    s = W.unit(X * 0.8 + Z * 0.6)
    for e in (-1, 1):
        w.rod([p + s * 38 * e for p in pts if np.linalg.norm(p) < 1110], 14, 14, 52, JADE, normal=W.unit(np.cross(UP, s)))
    for p in pts[1:]:
        if np.linalg.norm(p) < 1105:
            w.rod([p - s * 32, p + s * 32], 13, 13, 60, JADE, normal=UP)
    w.part = "man"
    p = pts[15] + W.unit(np.cross(UP, s)) * -26
    person(w, p - UP * 30, UP, W.unit(X * 0.95 + Z * 0.1), RUBY, JADE, 2.0, ((1.0, 0.9), (0.9, 0.2)))
    a = p + np.array([66.0, 118, 10])
    w.rod([a - np.array([60.0, 50, 0]), a + np.array([190.0, 110, -30])], 13, 13, 60, JADE, normal=Z)
    w.ring(p + UP * 162, UP, 36, 11, 15, 10, JADE)
    w.part = "basket"
    for x, y, z in ((-330.0, 120.0, 640.0), (430.0, -60.0, 600.0)):
        c = np.array([x, y, z])
        up = math.sqrt(max(0, 1080.0 ** 2 - x * x - z * z))
        w.rod([c + UP * 90, np.array([x, up, z])], 9, 9, 70, JADE, normal=Z)
        for j, (h, r) in enumerate(((-44, 40), (-14, 52), (16, 58), (46, 60))):
            w.ring(c + UP * h, UP, r, 26, 13, 12, GOLD if j % 2 else RUBY)
        w.plate(c - UP * 58, UP, X, (58, 11, 58), RUBY)
        for e in (-1, 1):
            w.rod([c + UP * 60 + X * 52 * e, c + UP * 92], 9, 9, 40, JADE, normal=Z)


def smoke(w):
    """Your cousins light a fire at the bottom."""
    w.part = "fire"
    foot = np.array([500.0, -800.0, 330.0])
    for q in range(9):
        a = math.tau * q / 9
        o = X * math.cos(a) + Z * math.sin(a)
        w.rod([foot + o * 74, foot + o * 14 + UP * 60], 17, 17, 48, RUBY, normal=np.cross(UP, o))
        w.rod([foot + o * 26 + UP * 20, foot + o * 34 + UP * (90 + 40 * (q % 3))], 30, 14, 50, GOLD, normal=o, taper=lambda t: 1.1 - 0.8 * t)
    w.part = "smoke"
    for g in range(3):
        pts = []
        for t in np.linspace(0, 1, 40):
            r = 30 + 210 * t
            a = 5.5 * t + math.tau * g / 3
            pts.append(foot + UP * (130 + 1200 * t) + (X * math.cos(a) + Z * math.sin(a)) * r - np.array([foot[0], 0, foot[2]]) * 0.25 * t)
        pts = [p for p in pts if 640 < np.linalg.norm(p) < 1080]
        if len(pts) > 2:
            w.rod(pts, 46, 11, 58, W.BLUE, normal=lambda q: -W.unit(np.array([q[0], 0.01, q[2]])))
    w.part = "cousin"
    for x, z, coat in ((640, 400, GOLD), (380, 480, RUBY)):
        person(w, np.array([float(x), -800.0, float(z)]), UP, W.unit(foot - np.array([x, -800.0, z])), coat, JADE, 1.6, ((0.9, 0.3), (0.5, -0.4)))


def bees(w):
    """They say what they think of you."""
    w.part = "bee"
    r = np.random.default_rng(3)
    for k in range(150):
        t = r.random()
        a = 1.0 + 5.6 * t
        R = 700 + 150 * math.sin(3 * a) + r.uniform(-50, 50)
        d = at(0.45 * math.sin(2.2 * a) + r.uniform(-0.12, 0.12), a + r.uniform(-0.06, 0.06))
        if d @ Z > 0.74:
            continue
        c = d * R
        go = W.unit(np.cross(UP, d) + UP * 0.5 * math.cos(2.2 * a))
        s = W.unit(np.cross(go, d))
        w.plate(c, d, go, (17, 14, 15), GOLD)
        w.plate(c - go * 17, d, go, (18, 14, 14), RUBY)
        w.plate(c - go * 33, d, go, (14, 12, 14), GOLD)
        for e in (-1, 1):
            w.plate(c - go * 6 + s * 24 * e, d, W.unit(s * e - go * 0.5), (13, 5, 27), W.BLUE)


def honey(d):
    """The core is the biggest comb of all."""
    y = d[1]
    if d @ FACE > 0.0 and y < -0.30:
        return GOLD
    if y > 0.55:
        return W.BLUE
    a, b = math.atan2(d[0], d[2]), math.asin(max(-1.0, min(1.0, y)))
    return RUBY if (int(round(a * 7.5)) + int(round(b * 7.5))) % 2 else GOLD


def build(w):
    ladder(w)
    smoke(w)
    w.part = "drip"
    for k in range(14):                                          # it is running down off the bottom of the core
        a = math.tau * (k + 0.5) / 14
        d = at(-0.62 - 0.2 * (k % 2), a)
        long = 70 + 80 * ((k * 5) % 7) / 6
        w.rod([d * 462, d * 480 - UP * long], 32, 26, 50, GOLD, normal=W.unit(np.cross(UP, d)), taper=lambda t: 0.75 + 0.35 * t)
    combs(w)
    bees(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1138, tall=92, wide=104, bump=lambda d: 18 * (math.sin(9 * d[1] + 3 * d[0]) > 0.45))
    w.part = "floor"
    floor(w, UP, FLOOR, honey)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "man", "ladder", "basket", "fire", "cousin", "drip", "honey", "comb", "smoke", "bee")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pollen", "membrane": "Honeycomb", "cytoplasm": ("Orchard", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "WeaverBird", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
]
HIVES = []
