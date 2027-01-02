"""A white church by the sea with a hundred model ships hanging from the roof, all sailing the same way through the air.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itcamehome"
SEED = 4367
NAME = "Every One of Them Came Back"
DESCRIPTION = "If you were in a storm, and it was the worst one, and you said that if I ever get home I will do something about it, then this is what you did about it. You made your ship again, very small, with every rope on it, and you took it to the church and they hung it up. There are a hundred and twelve. They hang on long strings from the roof beams, big ones and little ones, with their sails up, and all of them have their front end to the door. When somebody opens it to come in late, the wind gets in with them, and the whole fleet turns a little, all together, and turns back. The bosun carved the benches like waves. There is one with no name on it, right at the end, that nobody remembers hanging up, and it is always the last one to stop moving."
ORIGIN = {
    "maker": "a hundred and twelve people who said that they would do something about it",
    "today": "one ship each, with every rope on it",
    "needs": "somebody to come in late",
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


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


WIDE, LONG, SPRING, TOPS = 158.0, 250.0, 190.0, 176.0


def rise(d):
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    if t < 0.90:
        return table(d, 312, 0.86)
    return R + 12 + 22 * math.sin(9 * t + 1.6 * math.sin(3 * math.atan2(d @ S, d @ F)))


def ship(w, c, d, f, K, hue, masts, tilt=0.0):
    """c is in the middle of its deck"""
    s = np.cross(d, f)
    u = W.unit(d + s * tilt)
    s = np.cross(u, f)
    P = lambda a, y, b=0.0: c + (f * a + u * y + s * b) * K
    w.part = "hull"
    for i in range(4):
        t = (-0.8, -0.27, 0.27, 0.8)[i]
        b = 9.5 * (1 - 0.6 * max(0, t) ** 2 - 0.15 * min(0, t) ** 2)
        for g in (-1, 1):
            w.plate(P(38 * t, -5 + 5 * t * t, b * g), W.unit(s * g - u * 0.55), W.unit(f - s * 0.25 * g * (t > 0.5)), (15 * K, 3.5 * K, 19.5 * K), hue)
    w.plate(P(-39, 1), f, s, (15 * K, 3.5 * K, 15 * K), W.BLUE)
    w.part = "keel"
    w.plate(P(0, -14), s, f, (6 * K, 4 * K, 66 * K), W.BLUE)
    w.part = "mast"
    w.plate(P(46, 5), u, W.unit(f + u * 0.4), (2.6 * K, 2.6 * K, 22 * K), C)
    w.part = "sail"
    for m in range(masts):
        x = (0,) if masts == 1 else (-20, 13) if masts == 2 else (-26, -2, 22)
        x = x[m] if masts > 1 else 0
        for h in range(3):
            b = (31, 25, 17)[h] * (0.8 if masts > 2 else 1)
            w.plate(P(x + 5, 13 + 15 * h), W.unit(f + u * 0.18), s, (13 * K, 2.8 * K, b * K), W.BLUE if hue is not W.BLUE else C)
        w.part = "mast"
        w.plate(P(x, 28), f, u, (2.8 * K, 2.8 * K, 62 * K), C)
        w.plate(P(x - 5, 61), s, f, (4 * K, 2 * K, 9 * K), hue)
        w.part = "sail"


def fleet(w):
    # and all of them have their front end to the door
    n = 0
    for h, (y, half, K) in enumerate(((152, 112, 0.92), (218, 96, 0.84), (276, 62, 0.72))):
        for i in range(8):
            for j in range(4 if h < 2 else 3):
                x = half * (2 * j / (3 if h < 2 else 2) - 1)
                z = -210 + 58 * i + (20 if (j + h) % 2 else 0)
                if abs(x) < 50 and h < 2 and 96 < z + 100 < 260 or z > 226:
                    continue
                n += 1
                c = G(x, y + 7 * math.sin(2.3 * n), z)
                f = W.unit(S + F * 0.16 * math.sin(1.7 * n))
                ship(w, c, UP, f, K, (B, C, A, B, W.BLUE)[n % 5], 1 + n % 3, 0.12 * math.sin(n))
                w.part = "string"
                top = SPRING + TOPS * math.sqrt(max(0, 1 - (x / WIDE) ** 2)) - 14
                stick(w, c + UP * 64 * K, G(x, top, z), 1.8, 1.8, W.BLUE)
    ship(w, G(0, 176, 36), UP, S, 2.5, C, 3, 0.05)                # the bosun's
    w.part = "string"
    for g in (-1, 1):
        stick(w, G(0, 332, 36 + 34 * g), G(0, 352, 36 + 34 * g), 3, 3, W.BLUE)


def church(w):
    n = 9
    for j in range(8):
        z = -LONG + 2 * LONG * j / 7
        w.part = "rib"
        for g in (-1, 1):
            stick(w, G(WIDE * g, 6, z), G(WIDE * g, SPRING - 4, z), 13, 13, C)
            for i in range(5):
                q0, q1 = math.pi / 2 * i / 5, math.pi / 2 * (i + 0.95) / 5
                stick(w, G(g * WIDE * math.cos(q0), SPRING + TOPS * math.sin(q0), z), G(g * WIDE * math.cos(q1), SPRING + TOPS * math.sin(q1), z), 11, 11, C)
        if j == 7:
            continue
        z += LONG / 7
        for g in (-1, 1):
            for h in range(4):
                w.part = "wall"
                if h in (1, 2):
                    w.part = "pane"
                    w.plate(G(WIDE * g, 28 + 47 * h, z), F, UP, (24, 5, 40), A)
                    continue
                w.plate(G(WIDE * g, 28 + 47 * h, z), F, S, (45, 9, 56), W.BLUE if h else B)
            for i in range(5):
                q = math.pi / 2 * (i + 0.5) / 5
                p = G(g * WIDE * math.cos(q), SPRING + 4 + TOPS * math.sin(q), z)
                e = W.unit(F * g * math.cos(q) / WIDE + UP * math.sin(q) / TOPS)
                w.part = "tile"
                w.plate(p + e * 5, e, S, (48, 7, 57), B if (i + j) % 4 else W.BLUE)
    w.part = "wall"
    for i in range(7):                                            # the far end, with a round window
        for h in range(7):
            x, y = 44 * (i - 3), 28 + 47 * h
            if abs(x) > WIDE * math.sqrt(max(0, 1 - (max(0, y - SPRING + 18) / TOPS) ** 2)) + 4 or math.hypot(x, y - 210) < 52:
                continue
            w.plate(G(x, y, -LONG - 8), S, F, (45, 8, 42), W.BLUE if (i + h) % 2 else B)
    w.part = "pane"
    hoop(w, G(0, 210, -LONG - 8), S, UP, 46, 12, 9, 9, (C,))
    for k in range(6):
        q = math.tau * k / 6
        w.plate(G(24 * math.cos(q), 210 + 24 * math.sin(q), -LONG - 8), S, W.unit(F * math.cos(q) + UP * math.sin(q)), (18, 4, 28), A)


def benches(w):
    for g in (-1, 1):
        for j in range(9):
            z = -170 + 42 * j
            w.part = "bench"
            for m in range(3):
                y = 24 + 3.5 * math.sin(2.1 * m + j)              # carved like waves
                w.plate(G(g * (46 + 36 * m), y, z), UP, F, (15, 5, 35), C)
                w.plate(G(g * (46 + 36 * m), y + 15, z + 9), S, W.unit(F + UP * 0.12 * (-1) ** m), (22, 5, 35), C)
                if (3 * j + 2 * m + g) % 4 == 1:
                    person(w, G(g * (46 + 36 * m), 8, z - 7), UP, -S, (A, B)[(j + m) % 2], W.BLUE, (0.6, 0.6), 0.52)
    w.part = "aisle"
    for j in range(12):
        w.plate(G(0, 5, -220 + 40 * j), UP, S, (46, 5, 37), A)
    person(w, G(6, 8, 262), UP, -S, B, C, (2.4, 0.4), 0.8)        # who has come in late
    for g in (-1, 1):
        w.part = "door"
        w.plate(G(52 * g, 66, 276), W.unit(F * g + S * 0.4), UP, (56, 6, 116), B)


def sea(w):
    def clear(d, x, z):
        return d @ UP > math.cos(1.0)

    def put(k, d, x, z):
        f = turned(d, UP + F * math.sin(k) * 0.6)
        ship(w, d * (rise(d) + 32), d, W.unit(f + d * 0.22 * math.sin(3 * k)), 1.5, (C, B, C, W.BLUE)[k % 4], 1 + k % 3, 0.3 * math.sin(2 * k))
    spread(w, 74, clear, put)

    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.84:
            return ("land", W.BLUE if (i + h) % 2 else C, (i + h) % 2 == 0 and t > 0.62, 0)
        return ("water", (A if d @ F + 0.1 * math.sin(6 * (d @ S)) > -0.05 else B) if rise(d) < R + 22 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    fleet(w)
    benches(w)
    church(w)
    sea(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    fleet(w)
    benches(w)
    church(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="candle")
    land.first(w, "hat", "head", "arm", "man", "mast", "sail", "hull", "keel", "string", "rib", "door", "bench", "aisle", "pane", "wall", "tile", "water", "land", "core", "core")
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
    "whole": look(F * 860 + S * 700 + UP * 720, UP * 600, 104, UP),
    "in": look(G(30, 110, 300), G(0, 180, -40), 104, UP),
    "among": look(G(-60, 190, -190), G(10, 200, 60), 104, UP),
    "big": look(G(96, 130, 150), G(0, 210, 30), 104, UP),
    "up": look(G(30, 40, -60), G(0, 330, 10), 108, S),
    "far": look(-F * 860 - S * 640 + UP * 420, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Oceanliner", "cytoplasm": ("Treasurefleet", "even"), "sky": "Beacon"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BlanketOctopus", "Mass", 4), ("Haliclystus", "Charge", 4), ("Zalophus", "Space", 2), ("Aurelia", "Time", 4), ("Shark", "Time", 2))]
HIVES = []
