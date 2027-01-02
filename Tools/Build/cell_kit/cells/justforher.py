"""A whole railway kept going for one girl, who gets on at seven minutes past seven.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "justforher"
SEED = 4143
NAME = "There Is Only the One Passenger"
DESCRIPTION = "They were going to close the station. Nobody lived there any more, and it was a long way from anywhere, and it was always snowing. Then somebody noticed that there was a girl on the platform every morning, going to school. So they kept it. There are signals, and a man to sweep the snow, and a stove in the waiting room, and a train with four carriages and three hundred seats, and it stops for her, and it brings her home again. They changed the timetable to go with her lessons. Go in along the empty carriages, and out over the snow to the platform with one light on."
ORIGIN = {
    "maker": "a railway that nobody goes on any more",
    "today": "one girl, who goes to school",
    "needs": "a train, every morning, for as long as she needs it",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.02, 0.39])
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


B0 = 0.8                                                          # where she is standing
Q = 1.35


def coach(w, b, k, last):
    """three hundred seats, and all of them are free"""
    p, u, f, s = seat(b, 0.0)
    c = p + u * 26
    L, D, H = 208.0, 94.0, 112.0
    n = 5
    for i in range(n):
        x = (i - 2) * L / n
        for m in (-1, 1):
            w.part = "coach"
            w.plate(c + f * x + s * m * D / 2 + u * 20, s, f, (40, 8, L / n * 0.96), C)
            w.plate(c + f * x + s * m * D / 2 + u * 88, s, f, (16, 8, L / n * 0.96), C if i % 2 else W.BLUE)
            w.plate(c + f * (x + L / n / 2) + s * m * D / 2 + u * 62, s, u, (8, 8, 36), W.BLUE) if i < n - 1 else None
            w.plate(c + f * x + s * m * D * 0.27 + u * 106, W.unit(u + s * m * 0.45), f, (55, 8, L / n * 0.96), B)
            w.part = "seat"
            q = c + f * x + s * m * D * 0.30
            w.plate(q + u * 23, u, s, (24, 9, 29), A)
            w.plate(q + u * 41 - f * 13, f, s, (33, 7, 29), A)
        w.part = "coach"
        w.plate(c + f * x + u * 1, u, f, (D, 7, L / n * 0.96), W.BLUE if i % 2 else B)
        if i % 2 == 0:
            w.part = "lamp"
            w.plate(c + f * x + u * 97, u, f, (15, 7, 15), A)
    for e in (-1, 1):
        for m in (-1, 1):
            w.part = "coach"
            w.plate(c + f * e * L / 2 + s * m * D * 0.36 + u * 49, f, u, (24, 7, 92), C)
            for z in (-1, 1):
                w.part = "wheel"
                w.plate(c + f * (e * L * 0.32 + z * 19) + s * m * 37 - u * 13, s, f, (27, 8, 27), B)


def engine(w, b):
    p, u, f, s = seat(b, 0.0)
    c = p + u * 26
    for i in range(6):
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = s * math.cos(g) + u * math.sin(g)
            w.part = "engine"
            w.plate(c + f * (i * 34 - 44) + u * 47 + o * 38, o, f, (28, 9, 32), B if i % 5 else C)
    w.plate(c + f * 146 + u * 47, f, u, (54, 8, 54), C)
    w.plate(c + f * 154 + u * 47, f, u, (20, 8, 20), A)
    for h in range(3):
        w.part = "engine"
        w.plate(c + f * 104 + u * (101 + 21 * h), f, u, (25 + 5 * h, 25 + 5 * h, 20), B if h < 2 else C)
    for m in (-1, 1):
        w.plate(c - f * 88 + s * m * 45 + u * 47, s, f, (92, 8, 58), C)
        for i in range(4):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(c + f * (i * 52 - 70) + s * m * 46 + u * 2, s, f * math.cos(g) + u * math.sin(g), (38, 8, 38), A)
        w.part = "engine"
        w.plate(c + f * 162 + s * m * 21 - u * 11, W.unit(f + s * m * 0.5 + u * 0.5), W.unit(s - f * m * 0.5), (34, 8, 44), C)
    w.plate(c - f * 88 + u * 104, u, f, (100, 8, 72), W.BLUE)
    w.part = "driver"
    person(w, c - f * 92 + u * 8 + s * 20, u, W.unit(f + s * 0.4), W.BLUE, B, (2.8, 1.3), 0.86)
    for i in range(12):                                           # and that is what the whole valley looks at
        t = i / 11
        q, u2, f2, s2 = seat(b + (104 - 620 * t) / R, 0.0)
        o = s2 * math.sin(2.4 * i) * 26 * (0.4 + t)
        w.part = "steam"
        w.plate(q + u2 * (205 + 190 * t ** 0.7) + o, W.unit(u2 + o * 0.02), f2, (34 + 42 * t, 17, 40 + 32 * t), W.BLUE)


def girl(w):
    n = 9
    for i in range(n):                                            # a platform for two hundred
        p, u, f, s = seat(B0 + (i - 4) * 0.095, 0.235)
        w.part = "platform"
        w.plate(p + u * 22, u, f, (82, 12, 44), W.BLUE if i % 2 else B)
        w.plate(p + u * 9 - s * (41 if s @ UP > 0 else -41), UP, f, (26, 8, 43), W.BLUE)
    p, u, f, s = seat(B0 + 0.02, 0.215)
    out = -s if s @ UP > 0 else s                                 # towards the train
    c = p + u * 29
    w.part = "girl"                                               # with a hat that her gran knitted
    K = 1.0
    for m in (-1, 1):
        w.plate(c + f * m * 8 + u * 13, out, u, (12, 13, 26), B)
    w.plate(c + u * 42, out, u, (40, 26, 36), C)
    w.plate(c + u * 69, out, u, (21, 21, 19), W.BLUE)
    w.plate(c + u * 82, u, f, (26, 13, 26), A)
    w.plate(c + u * 94, u, f, (12, 11, 12), C)
    w.plate(c - out * 21 + u * 44, out, u, (28, 15, 29), A)
    w.plate(c + out * 14 + u * 58, out, f, (9, 8, 36), A)
    p, u, f, s = seat(B0 - 0.10, 0.22)
    w.part = "light"
    for h in range(5):
        w.plate(p + u * (45 + 38 * h), f, u, (10, 10, 36), B)
    w.plate(p + u * 232, u, f, (56, 9, 56), C)
    w.plate(p + u * 216, u, f, (28, 20, 28), A)
    p, u, f, s = seat(B0 + 0.24, 0.23)                            # he does it twice a day, for her
    w.part = "sweeper"
    person(w, p + u * 29, u, -f, A, C, (1.4, 1.0), 0.70)
    w.plate(p + u * 58 - f * 25, W.unit(f - u * 0.6), W.unit(u + f * 0.6), (5, 5, 76), W.BLUE)
    p, u, f, s = seat(B0 - 0.18, 0.37)                            # a waiting room, with a stove going
    s = s if s @ UP > 0 else -s
    for m in (-1, 1):
        for i in range(3):
            w.part = "room"
            w.plate(p + f * m * 62 + s * (i - 1) * 27 + u * 38, f, u, (25, 7, 74), W.BLUE if i != 1 else C)
        for i in range(4):
            if m < 0 and i in (1, 2):
                continue
            w.plate(p + s * m * 42 + f * (i - 1.5) * 31 + u * 38, s, u, (29, 7, 74), W.BLUE)
        w.part = "eaves"
        w.plate(p + s * m * 25 + u * 91, W.unit(u + s * m * 0.7), f, (62, 9, 152), B)
    w.part = "stove"
    w.plate(p + u * 21 + s * 17, f, u, (26, 26, 40), C)
    for h in range(4):
        w.plate(p + u * (56 + 29 * h) + s * 17, f, u, (9, 9, 27), C)
    w.plate(p + u * 21 - s * 2, s, u, (15, 6, 15), A)


def track(w):
    b1 = B0 - 0.10
    engine(w, b1 + 0.40)
    for k in range(4):
        coach(w, b1 - 0.02 - 0.505 * k, k, k == 3)
    n = 110
    for i in range(n):
        p, u, f, s = seat(math.tau * i / n, 0.0)
        w.part = "sleeper"
        w.plate(p + u * 0, u, UP, (13, 7, 112), B)
        for m in (-1, 1):
            w.part = "rail"
            w.plate(p + u * 7 + s * m * 37, u, f, (8, 7, math.tau * R / n * 0.95), W.BLUE)
    for k in range(5):
        p, u, f, s = seat(B0 + 0.75 + 0.95 * k, -0.165)
        w.part = "signal"
        for h in range(5):
            w.plate(p + u * (18 + 37 * h), f, u, (9, 9, 35), W.BLUE)
        w.plate(p + u * 178 + UP * 34, f, W.unit(UP - u * (0.5 if k else -0.5)), (21, 6, 62), C)
        w.plate(p + u * 178, f, u, (17, 13, 17), A)


def snow(w):
    SEEN.clear()
    d0 = W.unit(at(B0, 0.40))
    for k in range(270):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(lat(e)) < 0.27 or e @ d0 > math.cos(0.50) or any(e @ q > math.cos(0.175) for q in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, -UP * np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        if n % 9 == 5:                                            # everybody has gone from these
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 28 + e * 23, f, s, (43, 7, 72), B)
                w.plate(c + s * m * 39 + e * 23, s, f, (43, 7, 48), B)
                w.part = "eaves"
                w.plate(c + f * m * 18 + e * 59, W.unit(e + f * m * 0.8), s, (44, 12, 88), W.BLUE)
            continue
        H = 3 + n % 2
        for h in range(H):
            r = 40 - 9 * h
            for j in range(5):
                g = math.tau * (j + 0.5 * h) / 5
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "fir"
                w.plate(c + e * (45 + 33 * h) + o * r * 0.8, W.unit(o + e * 0.6), W.unit(e - o * 0.6), (r * 1.08, 6, 38), (A, W.BLUE, B)[(n + h) % 3])
        w.plate(c + e * 13, f, e, (13, 13, 27), B)
    d = W.unit(at(B0 + math.pi, 0.42))                            # the school
    f = turned(d, -UP)
    s = np.cross(d, f)
    c = d * (R + 1)
    for h in range(2):
        for i in range(5):
            for m in (-1, 1):
                w.part = "school"
                w.plate(c + s * (i - 2) * 46 + f * m * 45 + d * (28 + 54 * h), f, d, (43, 8, 51), C if i % 2 else W.BLUE)
        for m in (-1, 1):
            for i in range(2):
                w.plate(c + s * m * 118 + f * (i - 0.5) * 44 + d * (28 + 54 * h), s, d, (41, 8, 51), W.BLUE)
    for m in (-1, 1):
        for i in range(4):
            w.plate(c + f * m * 27 + s * (i - 1.5) * 62 + d * 126, W.unit(d + f * m * 0.7), s, (68, 9, 60), B)
    w.plate(c + d * 172, f, d, (32, 32, 56), W.BLUE)
    w.plate(c + d * 208, d, f, (44, 11, 44), A)

    def paint(e, i, h):
        return ("snow", W.BLUE if (i + 3 * h) % 4 else A, abs(lat(e)) > 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    girl(w)
    track(w)
    snow(w)
    core(w)
    air.fill(w, "lamp", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "girl", "light", "sweeper", "stove", "driver", "lamp", "seat", "wheel", "signal", "engine", "coach", "steam", "rail", "sleeper", "room", "platform", "school", "eaves", "house", "fir", "snow", "core")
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
    "whole": look(at(B0 + 0.1, 0.60, 1090), at(B0, 0.0, 520), 104, at(B0)),
    "her": look(at(B0 + 0.33, 0.34, 610), at(B0 - 0.03, 0.19, 530), 104, at(B0 + 0.2)),
    "carriage": look(at(B0 - 0.29, 0.0, 566), at(B0 + 0.02, 0.0, 556), 104, at(B0 - 0.2)),
    "platform": look(at(B0 - 0.42, 0.29, 620), at(B0 + 0.1, 0.20, 530), 104, at(B0 - 0.2)),
    "engine": look(at(B0 + 0.95, -0.20, 660), at(B0 + 0.35, 0.0, 550), 104, at(B0 + 0.6)),
    "far": look(at(B0 - 1.4, -0.70, 1130), at(B0 - 0.9, 0.0, 480), 104, at(B0 - 1.0)),
}
PARTS = {"nucleus": "Railway", "membrane": "Rails", "cytoplasm": ("Snowday", "even"), "sky": "Longviaduct"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaloceros", "Mass", 2), ("Mammuthus", "Space", 2), ("MuskOx", "Time", 2), ("Elasmotherium", "Charge", 2), ("Walrus", "Mass", 2))]
HIVES = []
