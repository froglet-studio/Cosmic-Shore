"""A very cold cupboard, with a very thick door, and everything in it is snow."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "lastbreathed"
SEED = 3889
NAME = "A Mammoth Breathed That Last"
DESCRIPTION = "It is not for food. It says so on the door. It is minus thirty-six, and you may stay for twenty minutes, and you must sign the book. They went to the bottom of the world and drilled straight down for two miles, and they brought all of it up in sticks, and here it is. Each stick is as long as a bath. If you hold one up to the light then there are lines on it, dark, pale, dark, pale. That is summer and that is winter. There is a grey line where a mountain blew up. And in between there are bubbles. The snow shut the door on them. That is real air. The core is the oldest bubble there is. It has been holding its breath for eight hundred thousand years. The last one to use it was a mammoth, and it was only a sigh. It would like to be let out, but it does not want to be any trouble."
ORIGIN = {
    "maker": "snow on top of snow, and a long drill",
    "today": "if you are quiet and very cold then you can keep a day for ever",
    "needs": "a round cold store with racks up every wall full of the ends of long tubes of ice, each with bands of colour round it, some pulled out on arms, a tall drill coming down through the roof, people in very big coats holding sticks of ice up to the light, trolleys, and strings of bubbles",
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


def stick(w, a, go, long, r, seed):
    """That is summer and that is winter."""
    n = int(long / 34)
    rr = np.random.default_rng(seed)
    v = int(rr.integers(1, 6))
    for i in range(n):
        team = GOLD if (i + seed) % 9 == v else (JADE if (i + seed) % 2 else W.BLUE)
        w.ring(a + go * (i + 0.5) * 34, go, r, 31, 13, 8, team)


def racks(w):
    n = 0
    for j in range(9):
        la = -0.72 + 0.17 * j
        m = max(6, int(35 * math.cos(la)))
        w.part = "rack"
        N = max(8, int(math.tau * math.cos(la) * 1090 / 110))
        for k in range(N):
            d = at(la - 0.085, math.tau * k / N)
            if d @ Z < 0.80:
                w.plate(d * 1078, UP, np.cross(UP, d), (54, 13, math.tau * math.cos(la) * 1078 / N * 0.93), RUBY)
        for k in range(m):
            lo = math.tau * (k + 0.5 * (j % 2)) / m
            d = at(la, lo)
            if d @ Z > 0.77:
                continue
            w.part = "end"
            team = (JADE, W.BLUE, JADE, GOLD, W.BLUE)[(k * 3 + j) % 5]
            out = (n * 7) % 11 == 0
            w.ring(d * 1092, d, 47, 27, 36, 13, team)
            w.ring(d * 1096, d, 24, 22, 26, 8, W.BLUE if team != W.BLUE else JADE)
            if out:
                w.part = "pulled"
                h = W.unit(np.array([d[0], 0, d[2]]))
                stick(w, d * 1072, -W.unit(d), 300, 40, n)
            n += 1


def drill(w):
    """They drilled straight down for two miles."""
    w.part = "drill"
    a = np.array([0, 1090.0, 0.0])
    for i in range(13):
        c = UP * (1080 - 42 * i)
        w.ring(c, UP, 62, 38, 15, 11, JADE if i % 2 else W.BLUE)
    pts = [UP * (1070 - 4.05 * i) + (X * math.cos(i * 0.32) + Z * math.sin(i * 0.32)) * 90 for i in range(125)]
    w.rod(pts, 38, 14, 44, GOLD, normal=UP)
    for k in range(6):
        f = math.tau * k / 6
        o = X * math.cos(f) + Z * math.sin(f)
        w.rod([UP * 566 + o * 74, UP * 512 + o * 62], 30, 24, 52, RUBY, normal=o, taper=lambda t: 1.2 - 0.7 * t)


def coats(w):
    """You may stay for twenty minutes."""
    y = -700.0
    for x, z, coat, look in ((-440, 420, RUBY, 1), (440, 420, GOLD, -1), (-640, -80, GOLD, 1), (640, -80, RUBY, -1), (-330, -560, RUBY, 1), (330, -560, GOLD, -1)):
        k = 2.0
        c = np.array([float(x), y, float(z)])
        p0, f, u, s = loose(c, UP, W.unit(np.array([look * 0.5, 0, 0.85])))
        p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
        w.part = "coat"
        for h, r in ((26, 30), (50, 33), (74, 30)):
            w.ring(p(0, h), u, r * k, 23 * k, 15, 11, coat)
        w.ring(p(4, 102), W.unit(f + u * 0.1), 21 * k, 17 * k, 22 * k, 11, W.BLUE)
        w.plate(p(6, 102), f, u, (22 * k, 14, 22 * k), JADE)
        for e in (-1, 1):
            limb(w, [p(0, 14, 13 * e), p(0, 0, 13 * e)], 10 * k, W.BLUE, 13 * k)
            limb(w, [p(6, 82, 30 * e), p(24, 106, 42 * e), p(26, 134, 42 * e)], 10 * k, coat, 22 * k)
        w.part = "stick"
        stick(w, p(28, 144, -84), s, 168 * k, 11 * k, int(abs(x) + z) % 7)


def bubbles(w):
    """That is real air."""
    w.part = "bubble"
    r = np.random.default_rng(9)
    for k in range(64):
        t = k / 64
        a = 3 * math.tau * t
        d = at(-0.75 + 1.55 * t, a)
        if d @ Z > 0.82:
            continue
        R = r.uniform(18, 46)
        c = d * r.uniform(620, 760)
        f = W.unit(Z + 0.3 * r.normal(0, 1, 3))
        w.ring(c, f, R, 15, 13, max(6, int(R * 0.32)), (JADE, GOLD, RUBY)[k % 3])


def sigh(w):
    """It was only a sigh."""
    s = np.cross(UP, FACE)
    w.part = "gleam"
    for e, a0, a1, th in ((1, 0.5, 1.45, 0.80), (1, 0.7, 1.15, 0.66)):
        pts = [W.unit(FACE * math.cos(th) + (s * -math.cos(a) + UP * math.sin(a)) * math.sin(th)) * 486 for a in np.linspace(a0, a1, 9)]
        w.rod(pts, 34, 18, 48, GOLD, normal=lambda q: W.unit(q))
    w.part = "cheek"
    for e in (-1, 1):
        p, o = spot(FACE, 0.40 * e, -0.15, 440)
        ball(w, p, 76, o, JADE, 32, 14, skip=lambda q, o=o: q @ o < 0.30)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.18 * e, 0.12, ((14, W.BLUE, 21), (35, RUBY, 22)), lift=486)
    arc(w, FACE, UP, [(-0.09, -0.15), (0.09, -0.15)], 20, 18, RUBY, lift=488)


def build(w):
    sigh(w)
    coats(w)
    drill(w)
    racks(w)
    bubbles(w)
    w.part = "ground"
    for ix in range(-10, 11):
        for iz in range(-10, 11):
            c = np.array([ix * 88.0, -715.0, iz * 88.0])
            if np.linalg.norm(c) < 1108:
                w.plate(c, UP, X, (83, 15, 83), RUBY if (ix % 6 == 0 and iz % 6 == 0) else W.BLUE)
    w.part = "wall_"
    courses(w, lambda d, i, k: W.BLUE, base=1142, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "gleam", "cheek", "coat", "stick", "drill", "pulled", "bubble", "end", "rack")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Crazing", "cytoplasm": ("Snowflake", "layers"), "sky": "Icecave"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Tardigrade", "element": "Time", "count": 4},
    {"species": "Krill", "element": "Charge", "count": 4},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
