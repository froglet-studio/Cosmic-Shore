"""A hill made of forty million old tyres, with one going back down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thatisallofthem"
SEED = 4410
NAME = "It Took Us Eleven Years to Get It Up There"
DESCRIPTION = "Nobody knew what to do with the old tyres, so they put them here. It was a heap, then a hill, and now it has got a name and a car park. Two people have carried the last one all the way up to the top to finish it. They are taking a photograph. Behind them it has begun to roll."
ORIGIN = {
    "maker": "everybody, a little at a time",
    "today": "forty million of the same thing",
    "needs": "two people who like to finish a job",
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


def hill(th):
    return 296 * math.exp(-(th / 0.40) ** 2.0)


def rise(d):
    th = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 8 + hill(th) + (16 * math.sin(5 * (d @ F) + 4 * (d @ S)) if d @ UP < 0.3 else 0)


def spot_(th, q, lift=0.0):
    """on the hill, th from the top and q round it: where, the way out of it, downhill"""
    v = F * math.cos(q) + S * math.sin(q)
    f = lambda t: (UP * math.cos(t) + v * math.sin(t)) * (R + 8 + hill(t))
    p = f(th)
    down = W.unit(f(th + 0.01) - f(max(0.0, th - 0.01)))
    out = W.unit(np.cross(np.cross(UP, v), down)) * -1
    if out @ (UP + v) < 0:
        out = -out
    return p + out * lift, out, down


def tyre(w, c, n, f, r, hue, m=9, fat=0.42, lines=True):
    """n is the way the axle goes"""
    e = W.unit(np.cross(n, f))
    for k in range(m):
        q = math.tau * k / m
        v = f * math.cos(q) + e * math.sin(q)
        t = -f * math.sin(q) + e * math.cos(q)
        w.plate(c + v * r * 0.80, v, t, (r * fat, r * 0.36, math.tau * r * 0.80 / m * 0.93), hue[k % len(hue)])


def heap(w):
    w.part = "tyre"
    n = 0
    for h in range(13):                                           # forty million, give or take
        th = 0.13 + 0.066 * h
        p, out, down = spot_(th, 0)
        per = int(math.tau * np.linalg.norm(p - UP * (p @ UP)) / 78)
        for k in range(per):
            q = math.tau * (k + 0.5 * (h % 2)) / per
            n += 1
            tw = 0.06 * math.sin(3.1 * n)
            c, out, down = spot_(th + 0.012 * math.sin(2.3 * n), q + tw, 19 + 5 * math.sin(1.7 * n))
            s = np.cross(out, down)
            if 0.29 < th < 0.71 and abs(math.sin(q / 2 - 0.15)) < 0.075 * 1.6:    # it is coming this way
                continue
            if n % 7 == 0:                                        # and some of them stand up
                c = c + out * 9
                tyre(w, c, W.unit(s + out * 0.2 * math.sin(n)), out, 36, (W.BLUE,), 9, 0.5)
                continue
            ax = W.unit(out + s * 0.55 * math.sin(2.7 * n) + down * 0.5 * math.cos(1.9 * n))
            tyre(w, c, ax, W.unit(np.cross(ax, s)), 37, (B,) if n % 5 else (B, W.BLUE, B), 9, 0.5)


def last(w):
    """there it goes"""
    q0 = 0.30
    c, out, down = spot_(0.30, q0, 96)
    s = np.cross(out, down)
    w.part = "last"
    n = W.unit(s + out * 0.16)
    f = W.unit(out - n * (out @ n))
    tyre(w, c, n, f, 92, (C,), 18, 0.62)
    for k in range(18):                                           # there is still plenty of grip on it
        q = math.tau * (k + 0.5) / 18
        e = np.cross(n, f)
        v = f * math.cos(q) + e * math.sin(q)
        w.part = "tread"
        for g in (-1, 1):
            w.plate(c + v * 96 + n * 15 * g, v, W.unit(n + np.cross(n, v) * 0.5 * g), (9, 9, 23), W.BLUE)
    for m in (-1, 1):
        for k in range(12):
            q = math.tau * k / 12
            e = np.cross(n, f)
            v = f * math.cos(q) + e * math.sin(q)
            w.part = "tread"
            w.plate(c + v * 68 + n * 31 * m, n * m, np.cross(n, v), (11, 5, 30), W.BLUE if k % 3 else C)
    w.part = "hop"                                                # where it has been
    for k in range(17):
        t = k / 16
        p, o, dn = spot_(0.03 + 0.20 * t, q0, 20 + 74 * abs(math.sin(math.pi * 2 * t)))
        w.plate(p, o, dn, (9, 6, 8), C)


def top(w):
    w.part = "flag"
    p = UP * (R + 8 + hill(0))
    stick(w, p, p + UP * 128, 7, 7, W.BLUE)
    for k in range(4):
        w.plate(p + UP * (116 - 2 * k) + S * (13 + 19 * k), W.unit(F + S * 0.4 * math.cos(2 * k)), S, (30, 4, 18), A if k % 2 else C)
    w.part = "camera"
    c = p - F * 66 + S * 20 - UP * 9
    for k in range(3):
        q = math.tau * k / 3
        stick(w, c + UP * 58, c + (F * math.cos(q) + S * math.sin(q)) * 20, 4, 4, W.BLUE)
    w.plate(c + UP * 65, F, S, (17, 13, 24), A)
    hoop(w, c + UP * 65 + F * 12, F, UP, 7, 6, 8, 4, (C,))
    for g in (-1, 1):                                             # smiling
        person(w, p + S * (18 * g + 6) - F * 9 - UP * 2, UP, -F, (A, C)[g > 0], W.BLUE, ((0.4, 2.6), (2.6, 0.4))[g > 0], 0.92)


def tunnel(w):
    """the children did this"""
    w.part = "arch"
    for k in range(22):
        q = 2.05 + 0.108 * k
        c, out, down = spot_(0.985 + 0.05 * math.sin(0.7 * k), q, 58)
        d2, _, _ = spot_(0.985 + 0.05 * math.sin(0.7 * k + 0.07), q + 0.01, 58)
        n = W.unit(d2 - c)
        f = W.unit(out - n * (out @ n))
        tyre(w, c, n, f, 88, (C,) if k % 2 else (A,), 14, 0.40)
    for k in range(5):
        c, out, down = spot_(0.985, 2.02 + 0.5 * k, 2)
        s = np.cross(out, down)
        person(w, c, out, s if k % 2 else -s, (B, A, C)[k % 3], W.BLUE, (2.6, 2.6), 0.62)


def park(w):
    n = 0
    for h in range(2):
        for k in range(9):
            q = 5.35 + 0.17 * k
            n += 1
            c, out, down = spot_(1.02 + 0.21 * h, q, 4)
            s = np.cross(out, down)
            hue = (C, A, W.BLUE)[(k + h) % 3]
            w.part = "wheel"
            for a in (-23, 23):
                for g in (-1, 1):
                    hoop(w, c + out * 11 + down * a + s * 23 * g, s, out, 11, 7, 7, 5, (B,))
            w.part = "car"
            w.plate(c + out * 24, out, down, (40, 17, 82), hue)
            w.plate(c + out * 41 - down * 4, out, down, (35, 14, 41), W.BLUE if hue != W.BLUE else C)
            if k % 3 == 0:
                person(w, c + s * 38, out, -down, (A, B)[h], C, (0.4, 2.4), 0.66)
    w.part = "sign"
    c, out, down = spot_(0.98, 6.62, 0)
    s = np.cross(out, down)
    for g in (-1, 1):
        stick(w, c + s * 34 * g, c + s * 34 * g + out * 74, 7, 7, B)
    for h in range(2):
        w.plate(c + out * (82 + 25 * h), down, s, (23, 6, 98), C if h else W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.06

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, A)[k % 2], C, 1.0, 1 + k % 2, C)
            return
        w.part = "tree"
        for h in range(3):
            hoop(w, c + d * (52 + 25 * h), d, f, (24, 32, 20)[h], 8, 26, 7, (A,) if d @ S < 0 else (B,), tilt=(-0.4, 0.1, 0.8)[h], off=0.5 * (h % 2))
        stick(w, c, c + d * 44, 10, 10, C)
    spread(w, 104, clear, put)


def field(w):
    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("land", W.BLUE, False, 0)
        if d @ UP > 0.06:
            return ("land", A if (i + h) % 5 else W.BLUE, (i + h) % 4 == 0 and d @ UP < 0.3, 0)
        return ("land", C if d @ S < 0 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    top(w)
    last(w)
    tunnel(w)
    heap(w)
    park(w)
    field(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    top(w)
    last(w)
    tunnel(w)
    heap(w)
    park(w)
    field(w)
    core(w)
    air.fill(w, "wheel", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="car")
    land.first(w, "hat", "arm", "man", "flag", "camera", "last", "tread", "hop", "arch", "wheel", "car", "sign", "tyre", "tree", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 960 + S * 560 + UP * 860, UP * 540, 104, UP),
    "last": look(spot_(0.72, 0.42, 150)[0], spot_(0.24, 0.26, 60)[0], 104, UP),
    "top": look(UP * (R + 420) - F * 190 - S * 60, UP * (R + 350) + F * 60, 104, UP),
    "tunnel": look(spot_(1.03, 2.21, 60)[0], spot_(0.97, 2.60, 58)[0], 104, spot_(1.0, 2.3)[1]),
    "cars": look(spot_(1.34, 5.7, 130)[0], spot_(0.8, 6.0, 20)[0], 104, UP),
    "far": look(-F * 860 - S * 760 + UP * 560, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Motorworks", "cytoplasm": ("Burr", "clumps"), "sky": "Spiral"}
FLORA = [
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.05},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dimetrodon", "Mass", 2), ("Styracosaurus", "Charge", 2), ("Kentrosaurus", "Time", 2), ("Pachycephalosaurus", "Space", 2), ("Stegosaur", "Space", 2))]
HIVES = []
