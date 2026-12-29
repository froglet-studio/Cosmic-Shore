"""The room at the top of a lighthouse, on the inside of the lens."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, seen, stare, turned

KEY = "nobodywavesback"
SEED = 2647
NAME = "One of Them Flashed Its Lights Once"
DESCRIPTION = "It goes round. It has said the same thing every eleven seconds since eighteen seventy-four. Mind the rocks. Mind the rocks. The core is the lamp. It is only a little lamp, really. It is the glass that does it. Somebody very clever cut all of that glass into rings, a hundred and one of them, so that every bit of the light goes the same way and none of it is wasted on the ceiling. You can see it from France. It has never seen one of them close to. They are a small light, a long way out, and then they are not there, and that is how it knows that it is going well. Nobody has ever come up to say anything. Why would they. But one of them flashed its lights, once. It was a wet night in November. It was only on and off. The lamp has told the gull about it a good many times."
ORIGIN = {
    "maker": "a man who could not stand to see a light wasted",
    "today": "if you do it well then nobody will ever need to come and tell you",
    "needs": "rings of cut glass one inside another all round a small bright lamp, two long beams going out by the windows, and very little ships",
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


def lens(w):
    """Somebody very clever cut all of that glass into rings."""
    R = 560
    for side, (f, up) in enumerate(((Z, UP), (-Z, UP), (X, UP), (-X, UP))):
        s = np.cross(up, f)
        for k in range(9):
            a = 0.0 + 505 + 44 * k                              # rings that stand round the core, seen from the front
            if side > 1:
                a = 150 + 44 * k
            back = 60 - 26 * k if side < 2 else 0
            n = max(14, int(math.tau * a / 52))
            for i in range(n):
                g = math.tau * (i + 0.5 * (k % 2)) / n
                o = s * math.cos(g) + up * math.sin(g)
                c = f * (back if side < 2 else math.sqrt(max(0, 960 ** 2 - a * a))) + o * a
                if side == 1 or np.linalg.norm(c) > 1100:
                    continue
                w.part = "glass" if k % 3 else "edge"
                lean = 0.75 - 0.055 * k
                w.plate(c, W.unit(f + o * lean * (1 if side < 2 else 0.4)), W.unit(np.cross(f, o)), (33, 20, math.tau * a / n * 0.94), (JADE, W.BLUE, W.BLUE)[k % 3])


def beams(w):
    """You can see it from France."""
    w.part = "beam"
    for e in (-1, 1):
        way = W.unit(X * e * 0.92 + Z * 0.30 * e * 0 - Z * 0.28 + UP * 0.10)
        a, b = W.tangent_pair(way)
        for k in range(12):
            g = math.tau * k / 12
            o = a * math.cos(g) + b * math.sin(g)
            for i in range(7):
                q = way * (500 + 88 * i) + o * (120 + 24 * i)
                if np.linalg.norm(q) < 1165:
                    w.plate(q, o, way, (26, 9, 78), GOLD)


def windows(w):
    """It was a wet night in November."""
    w.part = "bar"
    for k in range(12):                                         # the lead between the panes
        for e in (-1, 1):
            g = math.tau * k / 12
            pts = [at(la, g + e * (la + 0.75) * 0.42) * 1060 for la in np.linspace(-0.75, 0.75, 16)]
            for p, q in zip(pts, pts[1:]):
                m = (p + q) / 2
                if m @ Z < 760:
                    w.plate(m * (1.0 if e > 0 else 0.975), W.unit(m), W.unit(q - p), (22, 20, np.linalg.norm(q - p) * 0.95), RUBY)
    w.part = "roof"
    turned(w, UP * 740, UP, [(0, 800), (120, 690), (250, 480), (330, 260), (360, 60)], lambda t, a: (RUBY, W.BLUE)[int(a / math.tau * 16) % 2], 62, 74, 14)
    w.part = "deck"
    turned(w, -UP * 760, -UP, [(0, 790), (30, 700), (60, 420), (80, 130)], lambda t, a: (JADE, W.BLUE)[int(a / math.tau * 24) % 2], 74, 80, 14)
    w.part = "rain"
    for i, d in enumerate(W.fibonacci(230)):
        if abs(d[1]) < 0.66 and d @ Z < 0.6:
            o = W.unit(np.cross(d, UP) * 0.35 - UP)
            w.plate(d * 1130, d, o, (8, 8, 46 + 20 * (i % 3)), W.BLUE)


def ships(w):
    """A small light, a long way out."""
    for k, (x, y, big) in enumerate(((-1.02, -0.40, 1.0), (0.98, -0.46, 1.2), (0.74, 0.50, 0.7), (-0.80, 0.46, 0.7), (1.9, -0.3, 1.1), (-2.0, -0.2, 1.0))):
        p, one, right, up, look = seen(x, y, 1010)
        u, r = W.unit(up), W.unit(right)
        q = lambda a, b: p + r * a * big + u * b * big           # noqa: E731
        w.part = "ship"
        for i in range(-3, 4):
            for j in range(2):
                if abs(i) + (1 - j) < 4:
                    w.plate(q(24 * i, 24 * j - 24), look, r, (22 * big, 16, 22 * big), RUBY)
        for i in range(-1, 2):
            w.plate(q(24 * i - 10, 24), look, r, (22 * big, 14, 22 * big), JADE)
        w.plate(q(6, 52), look, u, (15 * big, 14, 30 * big), GOLD)
        w.plate(q(-34, 40), look, u, (10 * big, 14, 10 * big), GOLD)


def gull(w):
    """It has told the gull about it a good many times."""
    w.part = "gull"
    c = X * -430 + UP * 470 + Z * 300
    p, f, u, s = loose(c, UP, X * 0.7 + Z * 0.7)
    ball(w, c, 58, u, W.BLUE, 27, 10, tall=0.8)
    ball(w, p(46, 62), 36, u, W.BLUE, 22, 10)
    for i in range(3):
        w.plate(p(88 + 18 * i, 58 - 3 * i), u, f, (20 - 5 * i, 14, 17), GOLD)
    for e in (-1, 1):
        w.plate(p(74, 74, 17 * e), W.unit(f + s * e * 0.8), u, (10, 9, 14), RUBY)
        for i in range(4):
            w.plate(p(-14 - 24 * i, 6 + 4 * i, 56 * e), s, W.unit(f - u * 0.1), (34 - 5 * i, 10, 25), JADE)
        limb(w, [p(4, -48, 18 * e), p(8, -96, 20 * e)], 5, GOLD, 20)


def lamp(w):
    """It is only a little lamp, really."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.33 * e, 0.12, ((22, RUBY, 38), (60, W.BLUE, 34), (84, JADE, 16)))
        arc(w, Z, UP, [(0.16 * e, 0.46), (0.33 * e, 0.50), (0.50 * e, 0.42)], 22, 18, RUBY)
    arc(w, Z, UP, [(-0.28, -0.24), (-0.14, -0.35), (0.0, -0.38), (0.14, -0.35), (0.28, -0.24)], 26, 18, RUBY)


def build(w):
    lamp(w)
    gull(w)
    ships(w)
    lens(w)
    beams(w)
    windows(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.5 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "gull", "ship", "edge", "glass", "beam", "bar", "roof", "deck")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lightkeepers", "membrane": "Rocklight", "cytoplasm": ("Seafront", "streams"), "sky": "Lanternroom"}
FLORA = [
    {"species": "RockTripe", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.05},
    {"species": "GlacierMouse", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.4},
    {"species": "SeaFan", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Gull", "element": "Mass", "count": 4},
    {"species": "Tern", "element": "Time", "count": 4},
    {"species": "Seal", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Cuttlefish", "element": "Mass", "count": 3},
]
HIVES = []
