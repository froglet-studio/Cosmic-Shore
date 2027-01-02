"""A cliff that fell over and is having its knee looked at by the sea
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cliffplaster"
SEED = 4909
NAME = "This Might Sting"
DESCRIPTION = "The cliff has fallen over on the gravel. The sea is going to have to put something on it. This might sting. The cliff would like to hold on to somebody, and it has got hold of the nearest hill."
ORIGIN = {
    "maker": "a cliff, that was told not to run",
    "today": "one knee",
    "needs": "a sea, with a clean flannel",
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


def slab(w, a, b, wide, deep, side, hues, part, tile=40):
    """a limb, cut out of rock in courses: from a to b, wide along side"""
    v = b - a
    L = float(np.linalg.norm(v))
    v = v / L
    f = W.unit(np.cross(side, v))
    s = np.cross(v, f)
    n = max(2, round(L / tile))
    kx, ky = max(1, round(wide / 44)), max(1, round(deep / 44))
    for h in range(n):
        c = a + v * L * (h + 0.5) / n
        k = 1 + 0.07 * (-1) ** h
        hue = hues[h % len(hues)]
        for e in (-1, 1):
            for i in range(kx):
                w.part = part
                w.plate(c + f * e * deep * 0.5 * k + s * wide * k * ((i + 0.5) / kx - 0.5), f, v, (wide / kx * 0.95, 13, L / n * 0.94), hue if (i + h) % 5 else W.BLUE)
            for i in range(ky):
                w.part = part
                w.plate(c + s * e * wide * 0.5 * k + f * deep * k * ((i + 0.5) / ky - 0.5), s, v, (deep / ky * 0.8, 13, L / n * 0.94), hue)


def rest(w):
    hu = (C, C, B)
    # it is sitting on the gravel where it landed
    slab(w, P(-196, 0, 30), P(-226, 0, 340), 236, 150, S, hu, "rock", 44)
    slab(w, P(-224, 0, 352), P(-206, 0, 540), 176, 150, S, hu, "head", 42)
    for i in range(5):                                            # its grass is all over the place
        for j in range(4):
            w.part = "grass"
            w.plate(P(-206 + 44 * (j - 1.5), 42 * (i - 2), 560 + 7 * math.sin(3 * i + 2 * j)), W.unit(UP + S * 0.3 * math.sin(4 * i + j) + F * 0.3 * math.cos(3 * j + i)), F, (40, 22, 42), A)
    fc = P(-122, 0, 455)
    for e in (-1, 1):
        w.part = "face"
        w.plate(fc + S * 40 * e + UP * 14, F, W.unit(S * e - UP * 0.25), (23, 12, 42), W.BLUE)
        w.plate(fc + S * 36 * e + UP * 6 + F * 10, F, UP, (13, 10, 15), B)
        w.plate(fc + S * 44 * e + UP * 50, F, W.unit(S * e - UP * 0.6), (10, 14, 46), B)
        for m in range(4):                                        # there are gulls coming out of its eyes
            w.part = "tear"
            c = fc + S * (62 + 13 * m) * e - UP * (24 + 44 * m) + F * (24 + 20 * m)
            w.plate(c, UP, F, (12, 13, 23), W.BLUE)
            for g in (-1, 1):
                w.plate(c + S * 17 * g + UP * 6, W.unit(UP - S * g * 0.4), S, (13, 6, 25), W.BLUE)
    for m in range(5):
        a = math.pi * (m + 0.5) / 5
        w.part = "face"
        w.plate(fc - UP * (62 - 20 * math.sin(a)) + S * 38 * math.cos(a), F, W.unit(S * math.sin(a) + UP * math.cos(a) * 0.8), (11, 12, 21), B)
    kn = P(70, -86, 250)                                          # that is the knee
    slab(w, P(-130, -80, 90), kn - F * 30 - UP * 24, 96, 92, S, (C, B), "leg")
    slab(w, kn + F * 12 - UP * 40, P(130, -92, low(130, -92) + 44), 86, 80, S, (C, C), "leg")
    slab(w, P(-120, 84, 66), P(230, 110, low(230, 110) + 60), 92, 84, S, (C, C, B), "leg")
    for x, y in ((190, -92), (262, 112)):
        q = W.unit(P(x, y, low(x, y)))
        slab(w, q * (R + 44), q * (R + 60) + F * 74 + UP * 26, 74, 60, S, (B,), "boot", 36)
    orb(w, kn, UP, F, 62, ((C,), (C,)), "leg", 6, 32)
    nk = W.unit(F * 0.75 + UP * 0.75)
    for m in range(19):                                           # it has got gravel in it
        a = 2.4 * m
        r = 9.5 * math.sqrt(m)
        x = np.cross(S, nk)
        w.part = "graze"
        w.plate(kn + nk * (74 - 0.012 * r * r) + S * r * math.cos(a) + x * r * math.sin(a), W.unit(nk + 0.012 * (S * r * math.cos(a) + x * r * math.sin(a))), S, (15, 11, 15), B if m % 4 else W.BLUE)
    for m in range(9):                                            # the sea is going to have to put something on it
        for j in range(11):
            t = m / 8
            b = 0.12 * j + 0.05
            c0 = P(420, -330 + 40 * m, low(420, -330 + 40 * m) + 20)
            rr = 330 * (1 - 0.45 * abs(t - 0.55))
            q = c0 + UP * rr * math.sin(b * 1.55) + (-F) * rr * 0.62 * (1 - math.cos(b * 1.55)) + F * 60
            tn = W.unit(UP * math.cos(b * 1.55) - F * 0.62 * math.sin(b * 1.55))
            w.part = "sea"
            w.plate(q, np.cross(S, tn), tn, (39, 14, rr * 0.18), (A if (m + j // 3) % 4 else B) if j < 10 else W.BLUE)
    sf = P(455, -150, 176)
    for e in (-1, 1):
        w.part = "face"
        w.plate(sf + S * 42 * e + UP * 34 - F * 6, -F, UP, (26, 12, 34), W.BLUE)
        w.plate(sf + S * 38 * e + UP * 28 - F * 18, -F, UP, (12, 10, 14), C)
    w.part = "face"
    w.plate(sf - UP * 22 - F * 6, -F, S, (9, 11, 40), C)
    tube(w, [P(440, -210, 150), P(340, -230, 230), P(240, -170, 330), kn + nk * 140], 21, (A, A, W.BLUE), "seaarm", 27)
    puff(w, kn + nk * 116, nk, S, 40, W.BLUE, "wool", 9, 0.8, 34, W.BLUE)  # this might sting
    bt = W.unit(P(250, -300, low(250, -300)))
    for h in range(6):                                            # out of this
        r = (44, 46, 46, 42, 21, 20)[h]
        w.part = "bottle"
        hoop(w, bt * (R + 34 + 30 * h), bt, F, r, max(5, round(math.tau * r / 28)), 29, 10, ((B,), (B,), (W.BLUE, B), (B,), (B,), (C,))[h], tilt=(0, 0, 0, 0.3, 0, 0)[h], off=h % 2)
    for a in (0.7, -0.7):                                         # and there is a plaster ready, a big one
        for m in range(-3, 4):
            c = P(180 + 34 * m * math.cos(a), 330 + 34 * m * math.sin(a), 0)
            d = W.unit(P(180 + 34 * m * math.cos(a), 330 + 34 * m * math.sin(a), low(180, 330)))
            v = turned(d, F * math.cos(a) + S * math.sin(a))
            w.part = "plaster"
            if a < 0 and abs(m) < 2:
                continue
            w.plate(d * (R + 40), d, v, (74, 11, 33), W.BLUE if abs(m) < 1 else C)
    hl = P(-60, 236, low(-60, 236) + 20)                          # it would like to hold on to somebody
    for h in range(6):
        r = 84 - 11 * h
        w.part = "small"
        hoop(w, hl + UP * 36 * h, W.unit(UP + S * 0.12), F, r, max(5, round(math.tau * r / 38)), 39, 14, (A, A, W.BLUE), tilt=0.3 + 0.08 * h, off=h % 2)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hl + UP * 128 + F * 50 + S * 17 * e, F, UP, (18, 10, 21), W.BLUE)
        w.plate(hl + UP * 128 + F * 57 + S * 17 * e, F, UP, (7, 8, 9), B)
    tube(w, [P(-210, 124, 290), P(-150, 230, 230), P(-60, 336, 150), P(26, 262, 118), P(20, 190, 112)], 26, (C, C, W.BLUE), "arm", 33)
    tube(w, [P(-210, -124, 290), P(-190, -200, 190), P(-250, -240, 60)], 26, (C, C, W.BLUE), "arm", 33)
    for i in range(110):                                          # there is gravel for miles
        a = 2.399 * i
        r = 0.17 + 0.075 * math.sqrt(i)
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        w.part = "gravel"
        w.plate(d * (R + 25), W.unit(d + 0.4 * F * math.sin(i) + 0.4 * S * math.cos(2 * i)), turned(d, F + S * math.sin(i)), (24, 20, 29), (B, W.BLUE, C, B)[i % 4])

    def clear(d1, x, z):
        return d1 @ UP > 0.56

    def put(k, d1, x, z):                                         # the others have all stopped playing
        f1 = turned(d1, UP)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 4 == 0:
            slab(w, c1 + d1 * 4, c1 + d1 * (96 + 14 * (k % 3)), 80, 56, s1, ((A, B), (B, B, A), (C, B))[k // 4 % 3], "peer", 36)
            for i in range(2):
                w.part = "grass"
                w.plate(c1 + d1 * (114 + 14 * (k % 3)) + s1 * 42 * (i - 0.5), d1, f1, (40, 16, 64), A)
                w.part = "face"
                w.plate(c1 + d1 * 76 + f1 * 40 + s1 * 32 * (i - 0.5), f1, d1, (13, 9, 19), W.BLUE)
        elif k % 4 == 2:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 4 % 3], C, 1, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", ((B if d1 @ UP > 0.56 else A) if (h // 2) % 3 else (W.BLUE if d1 @ UP > 0.56 else C)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "scissors", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "face", "tear", "graze", "wool", "plaster", "bottle", "grass", "boot", "leg", "arm", "seaarm", "head", "rock", "small", "sea", "gravel", "peer", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(160, 760, 400), P(40, -20, 230), 108, UP),
    "cliff": look(P(230, 60, 400), P(-190, 0, 380), 108, UP),
    "knee": look(P(120, 150, 420), P(90, -110, 270), 104, UP),
    "sea": look(P(30, 30, 330), P(460, -170, 210), 110, UP),
    "holding": look(P(230, 420, 300), P(-90, 180, 200), 106, UP),
    "behind": look(P(-640, -330, 330), P(-100, -40, 230), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Closeshave", "cytoplasm": ("Seafront", "clumps"), "sky": "Beacon"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amphiprion", "Space", 4), ("Cotylorhiza", "Charge", 4), ("Eunice", "Time", 4), ("BlanketOctopus", "Mass", 4), ("Murex", "Mass", 4))]
HIVES = []
