"""A row of bridges leaning over to each other to talk about a boat.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bridgegossip"
SEED = 4869
NAME = "It Had Its Funnel Down"
DESCRIPTION = "They saw it come through at ten past four. It had its funnel down, says the middle one. All of the other bridges have leaned over. The boat has gone very quiet and it is trying to look like a log."
ORIGIN = {
    "maker": "six bridges, all in a row",
    "today": "one boat, coming through at ten past four",
    "needs": "something to talk about",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def rise(d):
    y = abs(float(d @ S)) * R
    return R + 8 + 44 * smooth(120, 185, y)


def bridge(w, t, hue, lean, tall, talk):
    """a bridge that has leaned over, with a face in the middle of it"""
    c, d, f, s = at_(t, 0, 0)
    foot = d * (R + 34)
    up = W.unit(d + f * lean)
    fwd = W.unit(np.cross(s, up)) if np.cross(s, up) @ f > 0 else -W.unit(np.cross(s, up))
    n = 15
    half = 205
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        o = s * math.cos(a) * half + up * math.sin(a) * tall
        g = W.unit(-s * math.sin(a) * half + up * math.cos(a) * tall)
        long = math.pi / n * math.hypot(half * math.sin(a), tall * math.cos(a))
        for e in (-1, 0, 1):
            w.part = "arch"
            w.plate(foot + o + fwd * 31 * e, W.unit(np.cross(g, fwd)), g, (30, 24, long * 0.97), hue if (i + e) % 4 else W.BLUE)
        q = foot + s * math.cos(a) * half * 1.16 + up * (tall + 34 + 14 * math.sin(a))
        if 0 < i < n - 1:
            w.part = "deck"
            w.plate(q, up, s, (92, 12, 30), W.BLUE if i % 2 else hue)
            for e in (-1, 1):
                w.part = "rail"
                w.plate(q + up * 24 + fwd * 44 * e, fwd, up, (8, 8, 35), hue)
                w.plate(q + up * 45 + fwd * 44 * e, up, s, (9, 8, 30), W.BLUE)
            if i % 2 and i != n // 2:                             # it is holding up what it holds up
                h = float((q - foot) @ up) - math.sin(a) * tall
                if h > 46:
                    w.part = "arch"
                    w.plate(foot + o + up * h / 2, fwd, up, (19, 58, h * 0.62), hue)
    for e in (-1, 1):                                             # a face, on the side that is talking
        p = foot + up * (tall - 6) + fwd * 50
        w.part = "face"
        w.plate(p + s * 62 * e, fwd, up, (25, 13, 33), B if hue != B else C)
        w.plate(p + s * 66 * e + up * 38, fwd, W.unit(s * e + up * 0.35 * talk), (13, 13, 58), B if hue != B else C)
    r = 15 + 13 * abs(talk)
    for i in range(8):
        a = math.tau * i / 8
        w.part = "face"
        w.plate(foot + up * (tall - 52) + fwd * 50 + s * math.cos(a) * r * 1.5 + up * math.sin(a) * r, fwd, W.unit(-s * math.sin(a) * 1.5 + up * math.cos(a)), (11, 13, math.tau * r * 1.25 / 8), W.BLUE)
    for h in range(3):                                            # hats
        w.part = "hat"
        hoop(w, foot + up * (tall + 78 + 24 * h), up, fwd, (52, 34, 17)[h], (11, 8, 5)[h], (14, 25, 25)[h], (24, 11, 11)[h], ((C, A, B)[(int(t * 7)) % 3], W.BLUE) if h else ((C, A, B)[int(t * 7) % 3],), tilt=(0, 0.2, 0.9)[h], off=h % 2)
    for e in (-1, 1):
        for h in range(3):
            w.part = "pier"
            w.plate(d * (R + 66 + 27 * h) + s * 268 * e, d, f, (62 - 7 * h, 26, 112 - 9 * h), hue if h % 2 else W.BLUE)


def rest(w):
    BOAT = 0.10
    for i, (t, hue, lean, tall, talk) in enumerate(((-1.62, B, 0.62, 176, 0.5), (-1.08, C, 0.50, 190, 1.0), (-0.52, A, 0.32, 206, 0.3), (0.66, C, -0.34, 204, 0.8), (1.22, B, -0.52, 190, 0.4), (1.78, A, -0.64, 176, 1.0))):
        bridge(w, t, hue, lean, tall, talk)
    c, d, f, s = at_(BOAT, 0, 0)                                  # the boat has gone very quiet
    b = d * (R + 40)
    for m in range(9):
        x = (m - 4) / 4
        half = 47 * (1 - abs(x) ** 2.6 * 0.86)
        for e in (-1, 1):
            for h in range(2):
                w.part = "boat"
                w.plate(b + f * 172 * x + s * (half + 7 * h) * e + d * (4 + 29 * h + 13 * x * x), W.unit(s * e + f * x * 0.4), W.unit(f - s * e * 0.55 * x * abs(x)), (28, 12, 42), B if h == 0 else (A if m % 3 else W.BLUE))
        w.part = "boat"
        w.plate(b + f * 172 * x + d * 36, d, f, (max(12, 2 * half - 10), 9, 41), W.BLUE if m % 2 else A)
    for m in range(4):
        for e in (-1, 1):
            w.part = "cabin"
            w.plate(b + f * (-66 + 36 * m) + s * 29 * e + d * 66, s * e, d, (34, 9, 48), C if m % 2 else W.BLUE)
        w.plate(b + f * (-66 + 36 * m) + d * 94, d, f, (70, 9, 35), C)
    for m in range(4):                                            # it had its funnel down, says the middle one
        w.part = "cabin"
        hoop(w, b + f * (52 - 38 * m) + d * (116 + 5 * m), W.unit(f - d * 0.12), d, 21, 8, 36, 9, (B, W.BLUE) if m == 1 else (B,), tilt=0, off=m % 2)
    for e in (-1, 1):                                             # and it is trying to look like a log
        w.part = "face"
        w.plate(b + f * 186 + s * 15 * e + d * 48, f, d, (10, 11, 15), W.BLUE)
    for m in range(5):
        puff(w, b - f * (110 + 22 * m) + d * (128 + 13 * m), d, f, 13 + 3 * m, W.BLUE, "steam", m, 0.9, 6, W.BLUE)
    for i in range(62):                                           # the river goes all of the way round
        t = math.tau * i / 62
        c0, d0, f1, s0 = at_(t, 0, 0)
        for j in range(-3, 4):
            w.part = "river"
            w.plate(d0 * (R + 23 + 5 * math.sin(2.1 * i + j)) + s0 * 40 * j, W.unit(d0 + f1 * 0.12 * math.cos(2.1 * i + j)), f1, (38, 9, math.tau / 62 * R * 0.96), A if (i + 3 * j) % 5 else W.BLUE)
    for k in range(26):                                           # and there is a queue behind it, listening
        t = 2.3 + 0.13 * k
        if k % 3 == 0:
            c0, d0, f1, s0 = at_(t, 62 * (-1) ** k, 0)
            for m in range(5):
                x = (m - 2) / 2
                for e in (-1, 1):
                    w.part = "boat"
                    w.plate(d0 * (R + 45 + 7 * x * x) + f1 * 40 * x + s0 * (17 - 9 * x * x) * e, W.unit(s0 * e + f1 * 0.4 * x), f1, (24, 8, 21), (C, B)[k % 2])
            w.part = "sail"
            for h in range(4):
                w.plate(d0 * (R + 72 + 30 * h) + f1 * (4 - 5 * h), s0, d0, (62 - 15 * h, 7, 29), (W.BLUE, C, W.BLUE, B)[h] if k % 2 else (B, W.BLUE, B, W.BLUE)[h])

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), abs(d @ S) * R
        near = min(abs(t - q) for q in (-1.62, -1.08, -0.52, 0.66, 1.22, 1.78))
        return y < 214 or near < 0.26 and y < 345

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        c = d * rise(d)
        if k % 4:
            hs(w, c + d * 2, d, f, (B, W.BLUE, C, B)[k % 4], (C, A, B)[k % 3], 1 + k % 3, 1.05, A)
        else:
            k = k // 4
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 104, clear, put)

    def paint(d, i, h):
        y = abs(d @ S) * R
        if y < 128:
            return None
        return ("bank", (C if y < 190 else (B if (h // 2) % 2 else C)) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 5) % 2 else B) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="teapot")
    land.first(w, "face", "hat", "rail", "cabin", "boat", "sail", "steam", "deck", "arch", "pier", "river", "window", "door", "house", "roof", "tree", "bank", "core", "core")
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
    "whole": look(P(30, 1010, 330), P(20, 0, 30), 108, UP),
    "row": look(at_(-0.10, 30, 330)[0], at_(1.0, 0, 190)[0], 110, at_(0.4)[1]),
    "boat": look(at_(0.46, 120, 190)[0], at_(0.0, -10, 110)[0], 108, at_(0.2)[1]),
    "under": look(at_(-1.36, 10, 110)[0], at_(-0.52, 0, 150)[0], 112, at_(-0.9)[1]),
    "faces": look(at_(0.20, -60, 210)[0], at_(-0.62, 0, 200)[0], 104, at_(-0.2)[1]),
    "queue": look(at_(3.0, 0, 210)[0], at_(1.9, 0, 130)[0], 108, at_(2.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisallintheneck", "cytoplasm": ("Tideline", "layers"), "sky": "Horizon"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Frogspawn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beaver", "Space", 2), ("Clawfish", "Mass", 4), ("Pipa", "Time", 4), ("Betta", "Charge", 4), ("Symphysodon", "Time", 4))]
HIVES = []
