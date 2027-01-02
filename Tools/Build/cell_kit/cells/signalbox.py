"""A signal box with a row of long levers, and wires going out over the fields to the signals.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "signalbox"
SEED = 4012
NAME = "Pull Number Nineteen"
DESCRIPTION = "There are sixty levers and one man, and he knows which. When he pulls one, an arm goes down a mile away, and a train that has been waiting for it sets off."
ORIGIN = {
    "maker": "a man, a stove, and sixty long levers",
    "today": "a hut with a very long reach",
    "needs": "number nineteen",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.84, 0.36, -0.40])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)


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


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


LINES = (0.42, -0.10, -0.62)                                      # three ways round


def rise(d):
    c = d @ UP
    if c > 0.94:
        return 478.0 / c
    return 466.0 + 5 * math.sin(5 * math.atan2(d @ S2, d @ S1)) * (1 - c * c)


def fields(w):
    def paint(d, i, h):
        lat = math.asin(max(-1.0, min(1.0, d @ UP)))
        if min(abs(lat - q) for q in LINES) < 0.075:
            return ("bank", W.BLUE, False, 0)
        k = int((math.atan2(d @ S2, d @ S1) + math.pi) / math.tau * 7 + 2.2 * lat + 20)
        return ("field", (A, W.BLUE, B, W.BLUE, C)[(k + (0 if lat > 0.15 else 2 if lat > -0.4 else 1)) % 5], (i + 2 * h) % 4 == 0, 0)
    ground(w, rise, 36, paint)


def box(w):
    """There is a kettle, and a cat, and a rule about each of them."""
    o = UP * 484
    P = lambda x, y, z: o + S1 * x + S2 * y + UP * z
    for z in (-1, 1):
        for i in range(5):
            w.part = "brick"
            w.plate(P((i - 2) * 47, z * 56, 40), S2, UP, (44, 9, 80), B if i % 2 else W.BLUE)
            w.part = "frame"
            w.plate(P((i - 2) * 47 + 23 if i < 4 else -112, z * 58, 128), S2, UP, (6, 7, 74), W.BLUE)
        w.plate(P(z * 118, 0, 40), S1, UP, (104, 9, 80), B)
        w.part = "roof"
        w.plate(P(0, z * 38, 198), W.unit(UP + S2 * z * 0.62), S1, (88, 9, 292), C)
        w.part = "frame"
        w.plate(P(0, z * 56, 171), S2, S1, (9, 8, 218), W.BLUE)
        w.plate(P(z * 118, 0, 174), S1, S2, (9, 8, 110), W.BLUE)
        w.plate(P(0, z * 58, 88), S2, S1, (9, 9, 240), C)
    w.part = "floor"
    w.plate(P(0, 0, 80), UP, S1, (104, 7, 228), W.BLUE)
    for i in range(20):                                           # there are more behind those
        w.part = "lever"
        x = -100 + 10.5 * i
        down = i in (3, 11, 12)
        v = W.unit(UP + S2 * (0.75 if down else -0.12))
        w.plate(P(x, 6, 84) + v * 31, S1, v, (5, 5, 60), (C, A, B)[i % 3])
        w.plate(P(x, 6, 84) + v * 65, S1, v, (6, 6, 9), W.BLUE)
    w.part = "man"
    person(w, P(16, 42, 84), W.unit(UP + S2 * 0.35), -S2, A, B, (1.5, 1.5), 0.80)
    w.part = "stairs"
    for i in range(7):
        w.plate(P(130 + 12 * i, 30, 82 - 12 * i), UP, S2, (15, 5, 42), W.BLUE)
    w.part = "brick"
    drum(w, "brick", P(-84, -30, 188), P(-84, -30, 272), 11, 11, 6, B)
    for j in range(5):
        w.part = "smoke"
        R = 13 + 7 * j
        w.plate(P(-84 - 13 * j, -30 + 6 * j, 292 + 34 * j), UP, S1, (R * 1.4, R, R * 1.4), W.BLUE)


def signal(w, a, lat, clear, K=1.0):
    d = spot(a, lat)
    f = W.unit(np.cross(UP, d))                                   # along the line
    s = np.cross(d, f)
    c = d * (rise(d) + 6)
    w.part = "mast"
    for j in range(6):
        w.plate(c + d * (20 + 40 * j) * K, f, d, (15 * K, 15 * K, 38 * K), W.BLUE if j % 2 else B)
    top = c + d * 226 * K
    v = W.unit(s * math.cos(0.8 if clear else 0.0) + d * math.sin(0.8 if clear else 0.0))
    w.part = "arm"
    w.plate(top + v * 62 * K, f, v, (32 * K, 9 * K, 116 * K), C)
    w.plate(top + v * 100 * K - f * 6 * K, f, v, (30 * K, 9 * K, 14 * K), W.BLUE)
    w.plate(top - v * 14 * K, f, v, (38 * K, 11 * K, 20 * K), A)
    w.part = "mast"
    w.plate(c + d * 248 * K, d, f, (22 * K, 14 * K, 22 * K), A)
    for j in range(5):
        w.part = "ladder"
        w.plate(c + d * (24 + 40 * j) * K - f * 17 * K, f, s, (7 * K, 5 * K, 26 * K), W.BLUE)
    return c + d * 60 * K


SIGNALS = [(math.tau * (k + 0.5 * n) / 5 + 0.2 + 0.3 * n, LINES[n] + 0.115, (k + n) % 4 == 1) for n in range(3) for k in range(5)]


def wires(w):
    """You pull this end and it happens at that end. Nobody has been out to look for years."""
    for k, (a, lat, clear) in enumerate(SIGNALS):
        end = signal(w, a, lat, clear, 1.08)
        a0 = math.tau * k / 15 + 0.2
        start = UP * 560 + (S1 * math.cos(a) * 122 + S2 * math.sin(a) * 62)
        n = 11
        q0 = start
        d0, d1 = W.unit(start), W.unit(end)
        ang = math.acos(max(-1.0, min(1.0, d0 @ d1)))
        for i in range(1, n + 1):
            t = i / n
            d = (d0 * math.sin((1 - t) * ang) + d1 * math.sin(t * ang)) / math.sin(ang)
            q = W.unit(d) * (560 * (1 - t) + 535 * t)
            w.part = "wire"
            bar(w, q0, q, 1, 5, A)
            if i < n and i % 2 == 0:
                w.part = "post"
                e = W.unit(q)
                w.plate(e * (np.linalg.norm(q) - 41), turned(e, UP), e, (7, 7, 72), W.BLUE)
            q0 = q


def rails(w):
    for n, lat in enumerate(LINES):
        m = round(math.tau * 478 * math.cos(lat) / 46)
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            for z in (-1, 1):
                d = spot(a, lat + z * 0.033)
                w.part = "rail"
                w.plate(d * 482, d, W.unit(np.cross(UP, d)), (8, 9, math.tau * 482 * math.cos(lat) / m * 0.97), A)
            d = spot(a, lat)
            w.part = "tie"
            w.plate(d * 474, d, W.unit(UP - d * (d @ UP)), (14, 6, 58), W.BLUE)


def trains(w):
    """This one has been waiting since ten past."""
    for n, (lat, a0, cars, hue) in enumerate(((LINES[0], 2.9, 4, B), (LINES[1], 0.7, 6, C), (LINES[1], 3.9, 5, A), (LINES[2], 5.3, 4, C))):
        for k in range(cars):
            a = a0 - k * 0.245 / math.cos(lat)
            d = spot(a, lat)
            f = W.unit(np.cross(UP, d)) * -1
            f = -f
            s = np.cross(d, f)
            c = d * 494
            w.part = "train"
            if k == 0:
                drum(w, "train", c + d * 32 - f * 18, c + d * 32 + f * 48, 23, 22, 8, hue)
                w.plate(c + d * 34 + f * 53, f, d, (36, 8, 36), W.BLUE)
                w.plate(c + d * 42 - f * 36, d, f, (52, 56, 32), hue)
                w.plate(c + d * 75 - f * 36, d, f, (60, 7, 40), W.BLUE)
                drum(w, "train", c + d * 54 + f * 36, c + d * 84 + f * 36, 8, 12, 6, W.BLUE)
                for j in range(5):
                    w.part = "smoke"
                    R = 13 + 6 * j
                    w.plate(c + d * (101 + 29 * j) + f * (36 - 9 * j * j * 0.5), d, f, (R * 1.4, R, R * 1.4), W.BLUE)
            else:
                for z in (-1, 1):
                    w.plate(c + s * z * 26 + d * 34, s, f, (48, 6, 102), hue)
                    for j in range(3):
                        w.part = "window"
                        w.plate(c + s * z * 31 + d * 42 + f * (j - 1) * 31, s, f, (19, 4, 21), A if hue != A else C)
                    w.part = "train"
                w.plate(c + d * 62, d, f, (58, 7, 108), W.BLUE)
            w.part = "wheel"
            for z in (-1, 1):
                for x in (-34, 0, 34):
                    w.plate(c + s * z * 24 + f * x + d * 4, s, f, (15, 6, 15), W.BLUE)


def country(w):
    for k in range(30):
        a = 2.399963 * k
        lat = (0.18, 0.72, -0.34, -0.92, -1.2)[k % 5] + 0.05 * math.sin(3 * k)
        d = spot(a, lat)
        if min(abs(a % math.tau - sa % math.tau) * math.cos(lat) + abs(lat - sl) for sa, sl, _ in SIGNALS) < 0.17:
            continue
        c = d * (rise(d) + 7)
        if k % 6 == 0:
            cottage(w, c, d, turned(d, spot(a + 0.5, lat) - d), 1.25, W.BLUE, C)
        else:
            round_tree(w, c, d, 0.9 + 0.12 * (k % 3), B if k % 2 else A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    box(w)
    wires(w)
    trains(w)
    rails(w)
    country(w)
    fields(w)
    core(w)
    air.fill(w, "lamp", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="post")
    land.first(w, "man", "lever", "arm", "mast", "ladder", "window", "train", "wheel", "wire", "post", "stairs", "roof", "frame", "floor", "brick", "smoke", "rail", "tie", "house", "leaf", "trunk", "bank", "field", "core")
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
    "whole": look(S1 * 780 + UP * 640 + S2 * 560, UP * 70, 106, UP),
    "box": look(UP * 690 + S2 * 330 + S1 * 150, UP * 590, 96, UP),
    "levers": look(UP * 632 + S2 * 30 + S1 * 205, UP * 598 + S1 * 0, 104, UP),
    "arm": look(spot(SIGNALS[6][0] + 0.55, SIGNALS[6][1] + 0.2) * 690, spot(SIGNALS[6][0], SIGNALS[6][1]) * 640, 100, spot(SIGNALS[6][0] + 0.2, 0.0)),
    "waiting": look(spot(0.7 + 0.55, -0.02) * 610, spot(0.7 - 0.3, -0.12) * 520, 104, spot(0.7, -0.1)),
    "far": look(-S1 * 860 - UP * 360 + S2 * 520, UP * 40, 108, UP),
}
PARTS = {"nucleus": "Railway", "membrane": "Exactchange", "cytoplasm": ("Samara", "even"), "sky": "Lanternroom"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Muguet", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Olm", "Charge", 4), ("Tapirus", "Mass", 2), ("Uroplatus", "Time", 4), ("Apteryx", "Space", 4), ("Hylobates", "Charge", 4))]
HIVES = []
