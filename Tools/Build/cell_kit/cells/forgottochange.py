"""Under the snow, where it is warm and blue, and somebody long is coming down the hall."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, line

KEY = "forgottochange"
SEED = 4211
NAME = "She Forgot to Change for Winter"
DESCRIPTION = "Nobody up there knows about this. When the snow is deep enough it stops touching the ground, and there is a gap, all under the whole field, with a floor of old grass and a ceiling of ice like broken glass. It is never very cold. The voles have got streets. They have got a larder, and a nest made of hay, and a place that is only for going to the toilet, and they have the same argument about it every year. The light is blue. Then somebody long comes in. A stoat goes white for the winter, so that nobody can see her until it is much too late. This one has been busy. She is still red all over. The core is a vole, with both cheeks full, who has decided to be a turnip. It can see her perfectly well. So can everybody. She is going very slowly, on the tips of her toes, and nobody has the heart to say."
ORIGIN = {
    "maker": "a field, some snow and somebody long",
    "today": "if it snows enough then there will be a downstairs",
    "needs": "a low blue hall under deep snow with a ceiling of big ice crystals and light coming through in patches, bent dry grass stalks holding it up in arches, round tunnels off it with voles looking out, a nest of hay, a larder full of seeds and roots, tiny footprints, one very long red stoat with a black tip to her tail winding right round the room on tiptoe, and in the middle a round golden vole holding its breath",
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


G = -470.0


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def vole(w):
    """It has decided to be a turnip."""
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.24 * e, 0.20, [(17, W.BLUE, 34), (50, RUBY, 30), (80, JADE, 25)])
        w.part = "cheek"
        for R, m in ((0.05, 5), (0.13, 11), (0.21, 16)):             # both cheeks full
            for k in range(m):
                g = math.tau * k / m
                p, n = spot(FACE, 0.36 * e + R * math.cos(g), -0.20 + R * math.sin(g), 520 - 90 * R)
                w.plate(p, n, -s * math.sin(g) + UP * math.cos(g), (38, 22, 500 * R * math.tau / m * 0.9), GOLD)
        w.part = "ear"
        c = W.unit(UP * 0.92 + s * e * 0.62 + FACE * 0.25) * 520
        for q, big in enumerate((74, 46)):
            w.ring(c + UP * 34, FACE, big, 24, 26, 14 - 4 * q, (GOLD, RUBY)[q])
        w.part = "whisker"
        for k in range(4):
            p, n = spot(FACE, 0.11 * e, -0.04 - 0.05 * k, 516)
            w.rod([p, p + s * e * 150 + n * 34 + UP * (36 - 26 * k)], 8, 8, 50, W.BLUE, normal=n)
    w.part = "nose"
    for q, big in enumerate((40, 27, 12)):
        p, n = spot(FACE, 0, 0.02, 512 + 13 * q)
        w.ring(p, n, big, 18, 20, 11 - 2 * q, RUBY)
    w.part = "tooth"
    for e in (-1, 1):
        p, n = spot(FACE, 0.045 * e, -0.19, 510)
        w.plate(p, n, UP, (38, 20, 74), W.BLUE)
    w.part = "coat"
    m = 230
    for i in range(m):
        y = 1 - 2 * (i + 0.5) / m
        a = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)])
        if d @ FACE > 0.60:
            continue
        lean = W.unit(-FACE + d * (d @ FACE) - UP * 0.2)
        w.rod([d * 482, d * 500 + lean * 46, d * 500 + lean * 92], 42, 9, 48, GOLD, normal=d, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "leaf"                                                  # it is a turnip
    for k in range(5):
        g = math.tau * k / 5 + 0.3
        o = on_(g, 0, 1)
        w.rod([UP * 500 + o * 20, UP * 590 + o * 40, UP * 660 + o * 96, UP * 690 + o * 160], 62, 9, 50, JADE, normal=UP, taper=lambda t: 0.45 + 0.9 * math.sin(math.pi * min(0.95, t + 0.1)))


def stoat(w):
    """On the tips of her toes."""
    def p(t):                                                        # t 0 at the tail, 1 at the nose
        a = 6.02 - 5.15 * t + (0.0 if t < 1 else 0)
        return on_(a, G + 128 + 34 * abs(math.sin(9 * t)) + (170 * max(0, t - 0.86) / 0.14), 850)
    T = np.linspace(0.20, 0.93, 66)
    for i, t in enumerate(T):
        c, f = p(t), W.unit(p(t + 0.004) - p(t))
        w.part = "stoat"
        big = 47 + 13 * math.sin(math.pi * (t - 0.20) / 0.73)
        w.ring(c, f, big, 45, 17, 13, RUBY)
        u = W.unit(UP - f * (UP @ f))
        if i % 2 == 0:
            w.part = "bib"
            w.plate(c - u * (big + 10), u, f, (36, 9, 84), W.BLUE)
    w.part = "tail"
    w.rod([p(t) + UP * (120 * (0.20 - t) / 0.2) for t in np.linspace(0.20, 0.03, 12)], 48, 48, 52, RUBY, normal=UP, taper=lambda t: 0.8 + 0.3 * t)
    w.part = "tailtip"
    limb(w, [p(0.03) + UP * 102, p(0.0) + UP * 118, p(-0.02) + UP * 128], 31, JADE, 28)
    c, f = p(0.955), W.unit(p(0.96) - p(0.94) + Z * 0.1)
    u = W.unit(UP - f * (UP @ f))
    s = np.cross(u, f)
    w.part = "stoat"
    ball(w, c + f * 20, 64, u, RUBY, 30, 14, tall=0.9)
    limb(w, [c + f * 70 - u * 8, c + f * 128 - u * 18], 33, RUBY, 26)
    w.part = "bib"
    ball(w, c + f * 144 - u * 16, 17, u, JADE, 15, 8)
    for e in (-1, 1):
        w.ring(c + s * 50 * e + u * 58, W.unit(f + s * 0.5 * e), 19, 14, 14, 8, RUBY)
        w.plate(c + f * 66 + s * 42 * e + u * 26, W.unit(s * e + f), u, (18, 9, 18), GOLD)
        for k in range(3):
            w.rod([c + f * 116 + s * 26 * e - u * 18, c + f * 122 + s * 104 * e - u * (40 - 22 * k)], 6, 6, 40, W.BLUE, normal=u)
    w.part = "paw"
    for t, lift in ((0.86, 26), (0.83, 0), (0.33, 0), (0.29, 30)):
        c, f = p(t), W.unit(p(t + 0.004) - p(t))
        o = W.unit(on_(1, 0, 0) * 0 + np.array([c[0], 0, c[2]]))
        e = 1 if lift else -1
        foot = np.array([c[0], G + 14 + lift, c[2]]) + o * 42 * e + f * 44
        w.rod([c + o * 40 * e - UP * 30, (c + foot) / 2 + o * 16 * e - f * 20, foot], 31, 31, 40, RUBY, normal=f)
        w.rod([foot, foot + f * 36], 30, 16, 34, W.BLUE, normal=UP)


def downstairs(w):
    r = np.random.default_rng(12)
    w.part = "grass"                                                 # bent dry grass that holds it up
    for k in range(30):
        a = math.tau * k / 30 + r.uniform(-0.05, 0.05)
        o = on_(a, 0, 1)
        if W.unit(on_(a, 60, 1000)) @ Z > 0.80:
            continue
        s = np.cross(UP, o) * (1 if k % 2 else -1)
        pts = [on_(a, G, 1010), on_(a, -150, 1015) + s * 20, on_(a, 190, 960) + s * 80, on_(a, 420, 830) + s * 190, on_(a, 520, 660) + s * 330]
        w.rod(pts, 23, 10, 64, GOLD if k % 3 else JADE, normal=o, taper=lambda t: 1.3 - 0.8 * t)
        if k % 3 == 0:
            e = pts[-1]
            for q in range(7):
                w.plate(e + UP * (8 - 25 * q) + s * 10 * (1 if q % 2 else -1), o, W.unit(s * (0.7 if q % 2 else -0.7) - UP), (15, 10, 35), GOLD)
    w.part = "ice"                                                   # like broken glass
    m = 210
    for i in range(m):
        y = 0.40 + 0.60 * (i + 0.5) / m
        a = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(a), y, math.sqrt(1 - y * y) * math.sin(a)])
        if d @ Z > 0.74:
            continue
        lit = math.sin(3 * a + 5 * y) * math.sin(7 * y + a) > 0.35   # light through in patches
        t1, _ = W.tangent_pair(d)
        n = W.unit(d + t1 * r.uniform(-0.5, 0.5) + np.cross(d, t1) * r.uniform(-0.5, 0.5))
        c = d * r.uniform(985, 1075)
        w.ring(c, n, 44 if lit else 36, 15, 26, 6, JADE if lit else W.BLUE)
        if i % 3 == 0:
            w.rod([c - n * 14, c - n * 150], 20, 20, 50, JADE if lit else W.BLUE, normal=t1, taper=lambda t: 1.1 - 0.8 * t)
    for i, (la, lo) in enumerate(((0.02, 0.30), (-0.13, 0.86), (0.05, 2.45), (-0.12, 2.98), (0.06, 3.7), (-0.1, 4.4), (0.08, 5.1), (-0.08, 5.75))):
        d = at(la, lo)                                               # they have got streets
        c, n = d * 1050, -d
        s = W.unit(np.cross(UP, d))
        w.part = "tunnel"
        for q, big in enumerate((104, 92, 84)):
            w.ring(c - n * 38 * q + n * 30, n, big, 40, 26, 18 - q, (JADE, W.BLUE, W.BLUE)[q])
        w.part = "neighbour"
        h = c - n * 6 - UP * 20
        ball(w, h, 52, UP, GOLD, 28, 13)
        for e in (-1, 1):
            w.ring(h + UP * 44 + s * 36 * e, n, 17, 12, 13, 8, GOLD)
            w.plate(h + n * 46 + s * 21 * e + UP * 14, n, UP, (13, 10, 15), JADE)
        w.plate(h + n * 57 - UP * 4, n, UP, (13, 10, 12), RUBY)
    w.part = "seed"                                                  # a larder
    c = on_(1.12, G + 20, 610)
    for i in range(46):
        g, m = 2.39996 * i, 15 * math.sqrt(i)
        w.plate(c + on_(g, 80 * (1 - m / 104), m), W.unit(on_(g, 1.0, 0.8)), on_(g + 0.7, 0, 1), (17, 12, 33), (GOLD, JADE, RUBY)[i % 3])
    w.part = "root"
    for q in range(3):
        a = 1.30 + 0.12 * q
        c = on_(a, G + 34, 650 + 26 * (q % 2))
        w.rod([c + UP * 66, c, c - UP * 8 + on_(a, 0, 60)], 44, 44, 40, RUBY, normal=X, taper=lambda t: 1.2 - 0.9 * t)
        for e in (-1, 0, 1):
            w.rod([c + UP * 66, c + UP * 140 + X * 30 * e], 13, 8, 38, JADE, normal=Z)
    w.part = "nest"                                                  # a nest made of hay
    c = on_(1.98, G + 60, 660)
    for i in range(84):
        d = W.unit(r.normal(0, 1, 3) + np.array([0, 0.3, 0]))
        t = W.unit(np.cross(d, r.normal(0, 1, 3)))
        w.plate(c + d * 86, d, t, (11, 8, 78), GOLD if i % 4 else JADE)
    w.part = "ground"
    for ix in range(-13, 14):
        for iz in range(-13, 14):
            q = np.array([ix * 84.0 + (iz % 2) * 42, G - 22 + 9 * math.sin(ix * 1.3 + iz), iz * 84.0])
            if np.linalg.norm(q) < 1112:
                w.plate(q, W.unit(UP + X * 0.10 * math.sin(ix * 2.1 + iz)), W.unit(X + Z * 0.3 * math.sin(iz + ix)), (78, 18, 80), W.BLUE)
    w.part = "thatch"                                                # a floor of old grass
    for i in range(170):
        a, m = 2.39996 * i, 250 + 790 * math.sqrt((i + 0.5) / 170)
        c = on_(a, G - 4, m)
        t = on_(a + 1.2 + 0.7 * math.sin(3.0 * i), 0, 1)
        w.rod([c - t * 60, c + UP * 12, c + t * 60 + UP * 4], 13, 8, 62, GOLD if i % 3 else JADE, normal=UP)


def build(w):
    vole(w)
    stoat(w)
    downstairs(w)
    w.part = "snow"
    courses(w, lambda d, i, k: W.BLUE, base=1152, tall=104, wide=112)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "tooth", "cheek", "ear", "coat", "leaf", "whisker", "stoat", "bib", "tail", "tailtip", "paw", "grass", "ice", "tunnel", "neighbour", "seed", "root", "nest", "thatch")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Cilia", "cytoplasm": ("Snowflake", "even"), "sky": "River"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Rootvole", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "StarMole", "element": "Space", "count": 3},
]
HIVES = []
