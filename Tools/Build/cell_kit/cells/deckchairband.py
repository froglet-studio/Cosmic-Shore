"""A band in the park, with rows of deckchairs and everybody in them asleep.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "deckchairband"
SEED = 4006
NAME = "Somebody Has Let a Dog In"
DESCRIPTION = "The band is playing in the park, and everybody is listening with their eyes shut. A dog has got the end of the trombone. The tune goes up out of the roof on its five lines and away over the trees."
ORIGIN = {
    "maker": "a brass band, a warm afternoon, and a large lunch",
    "today": "a small round house with no walls",
    "needs": "the slide back, please",
}
G0 = 456.0
H = W.frame([0.16, 0.94, 0.30], [-0.72, 0.66, 0.20])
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
    """A place in the park: how far round, and how far up from the pond."""
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


def rise(d):
    c = d @ UP
    if c > 0.955:
        return 482.0 / c
    if c < -0.84:
        return 455.0
    return 467 + 5 * math.sin(4 * math.atan2(d @ S2, d @ S1)) * (1 - c * c)


def park(w):
    def paint(d, i, h):
        c = d @ UP
        a = math.atan2(d @ S2, d @ S1)
        if c > 0.955:
            return ("path", W.BLUE, False, 0)
        if c < -0.84:
            return ("pond", W.BLUE if h % 2 else A, False, 0)
        if abs(math.sin(2 * a + 0.8)) < 0.10 or abs(c + 0.30) < 0.045:
            return ("path", C, (i + h) % 5 == 0, 0)
        return ("grass", (A, W.BLUE, B, W.BLUE)[(h // 2) % 4], (i * 3 + h) % 4 == 0, 0)
    ground(w, rise, 34, paint)


def stand(w):
    o0 = UP * 490
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        o = S1 * math.cos(a) + S2 * math.sin(a)
        t = np.cross(UP, o)
        w.part = "stage"
        w.plate(o0 + o * 122 + UP * 13, o, t, (30, 8, 97), B)
        w.plate(o0 + o * 78 + UP * 29, UP, t, (76, 7, 60), W.BLUE if i % 2 else B)
        q = S1 * math.cos(a + math.tau / 16) + S2 * math.sin(a + math.tau / 16)
        w.part = "post"
        w.plate(o0 + q * 126 + UP * 112, q, UP, (11, 11, 168), W.BLUE)
        w.part = "fence"
        for j in range(4):
            w.plate(o0 + o * 122 + t * (j - 1.5) * 19 + UP * 46, o, UP, (6, 6, 32), W.BLUE)
        w.part = "roof"                                           # the kind of roof that is trying to be an onion
        prof = ((158, 194), (128, 216), (84, 250), (40, 306), (20, 340), (3, 368))
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            v = W.unit(o * (r1 - r0) + UP * (h1 - h0))
            w.plate(o0 + o * (r0 + r1) / 2 + UP * (h0 + h1) / 2, W.unit(np.cross(t, v)), v, (0.80 * min(r0, r1 + 14) * 0.98 + 3, 7, math.hypot(r1 - r0, h1 - h0) * 0.95), C if i % 2 else B)
    w.plate(o0 + UP * 392, S1, UP, (13, 13, 40), C)


def band(w):
    """All nine of them. One of them has noticed the dog."""
    o0 = UP * 523
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        o = S1 * math.cos(a) + S2 * math.sin(a)
        t = np.cross(UP, o)
        c = o0 + o * 78
        w.part = "player"
        person(w, c, UP, o, (C, B)[k % 2], (B, C)[k % 2], (1.45, 1.45), 0.92)
        w.part = "brass"
        m = c + UP * 72 + o * 17
        kind = k % 4
        if k == 0:                                                # the trombone, which is as long as it can go
            for z in (-1, 1):
                w.plate(m + o * 74 + t * z * 7, UP, o, (6, 6, 132), A)
            w.plate(m + o * 143, UP, t, (7, 7, 22), A)
            drum(w, "brass", m + UP * 9 - o * 4, m + UP * 22 + o * 40, 5, 19, 7, A)
        elif kind == 1:
            drum(w, "brass", m + UP * 0, m + o * 46 + UP * 9, 4, 18, 7, A)
        elif kind == 2:                                           # a tuba, with somebody behind it
            drum(w, "brass", m - UP * 26 + o * 14, m + UP * 22 + o * 16, 9, 20, 8, A)
            drum(w, "brass", m + UP * 24 + o * 16, m + UP * 62 + o * 18, 20, 37, 8, A)
        else:
            drum(w, "brass", m - UP * 24 + o * 8, m - UP * 24 + o * 32, 31, 31, 9, W.BLUE, A)
            w.plate(m - UP * 24 + o * 34, o, UP, (43, 5, 43), W.BLUE)
    w.part = "player"
    person(w, o0 + UP * 14, UP, S1, W.BLUE, B, (2.4, 1.6), 1.0)
    w.plate(o0 + UP * 6, UP, S1, (34, 13, 34), C)
    w.part = "dog"
    G = S1 * math.cos(math.tau / 16) + S2 * math.sin(math.tau / 16)
    H = np.cross(UP, G)
    c = G * 176 + UP * 537                                        # all four feet are off the ground
    u, f = G, UP
    v = W.unit(f + u * 0.2)
    w.plate(c + u * 40, W.unit(u - f * 0.2), v, (30, 27, 66), C)
    w.plate(c + u * 68 + f * 34, W.unit(u - f * 0.2), v, (25, 24, 28), C)
    w.plate(c + u * 70 + f * 50, u, f, (13, 12, 8), B)
    for z in (-1, 1):
        w.plate(c + u * 66 + f * 24 + H * z * 17, H, u, (12, 5, 26), B)
        w.plate(c + u * 9 + f * 18 + H * z * 10, H, W.unit(u - f * 0.4), (8, 8, 30), C)
        w.plate(c + u * 9 - f * 27 + H * z * 10, H, W.unit(u + f * 0.4), (8, 8, 30), C)
    w.plate(c + u * 46 - f * 50, H, W.unit(f - u * 0.6), (7, 7, 30), C)


def chairs(w):
    """Everybody is listening. That one is listening so hard that his mouth is open."""
    for ring, (lat, n) in enumerate(((0.86, 15), (0.62, 20), (0.38, 24))):
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring % 2)) / n
            if abs(math.sin(2 * a + 0.8)) < 0.18:
                continue
            d = spot(a, lat)
            f = W.unit(UP - d * (d @ UP))
            s = np.cross(d, f)
            c = d * (rise(d) + 8)
            hue = (A, C, B)[(i * 2 + ring) % 3]
            back = W.unit(d * 0.76 - f * 0.65)
            w.part = "chair"
            for j in range(3):
                x = (j - 1) * 16.5
                w.plate(c + s * x + d * 24 + f * 6, W.unit(d + f * 0.22), W.unit(f - d * 0.22), (15, 5, 46), W.BLUE if j == 1 else hue)
                w.plate(c + s * x + d * 50 - f * 40, W.unit(np.cross(s, back)), back, (15, 5, 76), W.BLUE if j == 1 else hue)
            for z in (-1, 1):
                w.plate(c + s * z * 28 + d * 21, s, W.unit(f - d * 0.45), (6, 6, 84), W.BLUE)
            if (i * 7 + ring) % 5:
                shirt = (C, B, A)[(i + ring) % 3]
                n0 = W.unit(d * 0.65 + f * 0.76)
                w.part = "sleeper"
                w.plate(c + d * 54 - f * 28, n0, back, (29, 15, 42), shirt)
                w.plate(c + d * 84 - f * 52, n0, back, (18, 18, 18), W.BLUE)
                w.plate(c + d * 38 + f * 12, d, f, (26, 13, 50), W.BLUE)
                w.plate(c + d * 20 + f * 46, W.unit(f + d * 0.4), W.unit(d - f * 0.4), (24, 11, 42), W.BLUE)
                w.part = "newspaper"
                if i % 3 == 0:
                    for z in (-1, 1):
                        w.plate(c + d * 101 - f * 47 + s * z * 12, W.unit(n0 + s * z * 0.4), back, (24, 3, 33), W.BLUE)
                elif i % 3 == 1:
                    w.plate(c + d * 97 - f * 53, W.unit(d + f * 0.3), s, (30, 6, 38), hue)


NOTES = ((3, 0), (7, 2), (10, 1), (14, 3), (18, 4), (21, 2), (25, 0), (28, 3), (33, 1), (36, 2), (41, 4), (44, 3), (48, 1), (52, 2), (57, 0), (60, 3))


def line(k, t):
    """Where the tune is. It starts in the roof and goes away over the trees."""
    a = 0.5 + 4.5 * t
    r = 890 + 90 * t
    h = 400 - 560 * t + 70 * math.sin(7 * t)
    o = S1 * math.cos(a) + S2 * math.sin(a)
    return o * math.sqrt(max(0.0, r * r - h * h)) * min(1.0, 0.10 + 5.5 * t) + UP * (h + 480 * max(0.0, 1 - 6 * t) ** 1.4 * 1.0) + UP * (k - 2) * (12 + 22 * min(1.0, 5 * t))


def tune(w):
    n = 64
    for k in range(5):
        for i in range(n):
            p, q = line(k, i / n), line(k, (i + 1) / n)
            if np.linalg.norm((p + q) / 2) < 700:
                continue
            w.part = "stave"
            w.plate((p + q) / 2, UP, W.unit(q - p), (7, 5, np.linalg.norm(q - p) * 0.98), A)
    for i, k in NOTES:
        c = line(k, (i + 0.5) / n)
        if np.linalg.norm(c) < 700:
            continue
        v = W.unit(line(k, (i + 1) / n) - line(k, i / n))
        o = W.unit(np.cross(v, UP))
        w.part = "note"
        for j in range(3):
            w.plate(c + v * (j - 1) * 13, o, v, ((22, 32, 22)[j], 21, 12.5), C)
        up = UP * (1 if k < 3 else -1)
        w.plate(c + v * 17 * (1 if k < 3 else -1) + up * 62, o, UP, (8, 8, 92), C)
        if i % 3:
            w.plate(c + v * (17 * (1 if k < 3 else -1) + 17) + up * 94, o, W.unit(v - up * 0.8), (12, 7, 40), C)


def around(w):
    for k in range(26):
        a = math.tau * k / 26
        d = spot(a, -0.06 - 0.12 * (k % 3) if k % 2 else -0.62)
        if abs(math.sin(2 * a + 0.8)) < 0.16:
            continue
        round_tree(w, d * (rise(d) + 6), d, 1.02 + 0.13 * (k % 3), B if k % 3 else A)
    for k in range(5):                                            # boats like swans, on the pond, going round
        a = math.tau * k / 5
        d = spot(a, -1.24)
        f = turned(d, np.cross(UP, d))
        c = d * 470
        w.part = "swan"
        w.plate(c + d * 11, d, f, (40, 20, 66), W.BLUE)
        w.plate(c + d * 43 + f * 34, f, W.unit(d + f * 0.2), (13, 13, 58), W.BLUE)
        w.plate(c + d * 74 + f * 49, d, f, (14, 14, 28), C)
        person(w, c + d * 8 - f * 8, d, f, (B, C)[k % 2], A, (1.2, 1.2), 0.62)
    d = spot(0.4, 0.06)                                           # the van is asleep too
    f = turned(d, UP)
    c = d * (rise(d) + 12)
    s = np.cross(d, f)
    w.part = "van"
    w.plate(c + d * 40, d, s, (62, 58, 116), W.BLUE)
    w.plate(c + d * 74, d, s, (72, 7, 128), C)
    w.plate(c + d * 47 + f * 33, f, s, (32, 5, 62), A)
    drum(w, "van", c + d * 80, c + d * 124, 5, 19, 7, C)
    w.plate(c + d * 138, d, f, (28, 27, 28), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    band(w)
    stand(w)
    tune(w)
    chairs(w)
    around(w)
    park(w)
    core(w)
    air.fill(w, "trumpet", "flags", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="chair")
    land.first(w, "dog", "brass", "player", "newspaper", "sleeper", "chair", "note", "stave", "post", "fence", "roof", "stage", "swan", "van", "leaf", "trunk", "path", "pond", "grass", "core")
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
    "whole": look(S1 * 800 + UP * 760 + S2 * 480, UP * 90, 106, UP),
    "band": look(S1 * 360 + UP * 640 - S2 * 270, UP * 575 + S1 * 60, 96, UP),
    "inside": look(-S1 * 40 + UP * 632 - S2 * 100, UP * 585 + S1 * 120, 106, UP),
    "chairs": look(spot(2.1, 0.25) * 640, spot(2.35, 0.75) * 520, 104, spot(2.2, 0.5)),
    "tune": look(line(2, 0.36) * 1.08 + UP * 60, line(2, 0.62), 104, UP),
    "far": look(-S1 * 960 - UP * 200 + S2 * 420, UP * 100, 108, UP),
}
PARTS = {"nucleus": "Balloons", "membrane": "Fiddles", "cytoplasm": ("Teatime", "streams"), "sky": "Settingthepace"}
FLORA = [
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CobraLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corythosaurus", "Time", 2), ("Carnotaurus", "Charge", 2), ("Centrocercus", "Space", 4), ("Cacatua", "Mass", 4), ("ViolinBeetle", "Mass", 4))]
HIVES = []
