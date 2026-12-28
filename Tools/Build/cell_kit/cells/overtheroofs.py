"""A storm has whipped the sea into foam, and it has come up the street as deep as a house.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "overtheroofs"
SEED = 4193
NAME = "Has Anybody Seen the Dog"
DESCRIPTION = "There is not any water in it. It is only the top of the sea, that has been whipped, like the white of an egg, and then the wind picked it up and put it in the town. It was up to the ankles at breakfast. It was over the cars by eleven. There is a man in his front garden with only his hat showing, and the postman has gone in at one end of the street and nobody knows where he is going to come out. It weighs nothing at all. It smells of seaweed. The children have been sent to school, and they have not gone. The dog went in after a ball, and there is a sort of tunnel, and it goes round the bus stop twice. Follow the tunnel that the dog made, burst out through the top, and look for a tail."
ORIGIN = {
    "maker": "a storm that would not stop whisking",
    "today": "only the top of the sea",
    "needs": "somebody who can see a tail",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.03, 0.39])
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


SEA = math.pi                                                      # it lives round the back
WIDE = 0.33


def off(b):
    return (b + math.pi) % math.tau - math.pi


def bearing(e):
    return math.atan2(e @ np.cross(UP, at(0.0)), e @ at(0.0))


def deep(b, y):
    """how high it has got"""
    q = off(b)
    h = 152 + 62 * math.exp(-(q / 0.32) ** 2) + 17 * math.sin(7 * q + 9 * y) + 13 * math.sin(11 * q - 14 * y)
    return h * smooth(2.25, 1.75, abs(q)) if abs(q) > 1.75 else h


def tunnel():
    """the way the dog went"""
    got = []
    for i in range(46):
        q = -1.95 + 1.95 * i / 46
        got.append((q, -0.16 + 0.12 * math.sin(3.2 * q) * smooth(0.0, -0.4, q), 50 + 9 * math.sin(4 * q)))
    for i in range(52):                                           # twice round the bus stop
        t = 2 * math.tau * i / 52
        got.append((0.16 * math.sin(t), -0.16 * math.cos(t), 50 + 172 * i / 52))
    for i in range(6):
        got.append((0.045 * i, -0.16 + 0.004 * i * i, 222 + 9 * i))
    return [at(q, y) * (R + h) for q, y, h in got]


def smoothstep(a, b, x):
    return smooth(a, b, x)


def dog(w):
    p = tunnel()
    for i in range(1, len(p) - 1):
        v = W.unit(p[i + 1] - p[i - 1])
        if i > 100:
            break
        w.part = "tunnel"
        ref = W.unit(p[i])
        L = np.linalg.norm(p[i + 1] - p[i - 1]) / 2
        hoop(w, p[i], v, ref, 38, 7, L * 0.95, 7, (A, W.BLUE) if i % 6 == 0 else (W.BLUE,), 0.0, 0.5 * (i % 2))
    v = W.unit(p[-1] - p[-2])
    u = W.unit(p[-1] - v * (p[-1] @ v))
    s = np.cross(u, v)
    c = p[-1] + v * 34                                            # there he is
    w.part = "dog"
    hoop(w, c, v, u, 17, 6, 40, 9, (C,))
    hoop(w, c + v * 41, v, u, 19, 6, 36, 9, (C,))
    w.plate(c + v * 72 + u * 24, v, u, (32, 28, 32), C)
    w.plate(c + v * 98 + u * 17, v, u, (18, 22, 17), W.BLUE)
    w.plate(c + v * 112 + u * 22, v, u, (9, 7, 9), B)
    for m in (-1, 1):
        w.plate(c + v * 66 + u * 22 + s * m * 21, s, u, (17, 7, 34), B)
        w.plate(c + v * 90 + u * 35 + s * m * 9, v, u, (8, 6, 8), W.BLUE)
        w.plate(c + v * 52 - u * 30 + s * m * 12, v, u, (11, 11, 30), C)
        w.plate(c - v * 10 - u * 30 + s * m * 12, v, u, (11, 11, 30), C)
    for i in range(3):
        w.plate(c - v * (26 + 6 * i) + u * (20 + 19 * i), v, u, (10, 10, 18), C)


def foam(w):
    nb, ny = 88, 11
    for i in range(nb):
        q = -2.2 + 4.4 * (i + 0.5) / nb
        for j in range(ny):
            y = -WIDE + 2 * WIDE * (j + 0.5 + 0.5 * (i % 2) - 0.25) / ny
            h = deep(q, y)
            if h < 26 or (i * 7 + j * 5) % 13 == 0:
                continue
            if any(np.linalg.norm(at(q, y) * (R + h) - z) < 47 for z in TOPS):
                continue
            e = 0.02
            d = at(q, y)
            a = W.unit(at(q + e, y) - at(q - e, y))
            b = np.cross(d, a)
            gs = (deep(q + e, y) - deep(q - e, y)) / (2 * e * (R + h))
            y2 = y + (e if b @ UP > 0 else -e)
            y3 = y - (e if b @ UP > 0 else -e)
            gv = (deep(q, y2) - deep(q, y3)) / (2 * e * (R + h))
            u = W.unit(d - a * gs - b * gv + 0.16 * a * math.sin(3 * i + j) + 0.16 * b * math.cos(2 * j + i))
            w.part = "foam"
            w.plate(d * (R + h), u, W.unit(a - u * (a @ u)), (36, 11, 30), W.BLUE)
            if (i + 2 * j) % 5 == 0:
                w.sow(d * (R + h + 9), d, W.BED)
    for k in range(66):                                           # and bubbles, that have not made up their minds
        q = -2.0 + 4.0 * ((k * 0.618) % 1.0)
        y = -0.27 + 0.54 * ((k * 0.414) % 1.0)
        d = at(q, y)
        r = 11 + 12 * ((k * 0.317) % 1.0)
        c = d * (R + deep(q, y) + 22 + 42 * ((k * 0.733) % 1.0))
        if min(np.linalg.norm(c - z) for z in TOPS) < 80:
            continue
        w.part = "bubble"
        hoop(w, c, W.unit(d + turned(d, UP) * 0.5), turned(d, UP), r, 6, 12, 5, (A if k % 3 == 0 else W.BLUE,))


TOPS = []


def street(w):
    n = 30
    for i in range(n):                                            # the houses that it is up to the bedrooms of
        q = -2.02 + 4.04 * i / (n - 1)
        for m in (-1, 1):
            p, u, f, s = seat(q, m * (WIDE + 0.13), 1)
            o = W.unit(at(q, 0.0) - u * (at(q, 0.0) @ u))         # towards the street
            t = np.cross(u, o)
            for h in range(3):
                w.part = "house"
                w.plate(p + o * 32 + u * (28 + 54 * h) + t * 23, o, u, (17, 9, 50), B)
                w.plate(p + o * 32 + u * (28 + 54 * h) - t * 23, o, u, (17, 9, 50), B)
                w.plate(p + o * 30 + u * (28 + 54 * h), o, u, (24, 5, 32), W.BLUE if h or i % 3 else A)
                w.plate(p + o * 32 + u * (50 + 54 * h), o, t, (9, 9, 24), B)
                for z in (-1, 1):
                    w.plate(p + t * z * 32 + u * (28 + 54 * h) - o * 6, t, u, (58, 6, 50), B if (i + h) % 2 else W.BLUE)
                w.plate(p - o * 38 + u * (28 + 54 * h), o, u, (56, 7, 50), B)
            w.part = "roof"
            for z in (-1, 1):
                w.plate(p + o * z * 24 + u * 188, W.unit(u + o * z * 0.95), t, (66, 8, 64), C)
            w.part = "chimney"
            w.plate(p + t * 24 + u * 226, o, u, (15, 15, 40), W.BLUE)
            if i % 4 == 1:                                        # out of the window
                w.part = "man"
                e = p + o * 44 + u * 140
                w.plate(e, o, u, (20, 12, 22), A)
                w.plate(e + u * 22, o, u, (13, 13, 15), W.BLUE)
                w.plate(e + o * 20 + t * 8, t, o, (6, 6, 28), W.BLUE)
    p, u, f, s = seat(0.0, 0.0, 1)                                # the bus stop. There is no bus
    w.part = "stop"
    for h in range(7):
        w.plate(p + u * (22 + 42 * h), f, u, (9, 9, 40), C)
    hoop(w, p + u * 326, f, u, 21, 8, 9, 14, (C,))
    w.plate(p + u * 326, f, u, (14, 7, 28), A)
    for m in (-1, 1):
        person(w, p + s * m * 26 + u * 2, u, f, (A, B)[m > 0], C, (0.3, 0.3), 0.7)
    for k, (q, y) in enumerate(((-0.55, 0.12), (-0.72, 0.02), (-0.9, 0.17), (0.62, -0.10), (0.8, 0.12), (0.98, -0.02), (1.15, 0.16), (-1.15, -0.1), (1.35, -0.15))):    # they have not gone to school
        d = at(q, y)
        person(w, d * (R + deep(q, y) + (26 if k % 2 else 0)), d, turned(d, at(q + 0.3 * (-1) ** k, y)), (A, C, B)[k % 3], (C, A, A)[k % 3], (2.5, 2.5), 0.62)
    for q, y in ((0.42, 0.05), (-1.4, 0.12), (1.6, 0.02)):        # only his hat
        d = at(q, y)
        f = turned(d, UP)
        w.part = "man"
        hoop(w, d * (R + deep(q, y) + 12), d, f, 24, 8, 17, 6, (C,), 30.0)
        hoop(w, d * (R + deep(q, y) + 28), d, f, 13, 6, 26, 6, (C,))
        w.plate(d * (R + deep(q, y) + 43), d, f, (18, 6, 18), C)


def waves(q, y):
    k = smooth(0.85, 0.55, abs(off(q - SEA)))
    return k * (46 + 40 * math.sin(9 * off(q - SEA) + 1.2 * math.sin(3 * y)) * math.cos(y))


def smooth2(q):
    return smooth(0.95, 0.70, abs(off(q - SEA)))


def coast(w):
    def paint(e, i, h):
        q, y = bearing(e), lat(e)
        if smooth2(q) > 0.4 and abs(y) < 1.3:
            return ("sea", A if waves(q, y) < 66 else W.BLUE, False, 0)
        if abs(y) < WIDE + 0.05:
            return ("road", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("land", (C, W.BLUE, B, A)[(i // 2 + h) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6 + waves(bearing(e), lat(e)), 48, paint)
    for j in range(5):                                            # it is still at it
        for i in range(15):
            y = -0.85 + 1.7 * i / 14
            q = SEA + (j - 2) * 0.27
            d = at(q, y)
            a = W.unit(at(q + 0.02, y) - at(q - 0.02, y))
            for k in range(4):
                g = 0.4 + 0.75 * k
                o = d * math.sin(g) - a * math.cos(g) * np.sign(0.1 + 2 - j)
                w.part = "wave"
                w.plate(d * (R + 74) + o * 46, o, np.cross(d, a), (37, 8, 60 * math.cos(y)), A if k < 2 else W.BLUE)


def town(w):
    TOPS[:] = tunnel()[82:]
    street(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    town(w)
    dog(w)
    foam(w)
    coast(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="drop")
    land.first(w, "dog", "man", "stop", "chimney", "tunnel", "bubble", "foam", "roof", "house", "wave", "road", "land", "sea", "core")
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
    "whole": look(at(-0.55, 0.62, 1100), at(0.0, 0.0, 560), 104, at(0.0)),
    "tunnel": look(at(-0.80, -0.16 + 0.12 * math.sin(3.2 * -0.80), 519), at(-0.62, -0.16 + 0.12 * math.sin(3.2 * -0.62), 522), 104, at(-0.7)),
    "dog": look(at(0.52, -0.02, 760), at(0.18, -0.12, 735), 104, at(0.3)),
    "street": look(at(-0.95, 0.0, 690), at(-0.2, 0.0, 670), 104, at(-0.6)),
    "back": look(at(1.55, 0.05, 700), at(0.8, 0.0, 640), 104, at(1.2)),
    "far": look(at(2.6, 0.5, 1130), at(2.2, 0.0, 540), 104, at(2.0)),
}
PARTS = {"nucleus": "Suds", "membrane": "Teacupstorm", "cytoplasm": ("Splashing", "clumps"), "sky": "Rooftops"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Mass", 4), ("Musca", "Time", 4), ("Fregata", "Charge", 4), ("Cotylorhiza", "Space", 4), ("Cucumaria", "Mass", 4))]
HIVES = []
