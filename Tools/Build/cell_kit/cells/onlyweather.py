"""Under the foot of one kelp, on a rough night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onlyweather"
SEED = 4297
NAME = "It Is Only Weather"
DESCRIPTION = "There is a storm. Up at the top it is dreadful, and the kelp is forty yards long and it is being pulled about like a kite. But it has got hold of a rock. It did it with its feet, a bit at a time, over and round and under, and they have forked, and forked again, and every end is stuck down as if it had been glued. And in between them all, down here, it is only a bit of a draught. So everybody has come in. There are brittle stars with one arm out of the window. There is an urchin, who got here first, and some worms with their hats on, and a crab who is not usually allowed. Nobody is from the same place. Somebody has started a song. The core is what the kelp has got hold of. It is a perfectly ordinary stone. It has never done anything in its life. Tonight there are a hundred and eleven people, and a kelp, all counting on it, and it has gone very quiet and very round, and it is not going anywhere."
ORIGIN = {
    "maker": "a stone, a kelp and a rough night",
    "today": "if you hold on in enough places then it is only weather",
    "needs": "the inside of a cage made of thick forking roots that all come from one great trunk overhead and spread and fork again down round a big round stone in the middle and grip the boulders all about, with brittle stars wound in the forks, spiny urchins, fan worms with their crowns out, a crab, limpets, little anemones, bubbles streaming sideways past the outside, and long flat leaves blown over at the top",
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


def keep(p, lo=575, hi=1085):
    m = np.linalg.norm(p)
    return p * (max(lo, min(hi, m)) / m)


TIPS = []
FORKS = []


LEVELS = ((1.12, 650, 62), (0.62, 640, 58), (0.12, 690, 45), (-0.36, 810, 34), (-0.78, 1050, 25))


def grip(w, lo, level, r, t):
    """They have forked, and forked again."""
    (a0, r0, h0), (a1, r1, h1) = LEVELS[level], LEVELS[level + 1]
    turn = r.uniform(-0.09, 0.09) + 0.42 / 2 ** level * (1 if t == RUBY else -1)
    pts = []
    for q in range(6):
        f = q / 5
        g = lo + turn * f + 0.05 * math.sin(3.0 * f + lo * 5)
        pts.append(at(a0 + (a1 - a0) * f, g) * (r0 + (r1 - r0) * f ** 1.4 + 26 * math.sin(math.pi * f) * (1 if t == RUBY else 0.2)))
    if max(W.unit(p) @ Z for p in pts[2:]) > 0.86:
        return
    w.part = "root"
    w.rod(pts, h0, h0, 1.3 * h0 + 14, t, normal=lambda q: W.unit(q), taper=lambda x: 1.0 + (h1 / h0 - 1) * x)
    e, d = pts[-1], W.unit(pts[-1] - pts[-2])
    if level == 3:
        TIPS.append((e, d))
        return
    FORKS.append((e, d))
    grip(w, lo + turn, level + 1, r, RUBY)
    grip(w, lo + turn, level + 1, r, GOLD)


def kelp(w):
    TIPS.clear()
    FORKS.clear()
    r = np.random.default_rng(14)
    w.part = "trunk"
    limb(w, [UP * 1085, UP * 930, UP * 800, UP * 690], 118, RUBY, 46, taper=lambda t: 0.85 + 0.35 * t)
    for k in range(10):
        grip(w, math.tau * (k + 0.5) / 10 + math.pi / 2, 0, r, RUBY if k % 2 else GOLD)
    w.part = "pad"                                                   # as if it had been glued
    for e, d in TIPS:
        n = W.unit(e)
        for q, big in enumerate((30, 17)):
            w.ring(e + n * (6 - 12 * q), n, big, 13, 18, 7, JADE if q else GOLD)
    w.part = "blade"                                                 # pulled about like a kite
    for k in range(12):
        a = math.tau * k / 12
        p = UP * 1010 + on_(a, 0, 120)
        pts = [p, p + on_(a, 0, 1) * 130 + X * 60 - UP * 30, p + on_(a, 0, 1) * 220 + X * 200 - UP * 110, p + on_(a, 0, 1) * 250 + X * 360 - UP * 250]
        pts = [keep(q, 600, 1090) for q in pts]
        w.rod(pts, 92, 10, 62, JADE if k % 3 else W.BLUE, normal=lambda q: W.unit(q), taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * min(0.95, t + 0.1)))


def stone(w):
    """It is not going anywhere."""
    w.part = "lichen"
    P = [at(0.5, 0.4), at(-0.3, 1.9), at(0.1, 3.1), at(-0.7, 4.4), at(0.7, 5.2), at(-0.2, 0.9), at(0.35, 2.1)]
    for i in range(430):
        y = 1 - 2 * (i + 0.5) / 430
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        k = max(range(7), key=lambda j: d @ P[j])
        a = math.acos(min(1, d @ P[k]))
        if a < 0.44 + 0.05 * math.sin(6 * g):
            q = int(a / 0.105)
            t = ((JADE, W.BLUE, GOLD), (GOLD, W.BLUE, RUBY))[k % 2][q % 3]
            w.plate(d * 495, d, W.unit(np.cross(P[k], d) + 1e-6), (46, 15, 50), t)
    w.part = "limpet"
    for i in range(16):
        d = at(0.75 * math.sin(2.1 * i), 2.39996 * i + 0.4)
        for q, big in enumerate((29, 20, 10)):
            w.ring(d * (508 + 15 * q), d, big, 16, 15, 9 - 2 * q, RUBY if q != 1 else GOLD)


def star(w, c, n, k, t, seed):
    """With one arm out of the window."""
    r = np.random.default_rng(seed)
    a, b = W.tangent_pair(n)
    w.part = "brittlestar"
    w.ring(c, n, 17 * k, 18 * k, 15 * k, 7, t)
    w.plate(c + n * 9 * k, n, a, (20 * k, 8, 20 * k), GOLD if t != GOLD else JADE)
    for i in range(5):
        g = math.tau * i / 5 + seed
        o = a * math.cos(g) + b * math.sin(g)
        s = np.cross(n, o)
        w1 = r.uniform(-30, 30)
        pts = [c + o * (26 + 34 * q) * k + s * w1 * math.sin(1.3 * q) * k + n * (12 * math.sin(0.9 * q)) * k for q in range(6)]
        w.rod(pts, 13 * k, 12 * k, 26 * k, t, normal=n, taper=lambda t: 1.2 - 0.75 * t)


def lodgers(w):
    r = np.random.default_rng(8)
    for i, (e, d) in enumerate(FORKS):
        n = -W.unit(e)
        c = e + n * 46
        if np.linalg.norm(c) < 610:
            c = e - n * 50
            n = -n
        if W.unit(c) @ Z > 0.76:
            continue
        if i % 3 == 0:
            star(w, c, n, 1.25, (JADE, GOLD, RUBY)[(i // 3) % 3], i)
        elif i % 3 == 1:                                             # some worms with their hats on
            w.part = "wormtube"
            u = W.unit(n + UP * 0.8)
            w.rod([c - n * 22, c + u * 40, c + u * 92], 21, 21, 34, W.BLUE, normal=W.tangent_pair(u)[0])
            w.part = "wormfan"
            a, b = W.tangent_pair(u)
            for q in range(11):
                g = math.tau * q / 11
                o = a * math.cos(g) + b * math.sin(g)
                w.rod([c + u * 98 + o * 10, c + u * 134 + o * 44, c + u * 144 + o * 84], 12, 7, 30, (RUBY, GOLD)[i % 2] if q % 3 else JADE, normal=u)
        elif i % 6 == 2:                                             # an urchin, who got here first
            w.part = "urchin"
            ball(w, c, 27, n, RUBY, 23, 10)
            for q in range(34):
                y = 1 - 2 * (q + 0.5) / 34
                g = 2.39996 * q
                o = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
                w.rod([c + o * 38, c + o * 86], 6, 6, 47, JADE if q % 4 else GOLD, normal=W.tangent_pair(o)[0])
    c = at(-0.38, 0.92) * 790                                        # who is not usually allowed
    f = W.unit(Z - c / 900)
    u = W.unit(UP - f * (UP @ f))
    s = np.cross(u, f)
    w.part = "crab"
    for q, (wide, h) in enumerate(((150, -12), (178, 6), (140, 26))):
        for x in range(4):
            w.plate(c + s * wide * (x - 1.5) / 4 + u * h, u, s, (96 - 14 * q, 18, wide / 4 * 0.95), RUBY)
    for e in (-1, 1):
        w.rod([c + s * 24 * e + f * 40 + u * 34, c + s * 28 * e + f * 52 + u * 68], 11, 11, 32, GOLD, normal=f)
        ball(w, c + s * 28 * e + f * 52 + u * 80, 12, u, JADE, 12, 6)
        w.rod([c + s * 78 * e + f * 34, c + s * 138 * e + f * 66 + u * 20, c + s * 132 * e + f * 118 + u * 44], 26, 26, 44, RUBY, normal=u)
        for q in (-1, 1):
            w.rod([c + s * 130 * e + f * 124 + u * (48 + 8 * q), c + s * (124 - 14 * q * e) * e + f * 160 + u * (54 + 22 * q), c + s * 104 * e + f * 188 + u * (54 + 10 * q)], 24, 20, 32, GOLD, normal=s)
        for q in range(3):
            w.rod([c + s * 84 * e - f * (6 + 26 * q), c + s * 142 * e - f * (14 + 44 * q) + u * 44, c + s * 190 * e - f * (20 + 60 * q) - u * 44], 15, 15, 48, RUBY, normal=f)
    w.part = "boulder"
    for i in range(120):
        a, m = 2.39996 * i, 88 * math.sqrt(i + 0.5)
        y = -math.sqrt(max(0, 1090 ** 2 - m * m)) + 20 if m < 1000 else -430
        c = on_(a, y, m)
        if W.unit(c) @ Z < 0.80 and m < 1000:
            big = r.uniform(34, 62)
            w.ring(c - W.unit(c) * 14, W.unit(-c + r.normal(0, 300, 3)), big * 0.7, big, big * 0.8, 6, W.BLUE if i % 7 else JADE)
    w.part = "surge"                                                 # streaming past the outside
    for i in range(130):
        d = at(r.uniform(-0.5, 0.9), r.uniform(0, math.tau))
        c = d * r.uniform(1000, 1085)
        if d @ Z < 0.84:
            f = W.unit(X + UP * 0.2 * math.sin(5 * d[1]) - d * (X @ d))
            w.plate(c, d, f, (7, 6, r.uniform(40, 110)), W.BLUE if i % 4 else JADE)


def build(w):
    stone(w)
    kelp(w)
    lodgers(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1154, tall=112, wide=148)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "trunk", "root", "pad", "blade", "lichen", "limpet", "brittlestar", "wormtube", "wormfan", "urchin", "crab", "boulder", "surge")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Moons", "cytoplasm": ("Onlyatlowtide", "streams"), "sky": "Mermaids"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Crayfish", "element": "Mass", "count": 4},
    {"species": "SpiderCrab", "element": "Time", "count": 3},
    {"species": "Seahorse", "element": "Charge", "count": 2},
    {"species": "Isopod", "element": "Space", "count": 2},
]
HIVES = []
