"""A den under the snow, in the first week of February."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, turned, angle, line

KEY = "sleptthrough"
SEED = 3911
NAME = "She Slept Through the Whole Thing"
DESCRIPTION = "She went in when the leaves were down. She pulled some branches in after her, and turned round four times, and the snow came and shut the door. That was in November. And some time in January, in the middle of the night, there were three of them. Each one was about as big as a potato. She did not wake up. Well, she opened one eye, and she gave each of them a lick, and she was gone again. They found their own way to the milk. They hum when they are drinking, it sounds like a very small motor boat. They have been climbing on her ever since. One of them has got up on to the top of her head. The core is the mother. She thinks that she has had a funny dream about something warm. In April she is going to stretch, and count, and get a surprise."
ORIGIN = {
    "maker": "a bear, some branches and six feet of snow",
    "today": "if you are warm enough and asleep then the best thing can happen without you",
    "needs": "a low round den with a roof of snow and hanging roots, a bed of branches all round, a great sleeping bear's head for a core with round ears and closed eyes, three small cubs climbing about on her, one little breathing hole with a shaft of light, and snowflakes",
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


def cub(w, c, up, fwd, k, team, nose):
    """About as big as a potato."""
    p0, f, u, s = loose(c, up, fwd)
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    ball(w, p(-24, 36), 42 * k, u, team, 25 * k, 13)
    ball(w, p(30, 62), 32 * k, u, team, 22 * k, 13)
    ball(w, p(58, 54), 13 * k, u, nose, 13 * k, 11)
    for e in (-1, 1):
        w.ring(p(26, 96, 24 * e), f, 11 * k, 13 * k, 13, 7, nose)
        w.plate(p(58, 74, 13 * e), W.unit(f + u * 0.3 + s * 0.3 * e), u, (9 * k, 11, 9 * k), W.BLUE)
        limb(w, [p(8, 26, 24 * e), p(40, 5, 27 * e)], 12 * k, team, 21 * k)
        limb(w, [p(-46, 20, 24 * e), p(-42, 3, 30 * e)], 13 * k, team, 17 * k)


def mother(w):
    """She did not wake up."""
    s = np.cross(UP, FACE)
    w.part = "ear"
    for e in (-1, 1):
        d = W.unit(FACE * 0.34 + UP * 0.80 + s * 0.62 * e)
        for r, tm, h in ((92, GOLD, 498), (50, RUBY, 512)):
            w.ring(d * h, W.unit(FACE + d * 0.7), r, 38, 22, max(8, int(r * 0.15)), tm)
    w.part = "muzzle"
    p, o = spot(FACE, 0, -0.17, 420)
    ball(w, p, 136, o, W.BLUE, 38, 16, skip=lambda q: q @ o < 0.15)
    q, o2 = spot(FACE, 0, -0.10, 566)
    for i in range(-1, 2):
        w.plate(q + s * 27 * i, W.unit(o2 + UP * 0.3), s, (30 if i == 0 else 22, 16, 25), RUBY)
    w.part = "face"
    for e in (-1, 1):
        arc(w, FACE, UP, [(0.21 * e, 0.17), (0.30 * e, 0.11), (0.40 * e, 0.17)], 27, 19, RUBY, lift=488)


def cubs(w):
    """One of them has got up on to the top of her head."""
    s = np.cross(UP, FACE)
    w.part = "cub"
    d = W.unit(UP * 0.97 + FACE * 0.26)
    cub(w, d * 470, UP, W.unit(FACE + s * 0.5), 1.35, JADE, GOLD)
    for x, y, e, tm in ((0.86, -0.36, -1, JADE), (-0.92, -0.14, 1, JADE)):
        c, o = spot(FACE, x, y, 474)
        cub(w, c, W.unit(o + UP * 0.35), W.unit(UP + s * 0.6 * e), 1.35, tm, GOLD)


def bed(w):
    """She pulled some branches in after her."""
    r = np.random.default_rng(12)
    w.part = "branch"
    for k in range(96):
        lo = math.tau * k / 96 + r.uniform(-0.03, 0.03)
        la = -0.36 - 0.27 * (k % 3) + r.uniform(-0.05, 0.05)
        pts = [at(la + 0.05 * math.sin(3 * t + k), lo + (t - 0.5) * 0.46 / math.cos(la)) * (870 + 62 * (k % 4) - 40 * t) for t in np.linspace(0, 1, 5)]
        w.rod(pts, 25, 20, 66, (GOLD, W.BLUE, JADE)[k % 3], normal=lambda q: W.unit(q), taper=lambda t: 1.2 - 0.6 * t)
        if k % 3 == 2:                                           # needles still on it
            for i in range(1, 4):
                g = W.unit(pts[i + 1] - pts[i])
                a = W.unit(pts[i])
                for e in (-1, 1):
                    b = W.unit(np.cross(a, g)) * e
                    w.rod([pts[i] + b * 14, pts[i] + b * 56 + g * 30], 14, 9, 46, JADE, normal=a)


def snow(w):
    """The snow came and shut the door."""
    r = np.random.default_rng(6)
    w.part = "root"
    for k in range(76):
        lo = math.tau * k / 38
        d = at(0.14 + 0.27 * (k % 4), lo)
        if d @ Z > 0.74:
            continue
        a = d * 1080
        long = r.uniform(140, 330)
        pts = [a - UP * long * t + X * 34 * math.sin(3.4 * t + k) + Z * 24 * math.cos(2.6 * t + k) for t in np.linspace(0, 1, 7)]
        w.rod(pts, 22, 18, 46, (RUBY, W.BLUE, GOLD)[k % 3], normal=-d, taper=lambda t: 1.3 - 0.95 * t)
    w.part = "flake"
    for k in range(30):
        d = at(r.uniform(0.02, 0.62), math.tau * k / 30)
        if d @ Z > 0.80:
            continue
        c = d * r.uniform(700, 900)
        a, b = W.tangent_pair(W.unit(d + Z * 0.5))
        for q in range(3):
            v = a * math.cos(math.pi * q / 3) + b * math.sin(math.pi * q / 3)
            for e in (-1, 1):
                w.rod([c + v * 9 * e, c + v * 44 * e], 9, 8, 35, W.BLUE, normal=W.unit(d + Z * 0.5))


HOLE = W.unit(np.array([-0.55, 0.80, 0.22]))


def light(w):
    s, v = W.tangent_pair(HOLE)
    w.part = "hole"
    w.ring(HOLE * 1086, HOLE, 88, 46, 32, 12, W.BLUE, face="axis")
    w.part = "light"
    for q in range(5):
        o = s * math.cos(math.tau * q / 5) + v * math.sin(math.tau * q / 5)
        w.rod([HOLE * 1070 + o * 30, HOLE * 530 + o * 74], 24, 9, 78, GOLD, normal=o)
    w.part = "breath"
    for k in range(5):                                           # and her breath goes out by it
        w.ring(HOLE * (560 + 90 * k) + s * 120, W.unit(HOLE), 24 + 7 * k, 16, 12, 8 + k, JADE)


def build(w):
    mother(w)
    cubs(w)
    light(w)
    snow(w)
    bed(w)
    w.part = "snow"
    courses(w, lambda d, i, k: W.BLUE, base=1138, tall=92, wide=104, bump=lambda d: 26 * math.sin(4 * d[0] + 3 * d[2]) * math.sin(3 * d[1] + 1), hole=lambda d: angle(d, HOLE) < 0.10)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: GOLD if 0.42 < d @ FACE < 0.62 and d[1] < 0.75 else ((JADE if int(6 * d[1] + 9) % 4 == 0 else RUBY) if d @ FACE < -0.2 and int(6 * d[1] + 9) % 2 == 0 else None))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "muzzle", "ear", "cub", "light", "breath", "flake", "root", "hole", "branch")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Snowflake", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "Siskin", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
]
HIVES = []
