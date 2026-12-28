"""Five sheep, a gate, and somebody a long way away with a stick who is only allowed to whistle.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hehasonlygotawhistle"
SEED = 4251
NAME = "The Dog Knows and the Sheep Do Not"
DESCRIPTION = "Five sheep, a gate, and somebody a long way away with a stick who is only allowed to whistle. The dog goes out round the back in a very big curve like a pear. Then it lies down. Then it gets up. The sheep have to come through the first gate and round the post and through the other two, and into a pen the size of a car, in fifteen minutes. One of them has got ideas. You are not allowed to touch them. Everybody on the hill has stopped breathing."
ORIGIN = {
    "maker": "an argument in a pub about whose dog",
    "today": "stone walls, and wet grass",
    "needs": "five sheep who have not been told the rules",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.30, 0.10, 0.95])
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


def G(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    x = min(1.0, max(0.0, (q - 0.95) / 0.5))
    return R + 2 + x * (52 + 44 * math.sin(4 * d @ F + 3 * d @ S) + 20 * math.sin(8 * d @ S - 5 * d @ UP))


def sheep(w, d, f, k, hue, y=4.0):
    s = np.cross(d, f)
    c = d * (rise(d) + y)
    w.part = "fleece"
    for x in (-17, 14):
        w.plate(c + (f * x + d * 38) * k, d, f, (41 * k, 35 * k, 29 * k), hue)
    w.part = "sheep"
    w.plate(c + (f * 38 + d * 50) * k, W.unit(d + f * 0.4), W.unit(f - d * 0.4), (16 * k, 15 * k, 23 * k), B)
    for m in (-1, 1):
        w.plate(c + (f * 32 + s * m * 13 + d * 57) * k, d, s, (7 * k, 5 * k, 14 * k), B)
        for x in (-19, 19):
            w.plate(c + (f * x + s * m * 9 + d * 10) * k, f, d, (7 * k, 7 * k, 20 * k), B)


def dog(w, d, f, k, down, hue, y=4.0):
    s = np.cross(d, f)
    c = d * (rise(d) + y)
    w.part = "dog"
    h = 17 if down else 34
    for i, x in enumerate((-26, 0, 25)):
        w.plate(c + (f * x + d * (h + (4 if down and i == 0 else 0))) * k, d, f, ((21, 23, 24)[i] * k, 21 * k, 24 * k), hue if i != 2 else W.BLUE)
    w.plate(c + (f * 47 + d * (h + 8)) * k, d, f, (19 * k, 18 * k, 21 * k), hue)
    w.plate(c + (f * 65 + d * (h + 4)) * k, d, f, (11 * k, 10 * k, 17 * k), W.BLUE)
    for m in (-1, 1):
        w.plate(c + (f * 42 + s * m * 8 + d * (h + 22)) * k, f, d, (8 * k, 5 * k, 13 * k), hue)
        if down:
            w.plate(c + (f * 48 + s * m * 15 + d * 5) * k, d, f, (8 * k, 8 * k, 40 * k), W.BLUE)
            w.plate(c + (-f * 26 + s * m * 16 + d * 9) * k, s, f, (17 * k, 8 * k, 30 * k), hue)
        else:
            for x, g in ((-26, -0.7 * m), (24, 0.8 * m)):
                v = W.unit(-d + f * g)
                w.plate(c + (f * x + s * m * 7 + d * 25) * k + v * 12 * k, f, v, (8 * k, 8 * k, 29 * k), W.BLUE)
    stick(w, c + (-f * 38 + d * h) * k, c + (-f * 78 + d * (6 if down else 22)) * k, 9 * k, 9 * k, hue)


def hurdle(w, x, z, turn, hue, wide=150):
    d = G(x, z)
    f = turned(d, F * math.cos(turn) + S * math.sin(turn))
    s = np.cross(d, f)
    c = d * (rise(d) + 3)
    w.part = "hurdle"
    for m in (-1, 1):
        for h in range(3):
            w.plate(c + s * m * (wide / 2 + 34) + d * (18 + 24 * h), f, s, (10, 8, 66), hue)
        for q in (0, 68):
            w.plate(c + s * m * (wide / 2 + q) + d * 40, f, d, (11, 11, 82), hue)


def trial(w):
    # the dog knows
    d = G(-128, 0)
    dog(w, d, turned(d, F), 2.4, True, B)
    for i, (x, z, a) in enumerate(((92, -10, 0.1), (140, 52, -0.3), (150, -60, 0.4), (205, 4, 0.0), (120, 158, 1.9))):
        d = G(x, z)
        sheep(w, d, turned(d, F * math.cos(a) + S * math.sin(a)), 1.45, C)
    hurdle(w, 270, 0, 0.0, A)
    hurdle(w, 40, 300, 1.2, A)
    hurdle(w, 60, -300, -1.2, A)
    d = G(-330, -40)                                              # all he has got is a whistle
    person(w, d * (rise(d) + 4), d, turned(d, F), A, B, (2.0, 0.6), 1.5)
    f = turned(d, F)
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    w.part = "crook"
    stick(w, c + s * 38 + f * 22, c + s * 38 + f * 22 + d * 162, 8, 8, C)
    hoop(w, c + s * 38 + f * 35 + d * 164, s, f, 14, 7, 8, 7, (C,), 0.0, 0.5)
    d = G(-300, 210)                                              # the size of a car
    f = turned(d, F)
    s = np.cross(d, f)
    c = d * (rise(d) + 3)
    w.part = "pen"
    for m in (-1, 1):
        for h in range(3):
            w.plate(c + s * m * 58 + d * (18 + 24 * h), s, f, (10, 8, 112), A)
            if m < 0:
                w.plate(c - f * 58 + d * (18 + 24 * h), f, s, (10, 8, 112), A)
        for x in (-1, 1):
            w.plate(c + s * m * 58 + f * x * 58 + d * 42, f, d, (12, 12, 86), A)
    for i in range(24):                                           # out round the back, like a pear
        g = (i + 0.5) / 24
        a = math.pi * (0.06 + 0.96 * g)
        x = -300 * math.cos(a) + 95 * math.sin(a) ** 2 + 70
        z = 385 * math.sin(a) ** 1.2
        d = G(x, z)
        e = G(-300 * math.cos(a + 0.02) + 95 * math.sin(a + 0.02) ** 2 + 70, 385 * max(0.0, math.sin(a + 0.02)) ** 1.2)
        f = turned(d, e - d)
        if i == 13:
            dog(w, d, f, 1.15, False, B)
        else:
            w.part = "went"
            w.plate(d * (rise(d) + 9), d, f, (13, 8, 25), A)


def everybody(w):
    for i in range(46):                                           # they have stopped breathing
        a = 1.75 + 2.9 * i / 45
        d = spot(a, 1.03 + 0.06 * (i % 3))
        person(w, d * (rise(d) + 4), d, turned(d, UP), (A, W.BLUE, B)[i % 3], (B, C, A)[i % 3], (2.4, 2.4) if i % 7 == 0 else (0.4, 0.4), 0.82 if i % 5 else 0.55)
        if i % 9 == 4:
            e = spot(a, 1.0)
            dog(w, e, turned(e, UP), 0.75, True, B)
    for ring, (q, n) in enumerate(((1.32, 34), (1.75, 34), (2.22, 27), (2.66, 15))):
        for j in range(n):                                        # nobody knows who built them
            a = math.tau * j / n
            if (j * 3 + ring) % 11 == 0:
                continue
            d = spot(a, q + 0.05 * math.sin(3 * a + ring))
            e = spot(a + math.tau / n, q + 0.05 * math.sin(3 * (a + math.tau / n) + ring))
            m = W.unit(d + e)
            f = turned(m, e - d)
            size = np.linalg.norm(e - d) * rise(m)
            w.part = "wall"
            w.plate(m * (rise(m) + 15), np.cross(m, f), f, (27, 17, size * 0.95), B)
            w.plate(m * (rise(m) + 35), m, f, (22, 11, size * 0.9), W.BLUE)
            if j % 5 == 0 and ring < 3:
                for g in range(1, 5):
                    v = spot(a, q + 0.085 * g)
                    u = turned(v, -UP)
                    w.plate(v * (rise(v) + 15), np.cross(v, u), u, (27, 17, 37), B)
    n = 0
    for i in range(74):
        z = 0.12 - 1.08 * (i + 0.5) / 74
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        q = math.acos(z)
        if min(abs(q - r) for r in (1.32, 1.75, 2.22, 2.66)) < 0.13:
            continue
        n += 1
        if n % 9 == 0:
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (rise(d) + 2)
            w.part = "farm"
            for m in (-1, 1):
                w.plate(c + s * m * 34 + d * 28, s, f, (54, 8, 82), W.BLUE)
                w.plate(c + f * m * 43 + d * 28, f, s, (54, 8, 60), W.BLUE)
                w.plate(c + s * m * 20 + d * 70, W.unit(d + s * m * 0.9), f, (52, 9, 94), C)
        else:
            sheep(w, d, turned(d, UP * math.cos(1.7 * i) + S * math.sin(1.7 * i) + F * 0.3), 0.95, C if n % 4 == 0 else W.BLUE)


def grass(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.95:
            return ("field", W.BLUE, False, 0)
        k = math.floor(q * 2.2) + math.floor(math.atan2(d @ S, d @ F) * 2)
        return ("grass", C if k % 3 == 0 else A if k % 3 == 1 and (i + h) % 4 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 1.2, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    trial(w)
    everybody(w)
    grass(w)
    core(w)
    air.fill(w, "sheep", "fence", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="tree")
    land.first(w, "man", "crook", "dog", "sheep", "fleece", "pen", "hurdle", "went", "wall", "farm", "field", "grass", "core")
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
    "whole": look(S * 660 - F * 420 + UP * 900, UP * 540, 104, UP),
    "dog": look(G(-330, 90) * (R + 170), G(80, 0) * (R + 40), 104, UP),
    "sheep": look(G(330, 40) * (R + 110), G(-60, 0) * (R + 50), 104, UP),
    "above": look(UP * 1080 + F * 40, UP * 480, 104, F),
    "walls": look(-UP * 260 + F * 960, -UP * 120 + F * 420, 104, UP),
    "far": look(-S * 960 + F * 120 + UP * 420, UP * 220, 104, UP),
}
PARTS = {"nucleus": "Tuft", "membrane": "Talltale", "cytoplasm": ("Lawn", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cabbage", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LeafInsect", "Charge", 4), ("Spirobranchus", "Mass", 4), ("StagBeetle", "Space", 4), ("Wasp", "Time", 4), ("MoleCricket", "Time", 4))]
HIVES = []
