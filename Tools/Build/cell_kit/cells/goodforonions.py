"""A country with a hundred and seventy thousand small round concrete forts in it, and nobody ever came.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "goodforonions"
SEED = 4270
NAME = "They Were Expecting Somebody"
DESCRIPTION = "A country with a hundred and seventy thousand small round concrete forts in it, and nobody ever came. There is one for every four people. They are in the gardens and in the vineyards and all along the beach, and there is one in the middle of the football pitch and they play round it. The man who drew them said that they were very strong, so they put him inside one and shot at it, and he was fine, and he was rather cross. You cannot get rid of them. They are good for onions. One of them is a cafe, and one has a cow in it."
ORIGIN = {
    "maker": "somebody who was worried",
    "today": "concrete, and a very steady hand",
    "needs": "nobody, and they did not come",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.30], [0.90, 0.18, 0.40])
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


def rise(d):
    return R + 3 + 15 * (1 + math.sin(4 * d @ F + 5 * d @ S)) * min(1.0, max(0.0, (math.acos(max(-1.0, min(1.0, d @ UP))) - 0.9) * 3))


def fort(w, c, d, f, r, hue, rings=4, n=10, gap=False):
    s = np.cross(d, f)
    w.part = "slit"
    if r < 60:
        w.plate(c + d * r * 0.52 + f * r * 1.0, W.unit(f + d * 0.4), s, (r * 0.24, 8, r * 0.9), W.BLUE)
    w.part = "fort"
    for h in range(rings):
        q = math.pi / 2 * (h + 0.5) / rings
        m = max(4, int(round(n * math.cos(q) + 1)))
        for j in range(m):
            a = math.tau * (j + 0.5) / m
            if gap and math.cos(a) > 0.55 and h < rings * 0.62:
                continue
            if r < 60 and h == 1 and math.cos(a) > 0.80:
                continue
            o = (f * math.cos(a) + s * math.sin(a)) * math.cos(q) + d * math.sin(q)
            v = -f * math.sin(a) + s * math.cos(a)
            w.plate(c + o * r, o, v, (math.pi / 2 * r / rings * 0.94, r * (0.16 if r < 60 else 0.09), math.tau * r * math.cos(q) / m * 0.92), hue if (h + j) % 7 else W.BLUE)
    w.part = "knob"
    w.plate(c + d * r * 1.06, d, f, (r * 0.24, r * 0.16, r * 0.24), W.BLUE)


def cafe(w):
    # and one has a cow in it
    d = UP
    f = turned(d, F + S * 0.4)
    s = np.cross(d, f)
    c = d * (R + 2)
    fort(w, c, d, f, 235, C, 8, 26, True)
    k = 1.7
    p = c + d * 6 - f * 20 + s * 40
    g = W.unit(f - s * 0.7)
    e = np.cross(d, g)
    w.part = "cow"
    for x in (-34, 0, 34):
        w.plate(p + (g * x + d * 60) * k, d, g, (43 * k, 41 * k, 32 * k), B if x else W.BLUE)
    w.plate(p + (g * 68 + d * 82) * k, W.unit(d + g * 0.4), W.unit(g - d * 0.4), (23 * k, 21 * k, 35 * k), B)
    for m in (-1, 1):
        stick(w, p + (g * 57 + e * m * 13 + d * 96) * k, p + (g * 60 + e * m * 31 + d * 116) * k, 6 * k, 6 * k, W.BLUE)
        w.plate(p + (g * 56 + e * m * 21 + d * 86) * k, d, e, (12 * k, 5 * k, 17 * k), B)
        for x in (-36, 34):
            w.plate(p + (g * x + e * m * 13 + d * 19) * k, g, d, (12 * k, 12 * k, 35 * k), W.BLUE)
    for i, (x, z) in enumerate(((330, 60), (345, -70), (290, 190))):
        q = W.unit(d * R + f * x + s * z)
        w.part = "table"
        t = turned(q, f)
        w.plate(q * (rise(q) + 48), q, t, (62, 8, 62), A)
        w.plate(q * (rise(q) + 24), t, q, (10, 10, 42), W.BLUE)
        for m in (-1, 1):
            u = W.unit(q * R + t * m * 58)
            person(w, u * (rise(u) + 3), u, turned(u, -t * m), (B, A)[m > 0], C, (1.3, 1.3), 0.8)


def pitch(w):
    # and they play round it
    c0 = spot(2.7, 1.02)
    f = turned(c0, UP)
    s = np.cross(c0, f)
    fort(w, c0 * (R + 3), c0, f, 46, C)
    for i in range(20):
        a = math.tau * i / 20
        e = W.unit(c0 * R + f * 178 * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)) + s * 118 * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)))
        w.part = "line"
        w.plate(e * (rise(e) + 7), e, turned(e, -f * math.sin(a) + s * math.cos(a)), (10, 6, 30), W.BLUE)
    for m in (-1, 1):
        e = W.unit(c0 * R + f * m * 176)
        w.part = "goal"
        for g in (-1, 1):
            w.plate(e * (rise(e) + 36) + s * g * 42, f, e, (8, 8, 68), A)
        w.plate(e * (rise(e) + 72), e, s, (8, 8, 92), A)
    for i in range(14):
        a = 2.4 * i
        r = 70 + 90 * ((i * 0.618) % 1.0)
        e = W.unit(c0 * R + f * r * math.cos(a) + s * 0.62 * r * math.sin(a))
        g = turned(e, c0 - e + f * 0.1)
        person(w, e * (rise(e) + 3), e, g, (A, B)[i % 2], (B, A)[i % 2], (1.8, 0.3), 0.68)
    e = W.unit(c0 * R + f * 95 + s * 20)
    w.part = "goal"
    w.plate(e * (rise(e) + 78), e, f, (18, 18, 18), W.BLUE)


def country(w):
    made = [UP, spot(2.7, 1.02)]
    n = 0
    for i in range(300):
        z = 0.86 - 1.82 * (i + 0.5) / 300
        a = 2.399963 * i
        d = spot(a, math.acos(max(-1.0, min(1.0, z))))
        if d @ UP > 0.70 or d @ made[1] > 0.89 or any(d @ e > 0.973 for e in made[2:]):
            continue
        made.append(d)
        n += 1
        f = turned(d, F * math.cos(2.4 * n) + S * math.sin(2.4 * n) + UP * 0.15)
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        k = n % 7
        if k in (0, 1, 3, 5):
            fort(w, c, d, f, 38 + 6 * (n % 3), C)
            if k == 3:                                            # they are good for onions
                for j in range(9):
                    w.part = "onion"
                    b = math.tau * j / 9
                    o = f * math.cos(b) + s * math.sin(b)
                    w.plate(c + o * 66 + d * 13, W.unit(d + o * 0.3), o, (19, 17, 19), B)
                    w.plate(c + o * 66 + d * 32, o, W.unit(d + s * 0.3 * math.sin(j)), (6, 5, 22), A)
        elif k == 2:
            w.part = "house"
            for m in (-1, 1):
                w.plate(c + f * m * 30 + d * 28, f, s, (54, 8, 82), W.BLUE)
                w.plate(c + s * m * 44 + d * 28, s, f, (54, 8, 50), W.BLUE)
                w.plate(c + f * m * 21 + d * 70, W.unit(d + f * m * 0.8), s, (54, 9, 100), B)
        elif k == 4:
            w.part = "vine"
            for g in (-1, 0, 1):
                w.plate(c + f * 36 * g + d * 18, f, s, (26, 12, 92), A)
        else:
            person(w, c + s * 30 + d * 2, d, f, (A, B)[n % 2], C, (0.5, 0.5), 0.85)
            w.part = "washing"                                    # one at each end of the line
            for m in (-1, 1):
                w.plate(c - f * 34 + s * m * 62 + d * 40, f, d, (8, 8, 78), W.BLUE)
            for j in range(4):
                w.plate(c - f * 34 + s * (29 * j - 43) + d * 56, f, d, (23, 5, 34), (A, W.BLUE, B, A)[j])


def fields(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S, d @ F)
        if d @ spot(2.7, 1.02) > 0.915:
            return ("pitch", A, False, 0)
        k = math.floor(3 * a + 0.5 * math.sin(3 * q)) + math.floor(4 * q)
        return ("field", (W.BLUE, A, W.BLUE, B)[k % 4] if q > 0.8 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 1.0, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cafe(w)
    pitch(w)
    country(w)
    fields(w)
    core(w)
    air.fill(w, "mushroom", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "hat", "table", "cow", "goal", "line", "onion", "slit", "knob", "man", "washing", "vine", "house", "fort", "pitch", "field", "core")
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
    "whole": look(F * 660 + S * 520 + UP * 900, UP * 500, 104, UP),
    "cow": look(UP * 610 + W.unit(F + S * 0.4) * 420, UP * 570, 104, UP),
    "inside": look(UP * 520 - W.unit(F + S * 0.4) * 130 - S * 90, UP * 580 + W.unit(F + S * 0.4) * 180, 104, UP),
    "pitch": look(spot(2.7, 0.62) * (R + 270), spot(2.7, 1.05) * (R + 20), 104, UP),
    "country": look(spot(0.8, 1.35) * (R + 160), spot(1.4, 1.5) * (R + 40), 104, spot(1.0, 1.4)),
    "far": look(-F * 900 + S * 480 + UP * 360, UP * 180, 104, UP),
}
PARTS = {"nucleus": "Caps", "membrane": "Allotments", "cytoplasm": ("Meadow", "layers"), "sky": "Longgrass"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spirobranchus", "Space", 4), ("Alucita", "Charge", 4), ("Amblyrhynchus", "Time", 4), ("Panorpa", "Mass", 4), ("Chelmon", "Space", 4))]
HIVES = []
