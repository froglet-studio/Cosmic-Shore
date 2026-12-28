"""A very small railway, a long way under a big city, that has not got any seats."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, stare, line

KEY = "nopassengers"
SEED = 3797
NAME = "Nobody Has Ever Got On"
DESCRIPTION = "There is another railway, underneath the one that you know about. It has got stations, and signals, and a map. It is about as high as your chin. There is nobody driving it, and there is nowhere to sit, because it is for letters. They come down a slide, in bags. Somebody pulls a handle, and off it goes, by itself, in the dark, under the palace and under the shops, and it is quicker than a van, and it has never once been stuck behind a bus. The core is the postmark. It gets everything as it goes by, thump, thump, and it has a look at the front, and it never says a word about what it has read there. One of them had no stamp and only said, To Grandad. They stopped the whole line. It took a day and a half. He was in Leeds."
ORIGIN = {
    "maker": "a lot of letters and a lot of traffic",
    "today": "if you dig a hole for it then a letter can go under anybody",
    "needs": "two narrow tracks curving round through tunnels ribbed with iron, small square trains with no windows and piles of bags in them, long slides with letters coming down, letters flying up in a stream, small people sorting them into racks, and a great round stamp",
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


def letter(w, c, n, up, k, team, stamp):
    """It has a look at the front."""
    n = W.unit(n)
    u = W.unit(up - n * (up @ n))
    s = np.cross(u, n)
    w.plate(c, n, s, (62 * k, 9, 98 * k), W.BLUE)
    w.plate(c + n * 9 + s * 32 * k + u * 15 * k, n, u, (19 * k, 8, 23 * k), stamp)
    for q in range(2):
        w.plate(c + n * 9 - s * (12 + 6 * q) * k - u * (2 + 14 * q) * k, n, s, (7 * k, 7, (46 - 12 * q) * k), team)


def track_at(j, t):
    """Under the palace and under the shops."""
    la = (-0.46, 0.44)[j] + 0.13 * math.sin(2 * t + 2.0 * j)
    return at(la, t)


def lines(w):
    for j in range(2):
        n = 132
        for i in range(n):
            t0, t1 = math.tau * i / n, math.tau * (i + 1) / n
            d, e_ = track_at(j, t0), track_at(j, t1)
            m = W.unit(d + e_)
            if m @ Z > 0.80:
                continue
            go = W.unit(e_ - d)
            up = W.unit(UP - go * (UP @ go))
            side = np.cross(up, go)
            if side @ m < 0:
                side = -side
            long = np.linalg.norm(e_ - d) * 950
            base = m * 950 - up * 84
            w.part = "rail"
            for e in (-1, 1):
                w.plate(base + side * 42 * e + up * 13, up, go, (12, 14, long * 0.95), JADE)
            w.part = "sleeper"
            w.plate(base, up, side, (long * 0.52, 12, 124), GOLD if i % 2 else W.BLUE)
            if i % 6 == 0:                                       # the iron ribs
                w.part = "rib"
                for q in range(15):
                    a = -0.6 + (math.pi + 1.2) * q / 14
                    o = side * math.cos(a) + up * math.sin(a)
                    c = m * 950 + o * 148 + up * 6
                    if 520 < np.linalg.norm(c) < 1118:
                        w.plate(c, -o, W.unit(np.cross(o, go)), (34, 18, 41), RUBY if j else GOLD)


def train(w, j, t, cars, team, trim):
    """It is about as high as your chin."""
    for q in range(cars):
        a = t + 0.215 * q
        d = track_at(j, a)
        if d @ Z > 0.80:
            continue
        go = W.unit(track_at(j, a + 0.02) - track_at(j, a - 0.02))
        up = W.unit(UP - go * (UP @ go))
        side = np.cross(up, go)
        c = d * 950 - up * 10
        w.part = "train"
        box(w, c, go, side, up, (176, 92, 78), team if q else trim, cut=((2, 1),) if q else ())
        for e in (-1, 1):
            for g in (-1, 1):
                w.ring(c + go * 58 * e + side * 44 * g - up * 48, side, 14, 13, 12, 7, W.BLUE)
        if q:
            w.part = "sack"
            for g, h in ((-52, 40), (0, 52), (52, 38)):
                ball(w, c + go * g + up * h, 37, up, W.BLUE if g else GOLD, 26, 11, skip=lambda o, up=up: o @ up < -0.3)
        else:
            w.plate(c - go * 96, -go, up, (34, 12, 34), GOLD)


def slides(w):
    """They come down a slide, in bags."""
    r = np.random.default_rng(7)
    for k, lo in enumerate((0.45, math.pi - 0.45, -0.75, math.pi + 0.75, -math.pi / 2)):
        o = X * math.cos(lo) + Z * math.sin(lo)
        s = np.cross(UP, o)
        pts = []
        for t in np.linspace(0, 1, 26):
            a = 4.2 * t
            pts.append(o * (820 - 90 * math.cos(a)) + s * 90 * math.sin(a) + UP * (760 - 1160 * t))
        pts = [p for p in pts if 600 < np.linalg.norm(p) < 1085]
        w.part = "slide"
        for a, b in zip(pts, pts[1:]):
            go = W.unit(b - a)
            up = W.unit(UP - go * (UP @ go))
            sd = np.cross(up, go)
            c = (a + b) / 2
            L = float(np.linalg.norm(b - a)) * 0.93
            w.plate(c, up, go, (76, 12, L), RUBY if k % 2 else JADE)
            for e in (-1, 1):
                w.plate(c + sd * 43 * e + up * 16, sd * e, go, (30, 10, L), GOLD)
        w.part = "letter"
        for i in range(3, len(pts) - 1, 4):
            go = W.unit(pts[i + 1] - pts[i])
            up = W.unit(UP - go * (UP @ go))
            letter(w, pts[i] + up * 30, W.unit(up + go * r.uniform(-0.4, 0.4)), go, 0.72, JADE if k % 2 else RUBY, GOLD)


def flying(w):
    """Thump, thump."""
    w.part = "letter"
    for i in range(46):
        t = i / 46
        a = math.tau * 1.0 * t + 0.3
        d = at(0.30 * math.sin(2 * a + 0.6), a)
        if d @ Z > 0.80:
            continue
        c = d * (640 + 40 * math.sin(5 * a))
        letter(w, c, W.unit(-d + UP * 0.5 * math.sin(7 * a) + np.cross(UP, d) * 0.4 * math.cos(5 * a)) * -1, W.unit(UP + np.cross(UP, d) * 0.5 * math.sin(3 * i)), 0.95, (JADE, RUBY, GOLD)[i % 3], (GOLD, JADE, RUBY)[i % 3])


def sorters(w):
    """They stopped the whole line."""
    y = -760.0
    w.part = "rack"
    for e in (-1, 1):
        for i in range(5):
            for h in range(4):
                c = np.array([e * (470.0 + 74 * i), y + 40 + 66 * h, 560.0 - 62 * i])
                if np.linalg.norm(c) > 1090:
                    continue
                n = W.unit(np.array([-e * 0.6, 0, 0.8]))
                s = np.cross(UP, n)
                w.plate(c - UP * 28, UP, s, (56, 9, 88), GOLD)
                w.plate(c + s * 46, s, UP, (56, 9, 58), GOLD)
                if (i * 3 + h) % 4:
                    for q in (-1, 0, 1):
                        w.plate(c + s * 24 * q - UP * 2, s, UP, (44, 9, 40), (W.BLUE, JADE, RUBY)[(i + h + q) % 3])
    w.part = "people"
    for x, z, coat, look in ((-330, 700, RUBY, -1), (330, 700, JADE, 1), (-560, 640, JADE, -1)):
        person(w, np.array([float(x), y - 10, float(z)]), UP, W.unit(np.array([look * 0.8, 0, -0.5])), coat, W.BLUE, 1.9, ((1.0, 0.9), (0.9, 0.2)))


def postmark(w):
    """It never says a word about what it has read there."""
    w.part = "mark"
    for th, team in ((0.92, RUBY), (0.62, RUBY)):
        s = np.cross(UP, FACE)
        n = int(math.tau * math.sin(th) * 482 / 44)
        for k in range(n):
            a = math.tau * k / n
            d = W.unit(FACE * math.cos(th) + (s * math.cos(a) + UP * math.sin(a)) * math.sin(th))
            w.plate(d * 482, d, W.unit(np.cross(FACE, d)), (30, 26, 40), team)
    for k in range(14):                                          # the letters round it, as ticks
        a = math.tau * (k + 0.5) / 14
        d = W.unit(FACE * math.cos(0.77) + (np.cross(UP, FACE) * math.cos(a) + UP * math.sin(a)) * math.sin(0.77))
        out = W.unit(np.cross(np.cross(FACE, d), d))
        w.plate(d * 482, d, out, (19, 25, 56), GOLD if k % 2 else JADE)
    for row in range(4):                                         # and the wavy lines that go off to the side
        for e in (-1, 1):
            arc(w, FACE, UP, [((1.00 + 0.10 * q) * e, 0.27 - 0.18 * row + 0.045 * (1 if q % 2 else -1)) for q in range(9)], 24, 20, RUBY, step=38, lift=482)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.20 * e, 0.12, ((15, W.BLUE, 22), (38, GOLD, 23)), lift=486)
    arc(w, FACE, UP, [(-0.13, -0.20), (0.13, -0.20)], 22, 18, JADE, lift=486)


def build(w):
    postmark(w)
    sorters(w)
    for j, t, cars, team, trim in ((0, 0.2, 5, JADE, RUBY), (0, 3.2, 5, RUBY, JADE), (1, -0.9, 5, RUBY, JADE), (1, 2.6, 5, JADE, RUBY)):
        train(w, j, t, cars, team, trim)
    slides(w)
    flying(w)
    lines(w)
    w.part = "ground"
    for ix in range(-10, 11):
        for iz in range(-10, 11):
            c = np.array([ix * 88.0, -780.0, iz * 88.0])
            if np.linalg.norm(c) < 1112:
                w.plate(c, UP, X, (83, 15, 83), JADE if ix % 5 == 0 and iz % 5 == 0 else W.BLUE)
    w.part = "wall_"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.80, base=1140, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "mark", "people", "letter", "train", "sack", "slide", "rack", "rail", "rib")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Signposts", "membrane": "Terminus", "cytoplasm": ("Trainset", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
