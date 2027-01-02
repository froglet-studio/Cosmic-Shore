"""A bonfire as tall as a church built out of pallets and doors and chairs, before it is lit.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stackitup"
SEED = 4093
NAME = "That Is Our Sofa"
DESCRIPTION = "A tower of wood for one night in the year with a whole village still carrying things to it."
ORIGIN = {
    "maker": "a field that is kept for one night of the year",
    "today": "doors, chairs, pallets, a boat, and the sofa",
    "needs": "somebody with a match, but not until eight",
}
G0 = 456.0
H = W.frame([0.21, 0.93, 0.31], [0.90, 0.04, 0.42])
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


UP = Y                                                            # it goes straight up, and it is hollow, or it would not burn
S1, S2 = X, Z
R = 470.0
TOP = 1046.0


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def at(a, b, r=1.0):
    return (UP * math.cos(a) + around(b) * math.sin(a)) * r


def fat(z):
    return 196 * (1 - z) ** 0.72 + 30


DOOR = 0.34


def poles(w):
    n = 18
    for j in range(n):                                            # telegraph poles. Nobody has asked where they came from
        g = math.tau * j / n
        if abs(math.atan2(math.sin(g), math.cos(g))) < DOOR:
            continue
        o = around(g)
        for h in range(11):
            z0, z1 = h / 11, (h + 1) / 11
            p = UP * (R - 6 + (TOP - R) * z0) + o * fat(z0)
            q = UP * (R - 6 + (TOP - R) * z1) + o * fat(z1)
            if z1 > 0.95 and j % 3:
                continue
            w.part = "pole"
            w.plate((p + q) / 2, o, W.unit(q - p), (13, 13, np.linalg.norm(q - p) * 0.96), B if (h + j) % 2 else W.BLUE)


def stack(w):
    n = 17
    for h in range(n):
        z = (h + 0.5) / n
        r = fat(z) + 13
        k = max(5, round(math.tau * r / 57))
        for j in range(k):
            g = math.tau * (j + 0.5 * (h % 2)) / k + 0.04 * math.sin(3 * h + j)
            if h < 4 and abs(math.atan2(math.sin(g), math.cos(g))) < DOOR:
                continue                                          # you have to be able to get in, to light it
            o = around(g)
            v = np.cross(UP, o)
            lean = 0.16 * math.sin(5 * j + 2 * h)
            u = W.unit(UP + v * lean - o * 0.24)
            x = np.cross(o, u)
            c = UP * (R + (TOP - R) * z) + o * r
            what = (j * 7 + h * 5) % 10
            if what < 6:                                          # a pallet
                w.part = "pallet"
                for i in (-1, 0, 1):
                    w.plate(c + u * i * 11, o, x, (8, 7, 49), C)
                for m in (-1, 1):
                    w.plate(c + x * m * 20 - o * 7, x, u, (7, 6, 31), W.BLUE)
            elif what < 8:                                        # somebody's front door
                w.part = "door"
                w.plate(c, o, u, (33, 7, 34), A if what == 6 else B)
                w.plate(c + x * 11 + o * 6, o, u, (5, 5, 5), C)
            elif what == 8:                                       # a chair
                w.part = "chair"
                w.plate(c + o * 6, u, x, (24, 5, 24), A)
                w.plate(c - o * 7 + u * 13, o, u, (24, 5, 26), W.BLUE)
                for m in (-1, 1):
                    w.plate(c + o * 15 + x * m * 9 - u * 12, o, u, (4, 4, 22), A)
            else:                                                 # a wheel
                w.part = "wheel"
                for i in range(6):
                    t = math.tau * i / 6
                    e = x * math.cos(t) + u * math.sin(t)
                    w.plate(c + e * 16, e, np.cross(o, e), (7, 9, 17), W.BLUE if i % 2 else A)
    c = UP * (TOP + 6)                                            # and right at the top, the sofa
    w.part = "sofa"
    w.plate(c + UP * 14, UP, S2, (42, 18, 108), A)
    w.plate(c + UP * 42 - S1 * 24, S1, S2, (46, 14, 108), A)
    for m in (-1, 1):
        w.plate(c + UP * 29 + S2 * m * 58, S2, S1, (30, 13, 42), C)
        w.plate(c + UP * 27 + S2 * m * 24, UP, S2, (36, 8, 44), W.BLUE)
    w.part = "person"
    person(w, c + UP * 32 + S2 * 22, UP, S1, C, B, (2.7, 2.7), 0.52)


def ladders(w):
    for g in (1.35, -1.75, 2.75):
        o = around(g)
        s = np.cross(UP, o)
        for i in range(12):
            z = 0.02 + 0.050 * i
            p, q = (UP * (R + (TOP - R) * e) + o * (fat(e) + 42) for e in (z, z + 0.05))
            for m in (-1, 1):
                w.part = "ladder"
                w.plate((p + q) / 2 + s * m * 13, o, W.unit(q - p), (6, 5, np.linalg.norm(q - p) * 0.95), W.BLUE)
            for e in (0.25, 0.75):
                w.plate(p + (q - p) * e, o, s, (5, 5, 21), C)
        for i, z in enumerate((0.16, 0.40, 0.58)):                # pass it up. No, the other end
            p = UP * (R + (TOP - R) * z) + o * (fat(z) + 53)
            w.part = "person"
            person(w, p, UP, -o, (B, A, C)[i], (C, B, A)[i], (2.9, 2.6), 0.50)
            if i == 1:
                w.part = "door"
                w.plate(p + UP * 78 + o * 12, W.unit(o + UP * 0.3), UP, (34, 6, 60), C)


def coming(w):
    n = 0
    for r in range(4):                                            # and everybody in the village still has something
        b0 = 0.0 + math.tau * r / 4
        for i in range(9):
            a = 0.60 + 0.115 * i
            b = b0 + 0.55 * (a - 0.5)
            d = at(a, b)
            f = turned(d, at(a - 0.02, b - 0.011) - d)
            s = np.cross(d, f)
            c = d * (R + 5)
            n += 1
            w.part = "person"
            if n % 3 == 1:                                        # two of them, with a thing between
                for m in (-1, 1):
                    person(w, c + s * m * 40, d, f, (A, B, C)[n % 3] if m > 0 else B, (C, A, B)[n % 3], (1.3, 1.3), 0.66)
                w.part = "load"
                if n % 2:
                    w.plate(c + d * 42, f, s, (30, 9, 66), C)
                    w.plate(c + d * 26, d, s, (22, 9, 60), A)
                else:
                    w.plate(c + d * 44, d, s, (38, 7, 64), A)
                    for x in (-1, 1):
                        w.plate(c + d * 28 + s * x * 24, s, d, (30, 6, 24), W.BLUE)
            else:
                person(w, c, d, f, (C, A, B)[n % 3], (B, C, A)[n % 3], (2.9, 2.9), 0.66)
                w.part = "load"
                w.plate(c + d * 92, d, s, (36, 9 + 9 * (n % 2), 58), (C, W.BLUE, B)[n % 3])


def village(w):
    for k in range(17):
        b = 2.399963 * k
        a = 1.70 + 0.85 * ((k * 0.618) % 1.0)
        d = at(a, b)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 6)
        w.part = "house"
        for m in (-1, 1):
            for h in range(2):
                w.plate(c + f * m * 32 + d * (17 + 34 * h), f, s, (32, 8, 82), W.BLUE if h else (B, C, A)[k % 3])
                w.plate(c + s * m * 40 + d * (17 + 34 * h), s, f, (32, 8, 56), W.BLUE if h else (B, C, A)[k % 3])
            w.part = "roof"
            w.plate(c + f * m * 20 + d * 86, W.unit(d + f * m * 0.8), s, (56, 8, 96), (C, A, B)[k % 3])
            w.part = "house"
    for k in range(26):                                           # stand behind the rope, please
        b = math.tau * k / 26
        d = at(0.545, b)
        o = turned(d, d - UP)
        w.part = "rope"
        w.plate(d * (R + 26), d, np.cross(d, o), (6, 6, 58), C if k % 2 else W.BLUE)
        w.plate(at(0.545, b + math.pi / 26, R + 15), np.cross(d, o), d, (7, 7, 30), A)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 0.56:
            return ("ash", B if a < 0.45 else W.BLUE, False, 0)
        b = math.atan2(d @ S2, d @ S1) - 0.55 * (a - 0.5)
        q = abs((b + math.pi / 4) % (math.pi / 2) - math.pi / 4) * math.sin(a)
        if q < 0.09 and a < 1.75:
            return ("path", W.BLUE, False, 0)
        return ("field", (A, W.BLUE, A, B)[int(2.6 * a + 0.8 * math.sin(3 * b)) % 4], (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 4, 44, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    stack(w)
    ladders(w)
    poles(w)
    coming(w)
    village(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="barrel")
    land.first(w, "person", "ladder", "sofa", "chair", "wheel", "load", "door", "pallet", "pole", "rope", "roof", "house", "ash", "path", "field", "core")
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
    "whole": look(S1 * 800 + UP * 820 + S2 * 400, UP * 690, 104, UP),
    "inside": look(UP * (R + 60) + S1 * 50, UP * (TOP - 40), 104, S1),
    "door": look(at(0.50, 0.12, 540), UP * (R + 200), 104, UP),
    "sofa": look(UP * (TOP + 100) + S1 * 170 + S2 * 60, UP * (TOP - 60), 104, UP),
    "path": look(at(1.25, 0.41, 580), at(0.3, 0.0, 720), 104, at(0.8, 0.2)),
    "far": look(-S1 * 900 + S2 * 560 + UP * 380, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Cattle", "membrane": "Snowdome", "cytoplasm": ("Kindling", "even"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "PaperLantern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caligo", "Mass", 4), ("Deinopis", "Time", 4), ("Bathypterois", "Space", 4), ("Wolf", "Charge", 2), ("Opabinia", "Charge", 4))]
HIVES = []
