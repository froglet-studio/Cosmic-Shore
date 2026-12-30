"""A tunnel that goes up and up inside a hill, with one big round stone in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, limb, loose, stare, turned

KEY = "nearlythattime"
SEED = 1999
NAME = "He Nearly Had It That Time"
DESCRIPTION = "He pushes it up, and it rolls down. That is the arrangement. The core is the stone. It has been going up this hill for three thousand years with the same man behind it, and it has got to know him quite well. He talks. He had a brother. He does not care for olives. It takes most of the day, and near the top there is a window, and you can see the sea. Then he puts his hand up to shade his eyes, which is his mistake, every time, and off it goes. It is very sorry. It bounces. There is a groove now. The snails have learned what time to be out of it. He is coming down after it, with his hands in his pockets, and he is whistling. Nobody has asked the stone. It could stop at the top. It has thought about it. Then what would they talk about."
ORIGIN = {
    "maker": "a hill, a stone, and an arrangement",
    "today": "two who go up and down together for long enough have a life",
    "needs": "one long road winding up round the inside of a hill with a groove worn in it, a man with his hands in his pockets, and a window with the sea in it",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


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


def way(t):
    """Up and up. t runs from the bottom to the window."""
    g = 0.55 + math.tau * 2.35 * t
    la = -1.02 + 1.98 * t
    return at(la, g) * 985


def road(w):
    """There is a groove now."""
    P = W.resample([way(t) for t in np.linspace(0, 1, 500)], 74)
    n = len(P) - 1
    for i, (a, b) in enumerate(zip(P, P[1:])):
        q = (a + b) / 2
        if q[2] > 700 and abs(q[0]) < 360 and abs(q[1]) < 330:
            continue
        go = W.unit(b - a)
        o = W.unit(q - UP * q[1])
        out = W.unit(o - go * float(o @ go))
        up = W.unit(np.cross(go, out))
        up = up if up[1] > 0 else -up
        w.part = "road"
        for j, lift, tilt, team in ((-1.5, 12, 0.34, GOLD), (-0.5, -8, 0.10, JADE), (0.5, -8, -0.10, JADE), (1.5, 12, -0.34, GOLD)):
            w.plate(q + out * 58 * j + up * lift, W.unit(up + out * tilt), go, (55, 22, 70), team if i % 5 or team == GOLD else W.BLUE)
        w.part = "bank"
        if i % 2 == 0:
            for m in range(2):
                c = q + out * 58 * -2.2 - up * (34 + 58 * m) + go * 20 * m
                if np.linalg.norm(c) > 520:
                    w.plate(c, -out, go, (55, 24, 84), W.BLUE)
        if i % 9 == 4:                                          # they have learned what time to be out of it
            w.part = "snail"
            c = q + out * 58 * 2.5 + up * 40
            if np.linalg.norm(c) < 1120:
                w.ring(c + up * 12, out, 22, 20, 20, 9, RUBY, fill=0.93)
                w.ring(c + up * 12, out, 7, 13, 24, 5, GOLD, fill=0.93)
                limb(w, [c - go * 34 - up * 16, c + go * 26 - up * 16, c + go * 48 + up * 8], 9, JADE, 22)
                for e in (-1, 1):
                    limb(w, [c + go * 50 + up * 14, c + go * 56 + up * 36 + out * 9 * e], 3.5, JADE, 20)


def man(w):
    """With his hands in his pockets."""
    w.part = "man"
    c = at(-0.08, 0.36) * 800
    p, f, u, s = loose(c, UP, W.unit(Z * 0.75 - X * 0.8))
    k = 2.15
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    limb(w, [q(0, -40), q(0, 0), q(2, 42)], 30 * k, GOLD, 32, lambda t: 1.05 - 0.2 * t)
    turned(w, q(0, -72), UP, [(0, 44 * k), (34 * k, 33 * k)], lambda t, a: RUBY, course=26, pane=30, thick=10)
    h = q(6, 76)
    ball(w, h, 27 * k, UP, JADE, 22, 10)
    for i in range(5):
        x = (i - 2) * 0.42
        d = W.unit(f * math.cos(x) + s * math.sin(x) - u * 0.55)
        limb(w, [h + d * 26 * k, h + d * 40 * k - u * 22], 9 * k, RUBY, 22)
    w.ring(h + W.unit(f - u * 0.18) * 30 * k, W.unit(f - u * 0.18), 8, 11, 12, 6, GOLD, fill=0.93)               # whistling
    for e in (-1, 1):
        m = W.unit(f + s * 0.42 * e + u * 0.22)
        w.ring(h + m * 28 * k, m, 7, 11, 9, 6, RUBY, fill=0.93)
        limb(w, [q(2, 30, 30 * e), q(-12, -4, 48 * e), q(12, -34, 34 * e)], 9.5 * k, JADE, 26)
        limb(w, [q(0, -72, 16 * e), q(14 * e, -106, 17 * e), q(18 * e, -140, 17 * e)], 11 * k, JADE, 28)
        w.plate(q(18 * e + 12, -148, 17 * e), u, f, (32, 14, 58), RUBY)
    for i in range(5):                                          # a tune
        a = h + f * (76 + 48 * i) + u * (22 + 26 * math.sin(i * 1.5)) * 1.4
        w.plate(a, s, W.unit(f + u * 0.4), (20, 12, 25), GOLD if i % 2 else RUBY)
        w.plate(a + u * 30 + f * 12, s, u, (6, 8, 52), GOLD if i % 2 else RUBY)


def window(w):
    """You can see the sea."""
    w.part = "window"
    d = at(0.44, 2.42)
    c = d * 1040
    n = W.unit(-d + Z * 0.5)
    s = W.unit(np.cross(UP, n))
    u = np.cross(n, s)
    for r, team, wide in ((206, RUBY, 44), (166, GOLD, 26)):
        many = int(math.tau * r / 54)
        for i in range(many):
            g = math.tau * i / many
            o = s * math.cos(g) + u * math.sin(g)
            w.plate(c + o * r, n, o, (math.tau * r / many * 0.93, 38, wide), team)
    for j in range(-3, 1):                                      # the sea
        half = math.sqrt(150 ** 2 - (40 * j - 6) ** 2) if abs(40 * j - 6) < 150 else 0
        m = max(1, int(2 * half / 50))
        for i in range(m):
            x = (i + 0.5) / m * 2 * half - half
            w.plate(c + s * x + u * (40 * j - 6 + 7 * math.sin(i * 1.7 + j)) - n * 10, n, W.unit(s + u * 0.22 * math.cos(i * 1.7 + j)), (30, 12, 2 * half / m * 0.92), JADE)
    ball(w, c + u * 74 + s * 40, 34, u, GOLD, 22, 9)
    for x, h in ((-60, 60), (-34, 40)):                         # somebody is going somewhere
        w.plate(c + s * x + u * (34 + h / 2) + n * 6, n, u, (24, 8, h), W.BLUE)


def stone(w):
    """Nobody has asked the stone."""
    w.part = "face"
    f, s = FACE, np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e, 0.06, ((22, JADE, 42), (60, W.BLUE, 32), (84, GOLD, 18)))
        limb(w, [dirn(0.12 * e, 0.42) * 490, dirn(0.30 * e, 0.40) * 494, dirn(0.48 * e, 0.26) * 488], 15, GOLD, 38)
    arc(w, FACE, UP, [(-0.24, -0.26), (-0.10, -0.35), (0.10, -0.35), (0.24, -0.26)], 26, 22, JADE)
    w.part = "chip"                                             # it bounces
    for i, d in enumerate(W.fibonacci(40)):
        if d @ FACE > 0.55:
            continue
        r = 26 + 30 * abs(math.sin(i * 2.1))
        w.plate(d * 474, d, W.tangent_pair(d)[0], (r * 2, 18, r * 1.5), GOLD if i % 4 == 0 else W.BLUE)
    for i in range(10):
        d = dirn(-0.30 + 0.08 * i, 0.66 + 0.05 * math.sin(i * 2.4))
        w.plate(d * 480, d, UP, (22, 18, 44), JADE)


def build(w):
    stone(w)
    man(w)
    window(w)
    road(w)
    rock(w, lambda d: d @ at(0.44, 2.42) > 0.985, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.90, -0.98)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "man", "window", "chip", "road", "snail", "bank", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "man": eye(at(0.05, 1.20) * 920, at(-0.10, 0.52) * 860, UP, 88),
    "window": eye(at(0.10, 1.75) * 900, at(0.40, 2.42) * 1000, UP, 84),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Basalt", "membrane": "Pendulums", "cytoplasm": ("Grain", "streams"), "sky": "Rifling"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Scarab", "element": "Mass", "count": 2},
    {"species": "Ram", "element": "Time", "count": 4},
    {"species": "Kestrel", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Owl", "element": "Mass", "count": 3},
]
HIVES = []
