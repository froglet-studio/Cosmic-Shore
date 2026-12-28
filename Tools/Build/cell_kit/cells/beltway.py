"""A mountain being taken away on one long conveyor belt that goes over hills and roads and somebody's garden for sixty miles.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "beltway"
SEED = 4055
NAME = "It Is Mostly Going to Be Bread"
DESCRIPTION = "The belt goes from the desert to the sea and the dust blows off it in one long white line."
ORIGIN = {
    "maker": "a mountain made of something that wheat likes",
    "today": "one belt, a hundred kilometres long",
    "needs": "a ship",
}
G0 = 456.0
H = W.frame([0.20, 0.92, 0.34], [0.90, 0.06, -0.44])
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


UP = Y                                                            # it goes from the mountain to the sea, along S1
S1, S2 = X, Z
R = 468.0
T0, T1 = -2.30, 2.18


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def rise(d):
    t, y = away(d)
    if t > 1.92 or t < -2.95:
        return R
    return R + 26 + 24 * math.sin(4.6 * t + 1.2 * math.sin(3 * y)) + 12 * math.sin(7 * y + t)


def wind(t):
    """Not straight. It goes round one farm, and one tree."""
    return 0.17 * math.sin(2.3 * t + 0.4) + 0.05 * math.sin(6.1 * t)


def spot(t, h=0.0, s=0.0):
    d = at(t, wind(t))
    v = W.unit(at(t + 0.01, wind(t + 0.01)) - at(t - 0.01, wind(t - 0.01)))
    c = np.cross(d, v)
    q = R + 112 + 26 * math.sin(4.6 * t) + 90 * max(0.0, (t - 1.7) / 0.48) ** 2
    return d * (q + h) + c * s, d, v, c


def belt(w):
    n = 108
    for i in range(n):
        t = T0 + (T1 - T0) * (i + 0.5) / n
        a, b = spot(T0 + (T1 - T0) * i / n)[0], spot(T0 + (T1 - T0) * (i + 1) / n)[0]
        v = W.unit(b - a)
        L = np.linalg.norm(b - a)
        p, d, _, c = spot(t)
        w.part = "belt"
        w.plate(p, d, v, (28, 6, L * 0.96), A)
        for m in (-1, 1):
            w.plate(p + c * m * 26 + d * 9, W.unit(d - c * m * 0.8), v, (27, 6, L * 0.96), A if i % 6 else W.BLUE)
            w.part = "side"
            w.plate(p + c * m * 45 - d * 14, c, v, (15, 7, L * 0.97), B)
        w.part = "ore"                                            # it is mostly going to be bread
        for j in range(2):
            w.plate(p + v * L * (j - 0.5) * 0.5 + d * (17 + 5 * math.sin(2.3 * i + 3 * j)) + c * 5 * math.sin(4.1 * i + j), W.unit(d + c * 0.4 * math.sin(3 * i + j)), W.unit(v + c * 0.4 * math.cos(2 * i + j)), (31, 19, L * 0.44), C)
        w.part = "back"                                           # and the same belt, coming home with nothing on
        w.plate(p - d * 31, d, v, (56, 5, L * 0.96), W.BLUE)
        if i % 4 == 0:
            g = rise(at(t, wind(t)))
            H = p @ d - 40 - g
            for m in (-1, 1):
                w.part = "leg"
                w.plate(d * (g + H / 2) + c * m * 38, v, W.unit(d - c * m * 0.12), (10, 10, max(20, H)), B)
        if i > 3:                                                 # the dust. You can see it from the moon, nearly
            for j in range(3):
                x = 74 + 60 * j + 20 * math.sin(2.7 * i + j)
                w.part = "dust"
                w.plate(p + c * x + d * (18 + 17 * j + 9 * math.sin(1.9 * i + j)), W.unit(d + c * 0.3), W.unit(v + c * (0.8 + 0.3 * j)), (15 + 5 * j, 5, 44 + 9 * j), W.BLUE if (i + j) % 3 else A)


def mountain(w):
    """There used to be more of it."""
    m = at(-2.62, 0.0)
    f = turned(m, S1)
    s = np.cross(m, f)
    for h in range(7):
        r = 250 - 30 * h
        n = max(8, round(math.tau * r / 50))
        for i in range(n):
            b = math.tau * (i + 0.5 * (h % 2)) / n
            o = f * math.cos(b) + s * math.sin(b)
            bite = math.cos(b) > 0.45 + 0.02 * h                  # the side that they have had
            if bite and h > 1:
                continue
            w.part = "mountain"
            w.plate(m * (R - 28 + 44 * h) + o * r, W.unit(o + m * 0.25), m, (math.tau * r / n * 0.95, 13, 43), C if h % 2 else B)
            w.plate(m * (R - 5 + 44 * h) + o * (r - 17), m, o, (math.tau * (r - 17) / n * 0.92, 8, 25), W.BLUE if h % 2 else C)
    for h in range(2, 7):                                         # and the steps that they have left in it
        for i in range(5):
            w.part = "mountain"
            w.plate(m * (R - 28 + 44 * h) + f * (92 - 22 * h) + s * (i - 2) * (62 - 6 * h), f, m, (56 - 6 * h, 12, 42), C if (i + h) % 2 else A)
    c = m * (R + 60) + f * 196                                    # the machine that does it
    w.part = "digger"
    for z in (-1, 1):
        w.plate(c + s * z * 34 + m * 10, s, f, (24, 20, 92), A)
    w.plate(c + m * 40, m, f, (66, 32, 70), B)
    w.plate(c + m * 76 - f * 40, W.unit(m + f * 0.3), f, (18, 18, 120), A)
    for j in range(12):
        b = math.tau * j / 12
        o = -f * math.cos(b) + m * math.sin(b)
        w.plate(c + m * 78 - f * 116 + o * 40, W.unit(np.cross(o, s)), o, (30, 9, 24), C if j % 2 else A)


def sea(w):
    d = at(T1 + 0.17, 0.10)                                       # the ship that is waiting
    f = turned(d, S2)
    s = np.cross(d, f)
    c = d * (R + 2)
    w.part = "ship"
    for i in range(7):
        x = (i - 3) * 62
        wd = 58 if i < 6 else 38
        for m in (-1, 1):
            for h in range(2):
                w.plate(c + f * x + s * m * (wd - 5 + 7 * h) + d * (16 + 36 * h), W.unit(s * m - d * 0.2), f, (34, 9, 59), (A, B)[h])
        w.plate(c + f * x + d * 54, d, f, (72 if i < 6 else 40, 8, 58), W.BLUE)
        if 0 < i < 6:
            for j in range(3):
                w.part = "ore"
                w.plate(c + f * x + d * (66 + 13 * j), d, f, (60 - 18 * j, 12, 50 - 15 * j), C)
            w.part = "ship"
    for h in range(3):
        w.plate(c - f * 196 + d * (74 + 30 * h), d, s, (40, 27, 96 - 14 * h), W.BLUE if h % 2 else A)
    w.plate(c - f * 204 + d * 180, f, d, (26, 26, 44), C)
    e = spot(T1)[0]                                               # it falls the last bit
    g = c + f * 0 + d * 100
    for j in range(9):
        t = (j + 0.5) / 9
        w.part = "fall"
        w.plate(e + (g - e) * t + d * 60 * t * (1 - t), W.unit(np.cross(g - e, f)), W.unit(g - e), (26, 15, 26), C)


def house(w, d, face, hue):
    f = turned(d, face)
    s = np.cross(d, f)
    c = d * rise(d)
    w.part = "house"
    for m in (-1, 1):
        for h in range(2):
            w.plate(c + f * m * 36 + d * (18 + 34 * h), f, s, (33, 7, 88), hue if h == 0 else W.BLUE)
            w.plate(c + s * m * 47 + d * (18 + 34 * h), s, f, (33, 7, 64), hue)
        w.part = "roof"
        w.plate(c + f * m * 21 + d * 88, W.unit(d + f * m * 0.8), s, (52, 7, 108), C if hue != C else B)
        w.part = "house"
    return c, f, s


def farms(w):
    """The belt goes over their garden. Nobody asked them."""
    for t, y, hue in ((-0.52, wind(-0.52) + 0.30, A), (0.62, wind(0.62) - 0.30, B), (1.35, wind(1.35) + 0.32, C)):
        d = at(t, y)
        side = 1 if y > wind(t) else -1
        c, f, s = house(w, d, -S2 * side, hue)
        w.part = "washing"                                        # and that was clean this morning
        for m in (-1, 1):
            q = c + s * (118 + 62 * m)
            w.plate(q + d * 38, s, d, (8, 8, 82), B)
        for j in range(5):
            w.plate(c + s * (70 + 24 * j) + d * 56, f, d, (19, 5, 34 + 8 * (j % 2)), (C, W.BLUE, A)[j % 3])
        w.part = "person"
        person(w, c + s * 118 + f * 34, d, s, (B, C)[hue == B], A, (2.8, 1.0), 1.0)
        person(w, c + f * 82 - s * 20, d, turned(d, at(t, wind(t)) - d), (C, A)[hue == C], B, (2.7, 2.7), 1.0)
    for t in (-1.15, 0.12):                                       # a road goes under it. The camels do as well
        for i in range(25):
            y = -1.12 + 2.24 * (i + 0.5) / 25
            d = at(t + 0.05 * math.sin(3 * y), y)
            w.part = "road"
            w.plate(d * (rise(d) + 5), d, turned(d, S2), (62, 7, 41), W.BLUE if i % 2 else B)
            if i % 5 == 2:
                f = turned(d, S2 * (1 if i % 2 else -1))
                s = np.cross(d, f)
                w.part = "lorry"
                w.plate(d * (rise(d) + 32) - f * 12, d, f, (30, 34, 50), (A, C)[i % 2])
                w.plate(d * (rise(d) + 27) + f * 30, d, f, (28, 26, 24), B)


def desert(w):
    def paint(d, i, h):
        t, y = away(d)
        if t > 1.92 or t < -2.95:
            return ("sea", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("sand", (B, W.BLUE, W.BLUE)[(i + 2 * h) % 3], (i * 5 + h) % 7 == 0, 0)
    ground(w, rise, 38, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    farms(w)
    belt(w)
    sea(w)
    mountain(w)
    desert(w)
    core(w)
    air.fill(w, "bucket", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "person", "washing", "ore", "belt", "side", "digger", "lorry", "ship", "fall", "house", "roof", "leg", "back", "mountain", "road", "dust", "sand", "sea", "core")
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
    "whole": look(UP * 980 - S2 * 760 + S1 * 60, UP * 330, 104, UP),
    "along": look(spot(-1.75, 118, -30)[0], spot(-0.95, 10)[0], 104, at(-1.35)),
    "garden": look(at(-0.86, wind(-0.52) + 0.46, 650), at(-0.45, wind(-0.5) + 0.16, 545), 104, at(-0.6, 0.2)),
    "under": look(spot(0.42, -62, 0)[0], spot(1.0, -30, 0)[0], 104, at(0.6)),
    "ship": look(at(1.72, -0.42, 800), at(T1 + 0.12, 0.08, 520), 104, at(2.0)),
    "mountain": look(at(-2.02, 0.44, 830), at(-2.62, 0.0, 590), 104, at(-2.2)),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Whereistherestofme", "cytoplasm": ("Grain", "streams"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "DesertRose", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Armadillo", "Mass", 4), ("Ceratotherium", "Space", 2), ("Upupa", "Time", 4), ("Geococcyx", "Charge", 4), ("Sidewinder", "Time", 3))]
HIVES = []
