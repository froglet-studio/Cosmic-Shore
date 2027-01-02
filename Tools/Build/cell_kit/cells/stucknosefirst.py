"""Ten very long cars, stuck nose first in a row in a wheat field beside a road, with their tails in the air.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stucknosefirst"
SEED = 4395
NAME = "He Said They Were Planted"
DESCRIPTION = "They are all pointing down at the same slant, and a farmer let them do it, for a joke, and it was fifty years ago. People come from the other side of the world with a can of paint. They have been painted so many times that the paint is thicker than the car. If you look along them from the first one to the last one you can see the fins go up, and then you can see them come down again."
ORIGIN = {
    "maker": "three people who had been told that they could do what they liked with it",
    "today": "ten cars and a farmer",
    "needs": "fifty years of paint",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


GAP = 96.0


def rise(d):
    x, z = flat(d)
    return R + 10 + (0 if abs(z) < 130 else 8 * smooth(130, 200, abs(z)))


def car(w, k):
    x = GAP * (k - 4.5)
    d, f, s = axes(x, 0)
    v = W.unit(d * math.sin(1.0) - f * math.cos(1.0))             # this is the way to the tail
    t = W.unit(f - v * (f @ v))                                   # and this is the roof
    t = -t
    c = d * (rise(d) + 6)
    K = 1.0
    P = lambda a, y, b=0.0: c + (v * a + t * y + s * b) * K
    mine = (C, A)[k % 2]                                          # whoever was here last
    paint = lambda i: mine if (i * 7 + k * 3 + i // 3) % 5 else W.BLUE
    n = 0
    w.part = "body"
    for i in range(7):
        a = 4 + 34 * i
        for g in (-1, 1):
            n += 1
            w.plate(P(a, 0, 45 * g), s, v, (34, 7, 32), paint(n))
        n += 1
        w.plate(P(a, -17), t, v, (82, 6, 32), paint(n))
        if i < 2 or i > 4:
            n += 1
            w.plate(P(a, 18), t, v, (82, 6, 32), paint(n))
    w.plate(P(224, 0), v, s, (30, 7, 82), paint(5))
    w.part = "cabin"
    for g in (-1, 1):
        for a in (72, 106, 142):
            w.plate(P(a, 32, 37 * g), W.unit(s * g + t * 0.3), t, (6, 6, 30), W.BLUE)
    w.plate(P(107, 49), t, v, (68, 5, 76), paint(2))
    w.plate(P(62, 34), W.unit(t - v * 1.1), s, (34, 4, 68), W.BLUE)
    w.plate(P(154, 34), W.unit(t + v * 1.1), s, (34, 4, 68), W.BLUE)
    w.part = "fin"                                                # they get bigger, and then they get smaller
    high = (8, 11, 15, 20, 28, 40, 46, 30, 20, 13)[k]
    for g in (-1, 1):
        w.plate(P(204 - high * 0.25, 20 + high / 2, 42 * g), s, W.unit(v + t * high / 62), (high, 5, 62), paint(1))
        w.part = "light"
        w.plate(P(231, 18 + high * 0.55, 42 * g), v, t, (9, 14, 11), A if k % 2 == 0 else C)
        w.part = "fin"
    w.part = "bumper"
    w.plate(P(234, -13), v, s, (10, 9, 92), W.BLUE)
    w.part = "wheel"
    for a in (48, 178):
        for g in (-1, 1):
            hoop(w, P(a, -19, 52 * g), s, v, 17, 9, 11, 7, (B,))
            w.plate(P(a, -19, 53 * g), s, v, (13, 6, 13), W.BLUE)


def row(w):
    for k in range(10):
        car(w, k)


def painters(w):
    n = 0
    for k in range(20):
        g = 1 if k % 2 else -1
        x = GAP * (k // 2 - 4.5) - 34 + 9 * math.sin(3 * k)
        if k % 7 == 5:
            continue
        n += 1
        d, f, s = axes(x, g * (96 + 9 * math.sin(2 * k)))
        c = d * (rise(d) + 5)
        hue = (A, C, B)[n % 3]
        person(w, c, d, -s * g, (W.BLUE, hue)[n % 2], hue, (1.7, 0.5), 0.86)
        w.part = "spray"                                          # everybody has got a can
        o = c + d * 62 - s * g * 34 + f * 17 * g
        w.plate(o, s, d, (9, 9, 17), hue)
        for m in range(4):
            r = 4 + 3.2 * m
            hoop(w, o - s * g * (8 + 6 * m) + d * 9, -s * g, d, r, 5, 6, 3, (hue,), off=0.5 * (m % 2))
    w.part = "can"
    for k in range(46):
        q = 2.4 * k
        d, f, s = axes(470 * math.sin(1.7 * k), (62 + 5 * (k % 9)) * (1 if k % 2 else -1))
        w.plate(d * (rise(d) + 11), d if k % 3 else f, W.unit(f * math.cos(q) + s * math.sin(q)), (9, 9, 16), (A, B, C, W.BLUE)[k % 4])
    for k in range(5):                                            # and it does look good from here
        d, f, s = axes(-620 + 30 * k, 34 * (k - 2))
        person(w, d * (rise(d) + 5), d, f, (A, B, C)[k % 3], W.BLUE, (0.4, 2.2) if k % 2 else (1.5, 1.5), 0.8)


def road(w):
    for k in range(48):
        x = math.tau * (R + 40) * k / 48
        d, f, s = axes(x, 268)
        w.part = "stripe"
        w.plate(d * (R + 25), d, f, (6, 4, 34), C)
        w.part = "road"
        for g in (-1, 1):
            w.plate(d * (R + 22) + s * 27 * g, d, f, (46, 6, math.tau * R * math.cos(268 / (R + 40)) / 48 * 1.0), W.BLUE)
        w.part = "post"
        if k % 2 == 0:
            for z in (206, 334):
                e, f2, s2 = axes(x, z)
                stick(w, e * (R + 18), e * (R + 62), 6, 6, B)
        if k % 6 == 1:
            g = 1 if k % 4 == 1 else -1
            c = d * (R + 27) + s * 27 * g
            hue = (B, A)[(k // 6) % 2]
            w.part = "traffic"
            w.plate(c + d * 14, d, f, (29, 15, 66), hue)
            w.plate(c + d * 29, d, f, (25, 14, 34), W.BLUE)
            for a in (-1, 1):
                for b in (-1, 1):
                    w.plate(c + d * 5 + f * 20 * a + s * 16 * b, s, f, (12, 5, 12), C)


def farm(w):
    def clear(d, x, z):
        return abs(z) < 134 or 190 < z < 350

    def put(k, d, x, z):
        f = turned(d, F)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 37 == 9:                                           # he comes out to look at them, in the evening
            home(w, d, f, W.BLUE, B, 1.0, 1, C)
            w.part = "silo"
            for h in range(3):
                hoop(w, c + s * 92 + d * (20 + 36 * h), d, f, 23, 9, 34, 6, (B, W.BLUE))
            hoop(w, c + s * 92 + d * 122, d, f, 14, 7, 21, 5, (C,), tilt=0.9)
            return
        hue = C if z > 0 else A
        w.part = "stalk"
        for m in range(4):
            v = W.unit(d + f * 0.22 * math.sin(k + m) + s * 0.2 * math.cos(2 * k + m))
            o = c + f * 13 * (m - 1.5) + s * 11 * math.sin(3 * m)
            w.plate(o + v * 24, f, v, (4.5, 4.5, 46), hue)
            w.part = "ear"
            w.plate(o + v * 58, f, v, (9, 8, 23), C)
            w.part = "stalk"
    spread(w, 420, clear, put)


def field(w):
    def paint(d, i, h):
        x, z = flat(d)
        if abs(z) < 134:                                          # they have walked it flat
            return ("land", B if (i + h) % 5 else W.BLUE, False, 0)
        if z > 0:
            return ("land", C, (i + h) % 2 == 0 and z > 350, 0)
        return ("land", A if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    row(w)
    painters(w)
    road(w)
    farm(w)
    field(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    row(w)
    painters(w)
    road(w)
    farm(w)
    field(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "hat", "arm", "man", "spray", "can", "light", "fin", "bumper", "wheel", "cabin", "body", "stripe", "traffic", "post", "road", "ear", "stalk", "silo", "window", "roof", "house", "land", "core", "core")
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
    "whole": look(F * 520 - S * 960 + UP * 900, UP * 540, 104, UP),
    "along": look(at(-640, -190, 230), at(-190, 0, 140), 104, axes(-420, 0)[0]),
    "fins": look(at(300, -330, 250), at(60, 0, 130), 104, axes(180, -100)[0]),
    "between": look(at(-4, -176, 60), at(0, 40, 130), 104, UP),
    "road": look(at(260, 330, 110), at(60, 0, 100), 104, axes(160, 200)[0]),
    "far": look(-F * 860 + S * 760 + UP * 640, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Withastraw", "cytoplasm": ("Ploughing", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "OakSprig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Mass", 4), ("SwordBill", "Space", 4), ("Panorpa", "Charge", 4), ("MoleCricket", "Time", 4), ("StagBeetle", "Mass", 4))]
HIVES = []
