"""Three candles, as tall as houses, and nobody has ever said why.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "upthehillrunning"
SEED = 4129
NAME = "It Is Always the Same One That Wins"
DESCRIPTION = "Three enormous wooden candles each carried by a team of twenty people, all running up a steep street in the rain, leaning over at the corners."
ORIGIN = {
    "maker": "a very steep town, and a day in May",
    "today": "three saints, who weigh as much as a car each",
    "needs": "legs. There are twenty people under each one",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.93, 0.0, 0.37])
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
R = 456.0
LIFT = 236.0                                                      # and all of it is uphill
TURNS = 1.55


def way(q):
    """q from 0 at the bottom to 1 at the top. The street goes round the hill."""
    a = 1.52 - 1.24 * q
    g = math.tau * TURNS * q
    return UP * math.cos(a) + (X * math.cos(g) + Z * math.sin(g)) * math.sin(a)


def rise(d):
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    v = min(1.0, max(0.0, (1.55 - a) / 1.22))
    return R + LIFT * v ** 1.15


def on(q):
    e = 0.004
    d = way(q)
    f = way(q + e) * rise(way(q + e)) - way(q - e) * rise(way(q - e))
    u = W.unit(d + UP * 0.25)
    f = W.unit(f - u * (f @ u))
    return d * rise(d), u, f, np.cross(u, f)


def off(d):
    """how far from the middle of the street, in units"""
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    best = 9e9
    g = math.atan2(d @ Z, d @ X)
    for k in range(-1, 3):
        q = (g / math.tau + k) / TURNS
        if -0.02 <= q <= 1.02:
            best = min(best, abs((1.52 - 1.24 * q) - a) * R)
    return best


def candle(w, q, col, k):
    """It is a candle. That is what everybody calls it. It is made of wood, and it is not on fire."""
    p, u, f, s = on(q)
    lean = (0.16, -0.20, 0.26)[k]
    v = W.unit(u + s * lean + f * 0.13)
    base = p + u * 92
    for i in range(5):                                            # the frame, which goes on the shoulders
        for m in (-1, 1):
            w.part = "poles"
            w.plate(p + u * 80 + s * m * 27 + f * (i - 2) * 44, u, f, (13, 13, 43), W.BLUE)
        w.plate(p + u * 88 + f * (i - 2) * 41, u, s, (13, 9, 84), B if col is not B else C)
    y = 0
    for h, (r0, r1, H) in enumerate(((13, 40, 74), (40, 13, 74), (13, 34, 64), (34, 11, 64))):
        for j in range(8):
            g = math.tau * j / 8
            o = f * math.cos(g) + s * math.sin(g)
            o = W.unit(o - v * (o @ v))
            r = (r0 + r1) / 2
            w.part = "candle"
            w.plate(base + v * (10 + y + H / 2) + o * r, W.unit(o - v * (r1 - r0) / H), v, (math.tau * max(r, 24) / 8 * 0.86, 8, H * 0.94), col if j % 2 else W.BLUE)
        if h % 2 == 0:
            for j in range(8):
                g = math.tau * (j + 0.5) / 8
                o = f * math.cos(g) + s * math.sin(g)
                o = W.unit(o - v * (o @ v))
                w.part = "gilding"
                w.plate(base + v * (10 + y + H) + o * (r1 + 9), o, np.cross(v, o), (15, 9, math.tau * r1 / 8 * 0.8), B if col is not B else C)
        y += H
    top = base + v * (14 + y)                                     # and a small man on the top of it, holding on
    w.part = "saint"
    person(w, top, v, f, col, B if col is not B else A, (2.4, 1.1), 0.86)
    n = 0
    for m in (-1, 1):
        for x in range(7):
            for z in (42, 66):
                if z == 66 and x in (0, 6):
                    continue
                c = p + f * (x - 3) * 36 + s * m * z
                w.part = "runner"
                person(w, c, W.unit(u + f * 0.30 - s * m * 0.08), f, col, W.BLUE, ((1.7, 2.5), (2.5, 1.2))[(x + n) % 2], 0.70)
                n += 1


def race(w):
    for k, (q, col) in enumerate(((0.80, C), (0.655, A), (0.51, B))):
        candle(w, q, col, k)
    for k in range(150):                                          # everybody else is up against the wall, breathing in
        q = 0.02 + 0.96 * (k // 2) / 75
        p, u, f, s = on(q)
        m = 1 if k % 2 else -1
        d = W.unit(p + s * m * (100 + 7 * (k // 2 % 2)))
        w.part = "crowd"
        person(w, d * rise(d), W.unit(d + UP * 0.25), W.unit(-s * m + f * 0.5), (C, A, B, W.BLUE)[(k // 2 + (m > 0)) % 4], (B, W.BLUE, C)[k % 3], ((2.7, 2.6), (0.4, 2.8), (2.6, 0.6))[k // 2 % 3], 0.58)


HOUSES = []


def town(w):
    HOUSES.clear()
    d = UP                                                        # the church is at the top, and there is a door to get in by before anybody shuts it
    c = UP * rise(UP)
    for h in range(5):
        for j in range(4):
            o = X * math.cos(math.tau * j / 4) + Z * math.sin(math.tau * j / 4)
            w.part = "church"
            w.plate(c + o * 46 + UP * (26 + 52 * h), o, UP, (86, 9, 50), W.BLUE if h % 2 else B)
            if h == 4:
                w.part = "bell"
                w.plate(c + o * 20 + UP * 240, o, UP, (26, 7, 34), C)
    for h in range(3):
        for j in range(4):
            o = X * math.cos(math.tau * j / 4) + Z * math.sin(math.tau * j / 4)
            w.part = "steeple"
            w.plate(c + o * (38 - 14 * h) + UP * (284 + 46 * h), W.unit(o + UP * 0.35), UP, (74 - 27 * h, 8, 46), C)
    for k in range(700):
        z = 1 - 1.75 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (X * math.cos(a) + Z * math.sin(a)) * math.sqrt(max(0.0, 1 - z * z))
        if d @ UP > math.cos(0.30) or off(d) < 134 or any(d @ e > math.cos(0.165) for e in HOUSES):
            continue
        HOUSES.append(d)
        n = len(HOUSES)
        up = W.unit(d + UP * 0.35) if d @ UP > 0 else d
        f = turned(up, UP + X * 0.01)
        s = np.cross(up, f)
        c = d * (rise(d) - 12)
        H = 2 + n % 3
        col = (W.BLUE, B, W.BLUE, C, W.BLUE, A)[n % 6]
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 27 + up * (22 + 43 * h), f, s, (41, 7, 62), col)
                w.plate(c + s * m * 34 + up * (22 + 43 * h), s, f, (41, 7, 46), col)
            w.part = "window"
            w.plate(c - f * 33 + up * (24 + 43 * h) + s * 13 * (-1) ** h, f, up, (15, 4, 23), A if col is not A else B)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + f * m * 17 + up * (43 * H + 11), W.unit(up + f * m * 0.55), s, (41, 7, 76), B if col is not B else W.BLUE)
        if n % 2:                                                 # a flag out of every other window
            w.part = "flag"
            w.plate(c - f * 45 + up * (43 * H - 20) - s * 12, s, up, (22, 4, 38), (C, A, B)[n // 2 % 3])

    def paint(d, i, h):
        if d @ UP > math.cos(0.26):
            return ("street", W.BLUE, False, 0)
        if off(d) < 88:
            return ("street", W.BLUE if (i + h) % 5 else A, False, 0)
        return ("hill", (A, W.BLUE, B, W.BLUE)[(i // 2 + h) % 4], d @ UP < 0.1 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: rise(d) - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    race(w)
    town(w)
    core(w)
    air.fill(w, "candle", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="flower")
    land.first(w, "saint", "runner", "gilding", "candle", "poles", "bell", "crowd", "church", "steeple", "flag", "window", "roof", "house", "street", "hill", "core")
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
    "whole": look(on(0.66)[0] * 1.62 + UP * 220, UP * 520, 104, UP),
    "candle": look(on(0.90)[0] + on(0.90)[1] * 160, on(0.80)[0] + on(0.80)[1] * 150, 104, on(0.85)[1]),
    "runners": look(on(0.715)[0] + on(0.715)[1] * 118, on(0.655)[0] + on(0.655)[1] * 80, 104, on(0.7)[1]),
    "behind": look(on(0.43)[0] + on(0.43)[1] * 210, on(0.53)[0] + on(0.53)[1] * 130, 104, on(0.48)[1]),
    "top": look(UP * 1010 + on(0.8)[0] * 0.35, on(0.72)[0], 104, X),
    "far": look(on(0.12)[0] * 2.1 + UP * 300, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Candles", "membrane": "Straightenthestar", "cytoplasm": ("Vespers", "streams"), "sky": "Bonfires"}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Microraptor", "Time", 4), ("Nyctosaurus", "Charge", 4), ("Earwig", "Mass", 4), ("Sagittarius", "Space", 4), ("Draco", "Charge", 4))]
HIVES = []
