"""A cave that nobody has ever put a foot wrong in, and they would like to keep it that way."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "bootsoffplease"
SEED = 4447
NAME = "Take Your Boots Off, Please"
DESCRIPTION = "There was a door in the ground, with a wind coming out of it. They dug for ten years to see where the wind came from. It came from here. It is all white. There are things hanging from the roof like the horns of some enormous animal, as long as a bus, and as thin at the end as a hair, and if you breathe on them they come off. There are flowers made of stone, and beards made of stone that move when you go by. There is a pool that has never had anything in it. So there are some rules. You take your boots off here. You put on the clean socks. You walk where the string is. You do not eat a biscuit, because of the crumbs. The core is the oldest one of all, and it is six feet across and has got no top to it that anybody has found. Four people have seen it. They all whispered, for no reason, and one of them cried a bit, and then said it was his lamp."
ORIGIN = {
    "maker": "bad air, white stone and ten years of digging",
    "today": "if you are the first one in then go on tiptoe",
    "needs": "a wide white cave hung with giant branching chandeliers of crystal like antlers upside down, curled stone flowers on every wall, fine beards of hair crystal, a still pool with ripples of lace round its edge, a winding path between two lines of string with flags on, four people in bright overalls and socks walking on tiptoe one behind another, a neat row of muddy boots at the start of it, and one huge crystal burr in the middle with long horns curling out of it on all sides",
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


def horn(w, c, o, side, L, k, t, curl=0.6, kids=3):
    """Like the horns of some enormous animal."""
    pts = [c + o * L * u + side * L * curl * u * u for u in np.linspace(0, 1, 6)]
    w.rod(pts, 34 * k, 28 * k, max(36, L / 7), t, normal=np.cross(o, side), taper=lambda u: 1.25 - 1.02 * u)
    for q in range(kids):
        u = 0.34 + 0.2 * q
        p = c + o * L * u + side * L * curl * u * u
        s2 = side * (-1) ** q
        o2 = W.unit(o + s2 * 0.9)
        l2 = L * 0.36 * (1.1 - 0.22 * q)
        w.rod([p, p + o2 * l2 * 0.5, p + o2 * l2 + s2 * l2 * 0.35], 19 * k, 17 * k, max(32, l2 / 3), t, normal=np.cross(o2, s2) + 1e-3 * X, taper=lambda u: 1.2 - 0.95 * u)


def oldest(w):
    """No top to it that anybody has found."""
    r = np.random.default_rng(6)
    w.part = "burr"
    m = 620
    for i in range(m):
        y = 1 - 2 * (i + 0.5) / m
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        q = math.sin(4 * d[0] + 1) * math.sin(4 * d[1]) * math.sin(4 * d[2] + 2)
        w.plate(d * (494 + 26 * abs(q)), W.unit(d + r.normal(0, 0.28, 3)), W.tangent_pair(d)[0], (40, 16, 46), GOLD if abs(q) < 0.30 else W.BLUE)
    w.part = "ram"
    for i, d in enumerate(W.fibonacci(20)):
        if d @ FACE > 0.93:
            continue
        a, b = W.tangent_pair(d)
        g = 2.39996 * i
        side = a * math.cos(g) + b * math.sin(g)
        horn(w, d * 505, d, side, r.uniform(210, 290), 1.4, RUBY, 0.85, kids=1)


def hanging(w):
    r = np.random.default_rng(14)
    w.part = "chandelier"
    n = 0
    for a, R, big in ((0.50, 700, 1.0), (2.62, 690, 1.05), (3.55, 640, 1.1), (4.45, 680, 1.15), (5.45, 650, 1.1), (1.57, 330, 0.55), (0.0, 380, 0.8), (3.14, 360, 0.8), (4.71, 370, 0.9)):
        top = on_(a, math.sqrt(1092 ** 2 - R * R) - 6, R)
        t = JADE
        w.rod([top, top - UP * 90 * big], 70 * big, 62 * big, 44, t, normal=X)
        c = top - UP * 80 * big
        for q in range(5):
            g = math.tau * q / 5 + 0.3 * n
            side = on_(g, 0, 1)
            o = W.unit(-UP + side * (0.35 if q % 2 else 0.95))
            horn(w, c, o, W.unit(side + UP * (0.9 if q % 2 == 0 else 0.35)), big * r.uniform(330, 410), 1.4 * big + 0.1, t, 0.42, kids=2)
        n += 1


def flowers(w):
    """Flowers made of stone, and beards made of stone."""
    r = np.random.default_rng(23)
    for i in range(40):
        d = at(-0.75 + 1.35 * ((i * 0.618) % 1), 2.39996 * i)
        if d @ Z > 0.45:
            continue
        a, b = W.tangent_pair(d)
        c = d * 1096
        t = (GOLD, RUBY, GOLD)[i % 3]
        if i % 3 < 2:
            w.part = "petal"
            for k in range(6):
                g = math.tau * k / 6 + i
                o = a * math.cos(g) + b * math.sin(g)
                L = r.uniform(70, 110)
                w.rod([c - d * 10, c + o * L * 0.5 - d * L * 0.75, c + o * L - d * L * 0.7, c + o * L * 1.25 - d * L * 0.25], 24, 14, L * 0.42, t, normal=np.cross(d, o), taper=lambda u: 1.25 - 0.8 * u)
        else:
            w.part = "beard"
            for k in range(9):
                g = math.tau * k / 9
                p = c - d * 20 + a * 34 * math.cos(g) + b * 34 * math.sin(g)
                L = r.uniform(110, 210)
                w.rod([p, p - d * 46 - UP * L * 0.4, p - d * 56 - UP * L], 7, 7, L * 0.45, W.BLUE if k % 3 else t, normal=np.cross(UP, d))


def way(t):
    a = 0.86 - 4.4 * t
    y = -470 + 130 * t + 34 * math.sin(6 * t)
    return on_(a, y, 830 + 46 * math.sin(7 * t))


def path(w):
    """You walk where the string is."""
    n = 64
    P = [way(i / n) for i in range(n + 1)]
    for i in range(n):
        a, b = P[i], P[i + 1]
        f = W.unit(b - a)
        s = W.unit(np.cross(UP, f))
        c = (a + b) / 2
        w.part = "path"
        for e in (-1, 1):
            w.plate(c + s * 34 * e, UP, f, (62, 18, np.linalg.norm(b - a) * 0.92), W.BLUE)
        w.part = "string"
        for e in (-1, 1):
            w.plate(c + s * 86 * e + UP * 42, UP, f, (7, 7, np.linalg.norm(b - a) * 0.92), GOLD)
            if i % 3 == 0:
                w.plate(a + s * 86 * e + UP * 10, s, UP, (9, 9, 52), GOLD)
                w.part = "flag"
                w.plate(a + s * 86 * e + UP * 22 + f * 16, s, f, (20, 6, 24), RUBY if (i // 3) % 2 else JADE)
                w.part = "string"
    for i in range(4):
        t = 0.085 + 0.052 * i
        a, b = way(t), way(t + 0.01)
        f = W.unit((b - a) * np.array([1, 0, 1]))
        person(w, a + UP * 22, UP, f, (RUBY, JADE, GOLD, RUBY)[i], k=1.75, arms=((0.5, 0.9), (0.5, 0.9)))
        w.part = "lamp"
        w.ring(a + UP * 186 + f * 14, f, 12, 14, 8, 7, GOLD)
    a, b = way(0.0), way(0.02)                                       # a neat row of muddy boots
    f = W.unit((b - a) * np.array([1, 0, 1]))
    s = np.cross(UP, f)
    w.part = "boot"
    for i in range(4):
        for e in (-1, 1):
            c = a - f * 74 + s * (58 * (i - 1.5) + 13 * e) + UP * 16
            t = (RUBY, JADE, GOLD, RUBY)[i]
            w.plate(c + UP * 34, f, UP, (20, 22, 50), t)
            w.plate(c + f * 17 + UP * 3, UP, f, (21, 15, 46), t)
    w.part = "path"
    for x in range(-2, 3):
        for z in range(-2, 0):
            w.plate(a + s * 60 * x + f * (60 * z + 20) - UP * 2, UP, f, (56, 18, 56), W.BLUE)


def pool(w):
    w.part = "pool"
    for i in range(300):
        a, R = 2.39996 * i, 640 * math.sqrt((i + 0.5) / 300)
        c = on_(a, -760 + 4 * math.sin(R * 0.05), R)
        w.plate(c, UP, np.cross(UP, on_(a, 0, 1)), (27, 7, 62), JADE if int(R / 80) % 2 else W.BLUE)
    w.part = "lace"
    for q in range(3):
        m = 58 + 6 * q
        for k in range(m):
            a = math.tau * (k + 0.5 * (q % 2)) / m
            R = 670 + 36 * q + 20 * math.sin(7 * a)
            c = on_(a, -748 + 18 * q, R)
            w.plate(c, W.unit(UP - on_(a, 0, 0.5)), on_(a, 0, 1) if k % 2 else np.cross(UP, on_(a, 0, 1)), (24, 11, 50), GOLD)


def build(w):
    oldest(w)
    hanging(w)
    path(w)
    pool(w)
    flowers(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "burr", "ram", "chandelier", "petal", "beard", "string", "flag", "lamp", "boot", "pool", "lace")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Beads", "cytoplasm": ("Snowflake", "rays"), "sky": "Leadlight"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "CaveFish", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
]
HIVES = []
