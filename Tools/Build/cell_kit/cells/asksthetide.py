"""An airport that is a beach, where the timetable depends on when the tide goes out.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "asksthetide"
SEED = 4161
NAME = "You Will Have to Ask the Tide"
DESCRIPTION = "There are three runways, and they are marked with poles, and twice a day they are all under the sea. It is the only airport in the world where the timetable says what time the tide is. If the sand is still wet you land in a lot of spray. People come and dig for cockles on it when the windsock is down, and when it is up they are supposed to move. There is a small building with a cafe in it, and the coastguard, and that is the tower. Come in low over the water, put your wheels down on the sand, and look out for the lady with the bucket."
ORIGIN = {
    "maker": "a bay with a great deal of sand in it, twice a day",
    "today": "three runways, a windsock, and a timetable with the moon in it",
    "needs": "somebody to tell the lady with the bucket",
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
F, S = X, Z
R = 466.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def plane(w, c, u, f, K, col, trim, nose=0.0):
    """twin propellers, and wheels that do not mind"""
    f = W.unit(f + u * nose)
    s = np.cross(u, f)
    u = np.cross(f, s)
    PR = [(-128, 7, 24), (-98, 13, 18), (-60, 21, 10), (-20, 26, 2), (20, 27, 0), (58, 26, 0), (88, 20, -3), (112, 10, -8)]
    for i in range(len(PR) - 1):
        x0, r0, h0 = PR[i]
        x1, r1, h1 = PR[i + 1]
        p, q = c + (f * x0 + u * h0) * K, c + (f * x1 + u * h1) * K
        v = W.unit(q - p)
        r = (r0 + r1) / 2 * K
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = W.unit(s * math.cos(g) + u * math.sin(g) - v * ((s * math.cos(g) + u * math.sin(g)) @ v))
            w.part = "plane"
            w.plate((p + q) / 2 + o * r, o, v, (math.tau * r / 8 * 0.92, 7, np.linalg.norm(q - p) * 0.95), trim if math.sin(g) < -0.3 else col)
        if 1 <= i <= 5:
            for m in (-1, 1):
                w.part = "glass"
                w.plate((p + q) / 2 + (s * m * (r + 5 * K) + u * 6 * K), s, v, (11 * K, 4, 17 * K), A if col is not A else W.BLUE)
    for m in (-1, 1):
        for i in range(4):
            w.part = "wing"
            w.plate(c + (f * 22 + u * 34 + s * m * (22 + 38 * i)) * K, u, s, (40 * K, 7 * K, 36 * K), trim if i % 2 else col)
        w.part = "engine"
        w.plate(c + (f * 40 + u * 27 + s * m * 58) * K, u, f, (21 * K, 21 * K, 52 * K), trim)
        for j in range(4):
            g = math.tau * j / 4 + 0.5
            o = s * math.cos(g) + u * math.sin(g)
            w.part = "prop"
            w.plate(c + (f * 71 + u * 27 + s * m * 58 + o * 17) * K, f, o, (8 * K, 4 * K, 26 * K), W.BLUE if col is not W.BLUE else C)
        w.part = "wing"
        w.plate(c + (f * -120 + u * 62 + s * m * 30) * K, u, s, (27 * K, 6 * K, 52 * K), trim)
        w.part = "wheel"
        w.plate(c + (f * 6 - u * 41 + s * m * 27) * K, s, f, (19 * K, 9 * K, 19 * K), B if col is not B else C)
        w.plate(c + (f * 6 - u * 29 + s * m * 18) * K, f, W.unit(u - s * m * 0.6), (7 * K, 7 * K, 24 * K), W.BLUE)
    w.part = "wing"
    w.plate(c + (f * -118 + u * 46) * K, s, W.unit(u - f * 0.4), (36 * K, 6 * K, 56 * K), trim)
    w.part = "wheel"
    w.plate(c + (f * 86 - u * 38) * K, s, f, (15 * K, 8 * K, 15 * K), B if col is not B else C)


def landing(w):
    d = spot(0.0, 0.03)
    f = turned(d, F)
    s = np.cross(d, f)
    c = d * (R + 70)
    plane(w, c, d, f, 1.45, A, C, 0.10)
    for m in (-1, 1):                                             # it is still quite wet
        for i in range(9):
            for j in range(3):
                g = 0.35 + 0.42 * j
                q = W.unit(d * R - f * (18 + 30 * i) + s * m * (34 + 7 * i))
                w.part = "spray"
                w.plate(q * (R + 9 + (8 + 7 * i) * math.sin(g) * 1.3) + s * m * (6 + 7 * i) * math.cos(g), s, W.unit(q * math.sin(g) + s * m * math.cos(g) - f * 0.4), (13, 5, 19 + 2 * i), A if (i + j) % 2 else W.BLUE)
    d = spot(1.75, 0.50)
    f = turned(d, spot(2.6, 0.5) - d)
    plane(w, d * (R + 53), d, f, 1.0, C, W.BLUE)
    s = np.cross(d, f)
    for i in range(7):
        q = W.unit(d * R - s * (54 + 34 * i) + f * 9 * math.sin(2 * i))
        w.part = "people"
        person(w, q * (R + 3), q, turned(q, d - q), (A, B, W.BLUE)[i % 3], (C, W.BLUE, A)[i % 3], (0.6, 0.6), 0.62)
        w.part = "case"
        w.plate(q * (R + 13) + f * 24, f, d, (17, 9, 21), (C, A, B)[i % 3])


def field(w):
    for k, a in enumerate((0.0, 1.05, 2.10)):                     # three of them, so that there is one for every wind
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        for i in range(-6, 7):
            for m in (-1, 1):
                d = W.unit(UP + (o * i * 0.125 + t * m * 0.135))
                if any(np.linalg.norm(d - q) < 0.05 for q in DONE):
                    continue
                DONE.append(d)
                w.part = "pole"
                for h in range(2):
                    w.plate(d * (R + 19 + 33 * h), o, d, (9, 9, 31), C if h else W.BLUE)
    c = spot(4.45, 0.52)                                          # there is a cafe in it, and that is also the tower
    f = turned(c, UP)
    s = np.cross(c, f)
    b = c * (R + 2)
    for i in range(5):
        for m in (-1, 1):
            w.part = "house"
            w.plate(b + s * (i - 2) * 46 + f * m * 34 + c * 23, f, s, (42, 8, 44), W.BLUE if i % 2 else B)
            w.part = "glass"
            w.plate(b + s * (i - 2) * 46 + f * m * 40 + c * 26, f, s, (18, 5, 30), A)
            w.part = "roof"
            w.plate(b + s * (i - 2) * 46 + f * m * 20 + c * 56, W.unit(c + f * m * 0.5), s, (50, 7, 44), C)
    for m in (-1, 1):
        w.part = "house"
        w.plate(b + s * m * 115 + c * 23, s, f, (42, 8, 62), B)
        for h in range(4):
            w.part = "tower"
            w.plate(b + s * 34 + f * m * 17 + c * (74 + 42 * h), f, c, (40, 7, 40), W.BLUE if h % 2 else C)
            w.plate(b + s * (34 + m * 20) + c * (74 + 42 * h), s, c, (28, 7, 40), W.BLUE if h % 2 else C)
    w.part = "glass"
    for j in range(6):
        g = math.tau * j / 6
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(b + s * 34 + c * 236 + o * 30, W.unit(o - c * 0.3), c, (30, 6, 34), A)
    w.part = "roof"
    w.plate(b + s * 34 + c * 260, c, f, (62, 9, 62), C)
    for i in range(4):                                            # and that is up, so you ought to move
        w.part = "sock"
        q = spot(5.2, 0.44)
        e = turned(q, -F * 0.6 + S * 0.8)
        g2 = np.cross(q, e)
        w.plate(q * (R + 22 + 40 * i), e, q, (9, 9, 38), W.BLUE)
        r = 17 - 3 * i
        for j in range(5):
            g = math.tau * j / 5
            o = q * math.cos(g) + g2 * math.sin(g)
            w.plate(q * (R + 160) + e * (18 + 28 * i) + o * r, o, e, (r * 1.2, 4, 26), C if i % 2 else W.BLUE)


def cockles(w):
    for k in range(26):
        a = 0.4 + 2.4 * k
        d = spot(a, 0.68 + 0.30 * ((k * 0.618) % 1.0))
        if any(d @ q > math.cos(0.15) for q in SEEN):
            continue
        SEEN.append(d)
        f = turned(d, spot(a + 0.8, 0.8) - d)
        s = np.cross(d, f)
        w.part = "people"
        q = d * (R + 3)
        for m in (-1, 1):
            w.plate(q + d * 18 + s * m * 8, f, d, (11, 12, 34), B)
        v = W.unit(f + d * 0.25)                                  # they have been like that since six
        w.plate(q + d * 44 + f * 12, W.unit(d - f * 0.3), v, (27, 18, 40), (A, C, W.BLUE)[k % 3])
        w.plate(q + d * 48 + f * 41, d, f, (17, 16, 17), W.BLUE if k % 3 != 2 else C)
        w.plate(q + d * 57 + f * 43, d, f, (25, 6, 25), (C, A, B)[k % 3])
        w.plate(q + d * 27 + f * 33 + s * 10, f, d, (8, 8, 36), (A, C, W.BLUE)[k % 3])
        w.part = "case"
        w.plate(q + d * 13 - s * 29 + f * 14, d, f, (21, 22, 21), C if k % 3 != 1 else A)
    for k in range(420):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.40 or any(d @ q > math.cos(0.215) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        if n % 3 == 0:                                            # a hill, with a house on it, and sheep
            c = d * (R + 1)
            for h in range(3):
                r = 62 - 17 * h
                for j in range(7 - h):
                    g = math.tau * (j + 0.5 * h) / (7 - h)
                    o = f * math.cos(g) + s * math.sin(g)
                    w.part = "island"
                    w.plate(c + d * (15 + 25 * h) + o * r, W.unit(o + d * 0.9), W.unit(np.cross(d, o)), (34, 10, math.tau * r / (7 - h) * 0.93), B if h % 2 else C)
            w.plate(c + d * 88, f, s, (30, 26, 36), W.BLUE)
            for m in (-1, 1):
                w.plate(c + d * 110 + f * m * 10, W.unit(d + f * m * 0.8), s, (24, 6, 42), B)
        else:
            for i in range(3):
                for j in range(3):
                    w.part = "wave"
                    w.plate(d * (R + 14 + 9 * (j == 1)) + f * (i - 1) * 34 + s * (j - 1) * 24, W.unit(d + s * (j - 1) * 0.6), f, (24, 7, 32), W.BLUE if j == 1 else A)


def paint(d, i, h):
    r = math.acos(max(-1, min(1, d @ UP)))
    if r < 1.02:
        return ("sand", C if h % 3 == 0 else W.BLUE, False, 0)
    return ("sea", (A, B, A, W.BLUE)[h % 4], r > 1.3 and (i + 2 * h) % 2 == 0, 0)


def rise(d):
    r = math.acos(max(-1, min(1, d @ UP)))
    return R - 6 + (4 * math.sin(48 * r) if r < 1.02 else -4)


def bay(w):
    DONE.clear()
    SEEN.clear()
    SEEN.append(spot(1.75, 0.50))
    SEEN.append(spot(4.45, 0.52))
    field(w)
    cockles(w)


def beach(w):
    ground(w, rise, 46, paint)


DONE, SEEN = [], []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bay(w)
    landing(w)
    beach(w)
    core(w)
    air.fill(w, "crab", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="shell")
    land.first(w, "prop", "glass", "wheel", "engine", "wing", "plane", "case", "people", "sock", "pole", "tower", "roof", "house", "spray", "island", "wave", "sand", "sea", "core")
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
    "whole": look(F * 560 - S * 700 + UP * 860, UP * 500, 104, UP),
    "landing": look(spot(0.35, 0.62) * 580, UP * (R + 66), 104, UP),
    "behind": look(spot(2.9, 0.62) * 640, UP * (R + 60), 104, spot(3.0, 0.3)),
    "cafe": look(spot(4.9, 0.98) * 590, spot(4.45, 0.45) * 575, 104, spot(4.6, 0.6)),
    "boarding": look(spot(1.15, 0.62) * 560, spot(1.85, 0.5) * 520, 104, spot(1.5, 0.6)),
    "far": look(F * -760 - S * 660 + UP * 420, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Windcups", "membrane": "Sandcastles", "cytoplasm": ("Moorings", "streams"), "sky": "Highwatermark"}
FLORA = [
    {"species": "SeaHolly", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SeaDragon", "Mass", 4), ("HorseshoeCrab", "Space", 4), ("BoxJelly", "Charge", 4), ("Puffer", "Time", 4), ("CombJelly", "Space", 4))]
HIVES = []
