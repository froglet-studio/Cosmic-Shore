"""A very small room behind a chimney, that is not on any drawing of the house, with boots going about on top of it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "nobodybehind"
SEED = 3373
NAME = "There Is Nobody Behind the Fireplace"
DESCRIPTION = "There is nobody behind the fireplace. They have been told that. They have measured the house on the outside, and they have measured it on the inside, and the one is four feet more than the other. They are knocking on all the panels now. That one goes tock. That one goes tock. The core is somebody holding his breath. He came to dinner, and there was a bang on the door, and the lady said, up the chimney, second step, push. She sent an apple in after him, and a candle, and a feather to breathe through. He can see the bottoms of their boots go by. There are nine of them. One has a hole in it. He has read his book two times. It has been four days, and he badly wants to sneeze, and now a very small mouse has come out, and it is sitting there looking at him with its head on one side."
ORIGIN = {
    "maker": "a clever carpenter, a kind lady, and a rule about who you were allowed to have to dinner",
    "today": "the best hiding place is one that would spoil somebody's sums",
    "needs": "the narrow inside of a brick wall with timber in it, a ladder up the back of a chimney, a bed and a candle and an apple, and the soles of many boots overhead between the floorboards",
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

ROOF, LOW, SIDE = 560.0, -500.0, 620.0


def brick(w):
    """Four feet more than the other."""
    for e in (-1, 1):
        for i in range(21):
            y = LOW + 26 + i * 50
            for j, z in enumerate(range(-960, 860, 96)):
                zz = z + 48 * (i % 2)
                p = np.array([e * (SIDE + 10 * ((i * 7 + j * 5) % 3)), y, zz])
                if np.linalg.norm(p) > 1130 or W.unit(p) @ Z > 0.82:
                    continue
                stud = (j % 5 == 2)
                if stud:
                    continue
                w.part = "brick"
                h = (i * 13 + j * 29) % 11
                w.plate(p, X * e, UP, (89, 17, 44), RUBY if h == 0 else JADE if h == 5 else W.BLUE)
        for z in range(-960 + 2 * 96, 860, 480):
            w.part = "timber"
            pts = [np.array([e * (SIDE - 14), y, z + 24.0]) for y in np.linspace(LOW + 10, ROOF - 20, 12)]
            pts = [p for p in pts if np.linalg.norm(p) < 1120]
            if len(pts) > 2:
                w.rod(pts, 60, 40, 88, GOLD, normal=X)
            for s in (-1, 1):
                a, b = np.array([e * (SIDE - 20), ROOF - 190, z + 24.0]), np.array([e * (SIDE - 20), ROOF - 40, z + 24.0 + s * 150])
                if max(np.linalg.norm(a), np.linalg.norm(b)) < 1120:
                    w.rod([a + (b - a) * 0.12, b], 30, 28, 60, GOLD, normal=X)


def boards(w):
    """He can see the bottoms of their boots go by."""
    w.part = "board"
    for i in range(-7, 8):
        for z in range(-960, 800, 120):
            p = np.array([i * 88.0, ROOF + 46, z + 60 * (i % 2)])
            if np.linalg.norm(p) < 1120 and W.unit(p) @ Z < 0.84 and (i, z) not in ((3, 0),):
                w.plate(p, UP, Z, (62, 15, 112), W.BLUE)
    for z in range(-840, 760, 270):
        w.part = "joist"
        w.rod([np.array([-SIDE + 30, ROOF + 8, z]), np.array([SIDE - 30, ROOF + 8, z])], 44, 30, 96, RUBY if (z // 270) % 2 else JADE, normal=UP)


def boots(w):
    """There are nine of them. One has a hole in it."""
    w.part = "boot"
    spots = ((-300, 420, 0.3), (-190, 330, 0.3), (250, 470, -0.4), (350, 380, -0.4), (-60, 60, 1.4), (90, 110, 1.4), (-420, -130, 2.4), (-330, -260, 2.4), (330, -120, 0.9))
    for i, (x, z, f) in enumerate(spots):
        p, a, u, s = loose(np.array([x, ROOF + 20, z]), UP, X * math.sin(f) + Z * math.cos(f))
        coat = (RUBY, JADE)[i // 2 % 2]
        for j, (q, wide) in enumerate(((-88, 66), (-62, 72), (-10, 60), (20, 78), (50, 92), (80, 88), (106, 58))):
            if i == 8 and j == 4:
                for e in (-1, 1):
                    w.plate(p(q, -26, e * 34), u, a, (24, 16, 27), coat)
                continue
            w.plate(p(q, -26 - (12 if j < 2 else 0), 0), u, a, (wide, 16, 27), GOLD if j < 2 else coat)


def chimney(w):
    """Up the chimney, second step, push."""
    c = np.array([410.0, 0, 250.0])
    w.part = "ladder"
    for e in (-1, 1):
        w.rod([c + X * 70 * e + UP * (LOW + 14), c + X * 70 * e + UP * (ROOF - 40)], 20, 20, 90, JADE, normal=Z)
    for i in range(15):
        w.plate(c + UP * (LOW + 60 + 66 * i), Z, X, (18, 16, 112), JADE)


def room_(w):
    q = np.array([-400.0, LOW, 330.0])
    w.part = "bed"
    for x in range(-1, 2):
        for z in range(-3, 4):
            w.plate(q + X * x * 62 + Z * z * 62 + UP * 60, UP, Z, (57, 26, 57), JADE if z > -3 else GOLD)
    for x in (-88, 88):
        for z in (-200, 200):
            w.rod([q + X * x + Z * z + UP * 6, q + X * x + Z * z + UP * 118], 22, 22, 50, GOLD, normal=X)
    w.part = "table"
    t = np.array([190.0, LOW, 560.0])
    for a in range(6):
        f = math.tau * a / 6
        w.plate(t + (X * math.cos(f) + Z * math.sin(f)) * 44 + UP * 92, UP, X * math.cos(f) + Z * math.sin(f), (46, 14, 60), W.BLUE)
    limb(w, [t + UP * 8, t + UP * 80], 14, W.BLUE, 30)
    w.part = "candle"
    limb(w, [t + UP * 104, t + UP * 178], 17, GOLD, 24)
    ball(w, t + UP * 214, 19, UP, RUBY, 17, 9, tall=1.7)
    w.part = "apple"
    ball(w, t + X * 62 + UP * 128 + Z * 14, 25, UP, JADE, 17, 9)
    w.part = "mouse"
    p, f, u, s = loose(np.array([-120.0, LOW + 14, 640.0]), UP, Z * 0.4 + X * 0.3)
    ball(w, p(0, 34), 34, u, RUBY, 21, 9, tall=1.3)
    ball(w, p(24, 84), 22, u, RUBY, 17, 9)
    for e in (-1, 1):
        w.ring(p(16, 108, 20 * e), f, 15, 9, 9, 7, GOLD, face="axis")
    limb(w, [p(-30, 14), p(-74, 10, 18), p(-104, 24, 50), p(-120, 44, 40)], 7, GOLD, 20)


def ground(w):
    w.part = "stones"
    for z in range(-960, 800, 84):
        for x in range(-7, 8):
            p = np.array([x * 84.0 + 42 * ((z // 84) % 2), LOW, z])
            if abs(p[0]) < SIDE - 20 and np.linalg.norm(p) < 1120 and W.unit(p) @ Z < 0.82:
                w.plate(p, UP, Z, (78, 14, 78), W.BLUE)


def build(w):
    boots(w)
    room_(w)
    chimney(w)
    brick(w)
    boards(w)
    ground(w)
    w.part = "eyes"                                             # he is holding his breath
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.20, ((24, GOLD, 46), (64, W.BLUE, 34), (92, JADE, 22)))
    w.part = "mouth"
    w.ring(spot(FACE, 0, -0.30, 478)[0], FACE, 34, 22, 14, 10, RUBY, face="axis")
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] < 0.62 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eyes", "mouth", "boot", "mouse", "candle", "apple", "ladder", "timber")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Veins", "cytoplasm": ("Splinter", "even"), "sky": "Wellshaft"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Centipede", "element": "Mass", "count": 2},
]
HIVES = []
