"""Threads pulled tight across a cave, every one of them straight, that make curves between them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor

KEY = "notonebent"
SEED = 2267
NAME = "Not One of Them Is Bent"
DESCRIPTION = "Look at the waist on it. Look at how it comes in, and goes out again, like a vase, or somebody in a very good dress. Now go up close, and put your cheek against it, and look along. It is a thread. It is perfectly straight. So is the next one. There is a hoop at the back of the cave, and there is a hoop at the front, and somebody has tied threads from one to the other, and pulled them tight, and that is every single thing that there is in here. She did not tie them straight across. That was the only trick. Each one goes to somebody else's place, a little way round. There is no curve anywhere. They have all looked for it. It is not on any of the threads, and if you take the threads away then it is gone. The core is in the middle of it, and is certain that it is in something round."
ORIGIN = {
    "maker": "two hoops, and thread, and one small unkindness",
    "today": "a curve can be made by things that would not know one if they saw one",
    "needs": "hundreds of straight threads between hoops, crossing over one another to make waists and saddles round the core",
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


SETS = (                                                        # front hoop, back hoop, how far round, how many, team, thickness
    ((330, 960), (-700, 700), 1.55, 48, RUBY, 13),
    ((330, 960), (-700, 700), -1.55, 48, GOLD, 13),
    ((-60, 1120), (-960, 470), 1.25, 40, JADE, 11),
    ((-60, 1120), (-960, 470), -1.25, 40, W.BLUE, 11),
    ((700, 720), (-60, 1120), 0.95, 40, W.BLUE, 13),
    ((700, 720), (-60, 1120), -0.95, 40, JADE, 13),
)


def hoop(w, z, r, team, wide=34):
    many = int(math.tau * r / 74)
    for i in range(many):
        g = math.tau * i / many
        o = X * math.cos(g) + UP * math.sin(g)
        w.plate(Z * z + o * r, o, np.cross(Z, o), (wide, wide, math.tau * r / many * 0.96), team)


def threads(w):
    """Each one goes to somebody else's place, a little way round."""
    w.part = "hoop"
    for (z, r), team in (((330, 976), GOLD), ((-700, 716), RUBY), ((-60, 1140), JADE), ((-960, 486), JADE), ((700, 738), W.BLUE)):
        hoop(w, z, r, team)
    for (z1, r1), (z2, r2), round_, many, team, thick in SETS:
        for i in range(many):
            g = math.tau * (i + (0.5 if round_ < 0 else 0)) / many
            a = Z * z1 + (X * math.cos(g) + UP * math.sin(g)) * r1
            b = Z * z2 + (X * math.cos(g + round_) + UP * math.sin(g + round_)) * r2
            v = b - a
            long = np.linalg.norm(v)
            v = v / long
            n = int(long / 96)
            w.part = "thread"
            for k in range(1, n - 1):
                p = a + v * long * (k + 0.5) / n
                if np.linalg.norm(p) < 500:
                    continue
                w.plate(p, W.unit(np.cross(v, np.cross(p, v))), v, (thick, thick, long / n * 0.97), team)


def reel(w):
    """It is certain that it is in something round."""
    w.part = "reel"
    for k in range(9):
        n = W.unit(UP * math.cos(0.35 * k) + X * math.sin(0.35 * k) * math.cos(k * 1.9) + Z * math.sin(0.35 * k) * math.sin(k * 1.9))
        b = W.unit(np.cross(n, X + Z * 0.2))
        c = np.cross(n, b)
        for i in range(56):
            g = math.tau * i / 56
            o = b * math.cos(g) + c * math.sin(g)
            w.plate(o * (474 + 7 * k), o, np.cross(n, o), (22, 12, 50), (GOLD, RUBY, JADE)[k % 3])


def build(w):
    reel(w)
    threads(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "reel", "hoop", "thread")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Potholers", "cytoplasm": ("Haberdashery", "streams"), "sky": "Nave"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Weaver", "element": "Mass", "count": 4},
    {"species": "Swift", "element": "Time", "count": 4},
    {"species": "Sloth", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
    {"species": "Hummingbird", "element": "Mass", "count": 3},
]
HIVES = []
