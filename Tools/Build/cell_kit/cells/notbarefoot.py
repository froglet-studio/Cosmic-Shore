"""A forest of stone knives on an island, and the cave underneath it where they point the other way."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, choose, line

KEY = "notbarefoot"
SEED = 3203
NAME = "Not Without Your Shoes"
DESCRIPTION = "The people there have a word for it, and it means the place where you cannot walk with no shoes on. It was flat once. It was the bottom of a sea. The rain has been cutting it from the top, and a river has been cutting it from underneath, and they did not talk to each other about it, and now it is all edges. You could cut a loaf on it. They have sent some very clever people, with ropes and hats, and the clever people did eighty yards in a day and went home and lay down. There is a mother up there, with a baby on her back. She is about as big as a cat. She has got a gap to do, as wide as a street, and it goes down until it is dark. She does it nine times a day. She does it sideways. She has never cut herself once, and she does not have any shoes, and nobody has ever told her what it is called."
ORIGIN = {
    "maker": "a sea floor, with the rain at the top of it and a river at the bottom",
    "today": "the ones who live there have often not heard that it cannot be done",
    "needs": "tall thin fluted blades of rock standing in rows all round and pointing in at the core, cut to an edge, with a rope bridge over the gap, and lemurs with ringed tails jumping from point to point",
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

rng = np.random.default_rng(33)


def blade(w, d, go, tall, wide, team):
    """You could cut a loaf on it."""
    n = np.cross(go, d)
    w.part = "knife"
    steps = int(tall / 74)
    for j in range(steps):
        t = (j + 0.5) / steps
        r = 1140 - tall * t
        across = wide * (1 - t) ** 0.72 + 9
        for e in (-1, 0, 1):
            if e and across < 34:
                continue
            c = d * r + go * e * across * 0.34
            w.plate(c + n * (5 if e == 0 else 0), n, d, (across * 0.33 if across >= 34 else across, 15 if e == 0 else 9, tall / steps * 0.95), team if e == 0 and t > 0.25 else W.BLUE if e == 0 or t < 0.55 else team)


def knives(w):
    ds = choose(235, 0.155, lambda d: d @ Z < 0.72, 2600)
    for i, d in enumerate(ds):
        f = 0.8 * math.sin(2.2 * d[0] + 1) + 0.6 * math.sin(2.6 * d[1])
        go = W.unit(line(d, f))
        s = math.sin(5 * d[0] + 1) + math.sin(4 * d[1] + 2) + math.sin(5 * d[2])
        team = GOLD if s > 0.8 else RUBY if s < -0.7 else JADE if i % 4 == 0 else W.BLUE
        tall = 300 + 130 * math.sin(3 * d[0] + 4 * d[2]) + rng.uniform(-40, 70)
        blade(w, d, go, tall, 132, team)


def lemur(w, c, up, go, spread, team=W.BLUE, baby=False, k=1.0):
    """She does it sideways."""
    p, f, u, s = loose(c, up, go)
    q = lambda a, b, e: p(a * k, b * k, e * k)                   # noqa: E731
    w.part = "lemur"
    limb(w, [q(-34, 0, 0), q(0, 8, 0), q(34, 18, 0)], 21 * k, team, 21 * k, lambda t: 1.12 - 0.25 * t)
    ball(w, q(62, 34, 0), 21 * k, u, W.BLUE if team != W.BLUE else GOLD, 15 * k, 8 * k)
    limb(w, [q(80, 30, 0), q(94, 26, 0)], 8 * k, RUBY, 12 * k)
    for e in (-1, 1):
        w.plate(q(76, 42, 10 * e), f + s * e * 0.4, u, (10 * k, 7 * k, 10 * k), JADE)
        w.plate(q(56, 60, 15 * e), f, W.unit(u + s * e * 0.5), (14 * k, 7 * k, 22 * k), RUBY)
        limb(w, [q(28, 8, 14 * e), q(56 + 20 * spread, -8 + 20 * spread, 26 * e), q(66 + 50 * spread, -26 + 44 * spread, 28 * e)], 7 * k, team, 17 * k)
        limb(w, [q(-32, -4, 15 * e), q(-20 - 40 * spread, -34, 28 * e), q(-34 - 64 * spread, -62 + 20 * spread, 26 * e)], 9 * k, team, 17 * k)
    w.part = "tail"
    for j in range(9):
        t = j / 8
        w_ = q(-52 - 96 * t, 10 + 84 * math.sin(2.2 * t), 0)
        w.ring(w_, W.unit(-f + u * 1.6 * math.cos(2.2 * t)), 11 * k, 9 * k, 17 * k, 5, RUBY if j % 2 else W.BLUE)
    if baby:
        w.part = "baby"
        limb(w, [q(-16, 34, 0), q(8, 38, 0)], 11 * k, GOLD, 13 * k)
        ball(w, q(26, 52, 0), 12 * k, u, GOLD, 11 * k, 6 * k)


def bridge(w):
    """Very clever people, with ropes and hats."""
    w.part = "bridge"
    a, b = np.array([-760.0, -250.0, 330.0]), np.array([760.0, -250.0, 330.0])
    pts = [a + (b - a) * t - UP * 330 * math.sin(math.pi * t) * 0.8 + Z * 190 * math.sin(math.pi * t) for t in np.linspace(0, 1, 60)]
    pts = W.resample(np.array(pts), 34)
    for k in range(len(pts) - 1):
        go = W.unit(pts[k + 1] - pts[k])
        s = W.unit(np.cross(UP, go))
        n = np.cross(go, s)
        w.plate(pts[k], n, s, (25, 9, 78), GOLD if k % 2 else W.BLUE)
        for e in (-1, 1):
            w.plate(pts[k] + s * e * 46 + n * 62, n, go, (7, 7, 32), RUBY)
            if k % 3 == 0:
                w.plate(pts[k] + s * e * 46 + n * 30, s, n, (6, 6, 48), RUBY)
    for k, coat in ((14, JADE), (len(pts) - 15, JADE)):
        w.part = "clever person"
        person(w, pts[k] + UP * 8, UP, W.unit(Z * 0.6 + X * (1 if k < 20 else -1)), coat, k=1.1, arms=((0.6, 0.5), (0.6, -0.4)))


def build(w):
    for c, go, sp, team, baby, k in ((np.array([-520.0, 330, 330]), X + Z * 0.3 + UP * 0.1, 1, W.BLUE, True, 1.7), (np.array([560.0, 250, 300]), -X * 0.8 + Z * 0.5, 0.2, GOLD, False, 1.35),
                                     (np.array([250.0, 640, 60]), X + Z * 0.4, 1, GOLD, False, 1.3), (np.array([-640.0, -40, 240]), X * 0.5 + Z, 0, GOLD, False, 1.2),
                                     (np.array([620.0, -60, -260]), Z - X * 0.6, 1, W.BLUE, False, 1.3), (np.array([-300.0, 200, -640]), -X, 1, GOLD, True, 1.4), (np.array([100.0, -640, -240]), X, 0.6, W.BLUE, False, 1.3)):
        lemur(w, c, UP, W.unit(go), sp, team, baby, 1.6 * k)
    bridge(w)
    knives(w)
    skin(w, lambda d: W.BLUE, lambda d: 18 * math.sin(8 * d[0]) * math.sin(7 * d[1] + 1), 1250, (96, 14, 104), base=1158)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if abs(d[1] + 0.35) < 0.10 else GOLD if int(12 * math.atan2(d[2], d[0]) + 60) % 6 == 0 and d[1] > 0 else RUBY if int(12 * math.atan2(d[2], d[0]) + 60) % 6 == 3 and d[1] > 0 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(30):
        d = at((-0.5, 0.25)[k % 2], math.tau * (k + 0.25) / 30)
        if d @ Z < 0.72:
            w.sow(d * 1110, -d, (W.WATER, W.LEDGE, W.BED)[k % 3])
    Q.first(w, "lemur", "baby", "tail", "clever person", "bridge", "knife")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Astride", "cytoplasm": ("Digdeep", "pillars"), "sky": "Stagline"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Lemur", "element": "Mass", "count": 3},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Butterfly", "element": "Charge", "count": 4},
    {"species": "Swift", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
