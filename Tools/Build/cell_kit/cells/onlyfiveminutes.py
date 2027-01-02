"""A hundred and fifty wild ponies swimming across from one island to the other, with only their heads out.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlyfiveminutes"
SEED = 4244
NAME = "Only the Noses Are Out"
DESCRIPTION = "A hundred and fifty wild ponies swimming across from one island to the other, with only their heads out. They do it once a year when the tide has stopped, which it does for about five minutes. There are boats on both sides, and people up to their waists, and forty thousand people in the mud who have been there since it was dark. The first one out of the water gets a rosette. Nobody has told the ponies about the bridge."
ORIGIN = {
    "maker": "two islands, and grass that is always better on the other one",
    "today": "salt water",
    "needs": "a tide that stops",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.20], [0.95, 0.05, 0.30])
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


def L(t, q, h=0.0):
    # round the world at t, and q of the way over to one side
    return ((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)) * (R + h)


def along(t):
    return F * math.cos(t) - UP * math.sin(t)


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


SHORE = 0.50


def edge(t, m):
    return SHORE + 0.05 * math.sin(3 * t + m) + 0.03 * math.sin(7 * t)


def rise(d):
    t = math.atan2(d @ F, d @ UP)
    q = math.asin(max(-1.0, min(1.0, d @ S)))
    m = 1 if q > 0 else -1
    out = abs(q) - edge(t, m)
    if out < 0:
        return R - 3 + 5 * math.sin(15 * t + 9 * q)
    return R + 4 + 30 * min(1.0, out / 0.3) + 8 * math.sin(6 * t + 5 * q) * min(1.0, out / 0.4)


def nose(w, t, q, k, hue, n):
    # everything else is underneath, going very fast
    d = W.unit(L(t, q))
    f = turned(d, -S + along(t) * 0.25 * math.sin(1.7 * n))
    s = np.cross(d, f)
    c = d * (R + 6)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "pony"
    w.plate(at(4, 0, 24), W.unit(f - d * 0.9), W.unit(d + f * 0.9), (17 * k, 22 * k, 48 * k), hue)
    w.plate(at(38, 0, 47), W.unit(d + f * 0.16), W.unit(f - d * 0.16), (18 * k, 19 * k, 38 * k), hue)
    w.plate(at(63, 0, 42), W.unit(d + f * 0.16), W.unit(f - d * 0.16), (14 * k, 14 * k, 14 * k), W.BLUE)
    for m in (-1, 1):
        w.plate(at(22, m * 7, 64), f, W.unit(d + s * m * 0.3), (7 * k, 5 * k, 14 * k), hue)
    w.plate(at(-32, 0, 7), d, f, (24 * k, 9 * k, 42 * k), hue)
    w.part = "mane"
    w.plate(at(-9, 0, 34), W.unit(-f + d * 0.9), W.unit(d + f * 0.9), (7 * k, 9 * k, 40 * k), B if hue is not B else C)
    w.part = "wake"
    for m in (-1, 1):
        for j in range(2):
            v = W.unit(-f + s * m * 0.55)
            w.plate(at(16 - 34 * j, m * (20 + 19 * j), 3), d, v, (9 * k, 7, 34 * k), W.BLUE)


def swim(w):
    n = 0
    for row in range(8):
        for i in range(11):
            t = (i - 5) * 0.150 + 0.05 * math.sin(2.3 * row + i) + 0.05 * (row % 2)
            q = 0.40 - 0.113 * row + 0.030 * math.sin(1.9 * i + row)
            if abs(t) > 0.66 - 0.03 * abs(row - 4) or q < -0.42 + 0.05 * abs(i - 4):
                continue
            n += 1
            nose(w, t, q, 1.0 if n % 5 else 0.72, C, n)
    for i in range(16):                                           # these have not noticed yet that it is wet
        t = (i % 8 - 3.5) * 0.15 + 0.06 * (i // 8)
        q = 0.60 + 0.15 * (i // 8) + 0.02 * math.sin(3 * i)
        d = W.unit(L(t, q))
        horse(w, d * (rise(d) + 4), d, turned(d, -S), 0.80, C, B, i)
    for i in range(9):                                            # and this one has won
        t = (i - 4) * 0.13 if i else 0.02
        q = -0.60 - 0.09 * (i % 2) - (0.08 if i == 4 else 0)
        d = W.unit(L((i - 4) * 0.135, q))
        horse(w, d * (rise(d) + 4), d, turned(d, -S + along(0) * 0.2 * math.sin(i)), 1.05 if i == 4 else 0.80, C, A if i == 4 else B, i)
        if i == 4:
            w.part = "rosette"
            f = turned(d, -S)
            p = d * (rise(d) + 92) + f * 44
            hoop(w, p, f, d, 24, 9, 17, 7, (A, W.BLUE), 1.2)
            w.plate(p + f * 6, f, d, (24, 8, 24), A)


def looking(w):
    for i in range(44):                                           # since it was dark
        for m in (-1,):
            t = -1.15 + 2.3 * (i + 0.5) / 44
            q = -0.90 - 0.075 * (i % 4) - 0.02 * math.sin(3 * i)
            d = W.unit(L(t * (1 + 0.25 * (i % 4)), q))
            person(w, d * (rise(d) + 3), d, turned(d, S), (B, A, W.BLUE)[i % 3], (C, B, A)[i % 3], (2.6, 2.6) if i % 5 == 0 else (0.4, 2.5) if i % 3 == 0 else (0.5, 0.5), 0.80 if i % 6 else 0.5)
    for m in (-1, 1):                                             # keep in between
        for i in range(8):
            q = -0.42 + 0.12 * i
            t = m * (0.80 + 0.03 * math.sin(2 * i))
            d = W.unit(L(t, q))
            f = turned(d, -S)
            boat(w, d * (R + 4), d, f, 0.92, (A, B)[i % 2], i)
    for i in range(20):                                           # and all of the ones that only came to look
        t = 1.12 + 4.05 * i / 19
        q = 0.33 * math.sin(2.4 * i)
        if abs(t - math.pi) < 0.17:
            continue
        d = W.unit(L(t, q))
        boat(w, d * (R + 4), d, turned(d, -along(t) if t < math.pi else along(t)), 1.1, (B, A)[i % 2], i)


def boat(w, c, d, f, k, hue, n):
    s = np.cross(d, f)
    w.part = "boat"
    for x in range(5):
        r = (17, 20, 20, 15, 6)[x]
        for m in (-1, 1):
            w.plate(c + (f * (x - 2) * 27 + s * m * r + d * (15 + (3 if x > 2 else 0))) * k, W.unit(s * m - d * 0.35 + f * (0.3 if x > 2 else 0)), W.unit(f - s * m * (0.3 if x > 2 else 0)), (25 * k, 7 * k, 27 * k), hue)
    w.plate(c - (f * 66 - d * 15) * k, f, s, (25 * k, 7 * k, 34 * k), hue)
    person(w, c + (f * (-20) + d * 10) * k, d, turned(d, f + s * 0.7 * (-1) ** n), W.BLUE, C, (2.5, 0.5) if n % 2 else (1.3, 1.3), 0.72 * k)


def bridge(w):
    # nobody has told them
    n = 26
    for i in range(n):
        q = -0.68 + 1.36 * (i + 0.5) / n
        h = 74 + 92 * math.cos(q / 0.68 * math.pi / 2)
        g = -0.68 + 1.36 * (i + 1.0) / n
        v = L(math.pi, g, 74 + 92 * math.cos(g / 0.68 * math.pi / 2)) - L(math.pi, q, h)
        d = W.unit(L(math.pi, q))
        f = W.unit(v)
        s = np.cross(d, f)
        u = np.cross(f, s)
        u = u if u @ d > 0 else -u
        w.part = "bridge"
        w.plate(L(math.pi, q, h), u, f, (78, 9, 1.36 * (R + h) / n * 0.94), W.BLUE)
        for m in (-1, 1):
            w.plate(L(math.pi, q, h) + s * m * 41 + u * 14, s, f, (20, 7, 1.36 * (R + h) / n * 0.94), B)
        if i % 4 == 2:
            for m in (-1, 1):
                for y in range(max(1, int(h / 48))):
                    w.plate(d * (R + (y + 0.5) * h / max(1, int(h / 48)) - 3) + s * m * 27, f, d, (15, 15, h / max(1, int(h / 48)) * 0.9), B)
        if i % 3 == 1:
            w.part = "car"
            p = L(math.pi, q, h) + s * 18 * (-1) ** i + u * 17
            w.plate(p, u, f, (28, 16, 46), A if i % 2 else C)
            w.plate(p + u * 14, u, f, (23, 11, 24), W.BLUE)


def islands(w):
    for m in (-1, 1):
        for i in range(30):
            q = 0.66 + 0.80 * ((i + 0.5) / 30) ** 0.8
            t = 2.399963 * i + (0.5 if m > 0 else 0.0)
            x = (t + math.pi) % math.tau - math.pi
            if abs(x) < 1.1 and (q < 1.0 if m > 0 else q < 1.22):
                continue
            d = W.unit(L(t, m * q))
            c = d * (rise(d) + 2)
            f = turned(d, along(t))
            s = np.cross(d, f)
            w.part = "trunk"
            w.plate(c + d * 44, f, d, (12, 12, 88), B)
            w.part = "pine"
            hoop(w, c + d * 94, d, f, 30, 7, 32, 12, (A, W.BLUE, W.BLUE), 0.5, 0.4 * i)
            hoop(w, c + d * 122, d, f, 16, 5, 28, 12, (A,), 0.7)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        q = math.asin(max(-1.0, min(1.0, d @ S)))
        out = abs(q) - edge(t, 1 if q > 0 else -1)
        if out < 0:
            return ("sea", A if math.sin(15 * t + 9 * q) > 0.6 and abs(t) > 0.95 else W.BLUE, (i + 2 * h) % 4 == 0 and abs(t) > 1.6, 0)
        if out < 0.13:
            return ("mud", C, False, 0)
        return ("marsh", B if (i + h) % 3 == 0 else W.BLUE, (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    swim(w)
    looking(w)
    bridge(w)
    islands(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "rosette", "man", "pony", "mane", "horse", "wake", "boat", "car", "bridge", "trunk", "pine", "sea", "mud", "marsh", "core")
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
    "whole": look(S * 420 + UP * 960 + F * 260, UP * 480, 104, UP),
    "noses": look(L(0.03, -0.30, 66), L(0.0, 0.25, 26), 104, W.unit(L(0, 0))),
    "above": look(UP * 1000 + S * 60, UP * 480, 104, S),
    "in": look(L(0.42, 0.95, 190), L(0.05, 0.35, 20), 104, W.unit(L(0.2, 0.6))),
    "out": look(L(0.45, -0.98, 170), L(0.0, -0.45, 40), 104, W.unit(L(0.2, -0.7))),
    "bridge": look(-UP * 900 - F * 420 + S * 200, -UP * 520, 104, -F),
}
PARTS = {"nucleus": "Horses", "membrane": "Foam", "cytoplasm": ("Farriery", "layers"), "sky": "Nothingtoday"}
FLORA = [
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tursiops", "Mass", 2), ("Thunnus", "Space", 4), ("Firefish", "Time", 4), ("WhaleShark", "Charge", 2), ("AngelShark", "Charge", 4))]
HIVES = []
