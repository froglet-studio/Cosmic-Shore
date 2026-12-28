"""Strips of cloth as long as a street, spread out to dry all along the bank of a wide river.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itwillbedrybyfour"
SEED = 4217
NAME = "It Will Be Dry by Four"
DESCRIPTION = "Strips of cloth as long as a street, spread out to dry all along the bank of a wide river. They wash them in the shallows, and then two people take an end each and walk away from each other. There are hundreds, all different, side by side, so that from up here it looks as if somebody has been trying out colours. The goats have been told not to walk on the yellow ones."
ORIGIN = {
    "maker": "a wide river, and somebody with a lot of colours",
    "today": "the wind",
    "needs": "two people, one at each end",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def mid(t):
    # it does not go straight. Rivers don't
    return 96 * math.sin(2 * t + 0.6)


def off(d):
    t = math.atan2(d @ F, d @ UP)
    return math.asin(max(-1.0, min(1.0, d @ S))) * R - mid(t)


def rise(d):
    z = abs(off(d))
    if z < 74:
        return R - 3
    return R + 5 + min(1.0, (z - 74) / 330) * 70 + 9 * math.sin(6 * d @ F) * (z > 300)


def person_at(w, d, look_at, n, arms, k):
    person(w, d * (rise(d) + 2), d, turned(d, look_at), (C, B, A)[n % 3], (A, C, B)[n % 3], arms, k)


def strips(w):
    # hundreds, all different
    for m in (-1, 1):
        for i in range(52):
            t = math.tau * (i + 0.25 * (m > 0)) / 52
            n = i + 17 * (m > 0)
            if math.cos(t) > 0.62 and 0 < (i % 13) < 0:
                continue
            col = (C, B, A)[(n * 5 + n // 3) % 3]
            for j in range(9):
                z = mid(t) + m * (104 + 37 * j)
                d = W.unit(run(t, z))
                e = W.unit(run(t, z + m * 6))
                v = W.unit(e * rise(e) - d * rise(d))
                s = W.unit(np.cross(d, v))
                w.part = "cloth"
                lift = 13 + (5 * math.sin(1.7 * j + n) if n % 4 == 0 else 0)
                w.plate(d * (rise(d) + lift), W.unit(np.cross(v, s) * (1 if np.cross(v, s) @ d > 0 else -1)), v, (41, 6, 35.5), W.BLUE if j in ((0, 8), (2, 5), (4,), ())[n % 4] else col)


def flying(w):
    # two people take an end each and walk away from each other
    for q, (t, y, col, span) in enumerate(((0.0, 250, C, 350), (-0.34, 178, A, 300), (0.36, 200, B, 310), (-0.72, 150, C, 270), (0.78, 160, A, 280))):
        a, b = W.unit(run(t - 0.05, mid(t) - span)), W.unit(run(t + 0.05, mid(t) + span))
        p, r = a * (rise(a) + 76), b * (rise(b) + 76)
        up = W.unit(p + r)
        n = 20
        pts = []
        for i in range(n + 1):
            g = i / n
            pts.append(p + (r - p) * g + up * (y * math.sin(math.pi * g) + 26 * math.sin(3 * math.tau * g + q) * math.sin(math.pi * g)))
        for i in range(n):
            c, v = (pts[i] + pts[i + 1]) / 2, pts[i + 1] - pts[i]
            f = W.unit(np.cross(up, W.unit(v)))
            f = W.unit(f + up * 0.35 * math.sin(2 * math.tau * i / n + q))
            f = W.unit(f - W.unit(v) * (f @ W.unit(v)))
            for j in range(3):
                w.part = "silk"
                w.plate(c + f * (j - 1) * 30, np.cross(W.unit(v), f), W.unit(v), (28.5, 7, np.linalg.norm(v) * 0.97), col if j == 1 or i % 5 else W.BLUE)
        for e, g in ((a, b), (b, a)):
            person_at(w, e, e - g, q, (1.9, 1.9), 0.9)


def frames(w):
    # and some of them they hang up
    for q, (t, m) in enumerate(((1.42, 1), (1.62, -1), (2.35, 1), (2.75, -1), (3.55, 1), (3.95, -1), (4.75, 1), (5.05, -1))):
        for k in range(2):
            o = run(t + 0.24 * k, mid(t) + m * 285)
            d = W.unit(o)
            f = turned(d, F * math.cos(t) - UP * math.sin(t))
            s = np.cross(d, f)
            c = d * (rise(d) - 4)
            w.part = "pole"
            for x in (-78, 0, 78):
                for h in range(3):
                    w.plate(c + s * x + d * (36 + 70 * h), s, d, (9, 9, 68), C if h % 2 else W.BLUE)
            w.plate(c + d * 212, d, s, (9, 9, 190), C)
            w.part = "hung"
            for x in range(4):
                col = (A, B, C, A, B)[(x + q + k) % 5]
                for h in range(5):
                    w.plate(c + s * (x - 1.5) * 41 + d * (192 - 36 * h) + f * (9 + 13 * math.sin(0.9 * h + x)), W.unit(f + d * 0.35 * math.cos(0.9 * h + x)), d, (37, 6, 37), col if h != 3 else W.BLUE)


def shallows(w):
    for i in range(26):
        t = math.tau * (i + 0.4) / 26
        m = 1 if i % 2 else -1
        d = W.unit(run(t, mid(t) + m * 62))
        person(w, d * (R - 8), d, turned(d, -S * m), (B, C, A)[i % 3], (C, A, B)[i % 3], (1.2, 1.0), 0.68)
        w.part = "wash"
        f = turned(d, -S * m)
        for j in range(3):
            e = W.unit(d * R + f * (34 + 26 * j) + np.cross(d, f) * 7 * math.sin(2 * j + i))
            w.plate(e * (R + 9), W.unit(e + f * 0.2 * math.sin(3 * j)), f, (25, 6, 25), (B, C, A)[(i + 1) % 3])
    for i in range(9):                                            # baskets
        t = math.tau * (i + 0.15) / 9
        d = W.unit(run(t, mid(t) + (88 if i % 2 else -88)))
        w.part = "basket"
        hoop(w, d * (rise(d) + 16), d, F if abs(d @ F) < 0.9 else UP, 19, 7, 27, 7, (W.BLUE, C), -0.25)
        w.plate(d * (rise(d) + 30), d, F if abs(d @ F) < 0.9 else UP, (25, 14, 25), (A, B, C)[i % 3])
    for i in range(7):                                            # not on the yellow ones
        d = W.unit(run(0.62 + 0.86 * i, mid(0.62 + 0.86 * i) + (205 if i % 2 else -190)))
        f = turned(d, F + S * math.sin(3 * i))
        s = np.cross(d, f)
        c = d * (rise(d) + 8)
        w.part = "goat"
        for j in range(2):
            w.plate(c + f * (j - 0.5) * 22 + d * 38, d, f, (22, 22, 21), W.BLUE if j else B)
        for x in (-16, 16):
            for m in (-1, 1):
                w.plate(c + f * x + s * m * 8 + d * 13, f, d, (6, 6, 27), W.BLUE)
        w.plate(c + f * 32 + d * 56, W.unit(d - f * 0.4), f, (13, 13, 25), B)
        for m in (-1, 1):
            w.plate(c + f * 24 + d * 70 + s * m * 6, s, W.unit(d - f * 0.6), (6, 5, 18), A)
    for q, t in enumerate((0.16, 1.9, 3.2, 4.4, 5.6)):
        c = run(t, mid(t), -2)
        d, f = W.unit(c), W.unit(F * math.cos(t) - UP * math.sin(t))
        s = np.cross(d, f)
        w.part = "boat"
        for i in range(5):
            r = (8, 17, 21, 17, 8)[i]
            for m in (-1, 1):
                w.plate(c + f * (i - 2) * 33 + s * m * r + d * (14 + 4 * abs(i - 2)), W.unit(s * m - d * 0.4), W.unit(f - s * m * 0.28 * (i - 2) / 1.5), (22, 8, 32), B if q % 2 else C)
        person(w, c + d * 10 - f * 26, d, f, A, B, (1.7, 0.9), 0.74)


def country(w):
    def paint(d, i, h):
        z = abs(off(d))
        if z < 70:
            return ("river", W.BLUE if (i + h) % 6 else A, False, 0)
        if z < 450:
            return ("sand", W.BLUE, z > 415, 0)
        return ("grass", (B, C, W.BLUE)[(i // 2 + h) % 3], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    flying(w)
    strips(w)
    frames(w)
    shallows(w)
    country(w)
    core(w)
    air.fill(w, "button", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "man", "goat", "basket", "wash", "boat", "pole", "silk", "hung", "cloth", "river", "sand", "grass", "core")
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
    "whole": look(F * 640 + S * 360 + UP * 900, UP * 500, 104, UP),
    "under": look(run(-0.60, mid(-0.6), 60), run(0.1, mid(0.1), 170), 104, UP),
    "above": look(UP * 960 + S * 220 - F * 120, UP * 480, 104, F),
    "frames": look(run(1.26, mid(1.42) + 210, 90), run(1.7, mid(1.42) + 290, 110), 104, W.unit(run(1.3))),
    "low": look(run(2.0, mid(2.0) - 150, 70), run(2.6, mid(2.6) - 230, 80), 104, W.unit(run(2.0))),
    "far": look(-F * 880 - S * 420 + UP * 380, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Oneumbrella", "cytoplasm": ("Linen", "streams"), "sky": "Hehasgotone"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Frond", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caprella", "Time", 4), ("Poodle", "Space", 4), ("Lampris", "Charge", 4), ("Argusianus", "Mass", 4), ("Pteridophora", "Space", 4))]
HIVES = []
