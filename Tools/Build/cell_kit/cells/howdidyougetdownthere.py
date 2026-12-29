"""A very deep pothole, with one sheep in it, and everybody who has come to help."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "howdidyougetdownthere"
SEED = 4363
NAME = "How Did You Get Down There"
DESCRIPTION = "She was on the grass at the top, with all of the others, and there was a nice bit of green just over the edge. That was on Tuesday. There is a ledge half way down, about as big as a tablecloth, and there she is. So the farmer rang the cavers up, and the cavers rang some more cavers. There are nine of them on the rope. There is a man hanging next to her in a harness, who is trying to put her in a bag. The dog has come to have a look, and the dog is embarrassed. All the other sheep have come as well, and they are standing round the edge in a ring, looking down, and chewing. The core is her. She has got no idea what all the fuss is about. She has had a lovely few days, and she has eaten the whole of the ledge. When they get her up she is going to walk straight back and look over again."
ORIGIN = {
    "maker": "some nice grass in a stupid place",
    "today": "if the grass is greener over there then check what it is standing on",
    "needs": "a round shaft of dark rock with ferny ledges winding down it, nine people in helmets on a ledge at the top pulling on one long rope, a man hanging on a line in a harness with a large bag, a ring of sheep all round the edge of the hole at the top looking down, a dog, wet moss, a few ferns with bites out of them, and one enormous sheep's face in the middle with wool in tight curls, chewing",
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


def her(w):
    """She has got no idea what all the fuss is about."""
    s = np.cross(UP, FACE)
    face = lambda x, y: math.hypot(x * 1.38, (y + 0.10) * 0.92) < 0.50
    w.part = "curl"
    m = 250
    for i in range(m):
        y0 = 1 - 2 * (i + 0.5) / m
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y0 * y0) * math.cos(g), y0, math.sqrt(1 - y0 * y0) * math.sin(g)])
        if d @ FACE > 0.2 and face(d @ s, d @ UP):
            continue
        a, b = W.tangent_pair(d)
        w.ring(d * 512, d, 41, 34, 19, 9, GOLD if i % 7 else W.BLUE)
        w.plate(d * 506, d, a * math.cos(i) + b * math.sin(i), (30, 22, 30), W.BLUE if i % 3 else GOLD)
    w.part = "sheepface"
    for i in range(17):
        for k in range(17):
            x, y = (k - 8) * 0.098, (i - 8) * 0.098 - 0.10
            if not face(x * 0.95, y * 0.95) or min(math.hypot(x - 0.21 * e, y - 0.08) for e in (-1, 1)) < 0.115:
                continue
            if y < -0.33 and abs(x) < 0.21:
                continue
            p, n = spot(FACE, x, y, 498 + 26 * max(0, 0.5 - abs(x)))
            w.plate(p, n, s, (45, 15, 46), RUBY)
    w.part = "eye"
    for e in (-1, 1):
        p, n = spot(FACE, 0.215 * e, 0.075, 512)
        w.ring(p, n, 46, 24, 22, 11, JADE)
        w.plate(p + n * 4, n, s, (17, 22, 54), GOLD)                  # they go sideways
    w.part = "muzzle"
    for q, (x, y, a) in enumerate(((0.075, -0.40, 0.5), (-0.075, -0.40, -0.5))):
        p, n = spot(FACE, x, y, 530)
        w.plate(p, n, s * math.cos(a) + UP * math.sin(a), (15, 18, 46), GOLD)
    arc(w, FACE, UP, [(0, -0.44), (0, -0.52)], 15, 18, GOLD, lift=528)
    arc(w, FACE, UP, [(-0.17, -0.52), (-0.07, -0.565), (0.02, -0.545), (0.10, -0.585), (0.19, -0.54)], 20, 18, GOLD, lift=526)
    w.part = "stalk"                                                 # chewing
    for q in range(3):
        a, n = spot(FACE, 0.10 + 0.03 * q, -0.57, 540)
        w.rod([a, a + s * (70 + 20 * q) - UP * 20 + n * 30, a + s * (130 + 30 * q) + UP * (10 + 22 * q) + n * 44], 13, 8, 46, JADE, normal=n, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "ear"
    for e in (-1, 1):
        a, n = spot(FACE, 0.62 * e, 0.24, 512)
        w.rod([a, a + s * 70 * e + n * 46 - UP * 4, a + s * 150 * e + n * 60 - UP * 34, a + s * 210 * e + n * 40 - UP * 84], 76, 17, 44, RUBY, normal=n, taper=lambda t: 0.75 + 0.55 * math.sin(math.pi * min(0.95, t + 0.1)) - 0.4 * t)


def other(w, c, f, k, t):
    """Looking down, and chewing."""
    p, f, u, s = loose(c, UP, f)
    w.part = "flock"
    ball(w, p(-18 * k, 52 * k), 40 * k, u, GOLD, 28 * k, 11)
    w.part = "flockface"
    w.rod([p(20 * k, 74 * k), p(42 * k, 62 * k), p(58 * k, 40 * k)], 27 * k, 25 * k, 26 * k, t, normal=u, taper=lambda x: 1.1 - 0.35 * x)
    for e in (-1, 1):
        w.plate(p(20 * k, 78 * k, 27 * k * e), u, s, (13 * k, 8, 27 * k), t)
        for x in (4, -38):
            w.rod([p(x * k, 20 * k, 17 * k * e), p(x * k, -6 * k, 17 * k * e)], 11 * k, 11 * k, 26 * k, t, normal=f)


RIM = 800.0


def edge(w):
    R = math.sqrt(1092 ** 2 - RIM ** 2)
    w.part = "turf"
    for q in range(3):
        m = 34 - 3 * q
        for k in range(m):
            a = math.tau * k / m
            rr = R - 30 - 66 * q
            w.plate(on_(a, RIM - 24, rr), UP, np.cross(UP, on_(a, 0, 1)), (58, 26, math.tau * rr / m * 0.92), JADE if (k + q) % 4 else RUBY)
    r = np.random.default_rng(4)
    for k in range(70):
        a = math.tau * k / 70
        c = on_(a, RIM - 30, R - 195)
        o = -on_(a, 0, 1)
        L = r.uniform(40, 95)
        w.rod([c, c + o * 26 + UP * 6, c + o * 44 - UP * L * 0.6, c + o * 46 - UP * L], 12, 6, 40, JADE, normal=o, taper=lambda t: 1.2 - 0.8 * t)
    for k in range(13):
        a = math.tau * k / 13 + 0.22
        other(w, on_(a, RIM - 4, R - 150), -on_(a, 0, 1), 1.05, RUBY)


def hauling(w):
    """There are nine of them on the rope."""
    y = 430
    R = 850
    w.part = "ledge"
    for i in range(23):
        a = 0.02 + 0.047 * i
        for q in range(3):
            w.plate(on_(a, y - 14, R - 60 + 58 * q), UP, on_(a, 0, 1), (R * 0.047 * 0.92, 24, 54), W.BLUE)
    rope = []
    for i in range(9):
        a = 0.10 + 0.108 * i
        t = (RUBY, JADE, GOLD)[i % 3]
        f = np.cross(UP, on_(a, 0, 1)) * -1
        person(w, on_(a, y, R - 30), UP, W.unit(f * -1 - UP * 0.0), t, k=1.45, arms=((1.1, 0.0), (1.1, -0.1)))
        w.part = "helmet"
        w.ring(on_(a, y + 136, R - 30), UP, 21, 15, 12, 9, GOLD if t != GOLD else RUBY)
        rope.append(on_(a, y + 86, R - 78))
    w.part = "rope"
    P = np.array([330.0, 470.0, 640.0])
    down = [on_(1.12, y + 110, 740), P, P - UP * 330]
    w.rod(rope + down, 11, 11, 52, GOLD, normal=UP)
    m = P - UP * 480
    f = W.unit(np.array([-0.7, 0.1, 0.1]))
    person(w, m, UP, f, RUBY, k=1.9, arms=((1.5, 0.2), (1.2, 1.6)))
    w.part = "helmet"
    w.ring(m + UP * 180, UP, 27, 18, 13, 10, GOLD)
    w.part = "bag"                                                   # trying to put her in a bag
    c = m + f * 120 + UP * 20
    for q in range(5):
        w.ring(c + UP * 26 * q, UP, (40, 56, 62, 58, 64)[q], 23, 10, 13, JADE if q != 4 else GOLD)


def dog(w):
    """The dog is embarrassed."""
    c = on_(2.42, -250, 800)
    p, f, u, s = loose(c, UP, W.unit(-c * np.array([1, 0, 1]) + Z * 300))
    k = 1.8
    w.part = "ledge"
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.plate(p(56 * i, -14, 56 * j), u, f, (52, 22, 52), W.BLUE)
    w.part = "dog"
    limb(w, [p(-46 * k, 34 * k), p(-10 * k, 48 * k), p(28 * k, 58 * k)], 23 * k, RUBY, 26, taper=lambda t: 1.0 + 0.15 * t)
    ball(w, p(48 * k, 86 * k), 19 * k, u, W.BLUE, 25, 11)
    w.rod([p(62 * k, 82 * k), p(92 * k, 76 * k)], 19 * k, 17 * k, 28, W.BLUE, normal=u)
    w.plate(p(97 * k, 80 * k), f, s, (12 * k, 10, 13 * k), GOLD)
    for e in (-1, 1):
        w.rod([p(44 * k, 98 * k, 15 * k * e), p(40 * k, 112 * k, 24 * k * e), p(48 * k, 104 * k, 34 * k * e)], 17 * k, 9, 28, RUBY, normal=f)
        for x in (24, -40):
            limb(w, [p(x * k, 36 * k, 13 * k * e), p(x * k, 0, 13 * k * e)], 8 * k, RUBY if x < 0 else W.BLUE, 24)
    w.rod([p(-54 * k, 40 * k), p(-82 * k, 24 * k), p(-88 * k, 2 * k)], 15 * k, 13 * k, 30, RUBY, normal=u, taper=lambda t: 0.8 + 0.4 * t)


def shaft(w):
    r = np.random.default_rng(12)
    w.part = "shelf"
    for q in range(8):
        a0, y0 = 1.9 + 0.93 * q, 330 - 125 * q
        for i in range(12):
            a = a0 + 0.055 * i
            if math.sin(a) > 0.86 and abs(y0) < 300:
                continue
            y = y0 - 7 * i
            R = math.sqrt(1092 ** 2 - y * y) - 44
            w.plate(on_(a, y, R), UP, on_(a, 0, 1), (R * 0.055 * 0.93, 30, 96), RUBY)
            if i % 2 == 0:
                w.part = "fern"
                c, o = on_(a, y + 14, R - 24), -on_(a, 0, 1)
                for j in range(5):
                    g = (j - 2) * 0.5
                    v = o * math.cos(g) + np.cross(UP, o) * math.sin(g)
                    L = r.uniform(60, 125)
                    w.rod([c, c + v * L * 0.5 + UP * L * 0.6, c + v * L + UP * L * 0.25], 19, 7, L * 0.45, (JADE, JADE, GOLD)[(j + i) % 3], normal=np.cross(v, UP), taper=lambda t: 1.2 - 0.85 * t)
                w.part = "shelf"
    w.part = "moss"
    for i in range(230):
        d = at(-1.1 + 1.7 * ((i * 0.618) % 1), 2.39996 * i)
        if math.sin(3 * d[0] + 2 * d[1]) + math.sin(4 * d[2] - 3 * d[1]) > 0.7 and d @ Z < 0.85:
            w.plate(d * 1108, d, W.unit(np.cross(UP, d) + UP * r.normal(0, 0.3)), (30, 12, 46), JADE if i % 3 else RUBY)


def build(w):
    her(w)
    hauling(w)
    dog(w)
    edge(w)
    shaft(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=102, wide=138, hole=lambda d: d[1] > 0.88)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "curl", "sheepface", "eye", "muzzle", "stalk", "ear", "flockface", "turf", "helmet", "rope", "bag", "dog", "fern", "moss")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Rungs", "cytoplasm": ("Sheepcount", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Ram", "element": "Mass", "count": 4},
    {"species": "Kestrel", "element": "Time", "count": 4},
    {"species": "Midge", "element": "Charge", "count": 2},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
