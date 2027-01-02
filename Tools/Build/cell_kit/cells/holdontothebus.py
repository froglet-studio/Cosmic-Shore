"""You can see as far as your hand, if your hand is quite close.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "holdontothebus"
SEED = 4125
NAME = "Keep Hold of the Bus"
DESCRIPTION = "A fog so thick that a man with a flaming torch is walking along in front of the bus, and everybody else in the street is feeling their way along the railings."
ORIGIN = {
    "maker": "a city with a great many chimneys, and no wind at all",
    "today": "a man who thinks that he knows the way",
    "needs": "the kerb. If you find it, please say",
}
G0 = 456.0
H = W.frame([0.21, 0.95, 0.23], [0.92, 0.0, 0.40])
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


FRONT = 5.0
WIDE = 0.27


def bus(w, b, k, K=1.0):
    p, u, f, s = seat(b, -0.045)
    p = p + u * 7
    col = C if k == 0 else (B, C)[k % 2]
    n, HX, HY = 6, 268 * K, 78 * K
    for i in range(n):
        x = (i - (n - 1) / 2) * HX / n
        for m in (-1, 1):
            for h, (y, t) in enumerate(((37, 34), (101, 25), (164, 19))):
                w.part = "bus"
                w.plate(p + f * x + s * m * HY / 2 + u * y * K, s, f, (t * K, 7, HX / n * 0.95), col)
            for h in range(2):
                w.part = "pane"
                w.plate(p + f * (x + HX / n / 2) + s * m * HY / 2 + u * (71 + 64 * h) * K, s, u, (8, 6, 33 * K), col)
                if (i + h + (m > 0)) % 3:
                    w.plate(p + f * x + s * m * HY * 0.34 + u * (69 + 64 * h) * K, s, u, (20, 14, 25), (W.BLUE, A, W.BLUE)[(i + h) % 3])
        for h in range(3):
            w.part = "bus"
            w.plate(p + f * x + u * (23 + 64 * h + 19 * (h == 2)) * K, u, f, (HY, 8, HX / n * 0.95), col if h == 2 else W.BLUE)
    for e in (-1, 1):
        for y in (40, 101, 164):
            w.part = "bus"
            w.plate(p + f * e * HX / 2 + u * y * K, f, s, ((34, 25, 19)[(y > 50) + (y > 120)] * K, 7, HY * 0.92), col)
        for m in (-1, 1):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(p + f * e * HX * 0.31 + s * m * (HY * 0.5 + 13) + u * 21, s, f * math.cos(g) + u * math.sin(g), (41, 11, 41), B if col is not B else W.BLUE)
    for m in (-1, 1):
        q = p + f * (HX / 2 + 8) + s * m * 28 + u * 47
        w.part = "lamp"
        w.plate(q, f, u, (21, 11, 21), A)
        for j in range(4):                                        # it goes this far
            w.part = "beam"
            for t in range(4):
                g = math.tau * t / 4 + 0.4
                o = s * math.cos(g) + u * math.sin(g)
                w.plate(q + f * (28 + 30 * j) - u * 3 * j + o * (8 + 6 * j), o, W.unit(f + o * 0.2), (6 + 2 * j, 4, 27), A)


def torch(w, p, u, f, s, K):
    w.plate(p + u * 118 * K + s * 25 * K + f * 12 * K, f, W.unit(u + f * 0.2), (8 * K, 8 * K, 52 * K), B)
    c = p + u * 158 * K + s * 25 * K + f * 19 * K
    for j in range(7):
        g = math.tau * j / 7
        o = s * math.cos(g) + f * math.sin(g)
        w.part = "flame"
        w.plate(c + o * 9 * K + u * 8 * K, W.unit(o + u * 0.2), W.unit(u - o * 0.25), (12 * K, 6 * K, 32 * K), C if j % 2 else A)
    for r in (62, 104):
        for j in range(14):
            g = math.tau * j / 14
            o = s * math.cos(g) + u * math.sin(g)
            w.part = "halo"
            w.plate(c + o * r * K, o, np.cross(f, o), (7, 7, math.tau * r * K / 14 * 0.62), C if r < 80 else A)


def walking(w):
    p, u, f, s = seat(FRONT + 0.60, -0.045)                       # he has been round this corner twice
    w.part = "guide"
    person(w, p, W.unit(u + f * 0.1), f, B, C, (2.4, 2.75), 1.22)
    torch(w, p, u, f, s, 1.22)
    for k in range(3):
        bus(w, FRONT - (0, 0.86, 1.9)[k], k, (1.0, 0.94, 0.94)[k])
    for k in range(56):                                           # one hand on the railings, and one hand on whoever is in front
        b = 0.4 + 0.108 * k
        m = 1 if k % 2 else -1
        p, u, f, s = seat(b, m * 0.185, m)
        w.part = "person"
        person(w, p, u, f, (A, B, C, W.BLUE)[k % 4], (C, W.BLUE, A)[k % 3], ((1.5, 2.2), (2.3, 1.5), (1.5, 1.5))[k % 3], 0.72)


def street(w):
    n = 30
    for i in range(n):
        b = math.tau * i / n
        for m in (-1, 1):
            p, u, f, s = seat(b, m * 0.235)
            w.part = "railing"
            for j in range(3):
                q = seat(b + math.tau / n * (j - 1) / 3, m * 0.235)
                w.plate(q[0] + q[1] * 23, UP, q[1], (6, 6, 42), W.BLUE)
            w.plate(p + u * 47, UP, f, (7, 7, math.tau * R / n * 0.94), W.BLUE)
            if (i + (m > 0)) % 3 == 0:                            # there is a lamp on every corner. You will have to believe that
                p, u, f, s = seat(b + 0.05, m * 0.20)
                w.part = "post"
                for h in range(4):
                    w.plate(p + u * (23 + 45 * h), f, u, (11, 11, 44), B)
                w.part = "gaslight"
                w.plate(p + u * 197, f, u, (24, 24, 28), A)
                for j in range(12):
                    g = math.tau * j / 12
                    o = UP * math.cos(g) + u * math.sin(g)
                    w.plate(p + u * 197 + o * 49, o, np.cross(f, o), (6, 6, 17), A)
    n = 24
    for i in range(n):
        for m in (-1, 1):
            b = math.tau * (i + 0.5 * (m > 0)) / n
            p, u, f, s = seat(b, m * 0.395)
            o = -UP * m
            o = W.unit(o - u * (o @ u))
            H = 4 + (i * 2 + (m > 0)) % 3
            col = (B, W.BLUE, B, W.BLUE, C)[(i + 2 * (m > 0)) % 5]
            for h in range(H):
                for x in (-1, 1):
                    w.part = "house"
                    w.plate(p + f * x * 27 + u * (24 + 48 * h), o, f, (46, 9, 52), col)
                    if h and (i * 3 + h * 2 + x) % 4 == 0:
                        w.part = "window"
                        w.plate(p + f * x * 27 + o * 7 + u * (25 + 48 * h), o, u, (17, 5, 27), A)
                    w.part = "house"
                    w.plate(p + f * x * 54 - o * 27 + u * (24 + 48 * h), f, o, (46, 8, 44), col)
            top = p - o * 26 + u * 48 * H
            w.part = "roof"
            w.plate(top + o * 14 + u * 17, W.unit(u + o * 0.8), f, (48, 8, 112), W.BLUE if col is not W.BLUE else B)
            for x in (-1, 1):
                w.part = "chimney"
                w.plate(top - o * 16 + f * x * 34 + u * 30, f, u, (21, 21, 58), C if col is not C else B)
                for j in range(3):                                # and this is where it comes from
                    w.part = "smoke"
                    w.plate(top - o * (16 + 9 * j) + f * (x * 34 + 14 * j) + u * (72 + 23 * j), W.unit(u + f * math.sin(2 * j + i)), o, (24 + 8 * j, 14, 27 + 8 * j), W.BLUE)


def fog(w):
    for k in range(170):
        b = 2.399963 * k
        y = 0.19 * math.sin(3.1 * k) + (0.55 * np.sign(math.sin(3.1 * k)) if k % 3 == 0 else 0)
        h = 128 + 23 * (k % 5) + (120 if k % 3 == 0 else 0)
        d = at(b, y)
        f = turned(d, at(b + 0.1, y) - d)
        w.part = "fog"
        w.plate(d * (R + h), W.unit(d + f * 0.12 * math.sin(k)), W.unit(f + UP * 0.25 * math.sin(2 * k)), (54 + 20 * (k % 3), 5, 92 + 24 * (k % 2)), W.BLUE)

    def paint(d, i, h):
        y = abs(lat(d))
        if y < 0.165:
            return ("road", B if (i + h) % 7 == 0 else W.BLUE, False, 0)
        if y < WIDE:
            return ("pavement", A, False, 0)
        return ("yard", (W.BLUE, B, W.BLUE, C)[(i // 2 + h) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - (1 if abs(lat(d)) > 0.165 else 7), 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    walking(w)
    street(w)
    fog(w)
    core(w)
    air.fill(w, "flake", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "flame", "lamp", "guide", "halo", "person", "beam", "gaslight", "pane", "bus", "wheel", "window", "post", "railing", "chimney", "house", "roof", "smoke", "fog", "road", "pavement", "yard", "core")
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
    "whole": look(at(FRONT + 0.2, 0.62, 1080), at(FRONT, 0.0, 520), 104, at(FRONT + 0.1)),
    "torch": look(at(FRONT + 1.02, 0.05, 590), at(FRONT + 0.50, -0.04, 580), 104, at(FRONT + 0.75)),
    "bus": look(at(FRONT + 0.46, 0.12, 650), at(FRONT + 0.05, -0.04, 560), 104, at(FRONT + 0.2)),
    "pavement": look(at(FRONT - 1.35, 0.15, 575), at(FRONT - 1.85, 0.14, 560), 104, at(FRONT - 1.6)),
    "above": look(at(FRONT - 0.5, -0.04, 850), at(FRONT - 1.0, 0.0, 600), 104, at(FRONT - 0.8)),
    "far": look(at(FRONT - 2.5, -0.75, 1130), at(FRONT - 2.4, 0.0, 480), 104, at(FRONT - 2.4)),
}
PARTS = {"nucleus": "Lamp", "membrane": "Inthepalm", "cytoplasm": ("Lamplight", "layers"), "sky": "Pylons"}
FLORA = [
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dryocopus", "Time", 4), ("WeaverBird", "Mass", 4), ("Archaeopteryx", "Charge", 4), ("Earwig", "Space", 4), ("Draco", "Mass", 4))]
HIVES = []
