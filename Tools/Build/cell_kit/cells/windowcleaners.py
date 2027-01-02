"""A glass tower with ropes down the outside, and six people washing it who will be back at the top by the time they finish.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "windowcleaners"
SEED = 4059
NAME = "It Is Dirty Again at the Top"
DESCRIPTION = "It takes a year to wash all the windows, and then it is time to wash the windows."
ORIGIN = {
    "maker": "a very tall building, made entirely of windows",
    "today": "six people, some rope, and a year",
    "needs": "a pigeon",
}
G0 = 456.0
H = W.frame([0.12, 0.92, 0.38], [0.84, -0.20, -0.50])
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
LOW, TOP = -500.0, 560.0


def out(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def face(b, h):
    """Square, with the corners off, and it turns as it goes up."""
    a = b - 0.00125 * (h - LOW)
    k = (abs(math.cos(a)) ** 5 + abs(math.sin(a)) ** 5) ** (-1 / 5)
    return 452 * k


def on(b, h, off=0.0):
    p = out(b) * face(b, h)
    return p + lie(b, h)[1] * off + UP * h


def lie(b, h):
    v = W.unit(out(b + 0.01) * face(b + 0.01, h) - out(b - 0.01) * face(b - 0.01, h))
    o = np.cross(UP, v)
    return v, W.unit(o if o @ out(b) > 0 else -o)


ROWS, COLS = 17, 44
CREW = [(0.40, 330), (1.62, 120), (2.55, 415), (3.60, -40), (4.42, 240), (5.62, -210)]


def clean(b, h):
    """They have done this much."""
    for c, g in CREW:
        a = math.atan2(math.sin(b - c), math.cos(b - c))
        if -0.10 < a < 0.36 and h > g - 20 or 0.0 < a < 0.09:
            return h > g - 20
    return False


def glass(w):
    H = (TOP - LOW) / ROWS
    for j in range(ROWS):
        h = LOW + H * (j + 0.5)
        for i in range(COLS):
            b = math.tau * (i + 0.5) / COLS
            p, q = on(math.tau * i / COLS, h), on(math.tau * (i + 1) / COLS, h)
            v = W.unit(q - p)
            o = np.cross(UP, v)
            o = o if o @ out(b) > 0 else -o
            done = clean(b, h)
            lit = (i * 7 + j * 5) % 11 == 0
            w.part = "glass"
            w.plate((p + q) / 2, o, UP, (np.linalg.norm(q - p) * 0.90, 8, H * 0.88), A if done else C if lit else (B, W.BLUE)[(i // 2 + j) % 2])
        if j % 4 == 0:
            for i in range(COLS):
                p, q = on(math.tau * i / COLS, LOW + H * j, 13), on(math.tau * (i + 1) / COLS, LOW + H * j, 13)
                w.part = "band"
                w.plate((p + q) / 2, UP, W.unit(q - p), (18, 7, np.linalg.norm(q - p) * 0.96), W.BLUE)


def roof(w):
    for j in range(6):
        k = max(6, round(math.tau * (j + 0.5) * 74 / 80))
        for i in range(k):
            b = math.tau * (i + 0.5 * (j % 2)) / k
            r = (j + 0.5) / 6
            w.part = "roof"
            w.plate(out(b) * face(b, TOP) * r + UP * (TOP + 10), UP, out(b), (math.tau * r * 452 / k * 0.93, 12, 70), W.BLUE if (i + j) % 3 else B)
    for q in range(20):                                           # somewhere to land. Nobody has
        b = math.tau * q / 20
        w.part = "pad"
        w.plate(out(b) * 128 + UP * (TOP + 24), UP, out(b + math.pi / 2), (17, 8, 37), C)
    for x in (-1, 0, 1):
        w.plate(S2 * x * 34 + UP * (TOP + 24), UP, S1 if x else S2, (17, 8, 96 if x else 50), C)
    for k, (b, h) in enumerate(CREW):                             # an arm for each of them to hang from
        v, o = lie(b, TOP)
        c = on(b, TOP, -46) + UP * 24
        w.part = "crane"
        w.plate(c, UP, o, (46, 34, 46), A)
        w.plate(c + UP * 38 + o * 42, UP, o, (13, 13, 138), C if k % 2 else A)
        w.plate(c + UP * 62 - o * 16, v, W.unit(o * 0.9 + UP * 0.5), (8, 8, 76), W.BLUE)


def washing(w):
    for k, (b, h) in enumerate(CREW):
        v, o = lie(b, h)
        e = on(b, TOP, 62) + UP * 60
        c = on(b, h, 40)
        L = np.linalg.norm(e - c - UP * 60)
        cradle = k % 2 == 0
        for x in ((-46, 46) if cradle else (0,)):
            a0, a1 = e + v * x * 0.5, c + v * x + UP * 62
            n = max(2, int(np.linalg.norm(a1 - a0) / 90))
            for j in range(n):
                p, q = a0 + (a1 - a0) * j / n, a0 + (a1 - a0) * (j + 1) / n
                w.part = "rope"
                w.plate((p + q) / 2, o, W.unit(q - p), (6, 6, np.linalg.norm(q - p) * 0.96), W.BLUE)
        w.part = "cradle"
        if cradle:
            w.plate(c - UP * 5, UP, v, (40, 7, 122), C)
            w.plate(c + o * 20 + UP * 24, o, v, (7, 6, 122), C)
            for x in (-1, 1):
                w.plate(c + v * x * 60 + UP * 27, v, UP, (38, 6, 64), C)
        else:
            w.plate(c - UP * 4, UP, v, (24, 7, 40), C)
        for x in ((-24, 26) if cradle else (0,)):
            w.part = "person"
            person(w, c + v * x, UP, -o, (B, A)[k % 2 == 0], W.BLUE if x else C, (2.6, 0.8) if x <= 0 else (1.4, 2.8), 0.95)
        w.part = "bucket"
        w.plate(c + v * (4 if cradle else 34) + UP * 8, UP, v, (15, 17, 15), B)
        for j in range(16):                                       # and what comes off
            s = 2.399963 * j
            w.part = "suds"
            w.plate(on(b + 0.10 * math.sin(s), h - 30 - 17 * j, 17 + 5 * math.sin(j)), o, W.unit(UP + v * 0.5 * math.sin(3 * j)), (14 + 5 * math.sin(s), 6, 22), A if j % 3 else W.BLUE)
    for k in range(9):                                            # they have been waiting for this
        b = 0.7 * k + 0.2
        c = on(b, 60 + 420 * ((k * 0.618034) % 1.0), 120 + 30 * (k % 3))
        v, o = lie(b, 100)
        w.part = "pigeon"
        w.plate(c, UP, v, (11, 11, 30), W.BLUE)
        for m in (-1, 1):
            w.plate(c + o * m * 17 + UP * 5, W.unit(UP - o * m * 0.5), W.unit(o * m + UP * 0.5 - v * 0.3), (17, 4, 32), B if k % 2 else C)


def street(w):
    for i in range(48):
        b = math.tau * i / 48
        for j in range(4):
            r = 690 + 82 * j
            w.part = "road" if j in (1, 2) else "kerb"
            w.plate(out(b) * r + UP * (LOW - 16), UP, out(b + math.pi / 2), (76, 9, math.tau * r / 48 * 0.93), W.BLUE if j in (1, 2) else (A if i % 2 else B))
        if i % 3 == 0:
            f = out(b + math.pi / 2) * (1 if i % 2 else -1)
            c = out(b) * (772 if i % 2 else 854) + UP * LOW
            w.part = "car"
            w.plate(c + UP * 9, UP, f, (36, 19, 72), (C, A, B)[i // 3 % 3])
            w.plate(c + UP * 26 - f * 5, UP, f, (30, 13, 36), W.BLUE)
        if i % 4 == 1:
            w.sow(out(b) * 936 + UP * (LOW - 8), UP, W.BED)
            w.part = "person"
            person(w, out(b) * 690 + UP * (LOW - 9), UP, -out(b), (B, C, A)[i // 4 % 3], C if i % 8 == 1 else A, (0.4, 2.8), 0.9)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    washing(w)
    roof(w)
    street(w)
    glass(w)
    core(w)
    air.fill(w, "bucket", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="gulls")
    land.first(w, "person", "pigeon", "bucket", "rope", "cradle", "suds", "pad", "crane", "band", "glass", "roof", "car", "road", "kerb", "core")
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
    "whole": look(out(0.5) * 980 + UP * 330, UP * 40, 104, UP),
    "cradle": look(on(0.40, 330, 210) + UP * 70 + lie(0.40, 330)[0] * 90, on(0.40, 330, 30), 104, UP),
    "up": look(on(1.75, LOW + 150, 130), on(1.60, 330, 20), 104, UP),
    "down": look(on(2.75, TOP - 30, 150), on(2.45, LOW + 60, 150), 104, UP),
    "roof": look(out(4.0) * 560 + UP * (TOP + 260), UP * TOP, 104, UP),
    "far": look(out(3.7) * 1080 - UP * 160, UP * 40, 104, UP),
}
PARTS = {"nucleus": "Ladder", "membrane": "Lethairdown", "cytoplasm": ("Linen", "streams"), "sky": "Topfloor"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Buceros", "Charge", 4), ("Lampris", "Space", 4), ("Nyctosaurus", "Mass", 4), ("Drongo", "Time", 4), ("Poodle", "Charge", 4))]
HIVES = []
