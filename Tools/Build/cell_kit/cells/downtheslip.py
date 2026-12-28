"""A lifeboat going down its long slip out of a house on legs, into a very bad sea.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "downtheslip"
SEED = 4032
NAME = "They Were All Having Their Tea"
DESCRIPTION = "The bell went, and they all put down their cups, and now they are going down a hill in a boat."
ORIGIN = {
    "maker": "a house on legs, with the kettle on",
    "today": "a hill, with a boat on it, and then the sea",
    "needs": "somebody out there with a rocket",
}
G0 = 456.0
H = W.frame([0.28, 0.90, -0.34], [0.82, -0.04, 0.57])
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
S1, S2 = X, Z                                                     # down the hill is along S1
R = 498.0


def spot(t, y=0.0, r=R):
    d = UP * math.cos(t) + S1 * math.sin(t)
    return W.unit(d * R + S2 * y) * r


def swell(d):
    """It has come a very long way to do this."""
    p = d @ S1 * 11 + 1.3 * math.sin(2.3 * (d @ S2)) + 0.8 * (d @ UP)
    k = math.sin(p)
    return 30 * (k * k * k * 0.5 + k * 0.5) + 6 * math.sin(d @ S2 * 24 + 3 * (d @ S1)) - 2


def house_side(d):
    return d @ UP > 0.80 and d @ S1 < 0.06


def sea(w):
    m = 38
    for h in range(m):
        lat = -math.pi / 2 + math.pi * (h + 0.5) / m
        n = max(5, round(math.tau * R * math.cos(lat) / 50))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = S2 * math.sin(lat) + (UP * math.cos(a) + S1 * math.sin(a)) * math.cos(lat)
            e = turned(d, np.cross(S2, d))
            g = np.cross(d, e)
            z = swell(d)
            E = 0.03
            de = (swell(W.unit(d + e * E)) - swell(W.unit(d - e * E))) / (2 * E * R)
            dg = (swell(W.unit(d + g * E)) - swell(W.unit(d - g * E))) / (2 * E * R)
            n1 = W.unit(d - e * de - g * dg)
            c = d * (R + z)
            w.part = "sea"
            v = W.unit(np.cross(n1, np.cross(e, n1)))
            w.plate(c, n1, v, (math.pi * R / m * 0.95, 11, math.tau * R * math.cos(lat) / n * 0.95 * math.sqrt(1 + de * de)), A if z > 20 else W.BLUE if z > -8 else B)
            if z > 22 and (i + h) % 2:                            # the top is coming off
                w.part = "spray"
                w.plate(c + n1 * 20 + e * 10, W.unit(n1 + e * 0.8), g, (22, 6, 30), W.BLUE)
            if (i * 3 + h) % 13 == 0:
                w.sow(c + n1 * 7, n1, W.BED)


T0, T1 = -0.02, 0.74


def slip(t):
    x = (t - T0) / (T1 - T0)
    return spot(t, 0, 868 - 372 * x ** 1.12)


def ramp(w):
    n = 17
    for i in range(n):
        t0, t1 = T0 + (T1 - T0) * i / n, T0 + (T1 - T0) * (i + 1) / n
        p, q = slip(t0), slip(t1)
        v = W.unit(q - p)
        u = W.unit(np.cross(S2, v))
        u = u if u @ p > 0 else -u
        L = np.linalg.norm(q - p)
        w.part = "slip"
        for m in (-1, 1):
            w.plate((p + q) / 2 + S2 * m * 35, u, v, (34, 9, L * 0.94), W.BLUE if i % 2 else B)
            w.plate((p + q) / 2 + S2 * m * 57 + u * 8, S2, v, (24, 7, L * 0.94), C)
        w.part = "keel"
        w.plate((p + q) / 2, u, v, (17, 9, L * 0.8), A)
        if i % 2 == 0:
            c = (p + q) / 2
            d = W.unit(c)
            low = R - 34
            H = np.linalg.norm(c) - 12 - low
            if H < 60:
                continue
            for m in (-1, 1):
                w.part = "leg"
                k = max(2, round(H / 62))
                for j in range(k):
                    w.plate(d * (low + H * (j + 0.5) / k) + S2 * m * (44 + 16 * (1 - (j + 0.5) / k)), S2, d, (13, 13, H / k * 0.95), W.BLUE if j % 2 else C)
            for j in range(1, max(2, round(H / 90))):
                z = low + H * j / max(2, round(H / 90))
                w.plate(d * z, d, S2, (9, 9, 84), W.BLUE)


def lifeboat(w):
    """Hold on to something. Not that."""
    t = 0.41
    p = slip(t)
    v = W.unit(slip(t + 0.02) - slip(t - 0.02))
    u = W.unit(np.cross(S2, v))
    u = u if u @ p > 0 else -u
    c = p + u * 16
    P = lambda x, y, z: c + v * x + S2 * y + u * z
    n = 9
    wide = lambda x: 47 * (1 - max(0.0, (x - 30) / 105) ** 1.8) * (1 if x > -90 else 0.92)
    for i in range(n):
        x = -122 + 250 * (i + 0.5) / n
        b, b1 = wide(x - 14), wide(x + 14)
        for m in (-1, 1):
            along = W.unit(v * 28 + S2 * m * (b1 - b))
            w.part = "boat"
            w.plate(P(x, m * (b + b1) / 4 * 1.05, 11), W.unit(S2 * m * 0.7 - u), v, (max(14, (b + b1) / 2 * 0.9), 7, 26), W.BLUE)
            w.plate(P(x, m * (b + b1) / 2, 37 + max(0, x - 40) * 0.10), W.unit(np.cross(along, u)), along, (30, 7, 26.5), B)
            w.plate(P(x, m * ((b + b1) / 2 + 4), 57 + max(0, x - 40) * 0.13), W.unit(np.cross(along, u)), along, (8, 9, 26.5), C)
        w.part = "boat"
        if x < -72 or x > 72:
            w.plate(P(x, 0, 53), u, v, (max(8, b + b1 - 14), 6, 26), C)
    w.part = "cabin"
    for m in (-1, 1):
        for x in (-36, 2, 40):
            w.plate(P(x, m * 31, 74), W.unit(S2 * m + u * 0.25), v, (42, 6, 36), C)
            w.plate(P(x, m * 25, 101), W.unit(S2 * m + u * 0.9), v, (12, 6, 27), A)
    w.plate(P(62, 0, 78), W.unit(v + u * 0.6), S2, (44, 6, 52), A)
    w.plate(P(-58, 0, 74), v, S2, (42, 6, 54), C)
    w.plate(P(0, 0, 110), u, v, (44, 7, 124), C)
    bar(w, P(-8, 0, 115), P(-20, 0, 190), 2, 7, W.BLUE)
    w.plate(P(-14, 0, 176), u, S2, (9, 8, 54), A)
    for k in range(5):
        w.part = "crew"
        q = P((-104, -84, -108, 100, 84)[k], (-20, 18, 14, 10, -14)[k], 57)
        lean = W.unit(u * 0.6 + W.unit(q) * 0.6)
        person(w, q, lean, turned(lean, v), A, C, (1.3, 2.6 if k == 1 else 1.3), 0.62)


def boathouse(w):
    """Seven cups, all still warm."""
    f = S1
    c = UP * 862 - S1 * 128
    P = lambda x, y, z: c + S1 * x + S2 * y + UP * z
    w.part = "house"
    for x in range(5):
        for y in range(-1, 2):
            w.plate(P(-96 + 48 * x, y * 62, 0), UP, S1, (59, 9, 46), W.BLUE)
        for m in (-1, 1):
            for h in range(2):
                win = h == 1 and x % 2
                w.plate(P(-96 + 48 * x, m * 94, 30 + 52 * h), S2 * m, S1, (49, 8, 46), A if win else (C if h == 0 else W.BLUE))
    for y in range(-1, 2):
        for h in range(2):
            w.plate(P(-122, y * 62, 30 + 52 * h), S1, S2, (49, 8, 58), C if h == 0 else W.BLUE)
    for m in (-1, 1):
        w.plate(P(122, m * 76, 56), S1, UP, (32, 8, 104), C)      # and the doors, wide open
        w.plate(P(158, m * 98, 56), W.unit(S2 * m - S1 * 0.3), UP, (62, 7, 98), A)
        for x in range(3):
            w.part = "roof"
            w.plate(P(-86 + 86 * x, m * 51, 146), W.unit(UP + S2 * m * 0.72), S1, (124, 8, 83), B if (x + (m > 0)) % 2 else W.BLUE)
    w.part = "tea"
    w.plate(P(-62, 48, 34), UP, S1, (46, 6, 92), W.BLUE)
    for m in (-1, 1):
        w.plate(P(-62 + m * 34, 48, 17), S1, UP, (34, 6, 26), W.BLUE)
    for k in range(7):
        q = P(-98 + 24 * (k % 4), 36 + 24 * (k // 4), 43)
        w.plate(q, UP, S1, (11, 11, 11), C)
        w.plate(q + UP * 15, W.unit(S1 + S2 * (0.5 * (-1) ** k)), UP, (6, 3, 13), A)
    for m in (-1, 1):                                             # it is on quite a lot of legs
        for x in (-96, -32, 32, 96):
            p = P(x, m * 80, -6)
            d = W.unit(p)
            low = d * (R - 34)
            w.part = "leg"
            k = 6
            for j in range(k):
                w.plate(low + (p - low) * (j + 0.5) / k, S2, W.unit(p - low), (15, 15, np.linalg.norm(p - low) / k * 0.95), C if j % 2 else W.BLUE)
    w.part = "crew"
    person(w, P(88, 72, 5), UP, S1, B, W.BLUE, (0.5, 2.6), 0.86)  # somebody has to stay and do the washing up


def trouble(w):
    """It is over there. You cannot see it, because it is behind that one. Now you can."""
    t = 1.55
    d = spot(t, -40, 1.0)
    f = turned(d, S1 * 0.4 + S2)
    u = W.unit(d + f * 0.45 + np.cross(d, f) * 0.35)
    f = turned(u, f)
    s = np.cross(u, f)
    c = d * (R + swell(d) + 8)
    for i in range(6):
        x = -70 + 140 * (i + 0.5) / 6
        b = 27 if i < 4 else (22, 10)[i - 4]
        for m in (-1, 1):
            w.part = "boat"
            w.plate(c + f * x + s * m * b + u * 20, W.unit(s * m - u * 0.3), f, (36, 6, 22), A)
        w.plate(c + f * x + u * 14, u, f, (2 * b - 10, 6, 22), W.BLUE)
    w.part = "cabin"
    w.plate(c - f * 34 + u * 54, u, f, (36, 40, 34), C)
    bar(w, c + f * 10 + u * 20, c + f * 10 + u * 130, 3, 7, W.BLUE)
    w.part = "crew"
    person(w, c + f * 36 + u * 18, u, turned(u, UP), B, A, (2.7, 2.6), 0.68)
    p = c + f * 36 + u * 90                                       # that is the rocket
    for k in range(13):
        q = p + d * (22 * k + 14) + UP * (0.9 * k * k)
        w.part = "rocket"
        w.plate(q, s, W.unit(d + UP * 0.08 * k), (8, 8, 20), C if k % 2 else A)
    q = p + d * 310 + UP * 180
    for k in range(18):
        z = 1 - 2 * (k + 0.5) / 18
        b = 2.399963 * k
        o = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        w.plate(q + o * 46, turned(o, UP), o, (11, 11, 46), C if k % 3 else A)


def weather(w):
    for k in range(150):
        z = 1 - 2 * (k + 0.5) / 150
        b = 2.399963 * k
        o = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        r = 640 + 300 * ((k * 7) % 11) / 11
        if o @ UP > 0.86:
            continue
        w.part = "rain"
        v = W.unit(-o + turned(o, S1 + UP * 0.1) * 0.75)
        w.plate(o * r, turned(v, UP), v, (6, 6, 62), A if k % 3 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    lifeboat(w)
    trouble(w)
    boathouse(w)
    ramp(w)
    weather(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="gulls")
    land.first(w, "crew", "tea", "rocket", "cabin", "boat", "keel", "slip", "roof", "house", "leg", "spray", "rain", "sea", "core")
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
    "whole": look(S1 * 560 + UP * 860 + S2 * 640, UP * 420 + S1 * 120, 104, UP),
    "coming": look(slip(0.70) + W.unit(slip(0.7)) * 96 + S2 * 150, slip(0.42) + UP * 40, 104, UP),
    "tea": look(UP * 925 + S1 * 70 - S2 * 30, UP * 905 - S1 * 190 + S2 * 50, 104, UP),
    "down": look(slip(0.10) + W.unit(slip(0.1)) * 90, slip(0.55), 104, UP),
    "rocket": look(spot(1.15, 130, 640), spot(1.55, -30, 600), 104, spot(1.4, 0, 1.0)),
    "far": look(-S1 * 820 + UP * 240 - S2 * 640, UP * 160, 106, UP),
}
PARTS = {"nucleus": "Chairs", "membrane": "Whales", "cytoplasm": ("Overboard", "streams"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DevilsFingers", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpanishDancer", "Space", 4), ("Scallop", "Charge", 4), ("Chiton", "Time", 4), ("CombJelly", "Mass", 4), ("Euprymna", "Charge", 4))]
HIVES = []
