"""A hall under a city, as long as two football pitches, with fifty-nine great pillars and nothing in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "incaseitrains"
SEED = 3259
NAME = "It Is for If It Rains"
DESCRIPTION = "Nobody goes there. There is a door in a football field, and there are a hundred and sixteen steps, and then there is this. It is as high as a church, and it goes back and back, and the pillars are as big as buses. There is not a chair in it. A lady came to clean, and she asked what they worshipped. It is a drain. When it rains, and I mean when it really rains, when the rivers get up and come and look in at the windows, they open a gate, and all of it comes down here instead. It fills up to that line. It can take a swimming pool every three seconds. The people upstairs have their tea, and somebody says that it is stopping. In between it just stands there. They sweep it. They have put the lights on, for some reason. It has been waiting since June, and it is quite dry, and it is ever so proud."
ORIGIN = {
    "maker": "a flat city, five rivers, and somebody who wrote down a very large number",
    "today": "the kindest things that are built for us are often ones that we shall never see",
    "needs": "rows and rows of huge square pillars with rounded ends going away into the dark, stripes on them for how high the water came, a flat roof of beams, thin water on the floor with the pillars upside down in it",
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

TOP, LOW = 560.0, -560.0


def pillar(w, x, z, i):
    """As big as buses."""
    c = np.array([x, 0.0, z])
    lo = -math.sqrt(max(0, 1130 ** 2 - x * x - z * z))
    w.part = "pillar"
    half, long = 40.0, 92.0
    shape = [(half, -long), (half, long), (half * 0.55, long + 34), (-half * 0.55, long + 34), (-half, long), (-half, -long), (-half * 0.55, -long - 34), (half * 0.55, -long - 34)]
    courses = 15
    for j in range(courses):
        y = LOW + 34 + (TOP - LOW - 40) / courses * (j + 0.35)
        if np.linalg.norm(c + UP * y) > 1140 or np.linalg.norm(c + UP * y) < 520:
            continue
        team = JADE if j == 5 else RUBY if j in (0,) else GOLD if j == courses - 1 else W.BLUE
        flare = 1.0 + (0.22 if j in (0, courses - 1) else 0)
        for a in range(8):
            p, q = np.array(shape[a]) * flare, np.array(shape[(a + 1) % 8]) * flare
            m = (p + q) / 2
            o = W.unit(np.array([q[1] - p[1], 0, -(q[0] - p[0])]))
            o = o if o @ np.array([m[0], 0, m[1]]) > 0 else -o
            d = np.linalg.norm(q - p)
            for s in ((-0.25, 0.25) if d > 100 else (0,)):
                r = m + (q - p) * s
                w.plate(c + np.array([r[0], y, r[1]]), o, UP, (d * (0.48 if d > 100 else 0.93), 14, (TOP - LOW - 40) / courses * 0.94), team)


def rows(w):
    i = 0
    for x in (-780, -480, 480, 780, -180, 180):
        for z in range(-880, 700, 290):
            z += 40
            if math.hypot(x, z) < 1010 and not (abs(x) < 200 and abs(z) < 560) and not (abs(x) < 200 and z > 0):
                pillar(w, float(x), float(z), i)
                i += 1


def shell(w):
    w.part = "beam"
    for y, team in ((TOP + 60, RUBY),):
        for z in range(-1000, 800, 145):
            for x in range(-900, 901, 94):
                p = np.array([x, y, z])
                if np.linalg.norm(p) < 1140 and W.unit(p) @ Z < 0.80:
                    w.plate(p, Z, X, (62, 26, 90), GOLD if (z // 145) % 2 else W.BLUE)
    w.part = "roof"
    for x in range(-940, 941, 94):
        for z in range(-940, 800, 94):
            p = np.array([x, TOP + 104, z])
            if np.linalg.norm(p) < 1160:
                w.plate(p, UP, X, (88, 12, 88), W.BLUE)
    w.part = "water"                                            # with the pillars upside down in it
    for x in range(-980, 981, 78):
        for z in range(-980, 860, 92):
            p = np.array([x, LOW + 5 * math.sin(z / 90 + x / 200), z + 46 * ((x // 78) % 2)])
            if np.linalg.norm(p) < 1150 and W.unit(p) @ Z < 0.82:
                near = min(abs(abs(x) - a) for a in (180, 480, 780))
                w.plate(p, UP, Z, (74, 10, 86), JADE if near < 39 and (z // 92) % 3 else W.BLUE)
    w.part = "side"
    for e in (-1, 1):
        for y in range(int(LOW) + 60, int(TOP) + 40, 100):
            for z in range(-700, 560, 100):
                p = np.array([e * 930.0, y, z])
                if np.linalg.norm(p) < 1155:
                    w.plate(p, X, Z, (94, 13, 94), JADE if y == int(LOW) + 360 else W.BLUE)
    for x in range(-560, 561, 100):
        for y in range(int(LOW) + 60, int(TOP) + 40, 100):
            p = np.array([x, y, -985.0])
            if np.linalg.norm(p) < 1155:
                w.plate(p, Z, X, (94, 13, 94), JADE if y == int(LOW) + 360 else (RUBY if math.hypot(x, y + 60) < 210 else W.BLUE))


def sweeper(w):
    """They sweep it."""
    for x, z, coat, look in ((330, 640, GOLD, 1), (-330, 520, JADE, -1), (620, 160, RUBY, 1)):
        c = np.array([x, LOW + 12.0, z])
        w.part = "sweeper"
        person(w, c, UP, W.unit(Z * 0.6 - X * look), coat, k=1.5, arms=((0.9, -0.2), (0.9, 0.3)))
        w.part = "broom"
        a = W.unit(Z * 0.6 - X * look)
        limb(w, [c + a * 46 + UP * 130, c + a * 86 + UP * 14], 6, GOLD, 24)
        w.plate(c + a * 92 + UP * 12, UP, np.cross(UP, a), (20, 18, 64), RUBY)


def build(w):
    sweeper(w)
    rows(w)
    shell(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if abs(d[1] + 0.12) < 0.05 else GOLD if d[1] > 0.90 else RUBY if d[1] < -0.55 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        w.sow(np.array([(-1) ** k * (330.0 + 300 * (k % 4 // 2)), LOW + 8, -640 + 90 * (k // 2)]), UP, (W.WATER, W.LEDGE)[(k // 2) % 2])
    Q.first(w, "sweeper", "broom", "pillar")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Brollies", "cytoplasm": ("Downpour", "layers"), "sky": "Raindrop"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Crane", "element": "Mass", "count": 4},
    {"species": "Koi", "element": "Time", "count": 2},
    {"species": "Heron", "element": "Charge", "count": 4},
    {"species": "TreeFrog", "element": "Space", "count": 4},
    {"species": "Mouse", "element": "Mass", "count": 3},
]
HIVES = []
