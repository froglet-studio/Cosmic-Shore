"""A lighthouse conducting the waves with its beam
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lighthouseconducts"
SEED = 4904
NAME = "From the Top, With the Shingle"
DESCRIPTION = "The lighthouse has put its beam down on the rail for quiet. The waves are all in rows. From the top, it says, and this time with the shingle. The big one at the back has come in early."
ORIGIN = {
    "maker": "a lighthouse, in a very clean collar",
    "today": "the waves, in rows",
    "needs": "quiet, please, at the back",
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


def wave(w, d, f, k, n, hue, top, m1=6):
    """one player: a curl of water n tiles wide, that is looking along f"""
    s = np.cross(d, f)
    c = d * (R + 24)
    for i in range(n):
        for m in range(m1):
            b = 0.1 + 0.44 * m
            q = c + s * 36 * k * (i - (n - 1) / 2) + (d * math.sin(b * 0.95) * 76 + f * (1 - math.cos(b * 0.95)) * 58 - f * 36) * k
            w.part = "wave"
            w.plate(q, W.unit(d * math.cos(b * 0.95) * -0.8 + f * math.sin(b * 0.95) * -1 + d * 0.9 * (m > 2)), s, (34 * k, 12 * k, 35 * k), hue if m < m1 - 1 else top)
    for e in (-1, 1):
        w.part = "face"
        w.plate(c + d * 58 * k + s * 17 * k * e - f * 14 * k, f, d, (11 * k, 9 * k, 19 * k), W.BLUE)
        w.plate(c + d * 56 * k + s * 16 * k * e - f * 7 * k, f, d, (6 * k, 7 * k, 9 * k), B if hue != B else C)
    return c, s


def rest(w):
    g0 = UP * (R + 20)
    for h, r in enumerate((150, 122, 96)):                        # the rostrum
        w.part = "rock"
        for a in (r, r - 40, r - 80):
            if a > 16:
                hoop(w, g0 + UP * 26 * h, UP, F, a, max(4, round(math.tau * a / 40)), 24, 38 if a == r else 34, (B, B, W.BLUE) if a == r else (B,), tilt=0, off=h % 2)
    n = 10
    for h in range(n):                                            # the lighthouse has got its striped trousers on
        r = 72 - 3.6 * h
        w.part = "tower"
        hoop(w, g0 + UP * (92 + 31 * h), UP, F, r, max(8, round(math.tau * r / 33)), 30, 14, (C,) if (h // 2) % 2 == 0 else (W.BLUE,), tilt=0.1, off=h % 2)
    t0 = g0 + UP * (92 + 31 * n)
    w.part = "tower"
    hoop(w, t0 - UP * 6, UP, F, 62, 13, 46, 11, (B, W.BLUE), tilt=1.45)
    for m in range(8):                                            # the lamp
        a = math.tau * m / 8
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "tower"
        w.plate(t0 + UP * 36 + o * 36, o, UP, (8, 8, 62), B)
    orb(w, t0 + UP * 36, UP, F, 24, ((C,), (C, W.BLUE)), "lamp", 4, 20)
    for h, r in enumerate((48, 34, 17)):
        w.part = "tower"
        hoop(w, t0 + UP * (76 + 20 * h), UP, F, r, max(5, round(math.tau * r / 28)), 27, 10, (C,), tilt=0.8, off=h % 2)
    for e in (-1, 1):                                             # and a bow tie
        for m in range(3):
            w.part = "tie"
            w.plate(g0 + UP * 292 + F * 58 + S * e * (13 + 17 * m), F, UP, (17, 12, 14 + 15 * m), B)
        w.part = "face"
        w.plate(g0 + UP * 352 + F * 54 + S * 17 * e, F, UP, (12, 10, 21), B)
        w.plate(g0 + UP * 378 + F * 53 + S * 19 * e, F, W.unit(S * e + UP * 0.6), (7, 11, 25), B)
    w.part = "face"
    w.plate(g0 + UP * 322 + F * 56, F, S, (8, 10, 30), B)
    hd = g0 + UP * 330 + S * 190 + F * 120                        # it has put its beam up
    tube(w, [g0 + UP * 268 + S * 52, g0 + UP * 230 + S * 130 + F * 50, hd], 14, (C, W.BLUE), "arm", 22)
    tube(w, [g0 + UP * 268 - S * 52, g0 + UP * 250 - S * 140 + F * 60, g0 + UP * 330 - S * 178 + F * 130], 14, (C, W.BLUE), "arm", 22)
    v = W.unit(F * 0.9 + UP * 0.55 - S * 0.25)
    for m in range(13):
        r = 10 + 5.2 * m
        w.part = "beam"
        hoop(w, hd + v * (22 + 33 * m), v, UP, r, max(4, round(math.tau * r / 44)), 31, 8, (C, W.BLUE) if m % 2 else (C,), tilt=-0.16, off=m % 2)
    for h in range(4):                                            # the stand, with the tide tables on it
        w.part = "stand"
        w.plate(g0 + UP * (92 + 30 * h) + F * 118, F, UP, (10, 10, 29), A)
    for i in range(4):
        for m in range(2):
            w.part = "stand"
            w.plate(g0 + UP * (222 + 22 * m) + F * (124 + 20 * m) + S * 31 * (i - 1.5), W.unit(UP - F * 0.8), S, (30, 9, 30), W.BLUE if i % 3 else A)
    k = 0
    for row, (r, n1, kk) in enumerate(((0.56, 9, 0.86), (0.80, 11, 0.98), (1.05, 12, 1.1), (1.31, 12, 1.2))):
        for i in range(n1):                                       # the waves are all in rows
            a = -1.32 + 2.64 * i / (n1 - 1)
            d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
            f = turned(d, UP)
            k += 1
            c, s = wave(w, d, f, kk, 3, (A, A, B, A)[row] if (i + row) % 4 else B, W.BLUE)
            if row == 0:                                          # strings, that are boats
                for m in range(3):
                    w.part = "play"
                    w.plate(c + (d * (44 + 13 * m) + s * (32 + 12 * m) + f * 26) * kk, W.unit(f + d * 0.3), W.unit(s + d), (22 - 5 * m, 10, 21), C)
                w.plate(c + (d * 62 + s * 26 + f * 38) * kk, f, W.unit(s - d * 0.9), (5, 5, 74), W.BLUE)
            elif row == 1:                                        # brass, that are foghorns
                q = W.unit(f + d * 0.5)
                for m, rr in enumerate((8, 12, 21)):
                    w.part = "play"
                    hoop(w, c + (d * 52 + f * 24) * kk + q * 21 * m, q, s, rr, max(5, round(math.tau * rr / 17)), 21, 7, (C,), tilt=-0.35, off=m % 2)
            elif row == 2 and i % 2:                              # and drums, that are buoys
                for m in range(2):
                    w.part = "play"
                    hoop(w, c + d * (14 + 27 * m) + f * 62, d, f, 30, 8, 26, 9, (C, W.BLUE) if m else (C,), tilt=0)
                w.part = "play"
                w.plate(c + d * 56 + f * 62, d, f, (42, 8, 42), W.BLUE)
    bd = at_(1.74, 0, 0)                                          # the big one at the back has come in early
    bf = turned(bd[1], UP)
    bs = np.cross(bd[1], bf)
    for i in range(13):
        x = 44 * (i - 6)
        rr = 220 * (1 - 0.30 * (abs(i - 6) / 6) ** 2)
        for m in range(13):
            b = 0.1 + 0.27 * m
            q = bd[1] * (R + 20 - 12 * abs(i - 6) / 6) + bs * x - bf * 120 + bd[1] * rr * 1.25 * math.sin(b * 0.92) + bf * rr * (1 - math.cos(b * 0.92))
            t = W.unit(bd[1] * 1.25 * math.cos(b * 0.92) + bf * math.sin(b * 0.92))
            w.part = "big"
            w.plate(q, np.cross(bs, t), t, (43, 15, rr * 0.27), (A if (m + i // 3) % 4 else B) if m < 11 else W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        w.plate(bd[1] * (R + 190) - bf * 62 + bs * 72 * e, bf, bd[1], (38, 14, 56), W.BLUE)
        w.plate(bd[1] * (R + 184) - bf * 50 + bs * 68 * e, bf, bd[1], (18, 12, 24), C)
        for h, rr in enumerate((66, 40, 16)):                     # with the cymbals
            w.part = "play"
            hoop(w, bd[1] * (R + 280) + bf * 190 + bs * e * (92 + 9 * h), bs, bd[1], rr, max(4, round(math.tau * rr / 34)), 27, 8, (C, C, W.BLUE), tilt=1.4, off=h % 2)

    def clear(d1, x, z):
        return d1 @ UP > 0.72 or (d1 @ F > 0.02 and abs(d1 @ S) < 0.94)

    def put(k, d1, x, z):                                         # the shingle, which is the choir
        f = turned(d1, UP)
        s = np.cross(d1, f)
        c1 = d1 * rise(d1)
        if k % 3 == 0:                                            # and gulls, in the circle, in boats
            for i in range(4):
                for e in (-1, 1):
                    w.part = "seat"
                    w.plate(c1 + s * 24 * (i - 1.5) + f * 23 * e + d1 * 20, W.unit(f * e - d1 * 0.4), s, (28, 9, 23), (B, C)[k // 3 % 2])
            for i in range(2):
                q = c1 + s * 34 * (i - 0.5) + d1 * 44
                w.part = "gull"
                w.plate(q, d1, f, (21, 27, 32), W.BLUE)
                w.plate(q + d1 * 25 + f * 12, d1, f, (15, 15, 17), W.BLUE)
                w.plate(q + d1 * 23 + f * 27, d1, f, (7, 6, 13), C)
            return
        for i in range(7):
            a = 2.4 * i + k
            r = 15 * math.sqrt(i) * 1.3
            w.part = "pebble"
            w.plate(c1 + f * r * math.cos(a) + s * r * math.sin(a) + d1 * 14, W.unit(d1 + 0.3 * (f * math.cos(a) + s * math.sin(a))), f, (24, 20, 27), (B, C, W.BLUE)[(i + k) % 3])
        w.plate(c1 + d1 * 38, W.unit(d1 + f * 0.3), f, (24, 20, 27), W.BLUE)
    spread(w, 122, clear, put)

    def paint(d1, i, h):
        r = math.acos(max(-1.0, min(1.0, float(d1 @ UP))))
        if d1 @ F > 0.0 or r < 0.35:
            return ("land", (B if math.sin(24.6 * r + 0.8) > -0.2 else W.BLUE) if (i + 2 * h) % 6 else C, (i + h) % 2 == 0, 0)
        return ("land", (C if (i + 3 * h) % 5 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "trumpet", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "face", "tie", "lamp", "play", "stand", "beam", "arm", "tower", "rock", "wave", "big", "gull", "seat", "pebble", "land", "core", "core")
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
    "whole": look(P(330, -760, 420), P(170, 0, 110), 110, UP),
    "conductor": look(P(420, -70, 260), P(0, 0, 260), 108, UP),
    "players": look(P(150, 330, 250), P(430, 0, -40), 110, UP),
    "early": look(P(230, 60, 260), at_(1.74, 0, 210)[0], 110, UP),
    "rows": look(at_(0.92, 440, 210)[0], at_(0.92, -120, 60)[0], 108, at_(0.92)[1]),
    "above": look(P(120, 0, 700), P(190, 0, 0), 114, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Heisstandingin", "cytoplasm": ("Seafront", "streams"), "sky": "Tissue"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Haliclystus", "Mass", 4), ("Scallop", "Time", 4), ("Zalophus", "Charge", 2), ("Euprymna", "Space", 4), ("CombJelly", "Time", 4))]
HIVES = []
