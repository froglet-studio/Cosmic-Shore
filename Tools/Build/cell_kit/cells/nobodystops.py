"""A crossroads in a big hot city, with no lights and everything going across it at once.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodystops"
SEED = 4021
NAME = "It Works If Nobody Stops"
DESCRIPTION = "There are no lights. There are buses and bicycles, and a cow, and two people carrying a mirror. They all go across at once, from every side, and it works, as long as nobody stops."
ORIGIN = {
    "maker": "a city with somewhere to be",
    "today": "everything, going in every direction, at once",
    "needs": "a set of traffic lights, and it would never work again",
}
G0 = 456.0
H = W.frame([-0.30, 0.90, 0.32], [0.70, 0.36, 0.62])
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
def lorry(w, c, u, f, hue, cab, long=84, tall=54):
    """c is on the road, in the middle."""
    s = np.cross(u, f)
    w.plate(c + u * (22 + tall / 2) - f * 14, u, f, (45, tall, long), hue)
    w.plate(c + u * 37 + f * (long / 2 + 5), u, f, (41, 40, 29), cab)
    w.plate(c + u * 47 + f * (long / 2 + 22), f, s, (17, 5, 35), W.BLUE)
    for x in (-long * 0.42, long * 0.14, long / 2 + 6):
        for z in (-1, 1):
            w.plate(c + u * 9 + f * x + s * z * 17, s, f, (17, 8, 17), W.BLUE)


def house(w, c, u, f, floors, hue, trim, K=1.0):
    """A tall thin one, with somebody's washing on it."""
    s = np.cross(u, f)
    for h in range(floors):
        z = (28 + 56 * h) * K
        w.part = "house"
        for m in (-1, 1):
            w.plate(c + u * z + f * m * 42 * K, f, s, (52 * K, 9, 92 * K), hue if h % 2 else W.BLUE)
            w.plate(c + u * z + s * m * 42 * K, s, f, (52 * K, 9, 72 * K), W.BLUE if h % 2 else hue)
        w.part = "balcony"
        if h:
            w.plate(c + u * (z - 24 * K) + f * 61 * K, u, s, (26 * K, 6, 84 * K), trim)
            w.plate(c + u * (z - 11 * K) + f * 75 * K, f, s, (19 * K, 4, 84 * K), trim)
    w.part = "roof"
    w.plate(c + u * (56 * floors + 5) * K, u, s, (106 * K, 8, 106 * K), trim)




UP = Y
S1, S2 = X, Z
R = 474.0


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


def lane(k, t, off):
    """Six ways in. t is how far along you have got, and off is which side you are on, if anybody is."""
    a = math.pi * k / 3
    e = S1 * math.cos(a) + S2 * math.sin(a)
    s = np.cross(UP, e)
    d = W.unit(UP * math.cos(t) + e * math.sin(t))
    f = W.unit(e * math.cos(t) - UP * math.sin(t))
    return W.unit(d * R + s * off), f, s


def on_road(d):
    for k in range(3):
        a = math.pi * k / 3
        s = np.cross(UP, S1 * math.cos(a) + S2 * math.sin(a))
        if abs(d @ s) < 0.135:
            return True
    return abs(d @ UP) > 0.93


def ground_(w):
    def paint(d, i, h):
        if on_road(d):
            return ("road", W.BLUE, False, 0)
        return ("yard", C if (i + 2 * h) % 5 == 0 else B if (i + h) % 2 else W.BLUE, (i * 3 + h) % 4 == 0, 0)
    ground(w, lambda d: R - 8, 38, paint)
    for k in range(3):                                            # there is a white line. It is only a suggestion
        for i in range(40):
            t = math.tau * (i + 0.5) / 40
            if abs(math.cos(t)) > 0.95:
                continue
            d, f, s = lane(k, t, 0)
            w.part = "line"
            w.plate(d * R, d, f, (7, 7, 40), A)


def bus(w, c, u, f, hue):
    s = np.cross(u, f)
    w.plate(c + u * 30, u, f, (48, 36, 128), hue)
    for x in range(5):
        for z in (-1, 1):
            w.plate(c + u * 60 + s * z * 21 + f * (x - 2) * 26, s, u, (13, 5, 20), W.BLUE)
    w.plate(c + u * 74, u, f, (50, 7, 132), A)
    w.plate(c + u * 33 + f * 67, f, s, (15, 5, 38), A)
    for j in range(4):                                            # inside was full
        p = c + u * 80 + f * (j - 1.5) * 29
        w.plate(p + u * 14, f, u, (22, 14, 25), (C, B, A, C)[j] if hue != C else (B, A, B, A)[j])
        w.plate(p + u * 35, f, u, (13, 13, 14), W.BLUE)
    for x in (-44, 42):
        for z in (-1, 1):
            w.plate(c + u * 7 + f * x + s * z * 18, s, f, (13, 9, 22), W.BLUE)


def bicycle(w, c, u, f, hue, load):
    s = np.cross(u, f)
    for x in (-21, 21):
        for j in range(6):
            b = math.tau * j / 6
            o = f * math.cos(b) + u * math.sin(b)
            w.plate(c + u * 17 + f * x + o * 13, o, np.cross(s, o), (5, 5, 13), W.BLUE)
    w.plate(c + u * 30, u, f, (6, 6, 32), hue)
    w.plate(c + u * 60, W.unit(f - u * 0.2), u, (22, 14, 28), hue)
    w.plate(c + u * 82 + f * 4, f, u, (14, 14, 14), W.BLUE)
    for z in (-1, 1):
        w.plate(c + u * 36 + f * 9 + s * z * 8, s, W.unit(f * 0.5 - u), (7, 7, 24), W.BLUE)
    if load:                                                      # it is only round the corner
        for j in range(4):
            w.plate(c + u * (46 + 21 * j) - f * 29, u, s, (28, 17, 38 + 6 * j), (A, C)[j % 2])


def cow(w, c, u, f):
    s = np.cross(u, f)
    w.plate(c + u * 45, u, f, (34, 32, 72), W.BLUE)
    w.plate(c + u * 48 - f * 6, u, f, (37, 25, 25), C)
    w.plate(c + u * 62 + f * 49, u, W.unit(f - u * 0.3), (21, 20, 32), W.BLUE)
    for z in (-1, 1):
        w.plate(c + u * 82 + f * 42 + s * z * 12, f, W.unit(u + s * z * 0.4), (6, 6, 24), A)
        for x in (-25, 24):
            w.plate(c + u * 14 + f * x + s * z * 10, s, u, (9, 9, 28), W.BLUE)
    w.plate(c + u * 34 - f * 41, f, u, (5, 5, 36), C)


def cart(w, c, u, f):
    s = np.cross(u, f)
    q = c - f * 26
    for z in (-1, 1):
        for j in range(8):
            b = math.tau * j / 8
            o = f * math.cos(b) + u * math.sin(b)
            w.plate(q + u * 24 + s * z * 27 + o * 20, o, np.cross(s, o), (6, 7, 15), C)
    w.plate(q + u * 38, u, f, (42, 7, 74), C)
    for j in range(9):
        w.plate(q + u * (52 + 21 * (j // 4)) + f * ((j % 4) % 2 - 0.5) * 33 * (j < 8) + s * ((j % 4) // 2 - 0.5) * 21 * (j < 8), u, f, (19, 19, 30), A)
    person(w, q + u * 42 + f * 30, u, f, B, A, (1.2, 1.2), 0.62)
    cow(w, c + f * 48, u, f)


def mirror(w, c, u, f):
    """Careful. Careful. Left a bit."""
    s = np.cross(u, f)
    person(w, c + f * 66, u, f, B, C, (1.1, 1.1), 0.95)
    person(w, c - f * 66, u, f, C, B, (1.1, 1.1), 0.95)
    for j in range(3):
        w.plate(c + u * 64 + f * (j - 1) * 33 + s * 24, s, u, (30, 5, 82), A)
    for z in (-1, 1):
        w.plate(c + u * (64 + z * 47) + s * 24, s, f, (8, 9, 106), C)


def lorry_(w, c, u, f):
    lorry(w, c, u, f, C, B, 88, 50)
    w.plate(c + u * 82 + f * 20, W.unit(u + f * 0.3), np.cross(u, f), (26, 6, 52), A)


def traffic(w):
    """If you look at them they know that you have seen them. So do not look."""
    taken = []

    def go(k, t, off, r, what, *more):
        d, f, s = lane(k, t, off)
        c = d * R
        if any(np.linalg.norm(c - q) < r + rr for q, rr in taken):
            return False
        taken.append((c, r))
        f = turned(d, f if off > 0 else -f)
        w.part = "traffic"
        what(w, c, d, f, *more)
        return True

    go(0, 0.02, 1, 78, mirror)                                    # right in the very middle
    go(1, math.pi + 0.03, 1, 82, cow)
    kinds = [(bus, 70, C), (cow, 46), (bicycle, 28, A, True), (lorry_, 62), (cart, 74), (bicycle, 28, C, False), (bus, 70, B), (bicycle, 28, B, True), (mirror, 72)]
    j = 0
    for i in range(300):                                          # the middles first, as that is where they all are
        k = i % 3
        t = 0.19 + 0.043 * (i // 12) + 0.017 * k
        t = (t, -t, math.pi + t, math.pi - t)[(i // 3) % 4]
        if t % math.tau > math.pi * 1.5 + 0.02 and (i // 3) % 4 == 2:
            continue
        off = 32 if (i * 7 + i // 5) % 2 else -32
        kind = kinds[j % len(kinds)]
        if go(k, t, off, *([kind[1], kind[0]] + list(kind[2:]))):
            j += 1
    for i in range(60):                                           # and the bicycles go in what is left
        go(i % 3, 0.17 + math.tau * i / 60, 14 if i % 2 else -14, 26, bicycle, (A, B, C)[i % 3], i % 2 == 0)


def police(w):
    """He has a whistle, and he has stopped."""
    for z in (-1, 1):
        d = W.unit(UP * z + S1 * 0.17 + S2 * 0.26 * z)
        c = d * R
        w.part = "police"
        x, y = W.tangent_pair(d)
        for j in range(8):
            b = math.tau * j / 8
            o = x * math.cos(b) + y * math.sin(b)
            w.plate(c + d * 15 + o * 22, o, np.cross(d, o), (30, 6, 16), A if j % 2 else C)
        w.plate(c + d * 34, d, x, (44, 6, 44), W.BLUE)
        person(w, c + d * 37, d, x, B, A, (0.4, 0.4), 1.0)
        for j in range(4):
            w.plate(c + d * (46 + 44 * j) - x * 29, x, d, (6, 6, 42), W.BLUE)
        for j in range(8):
            b = math.tau * j / 8
            o = x * math.cos(b) + y * math.sin(b)
            w.plate(c - x * 29 + d * 218 + o * 34, W.unit(d + o * 0.5), o, (24, 5, 40), C if j % 2 else A)


def town(w):
    tops = []
    for k in range(6):
        a = math.pi * k / 3 + math.pi / 6
        for j, (lat, da) in enumerate(((0.0, 0.17), (0.0, -0.17), (0.52, 0.0), (-0.52, 0.0), (0.27, 0.17), (0.27, -0.17), (-0.27, 0.17), (-0.27, -0.17))):
            d = spot(a + da, lat)
            f = turned(d, spot(a + da * 3, lat) - d if da else UP * lat)
            n = 2 + (k * 3 + j * 5) % 3
            house(w, d * (R - 4), d, f, n, (B, C, B)[(k + j) % 3], (C, B, A)[(k + j) % 3], 0.80)
            tops.append((k, j, d * (R + 45 * n + 6)))
    top = {(k, j): p for k, j, p in tops}
    for k in range(6):                                            # washing, and some of the electricity
        for m, (x, y) in enumerate(((0, 1), (4, 5), (6, 7))):
            p, q = top[(k, x)], top[((k + 1) % 6, y)]
            n = 9
            r = (np.linalg.norm(p) + np.linalg.norm(q)) / 2 + 26
            pts = []
            for i in range(n + 1):
                t = i / n
                pts.append(W.unit(p * (1 - t) + q * t) * (r - 40 * math.sin(math.pi * t)))
            for i, (g, h) in enumerate(zip(pts, pts[1:])):
                v = W.unit(h - g)
                u = W.unit((g + h) / 2)
                w.part = "string"
                w.plate((g + h) / 2, W.unit(np.cross(np.cross(v, u), v)), v, (4, 4, np.linalg.norm(h - g) * 0.95), W.BLUE)
                w.part = "washing"
                if 0 < i < n - 1:
                    w.plate((g + h) / 2 - u * 22, W.unit(np.cross(u, v)), v, (32, 4, np.linalg.norm(h - g) * 0.72), (A, C, B, A)[(i + k + m) % 4])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    police(w)
    traffic(w)
    town(w)
    ground_(w)
    core(w)
    air.fill(w, "bicycle", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bell")
    land.first(w, "police", "traffic", "line", "washing", "string", "balcony", "roof", "house", "road", "yard", "core")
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
    "whole": look(UP * 960 + S1 * 380 + S2 * 300, UP * 200, 100, S1),
    "middle": look(UP * 660 + S1 * 250 + S2 * 60, UP * 500, 104, UP),
    "street": look(lane(0, 1.0, 10)[0] * 575, lane(0, 0.45, 0)[0] * 535, 104, lane(0, 0.8, 0)[0]),
    "washing": look(spot(0.05, 0.10) * 700, spot(0.40, 0.0) * 590, 106, spot(0.2, 0.0)),
    "under": look(-UP * 640 + S1 * 210 - S2 * 200, -UP * 500, 104, -UP),
    "far": look(S1 * 760 + S2 * 700 + UP * 120, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Village", "membrane": "Bunting", "cytoplasm": ("Petal", "clumps"), "sky": "Holdeverything"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "SpiralAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Oryx", "Mass", 2), ("AntLion", "Time", 4), ("Lycosa", "Charge", 4), ("Myrmecocystus", "Space", 4), ("Phrynosoma", "Charge", 4))]
HIVES = []
