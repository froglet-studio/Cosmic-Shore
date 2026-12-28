"""Two mountains carrying a piano of ice up a valley and stuck at the bend
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "glacierpiano"
SEED = 4941
NAME = "To You, to You"
DESCRIPTION = "They are getting the glacier up the valley and it has stuck at the bend. To you, says the one at the back. To you, says the one at the front."
ORIGIN = {
    "maker": "two mountains, with straps",
    "today": "a glacier, a grand one",
    "needs": "a bend, that was measured",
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


def mid(t):
    """the valley bends just there"""
    return 210 * (1 / (1 + math.exp(-(t - 0.62) * 9))) - 210 * (1 / (1 + math.exp((t + 0.62) * 9)))


def mover(w, c, u, f, k, hue, hue2, e):
    """a mountain, walking: it has got the heavy end"""
    s = np.cross(u, f)
    for h in range(8):
        r = (112, 106, 98, 88, 76, 62, 46, 27)[h] * k
        w.part = "peak"
        hoop(w, c + u * (92 + 38 * h) * k, u, f, r, max(7, round(math.tau * r / 40)), 41 * k, 15, (hue, hue, hue, W.BLUE) if h < 5 else (W.BLUE, W.BLUE, hue2), tilt=0.34, off=h % 2)
    for q in (-1, 1):
        lg = [c + u * 96 * k + s * 50 * q * k, c + u * 50 * k + s * 56 * q * k + f * 30 * q * k, c + u * 14 * k + s * 56 * q * k + f * 44 * q * k]
        tube(w, lg, 29 * k, (hue, hue, W.BLUE), "peak", 30)
        w.part = "boot"
        w.plate(lg[-1] + f * 16 * k, u, f, (48 * k, 26 * k, 80 * k), hue2)
        w.part = "face"
        w.plate(c + u * 252 * k + W.unit(f + s * 0.36 * q) * 96 * k, W.unit(f + u * 0.3), u, (22 * k, 12, 25 * k), W.BLUE)
        w.plate(c + u * 252 * k + W.unit(f + s * 0.36 * q) * 106 * k, W.unit(f + u * 0.3), u, (11 * k, 9, 13 * k), hue2)
        w.plate(c + u * 282 * k + W.unit(f + s * 0.38 * q) * 88 * k, W.unit(f + u * 0.3), W.unit(s * q + u * 0.4), (9 * k, 12, 32 * k), hue2)
        w.part = "strap"
        for m in range(5):
            w.plate(c + u * (232 - 25 * m) * k + s * (34 + 13 * m) * q * k + f * (88 + 7 * m) * k, f, W.unit(u - s * 0.5 * q), (19 * k, 9, 27 * k), hue2)
        tube(w, [c + u * 214 * k + s * 82 * q * k + f * 30 * k, c + u * 150 * k + s * 122 * q * k + f * 80 * k, c + u * 118 * k + s * 88 * q * k + f * 146 * k], 21 * k, (hue, W.BLUE), "peak", 27)
    w.part = "face"
    hoop(w, c + u * 212 * k + f * 106 * k, W.unit(f + u * 0.2), u, 17 * k, 7, 17 * k, 10, (hue2,), tilt=0)


def rest(w):
    yaw = W.unit(F + S * 0.62)                                    # it has gone round as far as it will go
    sd = np.cross(UP, yaw)
    c0 = P(0, 0, 146)
    def edge(q):
        """the curved side of it"""
        return 40 + 86 * (1 / (1 + math.exp((q - 10) / 34)))
    for i in range(13):                                           # a very big one, it was all the snow since 1400
        q = 28 * (i - 6)
        w0, w1 = -118, edge(q)
        m1 = max(3, round((w1 - w0) / 34))
        for j in range(m1):
            y = w0 + (w1 - w0) * (j + 0.5) / m1
            w.part = "piano"
            w.plate(c0 + yaw * q + sd * y, UP, yaw, ((w1 - w0) / m1 * 0.95, 13, 27), W.BLUE if (i + j) % 4 else A)
            if q > -112:                                          # with the lid up
                v = W.unit(sd * -0.72 - UP * 0.70)
                o = c0 + UP * 74 + sd * w0
                yy = y - w0
                w.part = "lid"
                w.plate(o + yaw * q - v * yy * 0.98, W.unit(np.cross(v, yaw)), v, (27, 11, (w1 - w0) / m1 * 0.95), A if (i + j) % 5 else W.BLUE)
        for y, n in ((w0, -sd), (w1, sd)):
            for h in range(2):
                w.part = "piano"
                w.plate(c0 + yaw * q + sd * y + UP * (22 + 33 * h), n, yaw, (32, 13, 27), A if (i + h) % 4 else W.BLUE)
        if q > -80:
            for y in (-70, -22, 26):
                if y < w1 - 16:
                    w.part = "wire"
                    w.plate(c0 + yaw * q + sd * y + UP * 30, UP, yaw, (5, 5, 27), C)
    for i in range(3):
        for j in range(8):
            w.part = "piano"
            w.plate(c0 + yaw * 172 + sd * (-108 + 20 * j) + UP * (22 + 24 * i), yaw, UP, (19, 12, 23), A if (i + j) % 4 else W.BLUE)
    for j in range(15):                                           # you can still get a tune out of it
        w.part = "key"
        y = -112 + 16 * j
        w.plate(c0 - yaw * 200 + sd * y + UP * 34, UP, yaw, (14, 9, 48), W.BLUE)
        if j % 7 not in (2, 6):
            w.plate(c0 - yaw * 190 + sd * (y + 8) + UP * 44, UP, yaw, (8, 10, 30), B)
    for x, y in ((-140, -90), (-140, 96), (130, -80)):
        for h in range(3):
            w.part = "leg"
            hoop(w, c0 + yaw * x + sd * y - UP * (24 + 30 * h), UP, yaw, 19 - 3 * h, 6, 29, 9, (A, W.BLUE), tilt=0, off=h % 2)
    for i in range(9):                                            # it drips
        w.part = "drip"
        w.plate(c0 + yaw * (-150 + 38 * i) + sd * (-116 if i % 2 else edge(-150 + 38 * i)) - UP * 24, yaw, UP, (9, 9, 34), W.BLUE)
    a = c0 + yaw * 292                                            # to you
    da = W.unit(P(float(a @ F), float(a @ S), low(float(a @ F), float(a @ S))))
    mover(w, da * (R + 14), W.unit(da + UP * 0.6), turned(W.unit(da + UP * 0.6), -yaw), 0.98, B, C, 1)
    a = c0 - yaw * 356                                            # no, to you
    da = W.unit(P(float(a @ F), float(a @ S), low(float(a @ F), float(a @ S))))
    mover(w, da * (R + 14), W.unit(da + UP * 0.6), turned(W.unit(da + UP * 0.6), yaw), 0.98, C, B, -1)
    for i in range(27):                                           # the sides of the valley, there is a mark on them now
        t = -1.17 + 0.09 * i
        for e in (-1, 1):
            for h in range(5):
                y = mid(t) + e * (228 + 30 * h)
                if abs(t) < 1.0:
                    y = mid(t) + e * (262 + 27 * h)
                if abs(y) > 456:
                    continue
                p, d, f, s = at_(t, 0, 0)
                q = W.unit(d * math.sqrt(max(0.05, 1 - (y / 500) ** 2)) + s * y / 500)
                z = 26 + 40 * h + 13 * math.sin(3.1 * i + h)
                w.part = "cliff"
                w.plate(q * (R + z), W.unit(q * 0.6 - s * e), f, (52, 16, 43), (A if (h + i // 3) % 3 else C) if (i + h) % 5 else W.BLUE)
    for i in range(16):                                           # everybody has got an idea about how to do it
        t = 0.60 + 0.052 * i if i % 2 else -0.98 - 0.045 * i
        y = mid(t) + 74 * math.sin(2.3 * i)
        p, d, f, s = at_(t, y, 14)
        w.part = "folk"
        person(w, p, d, turned(d, -f if t > 0 else f), (A, W.BLUE, B)[i % 3], (C, B, W.BLUE)[i % 3], ((1.6, 0.4), (0.4, 2.2), (1.4, 1.4))[i % 3], 1.0)
    st = at_(-1.42, mid(-1.42), 16)                               # somebody has brought the stool
    hoop(w, st[0] + st[1] * 62, st[1], st[2], 38, 9, 17, 15, (B, W.BLUE), tilt=0)
    for m in range(4):
        q = math.tau * m / 4 + 0.5
        w.part = "leg"
        w.plate(st[0] + st[1] * 26 + (st[2] * math.cos(q) + st[3] * math.sin(q)) * 30, st[2], W.unit(st[1] - (st[2] * math.cos(q) + st[3] * math.sin(q)) * 0.3), (9, 9, 56), C)

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        y = float(d1 @ S) * R
        return d1 @ UP > 0.40 and abs(y - mid(t)) < 440 or abs(y - mid(t)) < 110

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 4 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, C)[k // 4 % 3], (C, B, B)[k // 4 % 3], 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 110, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if (h // 3) % 2 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "note", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="flake")
    land.first(w, "face", "strap", "key", "wire", "boot", "folk", "drip", "leg", "lid", "piano", "peak", "cliff", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(330, -740, 470), P(0, 0, 150), 108, UP),
    "piano": look(P(-60, 330, 420), P(10, 0, 190), 106, UP),
    "front": look(P(440, -110, 330), P(230, 140, 230), 104, UP),
    "back": look(P(-20, 110, 330), P(-310, -170, 190), 106, UP),
    "under": look(P(-20, -190, 90), P(40, 60, 150), 112, UP),
    "bend": look(at_(1.25, 230, 330)[0], P(90, 40, 150), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Score", "cytoplasm": ("Pinewood", "even"), "sky": "Hedoeswave"}
FLORA = [
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Time", 2), ("Weta", "Charge", 4), ("Megaloceros", "Space", 2), ("Mammuthus", "Mass", 2), ("Tiger", "Space", 2))]
HIVES = []
