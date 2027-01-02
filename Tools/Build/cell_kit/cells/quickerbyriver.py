"""People going home from the office down the middle of a river, with their suits in a bag.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "quickerbyriver"
SEED = 4274
NAME = "It Is Quicker by River"
DESCRIPTION = "It is hot and it is half past five, so half the city has put its clothes and shoes in a waterproof bag shaped like a fish, jumped in and let the river take it home. They go under the bridges holding on to the bags, in hats, and the trams go over the top full of the people who did not think of it. Fly down the river just over their heads, under all the bridges, and get out where the steps are"
ORIGIN = {
    "maker": "a river that was going that way anyway",
    "today": "a bag with a good knot in it",
    "needs": "somebody to meet you at the steps",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.38])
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


BANK = 40.0
HALF = 0.27


def bend(d):
    t = math.atan2(d @ F, d @ UP)
    return (d @ S) - 0.10 * math.sin(3 * t)


def rise(d):
    return R + 2 if abs(bend(d)) < HALF else R + BANK


def course(t, z, h):
    # along the river, however it bends
    u = UP * math.cos(t) + F * math.sin(t)
    y = 0.10 * math.sin(3 * t) + z / R
    return W.unit(u * math.sqrt(max(0.05, 1 - y * y)) + S * y) * (R + h)


def frame(t, z=0.0):
    d = W.unit(course(t, z, 0))
    f = turned(d, course(t + 0.02, z, 0) - course(t - 0.02, z, 0))
    return d, f, np.cross(d, f)


def bridge(w, t, k, hue):
    d, f, s = frame(t)
    b = R + 2

    def at(x, z, h):
        return d * (b + h) + f * x + s * z
    w.part = "arch"
    n = 11
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        z, h = 132 * math.cos(a), 122 * math.sin(a)
        o = W.unit(s * math.cos(a) + d * math.sin(a))
        for x in (-26, 26):
            w.plate(at(x, z, h - 6), o, np.cross(o, f), (49, 14, 40), hue if (i + (x > 0)) % 4 else W.BLUE)
    w.part = "deck"
    for i in range(7):
        w.plate(at(0, 52 * (i - 3), 136), d, s, (112, 11, 50), W.BLUE)
        for m in (-1, 1):
            w.plate(at(m * 54, 52 * (i - 3), 153), f, s, (24, 7, 48), hue)
    w.part = "pier"
    for m in (-1, 1):
        for x in (-1, 1):
            w.plate(at(x * 44, m * 160, 60), s, d, (30, 32, 138), hue)
            w.plate(at(x * 54, m * 176, 176), f, d, (15, 15, 46), W.BLUE)
            w.plate(at(x * 54, m * 176, 204), d, f, (21, 15, 21), C)
        for j in range(5):                                        # and down to the street
            e = W.unit(d * R + s * m * (205 + 47 * j))
            q = 128 - 19 * j
            w.plate(e * (b + q + 6), W.unit(e + s * m * 0.45), W.unit(s * m - e * 0.45), (104, 11, 52), W.BLUE)
    if k:                                                         # with the ones who did not think of it
        w.part = "tram"
        for i in range(2):
            z = 58 * (2 * i - 1) + 12
            w.plate(at(0, z, 154), d, s, (46, 18, 108), C)
            w.plate(at(0, z, 196), d, s, (50, 9, 108), C)
            for j in range(4):
                for m in (-1, 1):
                    w.plate(at(m * 21, z + 34 * j - 51, 176), f, d, (8, 6, 32), C)
            for j in range(3):
                w.plate(at(0, z + 34 * j - 34, 178), s, d, (15, 15, 25), (A, B, W.BLUE)[(i + j) % 3])


def swimmer(w, t, z, i, k=1.0):
    d, f, s = frame(t, z)
    c = d * (R + 8)
    w.part = "head"
    w.plate(c + d * 16 * k + f * 2, d, f, (17 * k, 19 * k, 17 * k), C)
    w.part = "cap"
    w.plate(c + d * 28 * k + f * 2, d, f, ((33 if i % 3 == 0 else 19) * k, 6 * k, (33 if i % 3 == 0 else 19) * k), (B, C, W.BLUE)[i % 3])
    w.part = "arm"
    for m in (-1, 1):
        stick(w, c + (s * m * 14 + d * 3) * k, c + (s * m * 11 + f * 34 + d * 9) * k, 7 * k, 7 * k, C)
    w.part = "bag"                                                # a suit, two shoes, and a sandwich
    e = c + (f * 60 + d * 13) * k
    hue = (B, C)[i % 2]
    w.plate(e, d, f, (25 * k, 23 * k, 44 * k), hue)
    w.plate(e + f * 29 * k, d, f, (15 * k, 15 * k, 15 * k), hue)
    w.plate(e - f * 27 * k + d * 4 * k, s, W.unit(d + f * 0.2), (15 * k, 6 * k, 30 * k), W.BLUE)
    w.plate(e + d * 17 * k, s, f, (12 * k, 5 * k, 22 * k), W.BLUE)
    for m in (-1, 1):
        w.plate(e + (f * 19 + s * m * 14 + d * 4) * k, s, f, (6 * k, 5 * k, 6 * k), W.BLUE)


SPANS = (0.55, 1.62, 2.75, 3.85, 4.95)


def swim(w):
    for j, t in enumerate(SPANS):
        bridge(w, t, j != 2, B if j % 2 == 0 else W.BLUE)
    n = 0
    for i in range(104):
        t = math.tau * i / 104
        z = 92 * math.sin(2.399963 * i)
        if i % 2 and (0.9 < t < 5.6):
            continue
        n += 1
        swimmer(w, t, z, n, 1.12)


def quays(w):
    n = 74
    w.part = "quay"
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        for m in (-1, 1):
            if m > 0 and i % 12 in (0, 1):                        # this is where you get out
                d, f, s = frame(t, 118)
                for j in range(3):
                    w.plate(course(t, 110 + 13 * j, 10 + 12 * j), d, f, (17, 11, 39), C)
                if i % 12 == 0:
                    e, g, q = frame(t + 0.03, 172)
                    person(w, e * (R + BANK + 2), e, -q, C, W.BLUE, (2.4, 2.4), 0.9)
                    e, g, q = frame(t - 0.05, 176)
                    person(w, e * (R + BANK + 2), e, -q, W.BLUE, B, (0.6, 0.6), 0.9)
                    w.part = "bag"
                    w.plate(e * (R + BANK + 14) - q * 34, e, g, (22, 20, 38), B)
                w.part = "quay"
                continue
            d, f, s = frame(t, m * 131)
            w.plate(course(t, m * 131, 22), s, f, (44, 13, math.tau * R / n * 0.93), W.BLUE if i % 3 else C)


def city(w):
    made = [W.unit(course(t, z, 0)) for t in SPANS for z in (-330, -250, 250, 330)]
    n = 0
    for i in range(520):
        z = 0.985 - 1.97 * (i + 0.5) / 520
        d = spot(2.399963 * i, math.acos(z))
        y = bend(d)
        if abs(y) < HALF + 0.17 or any(d @ e > 0.970 for e in made):
            continue
        made.append(d)
        n += 1
        f = turned(d, -S * math.copysign(1, y))
        s = np.cross(d, f)
        c = d * (R + BANK)
        tall = 2 + n % 3
        hue = (B, W.BLUE, B, C)[n % 4]
        if n % 11 == 5:                                           # it says half past five
            w.part = "clock"
            for m in (-1, 1):
                w.plate(c + d * 182 + f * m * 27, f, d, (42, 6, 42), C)
                w.plate(c + d * 176 + f * m * 32, f, d, (6, 5, 17), A)
                w.plate(c + d * 176 + f * m * 32 + s * 8, f, W.unit(s - d * 0.7), (5, 5, 15), A)
            w.part = "tower"
            for h in range(4):
                w.plate(c + d * (25 + 51 * h), d, f, (47, 49, 47), W.BLUE if h % 2 else B)
            w.plate(c + d * 222, d, W.unit(f + s), (43, 38, 43), A)
            w.plate(c + d * 262, d, W.unit(f + s), (18, 40, 18), A)
            continue
        if n % 7 == 3:
            w.part = "tree"
            stick(w, c, c + d * 44, 11, 11, W.BLUE)
            hoop(w, c + d * 62, d, f, 28, 7, 34, 9, (A,), 0.3)
            w.plate(c + d * 88, d, f, (34, 16, 34), A)
            continue
        w.part = "window"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * 33 + s * m * 17 + d * (22 + 40 * h), f, d, (15, 6, 24), A if (n + h + m) % 3 else C)
        w.part = "house"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * m * 27 + d * (20 + 40 * h), f, s, (38, 8, 76), hue)
                w.plate(c + s * m * 38 + d * (20 + 40 * h), s, f, (38, 8, 45), hue)
        w.part = "roof"
        q = 40 * tall
        for m in (-1, 1):
            w.plate(c + f * m * 17 + d * (q + 17), W.unit(d + f * m * 1.0), s, (50, 8, 86), C if n % 2 else W.BLUE)


def land_(w):
    def paint(d, i, h):
        y = abs(bend(d))
        if y < HALF:
            return ("river", A, False, 0)
        if y < HALF + 0.05:
            return None
        return ("street", W.BLUE if (i + h) % 4 else B, (i + 2 * h) % 2 == 0 and y > 0.6, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    swim(w)
    quays(w)
    city(w)
    land_(w)
    core(w)
    air.fill(w, "hat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "clock", "window", "cap", "head", "arm", "bag", "hat", "man", "tram", "arch", "quay", "deck", "pier", "tower", "roof", "house", "tree", "river", "street", "core")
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
    "whole": look(S * 640 - F * 420 + UP * 880, UP * 380, 104, UP),
    "river": look(course(-0.35, 0, 74), course(0.4, 0, 52), 104, course(-0.2, 0, 0)),
    "under": look(course(0.22, -20, 96), course(1.0, 0, 30), 104, course(0.4, 0, 0)),
    "above": look(course(-0.25, 60, 330), course(0.4, 0, 60), 104, course(0.0, 0, 0)),
    "steps": look(course(1.05, -80, 150), course(1.45, 90, 50), 104, course(1.2, 0, 0)),
    "far": look(-F * 820 + S * 460 + UP * 560, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Luggage", "membrane": "Fishbones", "cytoplasm": ("Commuters", "streams"), "sky": "Nearlythrough"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Catfish", "Charge", 4), ("Carassius", "Space", 4), ("Anhinga", "Time", 4), ("Matamata", "Mass", 4), ("Hydrochoerus", "Mass", 4))]
HIVES = []
