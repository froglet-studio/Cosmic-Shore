"""A river gate as big as two towers lying down, that swings shut across the harbour when the sea gets too high.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stormbarrier"
SEED = 4054
NAME = "It Has Only Ever Been Shut Once"
DESCRIPTION = "Each arm is as long as a tower is tall, and they float in from both sides and sink, and the sea has to wait outside."
ORIGIN = {
    "maker": "a low country, and a high sea",
    "today": "two gates as long as towers are tall",
    "needs": "somebody who will say when",
}
G0 = 456.0
H = W.frame([0.10, 0.88, -0.46], [0.94, -0.18, 0.28])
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


UP = Y                                                            # the sea is towards S2, and the town is not
S1, S2 = X, Z
R = 470.0
WIDE = 0.50


def at(x, z, r=1.0):
    """x across the river, z towards the sea, both in turns of the head."""
    d = (UP * math.cos(x) + S1 * math.sin(x)) * math.cos(z) + S2 * math.sin(z)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def go(d, b, a):
    """From d, turn b from the sea, and go a."""
    f = turned(d, S2)
    return d * math.cos(a) + (f * math.cos(b) + np.cross(d, f) * math.sin(b)) * math.sin(a)


PIV = {m: at(m * 0.82, -0.80) for m in (-1, 1)}
LONG = math.acos(float(PIV[1] @ at(0.02, 0.10)))


def bearing(m, q):
    """The gate hangs on its hinge. It is nearly shut."""
    a, b = PIV[m], at(m * 0.02, 0.10)
    f = turned(a, S2)
    g = turned(a, b - a)
    c = math.atan2(g @ np.cross(a, f), g @ f)
    return c + m * SIDE * (0.02 + 0.60 * q)


_f = turned(PIV[1], S2)
SIDE = 1 if at(0.9, 0.4) @ np.cross(PIV[1], _f) > at(0.05, 0.08) @ np.cross(PIV[1], _f) else -1


def gate(w, m):
    p = PIV[m]
    hue = A if m > 0 else C
    n = 11
    for i in range(n):                                            # the wall, which is hollow, so that it floats
        b = bearing(m, (i + 0.5) / n)
        d = go(p, b, LONG)
        s = W.unit(go(p, b + 0.02, LONG) - go(p, b - 0.02, LONG))
        o = W.unit(np.cross(d, s))
        L = np.linalg.norm(go(p, bearing(m, 1 / n), LONG) - go(p, bearing(m, 0), LONG)) * R * 1.13 * 0.95
        for h in range(4):
            w.part = "gate"
            for z in (-1, 1):
                w.plate(d * (R + 16 + 40 * h) + o * z * 19, o, s, (37, 8, L), hue if (i + h) % 4 else W.BLUE)
        w.plate(d * (R + 162), d, s, (50, 9, L), W.BLUE)
        w.part = "rib"
        w.plate(d * (R + 172), d, o, (9, 10, 46), B)
    hub = p * (R + 74)
    w.part = "ball"                                               # the biggest ball in the world, says the leaflet
    for i in range(5):
        a = math.pi * (i + 0.5) / 5
        k = max(4, round(12 * math.sin(a)))
        for j in range(k):
            b = math.tau * j / k
            f = turned(p, S2)
            v = p * math.cos(a) + (f * math.cos(b) + np.cross(p, f) * math.sin(b)) * math.sin(a)
            w.plate(hub + v * 47, v, W.unit(np.cross(v, p) + f * 1e-3), (47 * math.pi / 5 * 0.90, 9, math.tau * 47 * math.sin(a) / k * 0.9), B)
    for q in (0.06, 0.94):                                        # two arms to each gate, as long as a tower is tall
        for h in (0, 1):
            e = go(p, bearing(m, q), LONG - 0.05) * (R + 44 + 82 * h)
            a0 = hub + p * (14 * (2 * h - 1))
            v = W.unit(e - a0)
            a0 = a0 + v * 56
            L = np.linalg.norm(e - a0)
            arch = lambda t: a0 + (e - a0) * t + W.unit(a0 + e) * 70 * 4 * t * (1 - t)
            for i in range(9):
                x, y = arch(i / 9), arch((i + 1) / 9)
                w.part = "arm"
                w.plate((x + y) / 2, W.unit(x + y), W.unit(y - x), (15, 15, np.linalg.norm(y - x) * 0.96), C if hue == A else A)
                if h == 0:
                    e2 = go(p, bearing(m, q), LONG - 0.05) * (R + 126)
                    a2 = hub + p * 14
                    a2 = a2 + W.unit(e2 - a2) * 56
                    top = lambda t: a2 + (e2 - a2) * t + W.unit(a2 + e2) * 70 * 4 * t * (1 - t)
                    g0, g1 = (arch(i / 9), top((i + 1) / 9)) if i % 2 else (top(i / 9), arch((i + 1) / 9))
                    if np.linalg.norm(g1 - g0) > 40:
                        w.part = "brace"
                        w.plate((g0 + g1) / 2, W.unit(np.cross(g1 - g0, p)), W.unit(g1 - g0), (8, 8, np.linalg.norm(g1 - g0) * 0.62), W.BLUE)
    f = turned(p, S1 * m)                                         # and what the ball sits in
    s = np.cross(p, f)
    w.part = "socket"
    for h in range(2):
        w.plate(p * (R + 8 + 22 * h) + f * (24 + 20 * h), p, f, (150 - 30 * h, 20, 120 - 26 * h), W.BLUE if h else B)
    for z in (-1, 1):
        w.plate(p * (R + 74) + f * 34 + s * z * 63, s, p, (80, 16, 84), B)
    w.plate(p * (R + 80) + f * 76, f, p, (120, 18, 96), B)


def sea(w):
    def lie(d):
        x, z = away(d)
        if z > 0.16 and abs(x) < 2.4:                             # it is a good deal higher on that side
            return R + 26 + 88 * min(1.0, (z - 0.16) / 0.32) + 15 * math.sin(17 * z + 2 * math.sin(4 * x)) if abs(x) < WIDE + 0.10 or z > 0.62 else R + 40
        return R if abs(x) < WIDE else R + 14

    def paint(d, i, h):
        x, z = away(d)
        if z > 0.62 or abs(x) < WIDE and abs(x) < 2.0 or z < -1.05:
            rough = z > 0.16
            return ("sea" if rough else "river", (W.BLUE if h % 3 == 0 else A) if rough else (W.BLUE if (i + h) % 3 else A), False, 0)
        return ("land", B if (i + h) % 3 else C, (i * 5 + h) % 6 == 0, 0)
    ground(w, lie, 40, paint)
    for k in range(58):                                           # and it would like to come in
        z = 0.42 + 0.98 * ((k * 0.618034) % 1.0)
        x = (2.399963 * k) % 2.6 - 1.3
        if z < 0.75 and abs(x) > WIDE:
            continue
        d = at(x, z)
        v = turned(d, -S2 + S1 * 0.2 * math.sin(k))
        s = np.cross(d, v)
        for j in range(5):
            a = 0.2 + 0.52 * j
            w.part = "wave"
            c = d * (R + 128 + 62 * math.sin(a * 0.8)) + v * (46 - 62 * math.cos(a)) * 0.8
            w.plate(c, W.unit(v * math.cos(a) * -1 + d * math.sin(a)), s, (30, 7, 112 - 14 * j), C if j == 4 else A if j % 2 else W.BLUE)


def house(w, d, face, hue):
    f = turned(d, face)
    s = np.cross(d, f)
    c = d * (R + 14)
    w.part = "house"
    for h in range(3):
        for m in (-1, 1):
            w.plate(c + f * m * 27 + d * (20 + 34 * h), f, s, (32, 7, 40), hue if h % 2 == 0 else W.BLUE)
            w.plate(c + s * m * 23 + d * (20 + 34 * h), s, f, (32, 7, 46), hue)
    w.part = "roof"
    for i in range(3):                                            # with steps up to the top
        w.plate(c + f * 27 + d * (112 + 15 * i), f, s, (14, 8, 44 - 14 * i), hue)
    for m in (-1, 1):
        w.plate(c + s * m * 13 - f * 4 + d * 126, W.unit(d + s * m * 1.1), f, (36, 7, 50), C if hue != C else B)


def town(w):
    k = 0
    for m in (-1, 1):
        for i in range(9):
            for q in range(2):
                z = -0.62 - 0.135 * i
                x = m * (WIDE + 0.10 + 0.27 * q) / max(0.45, math.cos(z))
                if z > -0.80 and q == 1 or z < -1.12:
                    continue
                if at(x, z) @ PIV[m] > math.cos(0.33):
                    continue
                k += 1
                house(w, at(x, z), -S1 * m, (A, C, B)[(i + q + (m > 0)) % 3])
    for i in range(7):                                            # the dike, all the way along
        for m in (-1, 1):
            for j in range(3):
                d = at(m * (WIDE + 0.12 + 0.20 * i), 0.45)
                f = turned(d, S2)
                w.part = "dike"
                w.plate(d * (R + 40 + 20 * j) + f * (24 - 22 * abs(j - 1)) * (j - 1), W.unit(d + f * 0.6 * (j - 1)), np.cross(d, f), (44, 10, 90), C if j == 1 else B)


def boat(w, d, f, hue, K=1.0):
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (R + 6)
    w.part = "boat"
    for m in (-1, 1):
        w.plate(c + s * m * 19 * K + d * 15 * K, W.unit(s * m - d * 0.4), f, (26 * K, 6, 88 * K), hue)
        w.plate(c + s * m * 10 * K + f * 57 * K + d * 17 * K, W.unit(s * m + f * 0.5), W.unit(f - s * m * 0.5), (26 * K, 6, 34 * K), hue)
    w.plate(c + d * 40 * K - f * 24 * K, d, f, (28 * K, 26 * K, 34 * K), W.BLUE)
    w.plate(c + d * 62 * K + f * 14 * K, s, d, (6, 6, 76 * K), B)


def folk(w):
    for z, x, hue in ((-0.62, 0.14, C), (-0.86, -0.16, B), (-0.36, -0.20, B), (-1.12, 0.2, C)):
        boat(w, at(x, z), S2 if x > 0 else -S2, hue)
    w.part = "person"
    for m in (-1, 1):
        for i in range(5):                                        # everybody has come to watch it shut
            d = at(m * (WIDE + 0.07 + 0.10 * i), 0.24 + 0.04 * (i % 2))
            person(w, d * (R + 40), d, turned(d, S2 if i % 3 else -S1 * m), (A, B, W.BLUE)[i % 3], C, (2.7, 2.7) if i % 2 else (0.7, 2.3), 0.9)
        d = at(m * (WIDE + 0.08), -0.44)
        person(w, d * (R + 18), d, turned(d, -S1 * m), C, A, (2.8, 1.5), 1.0)


def gates(w):
    for m in (-1, 1):
        gate(w, m)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    folk(w)
    gates(w)
    town(w)
    sea(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "person", "boat", "ball", "arm", "gate", "brace", "rib", "socket", "house", "roof", "dike", "wave", "land", "river", "sea", "core")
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
    "whole": look(UP * 1030 - S2 * 640 + S1 * 80, UP * 420 + S2 * 40, 104, UP),
    "shut": look(at(0.02, -0.66, 660), at(0.0, 0.12, 570), 104, UP),
    "arm": look(at(0.62, -0.98, 730), at(0.04, 0.06, 560), 104, at(0.4, -0.4)),
    "wave": look(at(0.10, 1.02, 730), at(0.0, 0.10, 600), 104, at(0, 0.5)),
    "town": look(at(0.0, -1.22, 560), at(0.0, -0.40, 560), 104, at(0, -0.8)),
    "far": look(UP * 760 + S2 * 700 - S1 * 420, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Compasses", "cytoplasm": ("Overboard", "streams"), "sky": "Nottired"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpanishDancer", "Space", 4), ("Puffer", "Mass", 4), ("Tursiops", "Charge", 2), ("SpinyLobster", "Time", 4), ("WhaleShark", "Time", 2))]
HIVES = []
