"""A village by the sea where every house used to be a railway carriage.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "firstclasskitchen"
SEED = 4164
NAME = "First Class Is the Kitchen"
DESCRIPTION = "The railway company was selling them off for ten pounds each, and delivering them to the beach, wheels extra. So there is a whole village of them, two carriages side by side and a roof across the middle, with a porch and a vegetable garden. You can still let the window down by its leather strap. The doors all say where to stand. There is one with the emergency cord in the bathroom, and nobody has pulled it yet. Go in at the guard's van and all the way along through the kitchens, and come out by the sea."
ORIGIN = {
    "maker": "a railway that had too many carriages",
    "today": "ten pounds each, wheels extra, and some paint",
    "needs": "somebody to pull the cord, and there is nobody who will",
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


LEAD = 0.5


def carriage(w, c, d, f, L, K, col, trim, wheels=True, n=5):
    """it has still got all of the doors"""
    s = np.cross(d, f)
    g = L / n
    for i in range(n):
        x = (i - (n - 1) / 2) * g
        for m in (-1, 1):
            w.part = "coach"
            w.plate(c + f * x + s * m * 30 * K + d * 23 * K, s, f, (24 * K, 7, g * 0.96), col)
            w.plate(c + f * x + s * m * 30 * K + d * 57 * K, s, f, (7 * K, 7, g * 0.96), col)
            w.part = "pane"
            w.plate(c + f * x + s * m * 30 * K + d * 44 * K, s, f, (17 * K, 4, g * 0.56), A)
            w.part = "coach"
            w.plate(c + f * (x + g * 0.42) + s * m * 30 * K + d * 44 * K, s, d, (g * 0.12, 7, 17 * K), trim)
            w.part = "hood"
            w.plate(c + f * x + s * m * 17 * K + d * 66 * K, W.unit(d + s * m * 0.42), f, (31 * K, 6, g * 0.97), trim)
        w.part = "floor"
        w.plate(c + f * x + d * 8 * K, d, f, (58 * K, 6, g * 0.96), W.BLUE if col is not W.BLUE else B)
        if wheels and i % 2 == 0:
            for m in (-1, 1):
                w.part = "wheel"
                w.plate(c + f * x + s * m * 24 * K - d * 6 * K, s, f, (17 * K, 6, 17 * K), B if col is not B else W.BLUE)


N, BIG = 9, 1.9
LONG = 212.0


def train(w):
    """this one is all joined up. It belongs to eleven people, and you can go right through"""
    step = LONG * 1.03 / (R + 60)
    for k in range(N):
        b = LEAD + (k - (N - 1) / 2) * step
        d = at(b)
        f = turned(d, at(b + 0.1) - at(b))
        s = np.cross(d, f)
        c = d * (R + 12)
        col, trim = ((C, W.BLUE), (B, C), (A, W.BLUE))[k % 3]
        carriage(w, c, d, f, LONG, BIG, col, trim, True, 5)
        for i in range(4):
            x = (i - 1.5) * 47
            m = 1 if (i + k) % 2 else -1
            t = c + f * x + d * 19
            w.part = "things"
            if k % 3 == 0:                                        # first class. It is the kitchen
                w.plate(t + s * m * 37 + d * 14, d, f, (27, 28, 40), W.BLUE)
                w.plate(t + s * m * 37 + d * 32, d, f, (17, 7, 17), A if i % 2 else C)
                w.plate(t - s * m * 40 + d * 47, s, f, (24, 7, 34), B)
            elif k % 3 == 1:
                if i % 2 == 0:
                    w.plate(t + s * m * 32 + d * 13, d, f, (36, 15, 82), W.BLUE)
                    w.plate(t + s * m * 32 + d * 23 - f * 8, d, f, (37, 6, 56), A)
                    w.plate(t + s * m * 32 + d * 25 + f * 33, d, s, (17, 9, 26), C)
                else:
                    w.plate(t - s * m * 38 + d * 25, s, f, (48, 20, 32), C)
            else:                                                 # all the seats, just as they were
                for e in (-1, 1):
                    w.plate(t + s * e * 31 + d * 10, d, f, (32, 13, 34), C)
                    w.plate(t + s * e * 31 + d * 30 - f * 16, f, d, (32, 8, 30), C)
            if (i + k) % 3 == 0:
                w.part = "people"
                q = t - s * m * 23 - d * 1
                person(w, q, d, W.unit(s * m + f * 0.2), (B, W.BLUE, A)[k % 3], (C, A, B)[i % 3], ((1.4, 0.6), (0.6, 2.4))[i % 2], 0.60)
        w.part = "lamp"
        w.plate(c + d * 112, d, f, (15, 11, 15), A if k % 3 != 2 else C)
        for m in (-1, 1):                                         # a porch, on the sunny side
            for h in (-1, 1):
                w.part = "porch"
                w.plate(c + f * h * 38 + s * m * 104 + d * 40, f, d, (7, 7, 74), W.BLUE)
            w.plate(c + s * m * 84 + d * 84, W.unit(d + s * m * 0.35), f, (56, 6, 100), trim if trim is not W.BLUE else B)
            w.plate(c + s * m * 86 + d * 6, d, f, (54, 7, 100), W.BLUE)


def village(w):
    HERE.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = lat(e)
        o = W.unit(e - UP * (e @ UP))
        near = o @ at(LEAD) > math.cos(2.02)
        if q < -0.55 or abs(q) < (0.52 if near else 0.0) or any(e @ v > math.cos(0.42) for v in HERE):
            continue
        HERE.append(e)
        n = len(HERE)
        f = W.unit(np.cross(UP, e)) if abs(z) < 0.92 else turned(e, S1)
        s = np.cross(e, f)
        c = e * (R + 9)
        col, trim = ((C, B), (B, W.BLUE), (A, C), (W.BLUE, C))[n % 4]
        for m in (-1, 1):                                         # two of them, and a roof across the middle
            carriage(w, c + s * m * 58, e, f, 168, 0.92, col, trim, n % 3 == 0, 4)
        for i in range(4):
            for m in (-1, 1):
                w.part = "roof"
                w.plate(c + f * (i - 1.5) * 42 + s * m * 20 + e * 82, W.unit(e + s * m * 0.8), f, (48, 7, 40), trim if (i + m) % 2 else W.BLUE)
        w.part = "roof"
        w.plate(c + f * 78 + e * 34, f, e, (52, 7, 60), W.BLUE)
        w.plate(c + e * 118 - f * 40, f, e, (17, 17, 36), B if col is not B else C)
        for j in range(6):                                        # beans
            w.part = "garden"
            w.plate(c + f * (106 + 22 * (j // 2)) + s * (30 if j % 2 else -30) + e * 13, f, s, (32, 7, 48), A if j // 2 % 2 == 0 else B)
        if n % 2:
            w.part = "people"
            p = W.unit(e * R + f * 122 - s * 78)
            person(w, p * (R + 3), p, turned(p, e - p), (A, C, W.BLUE)[n % 3], (C, B, A)[n % 3], (0.6, 1.4), 0.62)


def coast(w):
    for k in range(200):
        z = -((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if lat(e) > -0.78 or any(e @ v > math.cos(0.25) for v in HERE):
            continue
        HERE.append(e)
        f = turned(e, -UP if abs(z) < 0.95 else S1)
        s = np.cross(e, f)
        for i in range(4):
            w.part = "wave"
            w.plate(e * (R + 13 + 6 * math.sin(2 * i)) + s * (i - 1.5) * 34, W.unit(e + f * 0.6), s, (32, 8, 32), W.BLUE if i % 2 else A)

    def paint(e, i, h):
        q = lat(e)
        if q < -0.72:
            return ("sea", A if (i + 2 * h) % 5 else W.BLUE, q < -0.8 and (i + 2 * h) % 3 == 0, 0)
        return ("grass", (W.BLUE, C, B, W.BLUE)[(i // 2 + h) % 4], q > 0.6 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    train(w)
    village(w)
    coast(w)
    core(w)
    air.fill(w, "teapot", "train", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "lamp", "people", "things", "pane", "floor", "wheel", "coach", "hood", "porch", "garden", "roof", "wave", "grass", "sea", "core")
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
    "whole": look(at(LEAD - 0.5, 0.75, 1130), at(LEAD, 0.0, 520), 104, at(LEAD)),
    "through": look(at(LEAD - 1.56, 0.0, R + 82), at(LEAD - 0.9, 0.0, R + 70), 104, at(LEAD - 1.2)),
    "guard": look(at(LEAD - 2.42, 0.03, 590), at(LEAD - 1.8, 0.0, 545), 104, at(LEAD - 2.1)),
    "porch": look(at(LEAD - 0.42, 0.36, 575), at(LEAD, 0.14, 530), 104, at(LEAD - 0.2, 0.2)),
    "houses": look(at(LEAD - 0.62, 0.62, 700), at(LEAD - 0.1, 0.72, 540), 104, at(LEAD - 0.3, 0.7)),
    "far": look(at(LEAD + 0.7, -0.78, 1150), at(LEAD + 0.3, -0.1, 480), 104, at(LEAD + 0.4)),
}
PARTS = {"nucleus": "Railway", "membrane": "Giantskitchen", "cytoplasm": ("Teatime", "streams"), "sky": "Seaside"}
FLORA = [
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Mass", 4), ("Squirrel", "Space", 2), ("Goose", "Time", 4), ("Musca", "Charge", 4), ("SlipperLobster", "Space", 4))]
HIVES = []
