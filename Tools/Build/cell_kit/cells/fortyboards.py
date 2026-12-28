"""One girl playing chess with forty people at the same time, walking round and round the inside of the ring.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fortyboards"
SEED = 4004
NAME = "She Is Winning All of Them"
DESCRIPTION = "Forty people sit in a ring at forty boards, thinking as hard as they can. One girl walks round the inside. She stops, looks, moves something, and goes on to the next. She has got school tomorrow."
ORIGIN = {
    "maker": "a girl of nine, and a library book",
    "today": "a wet Sunday, and a hall with forty tables in it",
    "needs": "somebody to tell the man at board eleven that it is over",
}
G0 = 456.0
H = W.frame([0.20, 0.92, 0.32], [0.86, 0.30, -0.42])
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


UP = W.unit(Y + X * 0.16)
E1 = W.unit(np.cross(UP, Z))
E2 = np.cross(E1, UP)
R = 772.0                                                         # the ring of tables


def spot(a):
    o = E1 * math.cos(a) + E2 * math.sin(a)
    return o, np.cross(UP, o)


HERE = 7                                                          # the board that she has got to
GONE = (15, 16, 29)


def tables(w):
    n = 40
    for k in range(n):
        a = math.tau * k / n
        o, v = spot(a)
        t = o * R
        w.part = "table"
        w.plate(t - UP * 9, UP, v, (74, 7, math.tau * R / n * 0.97), B if k % 2 else W.BLUE)
        for x in range(4):
            for y in range(4):
                w.part = "square"
                w.plate(t + o * (x - 1.5) * 16 + v * (y - 1.5) * 16, UP, v, (15.2, 5, 15.2), C if (x + y) % 2 else W.BLUE)
        lost = k in GONE
        for j in range(3 + (k * 7) % 4):
            x, y = (j * 5 + k) % 4, (j * 3 + 2 * k + j // 2) % 4
            q = t + o * (x - 1.5) * 16 + v * (y - 1.5) * 16
            hue = B if j % 2 else A
            w.part = "piece"
            if lost and j == 0:
                w.plate(q + UP * 9, UP, v, (10, 11, 34), hue)     # that is how you say that you have lost
                continue
            w.plate(q + UP * 15, o, UP, (11, 11, 24 + 8 * (j % 3)), hue)
            w.plate(q + UP * (32 + 8 * (j % 3)), UP, o, (15, 8, 15), hue)
        w.part = "cloth"
        w.plate(t + o * 43 - UP * 42, o, v, (48, 6, math.tau * R / n * 0.95), B if k % 2 else W.BLUE)


def players(w):
    for k in range(40):
        a = math.tau * k / 40
        o, v = spot(a)
        c = o * (R + 78) - UP * 66
        w.part = "chair"
        w.plate(c + UP * 31 + o * 3, UP, v, (35, 6, 38), A)
        w.plate(c + UP * 63 + o * 23, o, v, (58, 6, 38), A)
        if k in GONE:
            continue
        hue = (A, C, B, C)[(k * 7) % 4]
        lean = (0.05, 0.42, 0.22, 0.55, 0.10)[(k * 3) % 5]
        u = W.unit(UP - o * lean)
        f = W.unit(-o - u * (-o @ u))
        P = lambda x, y, z: c + UP * 38 + v * x + f * y + u * z
        w.part = "player"
        w.plate(P(0, 0, 23), f, u, (33, 19, 40), hue)
        w.plate(P(0, 2, 55), f, u, (20, 20, 21), W.BLUE)
        w.plate(P(0, -3, 69), u, f, (25, 9, 27), (B, A, C, A)[(k * 7) % 4])
        for z in (-1, 1):                                         # with both hands to the head, mostly
            if (k * 3) % 5 in (1, 3):
                w.plate(P(z * 16, 15, 46), v, W.unit(u - v * z * 0.3), (8, 8, 40), hue)
            else:
                w.plate(P(z * 19, 17, 26), v, W.unit(f - u * 0.35), (8, 8, 40), hue)
        w.part = "legs"
        w.plate(c + UP * 18 - o * 17, o, UP, (26, 10, 33), W.BLUE)


def girl(w):
    """She has to stand on a box for the ones in the middle."""
    a = math.tau * HERE / 40
    o, v = spot(a)
    c = o * (R - 84) - UP * 66
    w.part = "girl"
    person(w, c + UP * 22, UP, W.unit(o - UP * (o @ UP)), C, C, (1.7, 0.4), 1.18)
    for z in (-1, 1):
        w.plate(c + UP * 122 + v * z * 20 - o * 4, v, W.unit(UP - v * z * 0.6), (9, 9, 30), C)
    w.plate(c + UP * 9, UP, v, (46, 20, 46), B)
    for k in range(1, 34):                                        # everywhere that she has been
        o, v = spot(a - math.tau * k / 80)
        w.part = "steps"
        w.plate(o * (R - 84 + 10 * (-1) ** k) - UP * 66, UP, v, (15, 5, 32), C)


def floor(w):
    for ring in range(6):
        r = 640 + 52 * ring
        n = 6 * round(math.tau * r / 72 / 6)
        for i in range(n):
            o, v = spot(math.tau * (i + 0.5 * (ring % 2)) / n)
            w.part = "floor"
            w.plate(o * r - UP * 76, UP, v, (50, 9, math.tau * r / n * 0.96), (B if ring in (1, 5) else W.BLUE) if ring != 3 else A)
            if ring in (0, 5) and i % 4 == 0:
                w.sow(o * r - UP * 70, UP, W.CLIMB)


def stands(w):
    """Everybody is very quiet, except for one with a bag of crisps."""
    for t in range(3):
        r = 962 + 50 * t
        h = -50 + 44 * t
        n = 66
        for i in range(n):
            o, v = spot(math.tau * (i + 0.5) / n)
            w.part = "bench"
            w.plate(o * r + UP * h, UP, v, (46, 9, math.tau * r / n * 0.95), (C, B, C)[t] if i % 11 else W.BLUE)
            if i % 11 and (i * 5 + t * 3) % 4 == 0:
                w.part = "watching"
                person(w, o * r + UP * (h + 6), UP, -o, (A, C, B)[(i + t) % 3], W.BLUE, (0.5, 0.5 + 1.6 * (i % 7 == 0)), 0.74)


def lamps(w):
    for k in range(10):
        o, v = spot(math.tau * (k + 0.5) / 10)
        c = o * R + UP * 215
        w.part = "lamp"
        for i in range(8):
            b = math.tau * i / 8
            e = o * math.cos(b) + v * math.sin(b)
            w.plate(c + e * 33, W.unit(e + UP * 0.8), np.cross(UP, e), (36, 6, 27), A)
        w.plate(c - UP * 8, UP, o, (27, 17, 27), C)
        w.plate(c + UP * 74, o, UP, (6, 6, 105), W.BLUE)


def hall(w):
    """The rest of the hall is the usual: a stage, a piano with a cover on, and a clock that is wrong."""
    def rise(d):
        return 466 + 8 * math.sin(4 * (d @ UP))

    def paint(d, i, h):
        k = int((d @ UP + 1) * 5.99)
        return ("carpet", (B, W.BLUE, C, W.BLUE)[k % 4] if (i + h) % 6 else A, (i + 2 * h) % 4 == 0, 0)
    ground(w, rise, 32, paint, UP)


def cup(w):
    """That is what it is for. It has got a dent in it from last year."""
    c = UP * 478
    prof = ((0, 62), (16, 50), (34, 20), (62, 14), (92, 18), (116, 52), (148, 78), (188, 92), (226, 98))
    for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
        m = 12
        t = W.unit(np.array([r1 - r0, h1 - h0, 0.0]))
        for i in range(m):
            b = math.tau * i / m
            e = E1 * math.cos(b) + E2 * math.sin(b)
            along = W.unit(e * (r1 - r0) + UP * (h1 - h0))
            w.part = "cup"
            w.plate(c + e * (r0 + r1) / 2 + UP * (h0 + h1) / 2, W.unit(np.cross(np.cross(UP, e), along)), along, (math.tau * min(r0, r1) / m * 0.95 + 2, 7, math.hypot(r1 - r0, h1 - h0) * 0.95), A if (h0 != 148) else C)
    for z in (-1, 1):
        for i in range(8):
            b = -1.3 + 2.6 * (i + 0.5) / 8
            w.part = "handle"
            w.plate(c + UP * (172 + 48 * math.sin(b)) + E1 * z * (92 + 44 * math.cos(b)), E2, UP * math.cos(b) - E1 * z * math.sin(b), (13, 13, 17), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    girl(w)
    tables(w)
    players(w)
    lamps(w)
    cup(w)
    stands(w)
    floor(w)
    hall(w)
    core(w)
    air.fill(w, "clock", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="cup")
    land.first(w, "girl", "steps", "piece", "square", "player", "legs", "chair", "handle", "cup", "lamp", "cloth", "table", "watching", "bench", "floor", "carpet", "core")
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
    "whole": look(UP * 760 + E1 * 820 + E2 * 260, UP * 0, 108, UP),
    "girl": look(spot(math.tau * 5 / 40)[0] * 640 + UP * 90, spot(math.tau * 7.2 / 40)[0] * 760 - UP * 10, 104, UP),
    "over": look(spot(math.tau * 9.6 / 40)[0] * 880 + UP * 120, spot(math.tau * 7 / 40)[0] * 720 - UP * 30, 102, UP),
    "cup": look(UP * 640 + E1 * 470 - E2 * 190, UP * 590, 104, UP),
    "stands": look(spot(3.3)[0] * 660 + UP * 170, spot(3.9)[0] * 960 - UP * 10, 104, UP),
    "far": look(-UP * 560 - E1 * 900 + E2 * 300, UP * 0, 106, UP),
}
PARTS = {"nucleus": "Vault", "membrane": "Masonry", "cytoplasm": ("Twouponeacross", "clumps"), "sky": "Mindyourheads"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corythosaurus", "Mass", 2), ("Toucan", "Time", 4), ("Centrocercus", "Space", 4), ("Agapornis", "Charge", 4), ("Carnotaurus", "Charge", 2))]
HIVES = []
