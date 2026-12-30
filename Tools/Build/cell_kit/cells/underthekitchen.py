"""A cistern under a city: rows of borrowed columns standing in black water, and two stone heads that must not look at anybody."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, hull, limb, loose, turned

KEY = "underthekitchen"
SEED = 907
NAME = "Fish from the Kitchen Floor"
DESCRIPTION = "A cistern under a city that forgot it had one. Row after row of columns stand in the dark water, all of them taken from older buildings, so that no two rows agree. The core lies in the middle, half drowned. Up above, people let a bucket down through a hole in the kitchen floor and bring up fish, and nobody has liked to ask. Two of the columns stand on a stone head. One is on its side and one is upside down, so that she cannot look at anybody."
ORIGIN = {
    "maker": "built in a hurry from pieces of temples, to hold a city's water through a siege",
    "today": "a cell is full of standing things that hold up nothing; here every one of them is holding up a street",
    "needs": "a level that divides the whole cell in two, and things that take another colour below it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
FLOOR = 440.0
AXIS = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
BAY = 226.0
SPRING, BED = 548.0, -640.0                                     # where the arches start, and the bottom
HEADS = {(2, 0): -1, (-3, -1): 1}                               # on its side, and upside down
WELLS = [(0, 0), (-2, 1), (1, -2), (2, 2), (-1, -3)]            # holes in kitchens, by bay


def flat(i):
    return (i + 0.5) * BAY


COLUMNS = [(i, k) for i in range(-5, 5) for k in range(-5, 5) if math.hypot(flat(i), flat(k)) < 915]


def column(w, i, k):
    """Whatever there was: plain, twisted, ringed, or covered in eyes. Orange in the air, cyan in the water."""
    c = X * flat(i) + Z * flat(k)
    r = math.hypot(flat(i), flat(k))
    kind = (i * 2 + k * 5) % 4
    foot = max(BED + 24, -math.sqrt(1130.0 ** 2 - r * r))
    if (i, k) in HEADS:
        foot = BED + 340
    n = int(round((SPRING - 40 - foot) / 74))
    for a in range(n):
        y = foot + (SPRING - 40 - foot) * (a + 0.5) / n
        high = (SPRING - 40 - foot) / n
        t = {0: math.pi / 4 * (a % 2), 1: 0.22 * a, 2: 0.0, 3: math.pi / 4}[kind]
        go = X * math.cos(t) + Z * math.sin(t)
        team = GOLD if y > 0 else JADE
        w.part = "column"
        wide = 46 if kind != 2 else 50 - 16 * (a % 2)
        w.plate(c + AXIS * y, go, AXIS, (wide, wide, high * 0.95), team)
    for y, big in ((SPRING - 24, 74), (SPRING - 2, 96)):        # its head
        w.part = "capital"
        w.plate(c + AXIS * y, AXIS, X, (big, 19, big), RUBY)
    if (i, k) not in HEADS:
        w.part = "base"
        w.plate(c + AXIS * (foot - 12), AXIS, X, (88, 20, 88), JADE)
    if abs(r) > 430:                                            # where it goes into the water
        w.part = "ripple"
        w.ring(c, AXIS, 64, 9, 6, 10, W.BLUE, fill=0.70, face="axis")


def arches(w):
    w.part = "arch"
    have = set(COLUMNS)
    for i, k in COLUMNS:
        for di, dk, go in ((1, 0, X), (0, 1, Z)):
            if (i + di, k + dk) not in have:
                continue
            m = X * (flat(i) + BAY / 2 * di) + Z * (flat(k) + BAY / 2 * dk) + AXIS * (SPRING + 22)
            side = np.cross(go, AXIS)
            for a in range(9):
                f = math.pi * (a + 0.5) / 9
                o = go * math.cos(f) + AXIS * math.sin(f) * 0.86
                w.plate(m + o * 93, W.unit(o), side, (math.pi * 93 / 9 * 0.86, 20, 42), GOLD if a % 2 else W.BLUE)


def roof(w):
    """The undersides of kitchens."""
    for i in range(-6, 6):
        for k in range(-6, 6):
            x, z = i * BAY + 0.0, k * BAY + 0.0
            if math.hypot(x, z) > 900:
                continue
            c = X * x + Z * z + AXIS * (SPRING + 138)
            if (i, k) in WELLS:
                continue
            w.part = "vault"
            for a in range(3):
                for b in range(3):
                    u, v = (a - 1) * BAY / 3, (b - 1) * BAY / 3
                    q = c + X * u + Z * v + AXIS * (24 if a == b == 1 else 0)
                    if np.linalg.norm(q) < 1110:
                        w.plate(q, W.unit(AXIS - (X * u + Z * v) * 0.003), X, (BAY / 3 * 0.92, 11, BAY / 3 * 0.92), W.BLUE if a == b == 1 else RUBY)


def wells(w):
    for n, (i, k) in enumerate(WELLS):
        c = X * i * BAY + Z * k * BAY + AXIS * (SPRING + 138)
        w.part = "well"
        w.ring(c + AXIS * 6, AXIS, 88, 46, 18, 15, GOLD, fill=0.94)
        w.ring(c + AXIS * 52, AXIS, 88, 38, 17, 15, RUBY, fill=0.94)
        low = (150, 250, 330, 60, 210)[n]
        if n == 0:
            low = 520
        w.part = "rope"
        w.rod([c + AXIS * 40, X * i * BAY + Z * k * BAY + AXIS * (low + 78)], 11, 11, 52, JADE, normal=X, fill=0.93)
        w.part = "bucket"
        turned(w, X * i * BAY + Z * k * BAY + AXIS * low, AXIS, [(0, 20), (0, 36), (62, 50)], lambda t, f: RUBY if 0.35 < t < 0.8 else GOLD, course=21, pane=26, thick=10)
        if n in (1, 2):                                         # supper
            fish(w, X * i * BAY + Z * k * BAY + AXIS * (low + 92), W.unit(AXIS + X * 0.25), Z, 0.62, JADE)


def fish(w, c, go, up, k, team, other=RUBY):
    b = Big(w, c, k)
    side = np.cross(up, go)
    w.part = "fish"
    hull(b, c, go, up, [(-104, 13, 8, 0), (-50, 40, 24, 0), (20, 54, 34, 0), (74, 40, 27, 0), (104, 15, 13, 0)],
         team, pane=31, thick=11)
    w.part = "fin"
    for e in (-1, 1):
        b.rod([c - go * 112, c - go * 172 + up * 62 * e], 34, 11, 30, other, normal=side, taper=lambda t: 0.7 + 0.6 * t, fill=0.94)
        b.ring(c + go * 66 + side * e * 41 + up * 12, side, 11, 12, 9, 6, other, fill=0.95)
    b.rod([c + go * 44 + up * 72, c - go * 40 + up * 62], 30, 11, 28, other, normal=side, fill=0.92)


def heads(w):
    """She turns people to stone, or did. This is thought to have settled it."""
    plain = w
    for (i, k), way in HEADS.items():
        c = X * flat(i) + Z * flat(k) + AXIS * (BED + 170)
        look = W.unit(X * way * 0.5 - Z * way * 1.5)              # between the columns, where there is room to meet her
        up = -AXIS if way > 0 else np.cross(AXIS, look)
        p, f, u, s = loose(c, up, look)
        w, plain = Big(plain, c, 1.32), plain
        w.part = "eye"
        for e in (-1, 1):
            n = W.unit(f + s * e * 0.40 + u * 0.10)
            w.ring(c + n * 134, n, 27, 13, 12, 10, GOLD, fill=0.95)
            w.plate(c + n * 134, n, u, (22, 12, 22), GOLD)
        w.part = "nose"
        w.rod([c + f * 128 + u * 26, c + f * 146 - u * 26], 26, 24, 27, GOLD, normal=f, taper=lambda t: 0.7 + 0.5 * t, fill=0.95)
        w.part = "mouth"
        w.ring(c + W.unit(f - u * 0.50) * 132, W.unit(f - u * 0.42), 24, 12, 12, 9, GOLD, fill=0.95)
        w.part = "face"
        ball(w, c, 112, u, RUBY, 38, 13)
        w.part = "snake"
        for a in range(11):
            g = math.pi * (a / 10 * 1.5 - 0.25)
            o = s * math.cos(g) + u * math.sin(g)
            wave = np.cross(f, o)
            pts = [c + o * (128 + 25 * j) + wave * 30 * math.sin(j * 1.25 + a) - f * 8 * j + f * 20 for j in range(6)]
            tone = JADE if a % 2 else RUBY
            limb(w, pts, 14, tone, 25, taper=lambda t: 1.15 - 0.45 * t)


def water(w):
    """Lines of light, where a drop has fallen."""
    w.part = "water"
    for r in (456, 520, 640, 790, 950, 1080):
        n = int(round(math.tau * r / 88))
        for j in range(n):
            if math.sin(j * 1.9 + r) > 0.30:
                continue
            f = math.tau * j / n
            o = X * math.cos(f) + Z * math.sin(f)
            c = o * r
            if any(abs(c[0] - flat(i)) < 64 and abs(c[2] - flat(k)) < 64 for i, k in COLUMNS):
                continue
            w.plate(c, AXIS, np.cross(AXIS, o), (17, 6, 78), JADE)


def boat(w):
    """One man, one lamp, and a great deal of it still to draw."""
    c = X * 2 * BAY * 1.0 + Z * -2 * BAY + AXIS * 26
    go = W.unit(X * 0.9 + Z * 0.0 + X * 0.1)
    p, f, u, s = loose(c, AXIS, go)
    w.part = "boat"
    hull(w, c, f, u, [(-150, 20, 14, 22), (-100, 44, 46, 6), (0, 50, 60, 0), (100, 44, 44, 6), (158, 16, 10, 34)], RUBY, pane=36, thick=12, skip=lambda q: q[1] > c[1] + 8)
    w.part = "man"
    limb(w, [p(-40, 0), p(-36, 66), p(-30, 92)], 25, GOLD, 26)
    ball(w, p(-26, 128), 25, u, GOLD, 17, 10)
    w.ring(p(-26, 146), u, 40, 11, 24, 12, JADE, fill=0.94)
    limb(w, [p(-32, 84, 28), p(10, 72, 44), p(44, 96, 34)], 11, GOLD, 22)
    w.part = "lamp"
    w.rod([p(120, 26), p(126, 150), p(158, 168)], 11, 11, 30, JADE, normal=s, fill=0.94)
    turned(w, p(166, 108), u, [(0, 20), (22, 27), (44, 14)], lambda t, q: GOLD, course=16, pane=18, thick=9)
    w.part = "oar"
    for e in (-1, 1):
        w.rod([p(6, 58, e * 40), p(-14, -8, e * 150), p(-22, -52, e * 214)], 13, 11, 36, JADE, normal=f, taper=lambda t: 1 if t < 0.72 else 2.3, fill=0.94)


def bed(w):
    """Flagstones, a hundred years of silt, and every coin that anyone dropped."""
    w.part = "flags"
    for a in range(-9, 10):
        for b in range(-9, 10):
            x, z = a * 113.0, b * 113.0
            r = math.hypot(x, z)
            if r > 900:
                continue
            w.plate(X * x + Z * z + AXIS * (BED - 14), AXIS, X, (106, 13, 106), W.BLUE)
    w.part = "coin"
    for n in range(70):
        g, r = 2.39996 * n, 70 + 800 * math.sqrt(n / 70)
        c = X * math.cos(g) * r + Z * math.sin(g) * r + AXIS * (BED + 5)
        if any(abs(c[0] - flat(i)) < 72 and abs(c[2] - flat(k)) < 72 for i, k in COLUMNS):
            continue
        w.plate(c, W.unit(AXIS + X * 0.12 * math.sin(n)), X, (25, 9, 25), GOLD)


def build(w):
    heads(w)
    boat(w)
    wells(w)
    for n, (x, y, z, g) in enumerate(((3, -250, 0, 0.0), (-3, -330, 0, 3.4), (0, -480, 3, 1.4), (1, -505, -1, 2.6), (-1, -160, -3, 5.6), (-2, -520, 2, 4.4), (3, -400, 2, 0.8))):
        fish(w, X * x * BAY + Z * z * BAY + AXIS * y, W.unit(X * math.cos(g) + Z * math.sin(g)), AXIS, 1.05, GOLD)
    for i, k in COLUMNS:
        column(w, i, k)
    arches(w)
    water(w)
    bed(w)
    roof(w)
    w.part = "floor"
    floor(w, AXIS, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(46)):
        if d[1] > 0.12:
            w.sow(d * (FLOOR + 1), d, (W.BED, W.CLIMB)[n % 2])
    for n, (i, k) in enumerate(COLUMNS):
        if n % 2 and math.hypot(flat(i), flat(k)) > 500:
            w.sow(X * (i * BAY) + Z * (k * BAY) + AXIS * (BED + 4), AXIS, W.LEDGE)
        elif math.hypot(i * BAY, k * BAY) < 850 and (i, k) not in WELLS:
            w.sow(X * (i * BAY) + Z * (k * BAY) + AXIS * (SPRING + 140), -AXIS, W.WATER)
    Q.first(w, "eye", "nose", "mouth", "man", "lamp", "oar", "boat", "snake", "face", "fin", "fish", "bucket", "rope", "well", "capital", "column")
    room.open_starts(w)


A = lambda i, k, y: X * i * BAY + Z * k * BAY + AXIS * y
SHOTS = {
    "whole": eye(A(0, 4.5, 130), A(0, -4, 40), AXIS, 88),
    "aisle": eye(A(2, 4.2, 150), A(2, -4, 120), AXIS, 84),
    "boat": eye(A(3.55, -1.95, 170), A(2, -2, 60), AXIS, 80),
    "drowned": eye(A(2.02, 1.95, -440), A(2.5, 0.5, -470), AXIS, 92),
    "down": eye(A(-2.02, -1.95, -440), A(-2.5, -0.5, -470), AXIS, 92),
    "well": eye(A(-2.0, 2.9, 120), A(-2, 0.6, 430), AXIS, 88),
}
PARTS = {"nucleus": "Stonecircle", "membrane": "Scrollwork", "cytoplasm": ("Bailing", "pillars"), "sky": "Wishingwells"}
FLORA = [
    {"species": "GlowThreads", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Morel", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koi", "Time"), ("Olm", "Space"), ("CaveFish", "Mass"), ("Flittermouse", "Charge"), ("Isopod", "Time"))]
HIVES = []
