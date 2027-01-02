"""Thirty-two horses going through the middle of each other at a trot, on purpose, to a band.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodylooksworried"
SEED = 4262
NAME = "The Horses Know the Tune"
DESCRIPTION = "Thirty-two horses going through the middle of each other at a trot, on purpose, to a band. They come from the four corners in fours and there is exactly one horse of room between each horse. It is all right if everybody goes at the same speed. Then they make a wheel, and the ones on the inside have to nearly stop and the ones on the outside have to nearly gallop. Everybody has a long stick with a flag on it. You must not look worried. The horses have done it a great many more times than you have."
ORIGIN = {
    "maker": "a field, a band, and an awful lot of practice",
    "today": "one horse of room between each horse",
    "needs": "somebody to count to four",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.26], [0.92, 0.08, 0.38])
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


def horse(w, c, d, f, k, hue, trim, n, coat=None):
    # going as fast as it can
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "horse"
    for i in range(3):
        w.plate(at(-30 + 27 * i, 0, 60 + (2, 0, 3)[i]), d, f, ((24, 22, 25)[i] * k, (27, 25, 29)[i] * k, 26 * k), hue)
    w.plate(at(50, 0, 80), W.unit(f - d * 0.8), W.unit(d + f * 0.8), (16 * k, 19 * k, 40 * k), hue)
    w.plate(at(73, 0, 95), W.unit(d + f * 0.35), W.unit(f - d * 0.35), (14 * k, 15 * k, 34 * k), hue)
    w.part = "mane"
    w.plate(at(39, 0, 95), W.unit(d - f * 0.9), W.unit(d + f * 0.9), (6 * k, 10 * k, 38 * k), trim)
    w.plate(at(-58, 0, 63), W.unit(d + f * 0.4), W.unit(-f + d * 0.1), (8 * k, 8 * k, 36 * k), trim)
    w.part = "horse"
    a = (0.9, 0.5, -0.7, -1.0) if n % 2 else (-0.8, 1.0, 0.7, -0.5)
    for i, (x, z) in enumerate(((24, 8), (24, -8), (-32, 8), (-32, -8))):
        v = W.unit(-d * math.cos(a[i]) + f * math.sin(a[i]))
        p = at(x, z, 48)
        w.plate(p + v * 13 * k, np.cross(v, s), v, (9 * k, 10 * k, 25 * k), hue)
        g = W.unit(v - f * (0.9 if i < 2 else 0.2) * (1 if a[i] > 0 else 0.5))
        w.plate(p + (v * 26 + g * 12) * k, np.cross(g, s), g, (7 * k, 8 * k, 24 * k), trim)
    if coat is not None:                                          # it is wearing a tent
        w.part = "coat"
        for m in (-1, 1):
            for i in range(3):
                w.plate(at(-31 + 29 * i, m * 18, 49), W.unit(s * m + d * 0.15), f, (43 * k, 6 * k, 27.5 * k), coat if i % 2 == 0 else trim)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    if q < 1.24:
        return R + 2
    return R + 2 + 95 * (q - 1.24) / 0.38 if q < 1.62 else R + 2 + 95 * max(0.0, 1 - (q - 1.62) / 0.4)


def rider(w, d, f, k, i, coat, hue, flag, y=4.0):
    d = W.unit(d)
    s = np.cross(d, f)
    c = d * (R + 2 + y)
    lean = W.unit(d + f * 0.06)
    w.part = "flag"                                               # everybody has a long stick
    p = c + (s * 23 + d * 62 + f * 4) * k
    top = p + (d * 150 + f * 10) * k
    stick(w, p, top, 5 * k, 5 * k, W.BLUE)
    w.plate(top - (d * 14 + f * 23) * k, s, f, (15 * k, 5 * k, 40 * k), flag)
    w.plate(top - (d * 30 + f * 23) * k, s, f, (15 * k, 5 * k, 40 * k), W.BLUE)
    w.part = "rider"
    w.plate(c + (d * 104 - f * 4) * k, f, lean, (29 * k, 18 * k, 38 * k), coat)
    w.plate(c + (d * 133 - f * 2) * k, f, d, (16 * k, 16 * k, 17 * k), W.BLUE)
    w.plate(c + (d * 149 - f * 2) * k, f, d, (17 * k, 20 * k, 13 * k), coat)
    for m in (-1, 1):
        stick(w, c + (d * 80 + s * m * 17) * k, c + (d * 46 + s * m * 21 + f * 9) * k, 11 * k, 9 * k, B)
    stick(w, c + (d * 112 + s * 17) * k, p + d * 22 * k, 8 * k, 8 * k, coat)
    horse(w, c, d, f, k, hue, coat, i)


def wheel(w):
    # the ones on the inside have to nearly stop
    for arm in range(4):
        for j in range(3):
            a = math.tau * arm / 4 + 0.10 * j
            q = 0.22 + 0.17 * j
            d = spot(a, q)
            f = turned(d, spot(a + 0.05, q) - d)
            rider(w, d, f, 0.92, arm + j, (C, B)[arm % 2], W.BLUE, (C, B)[arm % 2])


def weave(a, m):
    return 0.965 + m * 0.125 * math.cos(5 * a)


def through(w):
    # there is exactly one horse of room between each horse
    n = 20
    for m in (-1, 1):
        for i in range(n):
            a = m * (math.tau * (i + 0.25) / n) + 0.02
            d = spot(a, weave(a, m))
            e = spot(a + m * 0.02, weave(a + m * 0.02, m))
            rider(w, d, turned(d, e - d), 0.86, i, (C, B)[m > 0], W.BLUE, (C, B)[m > 0])
    for m in (-1, 1):
        for i in range(120):                                      # where each of them is going
            a = math.tau * i / 120
            d = spot(a, weave(a, m))
            e = spot(a + 0.02, weave(a + 0.02, m))
            w.part = "track"
            w.plate(d * (R + 7), d, turned(d, e - d), (14, 6, 18), (C, B)[m > 0])


def people(w):
    for row in range(4):
        q = 1.285 + 0.085 * row
        n = 46
        for i in range(n):
            a = math.tau * (i + 0.5 * (row % 2)) / n
            if (i * 7 + row * 5) % 9 == 0 or min(a, math.tau - a) < 0.24:
                continue
            d = spot(a, q)
            f = turned(d, UP)
            w.part = "crowd"
            c = d * (rise(d) + 2)
            hue = (A, W.BLUE, A, B)[(i // 4 + row) % 4]
            w.plate(c + d * 18, f, d, (31, 20, 33), hue)
            w.plate(c + d * 46, f, d, (18, 18, 19), W.BLUE)
            if i % 5 == 0:
                w.plate(c + d * 60, d, f, (29, 6, 29), C)
    for i in range(12):                                           # to a band
        a = -0.20 + 0.40 * (i % 6) / 5
        q = 1.29 + 0.13 * (i // 6)
        d = spot(a, q)
        f = turned(d, UP)
        person(w, d * (rise(d) + 3), d, f, A, C, (1.6, 1.6), 0.86)
        w.part = "horn"
        c = d * (rise(d) + 3)
        for h in range(3):
            hoop(w, c + d * 58 + f * (30 + 12 * h), W.unit(f + d * 0.3), d, 8 + 6 * h, 7, 12, 6, (C,), 0.5)


def tents(w):
    for i in range(18):
        a = math.tau * (i + 0.5) / 18
        q = 1.98 + 0.28 * (i % 2)
        d = spot(a, q)
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        w.part = "tent"
        n = 10
        for j in range(n):
            g = math.tau * j / n
            o = f * math.cos(g) + np.cross(d, f) * math.sin(g)
            v = np.cross(d, o)
            hue = (C, W.BLUE)[j % 2] if i % 2 else (B, W.BLUE)[j % 2]
            w.plate(c + o * 60 + d * 26, o, v, (50, 7, 36), hue)
            w.plate(c + o * 40 + d * 74, W.unit(d + o * 0.9), v, (52, 7, 25), hue)
        w.plate(c + d * 122, f, d, (7, 7, 56), W.BLUE)
        w.plate(c + d * 140 + f * 18, np.cross(d, f), f, (20, 5, 30), A)
    for i in range(16):                                           # the ones who are not on until later
        d = spot(math.tau * (i + 0.3) / 16, 2.62)
        f = turned(d, F * math.cos(i) + S * math.sin(i))
        horse(w, d * (rise(d) + 3), d, f, 0.95, (A, W.BLUE)[i % 2], (B, C)[i % 2], i)


def field(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S, d @ F)
        if q < 1.24:
            return ("field", (W.BLUE, A, W.BLUE, B)[math.floor(q / 0.155) % 4], False, 0)
        if q < 1.62:
            return ("stand", B, False, 0)
        return ("grass", C if (math.floor(a * 3) + math.floor(q * 4)) % 5 == 0 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wheel(w)
    through(w)
    people(w)
    tents(w)
    field(w)
    core(w)
    air.fill(w, "crown", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="feather")
    land.first(w, "rider", "flag", "mane", "horse", "horn", "man", "crowd", "track", "tent", "stand", "field", "grass", "core")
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
    "whole": look(F * 660 + S * 420 + UP * 960, UP * 470, 104, UP),
    "middle": look(spot(0.4, 0.92) * (R + 250), UP * (R + 60), 104, UP),
    "through": look(spot(0.0, 0.97) * (R + 130), spot(0.62, 0.97) * (R + 70), 104, spot(0.3, 0.97)),
    "above": look(UP * 1130 + F * 40, UP * 480, 104, F),
    "band": look(spot(0.05, 0.62) * (R + 160), spot(0.0, 1.34) * (R + 70), 104, spot(0.0, 0.9)),
    "far": look(-F * 900 + S * 480 + UP * 400, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Moire", "membrane": "Trojanhorse", "cytoplasm": ("Farriery", "layers"), "sky": "Tipis"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Centrocercus", "Space", 4), ("Opisthocomus", "Charge", 4), ("Agapornis", "Time", 4), ("Lyrebird", "Mass", 4), ("Corythosaurus", "Time", 2))]
HIVES = []
