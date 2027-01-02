"""A silk mill, with thousands of bobbins turning on frames as high as a house and the threads running over everybody's heads.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fourthousandthreads"
SEED = 4034
NAME = "If You Can See It, It Has Broken"
DESCRIPTION = "There are four thousand threads in here, and you cannot see one of them. If you can see one, it has broken."
ORIGIN = {
    "maker": "a great many caterpillars, and a waterwheel",
    "today": "a room full of something that cannot be seen",
    "needs": "very small quick hands",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.72, 0.28, -0.64])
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


UP = Y
S1, S2 = X, Z
R = 468.0
N = 30


def spot(a, lat, r=1.0):
    return ((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)) * r


LATS = (-0.40, -0.13, 0.13, 0.40)
BROKEN = 5


def frames(w):
    """Twelve hours a day, and it is the same noise all the time."""
    for r, lat in enumerate(LATS):
        n = N if abs(lat) < 0.2 else N - 2
        for i in range(n):
            if i % 10 == 9:
                continue                                          # a way through
            a = math.tau * i / n
            d = spot(a, lat)
            f = turned(d, spot(a + 0.05, lat) - d)
            s = np.cross(d, f)
            c = d * (R + 2)
            hue = (B, C, B, C)[r]
            for h in range(4):
                w.part = "shelf"
                w.plate(c + d * (22 + 54 * h), d, f, (52, 6, math.tau * R * math.cos(lat) / n * 0.95), W.BLUE)
                for m in (-1, 1):
                    for x in (-1, 0, 1):
                        w.part = "bobbin"
                        q = c + d * (46 + 54 * h) + s * m * 16 + f * x * 28
                        w.plate(q, f, d, (17, 17, 25), hue if (i // 5 + h) % 3 else A)
                        if (i + h + x) % 3 == 0:
                            w.plate(q + d * 18, d, f, (21, 5, 21), W.BLUE)
            for m in (-1, 1):
                w.part = "post"
                w.plate(c + d * 116 - f * 47 + s * m * 27, s, d, (7, 7, 226), W.BLUE)
            w.part = "top"
            w.plate(c + d * 236, d, f, (48, 9, math.tau * (R + 236) * math.cos(lat) / n * 0.95), hue if i % 2 else W.BLUE)


def reel(w, z):
    """And round it goes, and that is a yard, and that is a yard."""
    u = UP * z
    n = 24
    for h in range(5):
        hh = 604 + 48 * h
        rad = 112
        for j in range(n):
            b = math.tau * j / n
            o = S1 * math.cos(b) + S2 * math.sin(b)
            w.part = "silk"
            w.plate(u * hh + o * rad, o, np.cross(u, o), (45, 9, math.tau * rad / n * 0.95), ((A, C, B, C, A), (C, B, A, B, C))[z > 0][h])
    for hh in (572, 830):
        for j in range(8):
            b = math.tau * j / 8
            o = S1 * math.cos(b) + S2 * math.sin(b)
            w.part = "spoke"
            w.plate(u * hh + o * 66, u, o, (13, 9, 118), C)
        for j in range(16):
            b = math.tau * (j + 0.5) / 16
            o = S1 * math.cos(b) + S2 * math.sin(b)
            w.plate(u * hh + o * 134, u, np.cross(u, o), (17, 11, 50), W.BLUE)
    w.part = "spoke"
    for j in range(8):
        w.plate(u * (478 + 48 * j), S1, u, (20, 20, 46), W.BLUE)


def threads(w):
    """You can see these, because you are very small."""
    for z in (-1, 1):
        for r, lat in enumerate((0.40, 0.13)):
            n = 36
            for i in range(n):
                a = math.tau * (i + 0.5 * r) / n
                hue = (A, B, W.BLUE)[(i // 3 + r) % 3]
                p = spot(a, z * lat, R + 262)
                b = a + 0.9
                o = S1 * math.cos(b) + S2 * math.sin(b)
                q = UP * z * (640 + 130 * r + 5 * (i % 6)) + o * 126
                k = 6
                cut = z > 0 and r == 0 and i == BROKEN
                for j in range(k):
                    if cut and j > 1:
                        break
                    g, e = p + (q - p) * j / k, p + (q - p) * (j + 1) / k
                    lift = lambda x: W.unit(p + q) * 44 * 4 * x * (1 - x)
                    g, e = g + lift(j / k), e + lift((j + 1) / k)
                    v = W.unit(e - g)
                    w.part = "broken" if cut else "thread"
                    w.plate((g + e) / 2, turned(v, UP), v, (8, 8, np.linalg.norm(e - g) * 0.97) if cut else (4.5, 4.5, np.linalg.norm(e - g) * 0.97), C if cut else hue)
                    last = e
                if cut:                                           # THERE
                    d = W.unit(last)
                    f = turned(d, q - p)
                    for j in range(7):
                        w.plate(last - d * (15 + 27 * j) + f * (11 * math.sin(1.1 * j) + 5 * j), np.cross(d, f), W.unit(-d + f * 0.5 * math.cos(1.1 * j)), (8, 8, 27), C)


def children(w):
    for k in range(30):
        lat = (0.265, 0.0, -0.265)[k % 3]
        a = 0.21 * k + 0.05
        d = spot(a, lat)
        f = turned(d, spot(a + 0.1, lat) - d) * (-1) ** k
        s = np.cross(d, f)
        c = d * (R + 1)
        w.part = "person"
        if k % 5 == 2:                                            # sweeping up, underneath, while it is going
            w.plate(c + d * 14, d, f, (18, 15, 34), (A, B, C)[k % 3])
            w.plate(c + d * 17 + f * 25, d, f, (15, 15, 15), W.BLUE)
            for m in (-1, 1):
                w.plate(c + d * 7 - f * 25 + s * m * 7, d, f, (8, 8, 22), W.BLUE)
            continue
        person(w, c, d, f, (A, B, C)[k % 3], W.BLUE, (2.6, 1.0) if k % 4 else (0.8, 0.8), 0.76)
    a = math.tau * BROKEN / 36 + 0.10
    for k in range(3):                                            # running
        d = spot(a + 0.12 * k, 0.60)
        w.part = "person"
        person(w, d * (R + 1), W.unit(d - spot(a, 0.60) * 0 + turned(d, spot(a, 0.6) - d - d * 0.01) * 0.2), turned(d, spot(a - 0.1, 0.6) - d), (C, A, B)[k], W.BLUE, (2.6, 2.0), 0.95)


def power(w):
    """All of it comes off one wheel, and the wheel is outside, in the rain."""
    n = 44
    for i in range(n):
        a = math.tau * i / n
        d = spot(a, 0)
        f = turned(d, np.cross(UP, d))
        w.part = "shaft"
        w.plate(d * (R + 326), d, f, (15, 15, math.tau * (R + 326) / n * 0.95), C if i % 2 else W.BLUE)
        if i % 4 == 0:
            for j in range(9):
                b = math.tau * j / 9
                o = d * math.cos(b) + UP * math.sin(b)
                w.part = "pulley"
                w.plate(d * (R + 326) + o * 29, o, np.cross(f, o), (17, 6, 20), B if j % 2 else A)
            for z in (-1, 1):
                w.part = "belt"
                bar(w, d * (R + 326) + UP * z * 32, spot(a, z * 0.13, R + 246), 2, 5, A)


def boards(w):
    def paint(d, i, h):
        lat = abs(math.asin(max(-1.0, min(1.0, d @ UP))))
        if lat > 1.05:
            return ("floor", (B, W.BLUE)[h % 2], (i + h) % 3 == 0, 0)
        return ("floor", W.BLUE if (i + h) % 3 else B, 0.5 < lat and (i * 2 + h) % 3 == 0, 0)
    ground(w, lambda d: R - 4, 36, paint)


def mill(w):
    for z in (-1, 1):
        reel(w, z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    children(w)
    threads(w)
    mill(w)
    power(w)
    frames(w)
    boards(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="moth")
    land.first(w, "broken", "person", "silk", "pulley", "belt", "shaft", "thread", "spoke", "bobbin", "post", "top", "shelf", "floor", "core")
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
    "whole": look(spot(0.7, 0.72, 1180), UP * 60, 104, UP),
    "tent": look(spot(1.9, 0.72, 620), spot(2.9, 0.95, 700), 106, UP),
    "aisle": look(spot(0.95, 0.27, 590), spot(1.6, 0.27, 560), 104, spot(1.2, 0.27)),
    "broken": look(spot(math.tau * BROKEN / 36 + 0.62, 0.72, 690), spot(math.tau * BROKEN / 36 + 0.05, 0.56, 610), 104, spot(1.1, 0.7)),
    "middle": look(spot(3.6, 0.0, 700), spot(4.2, 0.0, 730), 106, spot(3.9, 0)),
    "far": look(-spot(0.7, 0.55, 1180), UP * 0, 104, UP),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Comesundone", "cytoplasm": ("Webbing", "even"), "sky": "Backbymorning"}
FLORA = [
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Time", 2), ("Greyhound", "Mass", 4), ("Dryocopus", "Charge", 4), ("Cockroach", "Time", 3), ("WeaverBird", "Space", 4))]
HIVES = []
