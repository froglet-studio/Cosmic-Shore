"""The room underneath a famous geyser, two minutes before he is due on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "everyninety"
SEED = 1607
NAME = "Every Ninety Minutes"
DESCRIPTION = "The room underneath a famous geyser. It says up there on a board that he goes off every ninety minutes. The core is the geyser. He has two minutes. He has never once been late, and he has never once got used to it. There are four hundred people up there today, with cameras, sitting on benches. He can hear them unwrapping sandwiches. He has gone over it all in his head. It is up, and then it is more up, and then it is down. He says that he does not think that he can do it today. The little spring next door says that he always says that. She only does a bubble. Nobody has ever come to watch her do it. She says take a deep breath, and look at somebody at the back."
ORIGIN = {
    "maker": "hot water, nerves, and a full house",
    "today": "a cell can let go of everything at once and on time, and still not like being looked at",
    "needs": "a wet cave with pipes in the walls, a round hole at the top, and rows of faces looking down it",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def face(w, c, look, r, skin, ring, shut=False, open_=0):
    """A face on a ball: `open_` is how wide the mouth is."""
    p, f, u, s = loose(c, UP, look)
    ball(w, c, r, UP, skin, max(18, r * 0.36), 14)
    for e in (-1, 1):
        m = W.unit(f + s * 0.40 * e + u * 0.24)
        x = W.unit(np.cross(u, m))
        y = np.cross(m, x)
        q = c + m * (r + 9)
        if shut:
            for j in (-2, -1, 0, 1, 2):
                w.plate(q + x * r * 0.085 * j - y * r * 0.02 * j * j, m, x, (r * 0.07, 10, r * 0.085), ring)
            continue
        for a, team in ((0.06, ring), (0.17, W.BLUE), (0.27, ring)):
            many = max(5, int(round(math.tau * a * r / max(13, r * 0.10))))
            for k in range(many):
                g = math.tau * k / many
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(q + o * a * r, m, o, (math.tau * a * r / many * 0.9, 11, r * 0.095), team)
    m = W.unit(f - u * 0.34)
    q = c + m * (r + 9)
    y = np.cross(m, s)
    if open_:
        many = max(6, int(math.tau * open_ / 18))
        for k in range(many):
            g = math.tau * k / many
            o = s * math.cos(g) + y * math.sin(g)
            w.plate(q + o * open_, m, o, (math.tau * open_ / many * 0.9, 16, r * 0.12), ring)
    else:
        for j in (-2, -1, 0, 1, 2):
            w.plate(q + s * r * 0.12 * j - y * r * -0.02 * j * j, m, s, (r * 0.09, 11, r * 0.115), ring)


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def geyser(w):
    """He has never got used to it."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.12, [(18, RUBY, 34), (54, W.BLUE, 34), (90, W.BLUE, 34), (120, GOLD, 28)])
        arc(w, FACE, UP, [(e * 0.10, 0.62), (e * 0.32, 0.58), (e * 0.54, 0.40)], 28, 32, RUBY, lift=506)
    w.part = "mouth"                                            # wobbling
    arc(w, FACE, UP, [(-0.30, -0.34), (-0.20, -0.29), (-0.10, -0.35), (0, -0.29), (0.10, -0.35), (0.20, -0.29), (0.30, -0.34)], 26, 30, RUBY, step=26, lift=506)
    w.part = "spout"                                            # up, and then more up
    turned(w, UP * 420, UP, [(0, 200), (70, 160), (150, 190), (170, 140)], lambda t, q: JADE, course=40, pane=50, thick=24)
    for k in range(18):
        g = math.tau * k / 18
        o = X * math.cos(g) + Z * math.sin(g)
        r = 90 + 46 * (k % 2)
        h = 150 + 70 * math.sin(k * 1.9) ** 2
        limb(w, [UP * 600 + o * r, UP * (600 + h * 0.7) + o * (r + 30), UP * (600 + h) + o * (r + 90), UP * (580 + h * 0.8) + o * (r + 140)], 18, W.BLUE if k % 3 else GOLD, 28, lambda t: 1.2 - 0.7 * t)
    w.part = "arm"                                              # biting his nails
    for e in (-1, 1):
        s = W.unit(side * e * 0.82 - UP * 0.54 + FACE * 0.1) * 488
        hand = side * e * 180 - UP * 330 + FACE * 520
        limb(w, [s, side * e * 640 - UP * 470 + FACE * 260, hand], 54, JADE, 40, lambda t: 1.1 - 0.3 * t)
        for j in range(4):
            limb(w, [hand + side * e * (30 - 26 * j) + UP * 20, hand + side * e * (24 - 26 * j) + UP * 86 + FACE * 6], 12, JADE, 24)
    w.part = "drop"
    for k in range(7):
        q, m = spot(FACE, (-0.62, 0.66, -0.74, 0.76, -0.56, 0.60, 0.0)[k], (0.30, 0.34, 0.02, 0.0, -0.22, -0.26, 0.74)[k], 510)
        limb(w, [q, q + UP * 24, q + UP * 54], 17, W.BLUE, 16, lambda t: 1.2 - 1.0 * t)


def spring(w):
    """She only does a bubble."""
    d = at(0, 2.34)
    c = d * 830 - UP * 110
    look = W.unit(-d + Z * 0.9)
    w.part = "spring"
    face(w, c, look, 116, GOLD, RUBY)
    p, f, u, s = loose(c, UP, look)
    turned(w, c - UP * 190, UP, [(0, 210), (40, 190), (84, 150), (96, 180)], lambda t, q: JADE, course=36, pane=46, thick=18)
    w.part = "bubble"
    ball(w, c + UP * 220, 70, UP, W.BLUE, 26, 12)
    ball(w, c + UP * 330 + s * 40, 30, UP, W.BLUE, 17, 9)
    for e in (-1, 1):
        w.part = "spring"
        limb(w, [p(20, -70, 104 * e), p(60, -60 + 40 * e, 160 * e), p(80, 20 + 60 * e, 176 * e)], 18, GOLD, 28)
        ball(w, p(82, 34 + 62 * e, 178 * e), 25, UP, GOLD, 17, 10)
    ledge(w, c, d, 212, None, 3, (-1, 2))


def crowd(w):
    """There are four hundred of them."""
    for ring, (r, y, n) in enumerate(((330, 930, 12), (470, 930, 17))):
        for k in range(n):
            g = math.tau * (k + 0.5 * ring) / n
            o = X * math.cos(g) + Z * math.sin(g)
            c = o * r + UP * y
            w.part = "crowd"
            ball(w, c, 38, UP, GOLD if (k + ring) % 3 else JADE, 20, 10)
            m0 = W.unit(-o * 0.7 - UP * 0.7)
            t = np.cross(UP, o)
            if k % 4 == 1:                                      # with cameras
                q = c + m0 * 58
                w.plate(q, m0, t, (34, 26, 56), RUBY)
                w.plate(q + m0 * 22, m0, t, (20, 14, 20), W.BLUE)
            else:
                for e in (-1, 1):
                    m = W.unit(m0 + t * 0.38 * e)
                    w.plate(c + m * 47, m, UP, (10, 9, 14), RUBY)
    w.part = "bench"
    for r in (400, 545):
        n = int(math.tau * r / 70)
        for k in range(n):
            g = math.tau * k / n
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * r + UP * 885, W.unit(UP - o * 0.3), o, (math.tau * r / n * 0.94, 22, 60), RUBY if k % 2 else W.BLUE)


def works(w):
    w.part = "pipe"
    for k in range(6):
        lo = 0.55 - 0.80 * k
        d = at(0, lo)
        t = np.cross(UP, d)
        a = d * 940 - UP * 480
        pts = [a, d * 930 - UP * 200, d * 920 - UP * 120 + t * 90, d * 920 + UP * 30 + t * 90, d * 900 + UP * 110, d * 860 + UP * 400]
        limb(w, pts, 40, lambda i, n, k=k: (GOLD, JADE, RUBY)[k % 3] if i % 6 else W.BLUE, 40)
        turned(w, d * 850 - UP * 180, -d, [(0, 62), (12, 66), (20, 50)], lambda q, g, k=k: RUBY if k % 3 else JADE, course=22, pane=28, thick=12)
        x, y = W.tangent_pair(d)
        for i in range(-1, 2):
            for j in range(-1, 2):
                w.plate(d * 836 - UP * 180 + x * 28 * i + y * 28 * j, d, x, (26, 10, 26), W.BLUE)
        g = 0.7 + 0.8 * k                                       # they all say nearly
        o = t * math.cos(g) + UP * math.sin(g)
        w.plate(d * 818 - UP * 180 + o * 18, d, o, (11, 10, 52), RUBY)


def build(w):
    geyser(w)
    spring(w)
    crowd(w)
    works(w)
    rock(w, lambda d: d[1] > 0.835, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.2 else RUBY if d[1] > 0.0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.34, -0.84)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "arm", "drop", "spout", "spring", "bubble", "crowd", "bench", "pipe", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1030 - UP * 40, UP * 130, UP, 124),
    "geyser": eye(FACE * 1020 + UP * 0, UP * 60, UP, 108),
    "spring": eye(X * 180 + Z * 970 + UP * 40, at(-0.06, 2.32) * 840, UP, 92),
    "crowd": eye(Z * 840 + X * 260 - UP * 100, UP * 900, UP, 104),
    "pipes": eye(X * 640 + Z * 40 + UP * 40, X * 260 - Z * 900 - UP * 40, UP, 112),
    "back": eye(-Z * 860 - X * 260 + UP * 40, UP * 160, UP, 120),
}
PARTS = {"nucleus": "Cuckooclock", "membrane": "Steam", "cytoplasm": ("Drop", "layers"), "sky": "Clockface"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Olm", "element": "Mass", "count": 3},
    {"species": "Salamander", "element": "Time", "count": 4},
    {"species": "FrilledLizard", "element": "Charge", "count": 3},
    {"species": "StagBeetle", "element": "Space", "count": 4},
    {"species": "Midge", "element": "Mass", "count": 2},
]
HIVES = []
