"""The inside of something about as big as a peanut."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "onethread"
SEED = 3881
NAME = "It Is All One Piece of String"
DESCRIPTION = "He ate for a month, and it was only the one kind of leaf, and he ate so loudly that it sounded like rain. Then one morning he stopped. He held up his head and he moved it from side to side. He is making an eight. That is all that he does. He makes an eight, and then he moves along a bit and makes another eight, and it is thinner than a hair, and it comes out of his chin. He does that for three days. He does not stop for anything. When he has finished, there is a small white room with him in it, and there is no door. It is all one piece. It is a mile long, and there is not one knot in it. The core is what he is going to be. It has not got its eyes open yet. It is very quiet in here. It is the nicest room that it has ever been in, and it does not know yet how you get out."
ORIGIN = {
    "maker": "one kind of leaf, and three days of nodding",
    "today": "if you say the same small thing often enough then you can live in it",
    "needs": "a small rounded white room with every wall wound with one long thread in figures of eight, layer over layer, picked out in three colours, a fat ringed worm rearing up with the thread coming out of its chin, mulberry leaves with bites out of them, and a sleeping moth for a core",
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


def eights(w):
    """He makes an eight, and then he moves along a bit."""
    w.part = "thread"
    rows = (-1.12, -0.72, -0.30, 0.12, 0.54, 0.96)
    n = 0
    for j, la in enumerate(rows):
        m = max(5, int(round(11 * math.cos(la))))
        for k in range(m):
            lo = math.tau * (k + 0.5 * (j % 2)) / m
            d = at(la, lo)
            if d @ Z > 0.80:
                continue
            s = np.cross(UP, d)
            s = W.unit(s)
            v = np.cross(d, s)
            team = (JADE, RUBY, GOLD)[(j + k) % 3]
            for lay in range(2):
                g = 0.62 if lay else -0.62
                a, b = s * math.cos(g) + v * math.sin(g), v * math.cos(g) - s * math.sin(g)
                big, small = 0.355, 0.150
                pts = [W.unit(d + a * big * math.sin(t) + b * small * math.sin(2 * t)) * (1072 - 38 * lay) for t in np.linspace(0, math.tau, 41)]
                pts = [p for p in pts if W.unit(p) @ Z < 0.86]
                if len(pts) > 6:
                    w.rod(pts, 25, 13, 62, team if lay else W.BLUE, normal=lambda q: W.unit(q))
            n += 1


def strands(w):
    """It is thinner than a hair."""
    w.part = "strand"
    for k in range(20):
        a = at(0.9 * math.sin(2.4 * k), 2.399 * k)
        b = at(0.9 * math.sin(2.4 * k + 1.2), 2.399 * k + 1.0)
        if a @ Z > 0.7 or b @ Z > 0.7:
            continue
        pts = [W.unit(a + (b - a) * t) * (1040 - 330 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 15)]
        w.rod(pts, 15, 11, 66, (GOLD, JADE, RUBY)[k % 3], normal=lambda q: W.unit(q))


def worm(w, e, k, lo0, team, spot_):
    """He is making an eight."""
    path = []
    for t in np.linspace(0, 1, 12):
        a = lo0 + e * 0.90 * t
        path.append(at(-0.52 + 0.90 * max(0.0, t - 0.42) ** 1.35 * 1.6, a) * (830 - 120 * max(0.0, t - 0.5)))
    w.part = "worm"
    for i in range(len(path) - 1):
        c = (path[i] + path[i + 1]) / 2
        f = W.unit(path[i + 1] - path[i])
        r = (62 + 10 * math.sin(math.pi * i / 10)) * k
        L = float(np.linalg.norm(path[i + 1] - path[i]))
        for q in (-0.25, 0.25):
            w.ring(c + f * L * q, f, r * (1.0 if q > 0 else 0.94), L * 0.46, 15, max(9, int(r * 0.19)), team if i % 2 else W.BLUE)
        if i < 7:
            o = W.unit(c)
            down = W.unit(-UP - f * (-UP @ f))
            side = np.cross(f, down)
            for g in (-1, 1):
                w.plate(c + down * (r + 14) + side * 26 * k * g, down, f, (22 * k, 30, 24 * k), spot_)
    h = path[-1] + W.unit(path[-1] - path[-2]) * 40 * k
    f = W.unit(path[-1] - path[-2])
    ball(w, h, 74 * k, UP, spot_, 34, 14)
    look = W.unit(Z * 0.9 - W.unit(h) * 0.3 + f * 0.3)
    up = W.unit(UP - look * (UP @ look))
    s = np.cross(up, look)
    w.part = "worm_eye"
    for g in (-1, 1):
        w.plate(h + (look * 0.86 + s * 0.42 * g + up * 0.30) * 82 * k, W.unit(look + s * 0.4 * g), up, (24 * k, 14, 28 * k), W.BLUE)
    w.part = "chin"
    a = h + (look * 0.8 - up * 0.45) * 80 * k
    pts = [a + s * 130 * math.sin(t) * (0.35 + t / 9) + up * 60 * math.sin(2 * t) + look * 9 * t - up * 6 * t for t in np.linspace(0, 8.5, 40)]
    pts = [p for p in pts if 560 < np.linalg.norm(p) < 1100]
    w.rod(pts, 15, 11, 42, GOLD if spot_ != GOLD else RUBY, normal=look)


def leaf(w, d, k, team, turn):
    """It was only the one kind of leaf."""
    a, b = W.tangent_pair(d)
    a, b = a * math.cos(turn) + b * math.sin(turn), b * math.cos(turn) - a * math.sin(turn)
    c = d * 930
    w.part = "leaf"
    for i in range(7):
        t = (i + 0.5) / 7
        half = 100 * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.8 * k
        for q in range(-2, 3):
            if abs(q) == 2 and i in (2, 5) or (q == 1 and i == 3) or (q == -2 and i == 4):
                continue                                         # and the bites
            w.plate(c + a * (t - 0.5) * 270 * k + b * q * half * 0.44, W.unit(d + b * 0.10 * q), a, (half * 0.41, 12, 36 * k), team)
    w.rod([c - a * 135 * k, c - a * 210 * k + b * 18], 15, 13, 40, GOLD, normal=d)


def moth(w):
    """What he is going to be."""
    w.part = "wing"
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        for j, (r, team) in enumerate(((0.16, RUBY), (0.38, GOLD), (0.60, RUBY), (0.82, JADE))):
            n = max(2, int(640 * r / 68))
            for k in range(n):
                a = -1.25 + 1.55 * (k + 0.5) / n
                p, o = spot(FACE, e * (0.36 + r * math.cos(a) * 0.86), -0.02 + r * math.sin(a) * 0.86, 480)
                v = W.unit(np.cross(o, UP) * e)
                w.plate(p, o, W.unit(s * math.cos(a) * e + UP * math.sin(a)), (62, 15, 72), team)
    w.part = "antenna"
    for e in (-1, 1):
        pts = [spot(FACE, e * (0.10 + 0.36 * t), 0.36 + 0.42 * t - 0.20 * t * t, 494)[0] for t in np.linspace(0, 1, 8)]
        w.rod(pts, 16, 15, 34, GOLD, normal=lambda q: W.unit(q))
        for t in np.linspace(0.12, 1, 8):
            p, o = spot(FACE, e * (0.10 + 0.36 * t), 0.36 + 0.42 * t - 0.20 * t * t, 494)
            w.rod([p, p + (UP * 0.8 - s * 0.6 * e) * 44], 10, 10, 40, GOLD, normal=o)
    w.part = "face"
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.07 * e, 0.17), (0.14 * e, 0.12), (0.21 * e, 0.17)], 22, 18, JADE, lift=490)
    arc(w, FACE, UP, [(-0.07, -0.04), (0.0, -0.07), (0.07, -0.04)], 18, 17, JADE, lift=490)


def build(w):
    moth(w)
    worm(w, -1, 1.15, 0.95, JADE, GOLD)
    worm(w, 1, 0.95, math.pi - 0.95 + 0.0, RUBY, GOLD)
    for d, k, team, turn in (((-0.72, -0.62, 0.05), 1.2, JADE, 0.6), ((0.70, -0.66, -0.10), 1.2, JADE, 2.2), ((0.1, -0.80, -0.6), 1.3, JADE, 1.0), ((-0.62, 0.55, -0.55), 1.1, JADE, 0.2), ((0.60, 0.60, -0.52), 1.1, JADE, 2.8)):
        leaf(w, W.unit(np.array(d)), k, team, turn)
    strands(w)
    eights(w)
    w.part = "silk"
    courses(w, lambda d, i, k: W.BLUE, base=1140, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "antenna", "wing", "worm_eye", "chin", "worm", "leaf", "strand", "thread")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Peel", "membrane": "Wicker", "cytoplasm": ("Petal", "even"), "sky": "Tissue"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Silkmoth", "element": "Mass", "count": 4},
    {"species": "Weevil", "element": "Time", "count": 4},
    {"species": "LeafInsect", "element": "Charge", "count": 4},
    {"species": "Mayfly", "element": "Space", "count": 4},
]
HIVES = []
