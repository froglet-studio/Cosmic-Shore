"""The biggest digging machine in the world, a wheel of buckets on an arm as long as a street, eating a hill in slices.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onebigwheel"
SEED = 3921
NAME = "It Has Never Been in a Hurry Either"
DESCRIPTION = "It is as heavy as a town and it can walk. It goes at about the speed that you would go if you were asleep, and it squashes everything flat, and then somebody has to come behind and put the road back. At the front there is a wheel as tall as a church, and round the wheel there are eighteen buckets, and you could park a car in any of them. It goes round. It takes a slice off the hill, all the way along, and swings, and takes the next slice, very neatly, like somebody at a wedding. The hill goes along its back on a belt and comes out at the other end as a different hill. Five men drive it. One of them makes the soup. They moved a village, once, to let it past, and they moved the church in one piece, and it was only late for one service."
ORIGIN = {
    "maker": "a very large appetite, and five men",
    "today": "a hill that has gone for a ride",
    "needs": "soup",
}
G0 = 456.0
H = W.frame([0.05, 0.99, 0.12], [0.99, -0.06, -0.08])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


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


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


HUB = X * 250 + Y * 760 + Z * 0.0                                   # the middle of the wheel
RIM = 205.0
BACK = -X * 330 + Y * 640


def beam(w, a, b, side, fat, hue, n, part, up=Y):
    """A long box made of corner bars and crosses, which is what all of it is."""
    v = W.unit(b - a)
    s = W.unit(np.cross(up, v))
    o = np.cross(v, s)
    L = np.linalg.norm(b - a)
    w.part = part
    for y in (-1, 1):
        for z in (-1, 1):
            for i in range(n):
                w.plate(a + v * L * (i + 0.5) / n + s * z * side + o * y * side, s, v, (fat, fat, L / n * 0.98), hue)
    for i in range(n):
        c = a + v * L * (i + 0.5) / n
        for z in (-1, 1):
            t = 1 if (i + (z > 0)) % 2 else -1
            w.plate(c + s * z * side, s, W.unit(v * L / n + o * t * side * 1.7), (fat * 0.7, fat * 0.7, math.hypot(L / n, side * 1.7) * 0.92), W.BLUE)
            w.plate(c + o * z * side, o, W.unit(v * L / n + s * t * side * 1.7), (fat * 0.7, fat * 0.7, math.hypot(L / n, side * 1.7) * 0.92), W.BLUE)


def wheel(w):
    n = 18
    for i in range(36):
        a = math.tau * (i + 0.5) / 36
        e = X * math.cos(a) + Y * math.sin(a)
        t = Y * math.cos(a) - X * math.sin(a)
        for z in (-1, 1):
            w.part = "rim"
            w.plate(HUB + e * RIM * 0.86 + Z * z * 30, Z, t, (32, 11, math.tau * RIM * 0.86 / 36 * 0.97), C)
    for i in range(n):
        a = math.tau * i / n
        e = X * math.cos(a) + Y * math.sin(a)
        t = Y * math.cos(a) - X * math.sin(a)
        c = HUB + e * RIM * 1.12
        w.part = "bucket"                                         # you could park in it
        w.plate(c - t * 23, W.unit(t - e * 0.15), Z, (52, 8, 96), A)
        w.plate(c - e * 24, e, Z, (40, 8, 96), A)
        for z in (-1, 1):
            w.plate(c + Z * z * 50, Z, e, (44, 8, 50), A)
        for z in (-1, 0, 1):
            w.part = "tooth"
            w.plate(c + e * 37 - t * 16 + Z * z * 32, Z, W.unit(e + t * 0.5), (13, 11, 31), W.BLUE)
        if math.sin(a) > -0.2:
            w.part = "earth"
            w.plate(c + e * 4 + t * 5, e, Z, (30, 24, 74), B)
        if i % 2 == 0:
            w.part = "spoke"
            for z in (-1, 1):
                w.plate(HUB + e * RIM * 0.46 + Z * z * 26, Z, e, (14, 9, RIM * 0.62), C)
    for j in range(10):
        a = math.tau * j / 10
        e = X * math.cos(a) + Y * math.sin(a)
        w.part = "hub"
        w.plate(HUB + e * 26, e, Z, (17, 9, 88), W.BLUE)


def machine(w):
    turn = -X * 330 + Y * 600
    neck = turn + Y * 90
    beam(w, neck + X * 40, HUB - X * 40 + Z * 74, 30, 13, C, 9, "arm")
    beam(w, neck + X * 40, HUB - X * 40 - Z * 74, 30, 13, C, 9, "arm")
    top = turn + Y * 400
    beam(w, turn + Y * 60, top, 34, 15, C, 6, "tower", up=X)
    beam(w, neck - X * 30, turn - X * 370 + Y * 170, 34, 14, C, 6, "arm")
    end = turn - X * 380 + Y * 165
    w.part = "weight"                                             # or it would fall on its face
    for z in (-1, 1):
        w.plate(end + Z * z * 58, Z, X, (110, 10, 100), B)
        w.plate(end + X * z * 50, X, Z, (110, 10, 108), B)
    w.plate(end + Y * 58, Y, X, (112, 10, 100), A)
    w.part = "stay"
    for z in (-1, 1):
        for a, b in ((top + Z * z * 26, HUB - X * 60 + Z * z * 90 + Y * 34), (top + Z * z * 26, turn + X * 300 + Y * 175 + Z * z * 60), (top + Z * z * 26, end + Y * 62 + Z * z * 40)):
            m = 6
            for i in range(m):
                w.plate(a + (b - a) * (i + 0.5) / m, Z, W.unit(b - a), (8, 8, np.linalg.norm(b - a) / m * 0.98), W.BLUE)
    for j in range(16):                                           # it all turns round on this
        a = math.tau * j / 16
        e = X * math.cos(a) + Z * math.sin(a)
        w.part = "table"
        w.plate(turn + e * 108 + Y * 26, e, Y, (math.tau * 108 / 16 * 0.96, 12, 42), A if j % 2 else W.BLUE)
        w.plate(turn + e * 72 + Y * 50, Y, np.cross(e, Y), (62, 10, math.tau * 72 / 16 * 0.94), W.BLUE)
    for k in range(3):                                            # feet, in threes
        a = math.tau * k / 3 + 0.5
        e = X * math.cos(a) + Z * math.sin(a)
        for z in (-1, 1):
            p = turn + e * 150 + np.cross(e, Y) * z * 46
            d = W.unit(p)
            c = d * 508
            f = W.unit(X - d * (X @ d))
            s = np.cross(d, f)
            w.part = "track"
            for g in (-1, 1):
                w.plate(c + d * g * 27, d, f, (44, 9, 128), W.BLUE)
                w.plate(c + f * g * 72, f, s, (48, 9, 44), W.BLUE)
            for i in range(5):
                w.plate(c + f * (25 * i - 50) + d * 34, f, s, (8, 9, 48), B)
            w.part = "stay"
            q = turn + e * 90 + Y * 8
            w.plate((c + d * 30 + q) / 2, s, W.unit(q - c), (17, 17, np.linalg.norm(q - c - d * 30) * 0.9), C)
    w.part = "cab"                                                # soup
    c = neck + X * 96 + Z * 138
    block(w, c - Y * 34, Y, X, (62, 58, 78), A)
    w.part = "people"
    person(w, c + Y * 32, Y, X, C, B, (1.4, 0.4), 0.8)


def belt(w):
    """Along its back, out at the end, and there is a different hill."""
    pts = [HUB - X * 60 + Y * 66, -X * 290 + Y * 748, -X * 700 + Y * 855]
    for a, b in zip(pts, pts[1:]):
        v = W.unit(b - a)
        o = W.unit(np.cross(Z, v))
        o = o if o @ Y > 0 else -o
        L = np.linalg.norm(b - a)
        n = round(L / 44)
        for i in range(n):
            p = a + v * L * (i + 0.5) / n
            w.part = "belt"
            w.plate(p, o, v, (50, 7, L / n * 0.97), W.BLUE)
            w.part = "earth"
            w.plate(p + o * 14, o, v, (34, 18 + 7 * math.sin(2 * i), 27), B)
    e = pts[-1]
    for i in range(12):
        w.part = "earth"
        p = e - X * (22 + 7 * i) - Y * (6 * i + 3.4 * i * i * 0.9) + Z * 9 * math.sin(2 * i)
        w.plate(p, Y, W.unit(X + Z * math.sin(i)), (26, 21, 29), B)


HILL = W.unit(X * 0.93 + Y * 0.37)
NEW = W.unit(-X * 0.90 + Y * 0.38)


def rise(d):
    base = 470 + 4 * math.sin(6 * (d @ Z))
    if d @ HILL > 0.30:                                           # what is left of the hill, in steps, like a cake
        q = d @ HILL
        side = abs(d @ Z)
        lev = 0
        for k, x0 in enumerate((0.55, 0.70, 0.83)):
            if q > x0 + 0.10 * side:
                lev = k + 1
        return base + 60 * lev
    b = math.acos(max(-1, min(1, d @ NEW)))
    return base + 95 * smooth(0.36, 0.02, b)


def pit(w):
    def paint(d, i, h):
        r = rise(d)
        if d @ HILL > 0.30 and r > 495:
            return ("hill", (C, C, B, C)[int((r - 466) // 60) % 4], False, 0)
        if d @ X < -0.2 and r > 482:
            return ("newhill", B, False, 0)
        return ("ground", W.BLUE if d @ Y > -0.1 else B if (i + h) % 3 == 0 else W.BLUE, d @ Y < 0.4 and (i + 2 * h) % 5 == 0, 0)
    ground(w, rise, 30, paint)


def village(w):
    """They moved this out of the way. It was only late for one service."""
    for i in range(24):
        a = 2.39996 * i
        r = 0.10 + 0.085 * math.sqrt(i)
        d = W.unit(-Y * 1.0 + (X * math.cos(a) + Z * math.sin(a)) * math.tan(r * 1.5) + X * 0.15)
        x, y = W.tangent_pair(d)
        f = W.unit(x * math.cos(i) + y * math.sin(i))
        s = np.cross(d, f)
        c = d * (rise(d) + 5)
        big = i == 0
        w.part = "house"
        H = 76 if big else 34 + 8 * (i % 3)
        block(w, c, d, f, (46, H, 96 if big else 56), C if big else (W.BLUE, A)[i % 2])
        w.part = "roof"
        for z in (-1, 1):
            w.plate(c + d * (H + 24) + s * z * 15, W.unit(d + s * z), f, (42, 6, 102 if big else 62), C if not big else B)
        if big:
            for h in range(5):
                w.plate(c - f * 70 + d * (22 + 40 * h), f, d, (38 - 7 * (h > 2) * (h - 2), 38 - 7 * (h > 2) * (h - 2), 39), C if h < 3 else B)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wheel(w)
    machine(w)
    belt(w)
    village(w)
    pit(w)
    core(w)
    air.fill(w, "wheel", "train", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "cab", "tooth", "bucket", "hub", "spoke", "rim", "earth", "belt", "weight", "table", "stay", "arm", "tower", "track", "roof", "house", "hill", "newhill", "ground", "core")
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
    "whole": look(Z * 900 + Y * 720 + X * 80, Y * 560 - X * 40, 106, Y),
    "wheel": look(HUB + X * 330 + Z * 260 + Y * 120, HUB, 96, Y),
    "belt": look((-X * 330 + Y * 690) + Y * 120 + Z * 30, HUB + Y * 40, 104, Y),
    "under": look(-X * 90 + Y * 560 + Z * 190, HUB - Y * 60, 108, Y),
    "back": look(-X * 860 + Y * 760 + Z * 380, -X * 260 + Y * 700, 102, Y),
    "far": look(eye(-1.2, 900, 520), Y * 340, 108, Y),
}
PARTS = {"nucleus": "Agate", "membrane": "Walkingthedog", "cytoplasm": ("Repairs", "clumps"), "sky": "Dockside"}
FLORA = [
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Space", 4), ("Llama", "Time", 2), ("Ankylosaur", "Mass", 2), ("Weta", "Charge", 4), ("Tyrannosaurus", "Space", 2))]
HIVES = []
