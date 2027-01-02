"""A stone needle being stood up in a square by nine hundred men, a hundred and forty horses and forty four ropes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "waterontheropes"
SEED = 4107
NAME = "Nobody Was Allowed to Say Anything"
DESCRIPTION = "In Rome in 1586 anybody who made a noise while the needle went up was going to be in the most terrible trouble. The ropes began to smoke, and one sailor shouted to put water on them. He was right, and they let him off."
ORIGIN = {
    "maker": "a square with a church on one side of it, and nothing in the middle",
    "today": "nine hundred men, a hundred and forty horses, and no talking",
    "needs": "a bucket",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.25], [0.91, 0.03, 0.41])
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
F, S = X, Z                                                       # F is the way the needle is coming up from
R = 466.0
LEAN = 0.62
FOOT = UP * 556 - F * 6
TIP = W.unit(UP * math.cos(LEAN) + F * math.sin(LEAN))


def at(a, b, r=1.0):
    return (UP * math.cos(a) + (F * math.cos(b) + S * math.sin(b)) * math.sin(a)) * r


def run(w, p, q, wide, team, face, step=56, thick=None):
    v = q - p
    L = np.linalg.norm(v)
    n = max(1, round(L / step))
    for i in range(n):
        w.plate(p + v * (i + 0.5) / n, turned(W.unit(v), face), W.unit(v), (wide, thick or wide, L / n * 0.95), team)


def needle(w):
    o = np.cross(TIP, S)
    for i in range(9):
        h = 30 + 50 * i
        r = 37 - 1.7 * i
        for k, n in enumerate((o, S, -o, -S)):
            w.part = "needle"
            w.plate(FOOT + TIP * h + n * r, n, TIP, (2 * r * 0.98, 10, 48), A)
            if i % 2 == 0 and i < 8:
                w.part = "writing"
                w.plate(FOOT + TIP * h + n * (r + 7), n, TIP, (15, 5, (24, 14, 30, 18)[(i // 2 + k) % 4]), W.BLUE)
    for n in (o, S, -o, -S):
        w.plate(FOOT + TIP * 486 + n * 11, W.unit(n + TIP * 0.55), W.unit(TIP - n * 0.55), (33, 9, 56), C)
    for h in (150, 290, 420):                                     # done up with string, in three places
        for n in (o, S, -o, -S):
            w.part = "string"
            w.plate(FOOT + TIP * h + n * (46 - 0.034 * h), n, np.cross(n, TIP), (15, 8, 84 - 0.07 * h), C)
    for i in range(3):
        w.part = "stand"
        w.plate(UP * (476 + 27 * i), UP, F, (150 - 26 * i, 25, 150 - 26 * i), W.BLUE if i % 2 else B)


CASTLE = 1032.0


def castle(w):
    """The biggest thing anybody had ever made out of wood, and it was only for an afternoon."""
    for m in (-1, 1):
        for i, x in enumerate((-96, 0, 96)):
            lo = math.sqrt(R * R - x * x - 128 ** 2)
            w.part = "post"
            run(w, F * x + S * m * 128 + UP * lo, F * x * 0.8 + S * m * 104 + UP * CASTLE, 23, B, F, 60)
            run(w, F * x + S * m * 262 + UP * (R - 85 - 10 * i * (2 - i)), F * x * 0.85 + S * m * 116 + UP * (CASTLE - 190), 15, B, F, 60)
        for h in range(6):
            z = 122 - 3.4 * h
            y = 540 + 88 * h
            w.part = "tie"
            run(w, F * -92 + S * m * z + UP * y, F * 92 + S * m * z + UP * y, 14, W.BLUE, UP, 60)
            e = 1 if h % 2 else -1
            run(w, F * -88 * e + S * m * z + UP * (y + 10), F * 88 * e + S * m * z + UP * (y + 80), 10, B, S, 62)
    for x in (-78, 0, 78):
        w.part = "tie"
        run(w, F * x - S * 128 + UP * (CASTLE + 14), F * x + S * 128 + UP * (CASTLE + 14), 21, W.BLUE, UP, 62)


N = 20


def capstan(b):
    a = 0.98 + 0.17 * (int(round(b * N / math.tau)) % 2)
    d = at(a, b)
    f = turned(d, UP)
    return d, f, np.cross(d, f), d * (R + 3)


def ropes(w):
    for k in range(N):
        b = math.tau * (k + 0.5) / N
        d, f, s, c = capstan(b)
        x = (-78, 0, 78)[k % 3]
        m = 1 if math.sin(b) > 0 else -1
        top = F * x + S * m * (34 + 25 * (k % 4)) + UP * (CASTLE + 1)
        end = c + d * 34 + f * 15
        n = 13
        P = [top + (end - top) * i / n - UP * 74 * math.sin(math.pi * i / n) for i in range(n + 1)]
        for i in range(n):
            v = P[i + 1] - P[i]
            w.part = "rope"
            w.plate((P[i] + P[i + 1]) / 2, turned(W.unit(v), UP), W.unit(v), (8, 8, np.linalg.norm(v) * 0.94), C)
        if k % 2 == 0:
            g = FOOT + TIP * (420 if k % 4 else 290)
            q = top - UP * 6
            v = q - g
            w.part = "rope"
            for i in range(1, 6):
                w.plate(g + v * (i + 0.5) / 6.6, turned(W.unit(v), S), W.unit(v), (8, 8, np.linalg.norm(v) / 6.6 * 0.94), C)
        for j in range(4):                                        # they have begun to smoke
            w.part = "smoke"
            t = 1.9 * j + k
            w.plate(top + UP * (30 + 25 * j) + (F * math.cos(t) + S * math.sin(t)) * (6 + 5 * j), W.unit(UP + S * math.sin(t)), W.unit(F + S * 0.3), (13 + 5 * j, 9, 15 + 5 * j), W.BLUE if j % 2 else A)
        for j in range(6):
            g = math.tau * j / 6
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "drum"
            w.plate(c + d * 33 + o * 15, o, d, (16, 6, 60), W.BLUE if j % 2 else B)
        for j in range(4):
            g = math.tau * j / 4 + 0.7 * k
            o = f * math.cos(g) + s * math.sin(g)
            t = np.cross(d, o)
            w.part = "bar"
            w.plate(c + d * 47 + o * 53, d, o, (9, 9, 64), W.BLUE)
            if j % 2:
                w.part = "man"
                person(w, c + o * 62 - t * 17, d, t, (A, C)[(k + j // 2) % 2], (C, B)[(k + j // 2) % 2], (1.5, 1.5), 0.58)
            else:                                                 # a horse
                q = c + o * 74 + t * 6
                w.part = "horse"
                w.plate(q + d * 39, d, t, (24, 27, 50), B)
                w.plate(q + d * 58 + t * 30, W.unit(d - t), W.unit(t + d), (15, 17, 34), B)
                w.plate(q + d * 69 + t * 48, d, t, (14, 15, 27), B)
                for e in (-1, 1):
                    for z in (-1, 1):
                        w.plate(q + d * 13 + t * e * 19 + o * z * 7, o, W.unit(d + t * 0.3 * e * z), (9, 9, 27), W.BLUE)


def square(w):
    d = at(0.52, 0.55)                                            # and there he is
    f = turned(d, UP)
    w.part = "sailor"
    person(w, d * (R + 3), d, f, C, A, (2.9, 2.5), 1.15)
    for j in range(4):
        w.part = "shout"
        q = d * (R + 112) + W.unit(f + d * 0.9) * (32 + 22 * j)
        w.plate(q, W.unit(f + d * 0.9), np.cross(d, f), (8, 6, 22 + 17 * j), C if j % 2 else W.BLUE)
    for k in range(9):                                            # buckets, coming
        e = at(0.60 + 0.02 * (k % 2), 0.95 + 0.27 * k)
        g = turned(e, at(0.55, 0.4) - e)
        w.part = "man"
        person(w, e * (R + 2), e, g, W.BLUE, B, (1.5, 1.5), 0.70)
        w.part = "bucket"
        w.plate(e * (R + 46) + g * 36, g, e, (22, 20, 20), A)
    for k in range(66):                                           # everybody else is looking at their feet
        b = math.tau * k / 33 + 0.07 * (k // 33)
        e = at(1.40 + 0.085 * (k // 33), b)
        w.part = "man"
        person(w, e * (R + 1), e, turned(e, UP), (A, W.BLUE, B)[k % 3], (B, C, A)[k % 3], (0.4, 0.4), 0.68)
    n = 26
    for r in range(2):
        for i in range(n - 5 * r):
            b = math.tau * (i + 0.5 * r) / (n - 5 * r)
            e = at(1.72 + 0.30 * r, b)
            g = turned(e, UP)
            t = np.cross(e, g)
            c = e * (R + 1)
            H = 3 - r + (i * 5) % 2
            col = (C, W.BLUE, B, A)[(i * 3 + r) % 4]
            for h in range(H):
                q = c + e * (26 + 50 * h)
                w.part = "house"
                w.plate(q + g * 29, g, t, (47, 7, 88), col)
                for m in (-1, 1):
                    w.plate(q + t * m * 42 - g * 4, t, g, (47, 7, 52), col)
                    w.part = "window"
                    w.plate(q + g * 34 + t * m * 21, g, e, (20, 5, 30), W.BLUE if col is not W.BLUE else B)
                    w.part = "house"
            w.part = "roof"
            for m in (-1, 1):
                w.plate(c + g * m * 17 + e * (50 * H + 16), W.unit(e + g * m * 0.75), t, (45, 7, 94), C if col is not C else B)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 1.55:
            return ("paving", W.BLUE if int(a * 11) % 3 else B, a > 0.3 and (i + 2 * h) % 11 == 0, 0)
        return ("garden", A if (i + h) % 3 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 3, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    needle(w)
    castle(w)
    ropes(w)
    square(w)
    core(w)
    air.fill(w, "barrel", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "sailor", "shout", "bucket", "writing", "string", "needle", "rope", "smoke", "post", "tie", "stand", "man", "horse", "drum", "bar", "window", "roof", "house", "paving", "garden", "core")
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
    "whole": look(at(1.0, 1.15, 1150), UP * 720, 104, UP),
    "needle": look(FOOT + TIP * 330 + UP * -170 + S * 250 + F * 160, FOOT + TIP * 260, 104, UP),
    "up": look(UP * 610 + F * 60 + S * 70, UP * 1000 + F * 30, 104, F),
    "sailor": look(at(0.36, 0.40, 660), at(0.56, 0.60, 540), 104, UP),
    "ropes": look(at(0.95, 3.5, 575), UP * 960, 104, UP),
    "far": look(at(1.5, 5.0, 1140), UP * 640, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Shipyard", "cytoplasm": ("Farriery", "even"), "sky": "Listening"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Mass", 2), ("Agapornis", "Time", 4), ("Murex", "Space", 4), ("Lybia", "Charge", 4), ("Hymenocera", "Space", 4))]
HIVES = []
