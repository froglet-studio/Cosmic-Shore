"""The cave behind a waterfall, and the troll who has lived there in secret for four hundred years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "nobodyknows"
SEED = 991
NAME = "Nobody Knows I Am Here"
DESCRIPTION = "The cave behind a very famous waterfall. The core is a troll. He has lived here for four hundred years and he is quite certain that nobody knows. He is knitting. He has his feet in the pool and a kettle on, and a chair for visitors which he has never needed. The boat comes at ten, at twelve and at three. It stops just outside, for eleven minutes, and everybody in it waves. He thinks that they are waving at the water."
ORIGIN = {
    "maker": "a river, taking away the soft rock from behind the hard",
    "today": "a cell is found by flying into it; this one believes it has not been found",
    "needs": "a wall made of falling water, with one thin place in it",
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


FACE = W.unit(Z + UP * 0.10)
POOL = -600.0
GAP = 0.27                                                       # half the thin place, in radians, out in front


def fall(w):
    """A hundred thousand people a year come to look at the front of it."""
    n = 44
    for k in range(n):
        lo = math.pi / 2 + 1.42 * (2 * (k + 0.5) / n - 1)
        off = abs(lo - math.pi / 2)
        r = 900.0
        o = X * math.cos(lo) + Z * math.sin(lo)
        low = POOL + 40
        high = 545.0
        if off < GAP:                                           # it parts, over a stone, for most of the way down
            low = 270 + 120 * (off / GAP) ** 2 + 30 * math.sin(k * 2.2)
        y = high
        j = 0
        while y > low:
            long = 92 + 50 * abs(math.sin(k * 1.7 + j * 2.3))
            bulge = 26 * math.sin(k * 2.9) + 12 * math.sin(k * 0.9 + j)
            w.part = "water"
            team = JADE if (k * 7 + j * 3) % 9 else W.BLUE
            w.plate(o * (r + bulge) + UP * (y - long / 2), o, UP, (r * 2.84 / n * (0.78 + 0.16 * math.sin(k * 3.7)), 14, long * 0.95), team)
            y -= long
            j += 1
        w.part = "brink"
        for i in range(3):
            q = i / 2
            w.plate(o * (905 - 0 * q + 0) + UP * (572 + 0 * q) - o * (30 - 46 * i) + UP * 14 * i, W.unit(UP + o * (0.8 - 0.5 * i)), o, (r * 2.84 / n * 0.90, 15, 44), JADE)
    w.part = "stone"
    for k in range(9):
        lo = math.pi / 2 + GAP * 1.1 * (k - 4) / 4
        o = X * math.cos(lo) + Z * math.sin(lo)
        ball(w, o * 905 + UP * (640 + 16 * math.cos((k - 4) * 0.7)), 44 + 8 * math.cos(k * 2.1), UP, RUBY, 34, 14)
    w.part = "foam"
    for k in range(34):
        lo = math.pi / 2 + 1.44 * (2 * (k + 0.5) / 34 - 1)
        if abs(lo - math.pi / 2) < GAP * 0.86:
            continue
        o = X * math.cos(lo) + Z * math.sin(lo)
        for j in range(3):
            g = 0.5 + 0.8 * j
            w.plate(o * (868 - 62 * j) + UP * (POOL + 64 * math.sin(g) + 12 * math.sin(k * 2.3 + j)), W.unit(UP * math.sin(g) - o * math.cos(g)), np.cross(UP, o), (52, 15, 50), W.BLUE)


def pool(w):
    """Cold, but one gets used to it."""
    w.part = "pool"
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = i * 70.0, j * 70.0
            r = math.hypot(x, z)
            if r > 905 or z < -230 + 60 * math.sin(x * 0.008) or (r > 660 and abs(math.atan2(z, x) - math.pi / 2) > GAP):
                continue
            y = 11 * math.sin(r * 0.030) + 5 * math.sin(x * 0.02 + z * 0.01)
            w.plate(X * x + Z * z + UP * (POOL + y), W.unit(UP - (X * x + Z * z) / max(r, 1) * 0.30 * math.cos(r * 0.030)), Z, (64, 13, 65), JADE)
    w.part = "shore"
    for i in range(-14, 15):
        for j in range(-14, 1):
            x, z = i * 70.0, j * 70.0
            edge = -230 + 60 * math.sin(x * 0.008)
            if math.hypot(x, z) > 890 or z > edge:
                continue
            w.plate(X * x + Z * z + UP * (POOL + 46 + 8 * math.sin(i * 1.9 + j * 2.7)), W.unit(UP + X * 0.12 * math.sin(i * 2.1) + Z * 0.12 * math.cos(j * 1.7)), Z, (64, 16, 64), RUBY if (i * 3 + j * 5) % 7 == 0 else W.BLUE)


def rock(w):
    """The back of it is quite dry."""
    w.part = "ledge"
    for row, (la, n) in enumerate(((0.42, 34), (0.02, 40), (-0.34, 36))):
        for k in range(n):
            lo = -math.pi / 2 + 1.75 * (2 * (k + 0.5) / n - 1)
            d = at(la + 0.035 * math.sin(k * 0.9 + row), lo)
            wide = 1 + 0.5 * math.sin(k * 1.3 + row * 2)
            w.plate(d * (1080 - 24 * wide), W.unit(UP + d * 0.1), W.unit(np.cross(UP, d)), (70 + 36 * wide, 30, 3.5 / n * 1080 * math.cos(la) * 0.93), RUBY)
    w.part = "drip"
    for k in range(26):
        d = at(0.62 + 0.62 * ((k * 0.618) % 1), -math.pi / 2 + 2.3 * math.sin(k * 2.39996))
        long = 90 + 150 * ((k * 0.377) % 1)
        turned(w, d * 1092, -UP, [(-20, 52), (long * 0.35, 30), (long, 6)], lambda t, q: RUBY, course=40, pane=32, thick=14)


def troll(w):
    """Purl two."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        c, n = spot(FACE, e * 0.33, 0.30, 478)
        ball(w, c, 66, UP, JADE, 27, 14)
        w.plate(c + n * 72 - UP * 24, W.unit(n - UP * 0.35), UP, (40, 14, 40), RUBY)
        w.part = "brow"
        for k in range(5):
            q, m = spot(FACE, e * (0.14 + 0.098 * k), 0.53 + 0.035 * math.sin(k * 0.9), 486)
            w.plate(q, m, W.unit(np.cross(UP, m)), (44, 26, 40), RUBY)
        w.part = "eye"
    w.part = "nose"                                             # his grandmother's
    c, n = spot(FACE, 0, 0.12, 520)
    limb(w, [spot(FACE, 0, 0.26, 474)[0], c, c + n * 60 - UP * 50], 34, GOLD, 30, lambda t: 0.72 + 0.75 * t)
    ball(w, c + n * 74 - UP * 66, 46, UP, GOLD, 25, 14)
    w.part = "mouth"
    for k in range(9):
        q, m = spot(FACE, (k - 4) * 0.10, -0.20 - 0.030 * (4 - abs(k - 4)) ** 1.0, 474)
        w.plate(q, m, W.unit(np.cross(UP, m)), (26, 22, 37), RUBY)
    w.part = "tooth"
    for e in (-1, 1):
        q, m = spot(FACE, e * 0.24, -0.19, 486)
        w.plate(q, m, UP, (28, 20, 48), JADE)
    w.part = "ear"
    for e in (-1, 1):
        a, n = spot(FACE, e * 1.30, 0.20, 470)
        for k in range(5):
            q = a + n * 48 * k + UP * 15 * k
            w.plate(q, W.unit(FACE - n * 0.2 * 0), W.unit(n), (118 - 22 * k, 22, 45), GOLD)
    w.part = "hair"
    for k in range(46):
        d = W.fibonacci(230)[k]
        d = W.unit(np.array([d[0], abs(d[1]), d[2]]))
        if d @ FACE > 0.62:
            continue
        g = W.unit(d + 0.5 * np.array([math.sin(k * 2.1), 0.2, math.cos(k * 1.3)]))
        w.rod([d * 452, d * 500 + g * 14, d * 530 + g * 76], 19, 15, 42, RUBY, normal=np.cross(d, X + Z * 0.3), fill=0.94)
    w.part = "arm"
    hands = []
    for e in (-1, 1):
        a, _ = spot(FACE, e * 1.05, -0.28, 480)
        b, _ = spot(FACE, e * 0.80, -0.52, 640)
        c, n = spot(FACE, e * 0.27, -0.42, 640)
        limb(w, [a, b, c], 50, GOLD, 44)
        ball(w, c, 62, UP, GOLD, 32, 14)
        hands.append(c)
    w.part = "needle"
    for e, c in zip((-1, 1), hands):
        w.rod([c + side * e * 190 + UP * 130 + FACE * 40, c - side * e * 215 - UP * 44 + FACE * 66 * (1 if e > 0 else 1.5)], 14, 14, 54, JADE, normal=FACE, fill=0.95)
        ball(w, c + side * e * 200 + UP * 138 + FACE * 40, 22, UP, JADE, 17, 11)
    w.part = "scarf"                                            # four hundred years of it
    m = (hands[0] + hands[1]) / 2 + FACE * 60 - UP * 40
    pts = [m, m - UP * 130 + FACE * 20]
    for t in np.linspace(0, 1, 26):
        lo = math.pi / 2 - 0.1 - 5.0 * t
        r = 690 + 120 * math.sin(3 * t + 0.4)
        pts.append((X * math.cos(lo) + Z * math.sin(lo)) * r + UP * (POOL + 96 + 22 * math.sin(t * 21)))
    path = W.resample(pts, 38)
    for k, (a, b) in enumerate(zip(path, path[1:])):
        go = W.unit(b - a)
        s_ = W.unit(np.cross(UP, go)) if abs(go[1]) < 0.8 else side
        nn = W.unit(np.cross(go, s_))
        for j in (-1, 0, 1):
            w.plate((a + b) / 2 + s_ * j * 42, nn, go, (39, 15, 35), (RUBY, GOLD, JADE)[(k // 3) % 3])
    w.part = "leg"
    for e in (-1, 1):
        a, _ = spot(FACE, e * 0.36, -0.88, 470)
        c = X * 0 + side * e * 210 + Z * 470 + UP * (POOL + 40)
        limb(w, [a, (a + c) / 2 + Z * 60 + side * e * 30, c], 56, GOLD, 44)
        for k in range(4):
            ball(w, c + Z * 76 + side * (k - 1.5) * 42 - UP * 0, 30, UP, GOLD, 21, 12)


def camp(w):
    """All mod cons."""
    c = -Z * 620 - X * 330 + UP * (POOL + 90)                   # a kettle on
    w.part = "log"
    for k in range(5):
        g = math.tau * k / 5
        o = X * math.cos(g) + Z * math.sin(g)
        w.rod([c + o * 104, c + o * 20 + UP * 34], 28, 24, 42, RUBY, normal=UP, fill=0.94)
    w.part = "fire"
    for k in range(6):
        g = math.tau * (k + 0.5) / 6
        o = X * math.cos(g) + Z * math.sin(g)
        w.rod([c + o * 40 + UP * 20, c + o * 52 + UP * 76, c + o * 16 + UP * 128], 24, 13, 34, GOLD, normal=o, fill=0.93)
    k_ = c + UP * 210
    w.part = "kettle"
    turned(w, k_ - UP * 60, UP, [(0, 20), (4, 82), (70, 78), (108, 34), (116, 8)], lambda t, q: JADE, course=30, pane=34, thick=13)
    ball(w, k_ + UP * 72, 17, UP, GOLD, 14, 10)
    limb(w, [k_ + X * 76 - UP * 14, k_ + X * 122 + UP * 20, k_ + X * 150 + UP * 66], 17, JADE, 26)
    w.rod([k_ - X * 60 + UP * 66, k_ - X * 66 + UP * 140, k_ + UP * 172, k_ + X * 66 + UP * 140, k_ + X * 60 + UP * 66], 17, 15, 32, GOLD, normal=Z, fill=0.94)
    w.part = "tripod"
    for g in (0.4, 2.5, 4.6):
        o = X * math.cos(g) + Z * math.sin(g)
        w.rod([c + o * 175 - UP * 20, c + UP * 440 + o * 8], 17, 17, 58, RUBY, normal=o, fill=0.95)
    c = -Z * 640 + X * 360 + UP * (POOL + 72)                   # the chair for visitors
    p, f, u, s = loose(c, UP, W.unit(Z - X * 0.45))
    w.part = "chair"
    for a in range(3):
        for b in range(3):
            w.plate(p((a - 1) * 60, 128, (b - 1) * 60), u, f, (55, 17, 55), GOLD)
    for a in (-1, 1):
        for b in (-1, 1):
            w.rod([p(a * 78, 0, b * 78), p(a * 78, 116, b * 78)], 21, 21, 40, JADE, normal=f, fill=0.94)
    for b in (-1, 1):
        w.rod([p(-94, 130, b * 78), p(-122, 330, b * 78)], 21, 21, 44, JADE, normal=f, fill=0.94)
    for y in (190, 250, 310):
        w.rod([p(-102 - (y - 190) * 0.14, y, -62), p(-102 - (y - 190) * 0.14, y, 62)], 34, 15, 44, GOLD, normal=f, fill=0.95)
    w.part = "card"                                             # what is on the wall: how many days
    for g in range(6):
        d0 = at(0.18, -math.pi / 2 - 0.62 + 0.25 * g)
        v = W.unit(UP - d0 * d0[1])
        t = np.cross(v, d0)
        for k in range(4):
            w.plate(d0 * 1096 + t * (k - 1.5) * 34, d0, v, (15, 20, 106), JADE)
        w.plate(d0 * 1074, d0, W.unit(v * 0.55 + t), (15, 16, 156), JADE)


def boat(w):
    """Eleven minutes. The gift shop has him on a tea towel."""
    c = Z * 945 + UP * (POOL + 176)
    w.part = "boat"
    for a in range(-6, 7):
        t = a / 6.5
        half = 88 * math.sqrt(1 - t * t)
        x = a * 47.0
        q = c + X * x - Z * 0.00042 * x * x + UP * 26 * t * t
        for e in (-1, 1):
            for j in range(2):
                w.plate(q + Z * e * (half - 14 * (1 - j)) + UP * (-84 + 40 * j), W.unit(Z * e - UP * 0.35 * (1 - j)), X, (37, 14, 44), GOLD if j else RUBY)
        if abs(a) < 6:
            w.plate(q - UP * 104, UP, X, (2 * half * 0.72, 13, 44), RUBY)
    for n in range(9):                                          # the ten o'clock
        x = (n - 4) * 58.0
        z = 26 * (-1) ** n
        q = c + X * x + Z * z - UP * (30 - 12 * (n % 2))
        team = (JADE, RUBY, JADE, GOLD)[n % 4]
        w.part = "poncho"
        turned(w, q - UP * 26, UP, [(0, 32), (52, 23), (76, 14)], lambda t, _, team=team: team, course=22, pane=21, thick=10)
        ball(w, q + UP * 74, 21, UP, GOLD if team != GOLD else JADE, 15, 10)
        w.part = "wave"
        up_ = (n * 0.7) % 1
        e = 1 if n % 2 else -1
        limb(w, [q + UP * 36 + X * e * 14, q + UP * 78 + X * e * 32 - Z * 14, q + UP * (118 + 18 * up_) + X * e * 26 - Z * 22], 8, team, 19)
    w.part = "flag"
    w.rod([c + X * 268 + UP * 20, c + X * 268 + UP * 210], 10, 10, 40, JADE, normal=Z, fill=0.94)
    for i in range(3):
        for j in range(2):
            w.plate(c + X * (242 - 38 * i) + UP * (190 - 36 * j) + Z * 8 * math.sin(i * 1.6), Z, UP, (35, 10, 33), RUBY)


def hide(d):
    """Mostly jumper. He made it."""
    if d[1] < -0.36:
        k = int((d[1] + 1) * 12)
        a = int((math.atan2(d[2], d[0]) / math.tau + 1) * 22)
        return (RUBY, JADE)[k % 2] if (a + k) % 3 else GOLD
    return None if d @ W.unit(-FACE + UP * 0.6) < 0.25 else RUBY


def build(w):
    troll(w)
    boat(w)
    camp(w)
    fall(w)
    pool(w)
    rock(w)
    wall(w, hole=lambda d: d[1] < -0.55 or (d[2] > 0.10 and d[1] < 0.60))
    w.part = "floor"
    floor(w, UP, FLOOR, hide)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.2 and d[1] > -0.3:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.22, 0.60, -0.17)[k % 3], -math.pi / 2 + 1.6 * (2 * (k + 0.5) / 18 - 1))
        w.sow(d * 1110, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "brow", "nose", "tooth", "mouth", "needle", "arm", "scarf", "leg", "ear", "hair", "wave", "poncho", "boat", "flag", "kettle", "fire", "log", "tripod", "chair", "card", "stone", "brink", "water", "foam", "pool", "shore", "ledge", "drip")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 740 + X * 250 + UP * 190, UP * -30, UP, 112),
    "troll": eye(FACE * 860 + UP * 40, UP * 0, UP, 96),
    "boat": eye(Z * 560 - UP * 60 - X * 120, Z * 960 - UP * 400, UP, 100),
    "fall": eye(-X * 640 + Z * 60 + UP * 160, Z * 900 + X * 300, UP, 104),
    "camp": eye(-Z * 580 + X * 20 - UP * 20, -Z * 690 - UP * 560, UP, 112),
    "days": eye(-Z * 480 + UP * 260 + X * 60, -Z * 1090 + UP * 190, UP, 100),
    "pool": eye(Z * 560 - UP * 420 + X * 420, -X * 200 - UP * 560 - Z * 100, UP, 104),
}
PARTS = {"nucleus": "Meander", "membrane": "Kelp", "cytoplasm": ("Drop", "streams"), "sky": "Cavemouth"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Space"), ("Firefly", "Time"), ("Swift", "Charge"), ("Isopod", "Mass"))]
HIVES = []
