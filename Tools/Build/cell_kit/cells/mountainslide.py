"""A mountain that wants to go down the slide.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountainslide"
SEED = 4731
NAME = "You Have to Be This Small"
DESCRIPTION = "A mountain wants to have a go on the slide and it has queued up like everybody else. It is at the top now with its knees up, and the slide has gone the shape of a banana. The children behind it are being very good about it. The sandpit has been cleared as far as the coast."
ORIGIN = {
    "maker": "somebody of about twelve thousand feet",
    "today": "one go on the slide, and then home",
    "needs": "the sandpit to be cleared",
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
    return R + 12 + 5 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def dome(w, c, u, f, r, h, hue, cap, part, bare=()):
    s = np.cross(u, f)
    n = max(5, round(h / 34))
    for i in range(n):
        q = (i + 0.5) / n
        k = r * (1 - q) ** 0.72 + 14
        m = max(6, round(math.tau * k / 42))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            b = math.remainder(a, math.tau)
            if any(math.hypot(b - x, (q - y) * 1.6) < g for x, y, g in bare):
                continue
            o = f * math.cos(a) + s * math.sin(a)
            snow = q > 0.74 + 0.07 * math.sin(4 * a)
            w.part = part
            w.plate(c + u * h * q + o * k, W.unit(o + u * 0.7), W.unit(u - o * 0.7), (math.tau * k / m * 0.95, 14, h / n * 1.22), cap if snow else (hue if (i * 2 + j) % 7 else W.BLUE))
    w.plate(c + u * h, u, f, (28, 12, 28), cap)


SLIDE0 = -0.32


def down(q):
    """has gone the shape of a banana"""
    t = SLIDE0 + 0.18 + 1.25 * q
    y = 318 * (1 - smooth(0.0, 0.86, q)) ** 1.15 + 14 - 52 * math.sin(math.pi * min(1, q / 0.55)) * (q < 0.55)
    return t, y


def slide(w):
    n = 27
    for i in range(n):
        t0, y0 = down(i / n)
        t1, y1 = down((i + 1) / n)
        a = [put_(t, 0, y)[0] for t, y in ((t0, y0), (t1, y1))]
        c = (a[0] + a[1]) / 2
        g = W.unit(a[1] - a[0])
        s = S
        d = W.unit(np.cross(s, g)) if np.cross(s, g) @ c > 0 else -W.unit(np.cross(s, g))
        L = float(np.linalg.norm(a[1] - a[0]))
        for j in range(-3, 4):
            w.part = "chute"
            w.plate(c + s * 40 * j + d * 3 * abs(j), W.unit(d - s * 0.05 * j), g, (39, 12, L * 1.03), A if (i + j * 2) % 7 else W.BLUE)
        for e in (-1, 1):
            w.part = "rail"
            w.plate(c + s * 148 * e + d * 32, s, g, (52, 14, L * 1.03), B)
    for i in (4, 8, 12):                                          # it is only rated for children
        t, y = down(i / n)
        for e in (-1, 1):
            m = max(1, round((y - 14) / 40))
            for h in range(m):
                c, d, f, s = put_(t, 118 * e, (y - 14) * (h + 0.5) / m)
                w.part = "prop"
                w.plate(c, f, d, (18, 18, (y - 14) / m * 0.94), W.BLUE if h % 2 else B)
    for i in range(5):
        for j in range(-3, 4):
            c, d, f, s = put_(SLIDE0 + 0.19 - 0.075 * i, 40 * j, 330)
            w.part = "chute"
            w.plate(c, d, f, (39, 13, 0.075 * (R + 330) * 0.95), W.BLUE if (i + j) % 2 else B)
    for h in range(10):                                           # it queued up like everybody else
        for e in (-1, 1):
            c, d, f, s = put_(SLIDE0 - 0.3 - 0.028 * (9 - h), 74 * e, 18 + 35 * h)
            w.part = "steps"
            w.plate(c, s, W.unit(d + f * 0.4), (16, 16, 36), W.BLUE)
        for j in (-1, 0, 1):
            c, d, f, s = put_(SLIDE0 - 0.3 - 0.028 * (9 - h), 44 * j, 18 + 35 * h)
            w.plate(c, d, s, (24, 10, 42), B)


def it(w):
    """with its knees up"""
    c, d, f, s = put_(SLIDE0 + 0.01, 0, 350)
    v = W.unit(d - f * 0.12)
    g = W.unit(np.cross(s, v))
    g = g if g @ f > 0 else -g
    dome(w, c, v, g, 138, 262, C, W.BLUE, "hill", ((-0.36, 0.47, 0.16), (0.36, 0.47, 0.16)))
    x = np.cross(v, g)
    w.part = "eye"
    for e in (-1, 1):
        o = W.unit(g * math.cos(0.36) + x * math.sin(0.36) * e)
        w.plate(c + v * 122 + o * 98, W.unit(o + v * 0.3), v, (30, 12, 36), W.BLUE)
        w.plate(c + v * 114 + o * 109, W.unit(o + v * 0.3), v, (13, 9, 16), B)
    w.part = "mouth"
    for i in range(5):
        q = (i - 2) / 2
        w.plate(c + v * (72 + 13 * q * q) + g * (117 - 7 * q * q) + x * 34 * q, g, W.unit(x + v * 0.6 * q), (15, 11, 19), B)
    for e in (-1, 1):                                             # and it has let go with one hand
        a = c + v * 14 + g * 74 + x * 66 * e
        b = a + g * 82 + v * 92
        k = b + g * 70 - v * 104
        for p, q, m in ((a, b, 3), (b, k, 4)):
            z = W.unit(q - p)
            L = float(np.linalg.norm(q - p))
            for i in range(m):
                w.part = "knee"
                hoop(w, p + z * L * (i + 0.5) / m, z, x, 33, 8, L / m * 0.96, 13, (C, C, W.BLUE), tilt=0)
        w.part = "boot"
        w.plate(k + g * 14 - v * 4, g, v, (62, 26, 58), B)
        q = c + v * 116 + x * 118 * e
        for i in range(5):
            w.part = "arm"
            up = e > 0
            z = W.unit(x * e + v * (1.3 if up else -1.0) + g * (0 if up else 0.5))
            hoop(w, q + z * (26 * i), z, g, 23 - i, 7, 25, 11, (C, C, W.BLUE), tilt=0)
    for k in range(11):                                           # the children are being very good about it
        c, d, f, s = put_(SLIDE0 - 0.66 - 0.075 * k, 20 * math.sin(1.3 * k))
        w.part = "folk"
        person(w, c, d, f, (A, B, W.BLUE)[k % 3], (C, A, B)[k % 3], ((0.4, 0.4), (2.6, 0.4), (1.3, 0.4))[k % 3], 0.58)
    for k in range(4):                                            # as far as the coast
        c, d, f, s = put_(1.5 + 0.17 * k, 190 * (-1) ** k)
        w.part = "bucket"
        for h in range(3):
            hoop(w, c + d * (13 + 22 * h), d, f, 24 + 5 * h, 8, 22, 9, ((A, B)[k % 2],), tilt=-0.25)


def others(w):
    for e, t, z in ((1, -0.05, 330), (-1, 0.35, -330)):           # swings, and one has a small hill on
        c, d, f, s = put_(t, z)
        for a in (-1, 1):
            for b in (-1, 1):
                for h in range(5):
                    w.part = "swing"
                    w.plate(c + f * 78 * a + s * (44 - 9 * h) * b + d * (18 + 36 * h), f, W.unit(d - s * 0.25 * b), (13, 13, 35), B)
        for i in range(4):
            w.plate(c + f * 46 * (i - 1.5) + d * 196, d, f, (14, 14, 45), W.BLUE)
        g = W.unit(-d + s * 0.45 * e)
        for i in range(5):
            for b in (-1, 1):
                w.part = "chain"
                w.plate(c + f * 26 * b + d * 186 + g * (12 + 25 * i), f, g, (6, 6, 22), W.BLUE)
        p = c + d * 186 + g * 142
        w.part = "seat"
        w.plate(p, -g, f, (34, 10, 66), C)
        dome(w, p - g * 8, -g, f, 34, 58, A, W.BLUE, "small")
    c, d, f, s = put_(0.75, 330)                                  # and a roundabout
    for r, n in ((26, 6), (64, 11)):
        w.part = "round"
        hoop(w, c + d * 24, d, f, r, n, 10, 36, (B, W.BLUE) if r > 30 else (B,), tilt=0)
    for i in range(6):
        a = math.tau * i / 6
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + o * 70 + d * 50, o, d, (10, 10, 42), C)
        w.plate(c + o * 40 + d * 74, d, o, (10, 9, 58), C)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.65 < t < 2.3 and abs(y) < 250 or -0.5 < t < 1.15 and abs(y) < 440

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 2 % 3], (C, C, B)[k // 2 % 3], 1 + (k * 5 % 4) // 2, 0.97, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (B, B, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 0.72 < t < 2.2 and abs(z) < 240:
            return ("sand", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", ((B if 0 < t < 2.5 else C) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, B)[int((q + 4) * 8 / math.tau) % 2], 0) if abs(lat) < 0.8 else (C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    slide(w)
    it(w)
    others(w)
    rest(w)
    core(w)
    air.fill(w, "cloud", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="house")
    land.first(w, "eye", "mouth", "boot", "small", "chain", "seat", "knee", "arm", "folk", "bucket", "hill", "chute", "rail", "steps", "prop", "swing", "round", "window", "door", "house", "roof", "tree", "sand", "land", "core", "core")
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
    "whole": look(S * 820 + UP * 960 + F * 420, UP * 640 + F * 60, 104, UP),
    "top": look(at_(0.62, -90, 470)[0], at_(-0.25, 0, 440)[0], 106, at_(0.2)[1]),
    "chute": look(at_(1.15, 20, 70)[0], at_(0.1, 0, 230)[0], 108, at_(0.6)[1]),
    "queue": look(at_(-1.35, 110, 130)[0], at_(-0.7, 0, 150)[0], 106, at_(-1.0)[1]),
    "under": look(at_(0.32, 92, 60)[0], at_(-0.4, -30, 170)[0], 106, at_(0.0)[1]),
    "swings": look(at_(0.45, 110, 330)[0], at_(-0.05, 330, 130)[0], 106, at_(0.1, 200)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Pinwheels", "cytoplasm": ("Birdsong", "clumps"), "sky": "Hedoeswave"}
FLORA = [
    {"species": "Gentian", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.9},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pagurus", "Space", 4), ("Physalia", "Time", 4), ("Chimaera", "Mass", 4), ("MantisShrimp", "Charge", 4), ("Uca", "Charge", 4))]
HIVES = []
