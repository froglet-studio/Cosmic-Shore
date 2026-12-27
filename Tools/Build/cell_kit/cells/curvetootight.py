"""The best station in the city, and no train has stopped at it since 1945."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "curvetootight"
SEED = 4187
NAME = "The Curve Was Too Tight"
DESCRIPTION = "They did this one first, so that everybody would see how it was going to be. It has got coloured tiles, and brass lamps, and windows of coloured glass in the ceiling with real daylight in them. People came down in their best hats and did not go anywhere. They only looked. Then the trains got longer. The platform goes round in a curve, and on a long train the doors in the middle came to a stop a yard from the edge, and a lady lost a shoe. So it was shut. Nobody took anything out. The train still has to turn round somewhere, though, so it still comes through here, empty, every nine minutes, rather slowly. The core is the big lamp. It is still on. Drivers are not supposed to look up from the rails at that bend. Every one of them does."
ORIGIN = {
    "maker": "a city that wanted to show what it could do",
    "today": "if you make the first one lovely then they will let you do the rest",
    "needs": "a round underground station whose platform and track curve right round the middle under a row of tiled arches in green and cream, panels of coloured glass let into the vault with light in them, brass lamps hanging down, a stair with nobody on it, a ticket booth, an empty train with bright windows coming round the bend and its driver looking up, one shoe on the track, and in the middle a huge lamp made of coloured glass petals",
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


G = -330.0
BAYS = 20


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def lamp(w):
    """It is still on."""
    w.part = "petal"
    for j, la in enumerate((-1.22, -0.92, -0.62, -0.32, -0.02, 0.28, 0.58, 0.88, 1.18)):
        m = max(5, int(round(24 * math.cos(la))))
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m
            d = at(la, a)
            e = np.cross(UP, on_(a, 0, 1))
            v = np.cross(d, e) * (1 if np.cross(d, e)[1] > 0 else -1)
            big = math.tau * math.cos(la) * 500 / m
            t = ((GOLD, RUBY), (JADE, GOLD), (RUBY, JADE))[j % 3]
            for q, (h, wide) in enumerate(((-44, 0.50), (0, 0.86), (44, 0.50))):
                w.plate(d * 500 + v * h, d, e, (40, 17, big * wide * 0.9), t[0] if q == 1 else t[1])
    w.part = "chain"
    for q in range(8):
        w.ring(UP * (548 + 66 * q), X if q % 2 else Z, 29, 15, 12, 9, GOLD)
    for R, y, t in ((150, 498, GOLD), (92, 526, RUBY)):
        w.ring(UP * y, UP, R, 34, 28, int(math.tau * R / 44), t)
    for R, y in ((126, -500), (70, -536)):
        w.ring(UP * y, UP, R, 32, 28, int(math.tau * R / 42), GOLD)
    ball(w, -UP * 588, 34, UP, RUBY, 24, 9)


def seen(a, y, r):
    return W.unit(on_(a, y, r)) @ Z < 0.79


def vault(w):
    """Tiled arches, and windows of coloured glass in the ceiling."""
    def curve(g):                                                    # from the inner foot, over, to the outer
        return 818 - 206 * math.cos(g), 70 + 212 * math.sin(g)
    for k in range(BAYS):
        a = math.tau * k / BAYS + 0.157
        if not seen(a, 0, 1000):
            continue
        o = on_(a, 0, 1)
        s = np.cross(UP, o)
        w.part = "arch"
        for q in range(13):
            r, y = curve(math.pi * q / 12)
            r2, y2 = curve(math.pi * (q + 0.1) / 12)
            t = W.unit(o * (r2 - r) + UP * (y2 - y))
            w.plate(on_(a, y, r), np.cross(s, t), t, (62, 34, 50), JADE if q % 2 else GOLD)
        w.part = "pier"
        for r in (612, 1024):
            for q in range(7):
                y = G + 28 + 56 * q
                if math.hypot(r, y) < 1090:
                    w.plate(on_(a, y, r), o, UP, (66 if q else 84, 44, 53), JADE if q in (0, 6) else W.BLUE)
        glass = k % 3 == 0
        for i in range(1, 5):                                        # the tiles between one arch and the next
            b = a + math.tau / BAYS * i / 5
            if not seen(b, 0, 1000):
                continue
            o2 = on_(b, 0, 1)
            s2 = np.cross(UP, o2)
            for q in range(12):
                r, y = curve(math.pi * (q + 0.5) / 12)
                r2, y2 = curve(math.pi * (q + 0.6) / 12)
                t = W.unit(o2 * (r2 - r) + UP * (y2 - y))
                n = np.cross(s2, t)
                if glass and 3 <= q <= 8:
                    w.part = "glass"
                    w.plate(on_(b, y, r), n, t, (r * math.tau / BAYS / 5 * 0.80, 9, 44), (GOLD, RUBY, JADE)[(q + (0 if i in (1, 4) else 1)) % 3])
                else:
                    w.part = "tile"
                    lean = 1 if (q + i) % 2 else -1                  # laid like the bones of a herring
                    w.plate(on_(b, y, r), n, W.unit(t + s2 * 0.55 * lean), (26, 13, 58), W.BLUE if (q + 2 * i) % 7 else JADE)


def platform(w):
    for j, (r, y, t) in enumerate(((642, G - 8, W.BLUE), (700, G - 8, W.BLUE), (752, G - 8, GOLD))):
        w.part = "edge" if j == 2 else "platform"
        m = int(math.tau * r / 66)
        for k in range(m):
            a = math.tau * k / m
            w.plate(on_(a, y, r), UP, np.cross(UP, on_(a, 0, 1)), (50, 18, 60), t if j != 1 or k % 6 else JADE)
    w.part = "rail"
    for r in (822, 912):
        m = int(math.tau * r / 72)
        for k in range(m):
            a = math.tau * k / m
            w.plate(on_(a, G - 92, r), UP, np.cross(UP, on_(a, 0, 1)), (15, 22, 69), RUBY)
    w.part = "sleeper"
    for k in range(60):
        a = math.tau * k / 60
        w.plate(on_(a, G - 120, 867), UP, on_(a, 0, 1), (36, 18, 176), W.BLUE)
    w.part = "shoe"                                                  # a lady lost a shoe
    c = on_(1.05, G - 84, 868)
    f = np.cross(UP, on_(1.05, 0, 1))
    w.rod([c - f * 34 + UP * 30, c + f * 4 + UP * 14, c + f * 44 + UP * 6], 26, 14, 40, RUBY, normal=UP)
    w.rod([c - f * 34 + UP * 24, c - f * 34], 11, 11, 24, GOLD, normal=f)


def train(w):
    """Empty, every nine minutes, rather slowly."""
    for car in range(3):
        for q in range(9):
            a = 2.10 + 0.40 * car + 0.041 * q
            o = on_(a, 0, 1)
            s = np.cross(UP, o)
            w.part = "train"
            for r, side in ((800, -1), (936, 1)):
                for h, big, t in ((-48, 54, RUBY), (8, 52, None), (64, 50, RUBY)):
                    if t is None and q % 4 == 0:
                        t = RUBY
                    w.plate(on_(a, G + h, r), o, UP, (36, 13, big), GOLD if t is None else t)
            w.plate(on_(a, G + 98, 868), UP, o, (36, 14, 138), JADE)
            if q % 2:
                w.plate(on_(a, G - 84 + 12, 868), UP, o, (32, 10, 120), W.BLUE)
    a = 2.055                                                        # the front of it, and the driver
    o, c = on_(a, 0, 1), on_(a, G, 868)
    s = -np.cross(UP, o)
    s = s if s @ (on_(a - 0.1, 0, 868) - on_(a, 0, 868)) > 0 else -s
    w.part = "train"
    for x in (-54, 54):
        w.plate(c + o * x + UP * 22, s, UP, (28, 14, 160), RUBY)
    for h in (-50, 92):
        w.plate(c + UP * h, s, o, (24, 14, 78), RUBY)
    for x in (-34, 34):
        w.ring(c + o * x - UP * 78 + s * 10, s, 13, 13, 12, 7, GOLD)
    w.part = "driver"
    ball(w, c + UP * 22 - s * 14, 25, UP, GOLD, 20, 9)
    w.plate(c + UP * 52 - s * 12, UP, o, (52, 12, 52), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 32 + s * 12 + o * 10 * e, s, UP, (8, 5, 10), W.BLUE)


def rest(w):
    w.part = "brass"                                                 # brass lamps hang down in the bays
    for k in range(BAYS):
        a = math.tau * (k + 0.5) / BAYS + 0.157
        if not seen(a, 0, 1000) or k % 2:
            continue
        c = on_(a, 128, 700)
        w.rod([c + UP * 120, c + UP * 30], 8, 8, 44, GOLD, normal=X)
        w.ring(c, UP, 46, 13, 13, 12, GOLD)
        for q in range(5):
            g = math.tau * q / 5
            w.plate(c + on_(g, -20, 46), on_(g, 0, 1), UP, (19, 19, 30), JADE)
    w.part = "stair"                                                 # nobody on it
    for e, a0 in ((1, 0.62), (-1, 2.72)):
        for q in range(11):
            a = a0 - e * 0.042 * q
            w.plate(on_(a, G + 16 + 25 * q, 688), UP, on_(a, 0, 1), (46, 20, 128), GOLD if q % 2 else W.BLUE)
    w.part = "dome"                                                  # coloured glass up in the top
    for j, la in enumerate((0.62, 0.78, 0.94, 1.10, 1.26)):
        m = int(48 * math.cos(la))
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (j % 2)) / m)
            if d @ Z < 0.80:
                w.plate(d * 1090, -d, np.cross(UP, d), (120, 14, math.tau * 1090 * math.cos(la) / m * 0.62), ((JADE, W.BLUE), (GOLD, W.BLUE), (RUBY, GOLD), (JADE, GOLD), (RUBY, GOLD))[j][k % 2])
    w.part = "rib"
    for k in range(12):
        pts = [at(la, math.tau * k / 12) * 1066 for la in np.linspace(0.48, 1.40, 10)]
        if pts[0] @ Z < 0.8 * 1066:
            w.rod(pts, 30, 32, 78, GOLD, normal=lambda q: W.unit(q))
    w.part = "pit"                                                   # what is under the platform
    for k in range(22):
        a = math.tau * k / 22
        pts = [at(la, a) * 1000 for la in np.linspace(-0.62, -1.42, 9)]
        w.rod(pts, 60, 34, 78, (JADE, W.BLUE)[k % 2], normal=lambda q: W.unit(q), taper=lambda t: 1.1 - 0.7 * t)


def build(w):
    lamp(w)
    train(w)
    platform(w)
    rest(w)
    vault(w)
    w.part = "brick"
    courses(w, lambda d, i, k: W.BLUE, base=1150, tall=84, wide=126)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "petal", "chain", "arch", "glass", "tile", "pier", "edge", "rail", "shoe", "train", "driver", "brass", "stair", "dome", "rib")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gramophones", "membrane": "CityLights", "cytoplasm": ("Fare", "disc"), "sky": "Undercroft"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
