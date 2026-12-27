"""A very old sewer with something stuck in it, and the two people whose job it is."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "aslongastwobuses"
SEED = 4367
NAME = "As Long as Two Buses"
DESCRIPTION = "It started with some bacon. Somebody poured the fat down the sink, because it was hot and runny and it went away. So did everybody else in the street. It did not go away. It went cold. Then some other things came along that people had put down the lavatory, which they should not have, and those stuck to it, and it liked that, and it grew. It is as long as two buses now, and as hard as a kerb, and it weighs the same as eleven elephants. Trevor and Bev have got a shovel each. They have been at it for nine weeks. They sing. The rats think that it is the finest thing that has ever happened. The core is the middle of it. A museum has rung up, and asked if they could have a piece. They are quite serious. They are going to put it in a glass case, and people will come from all over the world, and hold their noses."
ORIGIN = {
    "maker": "some bacon and a great many people who thought it went away",
    "today": "if you pour it down the sink then it has only gone round the corner",
    "needs": "a long round brick sewer in striped hoops running straight through the cell, side pipes with water tumbling out of them, one enormous pale lump stuck across the middle with cotton buds and a comb and a plastic dinosaur and somebody's teeth sticking out of it, two people in waders with shovels, a glass case with a very small piece in it on a cushion, rats in a row with their napkins on, and an open manhole with the light coming in",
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


def lump(w):
    """A museum has rung up."""
    r = np.random.default_rng(9)
    bumps = [(at(r.uniform(-1.2, 1.2), 2.39996 * i), r.uniform(0.20, 0.42), r.uniform(16, 52)) for i in range(34)]
    w.part = "fat"
    for i in range(1000):
        y0 = 1 - 2 * (i + 0.5) / 1000
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y0 * y0) * math.cos(g), y0, math.sqrt(1 - y0 * y0) * math.sin(g)])
        h, who, tilt = 0, 0, np.zeros(3)
        for j, (b, wide, tall) in enumerate(bumps):
            q = math.acos(max(-1, min(1, float(b @ d)))) / wide
            if q < 1 and tall * (1 - q * q) > h:
                h, who, tilt = tall * (1 - q * q), j + 1, (d - b * (b @ d)) * (tall / 60)
        t = (GOLD, GOLD, W.BLUE, GOLD, RUBY)[who % 5] if h > 6 else W.BLUE if i % 3 else GOLD
        w.plate(d * (496 + h), W.unit(d + tilt), W.tangent_pair(d)[0], (41, 15, 43), t)


def stuck(w):
    """Things that they should not have."""
    r = np.random.default_rng(15)
    w.part = "bud"
    for i in range(24):
        d = at(r.uniform(-0.9, 1.0), 2.39996 * i + 0.8)
        o = W.unit(d + r.normal(0, 0.45, 3))
        c = d * 540
        w.rod([c, c + o * 120], 10, 10, 46, JADE, normal=W.tangent_pair(o)[0])
        ball(w, c + o * 132, 17, o, W.BLUE, 17, 8, tall=1.3)
    s = np.cross(UP, FACE)
    p, n = spot(FACE, 0.36, 0.36, 545)                               # a comb
    a = W.unit(s * 0.8 + UP * 0.5)
    b = np.cross(n, a)
    w.part = "comb"
    w.rod([p - a * 105, p + a * 105], 22, 13, 40, RUBY, normal=n)
    for k in range(11):
        w.plate(p + a * (k - 5) * 20 + b * 42, n, b, (10, 11, 54), RUBY)
    p, n = spot(FACE, -0.05, -0.22, 560)                             # somebody's teeth
    for jaw in (-1, 1):
        w.part = "gum"
        c = p + UP * 40 * jaw + n * 10
        w.rod([c + s * 86 * math.sin(q) + n * 62 * math.cos(q) - n * 20 + UP * 18 * jaw for q in np.linspace(-1.5, 1.5, 9)], 30, 22, 28, RUBY, normal=UP)
        w.part = "teeth"
        for q in np.linspace(-1.35, 1.35, 9):
            o = W.unit(s * math.sin(q) * 1.2 + n * math.cos(q))
            w.plate(c + s * 86 * math.sin(q) + n * 62 * math.cos(q) - n * 20 - UP * 14 * jaw, o, UP, (22, 14, 33), W.BLUE)
    c, n = spot(FACE, -0.52, 0.42, 535)                              # a plastic dinosaur
    p, f, u, z = loose(c, n * 0.5 + UP * 0.9, -s + n * 0.4)
    w.part = "dino"
    limb(w, [p(-130, 20), p(-70, 40), p(0, 62), p(50, 76), p(92, 124), p(104, 170), p(136, 176)], 26, JADE, 24, taper=lambda t: 0.35 + 1.15 * math.sin(math.pi * min(0.86, 0.75 * t + 0.13)))
    for e in (-1, 1):
        for x in (-24, 40):
            limb(w, [p(x, 50, 18 * e), p(x, 6, 20 * e)], 13, JADE, 22)


HOOPS = [z for z in range(-900, 960, 86)]


def sewer(w):
    """In striped hoops."""
    side = [(0.55, 420), (2.55, 250), (0.35, -430), (2.80, -390), (-0.45, 0), (3.5, -60), (1.25, -650), (1.9, 640)]
    for i, z in enumerate(HOOPS):
        R = min(900, math.sqrt(1096 ** 2 - z * z))
        m = 56
        for k in range(m):
            g = math.tau * (k + 0.5 * (i % 2)) / m
            c = np.array([R * math.cos(g), R * math.sin(g), z])
            if any(math.hypot(R * ((g - g0 + math.pi) % math.tau - math.pi), z - z0) < 150 for g0, z0 in side) or math.hypot(c[0], (z - 120)) < 170 and c[1] > 0:
                continue
            o = np.array([math.cos(g), math.sin(g), 0])
            w.part = "brick"
            w.plate(c, o, np.cross(Z, o), (72, 24, math.tau * R / m * 0.90), (RUBY if (k + i) % 7 else JADE) if i % 3 == 0 else W.BLUE)
    for j, (g0, z0) in enumerate(side):
        R = min(900, math.sqrt(1096 ** 2 - z0 * z0))
        o = np.array([math.cos(g0), math.sin(g0), 0])
        c = o * R + Z * z0
        w.part = "pipe"
        for q in range(3):
            w.ring(c - o * (22 * q - 26), o, 112 + 9 * (q == 1), 20, 26, 20, GOLD if q == 1 else JADE)
        w.part = "pour"
        a = np.cross(UP, o)
        a = W.unit(a if np.linalg.norm(a) > 0.2 else X)
        for q in range(5):
            p0 = c + a * (q - 2) * 34 + o * 30
            out = -o * (150 + 14 * (q % 2))
            pts = [p0, p0 + out * 0.5 - UP * 20, p0 + out * 0.9 - UP * 110, p0 + out * 1.05 - UP * 230]
            pts = [x for x in pts if 520 < np.linalg.norm(x) < 1090]
            if len(pts) > 1:
                w.rod(pts, 25, 9, 52, W.BLUE if q % 2 else JADE, normal=a, taper=lambda t: 1.05 - 0.2 * t)
    w.part = "stream"
    for i in range(300):
        z = -870 + 88 * (i // 15)
        x = -420 + 60 * (i % 15)
        R = min(870, math.sqrt(1080 ** 2 - z * z) - 30)
        y = -min(R - 60, 700)
        if math.hypot(x, y) < R and np.linalg.norm([x, y, z]) > 520:
            w.plate(np.array([x, y + 7 * math.sin(0.03 * z + x), z]), UP, Z, (26, 8, 76), JADE if i % 3 else RUBY)


def trevor(w):
    """They sing."""
    for q, (c, t, f) in enumerate(((np.array([400.0, -600.0, 560.0]), RUBY, np.array([-0.8, 0, -0.4])), (np.array([-420.0, -600.0, 540.0]), JADE, np.array([0.8, 0, -0.4])))):
        f = W.unit(f)
        w.part = "board"
        s = np.cross(UP, f)
        for i in range(-2, 3):
            w.plate(c + s * 56 * i - UP * 14, UP, f, (52, 18, 190), W.BLUE)
        person(w, c, UP, f, t, legs=GOLD, k=2.5, arms=((1.3, 0.5), (0.9, -0.3)))
        w.part = "helmet"
        w.ring(c + UP * 236, UP, 34, 22, 15, 11, GOLD)
        w.part = "shovel"
        a, b = c + f * 60 + UP * 90 - s * 20, c + f * 190 + UP * 250
        w.rod([a, b], 13, 13, 60, W.BLUE, normal=s)
        o = W.unit(b - a)
        w.plate(b + o * 40, np.cross(o, s), o, (62, 12, 78), GOLD)
        w.plate(a - o * 10, o, s, (14, 14, 52), GOLD)


def museum(w):
    """On a cushion."""
    c = np.array([-560.0, 120.0, 520.0])
    w.part = "case"
    k = 105
    for x in (-1, 1):
        for y in (-1, 1):
            w.rod([c + np.array([x * k, y * k, -k]), c + np.array([x * k, y * k, k])], 13, 13, 66, GOLD, normal=UP)
            w.rod([c + np.array([x * k, -k + 10, y * k]), c + np.array([x * k, k - 10, y * k])], 13, 13, 62, GOLD, normal=X)
            w.rod([c + np.array([-k + 10, x * k, y * k]), c + np.array([k - 10, x * k, y * k])], 13, 13, 62, GOLD, normal=UP)
    w.part = "cushion"
    for i in range(-1, 2):
        for j in range(-1, 2):
            w.plate(c + np.array([48 * i, -62 - 9 * (abs(i) + abs(j)), 48 * j]), UP, X, (44, 34, 44), RUBY)
    w.part = "fat"
    ball(w, c - UP * 14, 33, UP, W.BLUE, 24, 10)
    for h in range(4):
        w.ring(c - UP * (140 + 34 * h), UP, 64 - 10 * (h in (1, 2)), 30, 20, 12, JADE)


def rats(w):
    """The finest thing that has ever happened."""
    for i in range(12):
        z = -640 + 92 * i
        for e in (-1, 1):
            if (i + e) % 2:
                continue
            R = min(860, math.sqrt(1080 ** 2 - z * z) - 40)
            g = math.pi / 2 + e * 1.92
            c = np.array([math.cos(g) * R, math.sin(g) * R + 26, z])
            f = W.unit(-c)
            f = W.unit(f - UP * (f @ UP))
            p, f, u, s = loose(c, UP, f)
            k = 1.35
            t = (RUBY, GOLD, JADE)[i % 3]
            w.part = "rat"
            limb(w, [p(-34 * k, 14 * k), p(-12 * k, 26 * k), p(12 * k, 46 * k)], 23 * k, t, 22, taper=lambda x: 1.1 - 0.3 * x)
            w.rod([p(18 * k, 62 * k), p(38 * k, 60 * k), p(56 * k, 54 * k)], 23 * k, 21 * k, 20, t, normal=u, taper=lambda x: 1.1 - 0.65 * x)
            for q in (-1, 1):
                w.ring(p(18 * k, 78 * k, 14 * k * q), f, 11 * k, 7, 7, 7, GOLD if t != GOLD else RUBY)
            w.rod([p(-52 * k, 6 * k), p(-84 * k, 2 * k, 14), p(-112 * k, 10 * k, -10)], 8, 8, 34, GOLD if t != GOLD else RUBY, normal=u)
            w.part = "napkin"
            w.plate(p(30 * k, 36 * k), f, u, (30 * k, 6, 30 * k), W.BLUE)


def manhole(w):
    c = np.array([0.0, 905.0, 120.0])
    w.part = "manhole"
    for q in range(3):
        w.ring(c + UP * (34 * q - 16), UP, 150 - 8 * q, 28, 24, 26, GOLD if q % 2 == 0 else RUBY)
    for i in range(10):
        g = math.tau * i / 10
        for q in range(4):
            y = 850 - 82 * q
            p = np.array([(120 + 22 * q) * math.cos(g), y, 120 + (120 + 22 * q) * math.sin(g)])
            if np.linalg.norm(p) > 545:
                w.plate(p, np.array([math.cos(g), 0, math.sin(g)]), W.unit(np.array([0.27 * math.cos(g), -1, 0.27 * math.sin(g)])), (13, 6, 56), GOLD)


def build(w):
    lump(w)
    stuck(w)
    trevor(w)
    museum(w)
    rats(w)
    manhole(w)
    sewer(w)
    w.part = "dark"
    courses(w, lambda d, i, k: W.BLUE, base=1160, tall=150, wide=200)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fat", "bud", "comb", "gum", "teeth", "dino", "brick", "pipe", "pour", "stream", "helmet", "shovel", "case", "cushion", "rat", "napkin", "manhole")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Fishbones", "cytoplasm": ("Tomb", "streams"), "sky": "Culvert"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Cockroach", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Eel", "element": "Space", "count": 3},
]
HIVES = []
