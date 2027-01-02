"""A bridge into the city at half past eight in the morning, with two hundred people going over it in the same hat.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "halfpasteight"
SEED = 4137
NAME = "He Is Not Going In Today"
DESCRIPTION = "They come out of the station and go over the bridge, and they all have a black hat and a rolled umbrella and a case with a cheese sandwich in it. Nobody has ever said a word but good morning. They all walk at the same speed. There is one going the other way. He has a yellow kite, and he is not going in today, and they are all trying very hard not to look. Go over the bridge along with them, down among the hats, and find the one who turned round."
ORIGIN = {
    "maker": "a bridge into the city, at half past eight",
    "today": "two hundred hats, all exactly the same",
    "needs": "a reason to turn round",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.02, 0.39])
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
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


T0 = 0.9                                                          # where the towers are
LIFT = 88.0
SPAN = 1.25                                                       # half of the bridge


def deck(b, y=0.0):
    p, u, f, s = seat(b, y)
    k = min(1.0, abs(math.remainder(b - T0, math.tau)) / SPAN)
    return p + u * (8 + (LIFT - 8) * math.cos(k * math.pi / 2) ** 0.55), u, f, s


def him(w, p, u, f, k, coat, hat, turn=1):
    """a hat, a coat, a case, and good morning"""
    s = np.cross(u, f)
    K = 0.92
    e = 1 if k % 2 else -1
    for m in (-1, 1):
        w.plate(p + s * m * 8 * K + f * m * e * 9 * K + u * 16 * K, s, W.unit(u - f * m * e * 0.55), (11 * K, 13 * K, 32 * K), B if coat is not B else W.BLUE)
    w.plate(p + u * 49 * K, f, u, (32 * K, 21 * K, 40 * K), coat)
    w.plate(p + u * 78 * K, f, u, (16 * K, 16 * K, 15 * K), A)
    w.plate(p + u * 88 * K, u, f, (33 * K, 5 * K, 37 * K), hat)
    w.plate(p + u * 98 * K, u, f, (21 * K, 14 * K, 24 * K), hat)
    w.plate(p + s * 23 * K + u * 25 * K, s, f, (17 * K, 6 * K, 25 * K), A if turn > 0 else C)
    if turn > 0:                                                  # in case
        w.plate(p - s * 23 * K + u * 25 * K + f * 4 * K, s, W.unit(u + f * 0.2), (5 * K, 5 * K, 46 * K), W.BLUE)


def crowd(w):
    k = 0
    for i in range(43):
        b = T0 - 1.24 + 0.059 * i
        for j in range(5):
            if j == 2 and i in (20, 21, 22, 23, 24):
                continue                                          # they have left him some room
            p, u, f, s = deck(b + 0.012 * math.sin(3.1 * j), (j - 2) * 0.066)
            w.part = "man"
            him(w, p + u * 5, u, f, i + j, C, B)
            k += 1
    p, u, f, s = deck(T0 + 0.05)
    w.part = "other"
    him(w, p + u * 5, u, -f, 1, A, W.BLUE, -1)
    c = p + u * 330 - f * 70
    q = W.unit(u + s * 0.35)
    e = W.unit(np.cross(f, q))
    for i in range(2):
        for m in (-1, 1):
            w.part = "kite"
            w.plate(c + q * (22 if i else -30) + e * m * 22, W.unit(f + e * m * 0.2), W.unit(q + e * m * (-0.75 if i else 0.55)), (37, 6, 45 if i else 66), A if (i + (m > 0)) % 2 else C)
    a, z = p + u * 60 - f * 6, c - q * 66
    for i in range(6):
        w.plate(a + (z - a) * (i + 0.5) / 6, turned(W.unit(z - a), f), W.unit(z - a), (3, 3, np.linalg.norm(z - a) / 6 * 0.95), W.BLUE)
    for i in range(6):
        w.plate(z - q * (18 + 25 * i) + e * 13 * math.sin(1.9 * i), f, W.unit(e + q * 0.4 * (-1) ** i), (12, 5, 22), (C, A)[i % 2])


def bridge(w):
    n = 44
    for i in range(n):
        b = T0 - SPAN + 2 * SPAN * (i + 0.5) / n
        L = 2 * SPAN * (R + LIFT) / n
        for j in range(5):
            p, u, f, s = deck(b, (j - 2) * 0.070)
            q, _, _, _ = deck(b + 0.01, (j - 2) * 0.070)
            f = W.unit(q - p)
            w.part = "deck"
            w.plate(p, W.unit(u - f * (u @ f)), f, (36, 9, L * 0.97), W.BLUE if j % 2 == 0 else B)
        for m in (-1, 1):
            p, u, f, s = deck(b, m * 0.187)
            w.part = "rail"
            w.plate(p + u * 37, UP, f, (8, 8, L * 0.93), C)
            if i % 2:
                w.plate(p + u * 17, UP, u, (7, 7, 33), W.BLUE)
    for t in (-1, 1):                                             # two towers, that go up in the middle for a ship, but never today
        b = T0 + t * 0.42
        p, u, f, s = deck(b)
        for m in (-1, 1):
            c = p + s * m * 116 - u * 60
            for h in range(8):
                for j in range(4):
                    o = (f, s, -f, -s)[j]
                    w.part = "tower"
                    w.plate(c + o * 27 + u * (24 + 46 * h), o, u, (46, 8, 44), (W.BLUE, W.BLUE, B)[h % 3])
                    if h % 2 and h < 7:
                        w.part = "pane"
                        w.plate(c + o * 34 + u * (24 + 46 * h), o, u, (13, 5, 25), A)
            for j in range(4):
                o = (f, s, -f, -s)[j]
                w.part = "spire"
                w.plate(c + o * 13 + u * 408, W.unit(o + u * 0.3), W.unit(u - o * 0.3), (31, 7, 66), C)
                w.plate(c + (f * (1 if j < 2 else -1) + s * (1 if j % 2 else -1)) * 29 + u * 396, f, u, (9, 9, 40), A)
        for h in range(2):
            for i in range(4):
                w.part = "tower"
                w.plate(p + s * (i - 1.5) * 42 + u * (205 + 90 * h), f, s, (30, 24, 40), B if h else W.BLUE)
    for m in (-1, 1):                                             # and somewhere to stand and look down at them all
        for i in range(12):
            a = T0 - 0.36 + 0.72 * (i + 0.5) / 12
            q = W.unit(at(a)) * (R + LIFT + 262) + UP * m * 116
            u = W.unit(at(a))
            f = np.cross(UP, u) * -1
            w.part = "walk"
            w.plate(q, u, f, (40, 7, 43), W.BLUE)
            for e in (-1, 1):
                w.plate(q + UP * e * 22 + u * 18, UP, W.unit(f + u * (0.8 if i % 2 else -0.8)), (6, 6, 50), C)
    for i in range(9):                                            # the arches
        b = T0 - 1.12 + 0.28 * i
        for m in (-1, 1):
            p, u, f, s = deck(b, m * 0.11)
            top = np.linalg.norm(p - UP * (p @ UP)) - R
            w.part = "pier"
            if top > 40:
                w.plate(p - u * (top / 2 + 8), f, u, (68, 30, top - 14), W.BLUE)


def wet(e):
    a = math.atan2(e @ S2, e @ S1)
    return math.cos(a - T0) > 0.42 + 0.10 * math.sin(3 * lat(e))


def city(w):
    SEEN.clear()
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        on = abs(lat(e)) < 0.34 and math.cos(a - T0) > math.cos(SPAN + 0.45)
        if wet(e) or math.cos(a - T0) > 0.27 and abs(z) < 0.9 or on or any(e @ q > math.cos(0.185) for q in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, at(T0))
        s = np.cross(e, f)
        c = e * (R + 1)
        H = 2 + (n * 3) % 6
        col = (W.BLUE, B, W.BLUE, A, W.BLUE)[n % 5]
        for h in range(H):
            for j in range(4):
                o = (f, s, -f, -s)[j]
                w.part = "office"
                w.plate(c + o * 31 + e * (24 + 47 * h), o, e, (52, 7, 45), col)
            w.part = "pane"
            w.plate(c + f * 38 + s * 12 * (-1) ** h + e * (24 + 47 * h), f, e, (15, 5, 24), C if col is A else A)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + f * m * 17 + e * (47 * H + 13), W.unit(e + f * m * 0.8), s, (42, 7, 66), C if n % 2 else B)
    for k in range(9):                                            # barges
        d = W.unit(at(T0 + 0.36 * math.sin(2.7 * k)) + UP * (0.95 - 0.24 * k + (0.12 if k > 3 else 0)))
        if abs(lat(d)) < 0.12:
            continue
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 4)
        w.part = "barge"
        for i in range(4):
            for m in (-1, 1):
                w.plate(c + f * (i - 1.5) * 32 + s * m * (21 - 3 * abs(i - 1.5)) + d * 9, W.unit(s * m - d * 0.3), f, (23, 7, 30), C if k % 2 else B)
        w.plate(c + d * 20 + f * 12, d, f, (28, 16, 62), A if k % 3 else W.BLUE)
        w.plate(c + d * 34 - f * 41, d, f, (26, 33, 26), W.BLUE)

    def paint(e, i, h):
        if wet(e):
            return ("river", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        return ("street", (W.BLUE, B, W.BLUE, C)[(i // 2 + h // 2) % 4], abs(lat(e)) > 0.4 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    crowd(w)
    bridge(w)
    city(w)
    core(w)
    air.fill(w, "case", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="clock")
    land.first(w, "other", "kite", "man", "pane", "rail", "spire", "barge", "walk", "tower", "deck", "pier", "office", "roof", "river", "street", "core")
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
    "whole": look(at(T0 - 0.35, 0.72, 1130), at(T0, 0.0, 560), 104, at(T0)),
    "hats": look(at(T0 - 0.62, 0.02, 740), at(T0 + 0.1, 0.0, 640), 104, at(T0 - 0.2)),
    "other": look(at(T0 - 0.24, 0.02, 690), at(T0 + 0.14, 0.0, 670), 104, at(T0)),
    "under": look(at(T0 - 0.72, -0.20, 520), at(T0, 0.0, 540), 104, at(T0 - 0.3)),
    "above": look(at(T0, -0.02, 890), at(T0 + 0.25, 0.0, 560), 104, at(T0 + 1.5)),
    "far": look(at(T0 + 0.7, -0.60, 1130), at(T0 + 0.1, 0.0, 520), 104, at(T0 + 0.4)),
}
PARTS = {"nucleus": "Clocks", "membrane": "Trams", "cytoplasm": ("Commuters", "layers"), "sky": "Forthebirds"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shoebill", "Mass", 4), ("Chelodina", "Time", 4), ("Aix", "Charge", 4), ("Tadpole", "Space", 4), ("Pipa", "Charge", 4))]
HIVES = []
