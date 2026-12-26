"""The mouth of a great cave, where the same few families made rope for four hundred years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "fourhundredyears"
SEED = 3499
NAME = "It Has a Rude Name"
DESCRIPTION = "It has got a rude name. It has had it since before anybody wrote anything down, and it is to do with the noise that it makes when the water goes out. Then the Queen said that she would like to come to a concert in it, and there was a meeting, and for one day it had a different name. The rope makers did not go to the meeting. They were busy. They lived in here, in little houses that did not need a roof, for four hundred years, and it is a good dry place to make a rope, because a rope wants to be long and it does not want to be rained on. You hook three strands on a wheel. One of you turns the wheel, and the other one walks backwards. The core is the thing that goes in the middle, to keep them apart until it is time. Three go in, one comes out. The pigs did not like the concert."
ORIGIN = {
    "maker": "a very big cave, a very wet country, and a bag of hemp",
    "today": "one strand is not much, and three of them that lean on each other will hold a ship",
    "needs": "three thick strands coming from a wheel, sliding in their grooves over the core and leaving it as one great twisted rope, which goes round and round the whole cave, more ropes hung across the back, coils on the floor, and people walking backwards",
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


RUN = W.unit(np.array([0.93, 0.10, -0.16]))                       # the way the rope is going
SIDE = W.unit(np.cross(RUN, UP))
OVER = np.cross(SIDE, RUN)


def rope(w, pts, r, pitch, teams=(JADE, RUBY, GOLD), step=52, thick=13, hole=lambda p: False, begin=0.0):
    """Three strands that lean on each other."""
    p = W.resample(pts, step)
    n = len(p)
    u = None
    run = 0.0
    for i in range(n):
        t = W.unit(p[min(i + 1, n - 1)] - p[max(i - 1, 0)])
        u = W.unit(W.tangent_pair(t)[0] if u is None else u - t * (u @ t))
        v = np.cross(t, u)
        run += step
        if hole(p[i]):
            continue
        for k, team in enumerate(teams):
            f = begin + math.tau * (run / pitch + k / len(teams))
            o = u * math.cos(f) + v * math.sin(f)
            go = W.unit(t + np.cross(t, o) * math.tau * r / pitch)
            lean = 1 / math.hypot(1, math.tau * r / pitch)
            w.plate(p[i] + o * r, o, go, (math.tau * r / len(teams) * lean * 0.80, thick, step / lean * 0.90), team)


def main_rope(w):
    """Three go in, one comes out."""
    hub = -RUN * 985 + OVER * 40
    w.part = "strand"
    for k, team in enumerate((JADE, RUBY, GOLD)):
        f = math.tau * k / 3 + 0.5
        out = lambda a: SIDE * math.cos(f + a) + OVER * math.sin(f + a)
        w.rod([hub + out(-0.9) * 150 + RUN * 40, -RUN * 700 + out(-0.8) * 150, -RUN * 505 + out(-0.7) * 105], 46, 40, 44, team, normal=Z)
        path = [(-RUN * math.cos(g) + out(-0.7 + 5.6 * g / math.pi) * math.sin(g)) * 486 for g in np.linspace(0.30, math.pi - 0.22, 80)]
        for e in (-1, 1):
            q = []
            for i, c in enumerate(path):
                t = W.unit(path[min(i + 1, 79)] - path[max(i - 1, 0)])
                q.append(c + np.cross(W.unit(c), t) * 31 * e)
            w.rod(q, 52, 34, 46, team, normal=lambda c: W.unit(c))
    w.part = "rope"
    rope(w, [RUN * 540, RUN * 1080], 52, 420, begin=0.9)
    w.part = "wheel"
    face = W.unit(RUN * 0.55 + Z * 0.83)
    w.ring(hub, face, 176, 44, 30, 26, GOLD, face="axis")
    w.ring(hub, face, 50, 44, 40, 9, RUBY, face="axis")
    a, b = W.tangent_pair(face)
    for k in range(6):
        o = a * math.cos(math.tau * k / 6) + b * math.sin(math.tau * k / 6)
        w.rod([hub + o * 78, hub + o * 150], 22, 20, 36, GOLD, normal=face)


def round_and_round(w):
    """For four hundred years."""
    w.part = "coil"
    pts = [at(-1.15 + 2.30 * t, 1.1 + math.tau * 5.0 * t) * 1015 for t in np.linspace(0, 1, 900)]
    rope(w, pts, 56, 430, hole=lambda p: W.unit(p) @ Z > 0.76 or abs(W.unit(p) @ RUN) > 0.955)


def hung(w):
    """It does not want to be rained on."""
    w.part = "hung"
    for x0, y0, x1, y1, z, sag, teams in ((-760, 560, 760, 640, -300, 170, (JADE, JADE, W.BLUE)), (-820, -330, 800, -420, -330, 150, (GOLD, GOLD, W.BLUE)), (-600, 690, 640, 560, 150, 120, (RUBY, RUBY, W.BLUE))):
        q = [np.array([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - sag * 4 * t * (1 - t) * (1 if y0 > 0 else 1.0), z]) for t in np.linspace(0, 1, 30)]
        rope(w, q, 27, 230, teams, step=44, hole=lambda p: np.linalg.norm(p) < 520)


def floor_things(w):
    """The other one walks backwards."""
    w.part = "coils"
    for x, z, n, team in ((-600, 420, 3, JADE), (620, 400, 2, RUBY), (-300, 700, 2, GOLD), (330, 690, 3, JADE)):
        for i in range(n):
            c = np.array([x, -610 + i * 40.0, z])
            w.ring(c, UP, 104, 34, 34, 15, team if i % 2 == 0 else W.BLUE)
            w.ring(c, UP, 62, 34, 34, 9, team if i % 2 == 0 else W.BLUE)
    w.part = "ground"
    for ix in range(-11, 12):
        for iz in range(-1, 12):
            c = np.array([ix * 82.0, -648, iz * 82.0])
            if 660 < np.linalg.norm(c) < 1050 and W.unit(c) @ Z < 0.80:
                w.plate(c, UP, X, (77, 14, 77), W.BLUE)
    w.part = "people"
    for x, y, z, face, coat, k, arms in ((-470, -640, 520, -X, GOLD, 2.0, ((0.9, 0.4), (0.9, 0.2))), (480, -640, 540, -X, JADE, 2.0, ((0.9, 0.4), (0.9, 0.2))), (30, -640, 800, Z, RUBY, 1.7, ((0.3, 1.6), (0.6, 0.2)))):
        person(w, np.array([x, y, z], float), UP, W.unit(face + Z * 0.4), coat, W.BLUE, k, arms)


def build(w):
    floor_things(w)
    main_rope(w)
    round_and_round(w)
    hung(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1120, tall=100, wide=104, bump=lambda d: 0.0)
    w.part = "floor"
    floor(w, RUN, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "people", "wheel", "strand", "rope", "coils", "hung", "coil")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Scales", "cytoplasm": ("Spore", "even"), "sky": "Lattice"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
]
HIVES = []
