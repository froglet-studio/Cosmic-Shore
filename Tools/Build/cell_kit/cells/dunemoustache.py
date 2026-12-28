"""A dune that has been drawn on in the night by the wind and does not know
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "dunemoustache"
SEED = 4942
NAME = "Nobody Has Told It"
DESCRIPTION = "The wind has drawn on the big dune while it was asleep. There is a moustache, and glasses. All of the little dunes are being very quiet, and nobody has told it."
ORIGIN = {
    "maker": "a dune, fast asleep",
    "today": "a wind, with a pen",
    "needs": "a lot of small dunes, not saying anything",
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


def sheet(w, xs, ys, z, col, part, tile, thick=11):
    """one cloth over whatever is underneath: z(x, y) is its height, col(i, j) its colour or None"""
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            h = col(i, j)
            if h is None:
                continue
            e = 12
            tx = F * 2 * e + UP * (z(x + e, y) - z(x - e, y))
            ty = S * 2 * e + UP * (z(x, y + e) - z(x, y - e))
            n = np.cross(tx, ty)
            n = W.unit(n if n @ UP > 0 else -n)
            t = W.unit(tx)
            w.part = part
            w.plate(P(x, y, z(x, y)), n, t, (tile * 0.95 * min(1.5, float(np.linalg.norm(ty)) / 24), thick, tile * 0.95 * min(1.5, float(np.linalg.norm(tx)) / 24)), h)


def rise(d):
    return R + 12


def curl(t, k):
    """one side of a moustache"""
    return k * 118 * t ** 0.85, 26 * math.sin(math.pi * t) * -1 + 46 * max(0, t - 0.6) ** 1.2 * 2.2


def rest(w):
    def z(x, y):                                                  # it is the big one
        a = math.exp(-(y / 238) ** 2)
        b_ = 346 * a
        if x < 40:
            q = math.exp(-((x - 40) / 236) ** 2)
        else:
            q = 1 / (1 + math.exp((x - 178 - 0.0012 * y * y) / 30))
        return b_ * q - 60 + 5 * math.sin((x + 0.3 * y) / 17) * (x < 60)
    xs = [40 * i - 350 for i in range(17)]
    ys = [42 * (j - 9) for j in range(19)]
    def col(i, j):
        if z(xs[i], ys[j]) < low(min(455, abs(xs[i])), min(200, abs(ys[j]))) - 6:
            return None
        return C if (i + (j // 3)) % 6 else W.BLUE
    sheet(w, xs, ys, z, col, "dune", 41, 14)
    def on(y, h, out=0.0):
        """a place on its face, h up"""
        lo, hi = 40.0, 430.0
        for _ in range(22):
            m = (lo + hi) / 2
            if z(m, y) > h:
                lo = m
            else:
                hi = m
        x = lo
        gx = (z(x + 6, y) - z(x - 6, y)) / 12
        gy = (z(x, y + 6) - z(x, y - 6)) / 12
        n = W.unit(UP - F * gx - S * gy)
        return P(x, y, z(x, y)) + n * (13 + out), n
    def line(q, wide, hue, part, thick=12):
        for i, (a, b_) in enumerate(zip(q, q[1:])):
            p0, n0 = on(*a)
            p1, n1 = on(*b_)
            w.part = part
            w.plate((p0 + p1) * 0.5 + (n0 + n1) * 2, W.unit(n0 + n1), p1 - p0, (wide(i) if callable(wide) else wide, thick, float(np.linalg.norm(p1 - p0)) * 1.02), hue)
    H = 172                                                       # its nose is about here
    for e in (-1, 1):
        line([(62 * e + 26 * math.cos(-math.pi * t / 6), H + 38 - 13 * math.sin(math.pi * t / 6)) for t in range(7)], 9, B, "asleep")      # those are its own, they are shut
        line([(62 * e + 50 * math.cos(math.tau * t / 14), H + 40 + 44 * math.sin(math.tau * t / 14)) for t in range(15)], 17, A, "drawn")   # and those are not
        line([(12 * e, H + 46), (0, H + 50)], 15, A, "drawn")
        line([(112 * e, H + 46), (150 * e, H + 54), (182 * e, H + 44)], 13, A, "drawn")
        m = []
        for t in range(12):
            yy, hh = curl(t / 11, e)
            m.append((yy + 6 * e, H - 40 + hh))
        line(m, lambda i: 32 - 2.2 * i, A, "drawn", 15)
        yy, hh = curl(1.0, e)                                     # it has done the ends as well
        line([(yy + 6 * e + e * -20 * (1 - math.cos(t * 0.75)), H - 40 + hh + 20 * math.sin(t * 0.75)) for t in range(7)], 11, A, "drawn")
        line([(78 * e + 34 * e * (t - 1), H + 100 + 12 * (1 - (t - 1) ** 2)) for t in range(3)], 15, A, "drawn")
    for t in range(3):
        p, n = on(0, H + 8 - 10 * t, 9 + 9 * t)
        w.part = "asleep"
        w.plate(p, n, S, (17, 24, 34 + 12 * t), C)
    line([(18 * (t - 2), H - 78 - 5 * (t - 2) ** 2 * 0.5 + 6) for t in range(5)], 11, B, "asleep")
    for t in range(4):                                            # and a little beard
        line([(15 * (t - 1.5), H - 96), (11 * (t - 1.5), H - 128)], 12, A, "drawn")
    for m in range(5):                                            # it is snoring
        p, n = on(24, H - 64)
        q = p + F * (46 + 40 * m) + UP * (24 + 33 * m) + S * 22 * m
        k = 0.8 + 0.25 * m
        w.part = "snore"
        for e in (-1, 1):
            w.plate(q + UP * 20 * k * e, F, S, (9 * k, 9, 40 * k), W.BLUE)
        w.plate(q, F, W.unit(S - UP), (9 * k, 9, 48 * k), W.BLUE)
    for i in range(48):                                           # the wind, being very innocent behind it
        t = i / 47
        a = 5.4 * math.pi * t
        r = 116 * (1 - t) ** 0.8 + 14
        c = P(-330 - 40 * t, -200 + 30 * t, 270)
        o = S * math.cos(a) + UP * math.sin(a)
        for j in range(2):
            w.part = "wind"
            w.plate(c + o * r + F * (34 * (j - 0.5)), o, W.unit(np.cross(F, o)), (32, 9, 5.4 * math.pi / 47 * r * 0.96 + 3), A if (i + j) % 4 else W.BLUE)
    tail = [P(-330, -330, 270) + UP * (-26 * i) + F * 14 * i + S * 26 * math.sin(0.8 * i) for i in range(11)]
    for i in range(10):
        v = tail[i + 1] - tail[i]
        w.part = "wind"
        w.plate((tail[i] + tail[i + 1]) * 0.5, W.unit(np.cross(v, F)), v, (56 - 3 * i, 9, float(np.linalg.norm(v)) * 0.96), A if i % 3 else W.BLUE)
    for e in (-1, 1):
        w.part = "face"
        w.plate(P(-420, -186 + 26 * e, 306), -F, UP, (17, 12, 22), C)
        w.plate(P(-420, -186 + 28 * e, 332), -F, W.unit(S * e + UP * 0.4), (8, 10, 26), C)
    for m in range(5):                                            # it has still got the pen
        w.part = "pen"
        w.plate(P(-300, -70, 300) + W.unit(S * 0.6 + UP * 0.8) * 32 * (m - 2), F, W.unit(S * 0.6 + UP * 0.8), (17 if m else 8, 17 if m else 8, 31), B if m else A)
    for i in range(23):                                           # they have seen it, all of them
        a = math.tau * i / 23 + 0.06
        r = 1.04 + 0.30 * (i % 3)
        d = W.unit(UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r))
        f = turned(d, UP + (F * math.cos(a + 1.6) + S * math.sin(a + 1.6)) * 0.5 * (-1) ** i)
        s = np.cross(d, f)
        k = 0.85 + 0.2 * (i % 3)
        for h in range(5):
            q = (76, 68, 56, 41, 22)[h] * k
            w.part = "small"
            hoop(w, d * (R + 30 + 25 * h * k) - f * 6 * h * k, d, f, q, max(5, round(math.tau * q / 35)), 31 * k, 13, (C, C, W.BLUE) if h % 2 else (C, C, B), tilt=0.42 + 0.06 * h, off=h % 2)
        g = d * (R + 76 * k + 20) + f * 50 * k
        for e in (-1, 1):
            w.part = "face"
            w.plate(g + s * 19 * e * k + d * 14 * k, W.unit(f + d * 0.4), d, (17 * k, 14, 25 * k), W.BLUE)
            w.plate(g + s * 19 * e * k + d * 20 * k + f * 9, W.unit(f + d * 0.4), d, (9 * k, 9, 11 * k), B)
            w.part = "hand"
            w.plate(g + s * 13 * e * k - d * 17 * k + f * 12, W.unit(f + d * 0.2), W.unit(s * e - d * 0.35), (17 * k, 13, 37 * k), B)
    for i in range(9):                                            # the caravan has gone round, on tiptoe
        d = W.unit(F * math.cos(2.0 + 0.16 * i) - UP * 0.60 + S * math.sin(2.0 + 0.16 * i))
        f = turned(d, -F * math.sin(2.0 + 0.16 * i) + S * math.cos(2.0 + 0.16 * i))
        w.part = "folk"
        person(w, d * (R + 22), d, f, (A, B, W.BLUE)[i % 3], (B, W.BLUE, A)[i % 3], (1.5, 0.4), 1.15)

    def clear(d1, x, z):
        return d1 @ UP > 0.02 or abs(float(d1 @ UP) + 0.52) < 0.16 and d1 @ F < 0

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if k % 4 == 0:                                            # tents, with the flaps shut
            for h in range(3):
                r = 56 - 18 * h
                w.part = "tent"
                hoop(w, c1 + d1 * (18 + 29 * h), d1, f1, r, max(4, 7 - h), 36, 9, (B, W.BLUE) if k % 8 else (A, W.BLUE), tilt=0.55, off=0)
        else:
            for m in range(4):
                w.part = "palm"
                w.plate(c1 + d1 * (14 + 26 * m) + f1 * 3 * m * m, W.unit(f1 - d1 * 0.2 * m), W.unit(d1 + f1 * 0.2 * m), (11, 11, 26), B)
            for m in range(6):
                o = f1 * math.cos(math.tau * m / 6) + s1 * math.sin(math.tau * m / 6)
                w.part = "palm"
                w.plate(c1 + d1 * 116 + f1 * 27 + o * 25, W.unit(d1 + o * 0.35), W.unit(o - d1 * 0.3), (15, 7, 38), A)
    spread(w, 64, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if d1 @ UP < -0.55 else B if (h // 2) % 3 == 0 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "camel", "trail", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="kite")
    land.first(w, "face", "asleep", "drawn", "snore", "pen", "hand", "folk", "wind", "dune", "small", "palm", "tent", "land", "core", "core")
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
    "whole": look(P(760, -160, 330), P(60, 0, 110), 106, UP),
    "face": look(P(560, 0, 260), P(150, 0, 170), 96, UP),
    "close": look(P(400, -120, 220), P(180, 30, 190), 104, UP),
    "quiet": look(P(330, 190, 330), P(430, -60, -110), 112, UP),
    "wind": look(P(-690, -120, 380), P(-300, -120, 200), 106, UP),
    "over": look(P(-60, 330, 520), P(110, 0, 170), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Contours", "cytoplasm": ("Swarm", "streams"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vinegaroon", "Space", 4), ("Myrmecocystus", "Mass", 4), ("Ostrich", "Time", 2), ("Basilisk", "Charge", 4), ("Cordylus", "Time", 4))]
HIVES = []
