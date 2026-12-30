"""The place behind the television, where all of the wires go."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, limb, loose, turned

KEY = "oneisthefridge"
SEED = 2531
NAME = "One of These Is the Fridge"
DESCRIPTION = "Nobody comes round here. There is a sock, and there is a Christmas card from two people called Jan and Geoff. The rest of it is wires. They were all quite straight when they went in. They have been left alone in the dark, with nothing to do, and that is what happens. One of them is the lamp. One of them is the thing that you talk to. One of them goes to nothing, it goes round three times and comes back, and it has been plugged in since the spring of the year before last. One of them is the fridge, and nobody can remember which one, and so nobody is allowed to pull any of them out. The core is the socket. It has always looked surprised. It is not surprised at all. It was made like that. It has had sixteen things in it since the summer, and it gets warm, and it would like you to know that there is such a thing as too many."
ORIGIN = {
    "maker": "sixteen things that wanted to be on",
    "today": "nobody leaves a wire straight, and nobody ties a knot in it",
    "needs": "sixteen thick cables that loop round and round one another between the wall and the core, with plugs on the ends of them, and a socket with a surprised face",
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



def wires(w):
    """They have been left alone in the dark, with nothing to do."""
    rng = np.random.default_rng(SEED)
    for k in range(16):
        team = (GOLD, JADE, RUBY, W.BLUE)[k % 4]
        axis = W.unit(np.array([rng.uniform(-0.75, 0.75), 1.0, rng.uniform(-0.75, 0.75)]))
        a, b = W.tangent_pair(axis)
        far = 600 + 25 * k
        start, long = math.tau * k / 16 * 5, math.tau * rng.uniform(0.62, 1.15)
        pts = []
        n = 46
        for i in range(n + 1):
            t = i / n
            g = start + long * t
            lift = 0.16 * math.sin(3 * g + k) + 0.10 * math.sin(5 * g + 2 * k)
            d = W.unit(a * math.cos(g) + b * math.sin(g) + axis * lift)
            off = math.acos(max(-1.0, min(1.0, float(d @ Z))))  # they keep out of its face
            d = W.unit(W.unit(d - Z * (d @ Z)) * math.sin(0.66 + off * 0.79) + Z * math.cos(0.66 + off * 0.79))
            end = max(0.0, (abs(t - 0.5) - 0.40) / 0.10)
            pts.append(d * (far + (1000 - far) * end * end * (3 - 2 * end)))
        w.part = "wire"
        p = W.resample(pts, 66)
        for m0, m1 in zip(p, p[1:]):
            w.ring((m0 + m1) / 2, W.unit(m1 - m0), 21 if k % 3 else 26, float(np.linalg.norm(m1 - m0)) * 0.94, 12, 5, team, fill=0.94)
        for q, back in ((pts[0], pts[2]), (pts[-1], pts[-3])):  # and a plug on each end
            plug(w, q, W.unit(q - back), (W.BLUE, RUBY, GOLD, JADE)[(k + 1) % 4])


def plug(w, c, go, team):
    d = W.unit(c)
    w.part = "plug"
    u, v = W.tangent_pair(d)
    turned(w, d * 985, d, [(0, 18), (14, 40), (34, 46)], lambda t, f: team, 18, 26, 9)
    w.part = "plate"
    for i in range(-1, 2):
        for j in range(-1, 2):
            w.plate(d * 1040 + u * i * 62 + v * j * 62, d, u, (58, 12, 58), W.BLUE if i or j else team)


def socket(w):
    """It has always looked surprised."""
    f, s = Z, -X
    w.part = "socket"
    for i in range(-5, 6):                                      # a square plate, with its corners rounded off
        for j in range(-5, 6):
            x, y = i * 0.115, j * 0.115
            if abs(i) == 5 and abs(j) == 5:
                continue
            d = W.unit((f * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))
            edge = max(abs(i), abs(j)) == 5
            eye = abs(j + 0.5) < 1.1 and abs(i) in (2, 3)
            mouth = i == 0 and 2 <= j <= 4
            team = W.BLUE if edge else RUBY if eye or mouth else GOLD
            w.plate(d * (474 if not (eye or mouth) else 466), d, UP - d * (UP @ d), (51, 16, 51), team)
    for e in (-1, 1):
        d = W.unit(f + s * e * 0.86 + UP * 0.0)
        w.ring(W.unit(f + s * e * 0.50 + UP * 0.66) * 488, W.unit(f + s * e * 0.50 + UP * 0.66), 13, 6, 15, 12, JADE, fill=0.95)


def card(w):
    """There is a sock."""
    w.part = "sock"
    d = at(-0.56, math.pi / 2 - 0.95)
    c = d * 900
    _p, f, u, s = loose(c, UP, -d)
    limb(w, [c + u * 170, c + u * 60, c + u * 10 + f * 20, c + u * 4 + f * 110], 40, JADE, 26, lambda t: 1.0 - 0.15 * t)
    for i in range(3):
        w.ring(c + u * (150 - 24 * i), u, 45, 10, 14, 10, RUBY if i % 2 else GOLD, fill=0.95)
    w.part = "card"
    d = at(-0.56, math.pi / 2 + 0.95)
    c = d * 900
    _p, f, u, s = loose(c, UP, -d)
    for e in (-1, 1):
        g = W.unit(s * e + f * -0.5)
        n = np.cross(g, u)
        for i in range(4):
            for j in range(5):
                tree = abs(i - 1.5) < 1.7 - 0.45 * j and e == 1
                w.plate(c + g * (22 + 36 * i) + u * (20 + 36 * j), n, u, (33, 9, 33), JADE if tree else (RUBY if e == 1 else W.BLUE))


def build(w):
    socket(w)
    wires(w)
    card(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "socket", "wire", "plug", "plate", "sock", "card")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bronchi", "membrane": "Notsomuchmustard", "cytoplasm": ("Kitchen", "clumps"), "sky": "Robots"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "StranglerFig", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Weaver", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Centipede", "element": "Space", "count": 2},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
