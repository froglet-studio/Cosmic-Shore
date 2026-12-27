"""A cave under the sea with a sandy floor, where the sharks go when nobody is looking."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, angle, line

KEY = "supposedtoswim"
SEED = 3623
NAME = "They Are Not Supposed to Be Able to Lie Down"
DESCRIPTION = "Everybody knows about sharks. If a shark stops swimming then it cannot breathe, and that is that. It is in all the books. And then a man who was after lobsters put his head in here, and there were nine of them, flat out on the sand. They were not dead. They looked at him. They just did not get up. It is something about the water. There is a little spring of fresh water that bubbles up in the floor, and it tickles, and it loosens the things that bite you, and the small fish come and pick them off. They lie there with their chins on the sand and their mouths a bit open. The core is the big one. She cannot shut her eyes, because she has not got the bits for it, so she has asked everybody to just pretend."
ORIGIN = {
    "maker": "a warm sea, a cold spring, and nobody to tell",
    "today": "there is somebody in every book who would like to have a lie down",
    "needs": "long fat sharks lying nose to tail on ledges of sand, rows of teeth in a big sleepy face, small striped fish picking at them, bubbles coming up in strings, and the light coming in at the mouth of the cave",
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


def shark(w, c, fwd, k, team, bend=0.0, up=UP):
    """Flat out on the sand."""
    p, f, u, s = loose(c, up, fwd)
    way = [(-190, 26, -70 * bend), (-120, 24, -26 * bend), (-40, 26, 0), (50, 28, 0), (120, 25, 8 * bend), (168, 21, 18 * bend)]
    w.part = "shark"
    limb(w, [p(a * k, b * k, z * k) for a, b, z in way], 38 * k, team, 30 * k, lambda t: 0.26 + 0.98 * math.sin(math.pi * min(1.0, 0.10 + 0.85 * t)) ** 0.8)
    w.part = "fin"
    w.plate(p(4 * k, 116 * k), s, W.unit(u - f * 0.55), (44 * k, 10, 76 * k), team)
    for e in (-1, 1):
        w.plate(p(26 * k, 10 * k, 108 * k * e), W.unit(u + s * 0.12 * e), W.unit(s * e - f * 0.62), (42 * k, 9, 86 * k), team)
    t0 = p(-206 * k, 28 * k, -80 * k * bend)
    w.plate(t0 + (u * 44 - f * 26) * k, s, W.unit(u - f * 0.55), (30 * k, 9, 92 * k), team)
    w.plate(t0 + (-u * 6 - f * 14) * k, s, W.unit(-u * 0.5 - f), (22 * k, 9, 40 * k), team)
    w.part = "gill"
    for e in (-1, 1):
        for j in range(4):
            w.plate(p((92 - 13 * j) * k, 28 * k, 54 * k * e), s * e, u, (6 * k, 8, 30 * k), GOLD if team != GOLD else RUBY)
        w.ring(p(140 * k, 38 * k, 45 * k * e), s * e, 8 * k, 9, 8, 6, GOLD if team != GOLD else JADE, face="axis")


def shelf(w, c, wide, deep, fwd):
    f = W.unit(fwd)
    s = np.cross(UP, f)
    m, n = int(wide / 74), int(deep / 74)
    for i in range(m):
        for j in range(n):
            q = c + f * ((i + 0.5) / m - 0.5) * wide + s * ((j + 0.5) / n - 0.5) * deep
            if ((i + 0.5) / m * 2 - 1) ** 2 + ((j + 0.5) / n * 2 - 1) ** 2 < 1.12 and np.linalg.norm(q) < 1130:
                w.plate(q, UP, f, (deep / n * 0.93, 14, wide / m * 0.93), W.BLUE)


def she(w):
    """She cannot shut her eyes, because she has not got the bits for it."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.52 * e, 0.24, ((13, W.BLUE, 18), (38, GOLD, 24), (64, RUBY, 20)), lid=0.42, colour=RUBY)
        for j in range(5):
            arc(w, FACE, UP, [((0.98 + 0.12 * j) * e, 0.26), ((1.02 + 0.12 * j) * e, 0.02), ((0.98 + 0.12 * j) * e, -0.24)], 17, 18, RUBY)
        p, o = spot(FACE, 0.13 * e, 0.10, 478)
        w.plate(p, o, W.unit(UP + X * 0.6 * e), (17, 16, 44), RUBY)
    mouth = lambda t: (0.66 * t, -0.24 - 0.20 * (abs(t) ** 2.2) + 0.03)
    w.part = "tooth"
    for k in range(15):
        t = -0.94 + 1.88 * k / 14
        x, y = mouth(t)
        for m, dy in ((1, -0.052), (-1, -0.150)):
            p, o = spot(FACE, x, y + dy, 482)
            for g, ww in ((0.0, 34), (1.0, 17)):
                w.plate(p - UP * m * 21 * g, o, UP, (ww, 14, 19), GOLD)
    w.part = "lip"
    arc(w, FACE, UP, [mouth(t) for t in np.linspace(-1.05, 1.05, 11)], 22, 22, RUBY)
    arc(w, FACE, UP, [(mouth(t)[0], mouth(t)[1] - 0.215) for t in np.linspace(-1.0, 1.0, 11)], 22, 22, RUBY)
    w.part = "back"
    fin = W.unit(UP - FACE * 0.25)
    for j in range(5):
        w.plate(fin * (478 + 38 * j) - FACE * 22 * j, X, W.unit(-FACE), (34, 18, 176 - 32 * j), JADE)


def build(w):
    she(w)
    beds = ((-690, -300, 330, X * 0.35 + Z, 2.0, RUBY, 0.5), (700, -320, 300, -X * 0.35 + Z, 2.0, JADE, -0.5), (-800, 170, 60, Z + X * 0.1, 1.9, GOLD, 0.3), (810, 190, 40, Z - X * 0.1, 1.9, RUBY, -0.3),
            (-430, -60, -800, X, 1.8, JADE, 0.4), (470, 60, -790, -X, 1.8, GOLD, 0.4), (0, -720, -330, X, 2.0, RUBY, -0.4), (-560, 560, -300, X * 0.5 + Z, 1.7, JADE, 0.4), (600, 560, -260, -X * 0.5 + Z, 1.7, GOLD, -0.3), (0, -760, 330, X, 1.8, JADE, 0.3))
    for x, y, z, f, k, team, bend in beds:
        shark(w, np.array([x, y, z], float), W.unit(f), k, team, bend)
        w.part = "sand"
        shelf(w, np.array([x, y - 24.0, z]), 400 * k, 260, f)
    w.part = "cleaner"
    r = np.random.default_rng(17)
    for x, y, z, f, k, *_ in beds:
        for j in range(7):
            c = np.array([x, y, z]) + r.uniform(-1, 1, 3) * np.array([190, 34, 190]) + UP * 112
            t = W.unit(r.normal(0, 1, 3) * np.array([1, 0.2, 1]))
            if 540 < np.linalg.norm(c) < 1080:
                for a, team in ((-17, GOLD), (0, RUBY), (17, GOLD)):
                    w.plate(c + t * a, np.cross(UP, t), UP, (13, 9, 26 - abs(a) * 0.5), team)
    w.part = "bubble"
    for k in range(16):
        d = at(-0.9 + 0.14 * (k % 5), math.tau * k / 16 + 0.2)
        c = d * 760
        if d @ Z > 0.7:
            continue
        for j in range(9):
            q = c + UP * 66 * j + X * 15 * math.sin(1.7 * j + k)
            if 500 < np.linalg.norm(q) < 1090:
                w.ring(q, W.unit(Z + X * 0.2 * (k % 3 - 1)), 8 + 2.0 * j, 9, 8, 7, W.BLUE if k % 3 else JADE, fill=0.84)
    w.part = "ground"
    courses(w, lambda d, i, k: GOLD if i % 3 == 2 and k % 3 == 0 else W.BLUE, lo=-math.pi / 2, hi=-0.62, base=1080, tall=80, wide=88, bump=lambda d: 14 * math.sin(16 * d[0] + 5 * d[2]))
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.60, hi=math.pi / 2, base=1130, tall=90, wide=98, hole=lambda d: angle(d, W.unit(np.array([0.1, 0.62, -0.78]))) < 0.36, bump=lambda d: 22 * (math.sin(5 * d[0] + 3 * d[1]) > 0.2))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: JADE if d[1] > 0.55 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "tooth", "lip", "back", "gill", "shark", "fin", "cleaner")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Secretbase", "cytoplasm": ("Coastguard", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Crayfish", "element": "Mass", "count": 4},
    {"species": "Eel", "element": "Time", "count": 3},
    {"species": "Seahorse", "element": "Charge", "count": 2},
    {"species": "Starfish", "element": "Space", "count": 3},
]
HIVES = []
