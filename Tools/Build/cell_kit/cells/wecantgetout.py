"""A market where all of the shops are boats and so are all of the customers, and nobody can get out.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wecantgetout"
SEED = 4044
NAME = "Nobody Can Get Out"
DESCRIPTION = "There are bananas and flowers and hats and hot soup, and they are packed in so tight that you can walk across to the other side. Everybody is paddling. The lady with the soup has not moved since Thursday, and she is doing very well."
ORIGIN = {
    "maker": "a town with no road to it",
    "today": "a street made of water, with everybody in it",
    "needs": "somebody to go backwards first",
}
G0 = 456.0
H = W.frame([0.22, 0.90, 0.38], [0.76, 0.12, 0.64])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z
R = 468.0

def spot(a, lat, r=1.0):
    return ((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)) * r


def fwd(a, lat=0.0):
    d = spot(a, lat)
    return turned(d, np.cross(UP, d))


LANES = (-0.30, -0.10, 0.10, 0.30)


def boat(w, a, lat, k, z):
    d = spot(a, lat)
    f = W.unit(fwd(a, lat) * z + np.cross(d, fwd(a, lat)) * 0.16 * math.sin(2.3 * k))
    s = np.cross(d, f)
    c = d * (R + 5)
    hull = (B, W.BLUE, A, B)[k % 4]
    load = (C, A, C, B)[(k * 3 + 1) % 4]
    load = load if load != hull else C
    Q = lambda x, y, h: c + f * x + s * y + d * h
    for m in (-1, 1):
        w.part = "hull"
        w.plate(Q(0, m * 25, 13), W.unit(s * m - d * 0.45), f, (31, 7, 116), hull)
        for x in (-1, 1):
            w.plate(Q(x * 76, m * 14, 19), W.unit(s * m - d * 0.45 + f * x * 0.55), W.unit(f * x - s * m * 0.45), (31, 7, 46), hull)
    w.plate(Q(0, 0, 3), d, f, (34, 6, 120), W.BLUE)
    kind = k % 5
    if kind == 3:                                                 # an umbrella, and somebody asleep under it
        w.part = "pole"
        w.plate(Q(-18, 0, 62), s, d, (6, 6, 104), W.BLUE)
        for j in range(8):
            b = math.tau * (j + 0.5) / 8
            o = f * math.cos(b) + s * math.sin(b)
            w.part = "brolly"
            w.plate(Q(-18, 0, 112) + o * 41, W.unit(d + o * 0.42), np.cross(d, o), (36, 6, 27), load if j % 2 else W.BLUE)
        w.plate(Q(-18, 0, 123), d, f, (34, 6, 34), load)
    else:                                                         # a heap of one thing
        for h, (n, r) in enumerate(((7, 20), (4, 11), (1, 0))):
            for j in range(n):
                b = math.tau * j / n + h
                w.part = "load"
                w.plate(Q(20 + 1.7 * r * math.cos(b), r * math.sin(b), 17 + 15 * h), W.unit(d + f * 0.3 * math.cos(b) + s * 0.3 * math.sin(b)), W.unit(f + s * math.sin(3 * j)), (17, 15, 17), load)
    w.part = "person"
    q = Q(-54 if kind != 3 else 42, 0, 8)
    person(w, q, d, f, (A, B, C)[(k + 1) % 3], (C, W.BLUE)[k % 2], (2.5 if k % 3 == 0 else 1.2, 1.2), 0.78)
    for j in range(6):                                            # and a hat like a lid
        b = math.tau * j / 6
        o = f * math.cos(b) + s * math.sin(b)
        w.part = "hat"
        w.plate(q + d * 86 + o * 20, W.unit(d + o * 0.55), np.cross(d, o), (18, 5, 17), C if k % 2 else A)


def jam(w):
    for r, lat in enumerate(LANES):
        n = 15
        for i in range(n):
            if r in (1, 2) and i == 4:
                continue
            boat(w, math.tau * (i + 0.5 * (r % 2)) / n, lat, i * 4 + r, 1 if r < 2 else -1)


def soup(w):
    """Noodles, or noodles."""
    a = math.tau * 4.25 / 15
    d = spot(a, 0.0)
    f = fwd(a)
    s = np.cross(d, f)
    c = d * (R + 8)
    for m in (-1, 1):
        w.part = "hull"
        w.plate(c + s * m * 46 + d * 20, W.unit(s * m - d * 0.4), f, (46, 9, 150), C)
    w.plate(c + d * 4, d, f, (72, 8, 150), W.BLUE)
    for j in range(12):
        b = math.tau * j / 12
        o = f * math.cos(b) + s * math.sin(b)
        w.part = "pot"
        w.plate(c + f * 26 + d * 52 + o * 34, W.unit(o - d * 0.2), d, (17, 7, 54), A)
    w.plate(c + f * 26 + d * 72, d, f, (54, 6, 54), C)
    for k in range(22):
        t = k / 22
        b = 2.4 * k
        o = f * math.cos(b) + s * math.sin(b)
        w.part = "steam"
        w.plate(c + f * (26 + 60 * t * t) + d * (96 + 330 * t) + o * (16 + 44 * t), W.unit(o + d * 0.4), W.unit(d + o * 0.5), (26 + 20 * t, 8, 40), W.BLUE if k % 3 else A)
    w.part = "person"
    person(w, c - f * 40 + d * 10, d, f, B, A, (2.3, 1.7), 1.15)


def banks(w):
    """The houses came to look, and stood in it up to the knees."""
    for z in (-1, 1):
        for i in range(17):
            a = math.tau * (i + 0.3 * z) / 17
            d = spot(a, z * 0.60)
            f = fwd(a, z * 0.60)
            s = turned(d, -UP * z)
            c = d * (R + 34)
            hue = (B, A, C, W.BLUE)[(i + (z > 0)) % 4]
            for x in (-46, 46):
                for y in (-34, 34):
                    w.part = "stilt"
                    w.plate(c + f * x + s * y - d * 6, s, d, (9, 9, 66), W.BLUE)
            w.part = "floor"
            w.plate(c + d * 32 + s * 14, d, f, (112, 8, 124), W.BLUE)
            w.part = "wall"
            for m in (-1, 1):
                w.plate(c + d * 68 + f * m * 48 - s * 8, f, s, (62, 7, 68), hue)
                w.plate(c + d * 68 + s * 26 + f * m * 32, s, d, (30, 7, 62), hue)
                w.part = "roof"
                w.plate(c + d * 118 + s * m * 31 - s * 6, W.unit(d + s * m * 0.95), f, (82, 8, 128), C if hue != C else B)
                w.part = "wall"
            w.plate(c + d * 68 - s * 42, s, f, (62, 7, 92), hue)
            if i % 2:
                w.part = "person"
                person(w, c + d * 37 + s * 52 + f * 20, d, s, (C, A)[i % 4 // 2], B, (2.6, 0.8), 0.74)


def bridge(w):
    """Everybody on it is taking the same picture."""
    a = 2.85
    n = 15
    for i in range(n):
        lat = -0.52 + 1.04 * (i + 0.5) / n
        d = spot(a, lat)
        f = fwd(a, lat)
        z = 96 + 74 * math.cos(lat * 2.9)
        w.part = "bridge"
        w.plate(d * (R + z), d, f, (1.04 * (R + 150) / n * 1.0, 11, 92), C if i % 2 else W.BLUE)
        for m in (-1, 1):
            w.plate(d * (R + z + 27) + f * m * 44, f, d, (9, 7, 40), A)
        if i in (3, 5, 7, 9, 11):
            w.part = "person"
            person(w, d * (R + z + 6) - f * 24, d, -f, (B, A, C)[i % 3], (A, C)[i % 2], (1.9, 1.9), 0.78)
        if i in (2, 12):
            for m in (-1, 1):
                for j in range(3):
                    w.part = "stilt"
                    w.plate(d * (R + (z - 8) * (j + 0.5) / 3) + f * m * 34, f, d, (15, 15, (z - 8) / 3 * 0.95), B)


def water(w):
    def paint(d, i, h):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        if abs(y) < 0.74:
            return ("water", W.BLUE if (i + h) % 4 else A, False, 0)
        return ("green", B if (i + h) % 3 else W.BLUE, (i * 2 + h) % 2 == 0, 0)
    ground(w, lambda d: R - 5, 38, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    soup(w)
    jam(w)
    bridge(w)
    banks(w)
    water(w)
    core(w)
    air.fill(w, "pumpkin", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "person", "hat", "pot", "load", "pole", "brolly", "steam", "hull", "bridge", "roof", "wall", "floor", "stilt", "water", "green", "core")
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
    "whole": look(spot(0.9, 0.52, 1180), UP * 20, 104, UP),
    "jam": look(spot(1.05, 0.0, 575), spot(1.7, 0.0, 510), 104, spot(1.3, 0.0)),
    "soup": look(spot(math.tau * 4.25 / 15 - 0.34, 0.16, 640), spot(math.tau * 4.25 / 15 + 0.05, 0.0, 580), 104, spot(1.6, 0.0)),
    "over": look(spot(3.8, 0.20, 790), spot(3.1, 0.0, 520), 104, spot(3.4, 0.0)),
    "bank": look(spot(4.4, 0.40, 545), spot(5.1, 0.52, 560), 104, spot(4.8, 0.4)),
    "far": look(-spot(0.9, 0.40, 1180), UP * 0, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Krakenattack", "cytoplasm": ("Stiffbreeze", "clumps"), "sky": "Dawn"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("TreeFrog", "Mass", 4), ("Mudskipper", "Time", 4), ("Triturus", "Space", 4), ("Tadpole", "Charge", 4), ("Chelodina", "Charge", 4))]
HIVES = []
