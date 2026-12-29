"""An old slate mine that somebody has filled up with trampolines."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "eightyonebouncing"
SEED = 4129
NAME = "Mr Pritchard Is Still on the Top Net"
DESCRIPTION = "It took a hundred men sixty years to make this hole, with candles, and hardly any of them ever stood up straight. There is nothing in it now. So somebody has hung nets across it, from wall to wall, eleven of them, one over another, with slides in between, and you bounce. That is all it is for. You go in at the top and you come out at the bottom and your legs do not work. There are lights that change colour. There is a school party. There is a hen night. The core is Mr Pritchard. He started here at fourteen, carrying. He is eighty-one, and he has only come to show his granddaughter where he used to eat his sandwiches. That was at ten past two. The young man with the whistle has asked him three times. He says one more. He says that he always did wonder what it was like up here."
ORIGIN = {
    "maker": "a hundred men, sixty years, and then somebody with some netting",
    "today": "if you dig out all of the stone then you can bounce",
    "needs": "the inside of a tall slate mine with great sheets of slate leaning in the walls, wide square nets strung right across it at every height with their ropes going to iron rings, dozens of people in mid air with their arms and legs out, twisting slides going down from one net to the next, coloured lamps, wooden ladders and a wagon on a rail left from before, a boy with a whistle, and a very happy old man in the middle",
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


LEVELS = ((-250.0, 640.0, 985.0, JADE), (170.0, 640.0, 1010.0, RUBY), (560.0, 400.0, 860.0, JADE))


def net(w, y, r0, r1, tm):
    """Nets across it, from wall to wall."""
    sag = lambda t: -46 * math.sin(math.pi * t)
    pt = lambda a, t: np.array([math.cos(a) * (r0 + (r1 - r0) * t), y + sag(t), math.sin(a) * (r0 + (r1 - r0) * t)])
    ok = lambda q: W.unit(q) @ Z < 0.80 and np.linalg.norm(q) > 590
    w.part = "net"
    for t in np.linspace(0, 1, 7):
        edge = t in (0, 1)
        n = int(math.tau * (r0 + (r1 - r0) * t) / 62)
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            q = pt(a, t)
            if ok(q):
                w.plate(q, UP, np.array([-math.sin(a), 0, math.cos(a)]), (34 if edge else 8, 17 if edge else 8, 57), GOLD if edge else tm)
    for k in range(60):
        a = math.tau * k / 60
        pts = [pt(a, t) for t in np.linspace(0.06, 0.94, 6)]
        if all(ok(q) for q in pts):
            w.rod(pts, 8, 8, 58, tm, normal=UP)
    w.part = "stay"
    for k in range(20):
        a = math.tau * k / 20
        p = pt(a, 1)
        far = W.unit(p + UP * 120) * 1108
        if ok(p) and ok(far) and np.linalg.norm(far - p) > 60:
            w.rod([p, far], 13, 13, 58, GOLD, normal=UP)


def bouncer(w, c, tm, r, k):
    """In mid air with their arms and legs out."""
    up = W.unit(UP + r.normal(0, 0.45, 3))
    f = W.unit(np.cross(up, r.normal(0, 1, 3)))
    s = np.cross(up, f)
    w.part = "bouncer"
    w.rod([c - up * 26 * k, c + up * 30 * k], 38 * k, 26 * k, 30 * k, tm, normal=f)
    w.part = "head"
    ball(w, c + up * 58 * k, 18 * k, up, GOLD if tm != GOLD else JADE, 16 * k, 8)
    w.part = "limb"
    for e in (-1, 1):
        w.rod([c + up * 24 * k + s * 20 * k * e, c + up * 40 * k + s * 58 * k * e, c + up * 74 * k + s * 80 * k * e], 13 * k, 13 * k, 32 * k, tm, normal=f)
        w.rod([c - up * 28 * k + s * 12 * k * e, c - up * 58 * k + s * 42 * k * e, c - up * 92 * k + s * (34 + 24 * (c[0] > 0)) * k * e], 15 * k, 15 * k, 32 * k, W.BLUE, normal=f)


def slides(w):
    """You go in at the top and you come out at the bottom."""
    w.part = "slide"
    for i, (a0, y0, y1) in enumerate(((2.75, 560, 170), (0.40, 560, 170), (4.71, 560, 170), (3.45, 170, -250), (-0.30, 170, -250), (5.3, 170, -250), (2.6, -250, -500), (0.55, -250, -500))):
        o = np.array([math.cos(a0), 0, math.sin(a0)])
        s = np.cross(UP, o)
        pts = []
        for t in np.linspace(0.0, 1.0, 34):
            g = 10.5 * t
            pts.append(o * 815 + (o * math.cos(g) + s * math.sin(g)) * 92 + UP * (y0 + 30 + (y1 - y0) * t))
        w.rod(pts, 62, 12, 46, (RUBY, GOLD, JADE)[i % 3] if y0 != 170 else (GOLD, JADE)[i % 2], normal=UP)


def slate(w):
    """Great sheets of slate."""
    r = np.random.default_rng(19)
    w.part = "slate"
    courses(w, lambda d, i, k: RUBY if (3 * i + 7 * k) % 41 == 0 else W.BLUE, base=1148, tall=62, wide=190, thick=18, bump=lambda d: 15 * (int(40 * (d[0] + d[2]) + 60) % 3))
    w.part = "lamp"
    for i in range(32):
        d = at(r.uniform(-0.4, 1.1), math.tau * i / 32)
        if d @ Z < 0.76:
            ball(w, d * 1075, 25, d, (JADE, GOLD, RUBY)[i % 3], 19, 9)


def left(w):
    """Left from before."""
    G = -520.0
    w.part = "rail"
    for e in (-1, 1):
        w.rod([np.array([700 * math.cos(a) * (1 + 0.05 * e), G + 12, 700 * math.sin(a) * (1 + 0.05 * e)]) for a in np.linspace(0, math.tau, 70)], 13, 15, 60, GOLD, normal=UP)
    for k in range(52):
        a = math.tau * k / 52
        o = np.array([math.cos(a), 0, math.sin(a)])
        w.plate(o * 700 + UP * G, UP, o, (24, 11, 120), RUBY)
    for a in (1.05, 3.6, 5.3):
        o = np.array([math.cos(a), 0, math.sin(a)])
        f = np.cross(UP, o)
        c = o * 700 + UP * (G + 74)
        w.part = "wagon"
        for e in (-1, 1):
            w.plate(c + o * 50 * e, W.unit(o * e - UP * 0.3), f, (72, 14, 150), JADE)
            w.plate(c + f * 78 * e, f, o, (70, 14, 88), JADE)
            for g in (-1, 1):
                w.ring(c - UP * 48 + o * 40 * e + f * 46 * g, o, 18, 13, 12, 7, GOLD)
        for q in range(3):
            w.plate(c + f * (q - 1) * 44 + UP * 62, W.unit(f + UP * 0.35), o, (52, 13, 62), W.BLUE)
    w.part = "ground"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 88.0 + (iz % 2) * 44, G - 22, iz * 88.0])
            if np.linalg.norm(q) < 1108:
                w.plate(q, UP, X, (82, 18, 82), W.BLUE)
    person(w, np.array([-330.0, G - 8, 780.0]), UP, W.unit(np.array([0.3, 0, -1.0])), GOLD, k=2.0, arms=((0.8, 1.0), (0.9, 1.2)))


def pritchard(w):
    """He says one more."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.25 * e, 0.10, [(15, W.BLUE, 30), (44, JADE, 26)])
        w.part = "glasses"
        p, n = spot(FACE, 0.25 * e, 0.10, 506)
        w.ring(p, n, 82, 20, 20, 22, GOLD)
        w.rod([spot(FACE, 0.42 * e, 0.10, 508)[0], spot(FACE, 0.72 * e, 0.12, 508)[0]], 19, 17, 52, GOLD, normal=UP)
    w.rod([spot(FACE, -0.08, 0.10, 512)[0], spot(FACE, 0.08, 0.10, 512)[0]], 19, 17, 40, GOLD, normal=UP)
    w.part = "tash"
    for e in (-1, 1):
        for q in range(4):
            p, n = spot(FACE, (0.05 + 0.085 * q) * e, -0.17 - 0.02 * q * (1 - 0.5 * q), 498)
            w.plate(p, n, W.unit(UP - s * 0.5 * e), (44, 26, 62 - 7 * q), W.BLUE if q % 2 else JADE)
    w.part = "grin"
    arc(w, FACE, UP, [(-0.30, -0.26), (-0.17, -0.39), (0.0, -0.44), (0.17, -0.39), (0.30, -0.26)], 32, 22, RUBY, lift=490)
    w.part = "helmet"
    for la, m, tm in ((0.70, 34, GOLD), (0.92, 26, RUBY), (1.14, 18, RUBY), (1.38, 8, RUBY)):
        w.ring(UP * 503 * math.sin(la), UP, 503 * math.cos(la) + (22 if tm == GOLD else 0), 88 if tm == RUBY else 40, 26, m, tm)
    p, n = spot(FACE, 0.0, 0.56, 530)
    w.part = "miner's lamp"
    for R in (18, 46):
        w.ring(p, n, R, 27, 28, max(6, R // 4), JADE if R < 30 else GOLD)


def build(w):
    r = np.random.default_rng(31)
    pritchard(w)
    slides(w)
    for i, (y, r0, r1, tm) in enumerate(LEVELS):
        net(w, y, r0, r1, tm)
        for q in range(12):
            a = math.tau * (q + 0.35 * i) / 12 + 0.2
            m = (0.42 * r0 + 0.58 * r1)
            c = np.array([m * math.cos(a), y + r.uniform(110, 215), m * math.sin(a)])
            if W.unit(c) @ Z < 0.84 and 600 < np.linalg.norm(c) < 1010:
                bouncer(w, c, [t for t in (JADE, RUBY, GOLD) if t != tm][q % 2], r, 1.45)
    left(w)
    slate(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "glasses", "tash", "grin", "helmet", "miner's lamp", "bouncer", "head", "limb", "net", "stay", "slide", "lamp", "wagon", "rail", "slate")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chairs", "membrane": "Wicker", "cytoplasm": ("Procession", "layers"), "sky": "Lattice"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Hopper", "element": "Mass", "count": 4},
    {"species": "Flittermouse", "element": "Time", "count": 4},
    {"species": "Grasshopper", "element": "Charge", "count": 4},
    {"species": "Kangaroo", "element": "Space", "count": 4},
]
HIVES = []
