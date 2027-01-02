"""The tide has come up the stairs in the night for another glass of water
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonstairs"
SEED = 4922
NAME = "That Is the Fourth Glass of Water"
DESCRIPTION = "The tide has come up the stairs again in the night. It would like a glass of water. The moon has got up and is standing on the landing in its dressing gown. That is the fourth glass of water, it says."
ORIGIN = {
    "maker": "a tide, that cannot sleep",
    "today": "a moon, in a dressing gown",
    "needs": "a glass, a small one",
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
    a = math.acos(max(-1.0, min(1.0, float(d @ W.unit(UP * 0.35 - F)))))
    return R + 12 + 20 * math.sin(9 * a) * (1 if a < 1.0 else 0)


def glass(w, c, u, f, r, h, full):
    n = max(5, round(math.tau * r / 22))
    for m in range(3):
        w.part = "glass"
        hoop(w, c + u * h * (m + 0.5) / 3, u, f, r * (0.8 + 0.1 * m), n, h / 3 * 0.94, 7, (W.BLUE,) if m != 1 or not full else (A,), tilt=-0.1, off=m % 2)


def rest(w):
    N = 10                                                        # fourteen up, and it knows which one creaks
    st = [(-300 + 45 * i, 6 + 20 * i) for i in range(N)]
    for i, (x, z) in enumerate(st):
        for j in range(8):
            y = 41 * (j - 3.5)
            w.part = "stair"
            w.plate(P(x + 22, y, z), UP, S, (45, 13, 40), B if (i + j) % 6 else W.BLUE)
            w.plate(P(x, y, z - 12), F, S, (13, 11, 40), W.BLUE if (i + j) % 3 else B)
    X1, Z1 = 150, 6 + 20 * N                                      # the landing
    for i in range(6):
        for j in range(8):
            w.part = "stair"
            w.plate(P(X1 + 22 + 45 * i, 41 * (j - 3.5), Z1), UP, S, (43, 13, 40), (C if 1 < j < 6 and 0 < i < 5 else B) if (i + j) % 5 else W.BLUE)
    for i in range(16):                                           # the wall, with everybody on it
        x = -320 + 48 * i
        z0 = max(low(x, 180), -240)
        zt = max(6, min(Z1, 6 + 20 * (x + 300) / 45)) + 230
        n = max(3, round((zt - z0) / 48))
        for h in range(n):
            w.part = "wall"
            w.plate(P(x, 184, z0 + (zt - z0) * (h + 0.5) / n), S, UP, (46, 13, (zt - z0) / n * 0.95), A if (i + h) % 5 else W.BLUE)
    for i in range(6):                                            # it is the family, they are all lakes
        x = -230 + 92 * i
        z = max(6, min(Z1, 6 + 20 * (x + 300) / 45)) + 142
        c = P(x, 171, z)
        for e in (-1, 1):
            w.part = "frame"
            w.plate(c + F * 34 * e, S, UP, (9, 14, 84), C)
            w.plate(c + UP * 42 * e, S, F, (9, 14, 60), C)
        for m in range(3):
            w.plate(c - UP * (12 + 9 * m) + S * 3, S, F, (7, 10, 50 - 9 * m), W.BLUE if m % 2 else B)
        if i % 2:
            w.plate(c + UP * 16 + F * 10 + S * 3, S, UP, (15, 10, 15), C)
    for i in range(N * 2):                                        # and the banister
        x = -300 + 22.5 * i
        z = 6 + 20 * (x + 300) / 45
        w.part = "rail"
        w.plate(P(x, -166, z + 46), S, UP, (9, 9, 88), W.BLUE if i % 2 else C)
        if i % 2:
            w.plate(P(x, -166, z + 96), W.unit(UP * 45 - F * 20), W.unit(F * 45 + UP * 20), (22, 15, 56), C)
    orb(w, P(-318, -166, 118), UP, F, 27, ((C,), (W.BLUE,)), "rail", 4, 20)
    for i in range(N + 1):                                        # it has come up the middle, on tiptoe
        x = -330 + 45 * i
        z = 26 + 20 * max(0, (x + 300)) / 45
        for j in range(5):
            y = 44 * (j - 2)
            w.part = "sea"
            v = W.unit(F * 45 + UP * 20)
            w.plate(P(x, y + 8 * math.sin(i), z + 12 * math.sin(1.7 * i + j) + 8 * (2 - abs(j - 2))), W.unit(UP * 45 - F * 20 + S * 0.25 * 45 * (j - 2) * 0.5), v, (42, 12, 55), (A, A, W.BLUE)[(i + 2 * j) % 3])
    hx, hz = 146, Z1 + 20                                         # that is as much of it as would come
    for h in range(9):
        t = h / 8
        r = 96 - 40 * t
        w.part = "sea"
        hoop(w, P(hx - 8 * math.sin(3 * t), 0, hz + 26 * h), UP, F, r, max(6, round(math.tau * r / 38)), 28, 13, (A, A, W.BLUE), tilt=0.1, off=h % 2)
    hd = P(hx + 6, 0, hz + 258)
    orb(w, hd, UP, F, 58, ((A,), (A, A, W.BLUE)), "sea", 6, 30)
    for i in range(13):                                           # its hair is standing up
        a = math.tau * i / 13
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "foam"
        w.plate(hd + UP * 58 + o * 30 + UP * 14 * (i % 2), W.unit(o + UP * 0.2), W.unit(UP + o * 0.6), (16, 11, 36), W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + W.unit(F + S * 0.38 * e + UP * 0.14) * 70, F, UP, (17, 11, 24), C)
        w.plate(hd + W.unit(F + S * 0.36 * e + UP * 0.22) * 79, F, UP, (9, 9, 11), B)
        w.plate(hd + W.unit(F + S * 0.40 * e + UP * 0.58) * 70, F, W.unit(S * e - UP * 0.5), (8, 11, 26), B)
    w.part = "face"
    w.plate(hd + W.unit(F - UP * 0.40) * 70, F, S, (10, 11, 20), C)
    arm = [P(hx + 20, -70, hz + 176), P(hx + 74, -84, hz + 150), P(hx + 128, -56, hz + 196)]
    tube(w, arm, 15, (A, W.BLUE), "sea", 22)
    glass(w, arm[2] + UP * 14, UP, F, 26, 60, 0)
    mc = P(X1 + 206, 26, Z1 + 12)                                 # the moon has got its dressing gown on
    for h in range(4):
        r = (88, 80, 74, 62)[h]
        w.part = "gown"
        hoop(w, mc + UP * (22 + 38 * h), UP, F, r, max(8, round(math.tau * r / 38)), 40, 14, (B, B, W.BLUE) if h != 2 else (C,), tilt=0.12, off=h % 2)
    mh = mc + UP * 262
    orb(w, mh, UP, F, 100, ((C, C, C, W.BLUE), (C,)), "moon", 8, 36)
    for i, (la, lo) in enumerate(((0.5, 1.5), (-0.3, 2.0), (0.2, -1.9), (-0.5, -1.4), (0.7, 2.7))):
        o = W.unit(-F * math.cos(la) * math.cos(lo) + S * math.cos(la) * math.sin(lo) + UP * math.sin(la))
        w.part = "face"
        hoop(w, mh + o * 113, o, UP, 13, 5, 16, 8, (W.BLUE,), tilt=1.2)
    g = W.unit(-F - UP * 0.06)
    for e in (-1, 1):                                             # its eyes are not open properly
        w.part = "face"
        w.plate(mh + W.unit(g + S * 0.36 * e + UP * 0.10) * 113, g, S, (12, 13, 34), B)
        w.plate(mh + W.unit(g + S * 0.36 * e - UP * 0.04) * 113, g, S, (9, 13, 25), W.BLUE)
        tube(w, [mc + UP * 146 + S * 66 * e, mc + UP * 100 + S * 104 * e - F * 20, mc + UP * 74 + S * 62 * e - F * 78], 15, (B, W.BLUE), "gown", 23)
        w.part = "gown"
        w.plate(mc + S * 40 * e - F * 96 - UP * 2, UP, F, (38, 20, 62), A)
    w.part = "face"
    w.plate(mh + W.unit(g - UP * 0.42) * 113, g, S, (10, 13, 40), B)
    for h in range(6):                                            # and its hat
        t = h / 5
        w.part = "gown"
        hoop(w, mh + UP * (74 + 27 * h - 16 * h * t) + S * 78 * t * t, W.unit(UP + S * 1.6 * t), F, 78 - 62 * t, max(5, round(math.tau * (78 - 62 * t) / 32)), 30, 12, (B, W.BLUE) if h % 2 else (B,), tilt=0.6, off=h % 2)
    orb(w, mh + UP * 112 + S * 112, UP, F, 19, ((A,), (A,)), "gown", 4, 17)
    for i in range(3):                                            # one, two, three
        glass(w, P(X1 + 60 + 44 * i, 128, Z1 + 9), UP, F, 18, 46, 0)
    for i in range(9):                                           # everything that it brought up with it
        x, y = -300 + 45 * i + 20, (-1) ** i * (118 + 14 * (i % 3))
        z = 6 + 20 * i + 14
        w.part = "shell"
        if i % 3 == 0:
            for m in range(5):
                a = math.tau * m / 5 + i
                w.plate(P(x, y, z) + (F * math.cos(a) + S * math.sin(a)) * 17, UP, F * math.cos(a) + S * math.sin(a), (13, 9, 27), C)
        else:
            hoop(w, P(x, y, z + 6), W.unit(UP + F * 0.5), S, 15, 5, 19, 8, (C, W.BLUE), tilt=0.7)
    for i in range(15):                                           # the harbour, which has nothing in it now
        a = math.pi + 0.20 * (i - 7)
        r = 1.02 + 0.16 * (i % 3)
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        f = turned(d, S + F * math.sin(2 * i))
        s = np.cross(d, f)
        ln = W.unit(d + s * 0.55 * (-1) ** i)
        x = np.cross(ln, f)
        c = d * (R + 48)
        for m in range(4):
            for e in (-1, 1):
                w.part = "boat"
                w.plate(c + f * 30 * (m - 1.5) + x * e * (24 - 8 * abs(m - 1.5)) + ln * 4, W.unit(x * e - ln * 0.5), f, (31, 9, 29), (B, C, W.BLUE)[i % 3])
        for m in range(3):
            w.part = "boat"
            w.plate(c + ln * (30 + 33 * m), f, ln, (8, 8, 32), W.BLUE)
        w.plate(c + ln * 78 + f * 22, x, ln, (36, 7, 46), W.BLUE if i % 3 else C)

    def clear(d1, x, z):
        a = d1 @ F
        return d1 @ UP > 0.55 or a < -0.35 or abs(d1 @ S) < 0.24 and a < 0.3 and d1 @ UP > 0

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, C)[k % 4 % 3], C, 1 + k % 3 // 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 114, clear, put)

    def paint(d1, i, h):
        if d1 @ F < -0.30:                                        # sand, all the way to the horizon
            return ("land", C if (i + 2 * h) % 7 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (B if (h // 3) % 2 else A) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "cup", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "face", "glass", "shell", "foam", "frame", "gown", "moon", "sea", "rail", "stair", "wall", "boat", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(-300, -740, 380), P(40, 0, 180), 108, UP),
    "landing": look(P(240, -370, 420), P(240, 0, 390), 108, UP),
    "up": look(P(-300, -60, 170), P(160, 10, 350), 106, UP),
    "down": look(P(240, -130, 470), P(-300, 0, 20), 112, UP),
    "tide": look(P(290, -170, 470), P(146, 10, 450), 108, UP),
    "harbour": look(P(-460, 330, 170), P(-430, -60, -230), 110, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Netting", "cytoplasm": ("Tideline", "streams"), "sky": "Mindthebannister"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BarnOwl", "Charge", 4), ("Chelmon", "Mass", 4), ("Amblyrhynchus", "Space", 4), ("Tursiops", "Time", 2), ("Delphinapterus", "Space", 2))]
HIVES = []
