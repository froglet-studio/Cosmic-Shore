"""A beach from above in August, all umbrellas, with one free place.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "parasolbeach"
SEED = 4010
NAME = "There Is a Space by the Bin"
DESCRIPTION = "Three hundred umbrellas, in rows, and everybody was here by seven. There is one place left on the whole beach. You can see why. The wasps can see why as well."
ORIGIN = {
    "maker": "a train that got in at ten to seven",
    "today": "three hundred umbrellas and a bin",
    "needs": "a peg for your nose",
}
G0 = 456.0
H = W.frame([0.12, 0.94, 0.32], [0.90, 0.10, -0.42])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y                                                            # inland; the sea is on the other side
S1, S2 = X, Z
SHORE = -0.10


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


def edge(d):
    a = math.atan2(d @ S2, d @ S1)
    return d @ UP - SHORE - 0.045 * math.sin(3 * a) - 0.02 * math.sin(7 * a)


def rise(d):
    q = edge(d)
    if q < 0:
        return 462 + 9 * math.sin(26 * q) * min(1.0, -8 * q)
    return 464 + 16 * min(1.0, 2 * q)


def beach(w):
    def paint(d, i, h):
        q = edge(d)
        if q < -0.02:
            s = math.sin(26 * q)
            return ("sea", B if s > 0.1 else W.BLUE, False, 0) if q > -0.62 else ("sea", A if h % 2 else W.BLUE, (i + h) % 3 == 0, 0)
        if q < 0.05:
            return ("foam", W.BLUE, False, 0)
        return ("sand", W.BLUE if (i + h) % 7 else C, (i * 2 + h) % 9 == 0, 0)
    ground(w, rise, 36, paint)


BIN = spot(0.62, 0.52)


def parasol(w, d, hue, K, lean, a):
    """Eight pieces and a stick, and it will go inside out at half past three."""
    x, y = W.tangent_pair(d)
    u = W.unit(d + (x * math.cos(a) + y * math.sin(a)) * lean)
    e, g = W.tangent_pair(u)
    c = d * (rise(d) + 6)
    w.part = "stick"
    w.plate(c + u * 41 * K, e, u, (6, 6, 80 * K), W.BLUE)
    top = c + u * 88 * K
    for j in range(8):
        b = math.tau * (j + 0.5) / 8
        o = e * math.cos(b) + g * math.sin(b)
        t = np.cross(u, o)
        w.part = "parasol"
        w.plate(top + o * 32 * K - u * 13 * K, W.unit(u + o * 0.5), t, (21 * K, 5, 17 * K), hue if j % 4 else W.BLUE)
    w.plate(top - u * 2 * K, u, e, (30 * K, 5, 30 * K), hue)


def umbrellas(w):
    rows = 5
    for h in range(rows):
        lat = 0.17 + 0.222 * h
        n = round(math.tau * 478 * math.cos(lat) / 104)
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = spot(a, lat)
            if edge(d) < 0.12 or d @ BIN > math.cos(0.19):
                continue
            hue = (A, C, B, A, C, A)[h]
            parasol(w, d, hue, 1.5 + 0.12 * math.sin(5 * i + h), 0.16, 2.2 * i + h)
            if (i + h) % 2 == 0:                                  # feet
                e = spot(a + 0.055 / max(0.2, math.cos(lat)), lat - 0.10)
                f = W.unit(-UP - e * (-UP @ e))
                s = np.cross(e, f)
                w.part = "towel"
                w.plate(e * (rise(e) + 10), e, f, (42, 5, 92), (B, A, C)[h % 3])
                w.part = "legs"
                for z in (-1, 1):
                    w.plate(e * (rise(e) + 18) + f * 10 + s * z * 10, e, f, (11, 12, 60), W.BLUE)


def bin_(w):
    """It was emptied on Thursday."""
    d = BIN
    x, y = W.tangent_pair(d)
    c = d * (rise(d) + 6)
    drum(w, "bin", c, c + d * 84, 27, 35, 9, B)
    for j in range(11):
        b = 2.4 * j
        o = x * math.cos(b) + y * math.sin(b)
        w.part = "rubbish"
        w.plate(c + d * (88 + 9 * (j % 4)) + o * 6 * math.sqrt(j), W.unit(d + o), x, (19, 13, 22), (C, W.BLUE, A)[j % 3])
        w.plate(c + d * 12 + o * (44 + 3 * j), W.unit(d + o * 0.4), y, (17, 10, 20), (A, W.BLUE, C)[j % 3])
    for j in range(17):                                           # wasps
        b = 2.4 * j
        t = 0.5 * j
        q = c + d * (128 + 9 * j) + (x * math.cos(b) + y * math.sin(b)) * (34 + 26 * abs(math.sin(t)))
        f = x * -math.sin(b) + y * math.cos(b)
        w.part = "wasp"
        w.plate(q, d, f, (11, 11, 13), C)
        w.plate(q - f * 13, d, f, (9, 9, 11), B)
        w.plate(q + d * 9, W.unit(d + f * 0.4), np.cross(d, f), (9, 3, 30), W.BLUE)
    e, f = d, W.unit(-UP - d * (-UP @ d))
    q = W.unit(d * 478 + np.cross(d, f) * 62)                     # and here is the place
    f = turned(q, f)
    w.part = "free"
    w.plate(q * (rise(q) + 19), q, f, (46, 7, 88), A)


def people(w):
    for k in range(34):                                           # in it, up to there
        a = 2.399963 * k
        d = spot(a, -0.24 - 0.028 * (k % 8))
        if edge(d) > -0.05:
            continue
        f = turned(d, (UP, -UP, S1, S2)[k % 4])
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        w.part = "bather"
        w.plate(c + d * 10, f, s, (27, 15, 31), (C, B, A)[k % 3])
        w.plate(c + d * 31, f, s, (17, 17, 17), W.BLUE)
        for z in (-1, 1):
            w.plate(c + d * 25 + s * z * 25, f, W.unit(s * z + d * (0.9 if k % 3 else -0.1)), (8, 8, 30), (C, B, A)[k % 3])
        if k % 5 == 0:
            for j in range(9):
                b = math.tau * j / 9
                e = f * math.cos(b) + s * math.sin(b)
                w.part = "ring"
                w.plate(c + e * 33 + d * 5, e, np.cross(d, e), (15, 13, 22), C if j % 2 else W.BLUE)
    for k in range(16):                                           # looking for somewhere, with everything under one arm
        a = math.tau * k / 16 + 0.2
        d = spot(a, 0.055 + 0.02 * math.sin(3 * a))
        if edge(d) < 0.05:
            continue
        f = turned(d, np.cross(UP, d) * (1 if k % 3 else -1))
        c = d * (rise(d) + 7)
        w.part = "walking"
        person(w, c, d, f, (B, C, A)[k % 3], (A, W.BLUE, C)[k % 3], (0.7, 1.3), 0.86)
        if k % 2:
            w.plate(c + d * 55 + np.cross(d, f) * 24, d, f, (13, 13, 92), (C, A)[k % 4 // 2])


def pier(w):
    """The station is up here. The next one is at five past, and nobody is getting on it."""
    d = UP
    c = d * 482
    for z in (-1, 1):
        for i in range(5):
            w.part = "station"
            w.plate(c + S2 * z * 42 + S1 * (i - 2) * 46 + d * 34, S2, S1, (60, 7, 43), B if i % 2 else W.BLUE)
        w.plate(c + S1 * z * 115 + d * 34, S1, S2, (66, 7, 80), B)
        w.part = "roof"
        w.plate(c + S2 * z * 33 + d * 92, W.unit(d + S2 * z * 0.8), S1, (66, 8, 262), C)
    for j in range(4):
        o = (S1, S2, -S1, -S2)[j]
        w.part = "clock"
        w.plate(c + d * 164 + o * 20, o, d, (86, 7, 33), B)
        w.plate(c + d * 184 + o * 26, o, d, (28, 5, 28), A)
        w.plate(c + d * 226 + o * 13, W.unit(o + d * 0.5), W.unit(d - o * 0.5), (30, 6, 42), C)


def sky(w):
    """An aeroplane with something written behind it, and nobody has looked up."""
    n = 26
    for i in range(n):
        a = 2.2 + 1.9 * i / n
        o = W.unit((S1 * math.cos(a) + S2 * math.sin(a)) + UP * 0.72)
        v = turned(o, np.cross(UP, o))
        s = np.cross(o, v)
        w.part = "banner"
        w.plate(o * (905 + 7 * math.sin(1.1 * i)), W.unit(np.cross(v, o)), v, (112, 6, 51), (C, C, W.BLUE)[i % 3])
    a = 2.2 + 1.9 * 1.12
    o = W.unit((S1 * math.cos(a) + S2 * math.sin(a)) + UP * 0.72)
    v = turned(o, np.cross(UP, o))
    s = np.cross(o, v)
    w.part = "aeroplane"
    w.plate(o * 905, o, v, (29, 29, 122), A)
    w.plate(o * 928 + v * 14, o, s, (42, 7, 208), A)
    w.plate(o * 911 - v * 58, o, s, (24, 6, 74), A)
    w.plate(o * 930 - v * 58, s, o, (28, 6, 38), A)
    w.plate(o * 905 + v * 66, v, s, (12, 6, 92), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bin_(w)
    people(w)
    umbrellas(w)
    pier(w)
    sky(w)
    beach(w)
    core(w)
    air.fill(w, "shell", "washing", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="brolly")
    land.first(w, "free", "wasp", "rubbish", "bather", "ring", "walking", "legs", "parasol", "stick", "towel", "bin", "clock", "roof", "station", "aeroplane", "banner", "foam", "sand", "sea", "core")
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
    "whole": look(S1 * 760 + UP * 620 + S2 * 560, UP * 60, 104, UP),
    "bin": look(BIN * 640 + turned(BIN, -UP) * 240 + np.cross(BIN, turned(BIN, UP)) * 90, BIN * 520, 98, BIN),
    "rows": look(spot(1.9, 0.35) * 640, spot(2.5, 0.62) * 510, 106, spot(2.1, 0.45)),
    "sea": look(spot(4.2, -0.42) * 640, spot(4.4, 0.10) * 500, 106, spot(4.2, -0.1)),
    "station": look(UP * 830 + S1 * 380 + S2 * 260, UP * 540, 100, UP),
    "far": look(-S1 * 900 - UP * 200 - S2 * 520, UP * 60, 106, UP),
}
PARTS = {"nucleus": "Balloons", "membrane": "Lostproperty", "cytoplasm": ("Fairground", "clumps"), "sky": "Parasol"}
FLORA = [
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Mass", 2), ("Scallop", "Time", 4), ("Balistoides", "Space", 4), ("Remora", "Charge", 4), ("Fregata", "Space", 4))]
HIVES = []
