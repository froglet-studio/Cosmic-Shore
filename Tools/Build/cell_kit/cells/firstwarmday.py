"""A crack in some limestone, under a field, that has been full since October."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "firstwarmday"
SEED = 3637
NAME = "On the First Warm Day"
DESCRIPTION = "It is forty below up there in the winter. So they go down the hole. It is not a very big hole. There are about nine thousand of them. They get as deep as they can, and they lie on top of one another, and nobody says anything until April. And then one morning a bit of sun comes down and touches the one at the top, and he gives the one under him a nudge. By dinner time it looks as if the ground has started to boil. The people from the village have put a fence round it with some chairs. They do not bite. They would like to get past. The core is the ones in the middle. They have been in the middle since October, and it is lovely and warm in there, and they have not yet been told that they can come out."
ORIGIN = {
    "maker": "a hard winter and one good hole",
    "today": "it is easier to be fond of a snake when there is one of it",
    "needs": "hundreds of long striped snakes winding over a ball of snakes, pouring up the walls of a stone pit in streams toward a round bright opening, with their heads up",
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


def snake(w, pts, r, team, stripe, head=True, out=None):
    """They would like to get past."""
    p = W.resample(pts, 36)
    n = len(p) - 1
    for i, (a, b) in enumerate(zip(p, p[1:])):
        t = W.unit(b - a)
        c = (a + b) / 2
        o = W.unit(c) if out is None else out(c)
        o = W.unit(o - t * (o @ t))
        s = np.cross(o, t)
        k = r * min(1.0, 0.25 + 3.2 * (i + 0.5) / n)
        for g, tm in ((-1.0, team), (0.0, stripe if i % 2 else team), (1.0, team)):
            q = o * math.cos(g) + s * math.sin(g)
            w.plate(c + q * k * 0.62, q, t, (k * 0.84, 10, np.linalg.norm(b - a) * 0.93), tm)
    if head:
        t = W.unit(p[-1] - p[-3])
        o = W.unit(p[-1]) if out is None else out(p[-1])
        o = W.unit(o - t * (o @ t))
        s = np.cross(o, t)
        w.plate(p[-1] + t * 26 + o * r * 0.5, o, t, (r * 1.75, r * 0.9, 44), stripe)
        for e in (-1, 1):
            w.plate(p[-1] + t * 30 + o * r * 1.15 + s * r * 0.62 * e, W.unit(o + s * e), t, (10, 8, 12), W.BLUE)


def ball_of(w):
    """The core is the ones in the middle."""
    w.part = "tangle"
    r = np.random.default_rng(31)
    for k in range(30):
        axis = W.unit(r.normal(0, 1, 3))
        a, b = W.tangent_pair(axis)
        tilt = r.uniform(-0.5, 0.5)
        start = math.tau * r.random()
        long = r.uniform(1.5, 2.9)
        R = 474 + 30 * (k % 3)
        pts = []
        for t in np.linspace(0, 1, 40):
            g = start + long * t
            la = tilt + 0.17 * math.sin(7 * g + k)
            pts.append(((a * math.cos(g) + b * math.sin(g)) * math.cos(la) + axis * math.sin(la)) * R)
        team = (JADE, RUBY, GOLD)[k % 3]
        snake(w, pts, 22, team, W.BLUE, head=k % 2 == 0)


def streams(w):
    """By dinner time it looks as if the ground has started to boil."""
    w.part = "stream"
    r = np.random.default_rng(33)
    for k in range(66):
        lo = math.tau * (k + 0.5 * r.random()) / 66
        la0, la1 = r.uniform(-1.15, -0.35), r.uniform(0.18, 0.92)
        if at(0.0, lo) @ Z > 0.80:
            la1 = -0.62
        if la1 - la0 < 0.3:
            continue
        ph = r.uniform(0, 6)
        pts = [at(la0 + (la1 - la0) * t, lo + 0.050 * math.sin(11 * (la1 - la0) * t + ph) / max(0.3, math.cos(la0 + (la1 - la0) * t))) * (1070 - 8 * (k % 2)) for t in np.linspace(0, 1, 60)]
        team = (JADE, GOLD, RUBY, JADE, RUBY, GOLD)[(k // 3) % 6]
        snake(w, pts, 19, team, W.BLUE, out=lambda c: -W.unit(c))


def up_and_looking(w):
    """He gives the one under him a nudge."""
    w.part = "neck"
    for x, z, h, team in ((-430, 560, 470, RUBY), (470, 520, 520, JADE), (-650, 250, 520, GOLD), (690, 180, 460, RUBY), (0, 760, 210, GOLD)):
        foot = np.array([x, -700.0, z])
        lean = W.unit(np.array([-x * 0.4, 0, 300]))
        pts = [foot + UP * h * t + lean * 60 * math.sin(3.6 * t) + X * 22 * math.sin(6 * t) for t in np.linspace(0, 1, 16)] + [foot + UP * (h + 26) + lean * 24, foot + UP * (h + 20) + lean * 96]
        limb(w, pts[:-1], 25, team, 30, lambda t: 1.15 - 0.4 * t)
        q, f, u, s = loose(pts[-1], UP, lean)
        ball(w, q(-20, 0), 33, u, team, 22, 11, tall=0.8)
        for e in (-1, 1):
            w.plate(q(0, 14, 25 * e), W.unit(s * e + f * 0.6), u, (16, 9, 18), GOLD if team != GOLD else JADE)
        w.rod([q(16, -8), q(58, -12)], 8, 7, 22, RUBY if team != RUBY else GOLD, normal=u)
        for e in (-1, 1):
            w.rod([q(62, -12, 2 * e), q(84, -14, 14 * e)], 7, 6, 20, RUBY if team != RUBY else GOLD, normal=u)


def build(w):
    up_and_looking(w)
    ball_of(w)
    streams(w)
    w.part = "people"
    for k in range(5):
        d = at(1.02, math.pi * (1.12 + 0.19 * k))
        person(w, d * 1040, UP, W.unit(-np.array([d[0], 0, d[2]])), (JADE, RUBY, GOLD)[k % 3], W.BLUE, 1.0, ((0.7, 0.4), (0.7, 0.6)))
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-math.pi / 2, hi=0.96, base=1132, tall=88, wide=98)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "people", "neck", "tangle", "stream")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Scales", "cytoplasm": ("Pappus", "streams"), "sky": "Nursery"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "WeaverBird", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
