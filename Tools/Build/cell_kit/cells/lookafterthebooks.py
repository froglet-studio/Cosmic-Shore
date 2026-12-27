"""The old library at Coimbra, in Portugal, at a quarter past eight in the evening, when they have just locked up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "lookafterthebooks"
SEED = 5239
NAME = "The Bats Look after the Books"
DESCRIPTION = "It is about three hundred years old, and most of it is gold. The shelves go up to the ceiling and there are ladders that slide into the shelves when nobody wants them. There are sixty thousand books. There are a great many things that like to eat books, and most of them are about as long as an eyelash. So there are the walls, which are seven feet thick, and the wood, which smells of something that the beetles do not care for, and there are the bats. Nobody can say when they moved in. They live behind the top shelf, and they are about as big as your thumb, and all day long you would not know, except that sometimes when it is going to rain you can hear them talking. When the door is shut they come out. They go round and round in the dark, and they eat everything that was going to eat a book. Then they go outside for a drink of water, through a gap that nobody has mended, on purpose. There is only one difficulty with it. So every evening somebody goes round with big leather covers and puts them on the tables, and every morning somebody takes them off and gives the floor a wipe. The core is the big globe. It has got its cover half on."
ORIGIN = {
    "maker": "a king who was fond of gold",
    "today": "if it eats books then something eats it",
    "needs": "a tall room that is all gold, with bookcases going up in two rows, a gallery with a rail held up on tapering pillars, ladders, thousands of books, arches, a painted ceiling, long dark tables, a great globe of the world in a wooden ring with a leather cover coming down over the top of it, a long string of small bats coming out from behind the top shelf and going round and round and out at a gap over the door, beetles that ought to have been more careful, a man putting a cover on a table, a lady with a mop, a portrait of a king, a book that somebody left open, and a candlestick with nothing in it",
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


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -680.0


def world_(d):
    a = math.atan2(d[2], d[0]); t = math.asin(max(-1, min(1, d[1]))); v = math.sin(2.1 * a + 0.6) * math.cos(1.7 * t) + 0.6 * math.sin(3.3 * a - 2 * t + 1.1) + 0.35 * math.sin(6 * a + 5 * t); return v > 0.32


def globe(w):
    w.part = "globe"
    coat(w, lambda x, y, d: None if d[1] > 0.46 else (GOLD if world_(d) else W.BLUE), 2000, 486)
    w.part = "line round the globe"
    for y in (-0.62, -0.32, 0.0, 0.32):
        w.ring(UP * 512 * y, UP, 512 * math.sqrt(1 - y * y), 7, 9, int(60 * math.sqrt(1 - y * y)), JADE)
    w.part = "leather cover"
    n = 40
    for k in range(n):
        a = math.tau * k / n; low = 0.20 + 0.17 * math.sin(3 * a + 0.8) + 0.08 * math.sin(7 * a)
        for j in range(9):
            th = 1.50 - 0.135 * j
            if th < low or (j == 0 and k % 5) or (j == 1 and k % 2):
                continue
            wd = max(34, math.tau * 545 * math.cos(th) / n * (2 if j == 1 else 1) * 0.95); R = 543 + 11 * math.sin(8 * a) * (j / 8); d = np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)]); w.plate(d * R, W.unit(d + on_(a + 1.57, 0, 0.35 * math.cos(8 * a) * j / 8)), W.unit(np.cross(d, np.cross(UP, d)) + 1e-6), (wd, 14, 71), RUBY)
    w.part = "wooden ring that it stands in"
    w.ring(UP * -60, UP, 604, 30, 46, 74, GOLD)
    for k in range(6):
        a = math.tau * (k + 0.5) / 6
        for i in range(8):
            y = -100 - 72 * i
            if y > FL + 20:
                w.plate(on_(a, y, 606 + 16 * math.sin(1.3 * i)), on_(a, 0, 1), UP, (34 + 14 * (i % 2), 34 + 14 * (i % 2), 70), GOLD)


def shelves(w):
    r = np.random.default_rng(1728); n = 20
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        o = -on_(a, 0, 1); s = np.cross(UP, o); W2 = math.tau * 880 / n; door = abs(math.sin(a) + 1) < 0.03
        for j in range(10):
            y = FL + 74 + 104 * j
            if y > 330 + 60:
                break
            if j == 5:
                continue
            c = on_(a, y, 880); w.part = "shelf"; w.plate(c - UP * 50, UP, s, (70, 12, W2 * 0.9), GOLD)
            if door and j < 5:
                continue
            w.part = "book"; x = -W2 * 0.40
            while x < W2 * 0.38:
                b = r.uniform(14, 27); h = r.uniform(66, 88); w.plate(c + s * (x + b / 2) + UP * (h / 2 - 42), W.unit(o), W.unit(UP + s * (0.16 if r.random() < 0.1 else 0)), (b * 0.92, 44, h), (RUBY, JADE, W.BLUE, RUBY, JADE)[int(r.integers(0, 5))]); x += b
        w.part = "gold pillar"; q = math.tau * k / n
        if math.sin(q) < 0.76:
            for i in range(5):
                f = i / 4; w.plate(on_(q, FL + 60 + 104 * i, 822), on_(q, 0, 1), UP, (20 + 26 * f, 20 + 26 * f, 101), GOLD)
            for i in range(4):
                w.plate(on_(q, FL + 640 + 104 * i, 868), on_(q, 0, 1), UP, (34, 24, 101), GOLD)
        w.part = "gallery"
        w.plate(on_(a, -92, 812), UP, s, (124, 18, W2 * 0.93), GOLD); w.plate(on_(a, -8, 756), o, s, (14, 14, W2 * 0.88), GOLD)
        for i in range(5):
            w.plate(on_(a, -48, 756) + s * (-88 + 44 * i), o, UP, (13, 13, 66), JADE if i % 2 else GOLD)
        w.part = "arch"
        for i in range(7):
            g = math.pi * (i + 0.5) / 7; w.plate(on_(a, 396, 868) + s * math.cos(g) * W2 * 0.42 + UP * math.sin(g) * 92, o, W.unit(-s * math.sin(g) + UP * math.cos(g)), (26, 30, 58), GOLD)
    w.part = "painted ceiling"
    for j in range(5):
        th = 0.60 + 0.17 * j; R = 1085; m = max(6, int(40 * math.cos(th)))
        for k in range(m):
            a = math.tau * (k + 0.5) / m
            if math.sin(a) * math.cos(th) > 0.70:
                continue
            d = np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)]); w.plate(d * R, d, W.unit(np.cross(d, np.cross(UP, d))), (math.tau * R * math.cos(th) / m * 0.94, 14, 172), (W.BLUE, JADE, W.BLUE, RUBY)[(k + 2 * j) % 4])
    w.part = "floor"
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, z = 92.0 * i, 92.0 * j
            if math.hypot(x, z) < 850:
                w.plate(np.array([x, FL - 14, z]), UP, X, (87, 16, 87), W.BLUE if (i + j) % 2 else JADE)


def bat(w, c, f, k, t, flap):
    s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, u, f, (20 * k, 18 * k, 40 * k), t)
    for e in (-1, 1):
        w.plate(c + s * 32 * k * e + u * 9 * k * flap, W.unit(u - s * e * 0.5 * flap), W.unit(s * e + u * 0.5 * flap), (38 * k, 6, 46 * k), t); w.plate(c + s * 70 * k * e + u * 13 * k * flap - f * 7 * k, W.unit(u + s * e * 0.35 * flap), W.unit(s * e - f * 0.4 - u * 0.35 * flap), (26 * k, 6, 42 * k), t); w.plate(c + f * 20 * k + u * 14 * k + s * 7 * k * e, f, W.unit(u + s * 0.3 * e), (8 * k, 6, 15 * k), t)


def bats(w):
    w.part = "bat"
    N = 84
    def at(q):
        f = q / N; a = -2.5 + 13.6 * f; R = 700 + 60 * math.sin(6 * f); return on_(a, 420 - 560 * f ** 1.3 + 40 * math.sin(9 * f), R)
    for q in range(N):
        c = at(q) + np.array([20 * math.sin(7 * q), 26 * math.sin(4.3 * q), 20 * math.cos(5 * q)]); f = W.unit(at(q + 0.5) - at(q))
        if c[2] > 640 and abs(c[0]) < 330 and abs(c[1]) < 190:
            continue
        if abs(c[1] + 60) < 75 and float(np.hypot(c[0], c[2])) < 660:
            continue
        bat(w, c, f, 0.9 + 0.25 * math.sin(3 * q), JADE if q % 4 == 0 else RUBY, (1, 0.2, -0.8)[q % 3])
    w.part = "beetle that ought to have been more careful"
    for q in range(9):
        a = 0.7 * q + 0.3; c = on_(a, 130 - 60 * (q % 4), 675)
        if math.sin(a) > 0.8:
            continue
        w.plate(c, UP, on_(a + 1.57, 0, 1), (17, 13, 26), GOLD)
        for e in (-1, 1):
            w.plate(c + UP * 12 + on_(a, 0, 14 * e), W.unit(UP + on_(a, 0, 0.6 * e)), on_(a + 1.57, 0.3, 1), (13, 5, 26), JADE)


def staff(w):
    for x, z, g, name in ((-470.0, 600.0, 0.5, 1), (500.0, 560.0, -0.4, 0)):
        c = np.array([x, FL, z]); f = on_(g, 0, 1); s = np.cross(UP, f); w.part = "long dark table"
        for i in range(4):
            w.plate(c + UP * 128 + s * (-54 + 36 * i), UP, f, (34, 18, 330), GOLD)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + f * 136 * a + s * 50 * b + UP * 60, f, UP, (28, 28, 118), GOLD)
        w.part = "cover on a table"
        n0 = 7 if name else 4
        for i in range(n0):
            q = c + f * (-150 + 50 * i); w.plate(q + UP * 146, UP, f, (150, 9, 48), RUBY)
            for e in (-1, 1):
                w.plate(q + UP * (104 + 6 * (i % 2)) + s * 82 * e, W.unit(s * e + f * 0.25 * (-1) ** i), UP, (46, 9, 80), RUBY)
    w.part = "man putting a cover on a table"
    c = np.array([500.0, FL, 560.0]); f = on_(-0.4, 0, 1); s = np.cross(UP, f); man(w, c + f * 110 + s * 118, -W.unit(s * 0.8 + f * 0.6), JADE, 0.80, GOLD, ((0.8, 0.3), (0.8, 0.3)), RUBY)
    w.part = "lady with a mop"
    p, f, u, s = man(w, np.array([-60.0, FL, 760.0]), W.unit(np.array([0.7, 0, -0.5])), RUBY, 0.74, GOLD, ((0.7, 0.4), (0.9, 0.1)), JADE); w.ring(p(0, 58, 0), u, 62, 96, 13, 12, RUBY); a, b = p(120, 14, 10), p(40, 250, 10); d = W.unit(b - a); L = float(np.linalg.norm(b - a)); w.plate((a + b) / 2, s, d, (12, 12, L), GOLD)
    for i in range(7):
        w.plate(a + s * (-24 + 8 * i) + f * 12, f, W.unit(-u * 0.6 + f + s * 0.12 * (i - 3)), (7, 8, 44), W.BLUE)
    w.part = "portrait of a king"
    a = -math.pi / 2; o = -on_(a, 0, 1); s = np.cross(UP, o); c = on_(a, FL + 330, 850)
    for e in (-1, 1):
        w.plate(c + s * 104 * e, o, UP, (30, 26, 320), GOLD); w.plate(c + UP * 158 * e, o, s, (30, 26, 236), GOLD)
    w.plate(c - o * 8, o, UP, (180, 10, 286), JADE); w.plate(c + o * 6 - UP * 74, o, s, (130, 14, 150), RUBY); w.plate(c + o * 12 + UP * 46, o, UP, (66, 16, 84), GOLD)
    for e in (-1, 1):
        for i in range(3):
            w.plate(c + o * 18 + s * (46 + 6 * i) * e + UP * (76 - 34 * i), o, UP, (28, 16, 32), W.BLUE)
    w.part = "book that somebody left open"
    c = np.array([-470.0, FL + 166, 600.0]) + on_(0.5, 0, 150)
    for e in (-1, 1):
        w.plate(c + on_(0.5, 6, 26 * e), W.unit(UP - on_(0.5, 0, 0.25 * e)), on_(0.5 + 1.57, 0, 1), (48, 12, 78), W.BLUE)
    w.part = "candlestick with nothing in it"
    c = np.array([500.0, FL + 137, 560.0]) - on_(-0.4, 0, 130) * -1; w.ring(c + UP * 8, UP, 24, 10, 14, 8, JADE); w.plate(c + UP * 46, X, UP, (13, 13, 72), JADE); w.ring(c + UP * 88, UP, 15, 14, 9, 7, JADE)


def build(w):
    globe(w)
    staff(w)
    shelves(w)
    bats(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "globe", "line round the globe", "leather cover", "wooden ring that it stands in", "shelf", "book", "gold pillar", "gallery", "arch", "painted ceiling", "floor", "bat", "beetle that ought to have been more careful", "long dark table", "cover on a table", "man putting a cover on a table", "lady with a mop", "portrait of a king", "book that somebody left open", "candlestick with nothing in it")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Dust", "layers"), "sky": "Library"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
]
HIVES = []
