"""A man on a beach sending the post to an island in a rocket, and it has just blown up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisintheair"
SEED = 4169
NAME = "It Will Be Quicker Than the Boat"
DESCRIPTION = "He had shown the postmaster his drawings. It was going to be the end of boats. There were four thousand eight hundred letters in it, with special stamps, and it went up from the beach very fast, about as high as a church, and then it went off bang. It rained letters for some time. Most of them had only gone a bit brown at the edges, and people ran about on the sand picking them up. He has got another rocket. Go up through the letters while they are still coming down. The island is still waiting."
ORIGIN = {
    "maker": "a beach, with an island opposite",
    "today": "four thousand eight hundred letters, and a match",
    "needs": "another rocket. He has got one",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.92, 0.04, -0.39])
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
BANG = 858.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def tube(w, c, v, r, n, L, cols, part="rocket", m=8):
    e1 = turned(v, F if abs(v @ F) < 0.9 else S)
    e2 = np.cross(v, e1)
    for i in range(n):
        for j in range(m):
            g = math.tau * (j + 0.5 * 0) / m
            o = e1 * math.cos(g) + e2 * math.sin(g)
            w.part = part
            w.plate(c + v * (i + 0.5) * L + o * r, o, v, (math.tau * r / m * 0.93, 7, L * 0.95), cols[(i + (j if len(cols) > 3 else 0)) % len(cols)])
    return c + v * n * L, e1, e2


def nose(w, t, v, e1, e2, r, col):
    for h in range(3):
        q = r * (0.86, 0.55, 0.2)[h]
        for j in range(6 if h < 2 else 1):
            g = math.tau * j / 6
            o = e1 * math.cos(g) + e2 * math.sin(g)
            w.part = "nose"
            w.plate(t + v * (13 + 24 * h) + (o * q if h < 2 else 0 * o), W.unit(o + v * 0.5) if h < 2 else e1, W.unit(v - o * 0.5) if h < 2 else v, (q * 1.05 if h < 2 else 13, 7 if h < 2 else 13, 27), col)


def fins(w, c, v, e1, e2, r, col):
    for j in range(4):
        g = math.tau * j / 4 + 0.4
        o = e1 * math.cos(g) + e2 * math.sin(g)
        w.part = "nose"
        w.plate(c + v * 22 + o * (r + 21), np.cross(v, o), W.unit(v - o * 0.5), (34, 7, 56), col)


def bang(w):
    """well, that was quick"""
    c = UP * BANG
    n = 62
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        a = k * 2.39996
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        L = 1.0 + 0.45 * math.sin(5 * k)
        for i in range(3):
            w.part = "bang"
            w.plate(c + d * (62 + 38 * i * L), W.unit(np.cross(d, a * 0 + turned(d, UP if abs(z) < 0.9 else F))), d, (24 - 6 * i, 12 - 3 * i, 33 * L), (A, C, C)[i] if k % 4 else W.BLUE)
    for k in range(18):
        z = 1 - 2 * (k + 0.5) / 18
        a = k * 2.39996
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        w.part = "bang"
        w.plate(c + d * 34, d, turned(d, UP if abs(z) < 0.9 else F), (22, 9, 22), W.BLUE)
    v = W.unit(UP * 0.55 + F * 0.8)                               # that is the front of it, still going
    t, e1, e2 = tube(w, c + v * 176, v, 27, 1, 40, (W.BLUE, C, W.BLUE, C))
    nose(w, t, v, e1, e2, 27, C)
    v = W.unit(-UP * 0.2 - S * 0.9 + F * 0.2)
    t, e1, e2 = tube(w, c + v * 168, v, 27, 1, 44, (W.BLUE, C, W.BLUE, C))
    fins(w, t, v, e1, e2, 27, A)


def letters(w):
    """with special stamps"""
    PUT.clear()
    for k in range(560):
        q = (k * 0.7549) % 1.0
        z = R + 12 + (BANG - R + 130) * q
        spread = 0.62 - 0.33 * q
        r = spread * math.sqrt((k * 0.5698) % 1.0)
        a = k * 2.39996
        d = spot(a, r)
        p = d * z
        if np.linalg.norm(p - UP * BANG) < 225 or any(np.linalg.norm(p - o) < 72 for o in PUT):
            continue
        if z < R + 260 and any(d @ g > math.cos(0.13) for g in KEEP):
            continue
        PUT.append(p)
        n = W.unit(d + 0.9 * np.array([math.sin(3.1 * k), math.sin(5.3 * k + 1), math.sin(7.7 * k + 2)])) if z > R + 30 else d
        t = turned(n, F * math.cos(k) + S * math.sin(k))
        s = np.cross(n, t)
        w.part = "stamp"
        w.plate(p + n * 4 + t * 12 + s * 7, n, t, (8, 3, 8), A if k % 3 else C)
        w.part = "letter"
        w.plate(p, n, t, (25, 4, 38), W.BLUE if k % 6 else C)
        if k % 6 == 0:                                            # only a bit brown at the edges
            w.plate(p - t * 23, n, t, (25, 4, 6), B)


KEEP = []


def ground_crew(w):
    d = spot(2.5, 0.27)                                           # there is another one, don't worry
    f = turned(d, F)
    v = W.unit(d + f * 0.55)
    c = d * (R + 40)
    t, e1, e2 = tube(w, c, v, 31, 4, 46, (W.BLUE, C))
    nose(w, t, v, e1, e2, 31, C)
    fins(w, c, v, e1, e2, 31, A)
    s = np.cross(d, f)
    for i in range(7):
        for m in (-1, 1):
            w.part = "ramp"
            w.plate(c - d * 34 + v * (i - 1) * 40 + s * m * 27 - f * -20, s, v, (11, 9, 38), B)
    for i in range(3):
        w.plate(d * (R + 26 + 48 * i) + f * (104 + 0 * i), f, d, (13, 58, 46), W.BLUE if i % 2 else B)
    for k in range(17):                                           # everybody is looking up
        a, r = 0.35 + 0.39 * k, 0.33 + 0.15 * (k % 3)
        q = spot(a, r)
        if q @ d > math.cos(0.34):
            continue
        KEEP.append(q)
        w.part = "people"
        person(w, q * (R + 3), q, turned(q, UP), (A, B, W.BLUE, C)[k % 4], (C, W.BLUE, B)[k % 3], ((2.6, 2.6), (0.6, 2.7), (1.4, 0.6))[k % 3], 0.78)
    q = spot(1.05, 0.16)                                          # and that is him
    KEEP.append(q)
    KEEP.append(d)
    person(w, q * (R + 3), q, turned(q, -F), B, A, (2.4, 2.4), 0.98)
    for i in range(3):
        w.part = "sack"
        q = spot(1.75 + 0.42 * i, 0.19)
        w.plate(q * (R + 23), q, turned(q, F), (34, 44, 30), W.BLUE if i % 2 else C)
        w.plate(q * (R + 51), q, turned(q, F), (17, 10, 17), B)


def isle(w):
    """still waiting"""
    c = spot(0.0, 1.55)
    SEEN.append(c)
    f = turned(c, UP)
    s = np.cross(c, f)
    for h in range(4):
        r = 172 - 36 * h
        n = round(math.tau * r / 46)
        for j in range(n):
            g = math.tau * (j + 0.5 * h) / n
            o = f * math.cos(g) + s * math.sin(g)
            q = W.unit(c * R + o * r)
            w.part = "isle"
            w.plate(q * (R + 12) + c * 27 * h, W.unit(o + c * 0.75), W.unit(np.cross(c, o)), (39, 13, 43), B if h % 2 else C)
    t = c * (R + 112)
    for i in range(3):
        for j in range(3):
            w.part = "isle"
            w.plate(t + f * (i - 1) * 42 + s * (j - 1) * 42, c, f, (40, 9, 40), B)
    for i in range(3):
        b = t + s * (i - 1) * 43 - f * 21
        w.part = "cottage"
        for m in (-1, 1):
            w.plate(b + c * 22 + f * m * 13, f, s, (32, 7, 34), W.BLUE)
            w.plate(b + c * 46 + f * m * 10, W.unit(c + f * m * 0.9), s, (28, 6, 40), C)
    for i in range(4):
        w.part = "people"
        person(w, t + c * 5 + s * (i - 1.5) * 32 + f * 34, c, f, (A, W.BLUE, C, A)[i], (C, B, A, W.BLUE)[i], ((0.6, 2.7), (0.6, 0.6))[i % 2], 0.62)


def sea(w):
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.60 or d @ spot(0.0, 1.55) > math.cos(0.52) or any(d @ q > math.cos(0.235) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        for i in range(4):
            w.part = "wave"
            w.plate(d * (R + 13 + 5 * math.sin(2 * i + n)) + s * (i - 1.5) * 33 + f * 8 * math.sin(1.5 * i), W.unit(d + f * 0.6), s, (33, 8, 31), W.BLUE if i % 2 else A)
        if n % 6 == 0:                                            # the boat. It has got there
            for i in range(5):
                w.part = "boat"
                w.plate(d * (R + 40 + 2 * (i - 2) ** 2) + s * (i - 2) * 30, d, s, (38 - 6 * abs(i - 2), 22, 29), B if i % 2 else C)
            w.plate(d * (R + 74), s, d, (24, 28, 42), W.BLUE)
            w.plate(d * (R + 110), s, d, (13, 13, 28), C)

    def paint(d, i, h):
        if d @ UP > 0.70:
            return ("sand", C if (i + h) % 4 == 0 else W.BLUE, False, 0)
        return ("sea", (A, B, A, W.BLUE)[h % 4], d @ UP < 0.4 and (i + 2 * h) % 3 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


def crew(w):
    KEEP.clear()
    SEEN.clear()
    ground_crew(w)


PUT, SEEN = [], []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    crew(w)
    bang(w)
    letters(w)
    isle(w)
    sea(w)
    core(w)
    air.fill(w, "letter", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "stamp", "letter", "nose", "rocket", "bang", "people", "sack", "ramp", "cottage", "isle", "boat", "wave", "sand", "sea", "core")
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
    "whole": look(F * 820 + S * 480 + UP * 940, UP * 690, 104, UP),
    "up": look(UP * (R + 66) - F * 150 + S * 95, UP * 800, 104, F),
    "letters": look(UP * (R + 230) - F * 260 - S * 80, UP * (R + 235) + F * 60, 104, UP),
    "bang": look(UP * 900 + F * 310 - S * 120, UP * 850, 104, UP),
    "other": look(spot(2.0, 0.62) * 600, spot(2.5, 0.27) * 540, 104, spot(2.2, 0.4)),
    "far": look(F * 940 + S * 560 + UP * 60, F * 330 + UP * 330, 104, UP),
}
PARTS = {"nucleus": "Post", "membrane": "Starbursts", "cytoplasm": ("Mailroom", "even"), "sky": "Highwatermark"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Enhydra", "Time", 4), ("Megaptera", "Mass", 2), ("Hammerhead", "Space", 2), ("Tursiops", "Charge", 2), ("Euprymna", "Time", 4))]
HIVES = []
