"""The boiler room under a school, on the first cold morning of the year."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "alwaysdoesthat"
SEED = 1093
NAME = "It Always Does That"
DESCRIPTION = "The boiler room, under a school, at ten to seven on the first cold morning. The core is the boiler. It was put in when the school was built, and it is nine years older than the headmistress. It knocks. It has knocked in the pipes of every room above it for eighty winters, and every new teacher has gone very pale, and somebody has always said, oh, it always does that. Mr Okoro is the only one who has ever knocked back. Three, and then two. He does it now, with the big spanner, on the pipe by the door. He waits. All the way up through the building, the radiators clear their throats."
ORIGIN = {
    "maker": "a foundry in Falkirk, and eighty autumns of the same man's father and then the same man",
    "today": "a cell is warmed by its core; so are four hundred children",
    "needs": "pipes that go somewhere, and a furnace with a face",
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

FACE = W.unit(Z + UP * 0.05)
FLAG = -640.0


def boiler(w):
    """Good morning."""
    w.part = "dial"
    side = np.cross(UP, FACE)
    for e in (-1, 1):
        c = W.unit(FACE + side * e * 0.44 + UP * 0.42) * 500
        n = W.unit(FACE + side * e * 0.12 + UP * 0.08)
        w.ring(c + n * 30, n, 112, 48, 30, 17, GOLD, fill=0.95)
        for j, r in enumerate((26, 66)):
            many = (6, 12)[j]
            for k in range(many):
                g = math.tau * k / many
                o = side * math.cos(g) + UP * math.sin(g)
                w.plate(c + n * 30 + o * r, n, o, (math.tau * r / many * 0.90, 12, 37), W.BLUE)
        tip = c + n * 48
        o = W.unit(UP * 0.9 + side * e * -0.5)
        w.rod([tip - o * 20, tip + o * 78], 20, 12, 47, RUBY, normal=n, fill=0.95)
        ball(w, tip, 17, n, RUBY, 14, 9)
    w.part = "door"
    c, n = spot(FACE, 0, -0.20, 500)
    F = W.unit(n + UP * 0.1)
    p = lambda x, y: c + side * x + W.unit(np.cross(F, side) * np.sign(np.cross(F, side)[1])) * y
    v = W.unit(p(0, 1) - p(0, 0))
    for k in range(26):                                         # the mouth, with the fire in it
        g = math.tau * k / 26
        q = p(228 * math.cos(g), 118 * math.sin(g))
        w.plate(q + F * 14, F, W.unit(side * -math.sin(g) * 228 + v * math.cos(g) * 118), (42, 36, 48), JADE)
    for k in range(-4, 5):
        for j in range(3):
            high = 26 + 24 * math.sin(k * 2.3 + 1)
            if abs(k) == 4 and j != 1:
                continue
            w.plate(p(43 * k, -62 + 48 * j), F, W.unit(v + side * 0.3 * math.sin(k * 1.7 + j)), (30, 18, 45), (RUBY, GOLD, GOLD)[(j + k) % 3])
    w.part = "leaf"
    for e in (-1, 1):                                           # and its doors, open
        h = p(e * 250, 0)
        o = W.unit(F * 0.85 + side * e * 0.55)
        for a in range(3):
            for b in range(-2, 3):
                w.plate(h + o * (34 + 50 * a) + v * 44 * b, W.unit(np.cross(v, o)), o, (40, 18, 47), JADE if (a + b) % 2 else GOLD)
    w.part = "chimney"
    turned(w, UP * 440, UP, [(0, 190), (60, 190), (90, 132), (670, 120)], lambda t, q: RUBY if int(t * 9) % 4 == 3 else JADE, course=54, pane=54, thick=18)
    w.part = "band"
    for y in (-330, 330):
        w.ring(UP * y, UP, 352, 50, 32, 40, GOLD, fill=0.95)
    for k in range(20):
        g = math.tau * k / 20
        for y in (-330, 330):
            ball(w, UP * y + (X * math.cos(g) + Z * math.sin(g)) * 386, 17, UP, RUBY, 13, 9)
    w.part = "foot"
    for k in range(4):
        g = math.tau * (k + 0.5) / 4
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [o * 270 - UP * 420, o * 350 - UP * 530, o * 400 + UP * (FLAG + 20)], 46, JADE, 34, lambda t: 1.15 - 0.3 * math.sin(math.pi * t))


def run(w, pts, r, team, trim):
    """Falkirk pipe. It will see us all out."""
    path = W.resample(pts, 58)
    for k, (a, b) in enumerate(zip(path, path[1:])):
        go = W.unit(b - a)
        w.ring((a + b) / 2, go, r, float(np.linalg.norm(b - a)) * 0.90, 16, max(7, int(r / 5.4)), team, fill=0.95)
        if k % 6 == 3:
            w.ring(b, go, r * 1.42, 22, 19, max(8, int(r / 4.4)), trim, fill=0.95)


def pipes(w):
    w.part = "pipe"
    for k, (lo, team, trim, high) in enumerate(((0.35, GOLD, RUBY, 0.40), (2.79, RUBY, GOLD, 0.40), (3.75, GOLD, JADE, 0.05), (5.65, RUBY, JADE, 0.05), (4.71, JADE, GOLD, 0.55))):
        o = X * math.cos(lo) + Z * math.sin(lo)
        t = np.cross(UP, o)
        a = W.unit(o + UP * (0.30 if high > 0.2 else -0.1)) * 480
        b = a + o * 330
        c = b + UP * (300 if high > 0.2 else 210)
        e = c + t * 330 * (1 if k % 2 else -1)
        top = e + UP * 90
        pts = [a, a + o * 40, b - o * 30, b + UP * 30, c - UP * 30, c + W.unit(e - c) * 30, e - W.unit(e - c) * 30, e + UP * 30]
        while np.linalg.norm(top) < 1060:
            top = top + UP * 15
        run(w, pts + [top], 46, team, trim)
    w.part = "radiator"                                         # one of the four hundred
    for lo in (0.02, 3.02):
        d = at(-0.30, lo - 0.02)
        p = on_wall(d, 1040, UP)
        for k in range(-3, 4):
            for y in (-1, 0, 1):
                q, n, v = p(k * 54, y * 92)
                w.plate(q, n, v, (45, 50, 88), GOLD if lo < 1.5 else JADE)
        q0, n, v = p(-170, -164)
        q1, _, _ = p(170, -164)
        w.rod([q0, q1], 20, 20, 48, RUBY, normal=n, fill=0.94)
    w.part = "wheel"
    for lo, la, team in ((3.35, 0.36, RUBY), (6.05, 0.32, GOLD), (4.25, -0.10, RUBY)):
        d = at(la, lo)
        c = d * 1010
        u, v = W.tangent_pair(d)
        w.ring(c, d, 92, 24, 22, 17, team, fill=0.95)
        for k in range(5):
            o = u * math.cos(math.tau * k / 5) + v * math.sin(math.tau * k / 5)
            w.rod([c + o * 16, c + o * 78], 15, 13, 30, JADE, normal=d, fill=0.94)
        w.rod([c, c + d * 90], 24, 24, 42, GOLD if team != GOLD else RUBY, normal=u, fill=0.94)


def keeper(w):
    """Three. And then two."""
    c = Z * 560 + X * 620 + UP * (FLAG + 128)
    p, f, u, s = loose(c, UP, W.unit(-X * 0.9 - Z * 0.35))
    b = Big(w, c, 2.3)
    w.part = "keeper"
    for e in (-1, 1):
        limb(b, [p(0, 0, e * 14), p(4, -50, e * 17)], 14, JADE, 17)
        b.plate(p(12, -56, e * 17), u, f, (20, 13, 40), RUBY)
    limb(b, [p(0, 0), p(-2, 36), p(4, 66)], 29, JADE, 17, lambda t: 1.0 + 0.1 * t)
    ball(b, p(10, 98), 24, u, RUBY, 14, 10)
    turned(b, p(9, 106), u, [(0, 27), (13, 27), (17, 6)], lambda t, q: GOLD, course=10, pane=14, thick=8)
    b.plate(p(38, 108), u, s, (24, 7, 34), GOLD)
    for k in range(3):
        b.plate(p(36, 88, (k - 1) * 9), f, u, (8, 8, 7), W.BLUE)
    limb(b, [p(4, 58, 28), p(38, 50, 40), p(58, 84, 34)], 10, JADE, 15)
    limb(b, [p(4, 58, -28), p(-4, 28, -48), p(12, 4, -44)], 10, JADE, 15)
    w.part = "spanner"
    b.rod([p(50, 74, 34), p(98, 150, 34)], 13, 11, 22, GOLD, normal=s, fill=0.95)
    for z in (-1, 1):
        g = W.unit(f * 0.53 + u * 0.85)
        o = np.cross(s, g)
        b.rod([p(98, 150, 34) + o * z * 8, p(98, 150, 34) + g * 18 + o * z * 25, p(98, 150, 34) + g * 42 + o * z * 18], 14, 12, 19, GOLD, normal=s, fill=0.94)
    w.part = "cat"                                              # she is on the staff as well
    c = -X * 420 + Z * 560 + UP * (FLAG + 52)
    p, f, u, s = loose(c, UP, X * 0.6 + Z * 0.8)
    b = Big(w, c, 2.0)
    ball(b, p(0, 0), 36, f, GOLD, 18, 11, tall=1.35)
    ball(b, p(48, 14), 22, u, GOLD, 13, 10)
    for e in (-1, 1):
        b.plate(p(48, 38, e * 13), f, u, (13, 8, 16), RUBY)
    limb(b, [p(-46, -8), p(-58, -10, 36), p(-20, -14, 56), p(24, -14, 50)], 8, GOLD, 16)


def cellar(w):
    w.part = "flag"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = i * 94.0, j * 94.0
            if 330 < math.hypot(x, z) < 850:
                w.plate(X * x + Z * z + UP * FLAG, UP, Z, (88, 15, 88), RUBY if (i + j) % 2 and abs(math.hypot(x, z) - 780) < 60 else W.BLUE)
    w.part = "coal"
    c0 = -X * 560 - Z * 420 + UP * (FLAG + 20)
    for k in range(70):
        g, r = k * 2.4, 210 * math.sqrt(k / 70)
        q = c0 + (X * math.cos(g) + Z * math.sin(g)) * r + UP * (150 * (1 - r / 210) + 14 * math.sin(k * 3))
        n = W.unit(np.array([math.sin(k * 2.1), 1.2, math.cos(k * 1.4)]))
        w.plate(q, n, W.unit(X + Z * math.sin(k)), (52, 40, 52), JADE if k % 6 else GOLD)
    w.part = "shovel"
    a, b = c0 + UP * 120 + Z * 60 + X * 80, c0 + UP * 420 + X * 260 + Z * 150
    w.rod([a, b], 17, 17, 46, GOLD, normal=Z, fill=0.95)
    w.ring(b, Z, 30, 17, 14, 9, RUBY, fill=0.94)
    w.part = "stair"                                            # and four hundred children up there
    for k in range(9):
        lo = 5.1 - 0.075 * k
        o = X * math.cos(lo) + Z * math.sin(lo)
        for j in range(-1, 2):
            w.plate(o * (800 + 118 * j) + UP * (FLAG + 40 + 74 * k), UP, o, (88, 24, 112), GOLD if j else RUBY)
    w.part = "sign"
    L = {"B": ("XX.", "X.X", "XX.", "X.X", "XX."), "A": (".X.", "X.X", "XXX", "X.X", "X.X"), "N": ("X..X", "XX.X", "X.XX", "X..X", "X..X"), "G": ("XXX", "X..", "X.X", "X.X", "XXX")}
    for word, la, lo, team in (("BANG", 0.42, 1.57, GOLD), ("BANG", 0.50, -0.85, JADE)):
        rows = tuple(".".join(L[ch][q] for ch in word) for q in range(5))
        d = at(la, lo)
        mosaic(w, on_wall(d, 1090, W.unit(UP + np.cross(UP, d) * 0.15)), rows, 42, {"X": team}, thick=18, fill=0.95)


def iron(d):
    a = math.asin(np.clip(float(d[1]), -1, 1))
    if d @ FACE > 0.90 and d[1] < 0.10:
        return RUBY
    return JADE if int(math.floor((a + 1.6) / 0.40)) % 2 else None


def build(w):
    boiler(w)
    keeper(w)
    pipes(w)
    cellar(w)
    wall(w, hole=lambda d: d[1] < -0.62 or d @ at(0.40, 4.45) > 0.972)
    w.part = "floor"
    floor(w, UP, FLOOR, iron)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.1 and abs(d[1]) < 0.62:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.72, -0.10)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dial", "door", "leaf", "chimney", "band", "foot", "keeper", "spanner", "cat", "pipe", "radiator", "wheel", "shovel", "coal", "stair", "sign", "flag")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 - X * 240 + UP * 210, UP * -20, UP, 108),
    "face": eye(FACE * 1010 + UP * 10, UP * 0, UP, 88),
    "keeper": eye(Z * 830 - X * 20 - UP * 260, X * 600 + Z * 560 - UP * 430, UP, 84),
    "pipes": eye(X * 760 + UP * 60 - Z * 260, UP * 220 - Z * 200, UP, 112),
    "coal": eye(-X * 200 - Z * 760 - UP * 160, -X * 560 - Z * 400 - UP * 580, UP, 100),
    "stairs": eye(-Z * 520 - UP * 260 + X * 60, at(0.10, 4.6) * 1000, UP, 108),
}
PARTS = {"nucleus": "Knot", "membrane": "Paperdolls", "cytoplasm": ("Schoolroom", "clumps"), "sky": "Upwelling"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Leopard", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Midge", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Centipede", "element": "Mass", "count": 2},
]
HIVES = []
