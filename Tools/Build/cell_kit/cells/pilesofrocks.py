"""A rubbish tip, very well organised, with gulls and a bulldozer.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pilesofrocks"
SEED = 3964
NAME = "It Might Come in Useful"
DESCRIPTION = "Heaps sorted by kind, chairs, bicycles, fridges and pianos, with a crane with a claw and a gatekeeper's armchair."
ORIGIN = {
    "maker": "everything everybody ever said they would mend",
    "today": "heaps, in order, with a man in an armchair",
    "needs": "one leg for that chair",
}
G0 = 456.0
H = W.frame([0.95, -0.22, 0.23], [0.23, 0.97, 0.03])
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


HEAPS = 6


def rise(d):
    return 470 + 5 * math.sin(5 * (d @ X)) + 4 * math.sin(7 * (d @ Y) + 2)


def spot(k):
    """Where heap k has its middle."""
    return W.unit([X, Y * 0.92 + Z * 0.4, -X * 0.9 + Z * 0.5, -Y - Z * 0.16, X * 0.12 - Z, Z][k])


def chair(w, c, u, f, K, hue):
    g = np.cross(u, f)
    w.plate(c, u, f, (26 * K, 6 * K, 26 * K), hue)
    w.plate(c - f * 13 * K + u * 22 * K, f, u, (26 * K, 6 * K, 36 * K), hue)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(c - u * 14 * K + f * a * 10 * K + g * b * 10 * K, f, u, (5 * K, 5 * K, 20 * K), hue)


def wheel(w, c, u, f, K, hue):
    g = np.cross(u, f)
    for i in range(8):
        o = f * math.cos(math.tau * i / 8) + g * math.sin(math.tau * i / 8)
        w.plate(c + o * 27 * K, o, np.cross(u, o), (7 * K, 7 * K, 19 * K), hue)
    for i in range(2):
        o = f if i else g
        w.plate(c + u * 4 * i, u, o, (4 * K, 3 * K, 42 * K), W.BLUE)


def fridge(w, c, u, f, K, hue):
    g = np.cross(u, f)
    w.plate(c, u, f, (34 * K, 30 * K, 66 * K), W.BLUE)
    w.plate(c + u * 19 * K - f * 12 * K, u, f, (32 * K, 5 * K, 38 * K), hue)
    w.plate(c + u * 19 * K + f * 21 * K, u, f, (32 * K, 5 * K, 20 * K), hue)


def piano(w, c, u, f, K, hue):
    g = np.cross(u, f)
    w.plate(c + u * 26 * K, f, g, (56 * K, 18 * K, 82 * K), hue)
    w.plate(c + f * 23 * K + u * 24 * K, u, g, (24 * K, 7 * K, 80 * K), W.BLUE)
    for i in range(5):
        w.plate(c + f * 26 * K + u * 31 * K + g * (-28 + 14 * i) * K, u, f, (6 * K, 4 * K, 17 * K), B if hue != B else A)


def lamp(w, c, u, f, K, hue):
    w.plate(c, f, u, (6 * K, 6 * K, 62 * K), W.BLUE)
    for i in range(6):
        o = f * math.cos(math.tau * i / 6) + np.cross(u, f) * math.sin(math.tau * i / 6)
        w.plate(c + u * 42 * K + o * 17 * K, W.unit(o + u * 0.45), np.cross(u, o), (24 * K, 4 * K, 17 * K), hue)


THINGS = (chair, wheel, fridge, piano, lamp)
SHAPES = ((A, 1.25, 56, 38), (C, 1.15, 50, 34), (B, 1.0, 62, 24), (C, 0.95, 74, 19), (A, 1.1, 54, 30))


def heaps(w):
    """Chairs with chairs, bicycles with bicycles. He is very strict about it."""
    for k in range(5):
        d = spot(k)
        x, y = W.tangent_pair(d)
        hue, K, gap, many = SHAPES[k]
        i = 0
        for h in range(4):
            R = (4 - h) * gap * 0.80 - gap * 0.36
            n = max(1, round(math.tau * R / (gap * 1.16)))
            for j in range(n):
                a = math.tau * (j + 0.5 * (h % 2)) / n
                o = x * math.cos(a) + y * math.sin(a)
                q = d * (rise(d) + 24 + h * gap * 0.83) + o * R - d * R * R / 1100
                u = W.unit(d + o * (0.55 * math.sin(7 * i + k)) + np.cross(d, o) * 0.45 * math.cos(5 * i))
                f = turned(u, o * math.cos(3 * i) + np.cross(d, o) * math.sin(3 * i))
                w.part = "thing" + str(k)
                THINGS[k](w, q, u, f, K, hue)
                i += 1
        for j in range(18):                                       # what they are standing on is older
            a = math.tau * j / 18
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "kerb"
            q = W.unit(d * 470 + o * (gap * 3.4 + 22))
            w.plate(q * (rise(q) + 12), W.unit(o + d), np.cross(d, o), (22, 10, math.tau * (gap * 3.4 + 22) / 18 * 0.9), W.BLUE if j % 2 else hue)


def crane(w):
    """The claw always wants the one at the bottom."""
    d = W.unit(X * 0.72 + Y * 0.55 + Z * 0.30)
    x = turned(d, X - Y * 0.1)
    y = np.cross(d, x)
    c = d * rise(d)
    for s in (-1, 1):
        for i in range(6):
            w.part = "track"
            w.plate(c + y * s * 44 + x * (-62 + 25 * i) + d * 14, d, x, (26, 26, 23), B if i % 2 else W.BLUE)
    w.part = "cab"
    for i in range(3):
        for j in range(2):
            w.plate(c + d * (56 + 36 * j) + x * (-40 + 37 * i), d, x, (70, 34, 35), C if j == 0 or i == 1 else A)
    a, b = c + d * 100 + x * 34, c + d * 420 + x * 150
    w.part = "jib"
    bar(w, a + y * 15, b + y * 4, 9, 11, C, B)
    bar(w, a - y * 15, b - y * 4, 9, 11, B, C)
    for i in range(3):
        w.part = "rope"
        w.plate(b - d * (24 + 34 * i), x, d, (5, 5, 31), A)
    m = b - d * 128
    for i in range(5):
        o = x * math.cos(math.tau * i / 5) + y * math.sin(math.tau * i / 5)
        w.part = "claw"
        w.plate(m + o * 26 - d * 8, W.unit(o + d * 0.8), W.unit(o - d * 0.8), (20, 8, 44), C)
        w.plate(m + o * 36 - d * 48, W.unit(o - d * 0.3), W.unit(-d - o * 0.4), (17, 8, 38), B)
    w.part = "held"
    piano(w, m - d * 100, W.unit(d + x * 0.35), turned(W.unit(d + x * 0.35), y), 0.9, A)


def office(w):
    """An armchair, a carpet, a kettle and a sign that says no."""
    d = spot(5)
    f = turned(d, X)
    g = np.cross(d, f)
    c = d * (rise(d) + 8)
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.part = "carpet"
            w.plate(c + f * 48 * i + g * 48 * j, d, f, (46, 7, 46), C if max(abs(i), abs(j)) == 2 else (B if (i + j) % 2 else A))
    w.part = "armchair"
    w.plate(c + d * 34 - f * 20, d, f, (66, 40, 62), C)
    w.plate(c + d * 86 - f * 56, W.unit(f + d * 0.15), d, (92, 20, 100), C)
    for s in (-1, 1):
        w.plate(c + d * 46 - f * 16 + g * s * 47, d, f, (22, 60, 80), B)
    w.part = "people"
    person(w, c + d * 38 - f * 4, d, f, A, B, (0.7, 1.4), 1.05)
    w.part = "sign"
    bar(w, c + f * 104 + g * 96, c + f * 104 + g * 96 + d * 120, 3, 9, B)
    w.plate(c + f * 109 + g * 96 + d * 146, f, g, (50, 8, 84), A)
    w.plate(c + f * 116 + g * 96 + d * 146, f, W.unit(g + d * 0.5), (10, 5, 72), C)
    for i in range(6):
        q = W.unit(c + f * (170 + 57 * i) + g * (18 * math.sin(2 * i) - 10))
        t = turned(q, -f if i % 3 else f)
        w.part = "people"
        person(w, q * (rise(q) + 4), q, t, (B, A, C)[i % 3], C if i % 3 == 0 else B, ((1.4, 1.4), (2.9, 2.9), (1.4, 1.4))[i % 3], 0.9)
        w.part = "carried"
        if i % 3 == 1:
            chair(w, q * (rise(q) + 128), q, t, 1.0, A)
        else:
            lamp(w, q * (rise(q) + 58) + t * 40, q, t, 0.7, C)


def gulls(w):
    for i in range(74):
        d = W.fibonacci(74)[i]
        r = 740 + 200 * ((i * 0.618) % 1)
        f = turned(d, np.cross(Z, d) + d * 0.2 + X * 0.3 * math.sin(i))
        g = np.cross(d, f)
        w.part = "gull"
        w.plate(d * r, d, f, (12, 11, 39), W.BLUE)
        for s in (-1, 1):
            w.plate(d * r + g * s * 21, W.unit(d + g * s * 0.5), W.unit(g * s - d * 0.4), (15, 5, 31), W.BLUE if i % 2 else A)
        w.plate(d * r + f * 25, d, f, (7, 7, 13), C)


def floor(w):
    def paint(d, i, h):
        q = sorted((d @ spot(k) for k in range(HEAPS)), reverse=True)
        near = q[0]
        if q[0] - q[1] < 0.17:                                    # the road goes round every heap
            return ("track2", C, False, 0)
        if near > 0.93:
            return ("yard", W.BLUE, False, 0)
        return ("track2", W.BLUE if (i // 2 + h) % 3 else B, (i + 2 * h) % 9 == 0, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    office(w)
    crane(w)
    heaps(w)
    gulls(w)
    floor(w)
    core(w)
    air.fill(w, "chair", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "carried", "sign", "armchair", "carpet", "held", "claw", "rope", "jib", "cab", "track", "thing0", "thing1", "thing2", "thing3", "thing4", "kerb", "gull", "yard", "track2", "core")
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
    "whole": look(X * 860 + Z * 560 - Y * 330, X * 100 + Z * 100, 106, Z),
    "office": look(Z * 660 + X * 420 + Y * 120, Z * 540 + X * 60, 102, Z),
    "claw": look(W.unit(X * 0.72 + Y * 0.55 + Z * 0.30) * 760 + Z * 420 - X * 40, W.unit(X * 0.72 + Y * 0.55 + Z * 0.30) * 700, 104, X),
    "wheels": look(spot(1) * 700 - X * 330, spot(1) * 560, 102, spot(1)),
    "pianos": look(spot(3) * 680 + Z * 340, spot(3) * 560, 102, spot(3)),
    "far": look(-X * 820 - Y * 330 - Z * 560, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Wicker", "cytoplasm": ("Ash", "clumps"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Space", 3), ("Velociraptor", "Mass", 2), ("Aix", "Charge", 4), ("Triops", "Time", 4), ("Beaver", "Charge", 2))]
HIVES = []
