"""The fog has lost its glasses and is feeling its way through a town.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fogglasses"
SEED = 4699
NAME = "They Are on Top of Your Head"
DESCRIPTION = "It has come in from the sea with both hands out in front of it. It has said good morning to a pillar box. It has been into the bank twice. It is patting all the roofs one at a time and saying sorry to the church. A boy has found the glasses and nobody can work out how to tell it. They are as big as two ponds. Fly between the fingers, along the roofs it has not got to yet, and through both lenses."
ORIGIN = {
    "maker": "the sea, some time after four",
    "today": "a town with the lamps lit",
    "needs": "nobody to laugh",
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
    return R + 10 + 9 * math.sin(4 * (d @ X) + 1) * math.cos(3 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def finger(w, pts, r0, r1, hue):
    n = len(pts) - 1
    for i in range(n):
        v = pts[i + 1] - pts[i]
        L = float(np.linalg.norm(v))
        v = v / L
        d = W.unit(pts[i])
        o = turned(v, d)
        r = r0 + (r1 - r0) * i / n
        m = max(6, round(math.tau * r / 27))
        hoop(w, (pts[i] + pts[i + 1]) / 2, v, o, r, m, L * 0.92, 9, (hue,) if i < n - 1 else (W.BLUE,), tilt=0)


def hands(w):
    """it is saying sorry to the church"""
    for e, t0, lift in ((-1, 0.18, 34), (1, -0.16, 140)):
        wrist = put_(t0 - 0.62, 190 * e, 250)[0]
        palm = put_(t0 - 0.3, 176 * e, 190 + lift)[0]
        w.part = "hand"
        d = W.unit(palm)
        f = W.unit(palm - wrist)
        s = W.unit(np.cross(d, f))
        for i in range(7):                                        # the arm is all the rest of it
            q = i / 6
            c = put_(t0 - 1.16 + 0.68 * q, (232 - 48 * q) * e, 290 - 30 * q)[0]
            c2 = put_(t0 - 1.05 + 0.68 * q, (228 - 48 * q) * e, 286 - 30 * q)[0]
            w.part = "sleeve"
            hoop(w, c, W.unit(c2 - c), W.unit(c), 88 - 34 * q, 15 - i, 49, 11, (B, W.BLUE) if i % 2 else (B,), tilt=0.12)
        w.part = "hand"
        for g in (-1, 1):
            for i in range(3):
                for j in range(4):
                    w.plate(palm + s * 34 * (j - 1.5) + f * 34 * (i - 1) + d * 15 * g, d, f, (32, 10, 32), B if g < 0 else W.BLUE)
        for j in range(4):
            a = palm + s * 36 * (j - 1.5) + f * 56
            L = (112, 142, 148, 124)[j]
            pts = []
            for i in range(6):
                q = i / 5
                c = a + f * L * q + s * 17 * (j - 1.5) * q
                r = np.linalg.norm(a) - (62 + lift * 0.45) * q * q
                pts.append(W.unit(c) * r)
            w.part = "finger"
            finger(w, pts, 18, 14, B)
        a = palm - s * 74 * e
        pts = [W.unit(a - s * 26 * e * i + f * 21 * i) * (np.linalg.norm(a) - 7 * i) for i in range(5)]
        finger(w, pts, 19, 15, B)


def head(w):
    """it does not know where it put them"""
    n = 0
    m = put_(-1.2, 0, 215)[0]
    d = W.unit(m)
    f = turned(d, F)
    s = np.cross(d, f)
    for i in range(12):
        la = -1.32 + 2.64 * i / 11
        k = max(5, round(math.tau * 178 * math.cos(la) / 50))
        for j in range(k):
            a = math.tau * (j + 0.5 * (i % 2)) / k
            o = (f * math.cos(a) + s * math.sin(a)) * math.cos(la) + d * math.sin(la)
            r = 178 + 15 * math.sin(3 * a + 2 * la) * math.cos(la)
            eye = any(math.acos(max(-1, min(1, o @ W.unit(f + s * 0.42 * e + d * 0.22)))) < 0.2 for e in (-1, 1))
            mouth = o @ f > 0.72 and -0.5 < la < -0.24
            if eye:
                continue
            w.part = "fog"
            w.plate(m + o * r, W.unit(o + d * 0.2 * math.sin(3 * a)), turned(o, d), (44, 13, 45), A if mouth else (B if (i + j) % 4 else W.BLUE))
    for e in (-1, 1):                                             # screwed up
        c = m + W.unit(f + s * 0.42 * e + d * 0.22) * 184
        w.part = "eye"
        for i in range(5):
            w.plate(c + s * 17 * (i - 2) + d * 7 * abs(i - 2), f, W.unit(s + d * 0.4 * (i - 2) / 2), (11, 12, 15), A)
    for k in range(34):                                           # and there is a lot more of it
        q = k / 33
        a = 2.39996 * k
        c, d2, f2, s2 = put_(-1.5 - 0.95 * q, 250 * math.sin(a) * (0.4 + 0.6 * q), 60 + 90 * ((k * 0.618) % 1))
        w.part = "bank"
        hoop(w, c, W.unit(d2 + f2 * 0.3 * math.sin(a)), f2, 48, 9, 36, 10, (B, W.BLUE) if k % 2 else (B,), tilt=0.5)


def glasses(w):
    """they are as big as two ponds"""
    c, d, f, s = put_(1.0, 0, 0)
    v = W.unit(d + f * 0.2)
    o = W.unit(np.cross(s, v))
    for e in (-1, 1):
        m = c + s * 126 * e + v * 116
        w.part = "frame"
        hoop(w, m, o, v, 100, 20, 20, 21, (C,), tilt=0)
        w.part = "lens"
        for g in range(3):
            hoop(w, m, o, v, 72 - 17 * g, (3, 4, 3)[g], 6, 6, (A,), tilt=0)
        w.part = "arm_"
        for i in range(6):
            w.plate(m + s * 100 * e + o * -(22 + 36 * i) + v * (26 - 5 * i), s, o, (15, 13, 34), C)
    w.part = "frame"
    for i in range(3):
        w.plate(c + v * (146 + 9 * (i == 1)) + s * 17 * (i - 1), o, s, (17, 20, 17), C)
    w.part = "boy"
    q, d, f, s = put_(0.86, -8)
    person(w, q, d, -f, A, C, (2.6, 2.6), 1.0)


def town(w):
    """good morning to a pillar box"""
    n = 0
    for i in range(12):
        t = -0.72 + 0.125 * i
        for z in (-330, -232, -134, 134, 232, 330):
            if abs(t - 0.24) < 0.12 and z == -232 or t > 0.72 and abs(z) < 260:
                continue
            n += 1
            c, d, f, s = put_(t, z + 9 * math.sin(3 * n))
            w_ = -1 if z > 0 else 1
            hs(w, c + d * 2, d, s * w_, (C, W.BLUE, A, C)[n % 4], (A, C, C, W.BLUE)[n % 4], 1 + (n * 7) % 3 // 2, 0.92, C if n % 4 == 1 else A)
    for i in range(16):                                           # lamps, which is not a lot of help
        t = -0.85 + 0.115 * i
        c, d, f, s = put_(t, 66 * (-1) ** i)
        w.part = "lamp"
        for h in range(3):
            w.plate(c + d * (14 + 27 * h), f, d, (7, 7, 25), W.BLUE)
        w.plate(c + d * 94, f, d, (18, 18, 20), C)
    c, d, f, s = put_(0.46, 26)
    w.part = "pillar"
    for h in range(3):
        hoop(w, c + d * (15 + 26 * h), d, f, 21, 8, 25, 10, (C,), tilt=0)
    w.plate(c + d * 86, d, f, (44, 10, 44), C)
    c, d, f, s = put_(0.24, -226)                                 # the church
    w.part = "church"
    for h in range(5):
        hoop(w, c + d * (18 + 32 * h) - f * 26, d, f, 27, 4, 31, 11, (W.BLUE,), tilt=0)
    for h in range(3):
        hoop(w, c + d * (180 + 27 * h) - f * 26, d, f, 24 - 8 * h, 4, 26, 9, (A,), tilt=0.3)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return abs(z) < 385 and -0.8 < t < 1.35 or -2.6 < t < -0.8 and abs(z) < 290

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE, A)[k // 3 % 3], (A, C, C)[k // 3 % 3], 1, 0.9)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 140, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if t < -1.45:
            return ("sea", A if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 0)
        if abs(z) < 88 and t < 1.5:
            return ("street", W.BLUE, False, 0)
        return ("land", (B, C, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(9 * lat) > 0.3 else (B if math.sin(2 * q) > 0 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    glasses(w)
    town(w)
    hands(w)
    head(w)
    rest(w)
    core(w)
    air.fill(w, "house", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "boy", "arm_", "lens", "frame", "eye", "finger", "hand", "sleeve", "fog", "lamp", "pillar", "church", "window", "door", "house", "roof", "bank", "tree", "street", "sea", "land", "core", "core")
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
    "whole": look(S * 760 + UP * 860 + F * 200, UP * 380, 104, UP),
    "face": look(at_(0.02, 30, 210)[0], at_(-1.1, 0, 230)[0], 108, at_(-0.5)[1]),
    "hands": look(at_(0.86, -40, 330)[0], at_(-0.2, 0, 190)[0], 106, at_(0.3)[1]),
    "glasses": look(at_(0.5, 40, 150)[0], at_(1.0, 0, 120)[0], 106, at_(0.75)[1]),
    "lens": look(at_(1.55, -110, 170)[0], at_(0.9, -110, 110)[0], 106, at_(1.2)[1]),
    "street": look(at_(-0.62, 0, 90)[0], at_(0.3, 0, 100)[0], 106, at_(-0.2)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Thebottomline", "cytoplasm": ("Seafront", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamydoselachus", "Charge", 4), ("VelvetWorm", "Mass", 4), ("Phyllosoma", "Time", 4), ("Uroplatus", "Space", 4), ("Apteryx", "Mass", 4))]
HIVES = []
