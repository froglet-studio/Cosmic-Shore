"""A lake that dries up every summer until it is hundreds of round pools, each one a different colour.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "outinspots"
SEED = 4192
NAME = "It Has Come Out in Spots"
DESCRIPTION = "In the winter it is only a lake, and nobody stops. In July it gets hot, and the lake goes down, and it comes out in spots. There are three hundred and sixty five of them, and that is one for every day, somebody counted. A yellow one is next door to a green one and they do not mix. There are hard white paths in between, as wide as a person. It is medicine, they say. If you have a bad knee you sit in that one, and if you have a bad temper you sit in that one, and once two armies stopped halfway through and both got in. There is a fence now, and people stand behind it on tiptoe. Go down the paths between the rims, dip into a pool, and then go up high enough to see the whole rash."
ORIGIN = {
    "maker": "a lake with too much in it, and a hot July",
    "today": "four hundred pools that do not mix",
    "needs": "somebody with a bad knee",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


EDGE = 1.16                                                       # how far the lake goes


def pools():
    got = []
    k = 0
    for r, n, tries in ((74, 7, 500), (52, 26, 1500), (37, 60, 3000), (25, 90, 5000)):
        m = 0
        for _ in range(tries):
            k += 1
            t = 1 - (1 - math.cos(EDGE - r / R)) * ((k * 0.7549) % 1.0)
            a = math.tau * ((k * 0.5698) % 1.0)
            d = UP * t + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(max(0.0, 1 - t * t))
            if all(math.acos(min(1.0, d @ q[0])) * R > r + q[1] + 17 for q in got):
                got.append((d, r, len(got)))
                m += 1
                if m == n:
                    break
    return got


def spots(w):
    for d, r, n in pools():
        f = turned(d, F)
        s = np.cross(d, f)
        col = (A, C, B, A, C)[(n * 7 + int(9 * (d @ F) + 20)) % 5]
        two = (C, B, A)[(A, B, C).index(col)]
        up = (26, 62, 34, 92, 20, 48)[n % 6] if r > 30 else (16, 30)[n % 2]
        c = d * (R - 4)
        k = max(6, round(math.tau * r / 38))
        rows = max(1, round(up / 30))
        for h in range(rows):                                     # the white crust that it has made for itself
            w.part = "rim"
            hoop(w, c + d * up * (h + 0.5) / rows, d, f, r + 5 * (rows - 1 - h) * 0.6, k, up / rows * 0.95, 8, (col,) if h == rows - 1 else (W.BLUE,), 0.0, 0.5 * (h % 2))
        q = c + d * (up - 9)
        if r > 45:
            w.part = "pool"
            hoop(w, q, d, f, r - 19, k, 28, 6, (col,), 40.0)
            hoop(w, q, d, f, r - 45, max(4, k - 5), 20, 6, (col if n % 3 else two,), 40.0, 0.5)
            if r > 60:
                w.plate(q, d, f, (22, 6, 22), W.BLUE)
        else:
            w.part = "pool"
            hoop(w, q, d, f, r - 15, max(5, k - 1), 23, 6, (col,), 40.0)
            w.plate(q, d, f, (2 * r - 60, 6, 2 * r - 60) if r > 36 else (8, 6, 8), col)
        if r > 45 and n % 2 == 0:                                 # it is medicine, they say
            for m in ((-1, 1) if r > 60 else (1,)):
                e = q + s * m * (r - 34)
                g = -s * m
                w.part = "man"
                w.plate(e + d * 17, g, d, (27, 17, 32), (B, A)[m > 0] if col is C else C)
                w.plate(e + d * 45, g, d, (17, 17, 19), W.BLUE)
                w.plate(e + d * 58, d, g, (24, 6, 25), C if col is not C else B)
                for z in (-1, 1):
                    w.plate(e + d * 28 + np.cross(d, g) * z * 27 - g * 6, d, np.cross(d, g), (9, 9, 32), W.BLUE)


def fence(w):
    n = 46
    for i in range(n):
        a = math.tau * i / n
        d = spot(a, EDGE + 0.06)
        f = turned(d, UP)
        s = np.cross(d, f)
        w.part = "fence"
        w.plate(d * (R + 24), f, d, (8, 8, 52), B)
        for h in (22, 42):
            w.plate(spot(a + math.pi / n, EDGE + 0.06) * (R + h), turned(spot(a + math.pi / n, EDGE + 0.06), UP), np.cross(spot(a + math.pi / n, EDGE + 0.06), turned(spot(a + math.pi / n, EDGE + 0.06), UP)), (7, 5, 52), W.BLUE)
        if i % 3:
            e = spot(a, EDGE + 0.13)
            person(w, e * (R + 6), e, turned(e, UP), (A, C, B)[i % 3 if i % 2 else 0], W.BLUE, ((0.5, 0.5), (0.5, 2.4), (1.5, 1.5))[i % 3], 0.6)


def hills(d):
    r = math.acos(max(-1.0, min(1.0, d @ UP)))
    if r < EDGE + 0.16:
        return 0.0
    a = math.atan2(d @ S, d @ F)
    return smooth(EDGE + 0.16, EDGE + 0.62, r) * (74 + 44 * math.cos(4 * a + 0.6) + 26 * math.sin(7 * a + 3 * r))


def pines(w):
    AT.clear()
    for k in range(900):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ UP > math.cos(EDGE + 0.33) or any(d @ q > math.cos(0.172) for q in AT):
            continue
        AT.append(d)
        n = len(AT)
        f = turned(d, F if abs(d @ F) < 0.8 else S)
        c = d * (R + hills(d))
        k2 = 1.0 + 0.3 * math.sin(2.1 * n)
        w.part = "trunk"
        w.plate(c + d * 12 * k2, f, d, (12, 12, 30 * k2), W.BLUE)
        for h in range(3):
            w.part = "pine"
            hoop(w, c + d * (40 + 34 * h) * k2, d, f, (31 - 8 * h) * k2, 6 - h // 2, 40 * k2, 7, (A if n % 4 else B,), 0.55, 0.5 * (h % 2))


AT = []


def country(w):
    def paint(d, i, h):
        r = math.acos(max(-1.0, min(1.0, d @ UP)))
        if r < EDGE:
            return ("mud", W.BLUE, (i + 2 * h) % 3 == 0, 0)
        return ("hill", (B, W.BLUE, B, C)[(i // 2 + h) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 8 + hills(d), 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    spots(w)
    fence(w)
    pines(w)
    country(w)
    core(w)
    air.fill(w, "drop", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="button")
    land.first(w, "man", "pool", "rim", "fence", "trunk", "pine", "mud", "hill", "core")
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
    "whole": look(F * 420 + S * 260 + UP * 860, UP * 440, 104, UP),
    "paths": look(spot(0.4, 0.95) * 600, spot(0.6, 0.2) * 520, 104, UP),
    "bather": look(spot(2.1, 0.62) * 620, spot(2.3, 0.18) * 500, 104, UP),
    "fence": look(spot(4.0, 1.42) * 660, spot(4.0, 0.7) * 500, 104, UP),
    "above": look(UP * 880 + F * 40, UP * 400, 104, F),
    "far": look(-F * 860 - S * 560 + UP * 460, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Agate", "membrane": "Cranesover", "cytoplasm": ("Nohurry", "even"), "sky": "Colony"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Acacia", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WaterBug", "Mass", 4), ("Solifuge", "Charge", 4), ("Paddlefish", "Space", 4), ("TreeFrog", "Time", 4), ("Carassius", "Time", 4))]
HIVES = []
