"""A grand square by the sea with the sea in it, and everybody walking along the tables.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "floodedsquare"
SEED = 3995
NAME = "Bring Your Other Shoes"
DESCRIPTION = "Twice a month the sea comes in to have a look at the church. They put out tables end to end and everybody walks along them. The band has rolled its trousers up and carried on."
ORIGIN = {
    "maker": "a town on sticks, and the moon",
    "today": "a church with its feet in the sea",
    "needs": "a pair of boots, twice a month",
}
G0 = 456.0
H = W.frame([0.95, -0.26, -0.18], [0.25, 0.97, -0.08])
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


def rise(d):
    return 466 + 2.5 * math.sin(11 * (d @ X) + 2) * math.sin(9 * (d @ Y))


TOP = W.unit(Z)


def put(x, y):
    """A place on the square, x that way and y this way."""
    return W.unit(Z * 470 + X * x + Y * y)


def church(w):
    """The sea has come to have a look at it."""
    d = put(0, 205)
    f = turned(d, -Y)
    s = np.cross(d, f)
    c = d * (rise(d) - 4)
    for i in range(5):                                            # five doors, and none of them any use today
        m = c + s * (i - 2) * 62 + f * 74
        H = 104 if i == 2 else 82
        for z in (-1, 1):
            w.part = "arch"
            w.plate(m + s * z * 26 + d * H * 0.40, f, d, (13, 24, H * 0.76), C)
            w.plate(m + s * z * 16 + d * (H * 0.88), f, W.unit(d - s * z * 1.0), (15, 22, 33), C)
        w.part = "door"
        w.plate(m - f * 17 + d * H * 0.38, f, d, (38, 8, H * 0.74), A)
        w.part = "front"
        w.plate(m - f * 4 + d * 128, f, s, (36, 15, 58), W.BLUE if i % 2 else B)
    for z in (-1, 1):
        for i in range(3):
            w.part = "front"
            w.plate(c + s * z * 156 + f * (44 - 56 * i) + d * 72, s, d, (52, 12, 142), B if i % 2 else W.BLUE)
    w.plate(c + d * 146 + f * -10, d, s, (150, 9, 300), W.BLUE)
    for x, y, R, H in ((0, -10, 56, 74), (-98, 18, 37, 46), (98, 18, 37, 46), (-60, -58, 31, 40), (60, -58, 31, 40)):
        q = c + s * x + f * y + d * 152
        n = 12 if R > 50 else 8
        for i in range(n):
            a = math.tau * i / n
            o = s * math.cos(a) + f * math.sin(a)
            w.part = "drum"
            w.plate(q + o * R * 0.9 + d * H * 0.25, o, d, (math.tau * R / n * 0.86, 8, H * 0.5), B if i % 2 else W.BLUE)
            for h in range(3):
                t = (h + 0.5) / 3 * math.pi / 2
                w.part = "dome"
                w.plate(q + d * (H * 0.55 + R * 1.1 * math.sin(t)) + o * R * math.cos(t), W.unit(o * math.cos(t) + d * math.sin(t)), W.unit(d * math.cos(t) - o * math.sin(t)), (max(7, math.tau * R * math.cos(t + 0.18) / n * 0.94), 8, R * 0.56), A)
        w.part = "cross"
        w.plate(q + d * (H * 0.55 + R * 1.1 + 18), s, d, (6, 6, 36), C)
        w.plate(q + d * (H * 0.55 + R * 1.1 + 25), d, s, (6, 6, 21), C)


def bell(w):
    d = put(-190, 60)
    f = turned(d, X)
    s = np.cross(d, f)
    c = d * (rise(d) - 4)
    for h in range(8):
        for i in range(4):
            e = (f, s, -f, -s)[i]
            g = np.cross(d, e)
            if h == 6:
                for z in (-1, 1):
                    w.part = "tower"
                    w.plate(c + d * (28 + 54 * h) + e * 36 + g * z * 28, e, d, (13, 13, 51), W.BLUE)
                continue
            w.part = "tower"
            w.plate(c + d * (28 + 54 * h) + e * 36, e, d, (62, 12, 52), W.BLUE if h == 7 else (B if h % 2 else C))
    for i in range(6):
        o = f * math.cos(math.tau * i / 6) + s * math.sin(math.tau * i / 6)
        w.part = "ring"
        w.plate(c + d * 350 + o * 13, W.unit(o + d * 0.35), d, (15, 6, 32), C)
    for h in range(3):
        for i in range(4):
            e = (f, s, -f, -s)[i]
            R = 31 - 11 * h
            w.part = "spire"
            w.plate(c + d * (466 + 38 * h) + e * R, W.unit(e + d * 0.3), d, (2 * R + 7, 8, 38), A)


def boards(w):
    """End to end. You may not stop. If you want to look at something, you have to look at it as you go."""
    for r, (P, Q) in enumerate((((-120, -230), (20, 105)), ((230, -90), (60, 110)), ((-330, 0), (-120, 110)))):
        n = 13 - 2 * r
        pts = [put(P[0] + (Q[0] - P[0]) * i / n + 34 * math.sin(3 * i / n + r), P[1] + (Q[1] - P[1]) * i / n) for i in range(n + 1)]
        for i in range(n):
            a, b = pts[i] * 510, pts[i + 1] * 510
            d = W.unit(a + b)
            v = W.unit(b - a)
            s = np.cross(d, v)
            w.part = "board"
            w.plate((a + b) / 2, d, v, (44, 7, np.linalg.norm(b - a) * 0.95), C)
            w.part = "leg"
            for z in (-1, 1):
                w.plate((a + b) / 2 - d * 21 + s * z * 15, v, d, (6, 6, 35), W.BLUE)
            w.part = "people"
            person(w, (a + b) / 2 + d * 5, d, v if r != 1 else -v, (A, B, W.BLUE)[(i + r) % 3], (C, A, B)[(i * 2 + r) % 3], ((0.4, 1.5), (0.5, 0.5), (2.6, 0.4))[(i + r) % 3], 0.80)
            if i % 4 == 2:
                w.part = "case"
                w.plate((a + b) / 2 + d * 26 + s * 28, s, v, (32, 13, 39), B if (i + r) % 3 != 1 else A)


def band(w):
    """The waiter has done the gentleman's coffee, and has waded over with it."""
    for i in range(5):
        d = put(120 + 42 * (i % 3), -10 - 46 * (i // 3) - 20 * (i % 2))
        f = turned(d, put(20, -60) - d)
        s = np.cross(d, f)
        c = d * (rise(d) - 8)
        w.part = "people"
        person(w, c, d, f, W.BLUE, B, (1.5, 1.8), 1.0)
        w.part = "fiddle"
        if i == 1:
            for j in range(3):
                w.plate(c + f * 36 + d * (22 + 26 * j), f, d, ((44, 27, 9)[j], 15, 25), C)
        else:
            w.plate(c + f * 29 + d * 69 - s * 6, W.unit(d + f * 0.3), W.unit(f + s * 0.7), (17, 8, 35), C)
    d = put(40, -140)
    f = turned(d, put(-60, -100) - d)
    c = d * (rise(d) - 8)
    w.part = "people"
    person(w, c, d, f, B, W.BLUE, (1.6, 0.4), 1.05)
    w.part = "fiddle"
    w.plate(c + f * 42 + d * 74, d, f, (29, 5, 29), C)


def palaces(w):
    """They have been sinking since they were built. It is very slow. Everybody has got used to it."""
    for r, (t, n) in enumerate(((0.92, 26), (1.62, 34))):
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            if i % (13 if r == 0 else 7) == 3:                    # a way through to the next one
                d = W.unit(Z * math.cos(t) + (X * math.cos(a) + Y * math.sin(a)) * math.sin(t))
                f = turned(d, Z)
                s = np.cross(d, f)
                for j in range(5):
                    q = (j - 2) / 2
                    w.part = "bridge"
                    w.plate(d * (rise(d) + 74 - 42 * q * q) + s * q * 52, W.unit(d + s * q * 0.75), s, (52, 11, 31), C)
                continue
            d = W.unit(Z * math.cos(t) + (X * math.cos(a) + Y * math.sin(a)) * math.sin(t))
            f = turned(d, Z)
            s = np.cross(d, f)
            c = d * (rise(d) - 6)
            L = math.tau * 470 * math.sin(t) / n
            H = 3 + (i * 5 + r) % 3
            hue = (B, W.BLUE, A)[(i + r) % 3]
            for z in (-1, 1):
                w.part = "arcade"
                w.plate(c + f * z * 34 + s * L * 0.36 + d * 27, f, d, (14, 11, 54), C if r == 0 else W.BLUE)
                w.plate(c + f * z * 34 - s * L * 0.36 + d * 27, f, d, (14, 11, 54), C if r == 0 else W.BLUE)
                for h in range(H - 1):
                    w.part = "palace"
                    w.plate(c + f * z * 34 + d * (77 + 45 * h), f, s, (42, 9, L * 0.95), hue)
                    w.part = "window"
                    for x in (-1, 1):
                        w.plate(c + f * z * 41 + s * x * L * 0.22 + d * (77 + 45 * h), f, d, (13, 6, 28), W.BLUE if hue != W.BLUE else A)
                w.part = "tiles"
                w.plate(c + f * z * 19 + d * (77 + 45 * (H - 1) - 8), W.unit(d + f * z * 0.4), s, (46, 8, L * 1.02), C if (i + r) % 2 else B)


def gondolas(w):
    k = 0
    for i, d in enumerate(W.fibonacci(130)):
        t = math.acos(max(-1.0, min(1.0, float(d @ Z))))
        if abs(t - 1.27) > 0.13 and t < 1.98:
            continue
        k += 1
        if k % 3 == 0:
            w.sow(d * (rise(d) + 7), d, (W.BED, W.CLIMB, W.LEDGE)[k // 3 % 3])
            continue
        f = turned(d, np.cross(Z, d) + X * 0.3 * math.sin(k))
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        for j in range(7):
            q = (j - 3) / 3
            w.part = "gondola"
            w.plate(c + f * q * 82 + d * (10 + 25 * q * q * abs(q)), W.unit(d - f * 0.8 * q * abs(q)), W.unit(f + d * 0.8 * q * abs(q)), (27 * (1 - 0.72 * q * q), 11, 27), B)
        w.part = "prow"
        w.plate(c + f * 94 + d * 53, s, W.unit(d + f * 0.2), (13, 5, 31), W.BLUE)
        w.part = "people"
        person(w, c - f * 52 + d * 19, d, f, W.BLUE, C, (1.4, 1.9), 0.82)
        w.part = "oar"
        bar(w, c - f * 34 + s * 14 + d * 75, c - f * 74 + s * 62 - d * 6, 3, 6, C)
        for z in (-1, 1):
            for j in range(4):
                w.part = "mooring"
                w.plate(c + f * z * 44 - s * 46 + d * (10 + 25 * j), s, d, (12, 12, 23), C if j % 2 else W.BLUE)


def water(w):
    def paint(d, i, h):
        t = d @ Z
        return ("water", A if (i + 3 * h) % 7 < 2 else (B if t > 0.62 and (i + h) % 2 else W.BLUE), False, 0)
    ground(w, rise, 30, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    boards(w)
    band(w)
    bell(w)
    church(w)
    palaces(w)
    gondolas(w)
    water(w)
    core(w)
    air.fill(w, "chair", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "people", "case", "fiddle", "oar", "prow", "cross", "ring", "board", "leg", "window", "gondola", "mooring", "bridge", "door", "arch", "dome", "drum", "front", "tower", "spire", "arcade", "palace", "tiles", "water", "core")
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
    "whole": look(Z * 960 - Y * 620 + X * 330, Z * 480, 104, Z),
    "square": look(put(60, -250) * 600, put(-10, 160) * 580, 106, Z),
    "above": look(put(-60, 60) * 960, put(20, 80) * 470, 100, Y),
    "canal": look(W.unit(Z * 0.30 + X * 0.95) * 560, W.unit(Z * 0.30 + X * 0.62 + Y * 0.72) * 520, 106, W.unit(Z * 0.3 + X * 0.9 + Y * 0.4)),
    "tower": look(put(-190, 60) * 800 + X * 250 - Y * 130, put(-150, 100) * 700, 104, Z),
    "far": look(-Z * 700 + X * 760 - Y * 300, Z * 60, 108, Z),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Greatwave", "cytoplasm": ("Guidinglight", "even"), "sky": "Curlytails"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.26},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LaceBug", "Space", 4), ("Peafowl", "Mass", 4), ("Pteridophora", "Time", 4), ("CombJelly", "Charge", 4), ("Euprymna", "Charge", 4))]
HIVES = []
