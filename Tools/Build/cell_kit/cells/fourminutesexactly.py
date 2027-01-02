"""A yellow coach and four horses going through an inn at midnight, and there will be four new horses on it in less than a minute.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fourminutesexactly"
SEED = 4252
NAME = "Outside Passengers Hold On to Your Hats"
DESCRIPTION = "A yellow coach and four horses going through an inn at midnight, and there will be four new horses on it in less than a minute. It has got the post on it, so everything has to get out of the way. Somebody blows a horn a mile off and they run out with the harness. There is soup, but it is too hot, and there is no time, and the inn sells the same soup to the next coach. It is four people inside and eleven on the roof in the snow."
ORIGIN = {
    "maker": "the post, which would not wait",
    "today": "oats, and cold beds",
    "needs": "somebody to blow a horn a mile off",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.22], [0.94, 0.05, 0.33])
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
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def horse(w, c, d, f, k, hue, trim, n, coat=None):
    # going as fast as it can
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "horse"
    for i in range(3):
        w.plate(at(-30 + 27 * i, 0, 60 + (2, 0, 3)[i]), d, f, ((24, 22, 25)[i] * k, (27, 25, 29)[i] * k, 26 * k), hue)
    w.plate(at(50, 0, 80), W.unit(f - d * 0.8), W.unit(d + f * 0.8), (16 * k, 19 * k, 40 * k), hue)
    w.plate(at(73, 0, 95), W.unit(d + f * 0.35), W.unit(f - d * 0.35), (14 * k, 15 * k, 34 * k), hue)
    w.part = "mane"
    w.plate(at(39, 0, 95), W.unit(d - f * 0.9), W.unit(d + f * 0.9), (6 * k, 10 * k, 38 * k), trim)
    w.plate(at(-58, 0, 63), W.unit(d + f * 0.4), W.unit(-f + d * 0.1), (8 * k, 8 * k, 36 * k), trim)
    w.part = "horse"
    a = (0.9, 0.5, -0.7, -1.0) if n % 2 else (-0.8, 1.0, 0.7, -0.5)
    for i, (x, z) in enumerate(((24, 8), (24, -8), (-32, 8), (-32, -8))):
        v = W.unit(-d * math.cos(a[i]) + f * math.sin(a[i]))
        p = at(x, z, 48)
        w.plate(p + v * 13 * k, np.cross(v, s), v, (9 * k, 10 * k, 25 * k), hue)
        g = W.unit(v - f * (0.9 if i < 2 else 0.2) * (1 if a[i] > 0 else 0.5))
        w.plate(p + (v * 26 + g * 12) * k, np.cross(g, s), g, (7 * k, 8 * k, 24 * k), trim)
    if coat is not None:                                          # it is wearing a tent
        w.part = "coat"
        for m in (-1, 1):
            for i in range(3):
                w.plate(at(-31 + 29 * i, m * 18, 49), W.unit(s * m + d * 0.15), f, (43 * k, 6 * k, 27.5 * k), coat if i % 2 == 0 else trim)


def G(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    x = min(1.0, max(0.0, (q - 1.0) / 0.4))
    return R + 2 + x * (26 + 24 * math.sin(5 * d @ F + 4 * d @ S))


def coach(w, d, f, k, y=4.0):
    # everything has to get out of the way
    s = np.cross(d, f)
    c = d * (rise(d) + y)

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * k
    w.part = "wheel"
    for x, r in ((-52, 36), (50, 28)):
        for m in (-1, 1):
            hoop(w, at(x, m * 45, r + 3), s, d, r * k, 11, 9 * k, 7 * k, (C,), 0.0, 0.2)
            for j in range(3):
                g = math.pi * j / 3 + 0.3
                v = d * math.cos(g) + f * math.sin(g)
                w.plate(at(x, m * 45, r + 3), s, v, (6 * k, 6 * k, r * 1.6 * k), C)
    w.part = "coach"
    for m in (-1, 1):
        for x in (-1, 0, 1):
            w.plate(at(x * 30, m * 31, 58), s, f, (36 * k, 8 * k, 28 * k), C if x == 0 else B)
            w.plate(at(x * 30, m * 31, 92), s, f, (29 * k, 7 * k, 28 * k), W.BLUE if x == 0 else B)
        w.plate(at(m * 49, 0, 74), f, s, (64 * k, 8 * k, 56 * k), B)
    for x in (-1, 0, 1):
        w.plate(at(x * 34, 0, 112), d, f, (72 * k, 8 * k, 33 * k), W.BLUE)
    w.plate(at(76, 0, 84), d, f, (56 * k, 9 * k, 38 * k), B)
    w.plate(at(-74, 0, 62), d, f, (54 * k, 34 * k, 38 * k), B)
    w.part = "lamp"
    for m in (-1, 1):
        w.plate(at(58, m * 44, 98), f, d, (16 * k, 15 * k, 22 * k), C)
    for i, (x, z) in enumerate(((80, -14), (80, 15), (24, -18), (24, 18), (-10, -18), (-10, 18), (-42, 0))):
        person(w, at(x, z, 116 if x < 70 else 90), d, turned(d, f if i % 3 else f + s * 0.8), (B, A, W.BLUE, A, B)[i % 5], (C, B, A)[i % 3], (2.6, 0.5) if i == 1 else (1.2, 1.2), 0.62 * k)
    w.part = "horn"
    p = at(-60, 20, 178)
    stick(w, p, p + (f * -18 + d * 62) * k, 7 * k, 7 * k, C)


def team(w, d, f, k, hue, trim, still, n):
    s = np.cross(d, f)
    for x in (0, 1):
        for m in (-1, 1):
            e = W.unit(d * R + f * (170 + 158 * x) * k + s * m * 30 * k)
            horse(w, e * (rise(e) + 4), e, turned(e, f), 0.98 * k, hue, trim, n + x + (m > 0))


def yard(w):
    d = G(-120, 0)
    f = turned(d, F)
    coach(w, d, f, 1.55)
    team(w, d, f, 1.18, C, B, True, 0)
    d = G(140, 168)                                               # there will be four new ones
    f = turned(d, -F)
    for i in range(4):
        e = G(150 - 100 * i, 175 + 8 * (i % 2))
        horse(w, e * (R + 4), e, turned(e, -F), 1.0, A, W.BLUE, i)
        g = G(150 - 100 * i - 78, 205)
        person(w, g * (R + 4), g, turned(g, -S), W.BLUE, B, (1.6, 1.6), 0.85)
    for i, (x, z) in enumerate(((20, -120), (110, -150), (-60, -170), (-210, 130), (-240, -110))):
        g = G(x, z)                                               # it is too hot
        t = turned(g, -F * 0.4 - S * z)
        person(w, g * (R + 4), g, t, (B, A)[i % 2], C, (1.4, 1.4), 0.95)
        w.part = "soup"
        p = g * (R + 62) + t * 40
        hoop(w, p, g, t, 13, 7, 12, 6, (C,), -0.4)
        for j in range(2):
            w.plate(p + g * (18 + 18 * j) + t * 5 * (-1) ** j, t, W.unit(g + np.cross(g, t) * 0.5 * (-1) ** j), (8, 5, 16), W.BLUE)


def inn(w):
    n = 30
    for i in range(n):                                            # all the way round the yard
        a = math.tau * (i + 0.5) / n
        d = spot(a, 0.79)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 3)
        gate = min(abs(a), abs(a - math.tau), abs(a - math.pi)) < 0.14
        size = math.tau * R * math.sin(0.79) / n
        w.part = "inn"
        for h in range(3):
            if gate and h < 2:
                continue
            w.plate(c + d * (30 + 60 * h), f, s, (56, 10, size * 0.95), W.BLUE if h else B)
            if not gate and i % 2 == h % 2:
                w.part = "window"
                w.plate(c + d * (32 + 60 * h) + f * 10, f, d, (24, 7, 32), C)
                w.part = "inn"
        w.part = "rail"
        if not gate:
            for h in (1, 2):
                w.plate(c + f * 34 + d * (2 + 60 * h), d, s, (50, 8, size * 0.88), B)
                w.plate(c + f * 57 + d * (24 + 60 * h), f, s, (9, 7, size * 0.86), A)
            if i % 2 == 0:
                w.plate(c + f * 57 + d * 90, f, d, (10, 10, 176), A)
        w.part = "roof"
        w.plate(c + f * 26 + d * 206, W.unit(d + f * 0.75), s, (74, 10, size * 0.84), W.BLUE)
        w.plate(c - f * 30 + d * 206, W.unit(d - f * 0.75), s, (74, 10, size * 0.98), C if i % 2 == 0 else W.BLUE)
        if i % 5 == 2:
            w.part = "chimney"
            w.plate(c + d * 250, f, d, (26, 26, 52), B)
            w.part = "smoke"
            for j in range(4):
                w.plate(c + d * (294 + 34 * j) + s * (8 * j * j), W.unit(d + s * 0.4), turned(d, f * math.cos(j) + s * math.sin(j)), (24 + 6 * j, 10, 24 + 6 * j), W.BLUE)
    for m in (0, 1):                                              # it is the same as in all of the other towns
        d = spot(math.pi * m, 0.90)
        f = turned(d, -UP)
        s = np.cross(d, f)
        c = d * (R + 3)
        w.part = "sign"
        stick(w, c + d * 118 + s * 92, c + d * 118 + s * 92 + f * 58, 8, 8, B)
        w.plate(c + d * 78 + s * 92 + f * 34, s, d, (46, 9, 58), C)


def road(w):
    for m in (0, 1):
        for i in range(30):                                       # and the inn sells it again
            k = i / 30
            d = spot(math.pi * m + 0.8 * math.sin(3.4 * k), 0.92 + 1.95 * k)
            e = spot(math.pi * m + 0.8 * math.sin(3.4 * (k + 0.01)), 0.92 + 1.95 * (k + 0.01))
            f = turned(d, e - d)
            s = np.cross(d, f)
            w.part = "road"
            w.plate(d * (rise(d) + 7), d, f, (88, 9, 64), W.BLUE)
            for q in (-1, 1):
                w.plate(d * (rise(d) + 14) + s * q * 50, W.unit(d + s * q * 0.4), f, (17, 13, 58), B)
            if i % 6 == 3:
                w.part = "lamp"
                p = W.unit(d * R + s * 76)
                w.plate(p * (rise(p) + 34), f, p, (9, 9, 66), B)
                w.plate(p * (rise(p) + 78), f, p, (20, 18, 24), C)
        k = 0.52
        d = spot(math.pi * m + 0.8 * math.sin(3.4 * k), 0.92 + 1.95 * k)
        e = spot(math.pi * m + 0.8 * math.sin(3.4 * (k + 0.01)), 0.92 + 1.95 * (k + 0.01))
        f = turned(d, (e - d) * (1 if m else -1))
        coach(w, d, f, 0.85, 14.0)
        team(w, d, f, 0.78, (A, C)[m], B, False, m)
    for i in range(60):
        z = 0.30 - 1.26 * (i + 0.5) / 60
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        q = math.acos(z)
        k = (q - 0.92) / 1.95
        if q < 1.2 or min(abs(math.sin((a - math.pi * m - 0.8 * math.sin(3.4 * k)) / 2)) for m in (0, 1)) * 2 * math.sin(q) < 0.30:
            continue
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        w.part = "tree"                                           # there is nothing on it until April
        w.plate(c + d * 40, f, d, (15, 15, 78), B)
        for j in range(6):
            g = math.tau * j / 6 + i
            o = f * math.cos(g) + s * math.sin(g)
            y = 60 + 7 * j
            stick(w, c + d * y, c + d * (y + 36) + o * 34, 8, 8, B)
            if j % 2:
                stick(w, c + d * (y + 36) + o * 34, c + d * (y + 70) + o * 38 + np.cross(d, o) * 14, 6, 6, A)


def snow(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.72:
            return ("cobble", B if (i + h) % 4 == 0 else W.BLUE, False, 0)
        return ("snow", C if (i + 2 * h) % 5 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 1.2, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    yard(w)
    inn(w)
    road(w)
    snow(w)
    core(w)
    air.fill(w, "letter", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "man", "horn", "soup", "lamp", "horse", "mane", "wheel", "coach", "window", "sign", "rail", "inn", "roof", "chimney", "smoke", "road", "tree", "cobble", "snow", "core")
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
    "whole": look(S * 560 + F * 420 + UP * 960, UP * 520, 104, UP),
    "yard": look(G(250, -130) * (R + 150), G(-90, 10) * (R + 80), 104, UP),
    "coach": look(G(-300, 100) * (R + 190), G(80, 0) * (R + 60), 104, UP),
    "above": look(UP * 1080 + F * 40, UP * 480, 104, F),
    "road": look(spot(0.9, 1.55) * (R + 170), spot(0.72, 2.05) * (R + 40), 104, spot(0.8, 1.8)),
    "far": look(-F * 940 - S * 260 + UP * 380, UP * 220, 104, UP),
}
PARTS = {"nucleus": "Horses", "membrane": "Trojanhorse", "cytoplasm": ("Farriery", "layers"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Pineapple", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Charge", 3), ("Litocranius", "Space", 4), ("Cordylus", "Mass", 4), ("Oryx", "Time", 2), ("Myrmeleon", "Charge", 4))]
HIVES = []
