"""One small lump of gold, beaten until it covers the roof.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "goldleaf"
SEED = 3982
NAME = "That Was One Ring"
DESCRIPTION = "Men with hammers beating a lump of gold thinner and thinner until one sheet blows away over the houses."
ORIGIN = {
    "maker": "one ring, and it was not a big one",
    "today": "a roof you can see from the next country, and none of it weighs anything",
    "needs": "everybody to breathe out the other way",
}
G0 = 456.0
H = W.frame([0.95, 0.12, -0.27], [-0.10, 0.99, 0.10])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)

HALL = W.unit(Z)


def rise(d):
    return 468 + 3 * math.sin(5 * (d @ X)) * math.sin(5 * (d @ Y) + 1)


def ring(a):
    return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)


def dome(w):
    """That is the roof. They are about two thirds of the way."""
    n0 = 24
    for h in range(9):
        t = (h + 0.5) / 9
        q = t * 1.42
        R = 196 * math.cos(q) ** 0.85 * (1 + 0.16 * math.sin(math.pi * t))
        z = 640 + 250 * math.sin(q) ** 1.1
        n = max(5, round(math.tau * R / 50))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o, s = ring(a)
            done = (a / math.tau + 0.11 * h) % 1 < 0.66
            w.part = "leafed" if done else "bare"
            w.plate(Z * z + o * R, W.unit(o * math.cos(q) + Z * math.sin(q)), s, (47, 12, math.tau * R / n * 0.95), C if done else W.BLUE)
    for h in range(5):
        w.part = "leafed"
        w.plate(Z * (900 + 27 * h), X, Z, ((34, 22, 30, 16, 8)[h], (34, 22, 30, 16, 8)[h], 25), C)
    for i in range(12):
        o, s = ring(math.tau * i / 12)
        w.part = "pillar"
        r = 188
        z0 = math.sqrt(468 ** 2 - r * r)
        bar(w, Z * z0 + o * r, Z * 614 + o * r, 4, 25, W.BLUE, B)
        w.part = "beam"
        w.plate(Z * 624 + o * 196, o, s, (22, 26, math.tau * 196 / 12 * 0.93), B)
    for k in range(5):                                            # on ropes, with a brush made from a squirrel
        a = math.tau * (0.70 + 0.075 * k)
        o, s = ring(a)
        t = 0.18 + 0.13 * k
        q = t * 1.42
        p = Z * (640 + 250 * math.sin(q) ** 1.1) + o * (196 * math.cos(q) ** 0.85 * (1 + 0.16 * math.sin(math.pi * t)) + 28)
        u = W.unit(Z + o * 0.35)
        w.part = "people"
        person(w, p, u, turned(u, -o), (A, B)[k % 2], C, (2.2, 1.4), 0.66)
        w.part = "rope"
        bar(w, p + Z * 58, Z * 960, 5, 5, B)


def beaters(w):
    """Six men, six hammers, eleven hours. They do not need the radio."""
    for k in range(6):
        a = math.tau * k / 6
        o, s = ring(a)
        d = W.unit(o * 0.985 + Z * 0.17)
        f = turned(d, s)
        g = np.cross(d, f)
        c = d * (rise(d) + 4)
        for i in range(8):
            e = f * math.cos(math.tau * i / 8) + g * math.sin(math.tau * i / 8)
            for h in range(2):
                w.part = "block"
                w.plate(c + e * 31 + d * (15 + 29 * h), e, d, (24, 13, 27), B if h else W.BLUE)
        w.plate(c + d * 63, d, f, (66, 9, 66), W.BLUE)
        w.part = "packet"                                         # the gold is in the middle of that, being told
        w.plate(c + d * 74, d, f, (44, 9, 44), A)
        p = W.unit(d - f * 0.165)
        lean = W.unit(p + turned(p, f) * (0.32 if k % 2 else -0.04))
        w.part = "people"
        person(w, p * (rise(p) + 4), lean, turned(lean, f), (A, B, A)[k % 3], C if k % 3 != 1 else W.BLUE, (2.95, 2.95) if k % 2 == 0 else (1.3, 1.3), 1.15)
        top = p * (rise(p) + 4) + p * (196 if k % 2 == 0 else 96) + f * (34 if k % 2 == 0 else 62)
        v = W.unit(f * 0.8 + p * 0.6) if k % 2 == 0 else W.unit(f + p * 0.1)
        w.part = "hammer"
        w.plate(top, np.cross(v, g), v, (9, 9, 66), C)
        w.plate(top + v * 44, v, W.unit(np.cross(g, v)), (31, 26, 48), W.BLUE)


def stages(w):
    """That is how big it was. And after an hour. And after lunch."""
    for k in range(5):
        d = W.unit(ring(0.45 + 0.42 * k)[0] * 0.80 - Z * (0.42 + 0.02 * k))
        x = turned(d, Z)
        y = np.cross(d, x)
        n = k + 1
        K = 21 + 2.5 * k
        T = (30, 17, 9, 6, 4)[k]
        for i in range(n):
            for j in range(n):
                w.part = "sheet"
                p = d * (rise(d) + 90 + 4 * math.sin(2 * i + 3 * j) * k) + x * (i - (n - 1) / 2) * K + y * (j - (n - 1) / 2) * K
                u = W.unit(d + x * 0.05 * k * math.sin(2 * i + j) + y * 0.05 * k * math.cos(i - 2 * j))
                w.plate(p, u, turned(u, x), (K * 0.94, T, K * 0.94), C)
        for s in (-1, 1):
            for t in (-1, 1):
                w.part = "table"
                w.plate(d * (rise(d) + 29) + x * s * (n * K / 2 - 6) + y * t * (n * K / 2 - 6), x, d, (9, 9, 54), B)
        w.plate(d * (rise(d) + 63), d, x, (n * K + 12, 8, n * K + 12), W.BLUE)


def blown(w):
    """Somebody opened a door. That one is going to be the sea's."""
    for k in range(9):
        a = 1.1 + 0.55 * k
        z = 0.32 - 0.17 * k + 0.12 * math.sin(2 * k)
        z = max(-0.9, min(0.9, z))
        m = math.sqrt(1 - z * z)
        d = ring(a)[0] * m + Z * z
        r = 760 + 160 * math.sin(1.3 * k) ** 2
        x = turned(d, ring(a)[1] + Z * 0.4 * math.sin(k))
        y = np.cross(d, x)
        n = 4 if k % 2 else 5
        for i in range(n):
            for j in range(n):
                q = (i - (n - 1) / 2) * 27
                p = (j - (n - 1) / 2) * 27
                b = 0.42 * math.sin(0.045 * q + 0.03 * p + k)
                u = W.unit(d + x * b * 1.4 + y * 0.3 * math.cos(0.04 * p + k))
                w.part = "loose"
                w.plate(d * (r + 23 * math.cos(0.045 * q + 0.03 * p + k)) + x * q + y * p, u, turned(u, x), (24, 4, 25), C)
        if k in (1, 4, 6):
            e = W.unit(d - x * 0.10)
            w.part = "people"
            person(w, e * (rise(e) + 4), e, turned(e, x), (B, A, B)[k // 3], A if k != 4 else C, (2.9, 2.5), 1.0)


def town(w):
    for i, d in enumerate(W.fibonacci(170)):
        if d @ Z > 0.45 or min(np.linalg.norm(d - W.unit(ring(math.tau * k / 6)[0] * 0.985 + Z * 0.17)) for k in range(6)) < 0.36:
            continue
        if min(np.linalg.norm(d - W.unit(ring(0.45 + 0.42 * k)[0] * 0.80 - Z * 0.46)) for k in range(5)) < 0.30:
            continue
        c = d * (rise(d) + 3)
        if i % 4 == 0:
            w.sow(c, d, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])
        elif i % 4 == 2:
            round_tree(w, c, d, 1.0, A)
        else:
            cottage(w, c, d, turned(d, ring(i)[0] + Z * 0.2), 1.1, W.BLUE, B if i % 4 == 1 else A)


def floor(w):
    def paint(d, i, h):
        if d @ Z > 0.55:
            return ("court", A if (i + h) % 2 else W.BLUE, False, 0)
        return ("street", (B, W.BLUE, B)[(i // 2 + h) % 3], False, 0)
    ground(w, rise, 28, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    dome(w)
    beaters(w)
    stages(w)
    blown(w)
    town(w)
    floor(w)
    core(w)
    air.fill(w, "crown", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="leaf")
    land.first(w, "people", "hammer", "packet", "sheet", "block", "table", "loose", "rope", "leafed", "bare", "pillar", "beam", "house", "roof", "trunk", "leaf", "court", "street", "core")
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
    "whole": look(X * 760 + Z * 860 - Y * 430, Z * 520, 106, Z),
    "roof": look(Z * 860 + X * 160 - Y * 400, Z * 760, 104, Z),
    "beat": look(X * 800 + Y * 260 + Z * 200, X * 540 + Z * 130, 102, Z),
    "in": look(Z * 545 + X * 120, Z * 690 - X * 100, 110, X),
    "sheet": look(ring(1.0)[0] * 760 - Z * 420, ring(1.1)[0] * 440 - Z * 270, 104, Z),
    "far": look(-X * 860 + Y * 480 - Z * 200, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Vault", "membrane": "Alleycats", "cytoplasm": ("Petal", "even"), "sky": "Armsfolded"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corgi", "Time", 4), ("Earwig", "Charge", 4), ("Dachshund", "Mass", 4), ("Dryocopus", "Space", 4), ("Tapirus", "Mass", 2))]
HIVES = []
