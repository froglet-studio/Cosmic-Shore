"""A hole that used to be a hill, with a great many ladders in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, line, Big

KEY = "bigasapea"
SEED = 3617
NAME = "It Was About as Big as a Pea"
DESCRIPTION = "There was a farmer, and he was digging in a post, and he found a bit of gold. It was about as big as a pea. He told his cousin not to tell anybody. That was on the Monday. By the next Monday there were ten thousand men on the farm. Each of them has got a square, and the square is two steps long and two steps wide, and you can dig down as far as you like but you must not dig sideways. So some people are a good deal lower than others. Everything has to be carried out in a sack, up a ladder, and then up another ladder. The hill has gone. It is a hole now, and it is as deep as the hill was high. The core is the pea. The farmer has still got it. He would quite like to have the hill."
ORIGIN = {
    "maker": "a post, a cousin, and a Monday",
    "today": "it is surprising how many people you can get into a secret",
    "needs": "a pit made of hundreds of square shafts, every one a different depth, with long ladders leaning all the way up its sides and people climbing them with sacks, and a very big lump of gold",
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


SIDE_ = 118.0


def depth(ix, iz):
    """Some people are a good deal lower than others."""
    x, z = ix * SIDE_, iz * SIDE_
    r = math.hypot(x, z + 40)
    base = -790 + 0.00092 * max(0.0, r - 250) ** 2
    return base + 62 * ((ix * 7 + iz * 11 + ix * iz) % 4 - 1.5)


def claims(w):
    """The square is two steps long and two steps wide."""
    for ix in range(-9, 10):
        for iz in range(-9, 9):
            y = depth(ix, iz)
            c = np.array([ix * SIDE_, y, iz * SIDE_])
            if np.linalg.norm(c) > 1120 or np.linalg.norm(c) < 520 or W.unit(c) @ Z > 0.80:
                continue
            w.part = "claim"
            w.plate(c, UP, X, (108, 15, 108), GOLD if (ix * 5 + iz * 3) % 13 == 0 else W.BLUE)
            for a, b, (jx, jz) in ((X, Z, (1, 0)), (-X, Z, (-1, 0)), (Z, X, (0, 1)), (-Z, X, (0, -1))):
                drop = y - depth(ix + jx, iz + jz)
                if drop < 30:
                    continue
                n = max(1, int(round(drop / 74)))
                w.part = "side"
                for j in range(n):
                    q = c + a * (SIDE_ / 2 - 4) - UP * (12 + (drop - 14) * (j + 0.5) / n)
                    if 470 < np.linalg.norm(q) < 1130:
                        w.plate(q, a, b, ((drop - 14) / n * 0.90, 13, 104), JADE if j == 0 and (ix + 2 * iz) % 3 == 0 else W.BLUE)


def ladder(w, a, b, team, climbers, seed):
    """Up a ladder, and then up another ladder."""
    t = W.unit(b - a)
    s = W.unit(np.cross(t, W.unit(-a - b)))
    n = np.cross(s, t)
    long = np.linalg.norm(b - a)
    w.part = "ladder"
    for e in (-1, 1):
        w.rod([a + s * 40 * e, b + s * 40 * e], 15, 13, 56, team, normal=n)
    for k in range(int(long / 44)):
        w.rod([a + t * (22 + 44 * k) - s * 30, a + t * (22 + 44 * k) + s * 30], 11, 11, 60, team, normal=n)
    for k in range(climbers):
        c = a + t * long * (k + 0.6) / climbers + n * 30
        w.part = "digger"
        coat = (JADE, GOLD, RUBY)[(k + seed) % 3]
        limb(w, [c + t * 8, c + t * 44], 12, coat if coat != team else W.BLUE, 18)
        ball(w, c + t * 62 + n * 2, 12, t, GOLD if coat != GOLD else JADE, 13, 7)
        for e in (-1, 1):
            w.rod([c + s * 9 * e, c + s * 11 * e - t * (34 - 14 * ((k + (e > 0)) % 2)) - n * 8], 9, 9, 20, W.BLUE, normal=s)
            w.rod([c + t * 40 + s * 15 * e, c + t * (62 + 12 * e) + s * 19 * e - n * 12], 7, 7, 18, coat, normal=s)
        w.part = "sack"
        ball(w, c + t * 34 + n * 34, 21, t, GOLD, 18, 9, tall=1.2)


def build(w):
    r = np.random.default_rng(6)
    for k in range(22):                                         # as many as will lean
        lo = math.tau * (k + 0.25) / 22
        d0, d1 = at(-0.66, lo), at(0.30 + 0.10 * (k % 3), lo + 0.10)
        if d1 @ Z > 0.74 or d0 @ Z > 0.76:
            continue
        ladder(w, d0 * 830, d1 * 1055, RUBY if k % 2 else JADE, 5, k)
    claims(w)
    w.part = "lump"
    for k, d in enumerate(W.fibonacci(17)):                     # the pea
        if k % 2 or d @ FACE > 0.4:
            q = W.unit(d + W.unit(r.normal(0, 1, 3)) * 0.2)
            ball(w, q * 420, r.uniform(74, 128), q, GOLD, 48, 13, skip=lambda o, q=q: o @ q < 0.05)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.62, hi=0.52, base=1130, tall=84, wide=96, bump=lambda d: 10 * (int(math.asin(d[1]) * 9) % 2))
    w.part = "rim"
    for k in range(66):
        d = at(0.56, math.tau * k / 66)
        if d @ Z < 0.80:
            w.plate(d * 1108, UP, W.unit(np.cross(UP, d)), (74, 15, 84), JADE)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: GOLD if d @ FACE > 0.55 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "digger", "sack", "ladder", "lump", "rim", "claim")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pumice", "membrane": "Rungs", "cytoplasm": ("Culture", "layers"), "sky": "Ifyouwouldntmind"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "WeaverBird", "element": "Space", "count": 4},
]
HIVES = []
