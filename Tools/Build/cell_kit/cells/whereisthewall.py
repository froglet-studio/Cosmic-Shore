"""A tall chapel with no walls to speak of, only coloured glass from the floor to the roof.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whereisthewall"
SEED = 4450
NAME = "They Forgot to Put Any Walls In"
DESCRIPTION = "A king had bought something very precious, and he wanted a box to keep it in that was good enough. This is the box. It is a chapel fifteen windows long and as high as ten people, and there is so little stone between the windows that nobody can see what is holding up the roof. There are more than a thousand pictures in the glass, and you read them from the bottom to the top. When the sun comes round, the floor turns red and blue and so do you."
ORIGIN = {
    "maker": "a king who had already paid for what goes in it",
    "today": "glass, lead and as little stone as they dared",
    "needs": "a sunny afternoon",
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


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def rise(d):
    return table(d, 470, 1.0)


HW = 124.0                                                        # half as wide as it is
SILL, HEAD = 66.0, 352.0
X0, BAY, NB = -318.0, 82.0, 7
XE = X0 + BAY * NB                                                # where the round end begins


def bays():
    """middle of a window, the way along it, the way out of it, and how wide"""
    for i in range(NB):
        x = X0 + BAY * (i + 0.5)
        yield G(x, 0, HW), F, S, BAY, i
        yield G(x, 0, -HW), F, -S, BAY, i + 40
    for k in range(5):
        q = -math.pi / 2 + math.pi * (k + 0.5) / 5
        v = F * math.cos(q) + S * math.sin(q)
        yield G(XE, 0, 0) + v * HW * 0.955, np.cross(UP, v), v, 2 * HW * math.sin(math.pi / 10), k + 80


def glass(w):
    """read it from the bottom to the top"""
    w.part = "glass"
    for c, t, v, wide, n in bays():
        m = 4 if wide > 80 else 3
        px = (wide - 17) / m
        rows = 13
        ph = (HEAD - SILL) / rows
        for j in range(m):
            for h in range(rows):
                y = SILL + ph * (h + 0.5)
                if (h % 3 == 1) and j in ((1, 2) if m == 4 else (1,)):
                    hue = (W.BLUE, C)[(h // 3 + n) % 2]           # somebody in every one of these, doing something
                elif h % 3 == 1:
                    hue = (C, B, A)[(n + h // 3) % 3]
                else:
                    hue = (B, A, C)[(n * 2 + (j in (0, m - 1)) + h // 3) % 3]
                w.plate(c + t * px * (j - (m - 1) / 2) + UP * y, v, UP, (px * 0.86, 5, ph * 0.93), hue)
        for k in range(6):                                        # and a rose on top
            q = math.tau * k / 6
            w.plate(c + UP * (HEAD + 28) + t * 15 * math.cos(q) + UP * 15 * math.sin(q), v, UP * math.cos(q) - t * math.sin(q), (13, 5, 14), (C, B)[k % 2])
        w.plate(c + UP * (HEAD + 28), v, UP, (11, 5, 11), A)


def stone(w):
    """this is all there is"""
    def post(p, v):
        w.part = "shaft"
        for h in range(5):
            w.plate(p + UP * (36 + 76 * h), v, UP, (13, 15, 73), W.BLUE if h % 2 else C)
        w.part = "buttress"
        for h in range(5):
            w.plate(p + v * (33 + 6 * (4 - h)) + UP * (36 + 76 * h), UP, v, (13, 73, 44 + 11 * (4 - h)), B)
        w.part = "pinnacle"
        for h in range(4):
            hoop(w, p + v * 34 + UP * (408 + 27 * h), UP, F, 13 - 3 * h, 6, 26, 6, (C,), tilt=0.12)
    for i in range(NB + 1):
        for g in (-1, 1):
            post(G(X0 + BAY * i, 0, HW * g), S * g)
    for k in range(1, 5):
        q = -math.pi / 2 + math.pi * k / 5
        v = F * math.cos(q) + S * math.sin(q)
        post(G(XE, 0, 0) + v * HW, v)
    for c, t, v, wide, n in bays():
        w.part = "low"
        w.plate(c + UP * 30, v, t, (54, 8, wide - 17), B)
        for e in (-1, 0, 1):
            w.plate(c - v * 9 + t * e * wide * 0.27 + UP * 30, v, UP, (12, 6, 40), C)
        w.part = "gable"
        for e in (-1, 1):
            w.plate(c + v * 6 + t * e * wide * 0.22 + UP * (HEAD + 74), v, W.unit(t * e * 0.62 - UP), (10, 8, 66), C)


def vault(w):
    w.part = "rib"
    top = 124.0
    for i in range(NB + 1):
        x = X0 + BAY * i
        for g in (-1, 1):
            pts = [G(x, 388 + top * math.sin(a) ** 0.85, g * HW * math.cos(a)) for a in [math.pi / 2 * m / 5 for m in range(6)]]
            for a, b in zip(pts, pts[1:]):
                stick(w, a, b, 12, 13, C)
    for k in range(5):
        q = -math.pi / 2 + math.pi * (k + 0.5) / 5
        v = F * math.cos(q) + S * math.sin(q)
        pts = [G(XE, 388 + top * math.sin(a) ** 0.85, 0) + v * HW * math.cos(a) for a in [math.pi / 2 * m / 5 for m in range(5)]]
        for a, b in zip(pts, pts[1:]):
            stick(w, a, b, 10, 11, C)
    w.part = "sky"                                                # blue, with stars on
    for i in range(NB):
        x = X0 + BAY * (i + 0.5)
        for g in (-1, 1):
            for m in range(4):
                a = math.pi / 2 * (m + 0.5) / 4
                p = G(x, 396 + top * math.sin(a) ** 0.85, g * HW * math.cos(a))
                n = W.unit(S * g * math.cos(a) + UP * math.sin(a) * 1.1)
                w.plate(p, n, F, (44, 6, 62), A if (i + m) % 4 else W.BLUE)
                w.part = "star"
                w.plate(p - n * 10, n, F, (8, 4, 8), C)
                w.part = "sky"
    w.part = "spire"
    c = G(X0 + BAY * 3.5, 0, 0)
    for h in range(7):
        hoop(w, c + UP * (540 + 34 * h), UP, F, 24 - 3.2 * h, 7, 33, 7, (B, C) if h % 2 else (C,), tilt=0.1, off=0.5 * (h % 2))


def box(w):
    """it is in there"""
    w.part = "shrine"
    c = G(XE + 10, 0, 0)
    for h in range(4):
        w.plate(c + UP * (4 + 9 * h), UP, F, (112 - 18 * h, 8, 112 - 18 * h), A if h % 2 else W.BLUE)
    for a in range(4):
        q = math.pi / 4 + math.pi / 2 * a
        v = F * math.cos(q) + S * math.sin(q)
        stick(w, c + UP * 38 + v * 34, c + UP * 118 + v * 34, 8, 8, C)
    for h in range(3):
        w.plate(c + UP * (126 + 17 * h), UP, F, (68 - 20 * h, 15, 68 - 20 * h), C)
    w.part = "chest"
    w.plate(c + UP * 60, UP, S, (24, 25, 38), B)
    for e in (-1, 1):
        w.plate(c + UP * 78 + F * 7 * e, W.unit(UP + F * 0.8 * e), S, (18, 5, 40), C)


def people(w):
    n = 0
    for i in range(6):
        for g in (-1, 1):
            n += 1
            if n % 5 == 0:
                continue
            lean = W.unit(UP - F * 0.1)
            person(w, G(X0 + 54 + 70 * i, 1, (34 + 26 * (i % 2)) * g), lean, W.unit(F + S * 0.7 * g), (A, W.BLUE, B, C)[n % 4], (C, B, W.BLUE)[n % 3], ((0.4, 0.4), (0.4, 2.7), (1.3, 1.3))[n % 3], 0.62)


def floor_(w):
    w.part = "floor"                                              # the sun has come round
    for i in range(16):
        for k in range(6):
            x, z = X0 + 20 + 41 * i, 40 * (k - 2.5)
            if x > XE and math.hypot(x - XE, z) > HW - 14:
                continue
            hue = (C, B)[(i // 2) % 2] if (k + i // 2) % 6 in (2, 3, 4) else W.BLUE
            w.plate(G(x, -4, z), UP, F, (38, 7, 39), hue)


def palace(w):
    w.part = "court"
    for i in range(20):
        for k in range(20):
            x, z = 47 * (i - 9.5), 47 * (k - 9.5)
            if math.hypot(x, z) > 452 or (abs(z) < 218 and -360 < x < XE) or (x >= XE and math.hypot(x - XE, z) < 218):
                continue
            w.plate(G(x, -4, z), UP, F, (44, 7, 44), A if (i + k) % 2 else W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.40

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, C, W.BLUE)[k % 3], (A, B, A)[k % 3], 1.15, 2 + k % 3, C)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.42:
            return ("land", A, False, 0)
        return ("land", A if d @ F < 0.2 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    box(w)
    glass(w)
    stone(w)
    vault(w)
    people(w)
    floor_(w)
    palace(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    box(w)
    glass(w)
    stone(w)
    vault(w)
    people(w)
    floor_(w)
    palace(w)
    core(w)
    air.fill(w, "candle", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "chest", "shrine", "glass", "star", "hat", "arm", "man", "shaft", "rib", "gable", "pinnacle", "spire", "low", "buttress", "sky", "floor", "window", "house", "roof", "court", "land", "core", "core")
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
    "whole": look(-F * 560 + S * 860 + UP * 1010, UP * 740, 104, UP),
    "nave": look(G(-350, 130, 0), G(200, 210, 0), 108, UP),
    "end": look(G(40, 120, 30), G(300, 190, -10), 112, UP),
    "up": look(G(-60, 26, 10), G(20, 500, -4), 112, F),
    "back": look(G(250, 300, 0), G(-200, 160, 0), 108, UP),
    "far": look(F * 900 - S * 500 + UP * 760, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tracery", "cytoplasm": ("Midnight", "even"), "sky": "Beingreasonable"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Boojum", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Mass", 2), ("Cordylus", "Charge", 4), ("Oryx", "Space", 2), ("Basilisk", "Time", 4), ("Myrmeleon", "Space", 4))]
HIVES = []
