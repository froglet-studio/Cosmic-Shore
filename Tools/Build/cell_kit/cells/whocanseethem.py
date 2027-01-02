"""A palace front five floors high that is all little windows, and only one room deep.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whocanseethem"
SEED = 4157
NAME = "They Can See You"
DESCRIPTION = "It is five floors high and it has nine hundred and fifty three windows, and behind that there is nearly nothing at all. It is a wall with a staircase. It was built so that the ladies of the palace could watch the street go by, the elephants and the drums and the sweet sellers, without anybody in the street seeing them. The wind comes through all of the windows at once, so it is always cool. Fly along the street, up the honeycomb of balconies, and round to the back, where they are."
ORIGIN = {
    "maker": "a street outside a palace",
    "today": "nine hundred and fifty three small windows, and a staircase",
    "needs": "somebody in the street to look up",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.21], [0.92, 0.02, -0.39])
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


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


LEAD = 0.5
ARC = 1.16


def floors(q):
    """how many floors it has got, out here. It comes to a point"""
    q = abs(q)
    return 5 if q < 0.30 else 4 if q < 0.62 else 3


def front(w):
    N = 27
    H = 64.0
    for i in range(N):
        q = ((i + 0.5) / N - 0.5) * 2
        b = LEAD + q * ARC
        d = at(b, 0.0)
        p = d * R + UP * 118
        f = turned(d, at(b + 0.1) - at(b))
        wide = 2 * ARC * R / N
        n = floors(q)
        for h in range(n):
            c = p + d * (4 + H * h)
            g = wide * (1 + (4 + H * h) / R)
            w.part = "wall"
            w.plate(c + d * 28 + UP * 12, UP, f, (54, 10, g * 0.97), B)
            w.part = "sill"
            w.plate(c + d * 59 - UP * 9, d, f, (44, 7, g * 0.95), W.BLUE)
            for m in (-1, 0, 1):                                  # three sides of a honeycomb, and a hole in each
                o = W.unit(-UP + f * m * 1.0)
                t = W.unit(np.cross(d, o))
                e = c - UP * (23 if m == 0 else 11) + f * m * 19 * g / 42
                w.part = "lattice"
                for z in (12, 47):
                    w.plate(e + d * z, o, t, (12, 5, 17 * g / 42), C)
                w.part = "window"
                w.plate(e + d * 29, o, d, (9, 4, 20), A if (i + h) % 2 else W.BLUE)
            if h == n - 1:
                w.part = "dome"
                for j in range(3):
                    w.plate(c + d * (68 + 11 * j) - UP * 9, d, f, (40 - 11 * j, 10, 40 - 12 * j), C if j != 1 else A)
                w.plate(c + d * 109 - UP * 9, UP, d, (6, 6, 27), W.BLUE)


def behind(w):
    """that is all there is. It has not even got stairs, it has a slope, for the chairs"""
    n = 40
    for i in range(n):
        q = ((i + 0.5) / n - 0.5) * 2
        b = LEAD + q * ARC * 0.94
        d = at(b, 0.0)
        f = turned(d, at(b + 0.1) - at(b))
        h = 238 * (1 - abs(q))
        p = d * (R + 6 + h) + UP * 172
        w.part = "slope"
        w.plate(p, W.unit(d + f * 0.45 * np.sign(q)), W.unit(f - d * 0.45 * np.sign(q)), (62, 9, 34), W.BLUE if i % 2 else C)
        w.part = "rail"
        w.plate(p + UP * 34 + d * 20, UP, W.unit(f - d * 0.45 * np.sign(q)), (30, 6, 33), A)
        for k in range(int(h // 54)):
            w.part = "arch"
            w.plate(d * (R + 27 + 54 * k) + UP * 196, UP, d, (15, 13, 50), B)
        if i % 2 == 0:                                            # and there they are
            w.part = "lady"
            t = p + d * 5
            col = (C, A, B)[i // 2 % 3]
            w.plate(t + d * 24, UP, d, (33, 25, 40), col)
            w.plate(t + d * 58, UP, d, (22, 16, 30), W.BLUE if i % 4 else A if col is not A else C)
            w.plate(t + d * 82, UP, d, (16, 16, 17), W.BLUE)
            w.plate(t + d * 78 + UP * 11, W.unit(UP + d * 0.3), d, (24, 5, 45), col)


def elephant(w, b, y, col, rug):
    p, u, f, s = seat(b, y)
    K = 1.12
    w.part = "elephant"
    for i in range(4):
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            r = (40, 46, 46, 40)[i]
            o = W.unit(s * math.cos(g) * 0.8 + u * math.sin(g))
            up = math.sin(g) > 0.35
            w.part = "rug" if up else "elephant"
            w.plate(p + (u * 88 + f * (i - 1.5) * 34 + s * math.cos(g) * r * 0.8 + u * math.sin(g) * r) * K, o, f, (31 * K, 9, 33 * K), (rug if i % 2 else A if rug is not A else C) if up else col)
    w.part = "elephant"
    for m in (-1, 1):
        for x in (-46, 44):
            for h in range(2):
                w.plate(p + (u * (14 + 28 * h) + f * (x + 7 * m * (1 - h)) + s * m * 20) * K, f, u, (24 * K, 25 * K, 27 * K), col)
        w.plate(p + (u * 107 + f * 70 + s * m * 40) * K, W.unit(f - s * m * 0.5), u, (48 * K, 6, 52 * K), col)
        w.plate(p + (u * 75 + f * 116 + s * m * 15) * K, s, W.unit(f + u * 0.4), (8 * K, 8 * K, 42 * K), W.BLUE)
    w.plate(p + (u * 108 + f * 86) * K, f, u, (44 * K, 38 * K, 50 * K), col)
    w.plate(p + (u * 118 + f * 108) * K, f, u, (26 * K, 6, 30 * K), rug)
    for h in range(4):
        w.plate(p + (u * (78 - 22 * h) + f * (114 + 5 * h + 3 * h * h)) * K, f, W.unit(u - f * 0.12 * (1 + 2 * h)), (19 * K - 2 * h, 17 * K - 2 * h, 23 * K), col)
    w.part = "howdah"
    t = p + u * 137 * K
    for m in (-1, 1):
        for e in (-1, 1):
            w.plate(t + f * e * 25 + s * m * 21 + u * 30, f, u, (6, 6, 52), W.BLUE)
    w.plate(t + u * 5, u, f, (56, 9, 66), W.BLUE)
    for j in range(3):
        w.plate(t + u * (60 + 12 * j), u, f, (60 - 17 * j, 11, 68 - 19 * j), C if j % 2 else rug)
    w.plate(t + u * 26, f, u, (24, 18, 34), A)
    w.plate(t + u * 47, f, u, (15, 15, 13), W.BLUE)


def street(w):
    for i in range(7):
        elephant(w, LEAD + 1.0 - 0.47 * i, 0.03 * (-1) ** i, B if i % 2 else W.BLUE, C if i % 2 else B)
    for i in range(34):                                           # the drums, and people in the way
        b = LEAD + 1.32 - 0.075 * i
        for m in (-1, 1):
            if (i * 7 + m) % 5 == 0:
                continue
            y = m * 0.135
            p, u, f, s = seat(b, y)
            w.part = "drummer"
            person(w, p + u * 2, u, f if i % 3 else UP, (C, A, W.BLUE)[(i + m) % 3], (A, C, B)[i % 3], ((1.4, 1.4), (0.6, 2.7), (0.6, 0.6))[(i + m) % 3], 0.70)
            if (i + m) % 3 == 0 and i % 3:
                w.part = "drum"
                w.plate(p + u * 46 + f * 25, u, f, (30, 26, 30), C)
                w.plate(p + u * 61 + f * 25, u, f, (24, 4, 24), W.BLUE)
    n = 34
    for i in range(n):                                            # sweets, on the other side
        b = math.tau * i / n
        p, u, f, s = seat(b, -0.275)
        w.part = "stall"
        col = (C, A, B)[i % 3]
        w.plate(p + u * 21, UP, f, (36, 34, 62), W.BLUE)
        for j in range(4):
            w.plate(p + u * 96 + f * (j - 1.5) * 18, W.unit(u + UP * 0.5), W.unit(UP - u * 0.5), (17, 5, 64), col if j % 2 else W.BLUE)
        for e in (-1, 1):
            w.plate(p + f * e * 32 + u * 64, UP, u, (6, 6, 54), B)
        for j in range(3):
            w.part = "sweet"
            w.plate(p + f * (j - 1) * 20 + u * 46, u, f, (15, 13, 15), (C, A, C)[j])
            w.plate(p + f * (j - 1) * 20 + u * 57, u, f, (9, 9, 9), A if j != 1 else C)


def town(w):
    SEEN.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = lat(e)
        o = e - UP * (e @ UP)
        near = W.unit(o) @ at(LEAD) > math.cos(ARC + 0.14) if np.linalg.norm(o) > 1e-6 else False
        if -0.44 < q < (0.64 if near else 0.33) or any(e @ v > math.cos(0.235) for v in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        H = 1 + (n * 5) % 3
        col = (C, W.BLUE, B, C)[n % 4]
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + e * (22 + 44 * h) + f * m * 30, f, s, (42, 8, 68), col)
                w.plate(c + e * (22 + 44 * h) + s * m * 34, s, f, (42, 8, 52), col)
                w.part = "door"
                w.plate(c + e * (20 + 44 * h) + f * 36 + s * m * 17, f, e, (13, 5, 24), A)
        if n % 3 == 0:
            for j in range(3):
                w.part = "dome"
                w.plate(c + e * (44 * H + 10 + 15 * j), e, f, (60 - 15 * j, 14, 60 - 16 * j), W.BLUE if col is not W.BLUE else B)
            w.plate(c + e * (44 * H + 62), f, e, (7, 7, 28), C)
        else:
            w.part = "house"
            w.plate(c + e * (44 * H + 4), e, f, (72, 7, 74), B if col is not B else W.BLUE)

    def paint(e, i, h):
        q = lat(e)
        return ("road", (W.BLUE, C, W.BLUE, B)[(i // 2 + h) % 4] if abs(q) > 0.3 else W.BLUE if (i + h) % 4 else B, (q > 0.70 or q < -0.5) and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    front(w)
    behind(w)
    street(w)
    town(w)
    core(w)
    air.fill(w, "feather", "washing", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="lantern")
    land.first(w, "window", "lattice", "sill", "wall", "lady", "rail", "slope", "arch", "elephant", "rug", "howdah", "drum", "drummer", "sweet", "stall", "dome", "house", "door", "road", "core")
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
    "whole": look(at(LEAD - 0.35, -0.72, 1130), at(LEAD, 0.05, 590), 104, at(LEAD)),
    "street": look(at(LEAD + 1.42, -0.11, 640), at(LEAD + 0.85, 0.02, 640), 104, at(LEAD + 1.1)),
    "windows": look(at(LEAD - 0.52, 0.02, 780), at(LEAD - 0.02, 0.17, 720), 104, at(LEAD - 0.3)),
    "procession": look(at(LEAD - 0.72, -0.16, 640), at(LEAD - 0.32, 0.03, 600), 104, at(LEAD - 0.5)),
    "behind": look(at(LEAD - 0.62, 0.42, 780), at(LEAD - 0.12, 0.20, 700), 104, at(LEAD - 0.3)),
    "far": look(at(LEAD + 0.5, 0.78, 1150), at(LEAD + 0.1, 0.1, 540), 104, at(LEAD + 0.2)),
}
PARTS = {"nucleus": "Pollen", "membrane": "Flats", "cytoplasm": ("Roost", "clumps"), "sky": "Domes"}
FLORA = [
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Mass", 4), ("Cicada", "Time", 4), ("Starling", "Space", 5), ("SugarGlider", "Space", 3), ("Owlfly", "Charge", 4))]
HIVES = []
