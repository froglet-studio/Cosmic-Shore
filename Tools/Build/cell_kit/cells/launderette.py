"""A launderette at night, twelve round windows in a ring with the washing going round behind them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "launderette"
SEED = 4009
NAME = "Whose Is the Red Sock"
DESCRIPTION = "Twelve machines are going round, and one person is reading. Somebody has put a red sock in. Nobody has said anything yet, but everything is coming out pink."
ORIGIN = {
    "maker": "a ring of tired machines and a bag of small change",
    "today": "a lamp, and somewhere warm at two in the morning",
    "needs": "somebody to own up",
}
G0 = 456.0
H = W.frame([0.24, 0.90, 0.36], [0.92, -0.26, 0.28])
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


UP = W.unit(Y + X * 0.10)
E1 = W.unit(np.cross(UP, Z))
E2 = np.cross(E1, UP)
R = 742.0                                                         # to the glass


def spot(a):
    o = E1 * math.cos(a) + E2 * math.sin(a)
    return o, np.cross(UP, o)


OPEN = 5
N = 12


def machines(w):
    for k in range(N):
        a = math.tau * k / N
        o, v = spot(a)
        c = o * R
        hue = B if k % 2 else W.BLUE
        half = R * math.tan(math.pi / N) - 6
        w.part = "machine"
        for i in range(16):                                       # the front, with a hole in it for the window
            b = math.tau * (i + 0.5) / 16
            e = v * math.cos(b) + UP * math.sin(b)
            reach = min(half / max(1e-6, abs(math.cos(b))), 190 / max(1e-6, abs(math.sin(b))))
            r0 = 146
            w.plate(c + e * (r0 + reach) / 2, o, e, (math.tau * (r0 + reach) / 2 / 16 * 0.93, 9, (reach - r0) * 0.94), hue)
        w.plate(c + UP * 243 - o * 8, W.unit(o - UP * 0.3), v, (74, 9, half * 1.94), A)
        w.part = "knob"
        for j in range(3):
            w.plate(c + UP * 243 - o * 18 + v * (0.62 * half - 34 * j), o, UP, (20, 9, 20), C)
        w.plate(c + UP * 243 - o * 17 - v * 0.42 * half, o, v, (30, 7, 78), W.BLUE)
        w.part = "machine"
        for z in (-1, 1):
            w.plate(c + o * 122 + UP * z * 200, UP, v, (232, 9, half * 1.96), hue)
        drum(w, "drum", c + o * 26, c + o * 228, 150, 150, 18, W.BLUE, hue)
        swing = k == OPEN
        for i in range(18):
            b = math.tau * i / 18
            e = v * math.cos(b) + UP * math.sin(b)
            q = c + e * 139 - o * 13
            if swing:                                             # that one has been emptied, more or less
                q = c - v * 150 - o * (13 + 139 + 139 * math.cos(b)) + UP * 139 * math.sin(b)
                e = -o * math.cos(b) + UP * math.sin(b)
            w.part = "door"
            w.plate(q, v if swing else o, np.cross(v if swing else o, e), (28, 14, 46), A)


def washing(w):
    """Round, and round, and over, and down."""
    for k in range(N):
        if k == OPEN:
            continue
        a = math.tau * k / N
        o, v = spot(a)
        c = o * R
        for i in range(34):
            q = i / 34
            b = -2.399963 * i + 0.9 * k
            r = 28 + 92 * math.sqrt(q)
            e = v * math.cos(b) + UP * math.sin(b)
            t = np.cross(o, e)
            deep = 26 + 118 * ((i * 7 + k) % 9) / 9
            pink = (C, C, W.BLUE, C, A if k % 3 == 0 else C, W.BLUE)[(i + k) % 6]
            w.part = "washing"
            w.plate(c + e * r + o * deep, W.unit(e + o * 0.5 * math.sin(i)), W.unit(t + e * 0.35), (35, 7, 48 + 15 * (i % 3)), pink)
        if k == 2:                                                # there it is
            w.part = "sock"
            w.plate(c - o * 30 + UP * 22, o, UP, (25, 9, 58), C)
            w.plate(c - o * 30 - UP * 14 + v * 15, o, v, (23, 9, 47), C)
            w.plate(c - o * 30 + UP * 56, o, v, (9, 10, 28), W.BLUE)


def suds(w):
    """Number six has had too much powder."""
    o, v = spot(math.tau * OPEN / N)
    for i in range(46):
        t = i / 46
        b = 2.399963 * i
        r = 20 + 125 * t ** 0.7
        p = o * (R - 26 - 200 * t) - UP * (90 + 190 * t * t) + (v * math.cos(b) + UP * 0.5 * math.sin(b)) * r
        if np.linalg.norm(p) < 505:
            p = W.unit(p) * 505
        s = 17 + 11 * ((i * 5) % 4)
        x, y = W.tangent_pair(W.unit(p - o * R))
        for j in range(4):
            q = math.tau * j / 4 + i
            e = x * math.cos(q) + y * math.sin(q)
            w.part = "bubble"
            w.plate(p + e * s * 0.7, W.unit(e - o * 0.6), np.cross(x, y), (s, 5, s * 1.1), W.BLUE if i % 4 else A)


def floor(w):
    for ring in range(4):
        r = 566 + 47 * ring
        n = 2 * round(math.tau * r / 60 / 2)
        for i in range(n):
            o, v = spot(math.tau * (i + 0.5) / n)
            w.part = "floor"
            w.plate(o * r - UP * 206, UP, v, (45, 9, math.tau * r / n * 0.95), (B if (i + ring) % 2 else W.BLUE) if ring else A)
            if i % 4 == 0 and ring in (1, 3):
                w.sow(o * r - UP * 199, UP, (W.BED, W.CLIMB)[ring // 2])


def bench(w):
    """She has got to the good bit."""
    for i in range(20):
        a = math.tau * (0.5 + 5) / 12 + 0.115 * (i - 10) + 1.9
        o, v = spot(a)
        w.part = "bench"
        for j in range(2):
            w.plate(o * (586 + 21 * j) - UP * 166, UP, v, (18, 8, 64), C)
        if i % 4 == 0:
            w.plate(o * 596 - UP * 187, v, UP, (40, 8, 30), W.BLUE)
    o, v = spot(math.tau * 5.5 / 12 + 1.9)
    c = o * 594 - UP * 160
    w.part = "reader"
    w.plate(c + UP * 30, o, UP, (39, 22, 50), A)
    w.plate(c + UP * 71, o, UP, (24, 24, 25), W.BLUE)
    w.plate(c + UP * 89 - o * 3, UP, o, (31, 14, 33), B)
    w.plate(c + UP * 9 + o * 25, UP, o, (34, 16, 48), B)
    w.plate(c - UP * 17 + o * 48, o, UP, (32, 14, 46), B)
    for z in (-1, 1):
        w.plate(c + UP * 37 + v * z * 24 + o * 20, v, W.unit(o + UP * 0.15), (10, 10, 44), A)
        w.part = "book"
        w.plate(c + UP * 49 + o * 46 + v * z * 13, W.unit(-o + UP * 0.35 - v * z * 0.35), v, (36, 5, 25), W.BLUE)
        w.part = "reader"
    for k, a in enumerate((0.9, 1.7, 3.6, 5.9)):                  # baskets, and what has come out so far
        o, v = spot(a)
        c = o * 648 - UP * 198
        for j in range(8):
            b = math.tau * j / 8
            e = o * math.cos(b) + v * math.sin(b)
            w.part = "basket"
            w.plate(c + e * 37 + UP * 22, W.unit(e - UP * 0.2), UP, (27, 6, 42), A)
        for j in range(7):
            b = 2.4 * j
            w.part = "folded"
            w.plate(c + UP * (34 + 8 * j) + (o * math.cos(b) + v * math.sin(b)) * 11, UP, o * math.cos(b) - v * math.sin(b), (41, 7, 52), C if j % 3 else W.BLUE)


def lights(w):
    """One of them is going to go. It has been going to go since March."""
    for k in range(N):
        o, v = spot(math.tau * (k + 0.5) / N)
        c = o * 640 + UP * 392
        if k == 7:
            continue
        w.part = "tube"
        w.plate(c, UP, v, (17, 13, 232), A)
        w.plate(c + UP * 18, UP, v, (46, 6, 250), W.BLUE)
        for z in (-1, 1):
            w.plate(c + UP * 66 + v * z * 88, v, UP, (5, 5, 92), W.BLUE)


def heap(w):
    """Everybody's, from the whole street. It is all in there somewhere."""
    def rise(d):
        return 470 + 15 * math.sin(7 * (d @ UP) + 2 * math.sin(3 * (d @ E1))) + 9 * math.sin(9 * (d @ E2) + 1)

    def paint(d, i, h):
        k = int(4 + 2.4 * math.sin(4 * (d @ E1) + 2 * (d @ UP)) + 2.4 * math.sin(5 * (d @ E2) - 1.5 * (d @ UP)))
        return ("heap", (W.BLUE, A, W.BLUE, B, C, W.BLUE, B, A, W.BLUE)[k % 9], (i + 2 * h) % 4 == 0, 0)
    ground(w, rise, 30, paint, W.unit(UP + E1))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    washing(w)
    bench(w)
    machines(w)
    suds(w)
    floor(w)
    lights(w)
    heap(w)
    core(w)
    land.first(w, "sock", "book", "reader", "knob", "washing", "door", "folded", "basket", "bench", "tube", "machine", "drum", "bubble", "floor", "heap", "core")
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
    "whole": look(UP * 860 + E1 * 640 - E2 * 330, UP * -30, 108, UP),
    "windows": look(spot(0.35)[0] * 555 + UP * 60, spot(math.tau * 2 / 12)[0] * 780 + UP * 10, 104, UP),
    "reader": look(spot(math.tau * 5.5 / 12 + 1.62)[0] * 660 - UP * 70, spot(math.tau * 5.5 / 12 + 1.9)[0] * 600 - UP * 120, 98, UP),
    "suds": look(spot(math.tau * 5 / 12 - 0.40)[0] * 560 + UP * 90, spot(math.tau * 5 / 12)[0] * 720 - UP * 80, 104, UP),
    "inside": look(spot(math.tau * 2 / 12)[0] * 600 + UP * 30, spot(math.tau * 2 / 12)[0] * 800, 92, UP),
    "far": look(-UP * 700 - E1 * 780 + E2 * 260, UP * 0, 106, UP),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Puzzle", "cytoplasm": ("Linen", "globes"), "sky": "Allofithis"}
FLORA = [
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Peafowl", "Mass", 4), ("PeacockSpider", "Charge", 4), ("Argusianus", "Space", 4), ("Poodle", "Time", 4), ("Paradisaea", "Charge", 4))]
HIVES = []
