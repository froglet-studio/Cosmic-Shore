"""The inside of a pillar box. It has all been posted, and nobody can take it back now."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "secondclass"
SEED = 971
NAME = "Second Class"
DESCRIPTION = "The inside of a pillar box, a minute before the post goes. Every letter in here is on its way to somebody. The core is a parcel, and it says on it which way up it would like to be. There is a hand at the slot with one more letter, and it has been there for some time. She has not decided. There is also a snail. It has been in here since Tuesday, and it has eaten most of a gas bill and one side of a love letter, which will arrive as a blank sheet and be taken the wrong way."
ORIGIN = {
    "maker": "cast in iron, and filled a little at a time by everybody in four streets",
    "today": "a cell has no way in; this one has a slot, and something is always about to come through it",
    "needs": "sheets of paper that tumble as they fall, and one that does not fall",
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


SLOT = W.unit(Z * 1000 + UP * 330)
FIG = {
    "N": ("X..X", "XX.X", "X.XX", "X..X", "X..X"), "E": ("XXX", "X..", "XX.", "X..", "XXX"), "X": ("X.X", "X.X", ".X.", "X.X", "X.X"), "T": ("XXX", ".X.", ".X.", ".X.", ".X."),
    "9": ("XXX", "X.X", "XXX", "..X", "XXX"), "A": (".X.", "X.X", "XXX", "X.X", "X.X"), "M": ("X...X", "XX.XX", "X.X.X", "X...X", "X...X"), "U": ("X.X", "X.X", "X.X", "X.X", "XXX"),
    "P": ("XX.", "X.X", "XX.", "X..", "X.."),
}


CLEAR = [W.unit(q) for q in (-Z * 900 + X * 330 + UP * 260, Z * 700 + X * 640 + UP * 40, SLOT * 700, Z * 700 - UP * 200)]   # room to stand back and look


def written(word):
    return tuple(".".join(FIG[c][r] for c in word) for r in range(5))


ENVELOPES = (                                                   # B is paper. J, R and G are ink, stamps and one wax seal
    ("BBBBBBBGG", "BBBBBBBGG", "BBBJJJBBB", "BBBBBBBBB", "BBBJJJJBB", "BBBBBBBBB"),
    ("RBBBBBBBR", "BRBBBBBRB", "BBRBBBRBB", "BBBRGRBBB", "BBBBGBBBB", "BBBBBBBBB"),
    ("GGGGGGGJJ", "GGGGGGGJJ", "GGGRRRGGG", "GGGGGGGGG", "GGRRRRRGG", "GGGGGGGGG"),
    ("JJJJJJJRR", "JJJJJJJRR", "JGGGGJJJJ", "JJJJJJJJJ", "JGGGGGJJJ", "JJJJJJJJJ"),
    ("RRRRRRRRR", "RJRRRRRJR", "RRJRRRJRR", "RRRJRJRRR", "RRRRJRRRR", "RRRRRRRRR"),
)


def letter(w, c, n, up, kind, px=36):
    n = W.unit(n)
    v = W.unit(up - n * float(np.asarray(up) @ n))
    s = np.cross(v, n)
    w.part = "letter"
    mosaic(w, lambda x, y: (c + s * x + v * y, n, v), ENVELOPES[kind], px, TEAM, thick=13, fill=0.95)


def post(w):
    """Falling, or fallen."""
    for k in range(24):                                         # still on the way down
        a = 2.39996 * k + 0.7
        y = 700 - 55 * k
        r = min(760.0, math.sqrt(1000.0 ** 2 - y * y) - 60)
        r = max(r, 660 if abs(y) < 380 else 300)
        c = (X * math.cos(a) + Z * math.sin(a)) * r + UP * y
        if any(W.unit(c) @ q > 0.86 for q in CLEAR):
            continue
        n = W.unit(-c + np.array([math.sin(k * 2.7), math.cos(k * 1.9), math.sin(k * 1.3 + 1)]) * 620)
        letter(w, c, n, W.unit(UP + X * 0.8 * math.sin(k * 1.1) + Z * 0.8 * math.cos(k * 1.7)), k % 5)
    for k in range(19):                                         # and what was here already
        a = 2.39996 * k
        r = 170 * math.sqrt(k + 0.4)
        if r > 760:
            continue
        o = X * math.cos(a) + Z * math.sin(a)
        c = o * r - UP * (math.sqrt(1080.0 ** 2 - r * r) - 34 - 28 * (k % 3))
        letter(w, c, W.unit(-c + 260 * np.array([math.sin(k * 1.7), 0, math.cos(k * 2.3)])), W.unit(np.cross(UP, o) + o * math.sin(k * 3.1)), (k * 3 + 1) % 5, 42)


def hand(w):
    """Has not let go."""
    u = W.unit(UP - SLOT * float(SLOT @ UP))
    s = np.cross(u, SLOT)
    c = SLOT * 900
    w.part = "letter"
    n = W.unit(u + SLOT * 0.10)
    v = W.unit(-SLOT + u * 0.10)
    mosaic(w, lambda x, y: (c + np.cross(v, n) * x + v * y, n, v), ("RRRRRRRRR", "RRRRRRRRR", "RRJRRRJRR", "RRJJJJJRR", "RRRJJJRRR", "RRRRJRRRR"), 40, TEAM, thick=15, fill=0.95)
    w.part = "hand"
    for k in range(4):
        x = (k - 1.5) * 52
        limb(w, [c + SLOT * 240 + s * x + u * 58, c + SLOT * 130 + s * x + u * 62, c + SLOT * (34 + 14 * abs(k - 1.4)) + s * x + u * 40], 23, GOLD, 34)
    limb(w, [c + SLOT * 240 - s * 40 - u * 58, c + SLOT * 140 - s * 26 - u * 60, c + SLOT * 70 - s * 14 - u * 36], 26, GOLD, 34)
    w.part = "lip"
    for e in (-1, 1):
        w.rod([W.unit(SLOT + s * x + u * (0.112 * e)) * 1078 for x in np.linspace(-0.36, 0.36, 13)], 40, 34, 62, RUBY, normal=lambda q: W.unit(q), fill=0.95)
        w.rod([W.unit(SLOT + s * 0.385 * e + u * y) * 1078 for y in np.linspace(-0.112, 0.112, 5)], 40, 34, 58, RUBY, normal=lambda q: W.unit(q), fill=0.95)


def snail(w):
    """Since Tuesday."""
    c = -X * 610 - Z * 350 + UP * 90
    p, f, u, s = loose(c, W.unit(-c * np.array([1, 0, 1]) * 0.2 + UP), Z * 1 - X * 0.45)
    b = Big(w, c, 1.7)
    w.part = "shell"
    for k in range(5):
        r = 78 - 15 * k
        for e in (-1, 1):
            b.ring(p(-10 + 3 * k, 62 - 2 * k, e * (12 + 11 * k)), s, r, 13, 16, max(6, int(r / 5)), (RUBY, GOLD)[k % 2], fill=0.93)
    w.part = "snail"
    for k in range(9):
        x = -110 + 27 * k
        for e in (-1, 1):
            b.plate(p(x, -26 + (6 * k - 28 if k > 5 else 0), e * 17), W.unit(u + s * e * 0.8), f, (32 - 2 * abs(k - 4), 13, 25), JADE)
    ball(b, p(148, 32), 28, u, JADE, 17, 11)
    for e in (-1, 1):
        b.rod([p(154, 50, e * 12), p(166, 84, e * 20), p(178, 108, e * 24)], 9, 9, 19, JADE, normal=f, fill=0.94)
        ball(b, p(181, 120, e * 25), 13, u, GOLD, 12, 9)
    w.part = "eaten"                                            # a gas bill
    q = p(150, -10)
    mosaic(b, lambda x, y: (q + u * (y - 74) + s * x + f * 60, W.unit(f + u * 0.2), u), ("..BBB.B", ".BBBBBB", "BRRRRBB", "BBBBBBB", "BRRRBBB", "BBBBBBB"), 25, TEAM, thick=10, fill=0.95)


def cage(w):
    """So that it all comes out at once."""
    for k in range(20):
        lo = math.tau * (k + 0.5) / 20
        if abs(math.sin(lo) - 1) < 0.32:
            continue                                            # the front, where the hand is
        o = X * math.cos(lo) + Z * math.sin(lo)
        w.part = "wire"
        w.rod([at(la, lo) * 1040 for la in np.linspace(-0.92, 0.62, 18)], 17, 17, 74, RUBY, normal=o, fill=0.96)
    for la in (-0.62, -0.05, 0.60):
        n = int(round(math.tau * math.cos(la) * 1016 / 72))
        for k in range(n):
            lo = math.tau * (k + 0.5) / n
            if abs(math.sin(lo) - 1) < 0.30:
                continue
            d = at(la, lo)
            w.plate(d * 1012, d, W.unit(np.cross(UP, d)), (19, 15, 66), JADE)
    w.part = "plate"
    d = W.unit(Z - UP * 0.26)
    mosaic(w, on_wall(W.unit(d + UP * 0.145), 1060, UP), written("NEXT"), 40, {"X": GOLD}, thick=22, fill=0.95)
    mosaic(w, on_wall(W.unit(d - UP * 0.145), 1060, UP), written("9AM"), 40, {"X": GOLD}, thick=22, fill=0.95)
    t = np.cross(UP, d)
    pts = [W.unit(d + t * x + UP * y) * 1064 for x, y in ((-0.42, 0.32), (0.42, 0.32), (0.42, -0.32), (-0.42, -0.32), (-0.42, 0.32))]
    for a, b in zip(pts, pts[1:]):
        w.rod([W.unit(a + (b - a) * q) * 1064 for q in np.linspace(0, 1, 7)], 30, 24, 62, JADE, normal=lambda q: W.unit(q), fill=0.94)


def string(w):
    """Somebody has tied this who did not trust the last knot."""
    w.part = "string"
    for ax in (X, Z, UP):
        a, b = W.tangent_pair(ax)
        n = 46
        for k in range(n):
            g = math.tau * (k + 0.5) / n
            d = a * math.cos(g) + b * math.sin(g)
            w.plate(d * 466, d, np.cross(ax, d), (34, 22, math.tau * 466 / n * 0.95), JADE)
    w.part = "bow"
    c = UP * 500
    ball(w, c, 40, UP, GOLD, 26, 14)
    for e in (-1, 1):
        o = W.unit(X * e + Z * 0.35 * e)
        pts = [c + UP * 14 + o * 30 + (o * math.sin(g) * 0.9 + UP * (0.55 * math.sin(g) + 0.42 * math.sin(2 * g))) * 170 for g in np.linspace(0.1, math.pi - 0.02, 13)]
        w.rod(pts, 60, 15, 36, GOLD, normal=lambda q, o=o: W.unit(q - c + UP * 30), fill=0.95)
        w.rod([c + o * 40 - UP * 4, c + o * 150 + UP * 10 + Z * 60, c + o * 270 - UP * 70 + Z * 120], 46, 14, 40, GOLD, normal=UP, fill=0.95)


def label(d):
    """This way up. It is not."""
    q = float(d @ W.unit(Z + X * 0.75))
    if q > 0.86:
        side = np.cross(UP, W.unit(Z + X * 0.75))
        x, y = float(d @ side) / 0.5, float(d[1]) / 0.5
        if -0.62 < y < 0.30 and abs(x) < 0.17:
            return RUBY
        if y <= -0.30 and abs(x) < (y + 0.98) * 0.85:
            return RUBY
        return None
    return GOLD


def build(w):
    hand(w)
    snail(w)
    post(w)
    string(w)
    cage(w)
    u = W.unit(UP - SLOT * float(SLOT @ UP))
    s = np.cross(u, SLOT)
    wall(w, hole=lambda d: d @ SLOT > 0.7 and abs(d @ s) < 0.37 and abs(d @ u) < 0.10)
    w.part = "floor"
    floor(w, UP, FLOOR, label)
    for n, d in enumerate(W.fibonacci(60)):
        if min(abs(d)) > 0.15 and d[2] < 0.3:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((-0.40, 0.30)[k % 2], math.tau * k / 18)
        if d @ Z < 0.75:
            w.sow(d * 1100, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand", "eaten", "snail", "shell", "letter", "bow", "string", "plate", "lip", "wire")
    room.open_starts(w)


SHOTS = {
    "whole": eye(-Z * 900 + X * 330 + UP * 260, Z * 200 + UP * 60, UP, 104),
    "hand": eye(SLOT * 560 + UP * 330 - X * 130, SLOT * 960, UP, 96),
    "parcel": eye(W.unit(Z + X * 0.75) * 900 - UP * 230, UP * 20, UP, 88),
    "snail": eye(-X * 330 + Z * 470 + UP * 190, -X * 640 - Z * 300 + UP * 150, UP, 92),
    "plate": eye(Z * 480 - UP * 200, Z * 1050 - UP * 270, UP, 92),
    "heap": eye(-UP * 470 + X * 160, -UP * 1000 + Z * 260, Z, 120),
    "falling": eye(X * 60 - Z * 480 + UP * 420, -Z * 1000 + X * 100 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Clockwork", "cytoplasm": ("Key", "even"), "sky": "Smoke"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "LeafInsect", "element": "Charge", "count": 4},
    {"species": "Pelican", "element": "Space", "count": 3},
    {"species": "Siskin", "element": "Mass", "count": 3},
]
HIVES = []
