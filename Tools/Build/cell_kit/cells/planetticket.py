"""A traffic warden writing a ticket for a parked planet
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "planetticket"
SEED = 4889
NAME = "It Has Only Been There Five Minutes"
DESCRIPTION = "A small planet has stopped on a double yellow line. The warden is writing it a ticket, and it is quite a long one. It has only been there five minutes. Its moon has been trying to reverse out."
ORIGIN = {
    "maker": "a small planet, with somewhere to be",
    "today": "two yellow lines",
    "needs": "five minutes",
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


def rest(w):
    c = UP * (R + 262)                                            # it has only been there five minutes
    ax = W.unit(UP + S * 0.35 + F * 0.12)
    e1 = turned(ax, F)
    e2 = np.cross(ax, e1)
    rr = 196
    for h in range(13):
        la = math.pi * ((h + 0.5) / 13 - 0.5)
        r = rr * math.cos(la)
        n = max(5, round(math.tau * r / 48))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = e1 * math.cos(a) + e2 * math.sin(a)
            v = W.unit(o * math.cos(la) + ax * math.sin(la))
            band = (C, C, A, C, W.BLUE, C, A, A, C, W.BLUE, C, C, A)[h]
            w.part = "planet"
            w.plate(c + v * rr, v, W.unit(np.cross(ax, o)), (math.pi * rr / 13 * 0.96, 15, math.tau * r / n * 0.96), band if (i + h) % 7 else W.BLUE)
    for q in range(3):                                            # rings, and one of them is over the kerb
        r = 262 + 40 * q
        n = round(math.tau * r / 50)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            o = e1 * math.cos(a) + e2 * math.sin(a)
            w.part = "ring"
            w.plate(c + o * r, ax, np.cross(ax, o), (37, 9, math.tau * r / n * 0.95), (B, C, B)[q] if i % 5 else W.BLUE)
    for m, (a, la) in enumerate(((0.5, 0.45), (-0.5, 0.45))):     # hazard lights, both on
        v = W.unit(W.unit(F * math.cos(a) + S * math.sin(a)) * math.cos(la) + UP * math.sin(la) - UP * 0.42)
        w.part = "lamp"
        hoop(w, c + v * (rr + 14), v, UP, 26, 8, 16, 14, (B,), tilt=0)
        w.plate(c + v * (rr + 16), v, UP, (30, 14, 30), C if m else W.BLUE)
    for m in range(5):                                            # and a sticker in the window
        w.part = "lamp"
        w.plate(c + W.unit(F + UP * 0.45) * (rr + 13) + S * 23 * (m - 2), W.unit(F + UP * 0.45), S, (31, 9, 21), W.BLUE if m % 2 else B)
    for i in range(110):                                          # two yellow lines, all the way round
        t = math.tau * (i + 0.5) / 110
        k0, d, f1, s1 = at_(t, 0, 0)
        for m in range(5):
            v = W.unit(d * R + s1 * 72 * (m - 2))
            w.part = "road"
            w.plate(v * (R + 20), v, turned(v, f1), (71, 9, 28), B if (i // 2 + m) % 2 else (W.BLUE if m == 2 and i % 4 < 2 else B))
        for m in (-1, 1):
            for q in range(2):
                v = W.unit(d * R + s1 * (142 + 21 * q) * m)
                w.part = "yellow"
                w.plate(v * (R + 30), v, turned(v, f1), (12, 8, 28), C)
            v = W.unit(d * R + s1 * 198 * m)
            w.part = "kerb"
            w.plate(v * (R + 30), v, turned(v, f1), (31, 26, 28), W.BLUE if i % 2 else A)
    d = W.unit(P(330, -150, low(330, -150)))                      # the warden, and it does not make the rules
    g = turned(d, -F + S * 0.3)
    s = np.cross(d, g)
    for e in (-1, 1):
        for h in range(3):
            w.part = "legs"
            w.plate(d * (R + 34 + 40 * h) + s * 25 * e, g, d, (30, 28, 38), B)
        w.part = "legs"
        w.plate(d * (R + 18) + s * 25 * e + g * 17, d, g, (32, 13, 62), W.BLUE)
    for h in range(4):
        w.part = "warden"
        hoop(w, d * (R + 154 + 40 * h), d, g, 54 - 2 * h, 9, 38, 13, (A, A, W.BLUE) if h != 1 else (C,), tilt=0.05, off=h % 2)
    orb(w, d * (R + 344), d, g, 45, ((W.BLUE,), (W.BLUE, C)), "warden", 5, 27)
    for h, r in enumerate((66, 52, 44)):
        w.part = "hat"
        hoop(w, d * (R + 374 + 15 * h), d, g, r, 10, 19, 11, ((A,), (C, B), (A,))[h], tilt=(1.4, 0, 1.2)[h], off=h % 2)
    w.plate(d * (R + 374) + g * 74, d, s, (30, 8, 70), B)
    for e in (-1, 1):
        w.part = "face"
        w.plate(d * (R + 348) + W.unit(g + s * 0.36 * e) * 51, g, d, (9, 9, 12), B)
    w.part = "face"
    w.plate(d * (R + 322) + g * 50, g, s, (6, 9, 27), B)
    pad = d * (R + 262) + g * 116
    w.part = "pad"                                                # it is writing it a ticket
    for a in range(2):
        for h in range(3):
            w.plate(pad + s * 30 * (a - 0.5) + W.unit(d + g * 0.6) * 30 * (h - 1), W.unit(-g + d * 0.6), s, (29, 9, 29), W.BLUE)
    for h in range(5):                                            # and it is quite a long one
        w.plate(pad + W.unit(d + g * 0.6) * -52 - d * 27 * h + g * 9 * math.sin(h), W.unit(g + d * 0.3 * math.cos(h)), d, (46, 6, 26), C if h % 2 else W.BLUE)
    tube(w, [d * (R + 290) + s * 60, d * (R + 228) + s * 82 + g * 50, pad + s * 36 - g * 8], 14, (A, W.BLUE), "warden", 16)
    tube(w, [d * (R + 290) - s * 60, d * (R + 246) - s * 82 + g * 40, pad - s * 26 + d * 32 - g * 22], 14, (A, W.BLUE), "warden", 16)
    w.part = "face"
    w.plate(pad - s * 14 + d * 40 - g * 10, s, W.unit(d - g * 0.5 - s * 0.4), (8, 8, 52), C)
    m0 = P(-330, 60, 118)                                         # its moon has been trying to reverse out
    orb(w, m0, UP, -F, 70, ((A, A, W.BLUE), (A,)), "moon", 6, 34)
    for e in (-1, 1):
        w.part = "lamp"
        w.plate(m0 - F * 74 + S * 34 * e, F, UP, (17, 13, 17), C)
    for i in range(9):
        w.part = "skid"
        v = W.unit(P(-160 - 26 * i, 60 + 44 * math.sin(0.9 * i), low(-160 - 26 * i, 60)))
        w.plate(v * (R + 31), v, turned(v, F + S * math.cos(0.9 * i)), (15, 6, 27), W.BLUE)
    for i in range(11):                                           # everybody who has had to stop behind it
        t = -1.24 - 0.30 * i
        k0, d1, f1, s1 = at_(t, 74 * (1 if i % 2 else -1), 0)
        r = 40 + 11 * (i % 3)
        orb(w, d1 * (R + 44 + r), d1, f1, r, (((B, B, W.BLUE), (B, C)), ((C, C, W.BLUE), (C, A)), ((A, A, W.BLUE), (A, A)))[i % 3], "small", 5, 28)
        for e in (-1, 1):
            w.part = "lamp"
            w.plate(d1 * (R + 40 + r) + f1 * (r + 7) + s1 * r * 0.4 * e, f1, d1, (12, 9, 12), C if i % 3 != 1 else B)
        if i % 3 == 0:
            w.part = "ring"
            hoop(w, d1 * (R + 44 + r), W.unit(d1 + s1 * 0.4), f1, r * 1.55, 14, 17, 6, (W.BLUE, C), tilt=1.57)
    for i in range(8):                                            # and the signs do say
        k0, d1, f1, s1 = at_(0.62 + 0.7 * i, 232, 0)
        for h in range(5):
            w.part = "sign"
            w.plate(d1 * (R + 34 + 38 * h), f1, d1, (12, 12, 36), W.BLUE)
        w.part = "sign"
        hoop(w, d1 * (R + 252), f1, d1, 44, 12, 14, 19, (B,), tilt=0)
        for m in range(3):
            w.plate(d1 * (R + 252) + W.unit(d1 + s1) * 23 * (m - 1), f1, W.unit(d1 + s1), (17, 8, 21), C)

    def clear(d, x, z):
        return d @ UP > 0.62 or abs(math.asin(max(-1, min(1, float(d @ S)))) * R) < 270

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3:
            hs(w, c + d * 2, d, f, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 3 // 2, 1.0, (A, B)[k // 3 % 3 == 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 114, clear, put)
    ground(w, rise, 52, lambda d, i, h: None if abs(math.asin(max(-1, min(1, float(d @ S)))) * R) < 176 else ("land", (A if (h // 4) % 2 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "letter", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="car")
    land.first(w, "face", "pad", "lamp", "hat", "legs", "warden", "sign", "ring", "planet", "moon", "small", "skid", "yellow", "kerb", "road", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(760, -430, 420), P(0, 0, 230), 108, UP),
    "warden": look(P(180, -360, 330), P(330, -120, 250), 106, UP),
    "under": look(P(330, 130, 60), P(-60, -20, 190), 112, UP),
    "rings": look(P(-60, -430, 330), P(20, 60, 270), 108, UP),
    "moon": look(P(-560, 190, 130), P(-250, 0, 170), 106, UP),
    "queue": look(at_(-1.0, 0, 260)[0], at_(-2.0, 0, 90)[0], 108, at_(-1.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Orbits", "cytoplasm": ("Midnight", "streams"), "sky": "Gauze"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bathypterois", "Mass", 4), ("Tomopteris", "Space", 4), ("SeaAngel", "Charge", 4), ("MoonMoth", "Time", 4), ("VampireSquid", "Mass", 4))]
HIVES = []
