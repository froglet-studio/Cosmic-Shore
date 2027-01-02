"""Fat silver balloons with fins, each tied to a lorry by a steel wire, all over a city in the dark.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlyballoons"
SEED = 4284
NAME = "There Is Nobody Up There, It Is Only Balloons"
DESCRIPTION = "They look like enormous fish. There is one over every street, and there is nobody in any of them, because all they have to do is to stay up there on their wires so that nothing can fly underneath. When the wind gets up they pull, and one of them has got away and gone off over the park with its wire taking the chimney pots with it. All the lights are out down in the streets except for the searchlights. Fly in and out of the wires over the roofs, right round the biggest one, and then after the one that got away"
ORIGIN = {
    "maker": "somebody who had seen a fish asleep",
    "today": "silver cloth, gas, and a long wire",
    "needs": "a night with no wind",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.30], [0.94, 0.16, 0.34])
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


BIG = UP * (R + 400)


def rise(d):
    return R + 2


def water(d):
    return abs(d @ S - 0.20 * math.sin(2.0 * math.atan2(d @ F, d @ UP)) - 0.42)


def blimp(w, c, u, f, k, hue, n, rows, sail=C):
    # they look like enormous fish
    s = np.cross(u, f)
    w.part = "fin"
    for a in (-1, 1):
        for j in range(3):
            v = W.unit(-f * 0.75 + s * a * 0.8)
            w.plate(c - f * (112 + 24 * j) * k + s * a * (34 + 22 * j) * k + u * 5 * k, W.unit(u + s * a * 0.2), v, (44 * k, 15 * k, (62 - 12 * j) * k), sail)
    for j in range(3):
        w.plate(c - f * (120 + 26 * j) * k - u * (35 + 20 * j) * k, s, W.unit(-f - u * 0.6), (36 * k, 15 * k, (52 - 8 * j) * k), sail)
    w.part = "body"
    r = [0.0] * rows
    for i in range(rows):
        q = (i + 0.5) / rows
        r[i] = 62 * math.sin(math.pi * q ** 0.72) ** 0.62 * k
    long = 330.0 * k
    for i in range(rows):
        x = long * (0.5 - (i + 0.5) / rows)
        a = (r[i + 1] - r[i]) if i < rows - 1 else -r[i] * 0.8
        b = (r[i] - r[i - 1]) if i else r[i] * 0.8
        hoop(w, c + f * x, f, u, r[i], n if r[i] > 26 * k else max(6, n - 4), long / rows * 0.96, 8 * min(1.0, k * 1.2), (hue,) if i % 3 else (hue, W.BLUE), 0.62 * (a + b) / 2 / (long / rows) * 1.5, 0.5 * (i % 2))
    w.plate(c + f * (long / 2 + 3 * k), f, u, (26 * k, 8 * k, 26 * k), W.BLUE)


def rope(w, a, b, n, t, hue, bow=0.0):
    v = W.unit(b - a)
    o = W.unit(np.cross(v, F + S * 0.3))
    long = float(np.linalg.norm(b - a))
    w.part = "wire"
    for i in range(n):
        q0, q1 = i / n, (i + 1) / n
        p = a + (b - a) * q0 + o * bow * math.sin(math.pi * q0)
        e = a + (b - a) * q1 + o * bow * math.sin(math.pi * q1)
        w.plate((p + e) / 2, W.unit(np.cross(e - p, F + S * 0.3)), W.unit(e - p), (t, t, float(np.linalg.norm(e - p)) * 0.97), hue)


def lorry(w, d, f, hue, n):
    s = np.cross(d, f)
    c = d * (R + 4)
    w.part = "lorry"
    w.plate(c + d * 24, d, f, (48, 11, 112), W.BLUE)
    w.plate(c + f * 38 + d * 45, d, f, (46, 34, 34), hue)
    w.plate(c + f * 63 + d * 32, d, f, (40, 20, 22), hue)
    for m in (-1, 1):
        for x in (-36, 34):
            w.plate(c + s * m * 22 + f * x + d * 11, s, f, (22, 9, 22), hue)
    hoop(w, c - f * 18 + d * 42, s, f, 15, 7, 34, 6, (C, W.BLUE))
    for j in range(2):
        person(w, c - f * (70 + 14 * j) + s * (34 - 68 * j), d, f, (B, W.BLUE)[j], C, (1.9, 1.9) if n % 2 else (2.7, 0.5), 0.9)


def fleet(w):
    d = UP
    f = turned(d, F + S * 0.45)
    blimp(w, BIG, W.unit(d + f * 0.10), W.unit(f - d * 0.10), 1.25, A, 14, 13)
    rope(w, BIG - d * 84, d * (R + 60) - f * 24, 8, 10, C, 12)
    lorry(w, d, turned(d, F * 0.2 + S), B, 0)
    made = [UP]
    n = 0
    for i in range(90):
        z = 0.90 - 1.84 * (i + 0.5) / 90
        d = spot(2.399963 * i + 0.9, math.acos(z))
        if any(d @ e > (0.76 if e is UP else 0.84) for e in made) or water(d) < 0.15:
            continue
        made.append(d)
        n += 1
        t = turned(d, F * 0.9 + S * 0.45 + 0.2 * UP * math.sin(n))    # they all point into the wind
        h = 205 + 36 * (n % 4)
        k = 0.58 + 0.07 * (n % 3)
        c = d * (R + h) - t * 40
        blimp(w, c, d, t, k, C if n % 3 == 1 else A, 9, 8, B if n % 3 == 1 else C)
        rope(w, c - d * 60 * k, d * (R + 54), 5, 7, C, 9)
        lorry(w, d, turned(d, np.cross(d, t)), (B, A)[n % 2], n)
    return made


def away(w):
    # and one of them has got away
    d = spot(-0.6, 0.80)
    t = turned(d, F * 0.4 - S + UP * 0.3)
    c = d * (R + 470)
    u = W.unit(d + t * 0.4)
    t = W.unit(t - u * (t @ u))
    blimp(w, c, u, t, 0.85, C, 10, 9, B)
    p = c - d * 50
    e = W.unit(d - t * 0.42) * (R + 130)
    rope(w, p, e, 9, 8, C, 46)
    w.part = "pot"
    for j in range(5):
        q = e + (p - e) * 0.05 * j + t * 20 * math.sin(3 * j)
        hoop(w, q - d * 22 * (j % 2), W.unit(d + t * math.sin(2 * j)), F, 11, 6, 26, 6, (B,), 0.1)


def lights(w):
    for i, (a, q, x, y) in enumerate(((1.35, 0.72, 0.5, 0.2), (2.9, 0.95, -0.4, 0.35), (4.5, 0.85, 0.3, -0.5), (3.7, 1.75, 0.5, 0.4), (0.4, 1.9, -0.5, -0.3))):
        d = spot(a, q)
        f = turned(d, UP)
        v = W.unit(d + f * x + np.cross(d, f) * y)
        w.part = "lamp"
        hoop(w, d * (R + 34), v, f, 24, 8, 34, 9, (C,))
        w.plate(d * (R + 12), d, f, (56, 16, 56), B)
        w.part = "beam"
        for j in range(8):
            hoop(w, d * (R + 34) + v * (56 + 52 * j), v, f, 19 + 5.5 * j, 7, 34, 4.5, (W.BLUE,), -0.10, 0.3 * j)


def city(w, made):
    keep = []
    n = 0
    for i in range(640):
        z = 0.985 - 1.96 * (i + 0.5) / 640
        d = spot(2.399963 * i, math.acos(z))
        if water(d) < 0.15 or any(d @ e > 0.988 for e in made) or any(d @ e > 0.9755 for e in keep):
            continue
        keep.append(d)
        n += 1
        f = turned(d, F + 0.2 * S)
        s = np.cross(d, f)
        c = d * (R + 2)
        if n % 23 == 9:
            w.part = "dome"
            for h in range(3):
                w.plate(c + d * (20 + 38 * h), d, f, (84 - 8 * h, 34, 84 - 8 * h), W.BLUE)
            for h in range(4):
                g = math.pi / 2 * (h + 0.5) / 4
                hoop(w, c + d * (118 + 52 * math.sin(g)), d, f, 46 * math.cos(g), max(5, int(11 * math.cos(g))), 23, 8, (B,), 1.6 * math.tan(g) if g < 1.2 else 3.0)
            w.plate(c + d * 184, d, f, (9, 32, 9), C)
            continue
        tall = 1 + (7 * n) % 3
        hue = (B, W.BLUE, C, W.BLUE, W.BLUE)[n % 5]
        w.part = "house"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * m * 27 + d * (20 + 38 * h), f, s, (36, 8, 72), hue)
                w.plate(c + s * m * 36 + d * (20 + 38 * h), s, f, (36, 8, 44), hue)
        w.part = "roof"
        for m in (-1, 1):
            w.plate(c + f * m * 21 + d * (38 * tall + 24), W.unit(d + f * m * 0.9), s, (44, 7, 78), B if hue != B else W.BLUE)
        w.part = "chimney"
        w.plate(c + s * 26 + d * (38 * tall + 60), f, d, (13, 13, 32), C if n % 3 == 0 else W.BLUE)


def everything(w):
    away(w)
    made = fleet(w)
    lights(w)
    city(w, made)


def streets(w):
    def paint(d, i, h):
        if water(d) < 0.09:
            return ("river", A, False, 0)
        return ("street", W.BLUE if (i + h) % 4 else C, (i + 2 * h) % 2 == 0 and d @ UP < 0.7, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    everything(w)
    streets(w)
    core(w)
    air.fill(w, "balloon", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="car")
    land.first(w, "hat", "man", "fin", "body", "wire", "pot", "lorry", "lamp", "beam", "chimney", "dome", "roof", "house", "river", "street", "core")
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
    "whole": look(F * 820 - S * 480 + UP * 940, UP * 580, 104, UP),
    "big": look(BIG + F * 300 + S * 60 - UP * 130, BIG - F * 40, 104, UP),
    "wires": look(spot(2.2, 0.95) * (R + 170), spot(2.9, 1.35) * (R + 190), 104, spot(2.4, 1.0)),
    "roofs": look(spot(4.2, 0.62) * (R + 150), spot(5.1, 0.9) * (R + 250), 104, spot(4.4, 0.7)),
    "away": look(spot(-0.6, 0.62) * (R + 330) + S * 60, spot(-0.6, 0.80) * (R + 430), 104, UP),
    "far": look(-F * 940 + S * 420 + UP * 420, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Balloons", "membrane": "Lethimoutabit", "cytoplasm": ("Cinders", "layers"), "sky": "Downtown"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapejara", "Charge", 2), ("Fregata", "Time", 4), ("Colugo", "Space", 4), ("Snakefly", "Mass", 4), ("Merops", "Charge", 4))]
HIVES = []
