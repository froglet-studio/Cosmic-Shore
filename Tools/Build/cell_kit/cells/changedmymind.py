"""Somebody at the bottom of a bungee jump, under a very high bridge over a gorge, on a very long piece of elastic.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "changedmymind"
SEED = 4080
NAME = "I Have Changed My Mind"
DESCRIPTION = "It is about now that you remember who tied the knot."
ORIGIN = {
    "maker": "a river that had plenty of time",
    "today": "a bridge, a van, and a very long piece of elastic",
    "needs": "somebody who was fine until just now",
}
G0 = 456.0
H = W.frame([0.22, 0.93, 0.30], [0.88, 0.03, -0.47])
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


UP = Y                                                            # the gorge goes right round, along S1
S1, S2 = X, Z
LOW, TOP = 446.0, 792.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def mid(t):
    return 0.10 * math.sin(3 * t) + 0.05 * math.sin(7 * t + 1)


def half(t, z):
    """Half the width of it, in units, z of the way up. It goes up in steps, because some of the rock is harder."""
    return 70 + 112 * z ** 0.8 + 15 * math.sin(4 * t + 5 * z) + 9 * (round(z * 8) % 2)


def edge(t, m, z):
    r = LOW + (TOP - LOW) * z
    return at(t, mid(t) + m * half(t, z) / r, r)


def walls(w):
    n, H = 66, 8
    for i in range(n):
        t0, t1 = math.tau * i / n, math.tau * (i + 1) / n
        t = (t0 + t1) / 2
        for m in (-1, 1):
            for h in range(H):
                a, b = edge(t0, m, (h + 0.5) / H), edge(t1, m, (h + 0.5) / H)
                c = (a + b) / 2 + W.unit(a) * 3 * math.sin(3 * i + h)
                v = W.unit(b - a)
                u = W.unit(c)
                o = np.cross(v, u) * 1.0
                o = o if o @ (at(t, mid(t)) - u) > 0 else -o
                w.part = "wall"
                w.plate(c, W.unit(o + u * 0.10 * math.sin(2 * i + h)), v, ((TOP - LOW) / H * 0.94, 12, np.linalg.norm(b - a) * 0.95), (C, W.BLUE, B, C, W.BLUE, C, B, W.BLUE)[h])
                if h in (2, 5) and (i * 3 + h + m) % 4 == 0:      # goats like it here
                    p = c + o * 20 + u * 26
                    w.part = "ledge"
                    w.plate(p - u * 8, u, v, (32, 9, 52), W.BLUE)
                    w.part = "goat"
                    w.plate(p + u * 18, u, v, (13, 14, 30), A)
                    w.plate(p + u * 31 + v * 17, u, W.unit(v - u * 0.3), (9, 10, 16), A)
                    for x in (-1, 1):
                        w.plate(p + u * 6 + v * 9 * x, v, u, (9, 5, 12), A)
                    w.plate(p + u * 42 + v * 13, v, W.unit(u - v * 0.7), (7, 4, 16), C)


def river(w):
    n = 78
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        d = at(t, mid(t))
        f = turned(d, at(t + 0.02, mid(t + 0.02)) - d)
        s = np.cross(d, f)
        for x in range(-1, 2):
            z = LOW - 8 + 5 * math.sin(2.2 * i + 2 * x)
            w.part = "river"
            w.plate(d * z + s * x * 44, W.unit(d + f * 0.12 * math.cos(2.2 * i + 2 * x)), f, (41, 9, math.tau * LOW / n * 0.93), A if (i + x) % 4 else W.BLUE)
        if i % 5 == 0:
            w.part = "boulder"
            w.plate(d * (LOW + 12) + s * 40 * math.sin(i), W.unit(d + s * math.sin(2 * i)), f, (28, 26, 34), B)


def jumper(w):
    """Upside down, with both arms out, exactly like on the leaflet."""
    d = at(0.0, mid(0.0))
    f = turned(d, at(0.02, mid(0.02)) - d)
    s = np.cross(d, f)
    p = d * (LOW + 128)
    w.part = "jumper"
    K = 1.05
    for m in (-1, 1):
        w.plate(p + s * m * 7 * K - d * 22 * K, f, d, (12 * K, 13 * K, 42 * K), W.BLUE)
        v = W.unit(s * m - d * 0.55 + f * 0.2)
        w.plate(p - d * 62 * K + s * m * 14 * K + v * 24 * K, f, v, (11 * K, 10 * K, 50 * K), C)
        w.plate(p + s * m * 7 * K + d * 2, f, d, (13 * K, 20 * K, 9 * K), A)
    w.plate(p - d * 58 * K, f, d, (30 * K, 18 * K, 40 * K), C)
    w.plate(p - d * 90 * K, f, d, (19 * K, 19 * K, 21 * K), W.BLUE)
    for j in range(4):
        w.plate(p - d * 106 * K + s * (j - 1.5) * 6, f, W.unit(-d + s * (j - 1.5) * 0.3), (5, 5, 18), B)
    a, b = p + d * 12, d * (TOP + 26)
    n = 34                                                        # it is a good deal thinner than it was
    for i in range(n):
        q = (i + 0.5) / n
        g = 2.4 * i
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "elastic"
        w.plate(a + (b - a) * q + o * 5, o, W.unit(d + np.cross(d, o) * 0.8), (7, 6, 13), C if i % 3 else A)


def bridge(w):
    d0 = at(0.0, mid(0.0))
    f = turned(d0, at(0.02, mid(0.02)) - d0)
    s = np.cross(d0, f)
    z = TOP + 32
    for x in range(-7, 8):
        c = d0 * z + s * x * 38
        w.part = "deck"
        w.plate(c, d0, s, (74, 9, 36), W.BLUE if x % 2 else A)
        for m in (-1, 1):
            w.part = "rail"
            w.plate(c + f * m * 38 + d0 * 31, f, s, (6, 6, 36), C)
            w.plate(c + f * m * 38 + d0 * 17, f, d0, (6, 6, 24), C)
        if abs(x) < 6:                                            # one arch, and it does not look like enough
            for m in (-1, 1):
                y0, y1 = 150 * ((x - 0.5) / 5.5) ** 2, 150 * ((x + 0.5) / 5.5) ** 2
                p, q = d0 * (z - 26 - y0) + s * (x - 0.5) * 38, d0 * (z - 26 - y1) + s * (x + 0.5) * 38
                v = W.unit(q - p)
                w.part = "arch"
                w.plate((p + q) / 2 + f * m * 28, np.cross(v, f), v, (13, 13, np.linalg.norm(q - p) * 0.95), B)
                if abs(x) > 1:
                    w.plate(d0 * (z - 14 - (y0 + y1) / 4) + s * x * 38 + f * m * 28, f, d0, (8, 8, (y0 + y1) / 2), B)
    for k, x in enumerate((-190, -140, -96, -52, 60, 108)):       # the ones who are next have gone quiet
        w.part = "person"
        person(w, d0 * (z + 6) + s * x + f * (16 if k % 2 else -4), d0, f if k < 4 else -f, (A, C, B)[k % 3], (B, A, C)[k % 3], ((0.6, 0.6), (1.2, 2.2), (0.5, 0.5))[k % 3], 0.84)
    c = d0 * (z + 6) + s * 205
    w.part = "van"
    w.plate(c + d0 * 38, d0, s, (52, 52, 100), W.BLUE)
    w.plate(c + d0 * 38 - f * 29, f, s, (30, 5, 70), C)
    for x in (-1, 1):
        w.plate(c + d0 * 10 + s * x * 32, d0, f, (24, 22, 58), B)


def raft(w):
    for k in range(3):                                            # they were told that it would be peaceful
        t = 0.17 + math.tau * k / 3
        d = at(t, mid(t))
        f = turned(d, at(t - 0.02, mid(t - 0.02)) - d)
        s = np.cross(d, f)
        c = d * (LOW + 8)
        w.part = "raft"
        for m in (-1, 1):
            w.plate(c + s * m * 32 + d * 6, d, f, (20, 20, 118), C)
            w.plate(c + f * m * 66 + d * 10, d, s, (20, 20, 46), C)
        w.plate(c + d * 2, d, f, (42, 6, 108), W.BLUE)
        for j in range(4):
            w.part = "person"
            person(w, c + f * (34 - 44 * (j // 2)) + s * (15 if j % 2 else -15) + d * 4, d, f, (B, A)[j % 2], C, (2.6, 1.4) if j == 1 else (1.4, 1.1), 0.62)


def top(w):
    def paint(d, i, h):
        t, y = away(d)
        q = abs(y - mid(t))
        if q < 0.275:
            return None
        return ("top", (W.BLUE, B, W.BLUE, C, W.BLUE)[(h // 2) % 5], (i * 3 + h) % 5 == 0, 0)
    ground(w, lambda d: TOP - 8, 52, paint)
    for k in range(64):
        z = 1 - 2 * (k + 0.5) / 64
        b = 2.399963 * k
        d = S2 * z + (UP * math.cos(b) + S1 * math.sin(b)) * math.sqrt(1 - z * z)
        t, y = away(d)
        if abs(y - mid(t)) < 0.36 or (abs(t) < 0.3 and abs(y) < 0.5):
            continue
        f = turned(d, UP + S1 * 0.1)
        s = np.cross(d, f)
        c = d * (TOP - 3)                                         # a cactus, with its hands up
        w.part = "cactus"
        for j in range(3):
            w.plate(c + d * (18 + 34 * j), f, d, (22, 22, 32), A)
        for m in (-1, 1):
            w.plate(c + s * m * 20 + d * (42 + 12 * m), d, s, (12, 12, 20), A)
            w.plate(c + s * m * 32 + d * (64 + 12 * m), f, d, (12, 12, 36), A)
        w.plate(c + d * 107, d, f, (13, 8, 13), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    jumper(w)
    bridge(w)
    raft(w)
    river(w)
    walls(w)
    top(w)
    core(w)
    land.first(w, "person", "jumper", "elastic", "goat", "raft", "van", "rail", "deck", "arch", "ledge", "boulder", "river", "wall", "cactus", "top", "core")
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
    "whole": look(at(0.42, 0.30, 1130), at(0.0, 0.0, 700), 104, at(0.2)),
    "jump": look(at(0.30, mid(0.30), 560), at(0.0, mid(0.0), 640), 104, at(0.1)),
    "down": look(at(0.0, mid(0.0), 905) + S1 * 70, at(0.0, mid(0.0), 460), 104, S1),
    "gorge": look(at(1.3, mid(1.3), 610), at(1.75, mid(1.75), 560), 104, at(1.5)),
    "up": look(at(-0.02, mid(-0.02), 478) - S1 * 50, at(0.0, mid(0.0), 800), 104, S2),
    "far": look(-UP * 700 - S2 * 900, UP * 0, 104, S1),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Puzzle", "cytoplasm": ("Overthebar", "layers"), "sky": "Joeys"}
FLORA = [
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mudskipper", "Charge", 4), ("Carassius", "Time", 4), ("Hydrochoerus", "Space", 4), ("Paddlefish", "Mass", 4), ("Betta", "Time", 4))]
HIVES = []
