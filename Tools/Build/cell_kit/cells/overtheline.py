"""A mountain railway that runs under long sheds so the avalanche goes over the top of it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "overtheline"
SEED = 3946
NAME = "Let It Go Over"
DESCRIPTION = "A train with a great snow plough comes out of a wooden shed on a mountain, and an avalanche pours down over the roof of the shed."
ORIGIN = {
    "maker": "a man who had been late in the winter",
    "today": "a roof for a train",
    "needs": "somebody to look up the hill first",
}
G0 = 456.0
H = W.frame([0.12, 0.97, -0.20], [0.96, -0.08, 0.25])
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


LINE, SLOPE = 0.02, 0.52
GAP = tuple(range(57, 60)) + tuple(range(0, 5)) + (22, 23, 24, 42, 43)
FALLS = ((0.95, 0.20), (3.35, 0.24), (5.15, 0.17))


def rise(d):
    """A round mountain with its feet at the railway and its head up there."""
    a = math.asin(max(-1, min(1, float(d @ Y))))
    q = math.atan2(d @ Z, d @ X)
    return 474 + (92 + 22 * math.sin(3 * q) + 12 * math.sin(7 * q + 1)) * smooth(0.20, SLOPE, a) * (1 - 0.65 * smooth(0.75, 1.4, a)) - 8 * smooth(-0.1, -0.35, a)


def spot(q, lat):
    d = dirn(q, lat)
    f = W.unit(frame(q)[1])
    up = np.cross(d, f)
    return d, f, up if up @ Y > 0 else -up


def sheds(w):
    """It is a very strong roof, and it slopes, and that is the whole trick."""
    n = 60
    L = math.tau * 560 / n
    for i in range(n):
        q = math.tau * i / n
        if i in GAP:
            continue
        d, f, up = spot(q, LINE)
        w.part = "shed"
        for g, (y, h) in enumerate(((74, 654), (22, 634), (-30, 614), (-82, 594))):
            w.plate(d * h + up * y, W.unit(d - up * 0.39), f, (54, 13, L * 0.94), C if g % 2 == i % 2 else B)
        if i % 2 == 0:                                            # posts on the side where you can see out
            w.part = "post"
            for h in range(3):
                w.plate(d * (494 + 30 * h) - up * 74, f, d, (16, 16, 28), C)
            w.plate(d * 584 - up * 20, W.unit(d - up * 0.39), up, (13, 13, 100), W.BLUE)
        w.part = "back"
        for h in range(3):
            w.plate(d * (510 + 42 * h) + up * 84, up, f, (40, 13, L * 0.92), W.BLUE if (i + h) % 3 else B)


def track(w):
    n = 90
    for i in range(n):
        d, f, up = spot(math.tau * i / n, LINE)
        w.part = "track"
        for z in (-1, 1):
            w.plate(d * 492 + up * z * 19, d, f, (7, 9, math.tau * 492 / n * 0.97), A)
        w.part = "sleeper"
        w.plate(d * 484, d, up, (13, 6, 68), W.BLUE)


def train(w):
    """There is a wedge on the front as big as a house."""
    for k in range(6):
        q = 0.02 - 0.255 * k
        d, f, up = spot(q, LINE)
        c = d * 500
        hue = (C, A, A, B, B, A)[k]
        w.part = "train"
        for z in (-1, 1):
            w.plate(c + up * z * 31 + d * 42, up, f, (58, 10, 116), hue)
        w.plate(c + d * 76, d, f, (68, 9, 118), W.BLUE if hue != W.BLUE else A)
        w.plate(c + d * 14, d, f, (56, 9, 118), W.BLUE)
        for z in (-1, 1):
            w.plate(c + f * z * 58 + d * 42, f, up, (54, 8, 50), hue)
        for x in (-38, 0, 38):
            for z in (-1, 1):
                w.part = "wheel"
                w.plate(c + f * x + up * z * 30 + d * 1, up, f, (17, 7, 24), B if hue != B else C)
        if k in (1, 3, 4):
            for z in (-1, 1):
                w.part = "window"
                for x in (-34, 0, 34):
                    w.plate(c + f * x + up * z * 38 + d * 52, up, f, (20, 5, 22), C if hue != C else A)
    d, f, up = spot(0.185, LINE)
    c = d * 500
    for z in (-1, 1):                                             # the wedge
        for h in range(3):
            w.part = "plough"
            w.plate(c + up * z * (24 + 6 * h) + d * (12 + 33 * h) - f * 2, W.unit(up * z + f * 0.72 + d * 0.20), W.unit(f - up * z * 0.72), (31, 10, 78), C if h % 2 == 0 else B)
    for i in range(46):                                           # out of the way
        z = 1 if i % 2 else -1
        t = (i // 2) / 23
        o = c + f * (18 - 120 * t) + up * z * (62 + 205 * t) + d * (70 + 330 * t - 330 * t * t) + d * 15 * math.sin(5 * i)
        v = W.unit(-f * 120 + up * z * 205 + d * (330 - 660 * t))
        w.part = "spray"
        w.plate(o, W.unit(np.cross(v, f) + d * 0.4 * math.sin(i)), v, (22 + 15 * t, 7, 40), W.BLUE if i % 3 else A)


def avalanche(w, q0, wide, k):
    """Here it comes. Do not stop knitting."""
    rows = 15
    for r in range(rows):                                         # one sheet of it, all the way down
        t = r / (rows - 1)
        lat = 0.66 - 0.98 * t
        half = wide * (0.42 + 0.58 * t ** 0.7)
        n = max(3, round(2 * half * 600 / 50))
        for i in range(n):
            q = q0 + half * (2 * (i + 0.5) / n - 1)
            d, f, up = spot(q, lat)
            y = lat - LINE
            h = max(rise(d) + 14, 0 if y < -0.17 else 676 + 215 * y if abs(y) < 0.17 else 0)
            if y <= -0.15:                                        # and over the edge
                h = max(rise(d) + 16, 636 - 1250 * (-0.15 - y) ** 1.35)
            h += 7 * math.sin(3 * i + 2 * r)
            n_ = W.unit(d - up * (0.35 if y > -0.15 else 0.9))
            w.part = "slide"
            w.plate(d * h, n_, f, (48 if r else 40, 9, 2 * half * 600 / n * 0.94), (W.BLUE, A, W.BLUE)[(r + k) % 3])
    for i in range(11):                                           # and the front of it, which is mostly noise
        q = q0 + wide * 1.15 * (2 * i / 10 - 1)
        lat = -0.40 - 0.13 * (i % 2)
        d, f, up = spot(q, lat)
        R = 40 + 13 * ((i * 0.618) % 1)
        c = d * (rise(d) + R * 0.7 + 74 * (i % 3 == 1))
        for j, o in enumerate(W.fibonacci(22)):
            if o @ d < -0.45:
                continue
            w.part = "billow"
            w.plate(c + o * R, o, W.tangent_pair(o)[0], (R * 0.62, 7, R * 0.62), A if i % 3 == 0 else W.BLUE)



def slides(w):
    for k, (q0, wide) in enumerate(FALLS):
        avalanche(w, q0, wide, k)


def trees(w):
    for i in range(90):
        q = 2.39996 * i
        lat = 0.30 + 0.78 * ((i * 0.618) % 1) if i % 3 else -0.42 - 0.55 * ((i * 0.618) % 1)
        if any(abs(math.remainder(q - a, math.tau)) < b + 0.10 for a, b in FALLS) and lat < 0.75:
            continue
        d, f, up = spot(q, lat)
        c = d * (rise(d) + 4)
        x, y = W.tangent_pair(d)
        K = 0.85 + 0.35 * ((i * 0.41) % 1)
        w.part = "trunk"
        w.plate(c + d * 9 * K, x, d, (9, 9, 18), W.BLUE)
        for h, r in enumerate((34, 21)):
            for j in range(4):
                o = x * math.cos(math.tau * j / 4) + y * math.sin(math.tau * j / 4)
                w.part = "pine"
                w.plate(c + d * (38 + 44 * h) * K + o * r * 0.62 * K, W.unit(o + d * 0.42), np.cross(d, o), (40 * K, 6, r * 1.05 * K), A if h == 1 else B)
        if i % 4 == 0:
            e = W.unit(d + x * 0.09)
            w.sow(e * (rise(e) + 2), e, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])
    d, f, up = spot(0.20, -0.36)                                    # the man who has to go and look
    for i, (hue, arms) in enumerate(((C, (2.8, 2.8)), (A, (0.5, 0.5)))):
        c = W.unit(d * 470 + f * 64 * i)
        w.part = "people"
        person(w, c * (rise(c) + 4), c, W.unit(up - c * (up @ c)), hue, B, arms, 1.2)


def mountain(w):
    def paint(d, i, h):
        a = math.asin(max(-1, min(1, float(d @ Y))))
        if a > 0.72:
            return ("snow", A if (i + h) % 3 == 0 else W.BLUE, (i + h) % 4 == 0, 0)
        if a > 0.17:
            return ("rock", (B, W.BLUE, C, B)[(i // 2 + h) % 4], False, 0)
        return ("snow", W.BLUE if (i + h) % 4 else A, a < -0.8 and (i + h) % 3 == 0, 0)
    ground(w, rise, 32, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    train(w)
    slides(w)
    sheds(w)
    track(w)
    trees(w)
    mountain(w)
    core(w)
    air.fill(w, "snowman", "train", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="flake")
    land.first(w, "people", "window", "wheel", "plough", "train", "spray", "slide", "billow", "post", "shed", "back", "track", "sleeper", "trunk", "pine", "snow", "rock", "core")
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
    "whole": look(dirn(0.62, -0.42) * 1070, dirn(0.5, 0.18) * 400, 106, Y),
    "plough": look(dirn(0.44, -0.13) * 625, dirn(0.10, 0.03) * 565, 106, dirn(0.3, 0)),
    "shed": look(dirn(1.42, -0.03) * 545, dirn(1.05, 0.02) * 540, 108, dirn(1.2, 0)),
    "over": look(dirn(1.45, -0.32) * 790, dirn(0.95, 0.06) * 620, 106, dirn(1.2, 0.1)),
    "top": look(dirn(3.35, 1.0) * 880, dirn(3.35, 0.05) * 620, 104, dirn(3.35, 0.4)),
    "far": look(dirn(4.3, 0.30) * 1070, Y * 40, 106, Y),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Longspoon", "cytoplasm": ("Trainset", "disc"), "sky": "Longviaduct"}
FLORA = [
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ram", "Mass", 4), ("Elasmotherium", "Charge", 2), ("Bison", "Time", 2), ("Stag", "Time", 2), ("Moose", "Mass", 2))]
HIVES = []
