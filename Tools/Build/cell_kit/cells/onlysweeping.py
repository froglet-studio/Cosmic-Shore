"""A small dry room in a cliff at the edge of a desert, that was bricked up for nine hundred years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onlysweeping"
SEED = 3559
NAME = "He Was Only Sweeping Up"
DESCRIPTION = "There was a monk who thought that somebody ought to look after the place. Nobody had asked him. There were five hundred caves in the cliff, with paintings in them, and they were full of sand, and he had a broom. He did one, and then he did the next one. In the eleventh year, or it may have been the second, he was doing number sixteen, and there was a crack in the wall, and he put his straw in it to see how deep it went, and it went in the whole way. There was a door behind the paint. There was a room behind the door. It had fifty thousand scrolls in it, right up to the roof, and there was just about space for him to stand. There are prayers, and sums, and a letter to say sorry for being so drunk at the party. The core is the one that rolled out. He has gone to get somebody. He has taken the broom."
ORIGIN = {
    "maker": "a dry wind, a careful person, and a wall",
    "today": "if you keep on sweeping then you get to the end of the sand",
    "needs": "scrolls piled on their sides from the floor to the roof, hundreds of round ends in bundles of colour, one of them come undone right round the room with writing on it, a great flower painted on the roof, and a man with a broom",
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


def scrolls(w):
    """There were fifty thousand, right up to the roof."""
    rows = 15
    for i in range(rows):
        la = -0.62 + 0.0925 * i
        n = int(math.tau * math.cos(la) * 1050 / 118)
        for k in range(n):
            lo = math.tau * (k + 0.5 * (i % 2)) / n
            d = at(la, lo)
            if d @ Z > 0.72:
                continue
            w.part = "scroll"
            tone = math.sin(3.0 * lo + 1.2) + math.sin(5.0 * la + 2.0 * lo) + 0.5 * math.sin(7 * lo)
            team = JADE if tone > 0.75 else RUBY if tone < -0.75 else GOLD if abs(tone) < 0.22 else W.BLUE
            deep = 26 * ((i * 7 + k * 5) % 3)
            c = d * (1078 - deep)
            w.ring(c, d, 46, 78, 10, 9, team, fill=0.90)
            w.part = "end"
            w.ring(c - d * 24, d, 19, 40, 10, 5, team if team != W.BLUE else W.BLUE, fill=0.86)


def undone(w):
    """The core is the one that rolled out."""
    w.part = "paper"
    way = []
    for t in np.linspace(0, 1, 90):
        lo = 1.95 + 4.6 * t
        way.append(at(-0.66 + 0.16 * math.sin(3.1 * lo) + 0.32 * t, lo) * (560 + 250 * t))
    p = W.resample(way, 58)
    r = np.random.default_rng(8)
    for i in range(1, len(p) - 1):
        t = W.unit(p[i + 1] - p[i - 1])
        n = W.unit(UP - t * (UP @ t))
        n = W.unit(n + W.unit(-p[i]) * 0.5)
        n = W.unit(n - t * (n @ t))
        s = np.cross(n, t)
        w.part = "paper"
        w.plate(p[i], n, t, (168, 10, 54), W.BLUE)
        w.part = "writing"
        for j in range(-2, 3):
            if r.random() < 0.80:
                g = r.uniform(-0.9, 0.9)
                w.plate(p[i] + n * 15 + s * j * 30, n, W.unit(t * math.cos(g) + s * math.sin(g)), (9, 8, 25), (RUBY, JADE)[int(i // 9) % 2])


def flower(w):
    """With paintings in them."""
    w.part = "flower"
    for j, (a, n, long, wide, team) in enumerate(((0.16, 8, 120, 74, GOLD), (0.31, 14, 130, 90, RUBY), (0.46, 20, 120, 88, JADE), (0.60, 26, 110, 84, GOLD))):
        for k in range(n):
            lo = math.tau * (k + 0.5 * (j % 2)) / n
            d = at(math.pi / 2 - a, lo)
            if d @ Z > 0.76:
                continue
            o = W.unit(d - UP * (d @ UP))
            o = W.unit(o - d * (o @ d))
            s = np.cross(d, o)
            for e in (-1, 1):
                w.plate(d * 1096 + s * wide * 0.21 * e, d, W.unit(o - s * 0.26 * e), (wide * 0.30, 12, long * 0.86), team)
    w.ring(UP * 1096, UP, 48, 60, 14, 9, RUBY, face="axis")


def sweeper(w):
    """He had a broom."""
    w.part = "monk"
    c = np.array([-335.0, -640, 600])
    f = W.unit(X * 0.9 + Z * 0.45)
    person(w, c, UP, f, GOLD, GOLD, 2.5, ((0.9, -0.2), (0.7, -0.7)))
    w.part = "broom"
    a, b = c + f * 58 + UP * 235, c + f * 165 + UP * 18
    w.rod([a, b], 13, 13, 46, JADE, normal=Z)
    go = W.unit(b - a)
    s = np.cross(go, W.unit(np.cross(go, UP)))
    for k in range(-3, 4):
        w.rod([b + s * 6 * k, b + go * 70 + s * 19 * k], 14, 13, 34, RUBY, normal=Z)


def build(w):
    sweeper(w)
    undone(w)
    scrolls(w)
    flower(w)
    w.part = "sand"
    courses(w, lambda d, i, k: W.BLUE, lo=-math.pi / 2, hi=-0.70, base=1090, tall=86, wide=92, bump=lambda d: 26 * math.sin(9 * d[0] + 4 * d[2]))
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=0.74, hi=math.pi / 2, base=1130, tall=92, wide=96)
    w.part = "floor"
    turn = lambda d: math.acos(max(-1.0, min(1.0, float(d @ FACE))))
    floor(w, FACE, FLOOR, lambda d: (GOLD if int(turn(d) / 0.15) % 2 == 0 else None) if turn(d) < 1.05 else RUBY if 1.55 < turn(d) < 1.85 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "monk", "broom", "writing", "paper", "flower", "scroll", "end")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Baobab", "cytoplasm": ("Bakery", "layers"), "sky": "Sunburst"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
