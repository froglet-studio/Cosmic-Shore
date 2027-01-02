"""A gold dredge floating in the pond that it digs for itself, crossing the dry land and taking the pond along.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itsownlake"
SEED = 4039
NAME = "It Brings Its Own Lake"
DESCRIPTION = "It is a ship four floors high and it is nowhere near the sea. It digs away the land in front, keeps the gold and drops the stones behind, so the pond comes too. It has gone all the way round. There is one house left in front, and she has said no."
ORIGIN = {
    "maker": "gold, but only a very little of it, and a long way down",
    "today": "a ship going somewhere, slowly",
    "needs": "a woman who was here first",
}
G0 = 456.0
H = W.frame([0.36, 0.86, 0.36], [0.60, 0.10, 0.79])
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


UP = Y                                                            # it is going along S1
S1, S2 = X, Z
R = 470.0
CUT = 0.36


def spot(t, y=0.0, r=1.0):
    return (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) * r + S2 * math.sin(y) * r


def where(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def pond(d):
    t, y = where(d)
    return ((t + 0.02) / 0.80) ** 2 + (y / 0.56) ** 2 < 1


def P(x, y, z):
    return UP * (R + z) + S1 * x + S2 * y


def dredge(w):
    for m in (-1, 1):
        for x in range(7):
            w.part = "hull"
            w.plate(P(-210 + 70 * x, m * 104, -8), S2 * m, S1, (66, 13, 67), B)
            w.plate(P(-210 + 70 * x, m * 52, 28), UP, S1, (98, 9, 67), W.BLUE)
    w.plate(P(-248, 0, -8), S1, S2, (66, 13, 200), B)
    for h, (x0, x1, y, H) in enumerate(((-190, 130, 82, 84), (-170, 90, 68, 78), (-130, 30, 52, 70))):
        z = (34, 126, 212)[h]
        n = round((x1 - x0) / 54)
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            for m in (-1, 1):
                w.part = "house"
                w.plate(P(x, m * y, z + H * 0.24), S2 * m, S1, (H * 0.44, 9, 51), A)
                w.plate(P(x, m * y, z + H * 0.84), S2 * m, S1, (H * 0.24, 9, 51), A)
                w.part = "window"
                if i % 2:
                    w.plate(P(x, m * (y - 3), z + H * 0.59), S2 * m, S1, (H * 0.24, 6, 48), C)
            w.part = "deck"
            w.plate(P(x, 0, z + H + 4), UP, S1, (2 * y + 34, 8, 51), W.BLUE)
        for x, s in ((x0, -1), (x1, 1)):
            for q in (-1, 1):
                w.part = "house"
                w.plate(P(x, q * y * 0.5, z + H / 2), S1 * s, UP, (y * 0.92, 9, H * 0.9), A)
    for m in (-1, 1):                                             # that is what holds up the front
        w.part = "gantry"
        bar(w, P(196, m * 84, 34), P(166, m * 30, 330), 5, 17, W.BLUE)
        bar(w, P(90, m * 60, 216), P(166, m * 30, 330), 2, 13, W.BLUE)
        w.part = "cable"
        bar(w, P(166, m * 26, 334), P(376, m * 36, 40), 5, 7, C)
    for x in (-110, -56):
        for h in range(4):
            for j in range(6):
                b = math.tau * j / 6
                o = S1 * math.cos(b) + S2 * math.sin(b)
                w.part = "funnel"
                w.plate(P(x, 0, 306 + 38 * h) + o * 17, o, UP, (18, 7, 36), C if h == 2 else B)


def ladder(w):
    """Buckets, seventy-two of them, and it does not matter to them what it is."""
    p, q = P(70, 0, 176), P(452, 0, -128)
    v = W.unit(q - p)
    u = turned(v, UP)
    L = np.linalg.norm(q - p)
    for m in (-1, 1):
        w.part = "beam"
        bar(w, p + S2 * m * 38, q + S2 * m * 38, 8, 15, W.BLUE)
    path = []
    n = 34
    half = L - 20
    for i in range(n):
        s = i / n * (2 * half + 2 * math.pi * 30)
        if s < half:
            path.append((p + v * s + u * 30, v, u))
        elif s < half + math.pi * 30:
            b = (s - half) / 30
            path.append((p + v * half + u * 30 * math.cos(b) + v * 30 * math.sin(b), W.unit(v * math.cos(b) - u * math.sin(b)), W.unit(u * math.cos(b) + v * math.sin(b))))
        elif s < 2 * half + math.pi * 30:
            path.append((q - v * (s - half - math.pi * 30) - v * 20 - u * 30, -v, -u))
    for i, (c, f, o) in enumerate(path):
        w.part = "bucket"
        w.plate(c + o * 13, o, f, (52, 24, 23), C if i % 2 else A)


def stacker(w):
    p, q = P(-190, 0, 196), P(-560, 0, 262)
    v = W.unit(q - p)
    for m in (-1, 1):
        w.part = "beam"
        bar(w, p + S2 * m * 26 - UP * 12, q + S2 * m * 26 - UP * 12, 8, 13, W.BLUE)
        w.part = "cable"
        bar(w, P(-150, m * 30, 300), p + (q - p) * 0.8 + S2 * m * 26, 5, 7, C)
    for i in range(12):
        w.part = "belt"
        w.plate(p + (q - p) * (i + 0.5) / 12, turned(v, UP), v, (40, 8, 29), B)
        if i % 2:
            w.part = "stone"
            w.plate(p + (q - p) * (i + 0.5) / 12 + UP * 15, W.unit(UP + S2 * 0.3 * (-1) ** (i // 2)), S1, (22, 18, 20), A)
    for i in range(16):
        t = i / 15
        w.part = "stone"
        c = q - S1 * (12 + 74 * t) + S2 * 26 * math.sin(2.4 * i) * t - UP * (300 * t * t)
        w.plate(c, W.unit(UP + S1 * math.sin(i)), W.unit(S2 + S1 * math.cos(i)), (24, 18, 22), A if i % 3 else B)


def tailings(w):
    """And this is what it thinks of the country."""
    for i in range(43):
        t = -0.86 - 0.111 * i
        if t < -5.50:
            break
        n = 9
        for j in range(n):
            y = CUT * (2 * (j + 0.5) / n - 1)
            tt = t + 0.24 * (y / CUT) ** 2                         # they lie in moons
            d = spot(tt, y)
            f = turned(d, spot(tt + 0.05, y) - d)
            s = np.cross(d, f)
            H = 40 - 16 * (y / CUT) ** 2 + 6 * math.sin(3.1 * i + 2 * j)
            hue = (A, B, W.BLUE, B)[(i // 2) % 4]
            w.part = "heap"
            for m in (-1, 1):
                w.plate(d * (R - 6 + H * 0.55) + f * m * 12, W.unit(f * m + d * 0.62), W.unit(s + f * 0.9 * (y / CUT)), (H * 1.05, 11, 2 * CUT * R / n * 0.93), hue if (i + j) % 6 else C)


def her(w):
    """No."""
    t = 1.18
    d = spot(t)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * R
    Q = lambda x, y, z: c + f * x + s * y + d * z
    w.part = "home"
    for m in (-1, 1):
        for x in (-1, 1):
            w.plate(Q(x * 30, m * 52, 36), s * m, f, (70, 8, 58), C)
        w.plate(Q(m * 62, 28, 36), f, d, (46, 8, 70), C)
        w.plate(Q(m * 62, -28, 36), f, d, (46, 8, 70), A if m > 0 else C)
        w.plate(Q(0, m * 32, 98), W.unit(d + s * m * 0.85), f, (84, 9, 146), B)
    w.plate(Q(-34, 0, 134), f, d, (24, 24, 60), W.BLUE)
    for k in range(9):                                            # the fence
        b = -1.25 + 2.5 * k / 8
        o = f * math.cos(b) + s * math.sin(b)
        w.part = "fence"
        q = W.unit(c + o * 128)
        w.plate(q * (R + 20), turned(q, o), q, (15, 8, 46), W.BLUE)
    w.part = "her"
    q = W.unit(c + f * 112)
    person(w, q * (R + 1), q, turned(q, f), C, A, (0.9, 0.9), 0.95)
    for k, (tt, y) in enumerate(((0.96, 0.40), (0.92, -0.42), (-1.6, 0.52), (-3.0, -0.52), (-4.0, 0.50))):
        d = spot(tt, y)                                           # and some people who only have a pan
        w.part = "her"
        person(w, d * (R + 1), d, turned(d, UP - S2 * y), (B, A)[k % 2], W.BLUE, (1.5, 1.5), 0.86)
        f = turned(d, UP - S2 * y)
        w.plate(d * (R + 56) + f * 42, W.unit(d - f * 0.3), f, (34, 6, 34), C)


def land_(w):
    def rise(d):
        t, y = where(d)
        t, y = where(d)
        return R - 32 if pond(d) or (abs(y) < CUT and not (0.7 < t < 1.8)) else R - 6

    def paint(d, i, h):
        t, y = where(d)
        if pond(d):
            return ("water", A if math.sin(26 * t + 9 * y) > 0.55 else W.BLUE, False, 0)
        if abs(y) < CUT and not (0.7 < t < 1.8):
            return ("gravel", W.BLUE, (i + h) % 5 == 0, 0)
        return ("grass", (B, A, W.BLUE)[(i + 2 * h) % 3], (i * 2 + h) % 4 == 0, 0)
    ground(w, rise, 42, paint)
    for k in range(26):                                           # the edge that it is eating
        b = math.tau * k / 26
        t, y = -0.02 + 0.83 * math.cos(b), 0.59 * math.sin(b)
        d = spot(t, y)
        n1 = turned(d, spot(-0.02, 0) - d)
        w.part = "bank"
        w.plate(d * (R - 14), n1, d, (76, 11, 44), C if math.cos(b) > 0.4 else B)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ladder(w)
    stacker(w)
    her(w)
    dredge(w)
    tailings(w)
    land_(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "bucket", "stone", "her", "fence", "cable", "belt", "beam", "window", "house", "home", "hull", "deck", "gantry", "funnel", "heap", "bank", "water", "gravel", "grass", "core")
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
    "whole": look(S1 * 520 + UP * 960 + S2 * 720, UP * 470, 104, UP),
    "eat": look(spot(1.02, 0.30, 640), P(210, 0, 90), 104, spot(0.6)),
    "house": look(spot(1.52, 0.10, 640), P(60, 0, 190), 104, spot(1.0)),
    "stack": look(spot(-1.55, 0.34, 720), P(-430, 0, 170), 104, spot(-1.0)),
    "trail": look(spot(-3.3, 0.0, 640), spot(-2.3, 0.0, 490), 104, spot(-2.8)),
    "far": look(-S1 * 900 + UP * 420 - S2 * 640, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Dragonhoard", "cytoplasm": ("Croaking", "layers"), "sky": "Sheissittingstill"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triops", "Time", 4), ("Gharial", "Mass", 2), ("Sturgeon", "Space", 4), ("Hydrochoerus", "Charge", 4), ("Beaver", "Mass", 2))]
HIVES = []
