"""The inside of a paper donkey at a party, with somebody outside who has a stick."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "theapplause"
SEED = 1511
NAME = "That Will Be the Applause"
DESCRIPTION = "The inside of a paper donkey. It is full of sweets, and it is hanging from a tree, and there is a party going on outside. They can hear the singing. The core is the toffee. He is the biggest, and he has read a good deal, and he has told the others all about it. It is in our honour, he says. That is why there are streamers. Somebody out there has just been turned round three times and given a stick. There is a bang, and the wall comes in a bit. That will be the applause, says the toffee. There is another one, and a line of daylight. The small ones have started to put their wrappers straight. The liquorice has not said anything. The liquorice has been to one of these before."
ORIGIN = {
    "maker": "paper, paste, and pick and mix",
    "today": "some cells are packed full and do nothing else but wait for the one knock that opens them",
    "needs": "a paper-walled room full of sweets as big as cars, and a stick coming in through the wall",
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

BANG = at(0.26, 0.52)
RIPS = [at(-0.42, -0.60), at(0.62, -1.75), at(-0.20, 3.55), at(0.70, 2.65)]


def toffee(w):
    """It is in our honour."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.18, [(26, RUBY, 38), (66, W.BLUE, 34), (100, GOLD, 28)])
        arc(w, FACE, UP, [(e * 0.14, 0.52), (e * 0.32, 0.60), (e * 0.50, 0.50)], 32, 32, RUBY, lift=506)
    w.part = "mouth"                                            # very pleased
    arc(w, FACE, UP, [(-0.40, -0.18), (-0.24, -0.34), (0, -0.40), (0.24, -0.34), (0.40, -0.18)], 38, 34, RUBY, lift=506)
    w.part = "wrapper"                                          # twisted at each end
    for e in (-1, 1):
        for k in range(18):
            g = math.tau * k / 18
            o = UP * math.cos(g) + FACE * math.sin(g)
            for j in range(6):
                r = 52 + 44 * j
                q = side * e * (482 + 52 * j) + o * r
                if np.linalg.norm(q) < 1120:
                    w.plate(q, W.unit(side * e * 0.62 * (1 if k % 2 else 0.4) - o * 0.7), W.unit(side * e * 52 + o * 44), (math.tau * r / 18 * 0.92, 15, 64), GOLD if k % 2 else RUBY)


def wrapped(w, c, axis, r, a_, b_):
    """One of the small ones, straightening itself."""
    axis = W.unit(axis)
    x, y = W.tangent_pair(axis)
    ball(w, c, r, W.unit(y), a_, max(18, r * 0.36), 13)
    for e in (-1, 1):
        for k in range(10):
            g = math.tau * k / 10
            o = x * math.cos(g) + y * math.sin(g)
            for j in range(2):
                q = r * (0.24 + 0.36 * j)
                w.plate(c + axis * e * (r * 1.16 + r * 0.32 * j) + o * q, W.unit(axis * e * 0.5 - o * 0.7), W.unit(axis * e + o), (math.tau * q / 10 * 0.9, 10, r * 0.42), b_)


def pop(w, c, n, r, a_, b_, stick):
    """A lollipop, with the twist going round."""
    n = W.unit(n)
    x, y = W.tangent_pair(n)
    for j in range(5):
        q = r * (j + 0.5) / 5
        many = max(4, int(math.tau * q / max(20, r * 0.21)))
        for k in range(many):
            g = math.tau * k / many
            o = x * math.cos(g) + y * math.sin(g)
            w.plate(c + o * q, n, o, (math.tau * q / many * 0.95, r * 0.24, r / 5 * 0.94), a_ if int((g + j * 0.55) / math.tau * 6) % 2 else b_)
    limb(w, [c + stick * r * 1.06, c + stick * r * 3.0], r * 0.09, W.BLUE, 40)


def sweets(w):
    w.part = "wrapped"
    for k in range(11):
        lo = math.pi / 2 + 0.80 + (math.tau - 1.6) * (k + 0.5) / 11
        la = (0.02, -0.38, 0.30)[k % 3]
        c = at(la, lo) * 860
        a_, b_ = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[k % 3]
        axis = W.unit(np.cross(UP, c) / 860 + UP * 0.6 * math.sin(k * 2.1))
        wrapped(w, c, axis, 74, a_, b_)
        look = W.unit(-c / 860 + Z * 0.3)                       # with a face on it
        x = W.unit(np.cross(UP, look))
        for e in (-1, 1):
            m = W.unit(look + x * 0.32 * e + UP * 0.18)
            w.plate(c + m * 86, m, UP, (13, 9, 24), RUBY if a_ != RUBY else GOLD)
        for j in (-1, 0, 1):
            m = W.unit(look + x * 0.17 * j - UP * (0.26 - 0.05 * abs(j)))
            w.plate(c + m * 86, m, x, (11, 9, 13), RUBY if a_ != RUBY else GOLD)
    w.part = "pop"
    for k, (la, lo, r) in enumerate(((0.10, 2.36, 128), (0.36, 0.05, 104), (-0.10, -1.28, 118), (0.36, 3.95, 110), (0.52, -2.35, 96))):
        c = at(la, lo) * 830
        d = W.unit(c)
        pop(w, c, W.unit(-d + Z * 0.5), r, (RUBY, JADE, GOLD)[k % 3], W.BLUE, W.unit(-UP + np.cross(UP, d) * 0.35 * (-1) ** k + d * 0.25))
    w.part = "liquorice"                                        # has been to one of these before
    c = at(-0.30, 2.02) * 800
    for j, team in enumerate((JADE, W.BLUE, JADE, W.BLUE, JADE)):
        for i in (-1, 0, 1):
            for m in (-1, 0, 1):
                w.plate(c + X * 56 * i + Z * 56 * m + UP * (38 * j - 76), UP, X, (54, 34, 54), team)
    f = W.unit(Z + X * 0.2)
    s = np.cross(UP, f)
    for e in (-1, 1):
        w.plate(c + Z * 100 + s * 34 * e + UP * 42, Z, X, (40, 14, 13), RUBY)
        w.plate(c + Z * 100 + s * 34 * e + UP * 20, Z, UP, (15, 14, 18), RUBY)
    w.plate(c + Z * 100 - UP * 34, Z, X, (62, 14, 13), RUBY)


def donkey(w):
    """From the inside."""
    w.part = "stick"                                            # turned round three times
    tip = BANG * 700
    limb(w, [BANG * 1120, tip], 44, lambda k, n: GOLD if k // 2 % 2 else RUBY, 40, lambda t: 0.8 + 0.4 * t)
    ball(w, tip, 62, UP, GOLD, 28, 16)
    w.part = "bent"                                             # and the wall comes in a bit
    t, v = W.tangent_pair(BANG)
    for r, lift in ((150, 1000), (215, 1040)):
        many = int(math.tau * r / 62)
        for k in range(many):
            g = math.tau * k / many
            o = t * math.cos(g) + v * math.sin(g)
            w.plate(BANG * lift + o * r, W.unit(BANG - o * 0.9), o, (math.tau * r / many * 0.8, 16, 74), JADE if k % 2 else RUBY)
    w.part = "streamer"                                         # that is why there are streamers
    for k in range(7):
        lo = 0.55 + math.tau * k / 7
        d = at(0, lo)
        for j in range(26):
            g = 0.62 * j
            q = d * 700 + UP * (760 - 24 * j) + (X * math.cos(g) + Z * math.sin(g)) * 54
            if q @ Z > 650 and abs(q[1]) < 260 or np.linalg.norm(q) > 1090 or np.linalg.norm(q) < 500:
                continue
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(q, o, W.unit(np.cross(UP, o) - UP * 0.4), (30, 9, 36), (JADE, GOLD, RUBY)[k % 3])


def build(w):
    toffee(w)
    sweets(w)
    donkey(w)
    rock(w, lambda d: d @ BANG > math.cos(0.17) or any(d @ r > math.cos(0.13) for r in RIPS), rows=26, wide=190)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.2 else GOLD if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.92, -0.70)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "wrapper", "stick", "liquorice", "pop", "wrapped", "bent", "streamer", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 50, UP * 10, UP, 122),
    "toffee": eye(FACE * 1020 + UP * 40, UP * 10, UP, 100),
    "stick": eye(-X * 200 + Z * 960, BANG * 860, UP, 92),
    "liquorice": eye(X * 180 + Z * 980 + UP * 20, at(-0.14, 2.10) * 820, UP, 88),
    "round": eye(X * 560 - Z * 200 + UP * 60, X * 100 - Z * 950, UP, 112),
    "back": eye(-Z * 860 + X * 200 + UP * 60, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Drop", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Earthstar", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Morel", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Charge"), ("Isopod", "Mass"), ("Silkmoth", "Space"), ("Harvestman", "Time"))]
HIVES = []
