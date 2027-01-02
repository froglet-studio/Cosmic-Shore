"""A cave that was so big that three people got lost in it while standing next to the wall."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "theotherside"
SEED = 4451
NAME = "Nobody Has Found the Other Side"
DESCRIPTION = "Three people came in out of a tunnel with one good lamp. They thought that they had better follow the wall. So they followed it, for seven hours, and it went on bending the same way, and then they found some footprints, and they were their own. It was not the wall. It was a rock in the middle. The cave is so big that it has weather. You could put a cathedral in it, and then go and look for the cathedral. Somebody worked out that there was room for forty jumbo jets, and wrote it in a book, and one day forty jumbo jets turned up. They were very nice about it. The core is a hot air balloon that was sent up to find the ceiling. It has been going up since a quarter past nine. They can hear the burner now and then, and somebody up there saying, no, not yet."
ORIGIN = {
    "maker": "one lamp, one rope and a hot air balloon",
    "today": "if you have passed that rock before then it was you",
    "needs": "a gigantic cave with jumbo jets parked nose to tail all round it on two long bending shelves, chalk arrows on the walls that point both ways, three people with lamps on a ledge following their own footprints right round, a long rope hanging out of a hole in the roof with somebody small on it, small clouds of its own, and in the middle one enormous striped hot air balloon with a basket under it, a flame, and two people looking up",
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


def balloon(w):
    """It has been going up since a quarter past nine."""
    w.part = "envelope"
    G = 24
    for i in range(27):
        la = -1.12 + (math.pi / 2 + 1.12) * (i + 0.5) / 27
        for k in range(G):
            d = at(la, math.tau * (k + 0.5) / G)
            wide = math.tau * math.cos(la) * 500 / G
            if wide < 16:
                continue
            t = (GOLD, RUBY, JADE)[k % 3]
            if 11 <= i <= 14:
                t = (JADE, GOLD, RUBY)[(k + i) % 3] if (i + k) % 2 else W.BLUE
            w.plate(d * (497 + 13 * math.cos(math.tau * 0.5 * (i % 2))), d, W.unit(UP - d * (UP @ d)), (wide * 0.92, 15, 47), t)
    w.part = "crown"
    w.ring(UP * 516, UP, 64, 40, 16, 12, GOLD)
    w.part = "skirt"
    for q in range(2):
        for k in range(16):
            a = math.tau * (k + 0.5 * q) / 16
            w.plate(on_(a, -500 - 44 * q, 190 - 20 * q), W.unit(on_(a, 0, 1) - UP * 0.35), UP, (62, 12, 42), RUBY if k % 2 else W.BLUE)
    w.part = "flame"
    for k in range(7):
        a = math.tau * k / 7
        w.rod([on_(a, -640, 22), on_(a, -590, 30), on_(a, -520, 8)], 17, 13, 40, GOLD, normal=on_(a, 0, 1), taper=lambda t: 1.3 - t)
    w.part = "basket"
    for q in range(4):
        for k in range(16):
            a = math.tau * (k + 0.5 * q) / 16
            w.plate(on_(a, -752 - 27 * q, 86), on_(a, 0, 1), np.cross(UP, on_(a, 0, 1)), (24, 13, 32), GOLD if (k + q) % 2 else JADE)
    w.plate(np.array([0, -846.0, 0]), UP, X, (124, 13, 124), GOLD)
    w.ring(np.array([0, -734.0, 0]), UP, 90, 38, 16, 15, RUBY)
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        w.rod([on_(a, -724, 86), on_(a, -560, 168)], 9, 9, 82, W.BLUE, normal=on_(a, 0, 1))
    for e in (-1, 1):
        person(w, np.array([34.0 * e, -826.0, 20.0]), UP, Z, (RUBY, JADE)[e > 0], k=1.15, arms=((0.3, 1.2), (0.7, 0.2)))


def jet(w, c, f, u, t, k=1.0):
    """They were very nice about it."""
    p, f, u, s = loose(c, u, f)
    w.part = "jet"
    limb(w, [p(-170 * k, 14 * k), p(-60 * k, 0), p(90 * k, 0), p(140 * k, 4 * k), p(172 * k, -4 * k)], 31 * k, t, 40 * k, taper=lambda q: 0.42 + 1.0 * min(1, 2.2 * q) * (1 if q < 0.8 else 1 - 2.6 * (q - 0.8)) * 0.6)
    w.part = "wing"
    for e in (-1, 1):
        for q in range(3):
            g = 0.28 + 0.33 * q
            w.plate(p((34 - 104 * g) * k, (-8 + 22 * g) * k, (22 + 160 * g) * e * k), W.unit(u - s * e * 0.12), W.unit(s * e - f * 0.6), ((66 - 15 * q) * k, 9, 58 * k), W.BLUE if q % 2 else t)
        w.plate(p(-150 * k, 22 * k, 40 * e * k), u, W.unit(s * e - f * 0.6), (32 * k, 8, 66 * k), t)
        w.part = "engine"
        for q in (0.34, 0.68):
            w.plate(p((66 - 104 * q) * k, (-28 + 16 * q) * k, (22 + 160 * q) * e * k), u, f, (21 * k, 19 * k, 44 * k), (GOLD if t != GOLD else RUBY))
        w.part = "wing"
    w.part = "tail"
    w.plate(p(-158 * k, 62 * k), s, W.unit(u - f * 0.6), (46 * k, 9, 84 * k), GOLD if t != GOLD else RUBY)


def parked(w):
    n = 0
    for y, R, m, lean, off in ((-330, 850, 11, 0.50, 0.10), (250, 890, 10, 0.05, 0.42), (-700, 640, 5, 0.75, 0.0)):
        for i in range(m):
            a = math.tau * (i + off) / m
            if math.sin(a) > (0.76 if y > -600 else 0.99):
                continue
            o, tan = on_(a, 0, 1), np.cross(UP, on_(a, 0, 1))
            c = on_(a, y, R)
            jet(w, c, W.unit(tan * 0.75 - o * 0.65), W.unit(UP - o * lean), (JADE, RUBY, GOLD)[n % 3], 1.0 if y > -600 else 0.85)
            n += 1
    for y, R in ((-330, 850), (250, 890)):                           # two long shelves
        w.part = "shelf"
        for k in range(66):
            a = math.tau * (k + 0.5) / 66
            if math.sin(a) > 0.72:
                continue
            for q in range(2):
                w.plate(on_(a, y - 60, R + 74 + 74 * q), UP, np.cross(UP, on_(a, 0, 1)), (68, 18, math.tau * (R + 74 + 74 * q) / 66 * 0.93), W.BLUE)


def lost(w):
    """They found some footprints, and they were their own."""
    w.part = "foot"
    for i in range(120):
        a = 0.75 + math.tau * i / 120
        o = on_(a, 0, 1)
        if math.sin(a) > 0.80:
            continue
        w.plate(on_(a, 40 + 14 * math.sin(3 * a), 1010 + 17 * (-1) ** i), UP, np.cross(UP, o), (15, 9, 33), GOLD)
    w.part = "ledge"
    for k in range(80):
        a = math.tau * (k + 0.5) / 80
        if math.sin(a) > 0.82:
            continue
        w.plate(on_(a, 22 + 14 * math.sin(3 * a), 1012), UP, np.cross(UP, on_(a, 0, 1)), (88, 15, 74), W.BLUE)
    for i in range(3):
        a = 0.50 - 0.11 * i
        f = -np.cross(UP, on_(a, 0, 1)) * -1
        c = on_(a, 50 + 14 * math.sin(3 * a), 1000)
        person(w, c, UP, f, (RUBY, JADE, GOLD)[i], k=1.35, arms=((0.8, 0.3), (0.9, 0.9)))
        w.part = "lamp"
        w.ring(c + UP * 126 + f * 26, f, 12, 13, 9, 7, GOLD)
    w.part = "arrow"                                                 # that point both ways
    for i in range(9):
        a = 0.95 + math.tau * i / 9
        if math.sin(a) > 0.8:
            continue
        o, tan = on_(a, 0, 1), np.cross(UP, on_(a, 0, 1)) * (1 if (i * 5) % 3 else -1)
        c = on_(a, 560 + 50 * math.sin(4.0 * i), 0) + o * (math.sqrt(1108 ** 2 - (560 + 50 * math.sin(4.0 * i)) ** 2) - 30)
        n = -W.unit(c)
        v = W.unit(np.cross(n, tan))
        w.rod([c - tan * 110, c + tan * 90], 26, 11, 48, RUBY, normal=n)
        for e in (-1, 1):
            w.rod([c + tan * 112, c + tan * 40 + v * 62 * e], 26, 11, 46, RUBY, normal=n)
    w.part = "rope"
    x = np.array([330.0, 0, 330.0])
    w.rod([x + UP * 980, x + UP * 620, x + UP * 330], 11, 11, 56, JADE, normal=X)
    person(w, x + UP * 530 + Z * 12, UP, -Z, RUBY, k=1.25, arms=((-0.2, 1.4), (-0.2, 0.9)))
    w.part = "mouth"
    w.ring(x + UP * 1000, W.unit(-x - UP * 900), 74, 40, 26, 12, GOLD)
    w.part = "cloud"                                                 # so big that it has weather
    for i in range(9):
        a = 0.35 + math.tau * i / 9
        if math.sin(a) > 0.85:
            continue
        c = on_(a, 660 + 70 * math.sin(2.3 * i), 620)
        tan = np.cross(UP, on_(a, 0, 1))
        for k, (x_, y_, r) in enumerate(((-86, 0, 38), (-36, 26, 50), (28, 30, 54), (82, 4, 40))):
            for j in range(9):
                g = math.tau * j / 9
                o = tan * math.cos(g) + UP * math.sin(g)
                w.plate(c + tan * x_ + UP * y_ + o * r, W.unit(o - on_(a, 0, 1) * 0.5), np.cross(o, on_(a, 0, 1)), (15, 22, math.tau * r / 9 * 0.9), W.BLUE if (j + k) % 3 else JADE)


def build(w):
    balloon(w)
    parked(w)
    lost(w)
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
    Q.first(w, "envelope", "crown", "skirt", "flame", "basket", "jet", "wing", "engine", "tail", "foot", "lamp", "arrow", "rope", "mouth", "cloud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Cavehunt", "cytoplasm": ("Elementary", "streams"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Comet", "element": "Space", "count": 4},
]
HIVES = []
