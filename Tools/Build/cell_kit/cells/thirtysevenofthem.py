"""An army going over the snowy mountains in autumn with thirty seven elephants.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thirtysevenofthem"
SEED = 4369
NAME = "Nobody Asked the Elephants"
DESCRIPTION = "He did not want to go by sea, because they would be expecting that. So he is going round by the mountains, in the snow, with thirty seven elephants, and the path is as wide as one elephant. It is downhill from here, which is worse."
ORIGIN = {
    "maker": "a general with a cold",
    "today": "thirty seven elephants and a path as wide as one",
    "needs": "snow, and a lot of it",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


HALF = 46.0


def high(q):
    """how high the path is, all the way round"""
    return R + 24 + 92 * math.exp(-(math.atan2(math.sin(q), math.cos(q)) / 0.55) ** 2) + 12 * math.sin(3 * q)


def road(q, z=0.0, h=0.0):
    b = z / R
    d = W.unit((UP * math.cos(q) + F * math.sin(q)) * math.cos(b) + S * math.sin(b))
    return d * (high(q) + h)


def way(q):
    """along the path, and up from it"""
    f = W.unit(road(q + 0.02) - road(q - 0.02))
    return f, W.unit(np.cross(S, f)) * (1 if np.cross(S, f) @ road(q) > 0 else -1)


def rise(d):
    q, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
    h = high(q)
    if abs(z) < HALF:
        return h
    if z > 0:                                                     # up, on that side
        t = smooth(HALF, HALF + 260, z)
        return h + t * (120 + 70 * math.sin(5 * q + 0.8) + 46 * math.sin(11 * q)) * (1 - 0.75 * smooth(430, 700, z))
    return h - (h - R - 4) * smooth(HALF, HALF + 150, -z)        # and down, on the other


def elephant(w, c, u, f, k, K, up):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    col = C
    w.part = "elephant"
    for i in range(2):
        w.plate(c + f * (i - 0.5) * 32 * K + u * (59 + 3 * i) * K, u, f, (46 * K, 42 * K, 31 * K), col)
    h = c + f * 42 * K + u * 74 * K
    w.plate(h, f, u, (32 * K, 27 * K, 36 * K), col)
    for m in (-1, 1):
        w.part = "ear"
        w.plate(h + s * m * 31 * K - f * 5 * K, W.unit(f + s * m * 0.4), u, (30 * K, 5 * K, 40 * K), col)
        w.part = "tusk"
        w.plate(h + s * m * 9 * K + f * 25 * K - u * 13 * K, s, W.unit(f + u * 0.4), (5 * K, 5 * K, 24 * K), W.BLUE)
        w.part = "elephant"
        for e in (-1, 1):
            g = 0.26 * math.sin(1.7 * k + 1.5 * e + m)
            w.plate(c + f * e * 25 * K + s * m * 14 * K + u * 20 * K, s, W.unit(u + f * g), (17 * K, 16 * K, 38 * K), col)
    w.part = "trunk"
    p = h + f * 18 * K - u * 6 * K
    t = 0.2 if up else -0.9
    for j in range(5):
        v = f * math.cos(t) + u * math.sin(t)
        L = (17 - 1.6 * j) * K
        w.plate(p + v * L / 2, s, v, ((13 - 1.7 * j) * K, (13 - 1.7 * j) * K, L * 0.97), col)
        p = p + v * L
        t += 0.32 if up else 0.30 * (1 if j > 1 else -0.6)
    w.part = "rug"
    w.plate(c + u * 84 * K, u, f, (40 * K, 5 * K, 34 * K), B if k % 2 else A)
    w.part = "snow"
    w.plate(h + u * 21 * K, u, f, (24 * K, 5 * K, 20 * K), W.BLUE)
    if k % 3 != 1:                                                # somebody has to sit up there
        w.part = "tower"
        for m in (-1, 1):
            w.plate(c + u * 97 * K + s * 16 * m * K, s, f, (20 * K, 4 * K, 34 * K), B)
            w.plate(c + u * 97 * K + f * 17 * m * K, f, s, (20 * K, 4 * K, 26 * K), B)
        person(w, c + u * 89 * K, u, f, A, C, (2.5, 0.6), 0.42 * K)


def army(w):
    f, u = way(0.0)
    elephant(w, road(0.0, 0, 8), u, f, 0, 2.5, True)              # who has seen what is on the other side
    for k in range(36):
        q = 0.36 + (math.tau - 0.72) * k / 35
        f, u = way(q)
        elephant(w, road(q, 4 * math.sin(2 * k), 8), u, -f, k, 0.70, False)
    for k in range(70):
        q = 0.30 + (math.tau - 0.60) * (k + 0.5) / 70
        f, u = way(q)
        g = 1 if k % 2 else -1
        person(w, road(q, 36 * g, 9), u, -f, B if k % 3 else A, W.BLUE, (0.9, 0.3), 0.46)
        if k % 4 == 1:
            w.part = "spear"
            w.plate(road(q, 36 * g, 9) + u * 34 - f * 13, f, u, (3, 3, 70), C)


def mountain(w):
    for k in range(17):                                           # the ones that go straight up
        q = math.tau * k / 17 + 0.12
        d = W.unit(road(q, 235 + 45 * math.sin(3 * k)))
        c = d * (rise(d) - 14)
        f = W.tangent_pair(d)[0]
        tall = 118 + 46 * math.sin(2.1 * k)
        for h in range(4):
            w.part = "peak" if h > 1 else "rock"
            r = 62 * (1 - 0.23 * h)
            hoop(w, c + d * tall * (h + 0.5) / 4, d, f, r * 0.9, 6, tall / 4 * 1.05, 10, (W.BLUE,) if h > 1 else (B, B, W.BLUE), tilt=0.42, off=0.5 * (h % 2) + 0.1 * k)
    for k in range(26):                                           # some of the path has gone
        q = math.tau * k / 26 + 0.05
        for m in range(3):
            d = W.unit(road(q + 0.03 * m, -120 - 48 * m - 20 * math.sin(3 * k)))
            w.part = "stone"
            w.plate(d * (rise(d) + 15), W.unit(d + S * math.sin(k + m)), W.unit(F + UP * math.cos(2 * k + m)), (24, 19, 28), B if (k + m) % 3 else C)
    for k in range(46):                                           # trees, where there are any
        q, z = 2.4 * k, -300 - 38 * (k % 9)
        d = W.unit(road(q, z))
        w.part = "fir"
        for h in range(3):
            hoop(w, d * (rise(d) + 24 + 25 * h), d, W.tangent_pair(d)[0], 17 - 5 * h, 5, 25, 5, (A if h < 2 else W.BLUE,), tilt=0.6, off=0.5 * h)


def slopes(w):
    def paint(d, i, h):
        q, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < HALF:
            return ("path", C if (i + h) % 4 else W.BLUE, False, 0)
        if z > 0:
            return ("land", W.BLUE if (i + 2 * h) % 3 == 0 or z > 480 and i % 2 else B, (i + h) % 2 == 0, 0)
        return ("land", A if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    army(w)
    mountain(w)
    slopes(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    army(w)
    mountain(w)
    slopes(w)
    core(w)
    air.fill(w, "snowman", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="drum")
    land.first(w, "hat", "head", "arm", "man", "tusk", "trunk", "ear", "rug", "snow", "tower", "elephant", "spear", "peak", "rock", "stone", "fir", "path", "land", "core", "core")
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
    "whole": look(F * 760 - S * 760 + UP * 800, UP * 560, 104, UP),
    "leader": look(road(0.62, -150, 190), road(0.0, 0, 190), 104, UP),
    "line": look(road(-1.02, 6, 150), road(-0.72, 0, 70), 104, road(-1.02)),
    "under": look(road(0.30, -30, 60), road(0.0, 0, 150), 104, UP),
    "side": look(road(-0.95, -330, 220), road(-0.55, 0, 60), 104, road(-0.8)),
    "far": look(-F * 820 - S * 700 + UP * 560, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Shoal", "cytoplasm": ("Highpasture", "streams"), "sky": "Warmerbynow"}
FLORA = [
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Llama", "Charge", 2), ("Elasmotherium", "Mass", 2), ("Bison", "Time", 2), ("Torpedo", "Space", 4), ("Chelmon", "Charge", 4))]
HIVES = []
