"""A cathedral of tall towers like dripping sand, with trees of stone inside it, and scaffolding on all of it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "lovelywhenfinished"
SEED = 3740
NAME = "The Client Is Not in a Hurry"
DESCRIPTION = "They started it a hundred and forty years ago, and nobody who is working on it now will be there at the end. The man who drew it was not worried about that. He said that his client was not in a hurry. So there are towers, going up like wet sand dripped out of somebody's hand, full of holes to let the bells out, and some of them are finished and some of them are only up to the knees. There are cranes standing in between. There is scaffolding on everything. When they get to the end of one side they will have to go back and clean the side that they began with. Go inside, though. The pillars are trees. They go up, and then they branch, and the branches branch, and that is what is holding up the roof."
ORIGIN = {
    "maker": "wet sand, and somebody's hand",
    "today": "pillars that branch, like trees",
    "needs": "a client who is not in a hurry",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.95, -0.17, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


TOWERS = 9
RING, FOOT = 850.0, -440.0
#        how much of it has been built, and in whose stone
DONE = ((1.0, B), (0.62, C), (1.0, A), (1.0, B), (0.38, C), (0.84, A), (1.0, B), (0.52, A), (1.0, C))


def spot(k):
    q = math.tau * k / TOWERS
    o, t = frame(q)
    return o * RING + Y * FOOT, o, t


TALL = 980.0


def girth(g):
    """How fat it is, at g of the way up: the curve of a hanging chain, the other way up."""
    return 128 * math.sqrt(max(0.0, 1 - g ** 1.7)) + 7


def towers(w):
    for k in range(TOWERS):
        c, o, t = spot(k)
        done, hue = DONE[k]
        rows = 25
        last = int(rows * done)
        for h in range(last):
            g = (h + 0.5) / rows
            r = girth(g)
            y = TALL * g
            slope = (girth(g + 0.02) - girth(g - 0.02)) / (0.04 * TALL)
            m = 12
            for i in range(m):
                a = math.tau * (i + 0.5 * (h % 2)) / m
                e = o * math.cos(a) + t * math.sin(a)
                if e @ -o > 0.75 and h < 5:                       # the door
                    continue
                w.part = "tower"
                if h % 4 == 3 and i % 2 and h < 21:               # the holes, for the bells
                    continue
                band = h % 4 == 3
                w.plate(c + e * r + Y * y, W.unit(e - Y * slope), Y, (math.tau * r / m * (0.90 if not band else 1.2), 11, TALL / rows * 0.95), W.BLUE if band else hue)
        if done == 1.0:                                           # and a bunch of something on the top
            w.part = "top"
            for h, r in enumerate((16, 26, 18)):
                for i in range(5):
                    a = math.tau * (i + 0.5 * h) / 5
                    e = o * math.cos(a) + t * math.sin(a)
                    w.plate(c + e * r + Y * (TALL + 16 + 24 * h), W.unit(e + Y * (h - 1) * 0.7), np.cross(Y, e), (24, 9, max(16, r * 1.3)), C if hue != C else A)
        else:
            crane(w, c, o, t, TALL * last / rows, k)


def crane(w, c, o, t, y, k):
    """It stands in the middle of the tower that it is building."""
    w.part = "crane"
    d = W.unit(o * math.sin(2.2 * k) * 0.5 + t * (1 if k % 2 else -1))
    s = np.cross(Y, d)
    H = min(250.0, 940 - y)
    m = round(H / 50)
    for h in range(m):
        w.plate(c + Y * (y - 30 + H * (h + 0.5) / m), s, Y, (22, 22, H / m * 0.97), C if h % 2 == 0 else W.BLUE)
    top = c + Y * (y - 30 + H)
    for i in range(9):
        x = -78 + 38 * i
        w.plate(top + d * x + Y * 12, Y, d, (15, 17, 36), C if i % 2 else W.BLUE)
    w.plate(top - d * 84 - Y * 14, Y, d, (30, 34, 34), B)
    w.plate(top + d * 190 - Y * 62, s, Y, (5, 5, 124), W.BLUE)
    w.plate(top + d * 190 - Y * 140, Y, d, (34, 26, 34), A)


def scaffold(w):
    """On everything, and a bit further up than everything."""
    for k in range(TOWERS):
        c, o, t = spot(k)
        done, hue = DONE[k]
        if done == 1.0 and k not in (3, 8):
            continue
        n, r = 10, 172
        lo, hi = (int(TALL * done / 62) - 3, int(TALL * done / 62) + 2) if done < 1 else (2, 6)
        for h in range(max(0, lo), hi):
            for i in range(n):
                a = math.tau * i / n
                b = math.tau * (i + 0.5) / n
                e, m = o * math.cos(a) + t * math.sin(a), o * math.cos(b) + t * math.sin(b)
                w.part = "pole"
                w.plate(c + e * r + Y * (62 * h + 31), e, Y, (8, 8, 58), C)
                w.part = "plank"
                w.plate(c + m * r * 0.95 + Y * (62 * h + 62), Y, np.cross(Y, m), (32, 6, math.tau * r / n * 0.9), W.BLUE)


def pillars(w):
    """The trees: a trunk, then three branches, then three on every branch, and leaves for a roof."""
    n = 18
    for k in range(n):
        q = math.tau * (k + 0.5) / n
        o, t = frame(q)
        c = o * (555 + 62 * (k % 2)) + Y * FOOT
        hue = B if k % 2 else A
        limb(w, c, c + Y * 330, 21, hue, 6)
        w.part = "trunk"
        w.plate(c + Y * 336, Y, t, (52, 26, 52), C)
        for j in range(3):
            a = math.tau * j / 3 + 0.5 * k
            e = o * math.cos(a) + t * math.sin(a)
            p = c + Y * 346 + e * 14
            x = c + Y * 500 + e * 62
            limb(w, p, x, 12, hue, 3)
            for i in range(3):
                b = a + (i - 1) * 0.95
                d = o * math.cos(b) + t * math.sin(b)
                y = x + Y * 84 + d * 44
                limb(w, x, y, 7, W.BLUE, 2)
                w.part = "leaf"
                w.plate(y + Y * 12, W.unit(Y + d * 0.25), d, (45, 8, 50), C if (i + j + k) % 3 == 0 else W.BLUE)


def limb(w, a, b, r, hue, m):
    w.part = "trunk"
    f = W.unit(b - a)
    x = W.unit(np.cross(f, X + Z * 0.3))
    y = np.cross(f, x)
    L = np.linalg.norm(b - a) / m
    for i in range(m):
        c = a + f * L * (i + 0.5)
        if r < 10:
            w.plate(c, x, f, (2 * r, 2 * r, L * 0.95), hue)
            continue
        for j in range(4):
            e = x * math.cos(math.pi / 2 * j + 0.4 * i) + y * math.sin(math.pi / 2 * j + 0.4 * i)
            w.plate(c + e * r * 0.8, e, f, (r * 1.45, 6, L * 0.95), hue)


def floor(w):
    for g in range(9):
        r = 440 + 66 * g
        n = round(math.tau * r / 82)
        for i in range(n):
            q = math.tau * (i + 0.5 * (g % 2)) / n
            o, t = frame(q)
            p = o * r + Y * (FOOT - 14)
            if np.linalg.norm(p) > 1130:
                continue
            w.part = "floor"
            w.plate(p, Y, t, (62, 9, math.tau * r / n * 0.95), W.BLUE if g % 3 else B)
            if g == 4 and i % 2 == 0:
                w.sow(p + Y * 8, Y, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


def folk(w):
    w.part = "people"
    for k, (q, r, z, arms) in enumerate(((0.35, 690, 1, (0.4, 0.4)), (0.42, 672, 1, (2.6, 0.3)), (1.75, 700, -1, (0.3, 0.3)), (3.1, 690, -1, (1.4, 1.4)), (4.5, 690, 1, (0.3, 2.7)))):
        o, t = frame(q)
        person(w, o * r + Y * (FOOT - 8), Y, t * z, (B, C, A)[k % 3], (C, A, B)[k % 3], arms, 0.85)


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.cos(8 * q) * math.cos(9 * lat) < 0.35 else (C, 0))


def build(w):
    folk(w)
    pillars(w)
    towers(w)
    scaffold(w)
    floor(w)
    core(w)
    land.first(w, "people", "crane", "tower", "top", "trunk", "pole", "plank", "leaf", "floor", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(eye(0.7, 900, 690), Y * 0, 110, Y),
    "inside": look(eye(0.15, 720, -330), eye(0.95, 640, -180), 106, Y),
    "up": look(eye(1.95, 640, -400), eye(2.05, 640, 200), 106, frame(2.0)[0]),
    "cranes": look(eye(2.45, 1000, 330), eye(2.95, 880, 100), 104, Y),
    "tower": look(eye(1.75, 690, 330), spot(2)[0] + Y * 640, 100, Y),
    "between": look(eye(4.55, 1010, -250), eye(5.3, 800, 0), 106, Y),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Mobiles", "cytoplasm": ("Goingup", "even"), "sky": "Mindyourheads"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("FanWorm", "Mass", 4), ("Badger", "Time", 4), ("Firefish", "Charge", 4), ("Chiton", "Space", 4), ("Scallop", "Space", 4))]
HIVES = []
