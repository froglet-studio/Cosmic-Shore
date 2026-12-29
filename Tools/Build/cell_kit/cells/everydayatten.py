"""A tunnel made of glass, along the bottom of the sea, seen by whoever is on the other side of it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, angle, hull, line

KEY = "everydayatten"
SEED = 3371
NAME = "They Come Every Day at Ten"
DESCRIPTION = "They come every day at ten. We do not know where they live. First there are the small ones, who are very loud, all in the same hat, in a line, holding on to a rope. Then there are some big ones, slower. They go along the bottom in their long bubble from the one end to the other. It cannot be much of a life. They stop. They put their hands flat on the inside, and they open and shut their mouths, so we do it back, it is only manners. The core is the oldest of us and has seen every kind there is. They like the ray best. If the ray lies down on top of the bubble then they all fall over. Some of them hold up a little lit thing and look at that. At five o'clock they go dark. We think that they are very happy in there. They seem to get enough to eat."
ORIGIN = {
    "maker": "a very thick piece of glass, and a wet side and a dry side",
    "today": "it is not always easy to tell which side of the glass is the zoo",
    "needs": "a long clear arch with bright ribs going through the cell, small people in a row on the path inside it, and a huge ray, a shark, a turtle and rings of fish going round it outside",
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

TUBE, LOW = 560.0, -455.0


def bubble(w):
    """They go along the bottom in their long bubble."""
    for j, z in enumerate(range(-960, 820, 148)):
        w.part = "rib"
        n = 28
        for k in range(n):
            f = -0.72 + (math.pi + 1.44) * (k + 0.5) / n
            o = X * math.cos(f) + UP * math.sin(f)
            c = o * TUBE + Z * z
            if W.unit(c) @ Z < 0.82:
                w.plate(c, o, np.cross(Z, o), (24, 26, TUBE * (math.pi + 1.44) / n * 0.92), GOLD)
        w.part = "glass"
        for k in range(15):
            f = -0.72 + (math.pi + 1.44) * (k + 0.5) / 15
            o = X * math.cos(f) + UP * math.sin(f)
            c = o * TUBE + Z * (z + 74)
            if W.unit(c) @ Z < 0.80 and k % 2 == j % 2:
                w.plate(c, o, Z, (13, 5, 96), W.BLUE)
    w.part = "path"
    for z in range(-900, 780, 80):
        for x in range(-4, 5):
            p = np.array([x * 88.0, LOW, z])
            if abs(x) * 88 > 380 or W.unit(p) @ Z > 0.82:
                continue
            w.plate(p, UP, Z, (83, 16, 74), RUBY if abs(x) == 4 else JADE if abs(x) == 1 and (z // 80) % 3 == 0 else W.BLUE)


def ray(w, c, up, fwd, k, coat, flap):
    """If the ray lies down on top of the bubble then they all fall over."""
    p, f, u, s = loose(c, up, fwd)
    n = 7
    for e in (-1, 1):
        for i in range(n):
            t = (i + 0.5) / n
            long = 210 * (1 - t) ** 0.8 + 20
            back = 40 * t - 80 * t * t
            m = max(1, int(round(long * k / 52)))
            for j in range(m):
                a = ((j + 0.5) / m - 0.5) * long + back
                w.plate(p(a * k, (flap * t * t * 110) * k, e * (14 + t * 205) * k), W.unit(u - s * e * flap * t), f, (205 / n * k * 0.93, 15, long * k / m * 0.92), coat if (i + j) % 4 else GOLD)
    limb(w, [p(-90 * k, 0, 0), p(-190 * k, 8 * k, 8 * k), p(-300 * k, 0, 26 * k)], 8 * k, coat, 30 * k, lambda t: 1.2 - 0.8 * t)
    for e in (-1, 1):
        ball(w, p(86 * k, 14 * k, 34 * e * k), 13 * k, u, GOLD if coat != GOLD else RUBY, 13 * k, 7 * k)
        limb(w, [p(104 * k, 0, 26 * e * k), p(140 * k, -8 * k, 24 * e * k)], 7 * k, coat, 20 * k)


def shark(w, c, fwd, k):
    p, f, u, s = loose(c, UP, fwd)
    hull(w, c, f, u, [(-190 * k, 8 * k, 6 * k, 0), (-120 * k, 24 * k, 18 * k, 0), (0, 50 * k, 40 * k, 0), (90 * k, 44 * k, 36 * k, 4 * k), (160 * k, 16 * k, 18 * k, 10 * k)], JADE, 38, 13)
    for t in range(3):
        w.plate(p((6 - 13 * t) * k, (62 + 24 * t) * k, 0), s, u, ((66 - 20 * t) * k, 12, 23 * k), RUBY)
        for e in (-1, 1):
            w.plate(p((30 - 18 * t) * k, (-18 - 8 * t) * k, e * (50 + 26 * t) * k), u, s, ((58 - 14 * t) * k, 11, 25 * k), RUBY)
        w.plate(p((-198 - 16 * t) * k, (18 + 25 * t) * k, 0), s, W.unit(u * 1.3 - f), (34 * k, 11, 28 * k), RUBY)
        if t < 2:
            w.plate(p((-196 - 12 * t) * k, (-18 - 22 * t) * k, 0), s, W.unit(-u * 1.3 - f), (30 * k, 11, 25 * k), RUBY)
    for e in (-1, 1):
        ball(w, p(122 * k, 20 * k, 30 * e * k), 9 * k, u, GOLD, 9 * k, 5 * k)


def turtle(w, c, up, fwd, k):
    p, f, u, s = loose(c, up, fwd)
    ball(w, c, 82 * k, u, lambda o: GOLD if o @ u > 0.1 and math.cos(5 * math.atan2(o @ f, o @ s)) > 0.1 else JADE, 34 * k, 11, skip=lambda o: o @ u < -0.25, tall=0.55)
    ball(w, p(116 * k, 8 * k, 0), 27 * k, u, RUBY, 22 * k, 8 * k)
    for a, e in ((50, -1), (50, 1), (-62, -1), (-62, 1)):
        for t in range(3 if a > 0 else 2):
            w.plate(p((a - 26 * t) * k, -8 * k + t * 12 * k, e * (82 + 40 * t) * k), u, W.unit(s * e - f * 0.6), (38 * k, 11, 38 * k), RUBY)


def fish(w):
    """It is only manners."""
    w.part = "shoal"
    rng = np.random.default_rng(6)
    for ring, (tilt, r, team, n) in enumerate(((0.5, 960, RUBY, 66), (-0.7, 1080, JADE, 72), (1.25, 1050, GOLD, 60))):
        q = W.unit(np.array([math.sin(tilt), math.cos(tilt), 0.25]))
        u, v = W.tangent_pair(q)
        for k in range(n):
            f = math.tau * (k + rng.uniform(-0.3, 0.3)) / n
            c = (u * math.cos(f) + v * math.sin(f)) * r + q * rng.uniform(-70, 70)
            go = -u * math.sin(f) + v * math.cos(f)
            if W.unit(c) @ Z > 0.80 or math.hypot(c[0], c[1]) < TUBE + 70 and c[1] > LOW - 30:
                continue
            o = W.unit(c)
            w.plate(c, np.cross(go, o), go, (26, 13, 52), team)
            w.plate(c - go * 40, np.cross(go, o), o, (17, 9, 32), team)


def people(w):
    """All in the same hat, in a line, holding on to a rope."""
    w.part = "small ones"
    for i in range(6):
        z = 660 - 118 * i
        x = 300 + 26 * math.sin(i)
        person(w, np.array([x, LOW + 12, z]), UP, X * 0.9 + UP * 0.2, (JADE, RUBY)[i % 2], W.BLUE, 1.15, arms=((0.9, 1.6), (0.9, 1.4 if i % 3 else -0.2)))
        w.plate(np.array([x, LOW + 126, z]), UP, Z, (40, 14, 40), GOLD)
    w.part = "big one"
    person(w, np.array([-290.0, LOW + 12, 560]), UP, -X * 0.7 + Z * 0.3, RUBY, W.BLUE, 1.9, arms=((0.9, 0.7), (0.9, 0.7)))
    person(w, np.array([-300.0, LOW + 12, 330]), UP, -X, GOLD, JADE, 1.8, arms=((0.8, 1.6), (0.3, -0.6)))


def sand(w):
    w.part = "sand"
    for i in range(14):
        la = -0.34 - 1.20 * (i + 0.5) / 14
        n = max(4, int(math.tau * math.cos(la) * 1110 / 92))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80:
                wave = math.sin(9 * d[0] + 5 * d[2])
                w.plate(d * (1112 + 14 * wave), d, np.cross(UP, d), (86, 14, 86), GOLD if wave < -0.80 else W.BLUE)


def build(w):
    w.part = "ray"
    ray(w, np.array([-480.0, 660, 60]), W.unit(-UP * 0.35 - X * 0.45 + Z), W.unit(X * 0.9 + UP * 0.45), 1.6, RUBY, 0.55)
    w.part = "shark"
    shark(w, np.array([610.0, 640, -60]), W.unit(-X * 0.8 + UP * 0.45 + Z * 0.2), 1.6)
    w.part = "turtle"
    turtle(w, np.array([-860.0, 60, -60]), W.unit(UP - X * 0.5), W.unit(Z + UP * 0.35), 1.5)
    people(w)
    bubble(w)
    fish(w)
    sand(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.2 and min(angle(d, W.unit(Z + X * 0.42 + UP * 0.25)), angle(d, W.unit(Z - X * 0.42 + UP * 0.25))) < 0.20 else JADE if math.cos(9 * math.atan2(d[0], d[2]) + 14 * d[1]) > 0.55 and d[1] < 0.1 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small ones", "big one", "ray", "shark", "turtle", "path", "rib")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Mantas", "cytoplasm": ("Thereshe", "streams"), "sky": "Bringingalamp"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Angelfish", "element": "Mass", "count": 4},
    {"species": "Seahorse", "element": "Time", "count": 2},
    {"species": "Octopus", "element": "Charge", "count": 4},
    {"species": "Starfish", "element": "Space", "count": 3},
    {"species": "Eel", "element": "Mass", "count": 3},
]
HIVES = []
