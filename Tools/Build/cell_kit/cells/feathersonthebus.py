"""A carnival parade going round a town, with dancers inside feather costumes as wide as the street.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "feathersonthebus"
SEED = 4101
NAME = "They Will Not Let Her on the Bus"
DESCRIPTION = "Steel drums on the back of a lorry, stilts, and wings made of feathers so big that they need little wheels."
ORIGIN = {
    "maker": "one night when nobody in the town goes to bed",
    "today": "feathers, a great many feathers, and small wheels",
    "needs": "a wider street",
}
G0 = 456.0
H = W.frame([0.17, 0.95, 0.26], [0.94, -0.09, -0.33])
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


WIDE = 0.34


def fan(w, p, u, f, s, K, col, tip, n=13, wide=1.9, rows=3):
    """A back piece. It is the only thing anybody will remember."""
    for j in range(n):
        a = wide * (2 * j / (n - 1) - 1)
        v = u * math.cos(a) + s * math.sin(a)
        x = np.cross(f, v)
        long = K * (1.0 + 0.22 * math.cos(a) - 0.08 * (j % 2))
        for h in range(rows):
            r0, r1 = 0.24 + 0.76 * h / rows, 0.24 + 0.76 * (h + 1) / rows
            r = (r0 + r1) / 2 * long
            wd = 2 * r * math.sin(wide / (n - 1)) * 0.93
            w.part = "feather"
            w.plate(p + v * r - f * (4 + 22 * (r / long) ** 2), W.unit(f + v * 0.25), v, (wd, 8, (r1 - r0) * long * 0.95), (col, W.BLUE, tip)[h] if j % 2 else (col, col, tip)[h])
        w.part = "eye"
        w.plate(p + v * long * 0.89 - f * 13, W.unit(f + v * 0.25), v, (15, 8, 15), W.BLUE if j % 2 else col)


def dancer(w, b, y, k, K=1.0):
    p, u, f, s = seat(b, y)
    col, tip = ((C, B), (A, C), (B, A), (C, A))[k % 4]
    lean = 0.10 * math.sin(2.1 * k)
    u = W.unit(u + s * lean)
    s = np.cross(u, f)
    w.part = "dancer"
    for m in (-1, 1):
        w.plate(p + s * m * 16 * K + u * 30 * K + f * m * 9, f, u, (17 * K, 17 * K, 58 * K), W.BLUE)
        w.plate(p + s * m * 14 * K + u * 78 * K, f, u, (21 * K, 19 * K, 34 * K), tip)
        v = W.unit(s * m + u * 0.55)
        w.plate(p + u * 142 * K + s * m * 24 * K + v * 24 * K, f, v, (13 * K, 13 * K, 48 * K), W.BLUE)
        w.plate(p + u * 142 * K + s * m * 24 * K + v * 62 * K, f, v, (21 * K, 9 * K, 24 * K), col)
    w.plate(p + u * 104 * K, f, u, (52 * K, 28 * K, 20 * K), col)
    w.plate(p + u * 132 * K, f, u, (36 * K, 24 * K, 34 * K), W.BLUE)
    w.plate(p + u * 168 * K, f, u, (27 * K, 27 * K, 30 * K), W.BLUE)
    w.plate(p + u * 188 * K, u, f, (38 * K, 9 * K, 34 * K), col)
    for j in range(5):
        a = 0.45 * (j - 2)
        v = u * math.cos(a) + s * math.sin(a)
        w.plate(p + u * 190 * K + v * 30 * K, f, v, (13 * K, 7 * K, 42 * K), tip if j % 2 else col)
    fan(w, p + u * 128 * K - f * 26 * K, u, f, s, 205 * K, col, tip)
    for m in (-1, 1):                                             # the small wheels
        w.part = "wheel"
        w.plate(p + s * m * 72 * K - f * 34 * K + u * 12, s, f, (24, 8, 24), C if tip is not C else A)
        w.plate(p + s * m * 72 * K - f * 34 * K + u * 60 * K, f, u, (6, 6, 76 * K), W.BLUE)


def band(w, b, k):
    """Steel drums on the back of a lorry, which is going at the speed of the slowest aunt."""
    p, u, f, s = seat(b)
    w.part = "lorry"
    for i in range(3):
        w.plate(p + u * 34 + f * (i - 1.4) * 58, u, f, (112, 12, 55), W.BLUE if i % 2 else C)
        for m in (-1, 1):
            w.plate(p + u * 15 + f * (i - 1.2) * 62 + s * m * 52, s, f, (28, 10, 28), B)
    w.plate(p + u * 58 + f * 112, f, u, (96, 50, 78), C)
    w.plate(p + u * 78 + f * 139, f, s, (24, 5, 78), W.BLUE)
    for i in range(3):
        for m in (-1, 1):
            q = p + u * 42 + f * (i - 1.6) * 60 + s * m * 34
            w.part = "drum"
            for j in range(6):
                g = math.tau * j / 6
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(q + u * 44 + o * 18, o, u, (19, 5, 24), A)
            w.plate(q + u * 38, u, f, (26, 5, 26), W.BLUE)
            w.part = "person"
            person(w, q - f * 26, u, f, (B, C, W.BLUE)[(i + k) % 3], (C, A, B)[(i + m + k) % 3], (1.1, 1.3), 0.66)
    for i in range(4):
        for m in (-1, 1):
            w.part = "lorry"
            w.plate(p + u * 92 + f * (i * 56 - 112) + s * m * 56, s, u, (7, 7, 104), W.BLUE)
    for i in range(3):
        for m in (-1, 1):
            w.plate(p + u * 156 + f * (i - 1.0) * 58 + s * m * 28, W.unit(u + s * m * 0.35), f, (60, 6, 55), (B, C)[(i + (m > 0)) % 2])


def stilts(w, b, y, k):
    p, u, f, s = seat(b, y)
    T = 118 + 26 * (k % 3)
    for m in (-1, 1):
        w.part = "stilt"
        v = W.unit(u + f * m * 0.13)
        for h in range(3):
            w.plate(p + s * m * 14 + f * m * (-0.13) * T + v * (T * (h + 0.5) / 3), f, v, (14, 14, T / 3 * 0.94), (C, W.BLUE)[(h + k) % 2])
    w.part = "person"
    person(w, p + u * T, u, f, (A, B, C)[k % 3], (C, A, B)[k % 3], ((2.6, 2.6), (1.5, 0.6))[k % 2], 0.85)


def parade(w):
    N = 22
    for i in range(N):
        b = math.tau * i / N
        if i % 11 == 0:
            band(w, b, i)
        elif i % 11 in (2, 4, 6, 8, 9):
            dancer(w, b, 0.02 * math.sin(4 * i), i // 2 + i // 11, 1.0 if i % 11 != 4 else 1.35)
        elif i % 11 in (3, 7):
            for j in range(3):
                stilts(w, b + 0.02 * j, -0.17 + 0.17 * j, i + j)
        elif i % 11 == 1:
            continue
        else:
            for j in range(4):
                p, u, f, s = seat(b + 0.03 * (j % 2), -0.2 + 0.133 * j)
                w.part = "person"
                person(w, p, u, f, C if j % 2 else B, A, (1.2, 1.2), 0.78)
                w.part = "drum"
                w.plate(p + u * 40 + f * 30, f, u, (36, 30, 36), A if j % 2 else W.BLUE)
    b = math.tau * 5.0 / 22 + 0.0                                 # the bus. It is not going to happen
    d = at(b, 0.60)
    f = turned(d, at(b + 0.1, 0.60) - d)
    s = np.cross(d, f)
    c = d * (R + 6)
    for h in range(2):
        for i in range(4):
            for m in (-1, 1):
                w.part = "bus"
                w.plate(c + f * (i - 1.5) * 52 + s * m * 36 + d * (34 + 56 * h), s, f, (52, 7, 50), C)
                w.plate(c + f * (i - 1.5) * 52 + s * m * 41 + d * (42 + 56 * h), s, f, (22, 4, 34), W.BLUE)
        for m in (-1, 1):
            w.plate(c + f * m * 105 + d * (34 + 56 * h), f, s, (52, 7, 68), C if h == 0 else W.BLUE)
    for i in range(4):
        w.plate(c + f * (i - 1.5) * 52 + d * 122, d, f, (76, 7, 50), C)


def town(w):
    for m in (-1, 1):
        for i in range(34):
            b = math.tau * (i + 0.5 * (m > 0)) / 34
            d = at(b, m * 0.56)
            if m > 0 and abs((b - math.tau * 5 / 22 + math.pi) % math.tau - math.pi) < 0.30:
                continue
            f = turned(d, -UP * m)
            s = np.cross(d, f)
            c = d * (R + 1)
            wd = 66
            H = 2 + (i * 5) % 2
            col = (B, A, W.BLUE)[(i * 2 + (m > 0)) % 3]
            for h in range(H):
                q = c + d * (28 + 54 * h)
                w.part = "house"
                w.plate(q + f * 28, f, s, (52, 7, wd), col)
                for e in (-1, 1):
                    w.plate(q + s * e * wd * 0.46 - f * 4, s, f, (52, 7, 52), col)
                w.part = "window"
                for e in (-1, 1):
                    w.plate(q + f * 33 + s * e * 16, f, d, (17, 4, 32), W.BLUE if col is not W.BLUE else C)
                if h:
                    w.plate(q + f * 44 - d * 20, d, s, (24, 5, wd * 0.9), C)
                    if (i + h) % 2:
                        w.part = "person"
                        person(w, q + f * 42 - d * 17, d, f, (A, C, B)[i % 3], (C, B, W.BLUE)[i % 3], (2.6, 2.6), 0.44)
            w.part = "roof"
            for e in (-1, 1):
                w.plate(c + d * (54 * H + 14) + s * e * 18, W.unit(d + s * e * 0.75), f, (46, 7, 66), C if i % 2 else B)
        for i in range(62):
            b = math.tau * (i + 0.3 * math.sin(5 * i)) / 62
            d = at(b, m * (WIDE + 0.045 + 0.04 * (i % 2)))
            w.part = "person"
            person(w, d * (R + 4), d, turned(d, -UP * m), (A, B, W.BLUE)[i % 3], (B, C, A)[(i // 2) % 3], ((2.7, 2.7), (0.5, 2.6), (1.5, 1.5))[i % 3], 0.56)
    for i in range(11):                                           # bunting over the road
        b = math.tau * (i + 0.5) / 11
        for j in range(9):
            t = (j - 4) / 4
            d = at(b, t * 0.47)
            w.part = "bunting"
            v = turned(d, UP)
            w.plate(d * (R + 372 - 62 * (1 - t * t)), at(b + math.pi / 2), W.unit(v + d), (28, 5, 28), (C, W.BLUE, A)[j % 3])

    def paint(d, i, h):
        y = abs(lat(d))
        if y < WIDE:
            return ("road", W.BLUE if (i + h) % 7 else C, False, 0)
        if y > 1.05:
            return ("sea", A if y > 1.2 else W.BLUE, False, 0)
        return ("yard", B, (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 2, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    parade(w)
    town(w)
    core(w)
    air.fill(w, "hat", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="note")
    land.first(w, "wheel", "eye", "drum", "person", "bus", "stilt", "dancer", "feather", "window", "lorry", "roof", "house", "bunting", "road", "yard", "sea", "core")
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
    "whole": look(at(0.3, 0.42, 1150), at(0.3, 0.0, 520), 104, UP),
    "queen": look(at(1.60, 0.0, 640), at(1.143, 0.0, 650), 104, at(1.4)),
    "behind": look(at(4.1, 0.10, 690), at(4.55, 0.0, 600), 104, at(4.3)),
    "bus": look(at(1.43, 0.12, 660), at(1.43, 0.6, 520), 104, at(1.43, 0.3)),
    "under": look(at(5.35, 0.24, 540), at(5.0, -0.05, 640), 104, at(5.2)),
    "far": look(at(3.4, -0.7, 1140), at(3.4, 0.0, 500), 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Starbursts", "cytoplasm": ("Fare", "even"), "sky": "Owlposts"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Mass", 4), ("Corythosaurus", "Time", 2), ("Opisthocomus", "Space", 4), ("Agapornis", "Charge", 4), ("Theraphosa", "Time", 4))]
HIVES = []
