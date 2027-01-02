"""A paper round on a street with no end to it, with one bicycle, one big bag and a dog behind every gate.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "neverthemat"
SEED = 4040
NAME = "He Has Never Once Hit the Mat"
DESCRIPTION = "There are forty houses and all forty papers are in the air. One is on a roof, and one is in a pond, and one has gone in at the bedroom window. The dogs like him very much. They only want to say so."
ORIGIN = {
    "maker": "forty people who want the football and one who wants the crossword",
    "today": "a street, at seven in the morning",
    "needs": "a good arm, and no aim at all",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.20], [0.70, 0.22, 0.68])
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


UP = Y                                                            # the street goes all the way round
S1, S2 = X, Z
R = 468.0
N = 20


def spot(a, lat, r=1.0):
    return ((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)) * r


def fwd(a, lat=0.0):
    d = spot(a, lat)
    return turned(d, np.cross(UP, d))


DOOR = 0.40


def house(w, a, z, k):
    d = spot(a, z * DOOR)
    f = fwd(a, z * DOOR)
    s = turned(d, -UP * z)                                        # the front
    c = d * R - s * 8
    Q = lambda x, y, h: c + f * x + s * y + d * h
    hue = (A, B, C, B, A)[(k * 2 + (z > 0)) % 5]
    K = 1 + 0.16 * (k % 3)
    w.part = "house"
    for m in (-1, 1):
        for h in range(2):
            w.plate(Q(m * 58, -40, (34 + 62 * h) * K), f * m, s, (58 * K, 8, 84), hue)
            w.part = "pane"
            w.plate(Q(m * 31, 3, (36 + 62 * h) * K), s, f, (34, 5, 30), W.BLUE if (k + h + m) % 3 else C)
            w.part = "house"
            w.plate(Q(m * 31, 0, (10 + 62 * h) * K), s, f, (17 * K, 8, 54), hue)
            w.plate(Q(m * 31, 0, (60 + 62 * h) * K), s, f, (12 * K, 8, 54), hue)
    w.plate(Q(0, -82, 64 * K), s, d, (110, 8, 118 * K), hue)
    w.part = "door"
    w.plate(Q(0, 1, 30 * K), s, d, (24, 7, 52 * K), C if hue != C else A)
    w.part = "roof"
    for m in (-1, 1):
        for x in (-1, 1):
            w.plate(Q(x * 32, -40 + m * 27, 152 * K), W.unit(d + s * m * 0.85), f, (72, 8, 62), B if hue != B else W.BLUE)
    w.plate(Q(44, -40, 192 * K), f, d, (20, 26, 46), hue)
    w.part = "gate"
    for x in (-52, -26, 26, 52):
        q = W.unit(Q(x, 78, 0))
        w.plate(q * (R + 17), s, d, (23, 6, 30), W.BLUE)
    q = W.unit(Q(0, 78, 0))
    w.plate(q * (R + 17), W.unit(s + f * 0.5), d, (22, 5, 28), A)


def dog(w, c, u, f, hue, K):
    s = np.cross(u, f)
    lean = W.unit(f + u * 0.55)                                   # up at the gate
    w.part = "dog"
    w.plate(c + u * 25 * K, W.unit(np.cross(lean, s)) * -1, lean, (17 * K, 15 * K, 40 * K), hue)
    w.plate(c + u * 45 * K + f * 23 * K, u, f, (17 * K, 17 * K, 22 * K), hue)
    for m in (-1, 1):
        w.plate(c + u * 58 * K + f * 17 * K + s * m * 9 * K, s, u, (9 * K, 4 * K, 14 * K), W.BLUE)
        w.plate(c + u * 7 * K - f * 12 * K + s * m * 6 * K, f, u, (7 * K, 7 * K, 15 * K), hue)
    w.plate(c + u * 26 * K - f * 27 * K, s, W.unit(u - f * 0.5), (6 * K, 6 * K, 24 * K), hue)


def street(w):
    for k in range(N):
        for z in (-1, 1):
            a = math.tau * (k + (0.25 if z > 0 else 0.0)) / N
            house(w, a, z, k)
            d = spot(a + 0.055, z * 0.245)
            dog(w, d * R, d, turned(d, -UP * z), (C, A, W.BLUE, B)[(k + (z > 0)) % 4], 0.95)


HIM = 0.35


def him(w):
    """Both hands off. Look."""
    d = spot(HIM, 0.0)
    f = fwd(HIM)
    s = np.cross(d, f)
    c = d * (R + 3)
    K = 1.5
    for x in (-1, 1):
        for j in range(10):
            b = math.tau * j / 10
            o = f * math.cos(b) + d * math.sin(b)
            w.part = "bike"
            w.plate(c + d * 27 * K + f * x * 40 * K + o * 24 * K, o, np.cross(s, o), (6 * K, 6 * K, 14.5 * K), W.BLUE)
    for p, q in (((-40, 27), (-14, 62)), ((-14, 62), (30, 62)), ((-40, 27), (-2, 25)), ((-2, 25), (30, 62)), ((40, 27), (30, 74)), ((-2, 25), (-14, 62))):
        bar(w, c + f * p[0] * K + d * p[1] * K, c + f * q[0] * K + d * q[1] * K, 1, 7 * K, C)
    w.part = "boy"
    person(w, c + d * 44 * K, W.unit(d + f * 0.15), f, A, C, (2.7, 1.9), 1.35)
    w.part = "bag"
    w.plate(c + d * 82 * K - s * 27 * K, s, f, (38 * K, 16 * K, 44 * K), C)


def paper(w, a0, z, a1, high, k):
    """And that one was so nearly right."""
    p = spot(a0, z * 0.03, R + 95)
    d1 = spot(a1, z * (DOOR - 0.10 + 0.17 * ((k * 5) % 4) / 3))
    q = d1 * (R + (60, 130, 20, 170)[k % 4])
    n = 7
    pts = [W.unit(p + (q - p) * t) * ((np.linalg.norm(p) * (1 - t) + np.linalg.norm(q) * t) + high * 4 * t * (1 - t)) for t in (np.arange(n + 1) / n)]
    for j in range(n):
        v = W.unit(pts[j + 1] - pts[j])
        o = turned(v, W.unit(pts[j]))
        if j < n - 1:
            w.part = "swish"
            w.plate((pts[j] + pts[j + 1]) / 2, o, v, (5, 5, np.linalg.norm(pts[j + 1] - pts[j]) * 0.55), W.BLUE if k % 3 else A)
        else:
            w.part = "paper"
            t = W.unit(v + np.cross(o, v) * math.sin(k))
            w.plate(pts[-1], W.unit(o + v * 0.5 * math.cos(2 * k)), t, (30, 9, 44), (C, A)[k % 2])


def papers(w):
    for k in range(40):
        a = HIM - 0.05 - 0.145 * k
        paper(w, a, (-1) ** k, a + 0.05, 130 + 60 * (k % 3), k)


def back(w):
    """And behind them there is everybody's washing."""
    for z in (-1, 1):
        for k in range(15):
            b = 2.399963 * k
            t = 0.16 + 0.20 * math.sqrt(k)
            d = W.unit(UP * z * math.cos(t) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(t))
            f = turned(d, S1 + S2 * math.sin(k))
            s = np.cross(d, f)
            c = d * R
            for m in (-1, 1):
                w.part = "pole"
                w.plate(c + f * m * 72 + d * 46, s, d, (9, 9, 104), W.BLUE)
            w.plate(c + d * 92, s, f, (5, 5, 140), W.BLUE)
            for j in range(5):
                w.part = "washing"
                w.plate(c + f * (-54 + 27 * j) + d * (72 - 4 * (j % 2)), W.unit(s + d * 0.16 * (-1) ** j), d, (21, 5, 34 + 9 * (j % 2)), (A, C, B)[(j + k) % 3])
            if k % 3 == 0:
                w.part = "neighbour"
                q = W.unit(c + s * 46)
                person(w, q * (R + 1), q, turned(q, -s), (C, B)[z > 0], A, (2.2, 2.2), 0.85)


def road(w):
    def paint(d, i, h):
        y = abs(math.asin(max(-1.0, min(1.0, d @ UP))))
        if y < 0.13:
            return ("road", W.BLUE, False, 0)
        if y < 0.21:
            return ("path", A if (i + h) % 2 else W.BLUE, False, 0)
        return ("grass", (B, A, W.BLUE)[(i + h) % 3], y > 0.62 and (i * 2 + h) % 3 == 0, 0)
    ground(w, lambda d: R - 6, 40, paint)
    for i in range(24):
        a = math.tau * i / 24
        d = spot(a, 0)
        w.part = "line"
        w.plate(d * (R + 2), d, fwd(a), (9, 5, 58), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    him(w)
    papers(w)
    street(w)
    back(w)
    road(w)
    core(w)
    air.fill(w, "bicycle", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="page")
    land.first(w, "paper", "bag", "boy", "bike", "dog", "neighbour", "swish", "washing", "pole", "gate", "pane", "door", "house", "roof", "line", "road", "path", "grass", "core")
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
    "whole": look(spot(1.1, 0.42, 1170), UP * 30, 104, UP),
    "him": look(spot(HIM + 0.42, 0.06, 640), spot(HIM - 0.05, 0.0, 590), 104, spot(HIM + 0.2, 0)),
    "street": look(spot(HIM - 1.0, 0.0, 575), spot(HIM - 0.3, 0.02, 590), 104, spot(HIM - 0.6, 0)),
    "dogs": look(spot(3.0, -0.10, 545), spot(3.36, 0.36, 520), 104, spot(3.1, 0)),
    "washing": look(spot(2.2, 0.98, 640), UP * 540, 104, UP),
    "far": look(-spot(1.1, 0.30, 1180), UP * 0, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Kites", "cytoplasm": ("Walkies", "even"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Charge", 4), ("Goose", "Mass", 3), ("Starling", "Time", 5), ("Harvestman", "Space", 4), ("Podiceps", "Mass", 4))]
HIVES = []
