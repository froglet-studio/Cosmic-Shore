"""Ground which freezes and thaws until the stones have put themselves in rings.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thestonessortthemselves"
SEED = 3947
NAME = "Nobody Put Them There Either"
DESCRIPTION = "Frozen ground covered with rings of sorted stones, each round a dome of fine soil, turning to stripes where the ground slopes."
ORIGIN = {
    "maker": "ice, one night at a time",
    "today": "a very slow dance for stones",
    "needs": "about ten thousand winters",
}
G0 = 456.0
H = W.frame([0.15, 0.96, 0.24], [0.95, -0.20, -0.22])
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


RINGS = W.fibonacci(38)
FAR = 0.30


def nearest(d):
    v = sorted(((math.acos(max(-1, min(1, float(d @ c)))), i) for i, c in enumerate(RINGS)))
    return v[0][0], v[1][0], v[0][1]


def rise(d):
    """Each ring is round a small hill of mud, and the frost has pushed the hill up."""
    a, b, i = nearest(d)
    return 468 + (26 + 14 * (i % 3)) * smooth(0.96, 0.25, a / max(b, 1e-6)) + 3 * math.sin(11 * (d @ X)) * math.sin(9 * (d @ Z))


def stone(w, c, u, f, K, hue, lean=0.0):
    """Three slabs and it has made up its mind."""
    u = W.unit(u + f * lean)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    w.part = "stone"
    w.plate(c + u * 11 * K, u, f, (34 * K, 20 * K, 40 * K), hue)
    w.plate(c + u * 29 * K + s * 2 * K, u, s, (30 * K, 14 * K, 26 * K), W.BLUE if hue != W.BLUE else B)


def circles(w):
    """All the big ones have gone to the outside."""
    for i, c in enumerate(RINGS):
        x, y = W.tangent_pair(c)
        n = 18
        for j in range(n):
            a = math.tau * (j + 0.4 * (i % 2)) / n
            o = x * math.cos(a) + y * math.sin(a)
            lo, hi = 0.05, 0.40                                   # walk out until it is half way to somebody else
            for _ in range(9):
                m = (lo + hi) / 2
                p = W.unit(c * math.cos(m) + o * math.sin(m))
                near, second, k = nearest(p)
                lo, hi = (m, hi) if k == i and near / second < 0.87 else (lo, m)
            p = W.unit(c * math.cos(lo) + o * math.sin(lo))
            if (i, j) == (0, 3):
                continue
            stone(w, p * (rise(p) + 3), p, W.unit(np.cross(p, o)), 0.80 + 0.32 * ((j * 0.618 + i * 0.37) % 1), (C, B, C, B, B)[i % 5])


def needles(w):
    """This is how it is done. It grows underneath, in the night, and up they go."""
    for k, i in enumerate((1, 4, 7, 10, 14, 17, 21, 24, 28, 31, 35)):
        c = RINGS[i]
        x, y = W.tangent_pair(c)
        H = 150 + 75 * (k % 4)
        base = rise(c) - 4
        for j in range(19):
            a = 2.39996 * j
            r = 8.6 * math.sqrt(j + 0.3)
            o = (x * math.cos(a) + y * math.sin(a))
            tall = H * (1 - 0.018 * (j % 5) * (j > 9))
            m = 3 if tall < 260 else 4
            for h in range(m):                                    # one stripe for every night
                w.part = "ice"
                w.plate(c * (base + tall * (h + 0.5) / m) + o * (r * 2.0 + 3 * math.sin(3.1 * h + j)), o, c, (8, 8, tall / m * 0.95), A if (h + k) % 2 else W.BLUE)
        p = c * (base + H + 4)
        w.part = "boulder"
        for q in W.fibonacci(26):
            v = x * (q @ X) * 66 + y * (q @ Y) * 54 + c * (q @ Z) * 42
            nn = W.unit(x * (q @ X) / 66 + y * (q @ Y) / 54 + c * (q @ Z) / 42)
            w.plate(p + c * 42 + v, nn, W.tangent_pair(nn)[0], (37, 10, 37), (C, B)[k % 2])


def late(w):
    """One of them is in the wrong ring and everybody has noticed."""
    c = RINGS[0]
    x, y = W.tangent_pair(c)
    stone(w, c * (rise(c) + 2), c, x, 1.5, A, 0.12)
    w.part = "people"
    for i, (r, a) in enumerate(((0.17, 0.4), (0.155, 1.1))):
        o = x * math.cos(a) + y * math.sin(a)
        d = W.unit(c * math.cos(r) + o * math.sin(r))
        person(w, d * (rise(d) + 3), d, W.unit(-o - d * (-o @ d)), (C, A)[i], W.BLUE, ((2.5, 0.5), (0.9, 0.9))[i], 0.95)
    for i in range(34):
        d = RINGS[(i * 5 + 2) % len(RINGS)]
        u, v = W.tangent_pair(d)
        e = W.unit(d + (u * math.cos(1.9 * i) + v * math.sin(1.9 * i)) * 0.09)
        w.sow(e * (rise(e) + 2), e, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def ground_(w):
    def paint(d, i, h):
        a, b, k = nearest(d)
        t = a / max(b, 1e-6)
        if t > 0.80:
            return ("gravel", W.BLUE, False, 0)
        return ("mud", (A, C, W.BLUE, B, C)[k % 5], False, 0)
    ground(w, rise, 38, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    late(w)
    needles(w)
    circles(w)
    ground_(w)
    core(w)
    air.fill(w, "flake", "fence", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="button")
    land.first(w, "people", "stone", "boulder", "ice", "gravel", "mud", "core")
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
    "whole": look(RINGS[1] * 1080 + X * 160, RINGS[1] * 300, 104, X),
    "late": look(W.unit(RINGS[0] + W.tangent_pair(RINGS[0])[0] * 0.42) * 640, RINGS[0] * 500, 104, RINGS[0]),
    "lift": look(W.unit(RINGS[7] + W.tangent_pair(RINGS[7])[1] * 0.50) * 660, RINGS[7] * 690, 104, RINGS[7]),
    "rings": look(W.unit(RINGS[12] + RINGS[15] * 0.3) * 720, RINGS[17] * 520, 106, RINGS[12]),
    "low": look(W.unit(RINGS[20] + RINGS[24] * 0.25) * 560, RINGS[24] * 620, 108, RINGS[20]),
    "far": look(-RINGS[1] * 1060 + Y * 200, Y * 0, 104, X),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Honeycomb", "cytoplasm": ("Snowflake", "layers"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Mass", 2), ("Diplodocus", "Charge", 2), ("Kudu", "Space", 2), ("Smilodon", "Time", 2), ("Llama", "Charge", 2))]
HIVES = []
