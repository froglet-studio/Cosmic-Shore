"""A tram on a rope under the road, up a hill like a wall, and at the bottom it has to be turned round by hand.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodypush"
SEED = 4117
NAME = "Would Somebody Give Me a Hand"
DESCRIPTION = "Cable cars climbing a very steep street with people standing on the steps outside, and at the bottom a wooden turntable where the driver and the conductor push the car round."
ORIGIN = {
    "maker": "a hill, and a horse that said no",
    "today": "a rope going round and round under the road",
    "needs": "a hand with this, if you are not busy",
}
G0 = 456.0
H = W.frame([0.17, 0.96, 0.23], [0.94, -0.04, -0.33])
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
F, S = X, Z                                                       # the street runs along F, over the top
R = 462.0
TOPY = 250.0


def rise(d):
    """One hill, like a wall, and flat at the bottom, where the turntable is."""
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    v = min(1.0, max(0.0, (1.02 - a) / 0.86))
    return R + TOPY * v * v * (3 - 2 * v)


def way(a, z=0.0):
    """a place along the street, z units to the side of its middle"""
    d = UP * math.cos(a) + F * math.sin(a)
    p = d * rise(d)
    e = 0.01
    d1, d0 = UP * math.cos(a + e) + F * math.sin(a + e), UP * math.cos(a - e) + F * math.sin(a - e)
    f = W.unit(d1 * rise(d1) - d0 * rise(d0))
    u = np.cross(f, S)
    u = u if u @ d > 0 else -u
    return p + S * z, u, f, S


def car(w, p, u, f, s, k, K=1.0):
    col = (C, C, B)[k % 3]
    n = 5
    for i in range(n):
        x = (i - 2) * 38 * K
        shut = i in (2, 3) if f @ UP < 0 else i in (1, 2)
        w.part = "car"
        w.plate(p + f * x + u * 26 * K, u, f, (74 * K, 11 * K, 36 * K), col)
        w.part = "carroof"
        w.plate(p + f * x + u * 132 * K, u, f, (84 * K, 9 * K, 36 * K), W.BLUE)
        w.plate(p + f * x + u * 143 * K, u, f, (42 * K, 10 * K, 36 * K), col)
        for m in (-1, 1):
            w.part = "car"
            w.plate(p + f * x + s * m * 36 * K + u * 47 * K, s, f, (29 * K, 6 * K, 36 * K), col)
            w.plate(p + f * (x + 17 * K) + s * m * 36 * K + u * 95 * K, s, u, (8 * K, 6 * K, 62 * K), W.BLUE)
            if i in (0, 2, 4) or k % 2:
                w.part = "rider"
                person(w, p + f * x + s * m * 53 * K + u * 28 * K, u, W.unit(s * m + f * 0.3), (A, B if col is not B else C, W.BLUE)[(i + k + (m > 0)) % 3], (B, A)[(i + k) % 2], ((0.4, 2.7), (2.7, 0.6))[(i + m) % 2], 0.57 * K)
    for m in (-1, 1):
        w.part = "carstep"
        w.plate(p + s * m * 51 * K + u * 20 * K, u, f, (22 * K, 6 * K, 188 * K), W.BLUE)
        for e in (-1, 1):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(p + s * m * 25 * K + f * e * 52 * K + u * 11 * K, s, f * math.cos(g) + u * math.sin(g), (21 * K, 7 * K, 21 * K), A)
    w.part = "bell"
    w.plate(p + f * 82 * K + u * 158 * K, u, f, (19 * K, 21 * K, 19 * K), A)
    w.plate(p - f * 98 * K + u * 60 * K, f, u, (52 * K, 6 * K, 52 * K), col)
    w.plate(p + f * 98 * K + u * 60 * K, f, u, (52 * K, 6 * K, 52 * K), col)
    w.part = "lamp"
    w.plate(p + f * 105 * K + u * 62 * K, f, u, (19 * K, 11 * K, 19 * K), A)


def street(w):
    for k, a in enumerate((0.70, 0.02, -0.40, -0.86)):
        z = 0
        p, u, f, s = way(a, z)
        if k in (2, 3):
            f, s = -f, -s
        car(w, p + u * 9, u, f, s, k)
    n = 74
    for i in range(n):
        a = -1.72 + 3.44 * (i + 0.5) / n
        p, u, f, s = way(a)
        q = way(a + 3.44 / n)[0]
        L = np.linalg.norm(q - p)
        w.part = "street"
        for m in (-1, 1):
            w.plate(p + S * m * 27, u, f, (10, 13, L * 0.96), A)
            w.plate(p + S * m * 68, u, f, (66, 9, L * 0.96), B)
        w.plate(p, u, f, (9, 9, L * 0.96), C)                     # the slot, with the rope going by underneath
        if i % 3 == 0 and abs(a) < 1.35:
            for m in (-1, 1):
                w.part = "kerb"
                w.plate(p + S * m * 120, u, f, (32, 13, 3 * L * 0.94), W.BLUE)
    for k in range(20):
        a = -1.24 + 0.131 * k
        for m in (-1, 1):
            if (k + (m > 0)) % 5 == 4:                            # somebody's garden, with a lamp post
                p, u, f, s = way(a, m * 122)
                w.part = "post"
                for h in range(3):
                    w.plate(p + UP * (22 + 42 * h), F, UP, (9, 9, 41), W.BLUE)
                w.plate(p + UP * 150, F, UP, (26, 26, 28), A)
            else:
                house(w, a, m, k)


def house(w, a, m, k):
    """Every one stands up straight, whatever the street does."""
    p, u, f, s = way(a, m * 184)
    d = W.unit(p)
    up = W.unit(d + UP * 1.6) if d @ UP > 0.35 else d
    f = W.unit(f - up * (f @ up))
    s = np.cross(up, f)
    s = s if s @ S > 0 else -s
    col = (A, W.BLUE, B, C, W.BLUE)[(k + (m > 0) * 2) % 5]
    H = 2 + (k * 2 + (m > 0)) % 3
    base = p - up * 34
    for h in range(H + 1):
        c = base + up * (27 + 52 * h)
        for e in (-1, 1):
            w.part = "house"
            w.plate(c + s * e * 43, s, f, (50, 8, 70), col)
            w.plate(c + f * e * 37, f, s, (50, 8, 76), col)
        if h:
            for j in (-1, 0, 1):                                  # a bay window, to look out for the car
                w.part = "bay"
                o = W.unit(-s * m + f * j * 0.9)
                w.plate(c - s * m * (57 - 6 * abs(j)) + f * j * 21, o, up, (21, 6, 34), W.BLUE if col is not W.BLUE else B)
    top = base + up * (4 + 52 * (H + 1))
    for e in (-1, 1):
        w.part = "gable"
        w.plate(top + f * e * 20 + up * 19, W.unit(up + f * e * 1.1), s, (52, 8, 90), C if col is not C else A)
    w.part = "gable"
    w.plate(top - s * m * 46 + up * 15, s, up, (40, 6, 28), col)


def turntable(w):
    p, u, f, s = way(1.22)
    p = p + u * 16
    for r, n, t in ((40, 6, W.BLUE), (92, 12, A), (140, 18, W.BLUE)):
        for j in range(n):
            g = math.tau * j / n
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "table"
            w.plate(p + o * r, u, np.cross(u, o), (49, 11, math.tau * r / n * 0.92), t)
    g = 0.95                                                      # just about halfway round
    ff = f * math.cos(g) + s * math.sin(g)
    ss = np.cross(u, ff)
    car(w, p + u * 8, u, ff, ss, 0, 1.12)
    for k, (x, z, way_) in enumerate(((-135, 38, 1), (-135, -38, 1), (138, 62, -1), (112, 112, -1))):
        w.part = "pusher"
        q = p + ff * x + ss * z + u * 6
        go = ff if x < 0 else -ss
        person(w, q, W.unit(u + go * 0.42), go, (B, A, B, C)[k], (A, C, C, A)[k], (0.7, 0.7), 0.98)
    for j in range(24):                                           # the queue, who are not busy, but do not say so
        g = 0.4 + math.tau * j / 27
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "queue"
        d = W.unit(p + o * (196 + 24 * (j % 2)))
        person(w, d * (rise(d) + 1), d, turned(d, p - d * R), (A, B, C, W.BLUE)[j % 4], (C, A, B)[j % 3], ((0.5, 0.5), (2.6, 0.6), (1.5, 1.5))[j % 3], 0.64)


def bay(w):
    for k in range(9):                                            # and at the bottom there is the sea
        g = 0.7 * k
        d = W.unit(-UP * (0.45 + 0.4 * (k % 2)) + F * math.cos(g) * 0.8 + S * math.sin(g))
        f = turned(d, F * math.sin(g) - S * math.cos(g))
        s = np.cross(d, f)
        c = d * (R + 1)
        w.part = "boat"
        for i in range(4):
            x = 15 - 3 * (i - 1.5) ** 2
            for m in (-1, 1):
                w.plate(c + f * (i - 1.5) * 25 + s * m * x + d * 11, W.unit(s * m - d * 0.3), f, (22, 6, 24), C)
        w.plate(c + d * 67, f, d, (7, 7, 100), W.BLUE)
        for h in range(3):
            w.plate(c + d * (40 + 30 * h) + f * (24 - 8 * h), s, f, (28, 5, 44 - 12 * h), B if k % 2 else W.BLUE)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a > 1.62:
            return ("sea", A, False, 0)
        if abs(d @ S) < 0.24 and abs(a) < 1.45:
            return None if abs(d @ S) < 0.12 else ("hill", W.BLUE, False, 0)
        return ("hill", (B, W.BLUE, A, W.BLUE)[(i // 2 + h // 3) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: rise(d) - 6, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    street(w)
    turntable(w)
    bay(w)
    core(w)
    air.fill(w, "bell", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "bell", "lamp", "rider", "pusher", "wheel", "car", "carroof", "carstep", "post", "bay", "gable", "house", "table", "queue", "street", "kerb", "boat", "hill", "sea", "core")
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
    "whole": look(F * 900 + UP * 700 + S * 420, UP * 500 + F * 130, 104, UP),
    "table": look(way(1.22)[0] + way(1.22)[1] * 210 + F * 250 + S * 120, way(1.20)[0] + way(1.22)[1] * 50, 104, way(1.0)[1]),
    "up": look(way(1.00)[0] + way(1.0)[1] * 120 + S * 24, way(0.45)[0] + UP * 40, 104, UP),
    "down": look(way(0.05)[0] + UP * 250, way(0.75)[0], 104, UP),
    "over": look(way(-0.70)[0] + way(-0.70)[1] * 260 + S * 60, way(-0.1)[0] + UP * 50, 104, UP),
    "far": look(S * 1040 + UP * 520 - F * 120, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Cattle", "membrane": "Cathedralworks", "cytoplasm": ("Fare", "layers"), "sky": "Rooftops"}
FLORA = [
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Kudu", "Charge", 2), ("Kentrosaurus", "Mass", 2), ("Styracosaurus", "Space", 2), ("Tyrannosaurus", "Time", 2), ("Llama", "Charge", 2))]
HIVES = []
