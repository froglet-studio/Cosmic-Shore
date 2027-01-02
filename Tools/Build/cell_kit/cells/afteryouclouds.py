"""Two clouds that both want to go through the same gap first.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "afteryouclouds"
SEED = 4741
NAME = "They Have Been There Since Easter"
DESCRIPTION = "Two clouds have met at the only gap in the mountains, and each of them says after you. They have been saying it since Easter. Behind each of them there are forty more, and thunder is sounding its horn. A small one has just gone under."
ORIGIN = {
    "maker": "a cloud, holding the mountains open",
    "today": "the only gap, and it is a narrow one",
    "needs": "one of them to just go",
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


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


def rise(d):
    return R + 12 + 7 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z)) * smooth(0.99, 0.9, d @ UP)


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def peak(w, t, z, r, h, k):
    c, d, f, s = put_(t, z, -4)
    n = max(4, round(h / 38))
    for i in range(n):
        q = (i + 0.5) / n
        a0 = r * (1 - q) ** 0.9 + 9
        m = max(5, round(math.tau * a0 / 46))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m + 0.3 * k
            o = f * math.cos(a) + s * math.sin(a)
            g = a0 * (1 + 0.13 * math.sin(3 * a + k))
            snow = q > 0.68 + 0.08 * math.sin(4 * a + k)
            w.part = "peak"
            w.plate(c + d * h * q + o * g, W.unit(o + d * r / h), W.unit(d - o * r / h), (math.tau * a0 / m * 0.95, 15, h / n * 1.16), W.BLUE if snow else (B if (i * 2 + j) % 7 else C))


def ranges(w):
    """there is only the one"""
    k = 0
    for e in (-1, 1):
        for z, r, h in ((226, 132, 452), (372, 128, 372), (506, 118, 320), (640, 104, 264)):
            for t in (0.0,) if z != 372 else (-0.1, 0.13):
                peak(w, t + 0.05 * math.sin(3 * k), z * e, r, h * (1 - 0.1 * (k % 2)), k)
                k += 1


def cloud(w, c, d, f, k, hue, part, face=False, bow=0.0):
    s = np.cross(d, f)
    v = W.unit(d + f * bow)
    g = np.cross(s, v)
    lumps = ((0, 0, 14, 72), (-14, -78, -4, 50), (-14, 80, -2, 52), (-72, -36, 2, 56), (-74, 42, 6, 54), (34, -42, -16, 40), (34, 44, -16, 40))
    for x, z, y, r in lumps:
        n = 5 if r > 60 else 4
        for i in range(n):
            a = -0.62 + 1.95 * i / (n - 1)
            q = r * math.cos(a)
            m = max(6, round(math.tau * q * k / 38))
            for j in range(m):
                b = math.tau * (j + 0.5 * (i % 2)) / m
                o = g * math.cos(b) + s * math.sin(b)
                at = (x + (o @ g) * q, z + (o @ s) * q, y + r * math.sin(a))
                if any(math.dist(at, (x2, z2, y2)) < r2 * 0.9 for x2, z2, y2, r2 in lumps if (x2, z2) != (x, z)):
                    continue
                if face and r > 60 and o @ g > 0.72 and 0 < i < 4:
                    continue
                w.part = part
                w.plate(c + (g * x + s * z + v * (y + r * math.sin(a)) + o * q) * k, W.unit(o * math.cos(a) + v * math.sin(a)), W.unit(np.cross(v, o)), (1.95 * r * k / (n - 1) * 1.02, 12, math.tau * q * k / m * 0.95), W.BLUE if i == 0 or (i + j) % 6 == 0 else hue)
    if not face:
        return
    w.part = "face"
    for i in range(3):
        for j in (-1, 0, 1):
            w.plate(c + (g * (66 - 7 * abs(j) - 4 * abs(i - 1)) + s * 33 * j + v * (30 * i - 16)) * k, W.unit(g + s * 0.35 * j), v, (33 * k, 12, 29 * k), hue)
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + (g * 80 + s * 22 * e + v * 26) * k, g, v, (19 * k, 11, 23 * k), W.BLUE)
        w.plate(c + (g * 80 + s * 22 * e + v * 23) * k + g * 9, g, v, (8 * k, 8, 10 * k), B)
    w.part = "smile"
    for i in range(5):
        x = (i - 2) / 2
        w.plate(c + (g * 79 + s * 21 * x + v * (-9 + 6 * x * x)) * k, g, W.unit(s + v * 0.6 * x), (7 * k, 10, 11 * k), B)
    for e in (-1, 1):                                             # after you
        p = c + (s * 118 * e + v * 6) * k
        h = (g * 1.0 + s * 0.35 * e + v * 0.25) if e > 0 else (g * 0.5 + s * e * 0.2 - v * 0.7)
        h = W.unit(h)
        for i in range(5):
            w.part = "arm"
            hoop(w, p + h * (14 + 27 * i) * k, h, v if abs(h @ v) < 0.9 else g, (22 - 2 * i) * k, 7, 26 * k, 10, (hue, hue, W.BLUE), tilt=0)
        w.part = "hand"
        for i in range(3):
            w.plate(p + h * 158 * k + s * 12 * (i - 1) * k, v if abs(h @ v) < 0.9 else g, h, (10 * k, 12, 34 * k), W.BLUE)


def meeting(w):
    for e, hue in ((-1, A), (1, C)):
        c, d, f, s = put_(0.47 * e, 0, 236)
        cloud(w, c, d, -f * e, 1.12, hue, "cloud", True, 0.32)
        for k in range(1, 9):                                     # behind each of them there are forty more
            c, d, f, s = put_(e * (0.62 + 0.30 * k), 118 * math.sin(2.1 * k), 190 + 40 * math.sin(1.7 * k))
            cloud(w, c, d, -f * e, 0.72, hue if k % 4 else B, "cloud", k in (1, 2, 4))
        for k in range(1, 7):
            c, d, f, s = put_(e * (0.9 + 0.29 * k), 330 * (-1) ** k, 150 + 30 * math.sin(k))
            cloud(w, c, d, -f * e, 0.5, W.BLUE if k % 2 else hue, "cloud")
    c, d, f, s = put_(1.55, 0, 330)                               # and thunder is sounding its horn
    for i in range(7):
        w.part = "horn"
        r = 11 + 0.75 * i * i
        hoop(w, c + d * 8 * i - f * (20 + 22 * i), W.unit(-f + d * 0.35), d, r, max(6, round(math.tau * r / 24)), 22, 9, (C, W.BLUE) if i == 6 else (C,), tilt=0)
    c, d, f, s = put_(0.02, 6, 44)                                # a small one has just gone under
    cloud(w, c, d, f, 0.36, W.BLUE, "small", True)
    for i in range(6):
        c, d, f, s = put_(-0.12 - 0.07 * i, 8 * math.sin(2 * i), 32)
        w.part = "puff"
        w.plate(c, d, f, (19 - 2 * i, 13 - i, 19 - 2 * i), A)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(t) < 0.52 and d @ UP > -0.1 or abs(t) < 0.9 and abs(y) < 110

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        far = d @ F > 0
        if k % 3:
            hs(w, c + d * 3, d, f, (C, W.BLUE, C)[k % 3] if far else (A, W.BLUE, A)[k % 3], B, 1 + (k * 5 % 4) // 2, 0.97, A if far else C)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 170, clear, put)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        return ("land", ((B if abs(t) < 0.8 or abs(t) > 2.2 else (C if t > 0 else A)) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(math.cos(q)) < 0.2 else ((C if math.cos(q) > 0 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ranges(w)
    meeting(w)
    rest(w)
    core(w)
    land.first(w, "eye", "smile", "hand", "arm", "horn", "puff", "small", "face", "cloud", "peak", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(S * 760 + UP * 1010 + F * 200, UP * 560, 104, UP),
    "gap": look(at_(0.62, 60, 420)[0], at_(-0.3, 0, 230)[0], 106, at_(0.2)[1]),
    "side": look(at_(0.24, 30, 110)[0], at_(-0.42, 0, 240)[0], 108, at_(0.0)[1]),
    "under": look(at_(-0.32, -10, 70)[0], at_(0.35, 0, 160)[0], 110, at_(0.0)[1]),
    "queue": look(at_(0.75, -200, 380)[0], at_(1.6, 0, 210)[0], 106, at_(1.2)[1]),
    "horn": look(at_(1.05, 150, 390)[0], at_(1.55, 0, 330)[0], 106, at_(1.3)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Birdsong", "streams"), "sky": "Pleats"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Teasel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owlfly", "Space", 4), ("Tapejara", "Mass", 2), ("Tipula", "Charge", 4), ("Macroglossum", "Time", 4), ("Colugo", "Space", 4))]
HIVES = []
