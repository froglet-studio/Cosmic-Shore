"""A thousand camels in one line, each with four slabs of salt, walking for sixteen days.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "saltcaravan"
SEED = 4061
NAME = "That Is a Long Way to Carry It"
DESCRIPTION = "It is worth less than the string that it is tied up with, until you get there."
ORIGIN = {
    "maker": "a sea that dried up a long way from anywhere",
    "today": "a thousand camels, and somebody who knows the way",
    "needs": "soup",
}
G0 = 456.0
H = W.frame([0.18, 0.93, 0.32], [0.88, -0.06, 0.48])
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
S1, S2 = X, Z
R = 474.0
T0, T1 = -2.55, 2.45                                              # the salt, and the town


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def path(t):
    """Along the top, because it is firmer along the top."""
    return 0.30 * math.sin(1.7 * t + 0.4) + 0.08 * math.sin(4.3 * t)


def rise(d):
    t, y = away(d)
    if abs(t) > 2.40:
        return R + 2
    e = min(1.0, (2.40 - abs(t)) / 0.35)
    a = y - path(t)
    crest = 78 * math.exp(-(a / (0.40 if a < 0 else 0.17)) ** 2)
    p = (abs(a) * 2.3 + 0.5) % 1.0
    return R + e * (crest + 46 * (1 - math.exp(-(a / 0.42) ** 2)) * (p / 0.7 if p < 0.7 else (1 - p) / 0.3))


def camel(w, c, d, f, k):
    s = np.cross(d, f)
    K = 0.82
    w.part = "camel"
    g = 7 * math.sin(1.3 * k)
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + (f * (x * 24 + g * y * x) + s * y * 10 + d * 21) * K, s, W.unit(d - f * 0.012 * g * y * x), (9 * K, 9 * K, 46 * K), B)
    w.plate(c + d * 56 * K, d, f, (24 * K, 25 * K, 68 * K), B)
    w.plate(c + d * 76 * K, d, f, (15 * K, 13 * K, 30 * K), C if k % 6 == 0 else B)
    for j in range(2):
        w.plate(c + (f * (43 + 9 * j) + d * (66 + 24 * j)) * K, s, W.unit(d + f * 0.4), (12 * K, 12 * K, 26 * K), B)
    w.plate(c + (f * 66 + d * 106) * K, d, W.unit(f - d * 0.15), (13 * K, 13 * K, 30 * K), B)
    for y in (-1, 1):                                             # two a side
        for j in (-1, 1):
            w.part = "salt"
            w.plate(c + (s * y * 24 + f * j * 17 + d * 55) * K, W.unit(s * y + d * 0.25), d, (30 * K, 7 * K, 50 * K), A)


LINE = []
_t = T0 + 0.33
while _t < T1 - 0.36:
    LINE.append(_t)
    _t += 0.150


def caravan(w):
    n = len(LINE)
    for r, y0 in ((0, 0.0), (1, -0.155), (2, 0.150)):             # three files of them
        for k, t in enumerate(LINE):
            t = t + (0.05, 0.0, 0.10)[r]
            y = path(t) + y0
            d = at(t, y)
            f = turned(d, at(t + 0.01, path(t + 0.01) + y0) - d)
            c = d * (rise(d) + 5)
            if k % 8 == 7 and r == 0 or k % 11 == 5 and r:
                w.part = "person"
                person(w, c, d, f, (A, C)[k % 2], (C, A)[k % 2], (0.5, 2.0), 1.0)
                continue
            camel(w, c, d, f, k + 3 * r)
            if (k + 1) % 8 and r == 0:
                e = at(t + 0.15, path(t + 0.15))
                q = e * (rise(e) + 5)
                p0, p1 = c + (f * 74 + d * 98) * 0.82, q + (e * 60 - f * 40) * 0.82
                w.part = "rope"
                if np.linalg.norm(p1 - p0) > 14:
                    w.plate((p0 + p1) / 2, np.cross(d, f), W.unit(p1 - p0), (5, 5, np.linalg.norm(p1 - p0) * 0.8), W.BLUE)


def pits(w):
    m = at(math.pi + 0.0, 0.0)                                    # they are at the bottom of the sea
    for i in range(11):
        for q in range(2):
            t = T0 - 0.04 - 0.19 * q
            y = -1.0 + 0.20 * i
            d = at(t, y)
            f = turned(d, S2)
            s = np.cross(d, f)
            c = d * (R + 8)
            if (i + q) % 2:
                for j in range(5):                                # stacked, for tomorrow
                    w.part = "salt"
                    w.plate(c + s * (j - 2) * 11 + d * 28, W.unit(s + d * 0.16), d, (44, 7, 56), A if j % 4 else W.BLUE)
            else:
                w.part = "person"
                person(w, c, d, f * (1 if i % 2 else -1), (B, C)[q], C if q == 0 else A, (0.9, 0.9), 0.95)
                w.part = "lever"
                w.plate(c + f * 32 * (1 if i % 2 else -1) + d * 34, s, W.unit(d + f * 0.5), (6, 6, 82), B)
                w.part = "salt"
                w.plate(c + f * 66 * (1 if i % 2 else -1) + d * 9, W.unit(d + f * 0.4), s, (42, 7, 52), A)


def town(w):
    """Two weeks. Then there is soup."""
    d = at(T1 + 0.12, 0.10)
    f = turned(d, -S1)
    s = np.cross(d, f)
    c = d * (R + 4)
    for h in range(8):                                            # mud, with sticks in it to climb on
        r = 62 - 5.2 * h
        for i in range(4):
            o = f * math.cos(math.pi / 2 * i) + s * math.sin(math.pi / 2 * i)
            w.part = "tower"
            w.plate(c + d * (22 + 42 * h) + o * r, W.unit(o + d * 0.12), d, (r * 1.86, 10, 40), C if h % 3 else W.BLUE)
            if h % 2:
                for x in (-1, 1):
                    w.part = "stick"
                    w.plate(c + d * (22 + 42 * h) + o * (r + 21) + np.cross(d, o) * x * r * 0.45, d, o, (6, 6, 30), B)
    w.plate(c + d * 372, f, d, (18, 18, 52), A)
    for k in range(15):
        y = -1.02 + 0.30 * (k % 8)
        t = T1 + (0.02 if k < 8 else 0.32)
        e = at(t, y)
        if e @ d > 0.965:
            continue
        g = turned(e, -S1)
        z = np.cross(e, g)
        q = e * (R + 4)
        H = 52 + 18 * (k % 3)
        w.part = "house"
        for m in (-1, 1):
            w.plate(q + g * m * 34 + e * H / 2, g, z, (H, 8, 74), C if k % 2 else B)
            w.plate(q + z * m * 40 + e * H / 2, z, g, (H, 8, 58), C if k % 2 else B)
        w.plate(q + e * (H + 5), e, z, (74, 8, 88), W.BLUE)
        if k % 3 == 0:
            w.part = "person"
            person(w, q + e * (H + 10), e, g, A, B, (2.8, 2.8), 0.9)


def sand(w):
    def paint(d, i, h):
        t, y = away(d)
        if t < -2.40:
            return ("pan", A if (i + h) % 2 else W.BLUE, False, 0)
        if t > 2.40:
            return ("street", B if (i + h) % 2 else W.BLUE, (i + h) % 4 == 0, 0)
        a = y - path(t)
        return ("sand", C if a > 0.02 and a < 0.42 else W.BLUE if (i + h) % 3 else C, abs(a) > 0.5 and (i * 3 + h) % 8 == 0, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    caravan(w)
    pits(w)
    town(w)
    sand(w)
    core(w)
    air.fill(w, "barrel", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="camel")
    land.first(w, "person", "rope", "salt", "camel", "lever", "stick", "tower", "house", "pan", "street", "sand", "core")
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
    "whole": look(UP * 1010 - S2 * 560 + S1 * 200, UP * 340, 104, UP),
    "line": look(at(0.34, path(0.34) + 0.02, 705), at(-0.30, path(-0.3), 590), 104, at(0.1)),
    "beside": look(at(0.95, path(0.95) - 0.36, 610), at(0.62, path(0.62) - 0.05, 585), 104, at(0.8, path(0.8))),
    "salt": look(at(T0 + 0.35, 0.42, 640), at(T0 - 0.12, -0.1, 490), 104, at(T0 + 0.1, 0.2)),
    "town": look(at(T1 - 0.52, -0.22, 690), at(T1 + 0.10, 0.08, 610), 104, at(T1 - 0.2)),
    "far": look(S2 * 960 + UP * 420 - S1 * 300, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Camels", "membrane": "Ripples", "cytoplasm": ("Saltroad", "even"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "CenturyPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heloderma", "Charge", 4), ("Solifuge", "Space", 4), ("Orycteropus", "Time", 4), ("DesertLocust", "Mass", 4), ("Oryx", "Space", 2))]
HIVES = []
