"""The morning when everybody in the whole town throws coloured powder at everybody else.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "doyoudothepowder"
SEED = 4264
NAME = "Do Not Wear Your Good Shirt"
DESCRIPTION = "The morning when everybody in the whole town throws coloured powder at everybody else. It starts at about eight. By nine you cannot tell who anybody is, and that is really the point of it. There are people on the roofs with buckets. Somebody's grandmother has got a water pump the length of a bus stop and she is not taking prisoners. It gets in your teeth. It is all over the cows. At noon it just stops, and everybody goes home and is a sort of brown, and says sorry for last year."
ORIGIN = {
    "maker": "the end of the winter",
    "today": "powder, in all of the colours",
    "needs": "a shirt that you do not like",
}
G0 = 456.0
H = W.frame([0.30, 0.90, 0.30], [0.88, 0.20, 0.42])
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


def rise(d):
    return R + 2


def blast(w, c, u, f, r, hue, n, seed):
    # it gets in your teeth
    s = np.cross(u, f)
    w.part = "powder"
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = 2.399963 * i + seed
        o = u * z + (f * math.cos(a) + s * math.sin(a)) * math.sqrt(1 - z * z)
        k = r * (0.72 + 0.42 * math.sin(3.7 * i + seed) ** 2)
        g = 2.9 * r / math.sqrt(n)
        w.plate(c + o * k, o, W.unit(np.cross(o, u + f * 0.31)), (g, g * 0.38, g * 1.05), hue)
        if i % 4 == 0:
            w.plate(c + o * k * 1.55, o, W.unit(np.cross(o, s + f * 0.2)), (g * 0.42, g * 0.30, g * 0.42), hue)


def everybody(w):
    n = 0
    for i in range(240):
        z = 1 - 2 * (i + 0.5) / 240
        a = 2.399963 * i
        d = spot(a, math.acos(z))
        if lane(d) > 0.115:
            continue
        n += 1
        k = 0.95 + 0.1 * math.sin(i)
        f = turned(d, F * math.cos(2.4 * i) + S * math.sin(2.4 * i) + UP * 0.1)
        hue = (A, B, C)[(n * 5) % 3]
        person(w, d * (R + 4), d, f, hue, (B, C, A)[(n * 7) % 3], ((2.6, 0.7), (1.6, 1.6), (0.6, 2.6), (2.7, 2.7))[n % 4], k)
        if n % 4 == 0:                                            # at everybody else
            s = np.cross(d, f)
            w.part = "throw"
            for j in range(6):
                p = d * (R + 88 + 34 * j - 5 * j * j) + f * (46 + 27 * j)
                w.plate(p + s * 8 * math.sin(j * 2 + n), W.unit(d + f * math.sin(j)), f, (13 + 5 * j, 9 + 3 * j, 14 + 5 * j), hue)


def lane(d):
    """How far it is from the middle of the nearest street: three rings of street that cross."""
    return min(abs(d @ v) for v in WAYS)


WAYS = [W.unit(v) for v in (F + UP * 0.2, S * 1.0 + F * 0.15, UP * 0.55 + F * 0.6 + S * 0.62)]


def houses(w):
    n = 0
    for i in range(330):
        z = 1 - 2 * (i + 0.5) / 330
        a = 2.399963 * i + 0.4
        d = spot(a, math.acos(z))
        g = lane(d)
        if g < 0.19 or g > 0.31 and i % 3:
            continue
        n += 1
        if n % 3 == 2:
            continue
        near = min(WAYS, key=lambda v: abs(d @ v))
        f = turned(d, near * (-1 if d @ near > 0 else 1))
        s = np.cross(d, f)
        c = d * (R + 2)
        tall = 2 + n % 3
        for h in range(tall):
            w.part = "house"
            for m in (-1, 1):
                w.plate(c + f * m * 24 + d * (30 + 56 * h), f, d, (54, 8, 50), W.BLUE)
                w.plate(c + s * m * 30 + d * (30 + 56 * h), s, d, (38, 8, 50), W.BLUE)
            w.part = "splat"                                      # it is all over everything
            hue = (A, B, C)[(n + h) % 3]
            for j in range(3):
                w.plate(c + f * 32 + s * (17 * (j - 1)) + d * (28 + 56 * h + 13 * math.sin(3 * j + n)), f, W.unit(d + s * math.sin(j + n)), (17 + 6 * (j % 2), 6, 24), hue if j != 1 else (C, A, B)[(n + h) % 3])
        w.part = "roof"
        w.plate(c + d * (62 * tall - 4 * tall + 10), d, f, (74, 8, 66), (B, C, A)[n % 3])
        if n % 3 == 0:                                            # with buckets
            p = c + d * (58 * tall + 18)
            person(w, p, d, f, (C, A, B)[n % 3], W.BLUE, (2.3, 1.6), 0.75)
            w.part = "pour"
            for j in range(5):
                w.plate(p + f * (46 + 10 * j) - d * (34 * j - 24 + 3 * j * j), W.unit(f + d * 0.3 * j), W.unit(d - f * 0.2), (24 + 5 * j, 11, 30), (C, A, B)[n % 3])


def clouds(w):
    for i, (a, q, h, r) in enumerate(((0.3, 0.35, 330, 92), (2.4, 0.55, 250, 74), (4.3, 0.62, 300, 84), (0.9, 1.25, 300, 88), (3.0, 1.4, 270, 80), (5.1, 1.35, 330, 95), (0.0, 2.1, 280, 82), (2.1, 2.2, 320, 90), (4.2, 2.25, 270, 78))):
        d = spot(a, q)
        blast(w, d * (R + h), d, turned(d, UP), r, (A, B, C)[i % 3], 46, i)


def grandmother(w):
    # she is not taking prisoners
    d = W.unit(UP + F * 0.12)
    f = turned(d, F + S * 0.5)
    s = np.cross(d, f)
    c = d * (R + 4)
    person(w, c, d, f, C, W.BLUE, (1.2, 1.2), 1.9)
    p = c + d * 96 + f * 62
    w.part = "pump"
    for j in range(5):
        hoop(w, p + f * 29 * j, f, d, 15, 8, 27, 7, (A, W.BLUE)[j % 2: j % 2 + 1], 0.0)
    w.part = "pour"
    for j in range(13):
        x = 160 + 27 * j
        h = 96 + 9 * j - 1.35 * j * j
        r = 12 + 2.6 * j
        for m in range(3):
            g = math.tau * m / 3 + j
            w.plate(c + f * x + d * h + (d * math.cos(g) + s * math.sin(g)) * r * 0.8, W.unit(d * math.cos(g) + s * math.sin(g)), W.unit(f - d * 0.02 * j), (r, 8, 24), B if m else A)


def cows(w):
    for i, (a, q) in enumerate(((1.9, 0.72), (4.0, 1.05), (0.7, 1.75), (3.3, 1.9), (5.5, 2.4))):
        d = spot(a, q)
        f = turned(d, F * math.sin(i) + S * math.cos(i) + UP * 0.2)
        s = np.cross(d, f)
        c = d * (R + 4)
        k = 1.15
        w.part = "cow"
        for x in (-34, 0, 34):
            w.plate(c + (f * x + d * 58) * k, d, f, (42 * k, 40 * k, 32 * k), (A, C, B)[(x // 34 + 1 + i) % 3])
        w.plate(c + (f * 68 + d * 78) * k, W.unit(d + f * 0.4), W.unit(f - d * 0.4), (22 * k, 20 * k, 34 * k), W.BLUE)
        for m in (-1, 1):
            stick(w, c + (f * 58 + s * m * 12 + d * 92) * k, c + (f * 60 + s * m * 28 + d * 112) * k, 6, 6, C)
            for x in (-36, 34):
                w.plate(c + (f * x + s * m * 13 + d * 18) * k, f, d, (11 * k, 11 * k, 33 * k), W.BLUE)


def ground_(w):
    def paint(d, i, h):
        g = lane(d)
        if g < 0.165:
            k = math.sin(9 * d @ F + 4 * d @ S) + math.sin(8 * d @ S - 7 * d @ UP + 1) + math.sin(10 * d @ UP + 5 * d @ F + 2)
            return ("street", A if k > 0.9 else B if k < -0.9 else C if abs(k) < 0.22 else W.BLUE, False, 0)
        return ("yard", W.BLUE, (i + 2 * h) % 2 == 0 and g > 0.24, 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    grandmother(w)
    clouds(w)
    everybody(w)
    cows(w)
    houses(w)
    ground_(w)
    core(w)
    air.fill(w, "balloon", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "hat", "pump", "pour", "throw", "man", "cow", "powder", "splat", "house", "roof", "street", "yard", "core")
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
    "whole": look(S * 620 + F * 520 + UP * 880, UP * 440, 104, UP),
    "pump": look(UP * 640 + F * 330 + S * 300, UP * 560 + F * 60, 104, UP),
    "street": look(W.unit(S * 0.98 + UP * 0.1) * (R + 210), W.unit(S * 0.7 + UP * 0.8 - F * 0.16) * (R + 70), 104, W.unit(S + UP)),
    "cloud": look(spot(5.0, 1.0) * (R + 180), spot(5.1, 1.4) * (R + 330), 104, spot(5.0, 1.2)),
    "above": look(UP * 1140 + F * 60, UP * 480, 104, F),
    "far": look(-F * 900 - S * 380 + UP * 360, UP * 120, 104, UP),
}
PARTS = {"nucleus": "Balloons", "membrane": "Carpstreamers", "cytoplasm": ("Orchard", "clumps"), "sky": "Skyrockets"}
FLORA = [
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Fritillary", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Charge", 2), ("Tarsier", "Mass", 4), ("Colinus", "Time", 4), ("Olm", "Space", 4), ("Gallus", "Time", 4))]
HIVES = []
