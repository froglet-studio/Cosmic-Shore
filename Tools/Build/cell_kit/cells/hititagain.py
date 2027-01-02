"""One enormous barrel being pulled into shape with a rope, with its own fire lit inside it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "hititagain"
SEED = 4038
NAME = "Hit It Until It Stops Leaking"
DESCRIPTION = "Thirty staves stand in a ring like a flower, with iron round the bottom and a fire in the middle to make them bend. The rope draws the tops in, a little at a time, and everybody hits it with a hammer. There is no glue in it. There is not one nail."
ORIGIN = {
    "maker": "an oak, and a man whose father did this",
    "today": "a barrel, with nothing in it yet",
    "needs": "somebody to hold the other end",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.66, 0.16, 0.73])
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
R = 462.0
N = 30
TOP, LOW = 690.0, -640.0


def ring(a):
    return S1 * math.cos(a) + S2 * math.sin(a), -S1 * math.sin(a) + S2 * math.cos(a)


def wide(y, a):
    """Shut at the bottom and still open at the top. It has begun to come in, on the side where the rope is."""
    t = (y - LOW) / (TOP - LOW)
    shut = 622 + 170 * math.sin(math.pi * min(1.0, t * 0.62)) + 60 * t
    return shut - 60 * t * t * (0.5 + 0.5 * math.cos(a - 0.6))


def staves(w):
    m = 15
    for k in range(N):
        a = math.tau * k / N
        o, f = ring(a)
        end = TOP + 26 * math.sin(4.1 * k)
        for h in range(m):
            y0, y1 = LOW + (end - LOW) * h / m, LOW + (end - LOW) * (h + 1) / m
            p, q = o * wide(y0, a) + UP * y0, o * wide(y1, a) + UP * y1
            v = W.unit(q - p)
            w.part = "stave"
            w.plate((p + q) / 2, W.unit(np.cross(f, v)), v, (132 if h > 1 else 122, 20, np.linalg.norm(q - p) * 0.97), (B, W.BLUE, A, W.BLUE)[k % 4])


def hoops(w):
    for y, out in ((-560, 24), (-330, 24)):
        n = 40
        for i in range(n):
            a = math.tau * i / n
            o, f = ring(a)
            r = wide(y, a) + out
            w.part = "hoop"
            w.plate(o * r + UP * y, o, f, (52, 14, math.tau * r / n * 0.96), A if i % 8 else C)
    n = 44                                                        # and the rope, twice round
    for turn in range(2):
        for i in range(n):
            a = 0.6 + math.tau * i / n
            o, f = ring(a)
            y = 500 + 30 * turn + 30 * i / n
            r = wide(y, a) + 24
            w.part = "rope"
            w.plate(o * r + UP * y, o, W.unit(f + UP * 0.12 * (-1) ** i), (21, 21, math.tau * r / n * 0.95), C if i % 2 else W.BLUE)
    o, f = ring(0.6)
    p = o * (wide(560, 0.6) + 24) + UP * 560
    q = o * 850 - UP * 560 + f * 120
    for i in range(16):
        g, e = p + (q - p) * i / 16, p + (q - p) * (i + 1) / 16
        v = W.unit(e - g)
        w.part = "rope"
        w.plate((g + e) / 2, turned(v, o), v, (18, 18, np.linalg.norm(e - g) * 0.96), C if i % 2 else W.BLUE)
    c = o * 850 - UP * 590 + f * 120                              # round and round this
    for j in range(8):
        b = math.tau * j / 8
        x = o * math.cos(b) + UP * math.sin(b)
        w.part = "windlass"
        w.plate(c + x * 34, x, f, (24, 10, 116), A)
        w.plate(c + f * 74 + x * 62, f, x, (13, 12, 60), W.BLUE)


def fire(w):
    """Shavings. They burn like anything."""
    n = 210
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        b = 2.399963 * k
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        up = W.unit(d + UP * (0.9 - 0.4 * z))
        H = 54 + 24 * (k % 3) + (70 * max(0.0, z) if k % 2 else 0)
        w.part = "flame"
        w.plate(d * (R - 4) + up * H / 2, turned(up, d + S1 * math.sin(k)), up, (26, 9, H), C if k % 4 else A)
    for k in range(60):
        a = 2.399963 * k
        t = k / 60
        w.part = "spark"
        w.plate(UP * (560 + 480 * t) + (S1 * math.cos(a) + S2 * math.sin(a)) * (60 + 190 * math.sqrt(t) * abs(math.sin(1.7 * k))), UP, W.unit(S1 + UP * math.sin(k)), (13, 13, 13), C if k % 3 else W.BLUE)


def floor_(w):
    for ro, m in ((600, 26), (702, 32), (804, 36), (890, 38)):
        for i in range(m):
            a = math.tau * (i + 0.5 * (m % 4 == 0)) / m
            o, f = ring(a)
            w.part = "floor"
            w.plate(o * ro - UP * 672, UP, f, (98 if ro < 850 else 66, 13, math.tau * ro / m * 0.95), W.BLUE if (i + m // 2) % 3 else A)
            if i % 2 == 0 and ro > 700:
                w.sow(o * ro - UP * 664, UP, W.BED)


def coopers(w):
    for k in range(6):
        a = 0.02 + math.tau * k / 6
        o, f = ring(a)
        c = o * 868 - UP * 664
        w.part = "cooper"
        person(w, c, UP, -o, A, (C, B)[k % 2], (2.7 if k % 2 else 1.8, 1.4), 2.35)
        h = c + UP * (300 if k % 2 else 170) - o * 74                # hammers
        w.part = "hammer"
        w.plate(h, f, W.unit(-o + UP * 0.3), (18, 15, 90), W.BLUE)
        w.plate(h - o * 48 + UP * 14, o, UP, (38, 38, 66), C)
    for k in range(6):                                            # these ones are done
        a = 0.02 + math.tau * (k + 0.5) / 6
        o, f = ring(a)
        if k == 0:
            continue
        for j in range(10):
            b = math.tau * j / 10
            x = o * math.cos(b) + f * math.sin(b)
            for h in range(3):
                r = (58, 68, 58)[h]
                w.part = "barrel"
                w.plate(o * 866 - UP * (636 - 58 * h) + x * r, W.unit(x + UP * (0.25, 0, -0.25)[h] * -1), UP, (math.tau * r / 10 * 0.93, 10, 55), A if h == 1 else W.BLUE)
        w.plate(o * 866 - UP * 494, UP, o, (78, 9, 78), C)


def embers(w):
    def paint(d, i, h):
        return ("ember", B if (i + h) % 3 else C, (i * 2 + h) % 6 == 0, 0)
    ground(w, lambda d: R - 4, 32, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    coopers(w)
    hoops(w)
    fire(w)
    staves(w)
    floor_(w)
    embers(w)
    core(w)
    land.first(w, "hammer", "cooper", "spark", "rope", "windlass", "hoop", "flame", "barrel", "stave", "floor", "ember", "core")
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
    "whole": look(UP * 1080 + S1 * 250, UP * 300 - S2 * 60, 104, S2),
    "in": look(ring(2.4)[0] * 600 + UP * 300, ring(3.6)[0] * 620 - UP * 120, 106, UP),
    "side": look(S1 * 760 + UP * 620 + S2 * 560, UP * -20, 104, UP),
    "cooper": look(ring(0.45)[0] * 1010 - UP * 480, ring(0.02)[0] * 860 - UP * 520, 104, UP),
    "rope": look(ring(0.95)[0] * 1010 + UP * 120, ring(0.55)[0] * 800 + UP * 250, 104, UP),
    "far": look(-S1 * 960 + UP * 80 - S2 * 600, UP * 0, 104, UP),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Grapes", "cytoplasm": ("Uncorked", "streams"), "sky": "Ladderup"}
FLORA = [
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoleCricket", "Mass", 4), ("Shieldbug", "Charge", 4), ("Mantid", "Space", 4), ("Panorpa", "Time", 4), ("Equus", "Time", 2))]
HIVES = []
