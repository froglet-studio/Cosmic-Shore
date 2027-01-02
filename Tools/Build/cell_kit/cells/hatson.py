"""A city seen from its roofs, with a wooden water tank on legs on every one of them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "hatson"
SEED = 4072
NAME = "Every One of Them Has Got a Hat On"
DESCRIPTION = "Nobody ever looks up at them. They are full of water, and they have all got a pointed hat."
ORIGIN = {
    "maker": "taps that would not work above the sixth floor",
    "today": "a barrel on every roof, made the same way since 1890",
    "needs": "pigeons",
}
G0 = 456.0
H = W.frame([0.25, 0.92, 0.31], [0.86, 0.02, -0.51])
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
R = 462.0
N = 58


def dot(k, n=N, off=0.0):
    z = 1 - 2 * (k + 0.5) / n
    b = 2.399963 * k + off
    return UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)


def tall(k):
    """The avenue is low, so that you can see how high the rest of it is."""
    q = 0.5 + 0.5 * math.sin(2.1 * k + 0.6)
    return 2 + round(4.6 * q ** 1.3)


FLOOR = 47.0


def frame(k):
    d = dot(k)
    f = turned(d, UP + S1 * 0.3)
    return d, f, np.cross(d, f)


def tank(w, c, d, f, k, K=1.0):
    s = np.cross(d, f)
    hue = (C, B, C, A)[k % 4]
    w.part = "leg"
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + (f * x + s * y) * 21 * K + d * 25 * K, f, d, (7 * K, 7 * K, 50 * K), W.BLUE)
        w.plate(c + f * x * 22 * K + d * 26 * K, f, W.unit(s + d * 0.9), (5 * K, 4 * K, 54 * K), W.BLUE)
    w.part = "tank"
    r = 31 * K
    for j in range(10):
        g = math.tau * j / 10
        o = f * math.cos(g) + s * math.sin(g)
        for h in range(2):
            w.plate(c + o * r + d * (69 + 35 * h) * K, o, d, (math.tau * r / 10 * 0.90, 6 * K, 32 * K), hue)
        w.part = "hoop"
        w.plate(c + o * (r + 5 * K) + d * 86 * K, o, np.cross(d, o), (4 * K, 4 * K, math.tau * r / 10 * 0.9), W.BLUE)
        w.part = "hat"
        w.plate(c + o * r * 0.64 + d * 138 * K, W.unit(o + d * 0.95), W.unit(d - o * 0.95), (math.tau * r * 0.40 / 10, 5 * K, 46 * K), A if hue != A else C)
        w.part = "tank"
    w.part = "hat"
    w.plate(c + d * 163 * K, f, d, (8 * K, 8 * K, 16 * K), W.BLUE)


def block(w, k):
    d, f, s = frame(k)
    c = d * (R - 4)
    n = tall(k)
    a, b = 44 + 5 * (k % 3), 38 + 6 * ((k * 5) % 3)
    hue = (B, W.BLUE, C, A, W.BLUE, A)[k % 6]
    for h in range(n):
        z = 4 + FLOOR * (h + 0.5)
        for m in (-1, 1):
            w.part = "wall"
            w.plate(c + f * m * a + d * z, f, s, (FLOOR * 0.94, 8, 2 * b), hue)
            w.plate(c + s * m * b + d * z, s, f, (FLOOR * 0.94, 8, 2 * a - 10), hue)
            for x in (-1, 1):
                w.part = "window"
                if (k * 7 + h * 3 + x + m) % 4:
                    w.plate(c + f * m * (a + 6) + s * x * b * 0.5 + d * z, f, d, (18, 4, 27), A if hue != A else C)
                if (k * 5 + h * 2 + x + m) % 4:
                    w.plate(c + s * m * (b + 6) + f * x * a * 0.5 + d * z, s, d, (18, 4, 27), A if hue != A else C)
    z = 4 + FLOOR * n
    w.part = "roof"
    w.plate(c + d * (z + 4), d, f, (2 * b + 8, 8, 2 * a + 8), W.BLUE)
    for m in (-1, 1):
        w.plate(c + f * m * (a + 3) + d * (z + 15), f, s, (13, 6, 2 * b + 10), hue if hue != W.BLUE else B)
        w.plate(c + s * m * (b + 3) + d * (z + 15), s, f, (13, 6, 2 * a - 4), hue if hue != W.BLUE else B)
    return c + d * (z + 8), d, f, s, a, b


def roofs(w):
    tops = []
    for k in range(N):
        q, d, f, s, a, b = block(w, k)
        tops.append(q)
        tank(w, q + f * (a - 30) * (1 if k % 2 else -1), d, f, k, 0.9 + 0.12 * (k % 3))
        e = q - f * (a - 20) * (1 if k % 2 else -1)
        if k % 5 == 0:                                            # it is quiet up here
            w.part = "person"
            person(w, e, d, s * (1 if k % 2 else -1), C, B, (0.5, 2.6), 0.66)
        elif k % 5 == 1:                                          # the ones who live here
            w.part = "loft"
            for m in (-1, 1):
                w.plate(e + s * m * 17 + d * 14, s, f, (27, 5, 28), C)
            w.plate(e + d * 31, d, s, (34, 5, 44), B)
        elif k % 5 == 2:                                          # the stairs
            w.part = "hatch"
            w.plate(e + d * 17, f, d, (30, 26, 33), hue2(k))
    return tops


def hue2(k):
    return (A, C, B)[k % 3]


def washing(w):
    k0 = 0
    for k in range(N):                                            # from one roof to the next, where they are about as high
        for j in range(k + 1, N):
            p, q = frame(k)[0], frame(j)[0]
            if p @ q < 0.866 or tall(k) != tall(j):
                continue
            z = R + FLOOR * tall(k) + 74
            for i in range(9):
                t = (i + 0.5) / 9
                x = W.unit(p + (q - p) * t)
                v = turned(x, q - p)
                c = x * (z + 30 - 92 * t * (1 - t))
                w.part = "washing"
                w.plate(c, np.cross(x, v), x, (23, 4, (26, 36, 20)[i % 3]), (C, A, W.BLUE, B)[(i + k) % 4])
            k0 += 1


def pigeons(w):
    for k in range(110):                                          # round once more, and then home
        g = 0.057 * k
        d = W.unit((S1 * math.cos(g) + S2 * math.sin(g)) + UP * (0.75 * math.sin(g + 0.8) + 0.16 * math.sin(3.1 * k)))
        f = turned(d, -S1 * math.sin(g) + S2 * math.cos(g))
        s = np.cross(d, f)
        c = d * (912 + 34 * math.sin(2.3 * k))
        w.part = "pigeon"
        w.plate(c, d, f, (8, 8, 23), W.BLUE)
        y = 0.6 * math.sin(1.9 * k)
        for m in (-1, 1):
            w.plate(c + s * m * 14 + d * 6 * y, W.unit(d - s * m * y), W.unit(s * m + d * y), (12, 3, 23), A if k % 6 else C)


def streets(w):
    def paint(d, i, h):
        return ("street", W.BLUE if (i + h) % 3 else B, (i * 3 + h) % 6 == 0, 0)
    ground(w, lambda d: R, 38, paint)
    for k in range(80):                                           # all of them taken
        d = dot(k, 80, 0.9)
        if min(np.linalg.norm(d - frame(j)[0]) for j in range(N)) * R < 88:
            continue
        f = turned(d, S1 if k % 2 else S2 + UP * 0.1)
        w.part = "taxi"
        w.plate(d * (R + 12), d, f, (22, 13, 46), C)
        w.plate(d * (R + 24), d, f, (19, 11, 23), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    pigeons(w)
    roofs(w)
    washing(w)
    streets(w)
    core(w)
    land.first(w, "person", "pigeon", "loft", "hatch", "hoop", "hat", "tank", "leg", "washing", "window", "roof", "wall", "taxi", "street", "core")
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
    "whole": look(UP * 900 + S1 * 640 + S2 * 300, UP * 160, 104, UP),
    "roofs": look(dot(3, off=0.35) * 800, dot(9) * 690, 104, dot(5)),
    "street": look(W.unit(dot(14) + dot(17)) * 545, W.unit(dot(22) + dot(25)) * 640, 104, dot(17)),
    "hats": look(dot(20, off=0.3) * 830, dot(30) * 660, 104, dot(24)),
    "under": look(W.unit(dot(33) + dot(36)) * 560, dot(36) * 760, 104, UP),
    "far": look(-UP * 620 + S2 * 950, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Girders", "cytoplasm": ("Feather", "even"), "sky": "Whichnumber"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Space", 4), ("LaceBug", "Mass", 4), ("Pteridophora", "Time", 4), ("Caprella", "Charge", 4), ("Peafowl", "Charge", 4))]
HIVES = []
