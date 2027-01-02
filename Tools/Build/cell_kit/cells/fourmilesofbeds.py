"""One very long room full of beds at night, and somebody going down the middle of it with a lamp.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fourmilesofbeds"
SEED = 4507
NAME = "There Are Four Miles of Beds and One Lamp"
DESCRIPTION = "It was built for horses. There are beds down both sides, so close that you can hold hands with the next one, and they go on until you cannot see. If you put them end to end it is four miles, and somebody has worked that out, because nobody here has much to do. Every night when the doctors have gone to bed she walks the whole way. You see the light first, on the ceiling, a long way off. Then you hear the skirt. She does not say anything, but she writes a letter for the boy in forty-six. He kisses the shadow on his pillow when it goes past."
ORIGIN = {
    "maker": "a stable for two thousand horses",
    "today": "beds, one lamp and a long skirt",
    "needs": "somebody to write to number forty-six",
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
    return R + 10 if abs(d @ S) < 0.42 else R + 10 + 60 * smooth(0.42, 0.95, abs(d @ S)) * (1 + 0.35 * math.sin(4 * (d @ F) + 2 * (d @ UP)))


RF, WID, TALL, M = R + 24.0, 148.0, 176.0, 60


def at_(t, z=0.0, y=0.0):
    """t round the world, z across the ward, y up. the ward goes the whole way round"""
    d = W.unit(UP * math.cos(t) + F * math.sin(t))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (RF + y) + S * z, d, f


LAMP = 0.16


def glow(t, far=0.36):
    x = abs(math.atan2(math.sin(t - LAMP), math.cos(t - LAMP)))
    return x < far                                                # you see the light first, on the ceiling


def ward(w):
    L = RF * math.tau / M
    for m in range(M):
        t = math.tau * (m + 0.5) / M
        g0 = glow(t)
        w.part = "floor"
        for i in range(6):
            c, d, f = at_(t, 2 * WID * ((i + 0.5) / 6 - 0.5), -4)
            w.plate(c, d, f, (2 * WID / 6 * 0.96, 8, L * 0.96), C if g0 and i in (2, 3) else (B if (i + m) % 2 else W.BLUE))
        w.part = "side"
        for g in (-1, 1):
            for h in range(4):
                k = (RF + 44 * (h + 0.5)) / RF
                c, d, f = at_(t, (WID + 5) * g, 44 * (h + 0.5))
                if m % 3 == 1 and h in (1, 2):
                    continue                                      # tall windows, and it is night
                w.plate(c, S, f, (42, 9, L * k * 0.96), B if h < 3 else A)
        w.part = "ceiling"
        for g in (-1, 1):
            for i in range(3):
                if m % 6 == 4 and i == 2:
                    continue                                      # a skylight
                z = (WID - 48 * i - 22) * g
                y = TALL + 10 + 25 * i + 10
                c, d, f = at_(t, z, y)
                w.plate(c, W.unit(d + S * g * 0.52), f, (51, 8, L * (RF + y) / RF * 0.96), C if g0 else (A if i != 1 or m % 2 else W.BLUE))
        if m % 3 == 0:
            w.part = "beam"
            t2 = math.tau * m / M
            for i in range(5):
                c, d, f = at_(t2, 58 * (i - 2), TALL - 10)
                w.plate(c, d, S, (13, 15, 56), C if glow(t2) else W.BLUE)
            for g in (-1, 1):
                c, d, f = at_(t2, 74 * g, TALL + 26)
                w.plate(c, f, W.unit(S * g * -1 + d * 0.5), (12, 12, 62), W.BLUE)


def beds(w):
    n = 0
    NB = 38
    for m in range(NB):                                           # so close that you can hold hands with the next one
        t = math.tau * (m + 0.5) / NB
        for g in (-1, 1):
            n += 1
            c, d, f = at_(t, (WID - 58) * g)
            o = S * g
            w.part = "bed"
            w.plate(c + d * 24, d, o, (46, 9, 96), W.BLUE)
            w.plate(c + d * 40 + o * 48, S, d, (46, 7, 56), W.BLUE)
            w.plate(c + d * 26 - o * 50, S, d, (46, 7, 34), W.BLUE)
            for e in (-1, 1):
                for q in (-1, 1):
                    w.plate(c + d * 9 + f * 19 * e + o * 42 * q, f, d, (6, 6, 17), W.BLUE)
            if n % 9 == 0:                                        # this one has gone home
                w.part = "blanket"
                w.plate(c + d * 34 - o * 22, d, o, (42, 9, 34), A)
                continue
            w.part = "blanket"
            hue = C if glow(t, 0.22) else (A, B, A)[n % 3]
            for i in range(3):
                w.plate(c + d * (39 - 2 * abs(i - 1)) + o * (6 - 23 * i), d, o, (40 - 4 * i, 19, 22), hue)
            w.part = "sleeper"
            w.plate(c + d * 36 + o * 32, d, o, (36, 9, 22), W.BLUE)
            w.plate(c + d * 47 + o * 31, d, o, (15, 13, 16), C if n % 2 else A)
            if n % 7 == 3:                                        # number forty-six
                w.plate(c + d * 58 + o * 24, W.unit(d - o * 0.8), o, (20, 5, 26), W.BLUE)


def lady(w):
    c, d, f = at_(LAMP, 0, 2)
    s = np.cross(d, f)
    w.part = "skirt"                                              # then you hear the skirt
    for m in range(4):
        hoop(w, c + d * (13 + 23 * m), d, f, 44 - 9 * m, 10 - m, 24, 7, (A,) if m % 2 == 0 else (A, A, W.BLUE), tilt=0.38, off=0.5 * (m % 2))
    w.part = "lady"
    w.plate(c + d * 104, f, d, (25, 17, 36), A)
    w.plate(c + d * 134, f, d, (18, 18, 20), W.BLUE)
    w.plate(c + d * 146 - f * 3, d, f, (26, 9, 26), W.BLUE)
    w.plate(c + d * 126 - f * 14, f, d, (30, 6, 32), W.BLUE)
    w.plate(c + d * 106 + s * 22 + f * 20, s, W.unit(f + d * 0.45), (9, 9, 46), A)
    w.plate(c + d * 98 - s * 20 + f * 8, s, W.unit(f - d * 0.6), (9, 9, 38), A)
    w.part = "lamp"
    p = c + d * 110 + s * 22 + f * 52
    hoop(w, p, d, f, 10, 7, 27, 4, (C,))
    w.plate(p, d, f, (13, 22, 13), C)
    for e in (-1, 1):
        w.plate(p + d * 18 * e, d, f, (26, 5, 26), W.BLUE)
    for m in range(16):                                           # and the light of it
        a = 2.39996 * m
        y = 1 - 2 * (m + 0.5) / 16
        r = math.sqrt(1 - y * y)
        v = d * y + (f * math.cos(a) + s * math.sin(a)) * r
        w.plate(p + v * 38, W.unit(np.cross(v, d + f * 0.01)), v, (4, 4, 17), C)


def outside(w):
    def clear(d, x, z):
        return abs(d @ S) < 0.50

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 4 == 0:
            w.part = "tent"
            c = d * (rise(d) + 4)
            for m in range(2):
                hoop(w, c + d * (22 + 34 * m), d, f, 38 - 19 * m, 9 - 3 * m, 38, 7, (W.BLUE, W.BLUE, C), tilt=0.15 + 0.5 * m)
            return
        home(w, d, f, (B, W.BLUE)[k % 2], A, 1.2, 1, C)
    spread(w, 110, clear, put)

    def paint(d, i, h):
        if abs(d @ S) < 0.36:
            return ("land", W.BLUE, False, 16)
        return ("land", (C if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(8 * lat) > -0.3 else (A, 0))


def build(w):
    lady(w)
    beds(w)
    ward(w)
    outside(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lady(w)
    beds(w)
    ward(w)
    outside(w)
    core(w)
    air.fill(w, "bed", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "lamp", "lady", "skirt", "sleeper", "blanket", "bed", "beam", "ceiling", "side", "floor", "tent", "window", "house", "wall", "roof", "land", "core", "core")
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
    "whole": look(S * 780 + UP * 760 + F * 240, UP * 420, 104, UP),
    "lamp": look(at_(0.56, 26, 96)[0], at_(0.0, 0, 100)[0], 104, at_(0.36)[1]),
    "beds": look(at_(2.6, 0, 90)[0], at_(2.2, 10, 70)[0], 108, at_(2.4)[1]),
    "behind": look(at_(-0.40, -20, 60)[0], at_(0.2, 10, 110)[0], 106, at_(-0.1)[1]),
    "sky": look(at_(0.02, 40, 30)[0], at_(0.17, -10, 200)[0], 110, at_(0.1)[2]),
    "far": look(-S * 760 + UP * 620 - F * 520, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Underthebed", "cytoplasm": ("Midnight", "even"), "sky": "Lamplighters"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoonMoth", "Space", 4), ("Tomopteris", "Charge", 4), ("Duskbat", "Mass", 4), ("Opabinia", "Time", 4), ("Orthocone", "Time", 4))]
HIVES = []
