"""The machine under the beach that makes the waves, with a handle on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seventhwaveisabigone"
SEED = 4578
NAME = "Every Seventh One He Leans On It"
DESCRIPTION = "There is a door at the back of the ice cream hut and some steps. Down there it is all iron, a shaft as long as the bay with bent bits in it going round and round, and rods going up from it that push the sea from underneath, first one and then the next one. Two people turn the handle and a third one has a sandwich and then they swap. Fly along under the water between the rods while they are going up and down."
ORIGIN = {
    "maker": "the council, and nobody has thanked them",
    "today": "a very long shaft with bends in it",
    "needs": "somebody to take a turn at the handle",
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


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def rise(d):
    return 474.0


SEA = 846
SH = 0.52                                                         # how far round the beach goes, each way
STEP = (math.tau - 2 * SH) / 63                                   # nine waves of seven


def at(q, r, z=0.0):
    return (UP * math.cos(q) + F * math.sin(q)) * r + S * z


def swell(q):
    k = (q - SH) / STEP / 7
    big = 1.75 if int(k) % 3 == 1 else 1.0
    edge = smooth(SH, SH + 0.12, q) * smooth(math.tau - SH, math.tau - SH - 0.12, q)
    return 30 * big * math.sin(math.tau * k) * edge, k % 1, big


def sea(w):
    m = 126
    for j in range(m):
        q0 = SH + (math.tau - 2 * SH) * j / m
        q1 = SH + (math.tau - 2 * SH) * (j + 1) / m
        a, b = at(q0, SEA + swell(q0)[0]), at(q1, SEA + swell(q1)[0])
        v = W.unit(b - a)
        n = np.cross(S, v)
        n = n if n @ a > 0 else -n
        h, k, big = swell((q0 + q1) / 2)
        crest = 0.14 < k < 0.42
        w.part = "crest" if crest else "sea"
        for i in range(9):
            z = -400 + 100 * i
            if (i * 5 + j * 3) % 23 == 0:                         # a gap, or you could not get in
                continue
            w.plate((a + b) / 2 + S * z, n, v, (97, 8, np.linalg.norm(b - a) * 0.985), W.BLUE if crest or (i + j) % 7 == 0 else A)
        if crest and big > 1.2:                                   # he leans on it
            w.part = "foam"
            for i in range(13):
                o = (a + b) / 2 + S * (-420 + 70 * i + 13 * math.sin(3 * i + j)) + n * 13
                w.plate(o, W.unit(n + v * math.sin(i + j)), S, (17, 11, 25), W.BLUE if i % 3 else C)


def machine(w):
    r = 652
    ph = lambda i: math.tau * i / 7
    for i in range(64):
        q = SH + STEP * i
        o, v = at(q, 1.0), W.unit(at(q + 0.01, 1.0) - at(q, 1.0))
        x = 30 * math.sin(ph(i)) * (1.75 if int(i / 7) % 3 == 1 else 1.0)
        L = STEP * r
        w.part = "shaft"
        hoop(w, o * r + v * L * 0.31, v, o, 15, 7, L * 0.34, 9, (B, B, W.BLUE))
        for e in (-1, 1):                                         # a bend in it
            w.plate(o * (r + x / 2) + v * 11 * e, v, o, (32, 9, abs(x) + 34), C)
        w.plate(o * (r + x), o, v, (15, 15, 15), A)
        w.part = "rod"
        top = at(q, SEA + swell(q)[0] - 11)
        for z in (-240, 0, 240) if i % 2 == 0 else (-120, 120):
            foot = o * (r + x + 5) + S * z * 0.22
            for k in range(3):
                g = top + S * z
                stick(w, foot + (g - foot) * k / 3, foot + (g - foot) * (k + 0.97) / 3, 13, 13, (W.BLUE, C, W.BLUE)[k] if (i + z // 120) % 2 else (C, W.BLUE, C)[k])
            w.plate(top + S * z - o * 4, o, S, (46, 8, 66), B)
        if i % 4 == 2:
            w.part = "frame"
            for e in (-1, 1):
                stick(w, o * (r - 16) + S * 13 * e, o * 478 + S * 64 * e, 17, 17, B)
            w.plate(o * (r - 19), o, S, (30, 13, 48), W.BLUE)
    w.part = "wheel"                                              # and this is the handle
    q = SH - 0.05
    c, v = at(q, r), W.unit(at(q + 0.01, 1) - at(q, 1))
    hoop(w, c - v * 26, v, UP, 78, 20, 17, 15, (C, C, A))
    for k in range(6):
        a = math.tau * k / 6
        o = UP * math.cos(a) + S * math.sin(a)
        o = W.unit(o - v * (o @ v))
        stick(w, c - v * 26 + o * 12, c - v * 26 + o * 72, 11, 11, W.BLUE)
    for i in range(3):
        w.part = "crew"
        d = at(q - 0.09 - 0.1 * (i == 2), 1.0)
        z = (-66, 66, 118)[i]
        p = W.unit(d * r + S * z) * 600
        person(w, p, W.unit(p), v, (B, C, A)[i], (A, B, C)[i], (2.0, 2.0) if i < 2 else (0.4, 1.6), 1.15)
        w.part = "frame"
        w.plate(p - W.unit(p) * 9, W.unit(p), v, (56, 9, 70), W.BLUE)
        stick(w, p - W.unit(p) * 14, W.unit(p) * 480, 17, 17, B)


def beach(w):
    w.part = "sand"
    m = 17
    for j in range(m):
        q = -SH + 2 * SH * (j + 0.5) / m
        o = at(q, 1.0)
        v = W.unit(at(q + 0.01, 1) - o)
        up_ = 26 * (1 - (q / SH) ** 2)
        for i in range(9):
            z = -400 + 100 * i
            if abs(q) < 0.06 and i == 5:                          # the steps are in here
                continue
            w.plate(o * (SEA + 4 + up_) + S * z, W.unit(o + v * 0.12 * q / SH), v, (97, 9, 2 * SH * SEA / m * 0.98), C if (i + j) % 4 else W.BLUE)
    top = SEA + 32
    w.part = "step"
    for i in range(16):
        w.plate(at(0.0, top - 8 - 14 * i) + S * (100 - 11 * i), UP, S, (40, 6, 13), W.BLUE if i % 2 else A)
    w.part = "hut"                                                # ice creams
    c = at(0.0, top) + S * 186
    for h in range(3):
        for a, b in ((F, S), (S, -F), (-F, -S), (-S, F)):
            for e in (-1, 1):
                w.plate(c + UP * (13 + 23 * h) + a * 36 + b * 18 * e, a, b, (22, 7, 34), (A if e > 0 else W.BLUE) if h != 1 else (B if e > 0 else W.BLUE))
    for h in range(4):
        hoop(w, c + UP * (84 + 13 * h), UP, F, (46, 32, 20, 8)[h], (10, 8, 6, 4)[h], 19, 8, (C, W.BLUE), tilt=(0.7, 0.9, 1.1, 1.3)[h])
    for i in range(20):
        x, z = -0.44 + 0.88 * ((i * 0.618) % 1), -380 + 40 * i
        if abs(z - 186) < 60 or abs(x) < 0.07 and 40 < z < 160:
            continue
        o = at(x, 1.0)
        p = o * (SEA + 9 + 26 * (1 - (x / SH) ** 2)) + S * z
        v = W.unit(at(x + 0.01, 1) - o)
        if i % 3 == 0:
            w.part = "hut"
            w.plate(p + o * 40, v, o, (6, 6, 78), W.BLUE)
            hoop(w, p + o * 78, o, v, 25, 8, 5, 34, (B, W.BLUE), tilt=1.2, flat=1)
            w.plate(p + v * 26 + o * 4, o, v, (24, 5, 50), A)
        else:
            w.part = "crew"
            person(w, p, o, v * (1 if x > 0 else -1), (A, B)[i % 2], (B, C)[i % 2], (2.6, 0.4) if i % 4 == 1 else (0.4, 0.4), 0.85 if i % 2 else 0.55)
    for j, q in enumerate((1.3, 2.35, 4.05, 5.1)):                # they think that it is the wind
        o = at(q, 1.0)
        v = W.unit(at(q + 0.01, 1) - o)
        p = o * (SEA + swell(q)[0] + 14) + S * (-170, 130, -60, 200)[j]
        w.part = "boat"
        for e in (-1, 1):
            w.plate(p + S * 13 * e, W.unit(S * e - o * 0.5), v, (22, 7, 76), C)
        for k in range(4):
            w.plate(p + o * (28 + 25 * k) + v * 3 * k, S, v, (24, 5, 68 - 17 * k), B if k % 2 else W.BLUE)


def floor(w):
    def paint(d, i, h):
        return ("floor", (B if (i // 2 + h) % 2 else W.BLUE) if abs(d @ S) < 0.45 else (A if (i + h) % 3 == 0 else W.BLUE if (i + h) % 3 == 1 else C), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(7 * q)) < 0.3 and abs(lat) < 0.7 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    beach(w)
    machine(w)
    sea(w)
    floor(w)
    core(w)
    air.fill(w, "gulls", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "crew", "wheel", "rod", "shaft", "step", "hut", "boat", "frame", "foam", "crest", "sand", "sea", "floor", "core", "core")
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
    "whole": look(S * 1090 + UP * 330 + F * 200, UP * 80, 106, UP),
    "under": look(at(1.33, 789, 55), at(1.95, 690, -20), 108, at(1.4, 1.0)),
    "handle": look(at(SH - 0.42, 690, 90), at(SH + 0.12, 650, 0), 104, UP),
    "beach": look(at(-0.42, 1010, -130), at(0.2, 880, 90), 104, UP),
    "waves": look(at(2.2, 1000, 40), at(2.95, 850, 0), 106, at(2.4, 1.0)),
    "far": look(S * 860 - F * 640 - UP * 120, UP * 30, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Swirl", "cytoplasm": ("Tideline", "streams"), "sky": "Witheverything"}
FLORA = [
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amblyrhynchus", "Space", 4), ("Tridacna", "Time", 4), ("Fregata", "Charge", 4), ("Eunice", "Mass", 4), ("CoconutCrab", "Space", 4))]
HIVES = []
