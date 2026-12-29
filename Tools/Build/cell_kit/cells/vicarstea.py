"""The inside of a hill, on the day that they put the dye in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, stare, line

KEY = "vicarstea"
SEED = 4099
NAME = "It Came Out in the Vicar's Tea"
DESCRIPTION = "There is a river, and it goes along very nicely as far as the hill, and then it goes down a hole. Nobody has seen it since. People have put things down there to find out. They have put down corks, and a letter, and a duck. So a professor came with ten pounds of green powder in a bucket, and tipped it in, and looked at his watch. It is quite safe. It goes a very long way. On Wednesday it came out in the brewery. On Thursday it came out in the baths, and there was a colonel in them. It came out in the fountain, and in a lady's washing, and on Sunday morning it came out in the vicar's tea. The professor has gone home. He was very pleased. The core is the duck. It went in white, in March. It has been round every single bit of it, and it could have told them, and nobody asked."
ORIGIN = {
    "maker": "a river that goes down a hole, and ten pounds of green",
    "today": "if you want to know where something goes then paint it",
    "needs": "the inside of a limestone hill cut open, a river pouring down a hole at the top beside a professor with a bucket, and green water branching away from it through hundreds of winding pipes and chambers and pots all round the walls, coming out at the bottom in a fountain, a bath with a colonel in it, a row of beer barrels, a tap, a washing line and an enormous teapot, and a duck",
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


def path(la0, a0, la1, a1, seed, n=26, r=1035):
    r_ = np.random.default_rng(seed)
    p, q, s = r_.uniform(0, 6.28, 3)
    out = []
    for t in np.linspace(0, 1, n):
        k = math.sin(math.pi * t)
        out.append(at(la0 + (la1 - la0) * t + 0.10 * k * math.sin(9 * t + p), a0 + (a1 - a0) * t + 0.16 * k * math.sin(7 * t + q)) * (r + 32 * k * math.sin(6 * t + s)))
    return out


def tube(w, pts, wide, tm, high=22):
    run = []
    for q in list(pts) + [None]:
        if q is not None and W.unit(q) @ Z < 0.76:
            run.append(q)
            continue
        if len(run) > 2:
            w.rod(run, wide, high, 54, tm, normal=lambda q: W.unit(q), taper=lambda t: 0.8 + 0.35 * abs(math.sin(9 * t)))
        run = []


SINK = (1.02, 1.95)
ENDS = [(-0.30, a) for a in (0.62, 2.52, 3.25, 3.95, 4.65, 5.35, 6.05)]


def river(w):
    """Then it goes down a hole."""
    w.part = "river"
    pts = [at(1.36 - 0.34 * t, 4.9 - 2.95 * t + 0.10 * math.sin(9 * t)) * 1050 for t in np.linspace(0, 1, 26)]
    for e in (-1, 1):
        tube(w, [q + W.unit(np.cross(q, UP)) * 40 * e for q in pts[::2]], 62, W.BLUE, 14)
    w.part = "green"                                                 # it goes a very long way
    k = 0
    mids = []
    for i, (la, a) in enumerate(((0.62, 2.75), (0.62, 0.45), (0.60, 3.7), (0.66, 4.7), (0.60, 5.7))):
        tube(w, path(SINK[0], SINK[1] if a < 4.5 else SINK[1] - 0.0, la, a, 40 + i), 74, JADE, 26)
        mids.append((la, a))
    low = []
    for i, (la, a) in enumerate(mids):
        for e in (-1, 1):
            q = (0.18 + 0.06 * math.sin(3 * i + e), a + 0.34 * e)
            tube(w, path(la, a, q[0], q[1], 60 + 2 * i + e), 54, JADE)
            low.append(q)
    for i, (la, a) in enumerate(ENDS):
        near = sorted(low, key=lambda q: abs(((q[1] - a + math.pi) % math.tau) - math.pi))[:2]
        for j, q in enumerate(near):
            d = ((a - q[1] + math.pi) % math.tau) - math.pi
            tube(w, path(q[0], q[1], la, q[1] + d, 90 + 2 * i + j), 40, JADE)
    w.part = "dead end"                                              # the ways that it does not go
    r = np.random.default_rng(3)
    for i in range(46):
        la, a = r.uniform(-0.12, 1.0), r.uniform(0, math.tau)
        tube(w, path(la, a, la + r.uniform(-0.3, 0.3), a + r.uniform(-0.5, 0.5), 200 + i, n=12, r=1072), 30, (RUBY, GOLD, W.BLUE)[i % 3], 16)
    w.part = "pot"
    for i, (la, a) in enumerate(mids + low):
        d = at(la, a)
        if d @ Z < 0.74:
            for j, R in enumerate((104, 62)):
                w.ring(d * (1030 + 24 * j), d, R, 30, 26, int(math.tau * R / 38), GOLD if j == 0 else JADE)


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def ends(w):
    """On Wednesday it came out in the brewery."""
    for i, (la, a) in enumerate(ENDS):
        o = on_(a, 0, 1)
        s = np.cross(UP, o)
        b = o * 930 + UP * -440
        w.part = "pour"
        w.rod([at(la, a) * 1030, o * 960 + UP * -310, b + UP * 74], 36, 15, 40, JADE, normal=o)
        w.part = "place"
        if i % 6 == 0:                                               # the fountain
            for j, (R, y) in enumerate(((118, 10), (70, 92), (36, 158))):
                w.ring(b + UP * y, UP, R, 26, 24, int(math.tau * R / 42), GOLD)
            for k in range(8):
                g = math.tau * k / 8
                d = X * math.cos(g) + Z * math.sin(g)
                w.rod([b + UP * 190, b + UP * 236 + d * 46, b + UP * 170 + d * 92, b + UP * 60 + d * 104], 13, 9, 38, JADE, normal=d)
        elif i % 6 == 1 and i < 6:                                             # and there was a colonel in them
            for j, R in enumerate((96, 104, 100)):
                w.ring(b + UP * 34 * (j + 0.5), UP, R, 32, 20, 16, RUBY)
            w.ring(b + UP * 92, UP, 60, 14, 50, 10, JADE)
            ball(w, b + UP * 158, 34, UP, GOLD, 21, 9)
            for e in (-1, 1):
                w.rod([b + UP * 148 - o * 36, b + UP * 150 - o * 40 + s * 44 * e], 17, 14, 38, W.BLUE, normal=-o)
        elif i % 6 == 2:
            for x, y in ((-1, 0), (0, 0), (1, 0), (-0.5, 1), (0.5, 1), (0, 2)):
                c = b + s * 104 * x + UP * (50 + 88 * y)
                for q in (-1, 0, 1):
                    w.ring(c + o * 40 * q, o, 41 if q else 48, 36, 13, 10, GOLD if q else RUBY)
        elif i % 6 == 3:                                             # and in a lady's washing
            for e in (-1, 1):
                w.rod([b + s * 190 * e, b + s * 190 * e + UP * 250], 16, 16, 60, GOLD, normal=o)
            w.rod([b + s * 190 * t + UP * (246 - 30 * (1 - t * t)) for t in np.linspace(-1, 1, 9)], 7, 7, 46, W.BLUE, normal=o)
            for q in range(4):
                c = b + s * (-132 + 88 * q) + UP * 150
                for y in (30, -10, -50):
                    w.plate(c + UP * y, -o, UP, (66 if q % 2 else 50, 9, 37), JADE if q % 3 else RUBY)
        elif i % 6 == 4:
            for q, big in enumerate((44, 66, 78, 78, 64, 40)):
                w.ring(b + UP * (16 + 32 * q), UP, big, 30, 14, int(math.tau * big / 34), RUBY)
            ball(w, b + UP * 214, 15, UP, GOLD, 17, 6)
            w.rod([b + s * 70 + UP * 70, b + s * 118 + UP * 106, b + s * 146 + UP * 164], 26, 24, 34, RUBY, normal=o)
            for k in range(7):
                g = -1.2 + 0.4 * k
                w.plate(b - s * (84 + 50 * math.cos(g)) + UP * (104 + 52 * math.sin(g)), o, s * math.sin(g) + UP * math.cos(g), (15, 18, 20), GOLD)
        else:
            w.rod([b + o * 40, b + o * 40 + UP * 190, b - o * 34 + UP * 206, b - o * 58 + UP * 160], 34, 34, 44, GOLD, normal=s)
            w.rod([b + UP * 236 - s * 48, b + UP * 236 + s * 48], 18, 18, 46, RUBY, normal=UP)
            for j in range(2):
                w.ring(b - o * 58 + UP * (20 + 30 * j), UP, 44 + 6 * j, 28, 13, 11, W.BLUE)
        person(w, b - o * 190 + s * 90, UP, W.unit(o - s * 0.4), (JADE, RUBY, GOLD)[(i + 1) % 3], k=1.75, arms=((0.8, 1.1), (0.9, 1.0)))


def professor(w):
    d = at(SINK[0] - 0.02, SINK[1] + 0.34)
    p = d * 985
    f = W.unit(np.cross(d, UP) * -1.0)
    person(w, at(0.76, 2.28) * 960, UP, W.unit(-at(0, 2.28)), RUBY, k=2.3, arms=((0.8, 0.8), (0.9, -0.3)))
    w.part = "bucket"
    c = at(0.90, 2.08) * 960
    for q in range(3):
        w.ring(c + UP * 24 * q, UP, 30 + 6 * q, 22, 12, 9, GOLD)


def green_(w):
    """The village."""
    w.part = "green one"
    for ix in range(-13, 14):
        for iz in range(-13, 14):
            q = np.array([ix * 82.0 + (iz % 2) * 41, -468, iz * 82.0])
            m = math.hypot(q[0], q[2])
            if np.linalg.norm(q) < 1112 and m > 200:
                path_ = abs(m - 690) < 46 or abs(q[0] + 60 * math.sin(q[2] / 160)) < 48 and q[2] > 0
                w.plate(q, UP, X, (76, 18, 76), GOLD if path_ else W.BLUE if (ix + 2 * iz) % 5 else JADE)
    for i, (x, z) in enumerate(((-250, 640), (270, 720), (-560, 640), (560, 700))):
        c = np.array([float(x), -458.0, float(z)])
        w.part = "tree"
        w.rod([c, c + UP * 96], 20, 20, 44, GOLD, normal=Z)
        ball(w, c + UP * 142, 50, UP, RUBY if i % 2 else JADE, 27, 14)


def duck(w):
    """It could have told them, and nobody asked."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.20, [(15, RUBY, 30), (45, W.BLUE, 26), (74, JADE, 24)], lid=0.42, colour=JADE)
    w.part = "bill"
    for j, y in enumerate((-0.10, -0.25)):
        for q in range(7):
            x = 0.105 * (q - 3)
            p, n = spot(FACE, x, y + (0.05 if j else -0.05) * abs(q - 3) ** 1.5 * 0.4, 490)
            w.plate(p + n * (84 - 8 * abs(q - 3)) * 0.5, UP * (1 if j == 0 else -1), n, (47, 26, 92 - 8 * abs(q - 3)), GOLD)
    w.part = "tuft"
    for k in range(5):
        d = W.unit(UP + s * 0.17 * (k - 2) + FACE * 0.10)
        w.rod([d * 490, d * 560 + s * 12 * (k - 2), d * (640 - 14 * abs(k - 2)) + s * 40 * (k - 2)], 34, 14, 46, JADE, normal=FACE, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "wing"
    for e in (-1, 1):
        for q in range(5):
            d = W.unit(s * e - UP * (0.10 + 0.15 * q) - FACE * 0.05 * q)
            v = W.unit(np.cross(np.cross(d, -FACE - UP * 0.3), d))
            for k in range(3):
                g = W.unit(d + v * 0.21 * (k - 0.4))
                w.plate(g * (496 + 9 * (q % 2)), g, v, (68, 18, 96), JADE if (q + k) % 3 else W.BLUE)


def build(w):
    duck(w)
    river(w)
    professor(w)
    ends(w)
    green_(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1148, tall=90, wide=124)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None if d @ Z > -0.25 else (RUBY, None, GOLD, None)[int((math.atan2(d[1], d[0]) + 7) * 2.2) % 4])
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "bill", "tuft", "wing", "green", "river", "dead end", "pot", "pour", "place", "bucket", "tree", "green one")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Hivehall", "cytoplasm": ("Drop", "streams"), "sky": "River"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Heron", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
