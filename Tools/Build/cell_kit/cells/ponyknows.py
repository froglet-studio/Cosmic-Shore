"""A coal mine with wooden frames all down it, and a pony on the way home."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned, hull, line, Big

KEY = "ponyknows"
SEED = 3313
NAME = "He Knows When It Is Four O'Clock"
DESCRIPTION = "His name is Turpin. He has a stall, and it has got his name over it, and it is painted white. He pulls four tubs. He will not pull five. He can hear the click when they hook on another one, and he counts them, and if there is a fifth click then he stands still and looks at the wall. There was a new man who thought that he would do it quietly. He knows every step of it in the dark. He knows the door that you push with your head. He knows whose coat has got the bread in it. Once he stopped, and he would not go on, not for anything, and they were quite cross with him, and then all of the roof in front came down. They did not say much. He had an apple. Nobody has shown him a clock. But when it is four he turns round, wherever he is, and goes home, and you can come too if you like."
ORIGIN = {
    "maker": "some coal, some props, and an animal who had worked it all out",
    "today": "the one who does the work very often knows the most about it",
    "needs": "wooden frames one inside another down a long tunnel, black shining coal in slanting layers behind them, rails and four full tubs, lamps on hooks, and a pony with a blaze on his nose coming towards you",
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

rng = np.random.default_rng(4)
HALF, ROOF, LOW = 660.0, 520.0, -520.0


def frames(w):
    """Some props."""
    for i, z in enumerate(range(-930, 700, 148)):
        room_ = math.sqrt(max(1, 1140 ** 2 - z * z))
        w.part = "frame"
        for e in (-1, 1):
            a, b = np.array([e * HALF * 1.12, LOW, z]), np.array([e * HALF * 0.90, ROOF, z])
            pts = [a + (b - a) * t for t in np.linspace(0, 1, 16)]
            pts = [p for p in pts if np.linalg.norm(p) < 1120]
            if len(pts) > 3 and W.unit(pts[len(pts) // 2]) @ Z < 0.80:
                w.rod(pts, 48, 44, 80, GOLD if i % 2 else RUBY, normal=Z, fill=0.96)
                w.plate(b - UP * 60 - X * e * 56, Z, W.unit(X * -e + UP), (30, 28, 150), GOLD)
        pts = [np.array([x, ROOF + 40, z]) for x in np.linspace(-HALF, HALF, 20)]
        pts = [p for p in pts if np.linalg.norm(p) < 1120]
        if len(pts) > 3:
            w.rod(pts, 50, 46, 84, GOLD if i % 2 else RUBY, normal=Z, fill=0.96)
        if i % 2 == 0:
            for x in (-300, 300):
                c = np.array([x, ROOF - 70, z])
                if 480 < np.linalg.norm(c) < 1080:
                    w.part = "lamp"
                    w.plate(c + UP * 52, Z, UP, (7, 7, 40), W.BLUE)
                    turned(w, c - UP * 30, UP, [(0, 19), (12, 25), (46, 25), (60, 11)], lambda t, f: JADE if 0.2 < t < 0.8 else RUBY, 20, 17, 8)


def coal(w):
    w.part = "coal"
    for e in (-1, 1):
        for j, y in enumerate(range(int(LOW) + 20, int(ROOF) + 90, 52)):
            for z in range(-980, 780, 82):
                p = np.array([e * (HALF * 1.27 - 0.22 * HALF * (y - LOW) / (ROOF - LOW) + rng.uniform(-14, 14)), y + 0.16 * z, z + 41 * (j % 2)])
                if np.linalg.norm(p) < 1155 and W.unit(p) @ Z < 0.80:
                    seam = j % 7
                    w.plate(p, W.unit(X * e + rng.normal(0, 0.10, 3)), Z + UP * 0.16, (48, 24, 76), JADE if seam == 3 and rng.random() < 0.7 else RUBY if seam == 5 and rng.random() < 0.35 else W.BLUE)
    w.part = "roof"
    for x in range(-690, 691, 86):
        for z in range(-980, 780, 82):
            p = np.array([x, ROOF + 110 + rng.uniform(-9, 9), z])
            if np.linalg.norm(p) < 1155 and W.unit(p) @ Z < 0.80:
                w.plate(p, W.unit(UP + rng.normal(0, 0.09, 3)), Z, (80, 20, 74), W.BLUE)
    w.part = "face"
    for x in range(-690, 691, 74):
        for y in range(int(LOW), int(ROOF) + 60, 66):
            p = np.array([x, y, -1000.0 + 26 * rng.random()])
            if np.linalg.norm(p) < 1160:
                w.plate(p, W.unit(Z + rng.normal(0, 0.12, 3)), X, (60, 24, 68), JADE if rng.random() < 0.12 else W.BLUE)


def track(w):
    w.part = "rail"
    for x0 in (-430.0, 430.0):
        for e in (-1, 1):
            w.rod([np.array([x0 + 62 * e, LOW + 24, z]) for z in np.linspace(-900, 640, 30)], 12, 16, 62, JADE, normal=UP, fill=0.96)
        w.part = "sleeper"
        for z in range(-900, 660, 62):
            w.plate(np.array([x0, LOW + 6, z]), UP, X, (24, 12, 186), W.BLUE)
        w.part = "rail"
    w.part = "ground"
    for x in range(-860, 861, 96):
        for z in range(-980, 740, 86):
            p = np.array([x, LOW - 22, z])
            if np.linalg.norm(p) < 1155:
                w.plate(p, UP, Z, (90, 14, 80), W.BLUE)


def tub(w, c, k):
    """He will not pull five."""
    w.part = "tub"
    for e in (-1, 1):
        for a in (-1, 0, 1):
            for y in (52, 92):
                w.plate(c + X * 64 * e * (1 + 0.08 * (y > 60)) + Z * 46 * a + UP * y, X * e, Z, (37, 12, 44), RUBY if y < 60 else GOLD)
        for a in (-1, 0, 1):
            for y in (52, 92):
                w.plate(c + Z * 72 * e + X * 40 * a + UP * y, Z * e, X, (37, 12, 38), RUBY if y < 60 else GOLD)
        for a in (-1, 1):
            w.ring(c + X * 62 * e + Z * 40 * a + UP * 18, X, 17, 12, 9, 8, JADE)
    for q in W.fibonacci(40):
        if q[1] > 0.15:
            w.plate(c + UP * 104 + q * np.array([58, 46, 66]), q, line(q, k), (26, 14, 26), W.BLUE)


def pony(w, c, go, k):
    """He counts them."""
    p, f, u, s = loose(c, UP, go)
    q = lambda a, b, e=0.0: p(a * k, b * k, e * k)               # noqa: E731
    w.part = "pony"
    hull(w, q(0, 98), f, u, [(-74 * k, 16 * k, 14 * k, 0), (-58 * k, 38 * k, 34 * k, 0), (0, 40 * k, 36 * k, 0), (46 * k, 38 * k, 32 * k, 0), (66 * k, 20 * k, 20 * k, 6 * k)], RUBY, 30 * k, 11 * k)
    for a, step in ((-50, 12), (48, -10)):
        for e in (-1, 1):
            limb(w, [q(a, 74, 21 * e), q(a + step * e, 38, 22 * e), q(a + step * e * 0.6, 6, 22 * e)], 12 * k, RUBY, 21 * k)
            w.plate(q(a + step * e * 0.6, 4, 22 * e), u, f, (27 * k, 12 * k, 27 * k), JADE)
    limb(w, [q(54, 116), q(82, 146), q(96, 166)], 22 * k, RUBY, 21 * k, lambda t: 1.2 - 0.35 * t)
    limb(w, [q(94, 172), q(122, 152), q(142, 132)], 18 * k, RUBY, 17 * k, lambda t: 1.1 - 0.3 * t)
    w.part = "blaze"
    w.plate(q(126, 164), W.unit(f * 0.7 + u * 0.8), W.unit(f - u * 0.8), (10 * k, 8 * k, 48 * k), GOLD)
    for e in (-1, 1):
        w.plate(q(90, 200, 13 * e), f, u, (10 * k, 7 * k, 26 * k), JADE)
        w.plate(q(110, 172, 17 * e), s * e, u, (10 * k, 7 * k, 10 * k), JADE)
    w.part = "mane"
    RED = JADE
    for j in range(6):
        w.plate(q(50 + 8 * j, 146 + 11 * j), s, W.unit(u - f * 0.4), (20 * k, 13 * k, 24 * k), RED)
    limb(w, [q(-74, 116), q(-98, 84), q(-100, 40)], 11 * k, RED, 20 * k, lambda t: 0.8 + 0.5 * t)
    w.part = "collar"
    w.ring(q(58, 118), W.unit(f + u * 0.5), 40 * k, 16 * k, 12 * k, 12, GOLD)


def build(w):
    pony(w, np.array([-430.0, LOW + 28, 520]), Z, 1.75)
    for i in range(4):
        tub(Big(w, np.array([-430.0, LOW + 28, 250.0 - 220 * i]), 1.3), np.array([-430.0, LOW + 28, 250.0 - 220 * i]), i)
    w.part = "miner"
    person(w, np.array([-250.0, LOW + 6, 600]), UP, Z, JADE, RUBY, 1.9, arms=((0.5, -0.6), (0.9, 0.2)))
    person(w, np.array([430.0, LOW + 20, 330]), UP, W.unit(Z - X * 0.3), GOLD, RUBY, 1.9, arms=((0.9, 1.0), (0.5, -0.6)))
    frames(w)
    track(w)
    coal(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: GOLD if d @ FACE > 0.95 else JADE if 0.62 < d @ FACE < 0.74 else RUBY if int(math.atan2(d[1], d[0]) / math.tau * 12 + 24) % 3 == 0 and d @ FACE < 0.3 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        w.sow(np.array([(-1) ** k * 640.0, LOW + 4, -700 + 90 * (k // 2)]), UP, (W.WATER, W.LEDGE)[(k // 2) % 2])
    Q.first(w, "blaze", "pony", "mane", "collar", "miner", "lamp", "tub", "frame")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rockinghorse", "membrane": "Minecarts", "cytoplasm": ("Procession", "layers"), "sky": "Millchimneys"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Rootvole", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
