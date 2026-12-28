"""A sea that has been asked to hold the end of something and has been standing there since
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "searope"
SEED = 4938
NAME = "Is It All Right to Let Go Now"
DESCRIPTION = "Somebody asked the sea to hold the end of a rope for a moment. That was before the lighthouse. Is it all right to let go now, says the sea."
ORIGIN = {
    "maker": "a sea, that said that it would",
    "today": "a rope",
    "needs": "whoever it was",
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
    return R + 12


def rope(w, p0, p1, n, sag, hue, part="rope", r=15):
    d0 = W.unit((p0 + p1) * 0.5)
    q = [p0 + (p1 - p0) * i / n - d0 * 4 * sag * (i / n) * (1 - i / n) for i in range(n + 1)]
    for i in range(n):
        v = q[i + 1] - q[i]
        w.part = part
        w.plate((q[i] + q[i + 1]) * 0.5, W.unit(np.cross(v, S if abs(W.unit(v) @ S) < 0.9 else F)), W.unit(v), (r, r, float(np.linalg.norm(v)) * 0.96), hue[i % len(hue)])


def rest(w):
    for h in range(11):                                           # it has not liked to move
        q = h / 10
        r = 214 * (1 - q) ** 1.5 + 74 - 8 * q
        w.part = "sea"
        hoop(w, P(0, 0, -24 + 35 * h), UP, F, r, max(8, round(math.tau * r / 43)), 37, 15, (A, A, A, W.BLUE), tilt=0.62 * (1 - q) ** 1.4 + 0.02, off=h % 2)
    hd = P(0, 0, 408)
    orb(w, hd, UP, F, 82, ((A,), (A, A, W.BLUE)), "sea", 7, 34)
    for i in range(15):                                           # there is a nest in its hair
        a = math.tau * i / 15
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "foam"
        w.plate(hd + UP * (72 + 10 * (i % 2)) + o * 50, W.unit(o + UP * 0.4), W.unit(UP * 0.8 + o * (0.4 + 0.4 * (i % 2))), (22, 12, 42), W.BLUE)
    for i in range(8):
        a = math.tau * i / 8
        w.part = "nest"
        w.plate(hd + UP * 100 + (F * math.cos(a) + S * math.sin(a)) * 26, W.unit(F * math.cos(a) + S * math.sin(a) - UP * 0.4), -F * math.sin(a) + S * math.cos(a), (16, 9, 24), C)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + W.unit(F + S * 0.36 * e + UP * 0.10) * 95, F, UP, (25, 13, 28), W.BLUE)
        w.plate(hd + W.unit(F + S * (0.36 * e + 0.08) + UP * 0.10) * 105, F, UP, (12, 10, 15), B)
        w.plate(hd + W.unit(F + S * 0.40 * e + UP * 0.50) * 95, F, W.unit(S * e - UP * 0.4), (9, 12, 34), B)
    w.part = "face"
    w.plate(hd + W.unit(F - UP * 0.38) * 95, F, S, (10, 12, 38), B)
    h1 = P(60, 226, 276)                                          # this is the end that it was given
    tube(w, [P(0, 66, 300), P(20, 156, 236), h1], 25, (A, A, W.BLUE), "sea", 28)
    h2 = P(110, -96, 176)                                         # the other hand has gone to sleep
    tube(w, [P(0, -66, 300), P(20, -150, 230), h2], 25, (A, A, W.BLUE), "sea", 28)
    for m in range(4):
        w.part = "sea"
        w.plate(h1 + S * 20 + UP * 10 * (m - 1.5) + F * 16, F, W.unit(S + F * 0.2), (12, 13, 34), A)
    N = 17                                                        # it goes a long way, you can go and look
    pp = [h1 + S * 34]
    for i in range(1, N):
        t = 0.45 + (math.tau - 1.00) * i / N
        d = UP * math.cos(t) + S * math.sin(t)
        pp.append(W.unit(d + F * 0.14 * math.sin(2.7 * i)) * (R + 208))
    pp.append(P(30, -218, 40))                                    # yes, it is that one
    for i in range(N):
        rope(w, pp[i], pp[i + 1], 6, 46, (C, C, W.BLUE))
        if 0 < i:                                                 # people have been leaning things on it
            d = W.unit(pp[i])
            f = turned(d, F)
            s = np.cross(d, f)
            for m in range(5):
                w.part = "post"
                w.plate(d * (R + 32 + 37 * m), f, d, (17, 17, 36), B if m % 2 else W.BLUE)
            for q in (-1, 1):
                w.part = "post"
                w.plate(d * (R + 100) + f * 26 * q, W.unit(np.cross(d, f)), W.unit(d - f * 0.5 * q), (10, 10, 120), B)
            mid = (pp[i] + pp[i + 1]) * 0.5
            dm = W.unit(mid)
            along = W.unit(pp[i + 1] - pp[i])
            o = np.cross(dm, along)
            for m in range(4):
                c = pp[i] + (pp[i + 1] - pp[i]) * (0.2 + 0.2 * m) - dm * (46 * 4 * (0.2 + 0.2 * m) * (0.8 - 0.2 * m))
                k = (i + m) % 4
                if k == 0:                                        # somebody's washing
                    for h in range(2):
                        w.part = "wash"
                        w.plate(c - dm * (24 + 34 * h), o, dm, (40, 6, 33), (A, W.BLUE)[h] if i % 2 else (B, W.BLUE)[h])
                elif k == 1:                                      # gulls
                    w.part = "gull"
                    w.plate(c + dm * 20, o, W.unit(along + dm * 0.3), (12, 13, 28), W.BLUE)
                    w.plate(c + dm * 31 + along * 15, o, along, (9, 10, 17), C)
                elif k == 2:                                      # a lamp
                    w.part = "wash"
                    w.plate(c - dm * 18, o, dm, (5, 5, 20), W.BLUE)
                    hoop(w, c - dm * 40, dm, o, 13, 6, 24, 7, (C,), tilt=0)
    lh = W.unit(P(-90, -330, low(90, 330)))                       # that was before the lighthouse
    f = turned(lh, F)
    for h in range(9):
        r = 50 - 3 * h
        w.part = "light"
        hoop(w, lh * (R + 34 + 34 * h), lh, f, r, max(6, round(math.tau * r / 30)), 33, 12, (B,) if h % 2 else (W.BLUE,), tilt=0.06, off=h % 2)
    w.part = "light"
    hoop(w, lh * (R + 338), lh, f, 36, 9, 13, 26, (W.BLUE,), tilt=0)
    orb(w, lh * (R + 366), lh, f, 22, ((C,), (C, W.BLUE)), "light", 4, 18)
    for h in range(2):
        hoop(w, lh * (R + 398 + 17 * h), lh, f, 26 - 13 * h, 7 - 2 * h, 22, 8, (B,), tilt=0.8)
    for i in range(12):                                           # there is a harbour round its feet now
        a = 0.30 * i - 1.55
        r = 0.66 + 0.05 * (i % 2)
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        if d @ lh > 0.93 or d @ W.unit(P(30, -218, 0)) > 0.96:
            continue
        g = turned(d, -UP)
        hs(w, d * (R + 22), d, g, (B, W.BLUE, C)[i % 3], (C, B, B)[i % 3], 1 + i % 2, 0.95, A)
    for i in range(21):                                           # and it has got limpets
        a = 2.399 * i
        z = 10 + 9 * i
        q = (z + 24) / 350
        r = 214 * (1 - q) ** 1.5 + 74 - 8 * q + 12
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "limpet"
        hoop(w, P(0, 0, z) + o * r, W.unit(o + UP * (1 - q)), UP, 13, 5, 18, 8, (C, W.BLUE), tilt=0.9)

    def clear(d1, x, z):
        return d1 @ UP > 0.58 or abs(float(d1 @ F)) * R < 126

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], (A, C, C)[k // 3 % 3], 1 + k % 2, 1.0, C)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 110, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if d1 @ UP > 0.84 else C if (h // 3) % 2 else B) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else A) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "boat", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "face", "gull", "nest", "foam", "limpet", "wash", "rope", "sea", "light", "post", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(760, 260, 420), P(0, 30, 200), 108, UP),
    "asking": look(P(330, 60, 400), P(0, 20, 390), 106, UP),
    "end": look(P(330, 330, 330), P(40, 190, 270), 104, UP),
    "rope": look(W.unit(UP * 0.55 + S * 0.9 + F * 0.42) * 760, W.unit(UP * -0.25 + S) * 620, 110, W.unit(UP * 0.3 + S)),
    "back": look(W.unit(-UP + F * 0.45 + S * 0.35) * 800, W.unit(-UP - S * 0.25) * 610, 110, -UP),
    "other": look(P(260, -430, 190), P(30, -170, 90), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisallintheneck", "cytoplasm": ("Tideline", "even"), "sky": "Edge"}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpiderCrab", "Mass", 4), ("Porpita", "Charge", 4), ("SandDollar", "Space", 4), ("MantisShrimp", "Time", 4), ("BlanketOctopus", "Mass", 4))]
HIVES = []
