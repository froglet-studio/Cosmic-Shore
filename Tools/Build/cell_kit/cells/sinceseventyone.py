"""Nets stood up along the ridges of a dry mountain, to comb the water out of a cloud that comes through every morning.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sinceseventyone"
SEED = 3898
NAME = "It Has Not Rained Since 1971"
DESCRIPTION = "It does not rain here. There was some in 1971, and people still talk about it. But the sea is only over there, and every morning a cloud gets up off it and walks through, and walks out the other side, and never leaves a drop. So they put up nets. It is only the sort of net that you would put over strawberries. The cloud goes through the holes and leaves its water on the string, and it runs down into a gutter, and down a pipe, and into a tank, and then there are tomatoes. The cloud has a neat square hole in it after each one. Nobody thinks that it has noticed. The beetle worked this out first, by standing on his head."
ORIGIN = {
    "maker": "a cold sea and a hot hill",
    "today": "a garden that is watered by nothing",
    "needs": "somebody to wipe the gutters",
}
G0 = 456.0
H = W.frame([0.21, 0.95, -0.21], [-0.94, 0.26, 0.22])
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


FOG = 700.0                                                       # how high it comes through


def rise(d):
    q, t = math.atan2(d @ Z, d @ X), math.asin(max(-1, min(1, d @ Y)))
    folds = abs(math.sin(1.5 * q + 0.7 * math.sin(2 * t + 1) + 0.4 * t))
    return 480 + 165 * folds ** 1.3 * math.cos(t) ** 0.7 + 14 * math.sin(7 * q + 3 * t) * math.sin(5 * t)


def crest(k, t):
    """The top of ridge k at height t."""
    return (math.pi * (k + 0.5) - 0.7 * math.sin(2 * t + 1) - 0.4 * t) / 1.5


def mountain(w):
    def paint(d, i, h):
        r = rise(d)
        k = (r - 480) / 26
        if k < 0.6:
            return ("garden", A if h % 2 else W.BLUE, i % 2 == 0, 0)
        return ("rock", B if math.floor(k) % 3 == 1 else W.BLUE, i % 6 == 0, 0)
    ground(w, rise, 50, paint)


def rope(w, a, b, n, hue, fat=6, drop=0.0):
    pts = [a + (b - a) * i / n - W.unit(a) * drop * math.sin(math.pi * i / n) for i in range(n + 1)]
    for x, y in zip(pts, pts[1:]):
        t = W.unit(y - x)
        w.plate((x + y) / 2, W.tangent_pair(t)[0], t, (fat, fat, np.linalg.norm(y - x) * 0.96), hue)


NETS = [(k, t) for k in range(3) for t in (-0.78, -0.40, -0.02, 0.36, 0.74)]


def net(k, t):
    d = dirn(crest(k, t), t)
    c, u, f, s = set_up(d, rise(d) + 4, frame(crest(k, t))[1])
    return c, u, f, s


def nets(w):
    for j, (k, t) in enumerate(NETS):
        c, u, f, s = net(k, t)
        hue = (B, C, B)[k]
        wide, high, foot = 88, 104, 44
        w.part = "post"
        for z in (-1, 1):
            w.plate(c + s * z * (wide + 6) + u * (foot + high) / 2, f, u, (12, 12, foot + high + 26), hue)
            for y in (-1, 1):
                rope(w, c + s * z * (wide + 8) + u * (foot + high), c + s * z * (wide + 50) + f * y * 76 - u * 14, 4, W.BLUE, 4)
        w.part = "net"
        n, m = 12, 9
        for a in range(n + 1):
            x = -1 + 2 * a / n
            belly = 16 * (1 - x * x)
            for b in range(m):
                w.plate(c + s * x * wide + u * (foot + high * (b + 0.5) / m) + f * belly * math.sin(math.pi * (b + 0.5) / m), f, u, (3.5, 3, high / m * 0.8), W.BLUE)
        for b in range(m + 1):
            for a in range(n):
                x = -1 + 2 * (a + 0.5) / n
                w.plate(c + s * x * wide + u * (foot + high * b / m) + f * 16 * (1 - x * x) * math.sin(math.pi * b / m), f, s, (3.5, 3, 2 * wide / n * 0.72), hue if b in (0, m) else W.BLUE)
        w.part = "drop"
        for a in range(9):
            x = -0.88 + 0.22 * a
            w.plate(c + s * x * wide + u * (foot - 9 - 5 * (a % 3)), f, u, (5, 5, 11), A)
        w.part = "gutter"
        for y in (-1, 1):
            w.plate(c + u * 20 + f * y * 8, W.unit(f * y - u * 0.8), s, (16, 5, 2 * wide + 24), A)


def pipes(w):
    """Down from every net to the tank at the bottom, along the fall of the hill."""
    for j, (k, t) in enumerate(NETS):
        q0 = crest(k, t)
        q1 = q0 + math.pi / 3 * 0.86
        n = 17
        ps = []
        for i in range(n + 1):
            q = q0 + (q1 - q0) * (0.07 + 0.93 * i / n)
            d = dirn(q, t * (1 - 0.35 * i / n))
            ps.append(d * (rise(d) + 13))
        w.part = "pipe"
        for a, b in zip(ps, ps[1:]):
            v = W.unit(b - a)
            w.plate((a + b) / 2, W.unit((a + b) - v * ((a + b) @ v)), v, (11, 11, np.linalg.norm(b - a) * 0.95), A)


def tanks(w):
    for k in range(3):
        for t in (-0.42, 0.10, 0.52):
            q = crest(k, t / 0.72) + math.pi / 3 * 0.98
            d = dirn(q, t)
            c, u, f, s = set_up(d, rise(d), frame(q)[1])
            hue = (C, B, C)[k]
            w.part = "tank"
            for h in range(3):
                for j in range(12):
                    a = math.tau * (j + 0.5 * (h % 2)) / 12
                    e = f * math.cos(a) + s * math.sin(a)
                    w.plate(c + e * 44 + u * (14 + 24 * h), e, np.cross(u, e), (23, 8, 22), hue if h % 2 == 0 else W.BLUE)
            w.plate(c + u * 62, u, f, (56, 6, 56), A)
            for i in range(9):                                    # and then there are tomatoes
                e = f * (82 + 34 * (i // 3)) + s * (i % 3 - 1) * 40
                p = W.unit(c + e)
                p = p * (rise(p) + 6)
                w.part = "tomato"
                w.plate(p + u * 24, s, u, (6, 6, 48), W.BLUE)
                for j in range(3):
                    w.plate(p + u * (18 + 15 * j) + (s if j % 2 else -s) * 11, u, f, (14, 13, 14), C if hue is not C else B)
            w.part = "people"
            p = W.unit(c - f * 86)
            person(w, p * (rise(p) + 6), p, f, (A, C, B)[k], C, (1.4, 0.4), 0.9)


def cloud(w):
    """It comes through in long rolls, and has a square hole in it wherever it met a net."""
    N = [net(k, t) for k, t in NETS]
    for roll in range(13):
        t0 = -1.0 + 2.0 * roll / 12
        n = 84
        for i in range(n):
            q = math.tau * i / n
            t = t0 + 0.07 * math.sin(3 * q + roll)
            wave = math.sin(2 * q + 0.8 * roll) + 0.6 * math.sin(5 * q - 1.3 * roll)
            if wave < -0.35:
                continue
            d = dirn(q, t)
            r = FOG + 46 + 34 * math.sin(4 * q + 1.7 * roll) + 24 * (roll % 2)
            if r < rise(d) + 46:
                continue
            p = d * r
            near = [(p - c) @ f for c, u, f, s in N if abs((p - c) @ s) < 118 and -40 < (p - c) @ u < 230 and -70 < (p - c) @ f < 250]
            if near:                                              # that is the hole
                continue
            s = frame(q)[1]
            w.part = "cloud"
            w.plate(p, W.unit(d + Y * 0.5 * math.sin(7 * q + roll)), s, (34 + 13 * wave, 11, math.tau * r * math.cos(t) / n * 0.94), W.BLUE if roll % 3 else A)


def beetle(w):
    d = dirn(crest(1, 0.17), 0.17)
    c, u, f, s = set_up(d, rise(d) + 2, frame(crest(1, 0.17))[1])
    b = W.unit(-f * 0.75 + u * 0.66)                              # his back end is up in the air
    n = np.cross(s, b)
    n = n if n @ u > 0 else -n
    m = c + u * 60 - f * 14
    w.part = "beetle"
    for z in (-1, 1):
        for h in range(4):
            w.plate(m + b * (h * 24 - 20) + s * z * (19 - 3 * abs(h - 1)) + n * 14, W.unit(n + s * z * 0.6), b, (34 - 6 * abs(h - 1), 9, 23), B)
    w.plate(m - b * 56, n, b, (38, 24, 24), C)
    for z in (-1, 1):
        for h in range(3):
            v = W.unit(s * z - u * (0.75 - 0.2 * h) + f * (0.5 - 0.5 * h))
            w.plate(m + b * (h * 26 - 42) + s * z * 26 + v * 26, f, v, (7, 7, 52), C)
    w.part = "drop"
    w.plate(m - b * 34 + n * 32, n, b, (13, 13, 17), A)
    w.plate(m + b * 14 + n * 36, n, b, (10, 10, 13), A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    nets(w)
    beetle(w)
    pipes(w)
    tanks(w)
    cloud(w)
    mountain(w)
    core(w)
    air.fill(w, "drop", "washing", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="leaf")
    land.first(w, "beetle", "people", "drop", "tomato", "tank", "gutter", "post", "net", "pipe", "cloud", "garden", "rock", "core")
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
    "whole": look(eye(0.9, 960, 430), Y * 20, 106, Y),
    "row": look(dirn(crest(0, 0.0) + 0.42, -0.62) * 850, dirn(crest(0, 0.3), 0.3) * 720, 104, dirn(crest(0, 0), 0)),
    "net": look(net(0, -0.02)[0] - net(0, -0.02)[2] * 190 + net(0, -0.02)[1] * 95, net(0, -0.02)[0] + net(0, -0.02)[1] * 85, 98, net(0, -0.02)[1]),
    "tank": look(dirn(crest(1, 0.14) + 1.42, -0.12) * 700, dirn(crest(1, 0.14) + 1.0, 0.12) * 540, 102, dirn(crest(1, 0.1) + 1.2, 0)),
    "beetle": look(dirn(crest(1, 0.17) + 0.30, 0.36) * 770, dirn(crest(1, 0.17), 0.17) * 680, 88, dirn(crest(1, 0.17), 0.17)),
    "under": look(dirn(crest(2, 0.0) + 0.9, 0.5) * 560, dirn(crest(2, 0.0) + 0.1, 0.0) * 720, 106, dirn(crest(2, 0.0) + 0.6, 0.3)),
}
PARTS = {"nucleus": "Peaks", "membrane": "Netting", "cytoplasm": ("Billygoat", "layers"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Time", 4), ("Spoonwing", "Mass", 4), ("Archaeopteryx", "Charge", 4), ("Colugo", "Space", 4), ("Nyctosaurus", "Charge", 4))]
HIVES = []
