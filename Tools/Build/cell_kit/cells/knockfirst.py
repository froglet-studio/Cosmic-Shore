"""A lake that has been shut for fifteen million years, on the morning that somebody comes through the roof."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "knockfirst"
SEED = 4469
NAME = "Knock First"
DESCRIPTION = "There is a lake at the bottom of the world with two miles of ice on top of it. It has never seen the sun. It is a bit warm, because of the rock. It has had the same water in it for fifteen million years, and nobody has been in, and nobody has gone out. They have got their own ways of doing things down there. Everybody is very pale and very polite, and nobody has got any eyes, because what for? Then on Tuesday there was a noise. It was a sort of buzzing. It went on for eleven winters. And this morning the ceiling went crack, and the end of a drill came down through it, going round and round, with a light on it, and a camera, and a flag. The core is the oldest thing in the lake. It has got a hundred arms and it has never needed to put any of them up before. It thinks that it might be a guest. It is wondering if there are any clean cups."
ORIGIN = {
    "maker": "warm rock, old water and two miles of ice",
    "today": "if somebody has been indoors for a very long time then knock first",
    "needs": "a round dark lake under a roof of broken ice plates with a bright ring of cracks in it, and a huge screw of a drill coming down through the hole turning, with a lamp and a flag on it, a frill of icicles, tall chimneys on the bottom with warm water winding up out of them, pale fish without eyes all turning to look, a long table with cups and a pot laid out on the bottom, and in the middle one enormous soft thing with a hundred curling arms, some of them waving",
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


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def oldest(w):
    """It thinks that it might be a guest."""
    w.part = "body"
    for i in range(760):
        y = 1 - 2 * (i + 0.5) / 760
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if d @ UP > 0.80:
            continue
        lo = math.atan2(d[2], d[0])
        q = math.cos(12 * lo)
        w.plate(d * (490 + 17 * q), W.unit(d), W.unit(UP - d * (UP @ d)), (40, 15, 58), RUBY if q > 0.35 else W.BLUE if q > -0.5 else JADE)
    w.part = "lip"
    for q in range(3):
        R = 318 - 62 * q
        w.ring(UP * (404 + 30 * q - 26 * (q == 2)), W.unit(UP), R, 44, 30, max(9, int(math.tau * R / 50)), (JADE, GOLD, RUBY)[q])
    w.part = "arm"
    for i in range(56):
        ring = i % 2
        a = math.tau * i / 56
        o = on_(a, 0, 1)
        s = np.cross(UP, o)
        k = 1.0 + 0.22 * math.sin(3.1 * i)
        c = o * (300 - 60 * ring) + UP * (438 + 24 * ring)
        reach = 1.0 if ring else 0.72
        pts = [c, c + o * 90 * k + UP * 95 * reach, c + o * 205 * k + UP * 130 * reach + s * 26 * math.sin(i), c + o * 290 * k + UP * (60 if not ring else 190) + s * 60 * math.sin(1.7 * i)]
        w.rod(pts, 36, 32, 46, (GOLD, JADE)[ring], normal=s, taper=lambda t: 1.25 - 0.75 * t)
        w.part = "tip"
        w.plate(pts[-1] + W.unit(pts[-1] - pts[-2]) * 10, W.unit(s), pts[-1] - pts[-2], (26, 26, 26), RUBY)
        w.part = "arm"
    w.part = "base"
    for k in range(34):
        a = math.tau * k / 34
        w.rod([on_(a, -470, 210), on_(a, -590, 300), on_(a, -650, 390 + 26 * math.sin(5 * a))], 46, 24, 60, RUBY if k % 2 else W.BLUE, normal=on_(a, 1, 0.5), taper=lambda t: 1.1 - 0.4 * t)


def drill(w):
    """It went on for eleven winters."""
    q0 = np.array([-420.0, -40.0, 420.0])
    w.part = "drill"
    for i in range(33):
        t = i / 32
        y = 400 + 560 * t
        g = 15.0 * t
        R = 150 if t > 0.16 else 60 + 90 * t / 0.16
        for e in (0, math.pi):
            o = on_(g + e, 0, 1)
            w.plate(q0 + UP * y + o * (24 + (R - 24) * 0.5), W.unit(UP - 0.35 * np.cross(UP, o)), o, (44, 12, (R - 24) * 0.95), GOLD if e == 0 else JADE)
    w.part = "shaft"
    w.rod([q0 + UP * 420, q0 + UP * 990], 34, 34, 60, RUBY, normal=X)
    w.rod([q0 + UP * 424, q0 + UP * 350], 36, 36, 40, RUBY, normal=X, taper=lambda t: 1 - 0.7 * t)
    w.part = "spark"
    for k in range(15):
        a = 2.39996 * k
        w.rod([q0 + on_(a, 360, 60), q0 + on_(a, 300 + 60 * math.sin(3 * k), 150 + 20 * math.sin(k))], 9, 9, 48, JADE, normal=UP)
    c = q0 + UP * 560 + W.unit(-q0 + Z * 900) * 118                  # with a light on it, and a flag
    w.part = "lamp"
    w.ring(c, W.unit(-q0 * 0.4 + Z), 27, 32, 16, 9, GOLD)
    w.part = "flag"
    m = q0 + UP * 520 - X * 104
    w.rod([m, m - X * 130 + UP * 50], 10, 10, 46, W.BLUE, normal=Z)
    for i in range(4):
        for j in range(3):
            w.plate(m - X * (40 + 30 * i) + UP * (12 + 12 * i - 27 * j - 30) + Z * 9 * math.sin(1.5 * i), Z, X, (24, 7, 27), RUBY if j % 2 else GOLD)
    w.part = "ice"                                                   # the ceiling went crack
    for i in range(260):
        y = 1 - 0.52 * (i + 0.5) / 260
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        c = d * 1082
        off = c - q0
        R = math.hypot(off[0], off[2])
        if R < 190:
            continue
        k = R < 330
        out = W.unit(np.array([off[0], 0, off[2]]))
        w.plate(c - UP * (40 if k else 0), W.unit(d + out * (0.55 if k else 0.1 * math.sin(i))), W.tangent_pair(d)[i % 2], (66, 22, 88) if not k else (40, 18, 92), JADE if k else W.BLUE if i % 4 else RUBY)
    w.part = "icicle"
    r = np.random.default_rng(3)
    for i in range(60):
        a = 2.39996 * i
        R = 300 + 540 * math.sqrt((i + 0.5) / 60)
        if R * math.sin(a) > 560:
            continue
        y = math.sqrt(1070 ** 2 - R * R)
        L = r.uniform(70, 190)
        w.rod([on_(a, y, R), on_(a, y - L, R)], 26, 24, 44, W.BLUE if i % 3 else JADE, normal=X, taper=lambda t: 1.2 - t)


def lake(w):
    """They have got their own ways of doing things down there."""
    for i, (a, R, h) in enumerate(((2.75, 800, 420), (3.5, 780, 330), (4.4, 760, 470), (5.3, 800, 360), (0.25, 820, 400), (2.2, 760, 180), (0.95, 800, 190))):
        c = on_(a, -math.sqrt(1080 ** 2 - R * R) + 10, R)
        w.part = "chimney"
        n = int(h / 40)
        for q in range(n):
            t = q / n
            w.ring(c + UP * 40 * q + X * 14 * math.sin(q + i), UP, 74 * (1.15 - 0.6 * t) + 7 * math.sin(2.2 * q), 38, 22, 9, (RUBY, GOLD, RUBY)[q % 3])
        w.part = "warm"
        for e in (0, 2.1, 4.2):
            pts = [c + UP * (h + 10 + 62 * j) + on_(e + 0.8 * j, 0, 20 + 9 * j) for j in range(7)]
            w.rod(pts, 20, 16, 48, JADE, normal=X, taper=lambda t: 1.2 - 0.8 * t)
    top = np.array([-330.0, 480.0, 380.0])                           # all turning to look
    w.part = "fish"
    for i in range(44):
        d = at(-0.45 + 0.85 * ((i * 0.618) % 1), 2.39996 * i)
        if d @ Z > 0.80:
            continue
        c = d * (800 + 120 * math.sin(2.7 * i))
        f = W.unit(top - c)
        p, f, u, s = loose(c, UP, f)
        for q, (R, h) in enumerate(((36, 28), (0, 40), (-36, 34), (-70, 18))):
            w.plate(c + f * R, s, f, (h, 20 - 3 * q, 33), W.BLUE if q % 2 else GOLD)
        for e in (-1, 1):
            w.plate(c - f * 104 + u * 14 * e, s, W.unit(-f + u * 0.7 * e), (13, 7, 36), GOLD)
    C = np.array([250.0, -640.0, 640.0])                             # clean cups
    p, f, u, s = loose(C, W.unit(np.array([0, 0.93, 0.36])), X)
    w.part = "table"
    for q in range(7):
        for z in (-1, 0, 1):
            w.plate(p(54 * (q - 3), 0, 44 * z), u, f, (41, 15, 50), GOLD)
    for x in (-160, 160):
        for e in (-1, 1):
            w.rod([p(x, -8, 56 * e), p(x, -110, 60 * e)], 17, 17, 52, GOLD, normal=f)
    for i in range(5):
        w.part = "cup"
        c = p(-140 + 62 * i + (30 if i > 2 else 0), 30, 34 * (-1) ** i)
        w.ring(c, u, 17, 28, 8, 8, (RUBY, JADE)[i % 2])
        w.ring(c - u * 18, u, 25, 6, 13, 8, W.BLUE)
    c = p(44, 46, 0)
    w.part = "pot"
    for la in (-0.8, -0.2, 0.4, 0.95):
        w.ring(c + u * 37 * math.sin(la), u, 37 * math.cos(la), 20, 9, 9, RUBY)
    w.rod([c + f * 36, c + f * 66 + u * 30], 13, 13, 24, RUBY, normal=s)


def build(w):
    oldest(w)
    drill(w)
    lake(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138, hi=0.95)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "body", "lip", "arm", "tip", "base", "drill", "shaft", "spark", "lamp", "flag", "ice", "icicle", "chimney", "warm", "fish", "table", "cup", "pot")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Circuit", "cytoplasm": ("Ordovician", "whorl"), "sky": "Tyrants"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "CaveFish", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Glasscud", "element": "Charge", "count": 4},
    {"species": "Krill", "element": "Space", "count": 4},
]
HIVES = []
