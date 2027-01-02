"""A whole city's washing in rows of stone tubs in the open air, beaten, wrung out and hung up by colour.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "laundryriver"
SEED = 3991
NAME = "It Went In With a Red Sock"
DESCRIPTION = "The washing of the whole city comes here, and it is beaten on a stone and hung out by colour, and they have never lost a shirt. That one is yours. It is pink now."
ORIGIN = {
    "maker": "a stone, a tub, and somebody's arm",
    "today": "your shirt, and everybody's",
    "needs": "a warm afternoon",
}
G0 = 456.0
H = W.frame([0.96, -0.16, 0.22], [0.18, 0.98, -0.05])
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


def rise(d):
    return 466 + 3 * math.sin(5 * (d @ X)) * math.sin(5 * (d @ Z))


TUBS = (-0.18, 0.18)
RUNS = ((0.52, 9), (0.74, 8), (0.98, 6), (-0.52, 9), (-0.74, 8), (-0.98, 6))


def tub(w, d, f, k):
    """One each. It was his father's, and his before that. You can not just stand in one."""
    s = np.cross(d, f)
    c = d * (rise(d) + 5)
    for z in (-1, 1):
        w.part = "tub"
        w.plate(c + s * z * 46 + d * 22, s, f, (46, 13, 92), A)
        w.plate(c + f * z * 46 + d * 22, f, s, (46, 13, 78), A)
    w.part = "suds"
    w.plate(c + d * 31 + f * 19, d, s, (33, 9, 76), W.BLUE)
    p = c - f * 21 + d * 6
    w.part = "people"
    person(w, p, W.unit(d + f * 0.12), f, (B, W.BLUE, C)[k % 3], (C, B, A)[k % 3], ((2.7, 2.7), (1.1, 1.1), (2.0, 2.0))[k % 3], 1.0)
    w.part = "beaten"
    if k % 3 == 0:                                                # up
        for j in range(3):
            w.plate(p + d * (118 + 22 * j) - f * (4 + 22 * j) + f * 24, W.unit(f + d * 0.5), W.unit(d - f * 0.8), (25 + 6 * j, 6, 32), C)
    elif k % 3 == 1:                                              # and down
        for j in range(3):
            w.plate(p + d * (56 - 3 * j) + f * (46 + 25 * j), W.unit(d + f * 0.2), f, (25 + 6 * j, 6, 27), B)
    for j in range(4):                                            # it goes everywhere
        a = 1.7 * j + k
        w.part = "splash"
        w.plate(c + d * (48 + 17 * (j % 2)) + (f * math.cos(a) + s * math.sin(a)) * (30 + 6 * j), W.unit(f + s * math.sin(a)), W.unit(d + f * math.cos(a) * 0.6 + s * math.sin(a) * 0.6), (6, 5, 17), W.BLUE)


def tubs(w):
    for r, t in enumerate(TUBS):
        for k in range(26):
            d = dirn(math.tau * (k + 0.5 * r) / 26, t)
            tub(w, d, turned(d, Y * (1 if t < 0 else -1)), k + r)


def shirt(w, c, d, v, hue):
    """v along the line, d up."""
    n = np.cross(d, v)
    w.plate(c - d * 27, n, d, (34, 5, 47), hue)
    for z in (-1, 1):
        w.plate(c - d * 21 + v * z * 27, n, W.unit(-d + v * z * 0.45), (13, 5, 31), hue)


def lines(w):
    """They hang it up by colour. It is so that they can see which one is yours, from there."""
    for r, (t, n) in enumerate(RUNS):
        hue = (A, C, B)[r % 3]
        m = 5 * n
        for h, R in enumerate((590, 700)):
            for k in range(m):
                q = math.tau * (k + 0.5) / m
                d = dirn(q, t)
                v = W.unit(np.cross(Y, d)) * (1 if t > 0 else -1)
                sag = 9 * math.cos(math.tau * (k + 0.5) / 5)
                L = math.tau * R * math.cos(t) / m
                w.part = "line"
                w.plate(d * (R + sag), d, v, (5, 5, L * 0.96), W.BLUE)
                if (k * 7 + h + r) % 11 == 0:
                    continue
                w.part = "wash"
                white = h == 1 and r % 3 == 1
                col = W.BLUE if white else hue
                if white and k == 11:
                    col = C                                       # that is yours
                if (r + h) % 2:
                    shirt(w, d * (R + sag - 4), d, v, col)
                else:
                    long = 62 + 14 * math.sin(2.1 * k)
                    lean = 0.18 * math.sin(1.3 * k)
                    w.plate(d * (R + sag - 4 - long / 2), W.unit(np.cross(d, v) + d * lean), W.unit(d - np.cross(d, v) * lean), (min(L * 0.84, 62), 5, long), col)
        for k in range(n):
            d = dirn(math.tau * k / n, t)
            for j in range(4):
                w.part = "post"
                w.plate(d * (497 + 58 * j), Y - d * (Y @ d), d, (12, 12, 55), B if hue != B else A)


def boiler(w):
    """And that is for the ones who said that it was only a bit of gravy."""
    for z in (-1, 1):
        d = Y * z
        x, y = W.tangent_pair(d)
        c = d * (rise(d) + 3)
        for h in range(4):
            R = (74, 84, 80, 66)[h]
            for i in range(12):
                a = math.tau * (i + 0.5 * (h % 2)) / 12
                o = x * math.cos(a) + y * math.sin(a)
                w.part = "copper"
                w.plate(c + o * R + d * (44 + 38 * h), W.unit(o + d * (-0.25, 0, 0.2, 0.5)[h]), d, (math.tau * R / 12 * 0.93, 11, 37), C)
                if h == 0:
                    w.part = "flame"
                    w.plate(c + o * 46 + d * 15, o, W.unit(d + np.cross(d, o) * 0.3), (15, 7, 29), B)
        for i in range(16):
            a = 2.4 * i
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "steam"
            w.plate(c + d * (212 + 21 * i) + o * (20 + 4.5 * i), np.cross(d, o), W.unit(d + o * 0.5), (23 + 1.6 * i, 6, 42), W.BLUE if i % 3 else A)
        for i in range(3):
            a = math.tau * i / 3
            o = x * math.cos(a) + y * math.sin(a)
            p = W.unit(d * 470 + o * 148)
            w.part = "people"
            person(w, p * (rise(p) + 4), p, turned(p, -o), (A, B, W.BLUE)[i], C, (2.2, 2.2), 1.1)
            w.part = "pole"
            bar(w, p * (rise(p) + 92) - o * 34, c + d * 214 + o * 22, 3, 8, B)


def bundles(w):
    for i, d in enumerate(W.fibonacci(150)):
        t = abs(math.asin(max(-1.0, min(1.0, float(d @ Y)))))
        if t < 0.32 or t > 1.18:
            continue
        if i % 3 == 0:
            w.sow(d * (rise(d) + 7), d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
        elif i % 3 == 1:
            x, y = W.tangent_pair(d)
            hue = (A, B, C)[i // 3 % 3]
            for j in range(5):
                o = x * math.cos(math.tau * j / 5) + y * math.sin(math.tau * j / 5)
                w.part = "bundle"
                w.plate(d * (rise(d) + 21) + o * 20, W.unit(o + d * 0.2), d, (25, 13, 32), hue)
            w.plate(d * (rise(d) + 45), d, x, (31, 15, 31), W.BLUE)


def street(w):
    def paint(d, i, h):
        t = abs(math.asin(max(-1.0, min(1.0, float(d @ Y)))))
        if t < 0.07:
            return ("river", W.BLUE, False, 0)
        return ("street", B if (i + h) % 4 == 0 else (A if (i + h) % 4 == 2 and t < 0.34 else W.BLUE), False, 0)
    ground(w, rise, 30, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    tubs(w)
    lines(w)
    boiler(w)
    bundles(w)
    street(w)
    core(w)
    air.fill(w, "sock", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "beaten", "splash", "suds", "tub", "line", "wash", "post", "flame", "copper", "steam", "pole", "bundle", "river", "street", "core")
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
    "whole": look(X * 760 + Y * 640 - Z * 560, Y * 0, 106, Y),
    "lane": look(dirn(0.2, 0.0) * 600, dirn(0.8, 0.0) * 540, 108, dirn(0.5, 0)),
    "lines": look(dirn(1.6, 0.62) * 650, dirn(2.3, 0.64) * 640, 108, dirn(1.9, 0.63)),
    "boiler": look(Y * 860 + X * 380, Y * 620, 102, Y),
    "up": look(dirn(4.0, 0.36) * 500, dirn(4.2, 0.70) * 740, 110, dirn(4.1, 0.4)),
    "far": look(-X * 860 - Y * 520 + Z * 380, Y * 0, 108, Y),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Washing", "cytoplasm": ("Laundry", "even"), "sky": "Allofithis"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ailurus", "Charge", 4), ("Poodle", "Mass", 4), ("Lampris", "Time", 4), ("Pseudobiceros", "Space", 4), ("Peafowl", "Time", 4))]
HIVES = []
