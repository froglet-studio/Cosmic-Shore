"""A long low shed with no windows, where the rhubarb is grown in the dark and picked by candles."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "youcanhearit"
SEED = 3413
NAME = "You Can Hear It Growing"
DESCRIPTION = "Shut the door behind you, quick. It must not find out. As far as it knows it is still the middle of the night, and it has been for five weeks, and it is warm, and it would like to know what is going on. So it is standing up as fast as it can to have a look. That is how you get it so long, and so pink. If it saw the sun then it would stop and put out a big green leaf and be sensible. They pick it by candles. Nobody talks much. If you hold your breath there is a noise, all over the shed, a small sort of pop and a creak, and that is it growing. It is coming out of its coats. The core is a very old root, who has done this before. It knows perfectly well what they are up to. It has decided not to tell the young ones, because they are so excited."
ORIGIN = {
    "maker": "a cold field, a warm shed, and somebody who tells lies to vegetables",
    "today": "in the dark a thing will reach a very long way for a light",
    "needs": "rows and rows of thin bent pink stalks with small crumpled yellow leaves, coming up out of the floor of a long low shed, candles on spikes between the rows, planks overhead, and two people with an armful each",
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

LOW, ROOF, SIDE = -490.0, 520.0, 700.0


def stalk(w, foot, tall, r, turn):
    """It would like to know what is going on."""
    o = X * math.cos(turn) + Z * math.sin(turn)
    s = np.cross(UP, o)
    lean = r.uniform(0.05, 0.35)
    pts = [foot + UP * tall * t + o * tall * lean * math.sin(t * 2.2) for t in (0, 0.33, 0.66, 1.0)]
    w.part = "stalk"
    w.rod(pts, 19, 15, 52, RUBY, normal=s)
    top = pts[-1]
    up = W.unit(pts[-1] - pts[-2])
    w.part = "leaf"
    for e, h in ((-1, 12), (1, 12), (0, 34)):
        w.plate(top + up * h + s * 15 * e, W.unit(o + s * e * 0.7), W.unit(up + s * e * 0.5), (24, 11, 40), GOLD)


def rows(w):
    r = np.random.default_rng(8)
    for i, x in enumerate(range(-560, 561, 112)):
        if abs(x) < 60:
            continue
        for z in range(-900, 760, 104):
            foot = np.array([x + r.uniform(-14, 14), LOW + 14, z + 52 * (i % 2) + r.uniform(-14, 14)])
            if np.linalg.norm(foot) > 1060 or W.unit(foot) @ Z > 0.80:
                continue
            w.part = "crown"
            ball(w, foot + UP * 4, 24, UP, W.BLUE, 24, 10, skip=lambda o: o[1] < -0.2, tall=0.7)
            for k in range(3):
                stalk(w, foot + UP * 16, r.uniform(110, 235), r, k * 2.1 + r.uniform(0, 1))


def candles(w):
    """They pick it by candles."""
    for i, (x, z) in enumerate(((-56, 640), (56, 420), (-56, 200), (-392, 520), (392, 560), (-392, 40), (392, 60), (-392, -440), (392, -420), (0, -640))):
        p = np.array([x, LOW + 10, z + 0.0])
        w.part = "spike"
        w.rod([p, p + UP * 150], 10, 10, 52, W.BLUE, normal=X)
        w.ring(p + UP * 156, UP, 26, 26, 10, 8, JADE, face="axis")
        w.part = "candle"
        limb(w, [p + UP * 164, p + UP * 222], 14, W.BLUE, 28)
        w.part = "flame"
        ball(w, p + UP * 256, 17, UP, JADE, 15, 9, tall=1.8)


def shed(w):
    for ix in range(-8, 9):
        for z in range(-960, 800, 112):
            zz = z + 56 * (ix % 2)
            for y, part, thick in ((LOW, "earth", 16), (ROOF + 120 - abs(ix) * 17, "roof", 14)):
                p = np.array([ix * 88.0, y, zz])
                if np.linalg.norm(p) < 1120 and W.unit(p) @ Z < 0.82:
                    w.part = part
                    n = UP if part == "earth" else W.unit(UP + X * 0.2 * np.sign(ix))
                    w.plate(p, n, Z, (82, thick, 104), W.BLUE if part == "earth" or (ix + z // 112) % 9 else JADE)
    for e in (-1, 1):
        for z in range(-880, 800, 88):
            for y in range(9):
                p = np.array([e * (SIDE + 22), LOW + 60 + 112 * y, z + 0.0])
                if np.linalg.norm(p) < 1120 and W.unit(p) @ Z < 0.82:
                    w.part = "plank"
                    w.plate(p, X * e, UP, (82, 14, 104), W.BLUE if (z // 88 + y // 3) % 7 else GOLD)
        for z in range(-760, 760, 300):
            p = np.array([e * (SIDE - 10), 0, z + 0.0])
            w.part = "post"
            q = [p + UP * y for y in np.linspace(LOW + 10, ROOF - 20, 11)]
            if np.linalg.norm(q[-1]) < 1120:
                w.rod(q, 34, 34, 92, JADE, normal=X)
    w.part = "beam"
    for z in range(-760, 700, 300):
        for e in (-1, 1):
            w.rod([np.array([e * (SIDE - 20), ROOF - 30, z + 0.0]), np.array([e * 30.0, ROOF + 96, z + 0.0])], 28, 28, 90, JADE, normal=Z)


def pickers(w):
    w.part = "person"
    for x, z, turn, coat in ((-190, 560, 0.4, JADE), (180, 330, -0.5, JADE)):
        p, f, u, s = loose(np.array([x, LOW + 14, z]), UP, Z * 0.8 + X * turn)
        person(w, p(0, 0), UP, f, coat, W.BLUE, 2.3, arms=((0.8, 0.0), (0.8, 0.0)))
        w.part = "armful"
        for k in range(5):
            w.rod([p(58, 118 + 9 * k, -84 + 6 * k), p(62, 126 + 9 * k, 84 + 6 * k)], 13, 11, 56, RUBY, normal=f)
            w.plate(p(62, 128 + 9 * k, 104 + 6 * k), f, s, (15, 10, 30), GOLD)
        w.part = "person"


def build(w):
    pickers(w)
    candles(w)
    rows(w)
    shed(w)
    w.part = "eyes"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.12, ((22, RUBY, 42), (60, W.BLUE, 34), (88, GOLD, 24)), lid=0.42, colour=JADE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d[1] > 0.55 else JADE if math.sin(26 * d[1] + 2 * math.sin(4 * math.atan2(d[0], d[2]))) > 0.80 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "person", "armful", "eyes", "flame", "leaf", "stalk")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Hauntedhouse", "cytoplasm": ("Afterlightsout", "layers"), "sky": "Murk"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Centipede", "element": "Mass", "count": 2},
]
HIVES = []
