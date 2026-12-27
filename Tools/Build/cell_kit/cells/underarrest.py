"""A smugglers' cave on a night with no moon, and not a smuggler in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "underarrest"
SEED = 1259
NAME = "Everybody Is Under Arrest"
DESCRIPTION = "A cave in a cliff, at a quarter past two, on a night with no moon. The boats are coming in with the lamps turned down, and there are barrels up to the roof. The core is the Excise. He has been in here since nine, dressed as a smuggler, and the beard is false and has begun to come off at one side. Any minute now he is going to stand up and arrest the lot of them. He has just had a proper look. That one is the vicar. That one is the harbour master. That is two gentlemen from the Navy, and they have all got the same beard on. There has not been a smuggler here since his grandfather's day. He would say something, but they have all been looking forward to it so much."
ORIGIN = {
    "maker": "the sea, and a rumour",
    "today": "a cell is full of guards that go about dressed as something else",
    "needs": "a cave with a way out to the sea, boats, barrels, and everybody in the same beard",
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
MOUTH = W.unit(-X * 0.75 + Z * 0.62 + UP * 0.05)                  # the way out to the sea


def excise(w):
    """Any minute now."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.16, [(20, RUBY, 34), (54, W.BLUE, 30), (84, JADE, 22)])
        arc(w, FACE, UP, [(e * 0.08, 0.50), (e * 0.28, 0.58), (e * 0.50, 0.46)], 38, 34, RUBY, lift=502)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.06, 520)[0], 60, UP, RUBY, 30, 14)
    w.part = "beard"                                            # by one ear
    tilt = 0.24
    for a in range(8):
        for k in range(-7, 8):
            if a < 2 and abs(k) < 3 - a or abs(k) > 7.6 - 0.62 * a:
                continue
            x = 0.115 * k
            y = -0.30 - 0.11 * a - tilt * x
            lift = 26 + 54 * max(0, x) * 1.6                     # and off at the other
            t = W.unit(FACE + side * x * 1.05)
            q = t * (492 - 7 * a + lift) + UP * 500 * y
            w.plate(q, W.unit(t + UP * 0.1), W.unit(UP - side * tilt), (50, 24 + 8 * ((k + a) % 2), 52), RUBY)
    w.rod([spot(FACE, 0.86, -0.12, 560)[0], spot(FACE, 1.15, 0.16, 520)[0], spot(FACE, 1.42, 0.10, 490)[0]], 14, 14, 40, W.BLUE, normal=FACE, fill=0.95)
    w.part = "hat"                                              # he kept the hat on. It is part of the uniform
    turned(w, UP * 262, UP, [(0, 430), (80, 420), (150, 320), (180, 60)], lambda t, q: JADE, course=52, pane=60, thick=18)
    for e in (-1, 1):
        for a in range(4):
            for k in range(-9, 10):
                x = 0.105 * k
                h = 150 * math.cos(x * 1.45) + 24
                if (a + 0.5) * 46 > h + 40:
                    continue
                q = side * 590 * math.sin(x) + UP * (300 + 44 * a) + FACE * e * (450 * math.cos(x) ** 0.7 + 16 * a - 20)
                w.plate(q, W.unit(FACE * e * math.cos(x) + side * math.sin(x) * 0.6 - UP * 0.25), UP, (56, 18, 42), GOLD if (a + 1.5) * 46 > h + 40 else JADE)
    q = UP * 420 + FACE * 520
    ball(w, q, 44, UP, RUBY, 24, 14)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(X * e * 0.92 - UP * 0.36 + Z * 0.05) * 500
        p1 = X * e * 700 - UP * 330 + Z * 160
        h = X * e * (560 if e > 0 else 330) + (UP * 10 if e > 0 else -UP * 560) + Z * (540 if e > 0 else 600)
        limb(w, [s, p1, h], 50, JADE, 42, lambda t: 1.12 - 0.25 * t)
        ball(w, h + W.unit(h - p1) * 24, 50, UP, GOLD, 28, 14)
    lamp(w, X * 580 - UP * 130 + Z * 600, 1.5)


def lamp(w, c, k):
    w.part = "lamp"
    for y, r, team in ((-62, 40, RUBY), (-40, 30, RUBY), (34, 32, RUBY), (50, 18, RUBY)):
        w.ring(c + UP * y * k, UP, r * k, 14 * k, 12 * k, 10, team, fill=0.94)
    ball(w, c - UP * 4 * k, 22 * k, UP, GOLD, 13 * k, 11)
    for j in range(5):
        o = X * math.cos(math.tau * j / 5) + Z * math.sin(math.tau * j / 5)
        w.rod([c + (o * 38 - UP * 36) * k, c + (o * 32 + UP * 32) * k], 6 * k, 6 * k, 40, RUBY, normal=o, fill=0.95)


def suspect(w, c, look, coat, hat, size=1.7, reach=0.0):
    """All got the same beard on."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "suspect"
    limb(b, [p(0, -22), p(4, 20), p(4, 48)], 30, coat, 16, lambda t: 1.15 - 0.25 * t)
    ball(b, p(8, 78), 25, u, GOLD, 13, 10)
    for a in range(4):
        for k in range(-2, 3):
            if a or abs(k) > 0:
                b.plate(p(33 - 3 * abs(k), 68 - 11 * a, 9.5 * k), W.unit(f + s * 0.24 * k), u, (9, 9, 10), RUBY)
    for e in (-1, 1):
        b.plate(p(32, 86, 9 * e), f, u, (9, 8, 9), W.BLUE)
        limb(b, [p(4, 40, 28 * e), p(34, 26 + 12 * reach, 32 * e), p(62, 34 + 30 * reach, 22 * e)], 10, coat, 15)
    if hat == 0:                                                # the vicar
        w.ring(p(6, 96), u, 40, 14, 6, 14, coat, fill=0.94)
        turned(b, p(6, 98), u, [(0, 25), (22, 24), (30, 8)], lambda t, q: coat, course=11, pane=14, thick=7)
    elif hat == 1:                                              # the Navy
        for e in (-1, 1):
            b.rod([p(6 + 12 * e, 102, -42), p(6 + 14 * e, 128, 0), p(6 + 12 * e, 102, 42)], 22, 8, 17, coat, normal=f, fill=0.94)
    else:
        turned(b, p(6, 94), u, [(0, 28), (16, 26), (32, 12), (36, 4)], lambda t, q: coat, course=10, pane=13, thick=7)


def barrel(w, c, axis, team, size=1.0):
    w.part = "barrel"
    turned(w, c - axis * 96 * size, axis, [(0, 20 * size), (3, 62 * size), (60 * size, 82 * size), (132 * size, 82 * size), (189 * size, 62 * size), (192 * size, 20 * size)],
           lambda t, f: W.BLUE if 0.28 < t < 0.37 or 0.63 < t < 0.72 else team, course=26 * size, pane=36 * size, thick=12)


def boat(w, c, go, team):
    """With the lamp turned down."""
    p, f, u, s = loose(c, UP, go)
    w.part = "boat"
    for a in range(4):
        for e in (-1, 1):
            pts = [p(x, -70 + 40 * a + 60 * (abs(x) / 270) ** 3, e * (46 + 24 * a) * math.sqrt(max(0.0, 1 - (x / (262 + 10 * a)) ** 2))) for x in np.linspace(-258, 258, 15)]
            w.rod(pts, 36, 12, 48, GOLD if a == 3 else team, normal=lambda q, e=e: W.unit(s * e - u * 0.35), fill=0.94)
    for x in (-110, 40):
        w.plate(p(x, 10), u, s, (46, 12, 170), W.BLUE)
    for e in (-1, 1):
        w.rod([p(0, 60, 70 * e), p(-60, -40, 250 * e)], 14, 14, 50, GOLD, normal=u, fill=0.95)
        w.plate(p(-72, -62, 280 * e), f, s * e - u * 0.35, (44, 10, 74), GOLD)


def cave(w):
    w.part = "drip"
    for k in range(26):
        d = at(1.25 - 0.80 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        if d @ MOUTH > 0.80 or d @ FACE > 0.80:
            continue
        long = 150 + 210 * ((k * 0.377) % 1)
        top = d * 1130
        limb(w, [top, top - UP * long], 46 + 18 * (k % 3), JADE if k % 5 == 0 else W.BLUE, 40, lambda t: 1.0 - 0.86 * t)
    w.part = "sea"
    for a in range(11):
        x = -940 + 170 * a
        for b in range(18):
            z = -1000 + 118 * b
            y = -660 + 26 * math.sin(b * 0.9 + a * 0.7) + 14 * math.sin(a * 2.1)
            q = X * (x + 26 * math.sin(b * 0.7)) + Z * z + UP * y
            if np.linalg.norm(q) < 1100:
                w.plate(q, W.unit(UP + Z * 0.25 * math.cos(b * 0.9 + a * 0.7)), Z, (34, 14, 108), JADE if (a + b // 3) % 4 == 0 else W.BLUE)
    w.part = "rock"
    rows = 26
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 176)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ MOUTH > math.cos(0.50 + 0.06 * math.sin(9 * math.atan2(d[1], d[0]))):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.22 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 26, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def build(w):
    excise(w)
    boat(w, MOUTH * 800 - UP * 520, -MOUTH, RUBY)
    c = MOUTH * 800 - UP * 520
    suspect(w, c + UP * 90 + MOUTH * 100, -MOUTH, JADE, 0, 1.5)
    boat(w, X * 520 - UP * 560 - Z * 640, X * 0.8 + Z * 0.6, RUBY)
    suspect(w, X * 520 - UP * 460 - Z * 640, X * 0.8 + Z * 0.6, JADE, 1, 1.5)
    for k, (lo, hat, coat) in enumerate(((0.35, 0, JADE), (-0.35, 1, RUBY), (-2.45, 2, RUBY), (3.35, 1, JADE))):
        d = at(-0.12, lo)
        o = W.unit(d * np.array([1, 0, 1]))
        t = np.cross(UP, o)
        suspect(w, o * 880 + UP * 20, -o + t * (0.7 if k % 2 else -0.7), coat, hat, 1.8, 0.6)
        w.part = "ledge"
        for i in range(-2, 3):
            for j in range(-1, 2):
                w.plate(o * (890 + 78 * j) + t * 92 * i - UP * 62, UP, o, (86, 28, 72), W.BLUE)
        for i, (x, y) in enumerate(((-1, 0), (1, 0), (0, 1)) if k % 2 else ((1, 0), (-1, 0))):
            barrel(w, o * (930 if y == 0 else 960) + t * (x * 168) + UP * (50 if y == 0 else 0) if y == 0 else o * 990 - UP * 160, UP if y == 0 else t, GOLD, 0.95)
    lamp(w, X * 0 - Z * 760 + UP * 330, 1.7)
    lamp(w, -X * 700 + UP * 360 - Z * 200, 1.5)
    cave(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.1 or d[1] < 0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.42, 0.14)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1090, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "beard", "hat", "arm", "lamp", "suspect", "boat", "barrel", "ledge", "drip", "sea", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 960 + X * 60 + UP * 60, -UP * 20, UP, 118),
    "excise": eye(FACE * 1000 - X * 40, UP * 20, UP, 92),
    "boat": eye(-X * 60 + Z * 940 - UP * 260, MOUTH * 800 - UP * 440, UP, 100),
    "vicar": eye(X * 560 - Z * 260 + UP * 240, at(-0.05, 0.35) * 900, UP, 92),
    "round": eye(X * 700 - Z * 300 + UP * 160, -X * 200 - Z * 1000 - UP * 160, UP, 112),
    "back": eye(-Z * 860 - X * 330 - UP * 40, UP * 40, UP, 114),
}
PARTS = {"nucleus": "Rootball", "membrane": "Hauntedhouse", "cytoplasm": ("Boat", "clumps"), "sky": "Moonrise"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Firefly", "Charge"), ("Harvestman", "Time"), ("Olm", "Space"))]
HIVES = []
