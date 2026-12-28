"""The gap behind a skirting board, in an ordinary kitchen."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "adraught"
SEED = 3929
NAME = "They Think It Is a Draught"
DESCRIPTION = "Something keeps taking the buttons. The people here have thought about it, and they have decided that it is a draught. It is not a draught. It is a family of nine, and they are doing very nicely. There is a cotton reel for a table, and a matchbox each, and a thimble for the washing up. There is a picture of the Queen on every wall, because people will keep putting her on letters. At night there is a light in the doorway, and that is the fridge. The core is the moon. It came in one afternoon under the door, rolling, with a twist of three colours in it, and a big wet eye looked in after it for a long time, and somebody cried. They did wonder if they ought to give it back. But you do not get given a moon twice."
ORIGIN = {
    "maker": "a marble that went under the skirting board",
    "today": "if you lose something small then somebody may be very glad of it",
    "needs": "a room behind a kitchen wall, with strips of wood and lumps of plaster for walls, a mouse hole with a light in it, a cotton reel for a table with a feast on it, mice in matchbox beds, postage stamps hung up as pictures, a thimble, buttons, a birthday candle, a clothes peg, and a marble for a moon",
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


GROUND = -520.0


def mouse(w, foot, fwd, k, coat, up=UP, sit=True, hold=None):
    """There are nine of them."""
    k = k * 1.4
    p0, f, u, s = loose(foot, up, fwd)
    p = lambda a, b, d=0.0: p0(a * k, b * k, d * k)
    w.part = "mouse"
    limb(w, [p(-12, 20), p(-2, 44), p(8, 66)], 25 * k, coat, 21 * k, lambda t: 1.15 - 0.45 * t)
    w.rod([p(6, 82), p(24, 80), p(42, 74)], 34 * k, 30 * k, 20 * k, coat, normal=u, taper=lambda t: 1.0 - 0.62 * t)
    w.plate(p(50, 72), f, u, (9 * k, 9 * k, 9 * k), W.BLUE)
    for e in (-1, 1):
        w.ring(p(-2, 104, 21 * e), W.unit(f + s * 0.4 * e), 13 * k, 12 * k, 9 * k, 8, GOLD if coat != GOLD else RUBY)
        w.plate(p(27, 90, 13 * e), W.unit(s * e + f * 0.4), u, (7 * k, 8 * k, 8 * k), W.BLUE)
        limb(w, [p(10, 56, 17 * e), p(26, 48, 17 * e), p(37, 56, 9 * e)], 6 * k, coat, 13 * k)
        w.plate(p(14, 4, 15 * e), u, f, (15 * k, 8 * k, 30 * k), GOLD if coat != GOLD else RUBY)
    tail = [p(-30, 10), p(-54, 6, 10), p(-74, 12, 26), p(-84, 26, 46), p(-80, 40, 62)]
    w.rod(tail, 7 * k, 7 * k, 20 * k, GOLD if coat != GOLD else RUBY, normal=u)
    return p(44, 62)


def table(w):
    """A cotton reel for a table."""
    c = np.array([-690.0, GROUND, 250.0])
    w.part = "reel"
    for y, r in ((14, 128), (212, 128)):
        for q in (0.35, 0.80):
            w.ring(c + UP * y, UP, r * q, 26, r * 0.46, 14 if q > 0.5 else 8, GOLD, face="axis")
    for j in range(6):
        w.ring(c + UP * (46 + 27 * j), UP, 84, 24, 22, 15, RUBY if j % 2 else JADE)
    w.part = "feast"
    ball(w, c + UP * 262 + X * 24, 34, UP, RUBY, 19, 12)
    w.rod([c + np.array([-90, 236, 30]), c + np.array([-20, 236, 70])], 44, 24, 40, GOLD, normal=UP)
    for q in range(5):
        a = math.tau * q / 5
        w.ring(c + np.array([88 * math.cos(a), 232, 88 * math.sin(a)]), UP, 14, 12, 12, 7, W.BLUE)
    mouse(w, c + np.array([-60.0, 0, 210.0]), W.unit(np.array([0.3, 0, -1.0])), 1.7, JADE)
    mouse(w, c + np.array([190.0, 0, 60.0]), W.unit(np.array([-1.0, 0, -0.1])), 1.45, GOLD)
    mouse(w, c + np.array([90.0, 0, -200.0]), W.unit(np.array([-0.4, 0, 1.0])), 1.1, RUBY)


def beds(w):
    """And a matchbox each."""
    for i, (x, z, a, up) in enumerate(((720, 210, 2.6, 0), (820, -60, 2.9, 0), (700, -330, 3.5, 0), (760, 95, 2.75, 185), (790, -215, 3.2, 185))):
        c = np.array([x, GROUND + up, z], float)
        d = np.array([math.cos(a), 0, math.sin(a)])
        s = np.cross(UP, d)
        w.part = "matchbox"
        w.plate(c + UP * 12, UP, d, (134, 14, 226), W.BLUE)
        for e in (-1, 1):
            w.plate(c + UP * 46 + s * 70 * e, s, d, (62, 13, 226), RUBY if i % 2 else JADE)
        for e in (-1, 1):
            w.plate(c + UP * (46 + (16 if e < 0 else 0)) + d * 116 * e, d, s, (62 + (32 if e < 0 else 0), 13, 128), GOLD)
        w.part = "blanket"
        for q in range(4):
            w.plate(c + d * (-34 + 40 * q) + UP * (74 + 8 * (q % 2)), W.unit(UP + d * 0.1), d, (112, 24, 37), (GOLD, RUBY)[q % 2] if i % 2 == 0 else (JADE, GOLD)[q % 2])
        w.part = "sleeper"
        h = c - d * 78 + UP * 84
        ball(w, h, 27, UP, (JADE, GOLD, RUBY)[i % 3], 17, 10)
        for e in (-1, 1):
            w.ring(h + s * 25 * e + UP * 21, W.unit(d + UP * 0.3), 13, 12, 9, 7, GOLD if i % 3 != 1 else RUBY)


def pictures(w):
    """A picture of the Queen on every wall."""
    w.part = "stamp"
    for i, (la, lo) in enumerate(((0.30, 0.55), (0.38, -0.30), (0.26, -0.95), (0.42, 2.45), (0.24, 3.05), (0.36, 3.72), (0.62, 0.10), (0.66, 3.35))):
        d = at(la, lo)
        s = W.unit(np.cross(UP, d))
        v = np.cross(d, s)
        c = d * 1052
        k = 1.25 if i < 6 else 1.0
        paper = (RUBY, JADE, GOLD)[i % 3]
        w.plate(c, d, v, (112 * k, 13, 140 * k), paper)
        for q in range(7):
            for e in (-1, 1):
                w.plate(c + s * 66 * k * e + v * (q - 3) * 23 * k, d, v, (12 * k, 13, 12 * k), W.BLUE)
        for q in range(5):
            for e in (-1, 1):
                w.plate(c + v * 80 * k * e + s * (q - 2) * 23 * k, d, v, (12 * k, 13, 12 * k), W.BLUE)
        g = c - d * 24
        w.ring(g + v * 16 * k, d, 15 * k, 18 * k, 14, 8, W.BLUE)
        w.plate(g - v * 34 * k, d, v, (62 * k, 14, 32 * k), W.BLUE)
        for q in (-1, 0, 1):
            w.plate(g + v * 48 * k + s * 15 * q * k, d, v, (9 * k, 14, 22 * k), GOLD if paper != GOLD else RUBY)


def things(w):
    """Something keeps taking the buttons."""
    w.part = "thimble"
    c = np.array([-430.0, GROUND, 560.0])
    for j in range(5):
        w.ring(c + UP * (16 + 25 * j), UP, 56 - 5 * j, 23, 15, 13, GOLD if j else RUBY)
    mouse(w, np.array([-540.0, GROUND, 440.0]), W.unit(np.array([0.7, 0, 0.6])), 1.15, RUBY)
    w.part = "button"
    r = np.random.default_rng(5)
    for i, (x, z, big) in enumerate(((430, 560, 96), (590, 470, 70), (250, 740, 58), (-330, -690, 96), (-130, -800, 64), (-520, -600, 60), (860, -480, 74), (-850, -100, 80))):
        lean = W.unit(UP + np.array([r.normal(0, 0.2), 0, r.normal(0, 0.2)]))
        c = np.array([x, GROUND + 14, z], float)
        t = (RUBY, JADE, GOLD)[i % 3]
        w.ring(c, lean, big * 0.86, big * 0.42, big * 0.30, 14, t, face="axis")
        w.ring(c + lean * 2, lean, big * 0.42, big * 0.32, big * 0.44, 8, W.BLUE, face="axis")
    w.part = "candle"
    c = np.array([-800.0, GROUND, -330.0])
    for j in range(9):
        w.ring(c + UP * (22 + 42 * j), UP, 34, 39, 15, 9, RUBY if j % 2 else W.BLUE)
    for q in range(8):
        a = math.tau * q / 8
        o = X * math.cos(a) + Z * math.sin(a)
        w.rod([c + UP * 408 + o * 8, c + UP * 440 + o * 24, c + UP * 510 + o * 3], 19, 11, 35, GOLD, normal=o)
    w.part = "peg"
    c = np.array([560.0, GROUND + 14, -690.0])
    for e in (-1, 1):
        w.rod([c + X * 34 * e, c + X * 30 * e + UP * 170, c + X * 36 * e + UP * 330], 44, 30, 80, GOLD, normal=X)
    w.ring(c + UP * 176, Z, 30, 22, 60, 9, W.BLUE)


def doorway(w):
    """And that is the fridge."""
    w.part = "doorway"
    for j, (r, t) in enumerate(((250, GOLD), (205, GOLD), (160, GOLD))):
        for b in np.linspace(0, math.pi, 13):
            c = np.array([r * 0.92 * math.cos(b), GROUND + 150 + r * 1.15 * math.sin(b), -930.0 - 22 * j])
            w.plate(c, Z, np.array([-math.sin(b), math.cos(b), 0]), (40, 40, 56), t)
        for e in (-1, 1):
            for q in range(3):
                w.plate(np.array([e * r * 0.92, GROUND + 22 + 52 * q, -930.0 - 22 * j]), Z, UP, (40, 40, 50), t)
    mouse(w, np.array([-20.0, GROUND, -760.0]), W.unit(np.array([0.2, 0, 1.0])), 1.6, JADE)


def marble(w):
    """You do not get given a moon twice."""
    w.part = "twist"
    for k in range(3):
        for e in (-1, 0, 1):
            pts = []
            for t in np.linspace(-1, 1, 25):
                la = 1.32 * t
                pts.append(at(la, math.tau * k / 3 + 2.0 * t + 0.245 * e / max(0.35, math.cos(la)) + 1.5) * 474)
            w.rod(pts, 57, 20, 62, (GOLD, RUBY, JADE)[k], normal=lambda q: W.unit(q), taper=lambda t: 0.5 + 0.5 * math.sin(math.pi * t))


def build(w):
    marble(w)
    table(w)
    beds(w)
    things(w)
    doorway(w)
    pictures(w)
    w.part = "stud"
    for k in range(8):
        lo = math.tau * (k + 0.5) / 8 + math.pi / 2
        o = X * math.cos(lo) + Z * math.sin(lo)
        if o @ Z > 0.85 or o @ -Z > 0.85:
            continue
        w.rod([o * math.sqrt(1078.0 ** 2 - y * y) * 0.985 + UP * y for y in np.linspace(GROUND, 830, 15)], 84, 34, 88, GOLD, normal=o)
    w.part = "lath"
    courses(w, lambda d, i, k: (RUBY if (i * 5 + k // 3) % 11 == 0 else W.BLUE), lo=-0.53, hi=1.42, base=1126, tall=66, wide=150, thick=14)
    w.part = "plaster"
    r = np.random.default_rng(8)
    for d in W.fibonacci(640):
        if -0.35 < d[1] < 0.97 and d @ Z < 0.72 and d @ -Z < 0.86 and math.sin(5 * d[0] + 2) + math.sin(6 * d[2] - 1) + math.sin(7 * d[1]) > 0.75:
            w.plate(d * 1092, W.unit(d + r.normal(0, 0.12, 3)), UP, (68, 20, 82), JADE)
    w.part = "ground"
    for ix in range(-6, 7):
        for iz in range(-12, 13):
            c = np.array([ix * 170.0 + (iz % 2) * 60, GROUND - 14, iz * 88.0])
            if 560 < np.linalg.norm(c) < 1112:
                w.plate(c, UP, Z, (162, 18, 82), W.BLUE)
    w.part = "under"
    for d in W.fibonacci(2300):
        if d[1] < -0.52:
            w.plate(d * 1140, d, X, (74, 13, 78), W.BLUE)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "twist", "reel", "feast", "mouse", "matchbox", "blanket", "sleeper", "stamp", "thimble", "button", "candle", "peg", "doorway", "stud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Mousetrap", "membrane": "Cutlery", "cytoplasm": ("Leaf", "even"), "sky": "Andhowdidthatmakeyoufeel"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
