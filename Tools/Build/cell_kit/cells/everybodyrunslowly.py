"""Under the sea ice, where a cold finger is coming down, and who it is coming down on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, seen, line

KEY = "everybodyrunslowly"
SEED = 4351
NAME = "Everybody Run, Slowly"
DESCRIPTION = "The sea has got a lid on it. When the top of the sea freezes it squeezes the salt out, and the salt has to go somewhere, so it runs down in a thin cold stream, a great deal colder than ice, and the water freezes round it into a pipe. It comes down out of the roof like a finger. It is very pretty. It goes down, and down, and touches the bottom, and then it goes along. Everything that it touches turns to ice. There is a whole crowd of starfish down there, and some urchins, and they have all seen it. They are all running for their lives. They have been running since breakfast, and the front one has gone nearly a yard. The core is the oldest starfish. She has seen four of these. She is not running. She has gone and climbed up on something, and she is waiting for it to go past, and she is giving everybody else advice."
ORIGIN = {
    "maker": "some salt that had to go somewhere",
    "today": "if you are slow then start early",
    "needs": "a flat lid of ice overhead with a pale light in it, hung all over with small ice pipes, one enormous crooked pipe of ice that winds down past the middle from the roof to the sea bed with a dark stream inside, a web of white ice creeping outwards along the bottom from the foot of it, dozens of starfish in three colours all hurrying the same way with their arms up, prickly urchins rolling, a few of them caught, a seal looking down through its hole, and one very large old starfish wrapped round the core with her eyebrows raised",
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


BED = -560.0


def bed(x, z):
    return BED - 60 + 34 * math.sin(0.0061 * x + 1) * math.cos(0.0052 * z)


def old(w):
    """She has seen four of these."""
    s = np.cross(UP, FACE)
    t2 = np.cross(FACE, s)
    w.part = "arm"
    for k in range(5):
        g = math.pi / 2 + math.tau * k / 5
        o = s * math.cos(g) + t2 * math.sin(g)
        side_ = np.cross(FACE, o)
        for i in range(24):
            th = 0.17 + 0.088 * i
            wide = 330 * (1 - i / 25) ** 0.72 + 34
            wide = min(wide, 2 * 500 * math.sin(th) * math.tan(math.pi / 5) * 0.97 + 8)
            bend = 0.16 * math.sin(2.3 * th + 1.7 * k) * max(0, th - 0.7)
            m = max(1, round(wide / 50))
            for q in range(m):
                x = (q - (m - 1) / 2) * wide / m / 500
                d = W.unit((FACE * math.cos(th) + o * math.sin(th)) + side_ * (x + bend))
                along = W.unit(-FACE * math.sin(th) + o * math.cos(th))
                mid = abs(q - (m - 1) / 2) < 0.6
                w.plate(d * (500 + 26 * (1 - (2 * x * 500 / wide) ** 2)), W.unit(d + side_ * x * 0.6), W.unit(np.cross(d, along)), (39, 20, wide / m * 0.92), RUBY if mid and i % 2 else GOLD)
            if i % 2 == 0 and i > 2:
                w.part = "wart"
                for e in (-1, 1):
                    d = W.unit((FACE * math.cos(th) + o * math.sin(th)) + side_ * (bend + e * (wide / 1000 * 0.92)))
                    w.plate(d * 536, d, side_, (15, 26, 15), JADE)
                w.part = "arm"
    w.part = "stareye"
    for e in (-1, 1):
        p, n = spot(FACE, 0.135 * e, 0.07, 548)
        for R, b, t in ((48, 18, W.BLUE), (28, 20, RUBY)):
            w.ring(p, n, R, 26, b, max(7, int(R / 4.4)), t)
        arc(w, FACE, UP, [(0.05 * e, 0.235), (0.14 * e, 0.285), (0.235 * e, 0.25)], 20, 20, JADE, lift=560)
    arc(w, FACE, UP, [(-0.10, -0.10), (0.0, -0.135), (0.10, -0.10)], 18, 18, RUBY, lift=560)


def finger(w):
    """It is very pretty."""
    pts = []
    for t in np.linspace(0, 1, 46):
        y = 700 - (700 - bed(-560, 480)) * t
        a = 0.30 + 0.52 * t + 0.16 * math.sin(8 * t)
        R = 660 + 60 * math.sin(math.pi * t) + 26 * math.sin(17 * t)
        pts.append(on_(a, y, R))
    q = W.resample(pts, 40)
    n = len(q) - 1
    w.part = "pipe"
    for i in range(n):
        c, f = (q[i] + q[i + 1]) / 2, W.unit(q[i + 1] - q[i])
        R = 74 - 36 * i / n + 9 * math.sin(1.9 * i)
        w.ring(c, f, R, 37, 13, max(8, int(R / 5)), W.BLUE if i % 3 else JADE)
        if i % 2 == 0:
            a, b = W.tangent_pair(f)
            for k in range(5):
                g = math.tau * k / 5 + 0.7 * i
                o = a * math.cos(g) + b * math.sin(g)
                w.rod([c + o * (R + 12), c + o * (R + 46) + f * 30], 17, 8, 40, JADE if k % 2 else W.BLUE, normal=np.cross(o, f), taper=lambda t: 1.2 - 0.9 * t)
    w.part = "brine"
    w.rod(q, 22, 22, 52, RUBY, normal=lambda c: W.unit(c))
    foot = q[-1]
    w.part = "creep"                                                 # and then it goes along
    r = np.random.default_rng(2)
    for k in range(17):
        g = math.tau * k / 17
        p, h = np.array([foot[0], foot[2]]), g
        for i in range(r.integers(6, 15)):
            h += r.normal(0, 0.28)
            z = p + np.array([math.cos(h), math.sin(h)]) * 52
            A, B = np.array([p[0], bed(*p) + 14, p[1]]), np.array([z[0], bed(*z) + 14, z[1]])
            if np.linalg.norm(B) > 1070 or np.linalg.norm(B) < 520:
                break
            w.plate((A + B) / 2, UP, B - A, (30 - 1.2 * i, 13, 48), W.BLUE if i % 2 else JADE)
            if i % 2:
                for e in (-1, 1):
                    v = np.array([math.cos(h + 0.9 * e), 0, math.sin(h + 0.9 * e)])
                    w.plate(B + v * 34, UP, v, (15, 11, 40), W.BLUE)
            p = z
    return foot


def star(w, c, go, k, t, t2, up=UP):
    """Running."""
    p, f, u, s = loose(c, up, go)
    w.part = "runner"
    for i in range(5):
        g = math.tau * i / 5 + 0.3
        o = f * math.cos(g) + s * math.sin(g)
        lift = 26 if i % 2 else 5
        for q in range(4):
            c_ = c + o * (17 + 25 * q) * k + u * (12 + lift * (q / 3) ** 2 * 1.6) * k
            w.plate(c_, u, o, ((37 - 7 * q) * k, 13 * k, 23 * k), t2 if q == 1 else t)
    for e in (-1, 1):
        w.plate(p(12 * k, 27 * k, 10 * k * e), f, u, (12 * k, 8 * k, 17 * k), W.BLUE)


def urchin(w, c, k, t):
    w.part = "urchin"
    for i in range(34):
        y = 1 - 1.75 * (i + 0.5) / 34
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        w.rod([c + d * 20 * k, c + d * 70 * k], 9 * k, 9 * k, 50 * k, t, normal=W.tangent_pair(d)[0], taper=lambda q: 1.2 - 0.5 * q)


def crowd(w, foot):
    r = np.random.default_rng(7)
    done = []
    for i in range(900):
        a, R = r.uniform(0, math.tau), 930 * math.sqrt(r.uniform(0.05, 1))
        c = on_(a, 0, R)
        c[1] = bed(c[0], c[2]) + 12
        gap = np.linalg.norm(c - foot)
        if gap < 270 or np.linalg.norm(c) < 610 or np.linalg.norm(c) > 1030 or any(np.linalg.norm(c - q) < 205 for q in done):
            continue
        done.append(c)
        if len(done) % 6 == 0:
            urchin(w, c + UP * 34, r.uniform(1.2, 1.6), (RUBY, JADE)[len(done) % 12 == 0])
        else:
            t = (GOLD, RUBY, GOLD, JADE)[len(done) % 4]
            star(w, c, (c - foot) * np.array([1, 0, 1]), r.uniform(1.45, 1.8), t, RUBY if t == GOLD else GOLD)
    for i in range(5):                                               # a few of them caught
        a = 1.1 * i + 0.4
        c = foot + on_(a, 0, 165)
        c[1] = bed(c[0], c[2]) + 34
        if np.linalg.norm(c) < 1050:
            star(w, c, on_(a, 0, 1), 1.0, W.BLUE, JADE)


def lid(w):
    """The sea has got a lid on it."""
    w.part = "lid"
    for x in range(-13, 14):
        for z in range(-13, 14):
            c = np.array([x * 80.0, 742 + 12 * math.sin(1.3 * x + 0.7 * z), z * 80.0])
            if np.linalg.norm(c) > 1085 or math.hypot(c[0] - 250, c[2] - 330) < 120:
                continue
            w.plate(c, W.unit(UP + 0.05 * np.array([math.sin(x), 0, math.cos(z)])), X, (74, 24, 74), JADE if (x * 3 + z * 5) % 11 == 0 else W.BLUE)
    w.part = "pipelet"
    r = np.random.default_rng(21)
    for k in range(54):
        a, R = 2.39996 * k, 760 * math.sqrt((k + 0.5) / 54)
        top = on_(a, 726, R)
        L = r.uniform(60, 180) * (1 if R > 300 else 0.7)
        pts = [top, top - UP * L * 0.5 + X * r.normal(0, 14), top - UP * L + Z * r.normal(0, 20)]
        w.rod(pts, 27, 27, 38, (W.BLUE, JADE, W.BLUE, RUBY)[k % 4], normal=X, taper=lambda t: 1.1 - 0.75 * t)


def seal(w):
    """Looking down through its hole."""
    c = np.array([250.0, 742.0, 330.0])
    w.part = "rim"
    for k in range(16):
        a = math.tau * k / 16
        w.plate(c + on_(a, 0, 116), on_(a, 0.3, 1), np.cross(UP, on_(a, 0, 1)), (40, 24, 41), GOLD)
    w.part = "seal"
    limb(w, [c + UP * 130, c + UP * 50, c - UP * 20], 72, RUBY, 34, taper=lambda t: 1.1 - 0.25 * t)
    ball(w, c - UP * 66, 60, UP, RUBY, 30, 12)
    f = W.unit(np.array([0.1, -0.55, 0.8]))
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    h = c - UP * 66
    ball(w, h + f * 58 - u * 12, 27, f, W.BLUE, 20, 9)
    w.plate(h + f * 92 - u * 2, f, s, (15, 12, 24), GOLD)
    for e in (-1, 1):
        w.ring(h + W.unit(f + s * 0.62 * e + u * 0.42) * 68, W.unit(f + s * 0.62 * e + u * 0.42), 13, 12, 13, 7, GOLD)


def build(w):
    old(w)
    foot = finger(w)
    seal(w)
    crowd(w, foot)
    lid(w)
    w.part = "bed"
    for i in range(700):
        a, R = 2.39996 * i, 960 * math.sqrt((i + 0.5) / 700)
        c = on_(a, 0, R)
        c[1] = bed(c[0], c[2]) - 12
        if 505 < np.linalg.norm(c) < 1120:
            w.plate(c, UP, on_(a * 0.37, 0, 1), (58, 14, 58), W.BLUE)
    w.part = "water"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138, hole=lambda d: abs(d @ Z) > 0.90)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "arm", "wart", "stareye", "pipe", "brine", "creep", "runner", "urchin", "lid", "pipelet", "rim", "seal")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Shoal", "cytoplasm": ("Snowflake", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Starfish", "element": "Mass", "count": 3},
    {"species": "Seal", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Brittlestar", "element": "Space", "count": 4},
]
HIVES = []
