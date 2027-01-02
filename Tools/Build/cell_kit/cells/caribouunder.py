"""An oil pipe on legs that zigzags over the frozen ground, with caribou walking under it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "caribouunder"
SEED = 4078
NAME = "It Is Only a Pipe, Gerald"
DESCRIPTION = "It goes in zigzags so that it can stretch. The caribou think it is a very long warm caribou."
ORIGIN = {
    "maker": "oil at one end and a harbour at the other",
    "today": "eight hundred miles of pipe, in zigzags, so that it can stretch",
    "needs": "somebody called Gerald, who is a caribou",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.31], [0.88, 0.05, 0.47])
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


UP = Y                                                            # the pipe goes right round, along S1
S1, S2 = X, Z
R = 474.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


ZIG = 14


def line(t):
    """Straight, and then a corner, and then straight."""
    x = (t / math.tau * ZIG) % 2.0
    return 0.17 * (1 - 2 * abs(x - 1.0))


LIFT = 146.0


def rise(d):
    t, y = away(d)
    q = max(0.0, abs(y) - 0.78)
    return R + 300 * q ** 1.25 * (0.72 + 0.28 * math.sin(5 * t + 2)) + 5 * math.sin(9 * t + 4 * y)


def pipe(w):
    n = ZIG * 11
    for i in range(n):
        t0, t1 = math.tau * i / n, math.tau * (i + 1) / n
        a, b = at(t0, line(t0)) * (R + LIFT), at(t1, line(t1)) * (R + LIFT)
        c = (a + b) / 2
        d = W.unit(c)
        v = W.unit(b - a)
        s = np.cross(d, v)
        u = np.cross(v, s)
        u = u if u @ d > 0 else -u
        L = np.linalg.norm(b - a)
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = s * math.cos(g) + u * math.sin(g)
            w.part = "pipe"
            w.plate(c + o * 25, o, v, (18.5, 6, L * 0.95), C if i % 11 == 5 else (W.BLUE if j % 2 else A))
        if i % 4 == 2:
            for m in (-1, 1):
                w.part = "leg"
                e = W.unit(c + s * m * 50)
                g = rise(e) - 8
                top = R + LIFT + 26
                w.plate(e * (g + top) / 2, v, e, (13, 13, top - g), B)
                w.plate(e * (top + 17), v, e, (22, 7, 28), W.BLUE)       # to keep the ground cold
                w.plate(e * (top + 17), s, e, (22, 7, 28), W.BLUE)
            w.part = "leg"
            w.plate(d * (R + LIFT - 33), d, s, (15, 11, 88), B)


def caribou(w, d, f, K, hue, down):
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (rise(d) + 3)
    w.part = "caribou"
    for x in (-1, 1):
        for m in (-1, 1):
            w.plate(c + (f * (x * 21 + 6 * m * x) + s * m * 9 + d * 20) * K, s, W.unit(d + f * 0.26 * m * x), (7 * K, 7 * K, 41 * K), hue)
    w.plate(c + d * 53 * K, d, f, (21 * K, 26 * K, 60 * K), hue)
    n = c + (f * 31 + d * 62) * K
    v = W.unit(f + d * (-0.75 if down else 0.55))
    w.plate(n + v * 15 * K, s, v, (15 * K, 17 * K, 33 * K), W.BLUE)
    h = n + v * 34 * K
    g = W.unit(f - d * (0.9 if down else 0.25))
    w.plate(h + g * 9 * K, np.cross(s, g), g, (11 * K, 11 * K, 27 * K), hue)
    if not down:
        w.part = "antler"
        for m in (-1, 1):                                         # both of them have these
            p = h + s * m * 5 * K + d * 6 * K
            v1 = W.unit(d + s * m * 0.7 - f * 0.55)
            v2 = W.unit(d + s * m * 0.1 + f * 0.35)
            w.plate(p + v1 * 16 * K, f, v1, (5 * K, 5 * K, 32 * K), C)
            w.plate(p + v1 * 32 * K + v2 * 16 * K, s, v2, (6 * K, 5 * K, 32 * K), C)
            w.plate(p + v1 * 9 * K + W.unit(f + d * 0.5) * 11 * K, s, W.unit(f + d * 0.5), (5 * K, 5 * K, 22 * K), C)


def herd(w):
    for r in range(5):                                            # they have always come this way
        t0 = 0.22 + math.tau * r / 5
        for k in range(17):
            y = -0.72 + 1.44 * (k + 0.5) / 17
            t = t0 + 0.10 * math.sin(2.6 * y + r) + 0.045 * (-1) ** k + 0.02 * math.sin(3 * k)
            d = at(t, y)
            if abs(y - line(t)) < 0.055 and k % 2:
                pass
            caribou(w, d, at(t + 0.03 * math.cos(2.6 * y), y + 0.1) - d, (0.98, 1.08, 0.64)[(k + r) % 3], (B, B, W.BLUE)[(k * 2 + r) % 3], (k * 5 + r) % 4 == 0)
    t = 0.0                                                       # Gerald
    d = at(t, line(t) + 0.135)
    caribou(w, d, at(t, line(t)) - d, 1.35, C, False)


def patrol(w):
    for k in range(3):                                            # somebody drives along it every day to see if it is still there
        t = 0.80 + math.tau * k / 3
        d = at(t, -0.33)
        f = turned(d, at(t + 0.1, -0.33) - d)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        w.part = "truck"
        w.plate(c + d * 37, d, f, (58, 32, 116), C)
        w.plate(c + d * 66 - f * 6, d, f, (52, 28, 56), A)
        for x in (-1, 1):
            for m in (-1, 1):
                w.plate(c + d * 15 + f * x * 37 + s * m * 31, s, f, (30, 11, 30), B)
        d = at(t + 0.17, -0.30)
        w.part = "person"
        person(w, d * (rise(d) + 3), d, turned(d, at(t + 0.17, 0) - d), A, C, (1.9, 0.5), 0.95)


def tundra(w):
    n = 190
    P = []
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        b = 2.399963 * k
        P.append(S2 * z + (UP * math.cos(b) + S1 * math.sin(b)) * math.sqrt(1 - z * z))
    P = np.array(P)
    wet = [k % 5 == 0 and 0.30 < abs(away(P[k])[1]) < 0.72 for k in range(n)]

    def paint(d, i, h):
        t, y = away(d)
        k = int(np.argmax(P @ d))
        if wet[k]:
            return ("pond", A, False, 0)
        if abs(y) > 0.86:
            return ("hill", W.BLUE if rise(d) > R + 92 else B, False, 0)
        return ("moss", C if k % 4 == 0 else W.BLUE, (i * 3 + h) % 3 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    patrol(w)
    herd(w)
    pipe(w)
    tundra(w)
    core(w)
    air.fill(w, "snowman", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="tent")
    land.first(w, "person", "antler", "caribou", "truck", "leg", "pipe", "pond", "moss", "hill", "core")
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
    "whole": look(UP * 960 + S2 * 720, UP * 260, 104, UP),
    "under": look(at(0.22, 0.42, 560), at(0.22, -0.1, 560), 104, at(0.22, 0.2)),
    "gerald": look(at(-0.13, line(0.0) + 0.25, 590), at(0.0, line(0.0) + 0.06, 580), 104, at(0.0, 0.2)),
    "along": look(at(1.2, line(1.2), 735), at(1.75, line(1.75), 560), 104, at(1.4)),
    "herd": look(at(0.22 + math.tau / 5 + 0.20, -0.50, 620), at(0.22 + math.tau / 5, 0.1, 540), 104, at(1.48, -0.2)),
    "far": look(-UP * 560 - S2 * 960, UP * 0, 104, S1),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Blowintothisend", "cytoplasm": ("Moosecall", "even"), "sky": "Pumpjacks"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Panorpa", "Charge", 4), ("SwordBill", "Space", 4), ("Spirobranchus", "Mass", 4), ("Ichneumon", "Time", 4), ("Shieldbug", "Charge", 4))]
HIVES = []
