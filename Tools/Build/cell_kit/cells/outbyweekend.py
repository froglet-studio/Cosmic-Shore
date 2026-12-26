"""A hole in the desert with gas coming up in it, that somebody put a match to."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "outbyweekend"
SEED = 3541
NAME = "It Will Be Out by the Weekend"
DESCRIPTION = "They were drilling, and the ground gave a cough, and the drill went down the hole, and the hut went down after it, and the kettle. Nobody was hurt. But there was a smell of gas. Somebody very clever did a sum, and he said that the thing to do was to light it. It would burn off. It would be out by the weekend. That was more than fifty years ago. He did not say which weekend. People come and camp next to it now. They have brought chairs. You can do a sausage from quite a long way off, if you have got the stick for it. There is a camel who comes for the warm. The core is the gas ring. It has never been so popular. The drill is still down there, and so is the kettle, and the kettle has been ready for a very long time."
ORIGIN = {
    "maker": "some gas, a drill, and a sum",
    "today": "be careful what you set fire to on a Thursday",
    "needs": "ledge under ledge of a great round pit with flames standing up on every one of them, a drilling tower lying across it, a core like the ring on a cooker, and people along the edge with sausages on sticks",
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


def flame(w, foot, tall, wide, k, out=None, teams=(GOLD, RUBY)):
    """It would burn off."""
    out = W.unit(-np.array([foot[0], 0.0, foot[2]])) if out is None else out
    side = W.unit(np.cross(UP, out))
    for n, (s, team) in enumerate(zip((1.0, 0.56), teams)):
        pts = [foot + out * 19 * n + UP * tall * s * t + side * wide * 0.42 * math.sin(3.6 * t + k) * t for t in np.linspace(0, 1, 9)]
        w.rod(pts, wide * s, 12, max(20, tall * s / 5), team, normal=out, taper=lambda t: max(0.16, (1.0 - t) ** 0.75 * (0.62 + 0.9 * t)))


def pit(w):
    """The ground gave a cough."""
    w.part = "flame"
    r = np.random.default_rng(5)
    for i, la in enumerate((-0.98, -0.72, -0.48, -0.25, -0.03, 0.18)):
        n = int(math.tau * math.cos(la) * 1000 / 150)
        for k in range(n):
            lo = math.tau * (k + 0.5 * (i % 2) + 0.22 * r.uniform(-1, 1)) / n
            d = at(la, lo)
            if d @ Z > 0.78:
                continue
            foot = d * (1062 - 4 * i)
            foot = foot - UP * 26
            flame(w, foot, r.uniform(140, 235), r.uniform(72, 98), k * 1.7, teams=(GOLD, RUBY) if (k + i) % 4 else (RUBY, GOLD))


def ring_of_gas(w):
    """The core is the gas ring."""
    w.part = "gas"
    for la, n, tall in ((-0.10, 34, 120), (0.36, 30, 120), (0.80, 20, 120)):
        for k in range(n):
            d = at(la, math.tau * (k + (0.5 if la > 0.2 else 0)) / n)
            e = W.unit(UP - d * (d @ UP))
            pts = [d * (466 + 30 * t) + e * tall * t for t in np.linspace(0, 1, 5)]
            w.rod(pts, 48, 12, 32, JADE, normal=d, taper=lambda t: max(0.2, 1.0 - 0.8 * t))


def drill(w):
    """The drill went down the hole."""
    w.part = "drill"
    a, b = np.array([-820.0, -560, -230]), np.array([330.0, 610, -800])
    t_ = W.unit(b - a)
    x = W.unit(np.cross(t_, Z))
    y = np.cross(t_, x)
    long = np.linalg.norm(b - a)
    half = lambda t: 96 - 62 * t
    for sx in (-1, 1):
        for sy in (-1, 1):
            w.rod([a + t_ * long * t + (x * sx + y * sy) * half(t) for t in (0, 0.5, 1)], 20, 20, 52, RUBY, normal=y)
    for k in range(13):
        t0, t1 = (k + 0.08) / 13, (k + 0.92) / 13
        for m, s in ((x, y), (y, x)):
            for e in (-1, 1):
                p, q = a + t_ * long * t0 + m * e * half(t0) + s * half(t0) * 0.74, a + t_ * long * t1 + m * e * half(t1) - s * half(t1) * 0.74
                w.rod([p, q], 13, 13, 40, RUBY, normal=m)


def edge(w):
    """They have brought chairs."""
    for k, x in enumerate((-0.95, -0.72, -0.30, 0.02, 0.34, 0.70, 0.96)):
        lo = -math.pi / 2 + x * 1.7
        d = at(0.43, lo)
        foot = d * 1010
        inn = W.unit(-np.array([d[0], 0, d[2]]))
        w.part = "chair"
        w.plate(foot - UP * 9, UP, inn, (92, 14, 88), W.BLUE)
        w.part = "people"
        person(w, foot, UP, inn, (JADE, RUBY, JADE, GOLD)[k % 4], W.BLUE, 1.25, ((0.8, 0.3), (0.9, 0.5)))
        w.part = "sausage"
        tip = foot + inn * 235 + UP * 74
        w.rod([foot + inn * 56 + UP * 96, tip], 9, 9, 48, W.BLUE, normal=UP)
        w.rod([tip + inn * 8 - UP * 1, tip + inn * 62 + UP * 5], 22, 22, 28, RUBY, normal=UP)


def build(w):
    drill(w)
    edge(w)
    pit(w)
    ring_of_gas(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-math.pi / 2, hi=0.40, base=1128, tall=92, wide=98)
    w.part = "ledge"
    for la in (-0.98, -0.72, -0.48, -0.25, -0.03, 0.18):
        n = int(math.tau * math.cos(la) * 1090 / 104)
        for k in range(n):
            d = at(la, math.tau * (k + 0.5) / n)
            if d @ Z < 0.78:
                h = W.unit(np.array([d[0], 0, d[2]]))
                w.plate(d * 1070 - UP * 40, UP, h, (96, 14, 56), W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "people", "sausage", "drill", "gas", "flame", "chair")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Columns", "cytoplasm": ("Spore", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Firefly", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
]
HIVES = []
