"""A giant asleep with a railway going up the covers.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "milktrainover"
SEED = 4740
NAME = "It Tickles at the Knee"
DESCRIPTION = "There is a railway that goes up over somebody who is asleep. It goes in a tunnel under the elbow and stops at the shoulder for milk. It is not allowed to whistle until it is past the ear. The whole line is moved a yard to the left whenever anybody turns over."
ORIGIN = {
    "maker": "somebody who is asleep",
    "today": "a railway, all the way up over the covers",
    "needs": "nobody to turn over before the half past",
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
    return R + 12 + 5 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z)) * smooth(300, 380, abs(d @ S) * R)


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def cover(t, z):
    """how high the covers are, and there is a knee"""
    along = smooth(-1.32, -1.1, t) * smooth(0.66, 0.5, t)
    mid = 104 + 62 * math.exp(-((t - 0.34) / 0.2) ** 2) + 44 * math.exp(-((t + 0.12) / 0.2) ** 2) + 34 * math.exp(-((t + 1.12) / 0.1) ** 2)
    wide = 150 + 44 * math.exp(-((t - 0.3) / 0.25) ** 2)
    y = mid * math.exp(-(abs(z) / wide) ** 3.0)
    y += 168 * math.exp(-((t + 0.58) / 0.17) ** 2 - ((z + 54) / 78) ** 2)
    y += 6 * math.sin(9 * t + z / 40)
    return 17 + along * y


def skin(t, z, up=0.0):
    c, d, f, s = put_(t, z, cover(t, z))
    a = put_(t + 0.03, z, cover(t + 0.03, z))[0] - put_(t - 0.03, z, cover(t - 0.03, z))[0]
    b = put_(t, z + 12, cover(t, z + 12))[0] - put_(t, z - 12, cover(t, z - 12))[0]
    g, x = W.unit(a), W.unit(b)
    n = W.unit(np.cross(x, g))
    n = n if n @ d > 0 else -n
    return c + n * up, n, g, float(np.linalg.norm(a)) / 0.06, float(np.linalg.norm(b)) / 24


def bed(w):
    n, m = 38, 13
    for i in range(n):
        for j in range(m):
            t, z = -1.34 + 1.92 * (i + 0.5) / n, 44 * (j - (m - 1) / 2)
            p, u, g, la, lb = skin(t, z)
            patch = ((i // 4) * 2 + (j // 3) * 3) % 5
            hue = W.BLUE if i >= n - 3 else (B, C, B, W.BLUE, C)[patch]
            w.part = "quilt"
            w.plate(p, u, g, (44 * min(1.7, lb) * 0.94, 13, 1.92 / n * min(1100, la) * 0.97), hue)
    for i in range(4):                                            # the pillow
        for j in range(7):
            t, z = 0.68 + 0.115 * i, 48 * (j - 3)
            y = 58 - 5 * (abs(j - 3) ** 1.6) * 1.0 - 9 * abs(i - 1.5)
            c, d, f, s = put_(t, z, y)
            w.part = "pillow"
            w.plate(c, W.unit(d + s * 0.13 * (j - 3) + f * 0.12 * (i - 1.5)), f, (46, 22, 0.115 * 545), W.BLUE if (i + j) % 5 else A)
    for i in range(9):                                            # and the end of the bed
        for h in range(5):
            c, d, f, s = put_(1.2, 60 * (i - 4), 24 + 43 * h)
            w.part = "headboard"
            w.plate(c, f, d, (57, 19, 41), A if h < 4 or i % 2 else W.BLUE)


def sleeper(w):
    c, d, f, s = put_(0.83, 8, 128)
    v = W.unit(f)                                                 # lying on its back, so up is along
    for i in range(7):
        a = -1.2 + 2.4 * i / 6
        r = 82 * math.cos(a)
        w.part = "head"
        hoop(w, c + f * 82 * math.sin(a) + d * 6, f, d, max(18, r), max(6, round(math.tau * r / 34)), 32, 13, (C, C, C, W.BLUE) if i % 2 else (C,), tilt=-a * 0.8)
    w.part = "eye"
    for e in (-1, 1):
        for i in range(4):
            x = (i - 1.5) / 1.5
            w.plate(c + d * (92 - 3 * abs(x)) + f * (10 - 8 * x * x) * -1 + s * (31 * e + 15 * x), d, W.unit(s + f * 0.5 * x), (8, 10, 13), B)
    for i in range(2):
        w.part = "nose"
        w.plate(c + d * (99 + 9 * i) - f * (22 - 6 * i), d, f, (22 - 7 * i, 17, 34 - 10 * i), W.BLUE)
    w.part = "mouth"
    for i in range(7):
        a = math.tau * i / 7
        w.plate(c + d * 80 - f * (52 + 13 * math.sin(a)) + s * 15 * math.cos(a), W.unit(d - f * 0.5), W.unit(f * math.cos(a) + s * math.sin(a)), (8, 9, 13), B)
    for i in range(22):
        a = 2.4 * i
        r = 0.2 + 0.052 * i
        o = W.unit(f * math.cos(r) + (d * math.cos(a) + s * math.sin(a)) * math.sin(r))
        if o @ d > 0.82:
            continue
        w.part = "hair"
        w.plate(c + d * 6 + o * 94, W.unit(np.cross(o, s) + s * 0.01), W.unit(o + s * 0.4 * math.sin(i)), (17, 15, 38), B if i % 3 else A)
    for k in range(3):                                            # and it does snore
        q, d2, f2, s2 = put_(0.66 - 0.05 * k, 74 + 44 * k, 300 + 46 * k)
        z = 13 + 6 * k
        w.part = "snore"
        for y in (-1, 1):
            w.plate(q + d2 * z * y, f2, s2, (8, 9, 2.4 * z), W.BLUE)
        w.plate(q, f2, W.unit(d2 + s2), (8, 9, 2.7 * z), W.BLUE)
    P = [(0.42, 196, 116), (0.2, 236, 84), (-0.04, 226, 96), (-0.14, 150, 196), (-0.17, 60, 224), (-0.17, 4, 218)]
    Q = [put_(t, z, y)[0] for t, z, y in P]                       # one arm out, over the top
    for a, b in zip(Q[:-1], Q[1:]):
        g = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        k = max(2, round(L / 34))
        for i in range(k):
            w.part = "arm"
            hoop(w, a + g * L * (i + 0.5) / k, g, W.unit(a), 33, 8, L / k * 0.96, 12, (A, A, W.BLUE), tilt=0)
    c, d, f, s = put_(-0.17, -34, 214)
    for i in range(4):
        w.part = "hand"
        w.plate(c - s * (10 + 9 * (i % 2)) + f * 21 * (i - 1.5) + d * 22, d, s, (17, 17, 58), C)


def way(q):
    """up at the foot, over the knee, and past the ear"""
    t = -1.22 + 1.68 * q
    return t, -64 * math.sin(math.pi * q * 1.0) + 96 * smooth(0.55, 0.9, q)


def railway(w):
    n = 74
    P = []
    for i in range(n + 1):
        t, z = way(i / n)
        P.append((skin(t, z, 20)[0], skin(t, z)[1]))
    for i in range(n):
        a, b = P[i][0], P[i + 1][0]
        g = W.unit(b - a)
        x = W.unit(np.cross(g, P[i][1]))
        u = np.cross(x, g)
        u = u if u @ P[i][1] > 0 else -u
        c = (a + b) / 2
        w.part = "tie"
        w.plate(c - u * 4, u, x, (12, 8, 50), W.BLUE)
        for e in (-1, 1):
            w.part = "rail"
            w.plate(c + u * 5 + x * 16 * e, u, g, (6, 9, float(np.linalg.norm(b - a)) * 1.02), A)
    for k in range(8):                                            # it is not allowed to whistle yet
        i = 34 + 4 * k if k < 7 else 34 + 4 * k
        i = min(i, n - 2)
        a, b = P[i][0], P[i + 2][0]
        g = W.unit(b - a)
        x = W.unit(np.cross(g, P[i][1]))
        u = np.cross(x, g)
        u = u if u @ P[i][1] > 0 else -u
        c = (a + b) / 2
        w.part = "train"
        hue = C if k == 7 else (B, W.BLUE)[k % 2]
        w.plate(c + u * 27, u, g, (32, 30, 40), hue)
        w.plate(c + u * 47, u, g, (36, 8, 43), C if k != 7 else B)
        if k == 7:
            w.plate(c + u * 60 + g * 10, g, u, (11, 11, 21), W.BLUE)
    c, n1, g, _, _ = skin(0.36, 128, 8)                           # stops at the shoulder for milk
    x = np.cross(n1, g)
    for i in range(4):
        w.part = "station"
        w.plate(c + g * 34 * (i - 1.5) + n1 * 9, n1, g, (44, 13, 32), W.BLUE)
        w.plate(c + g * 34 * (i - 1.5) + n1 * 76, W.unit(n1 + x * 0.3), g, (54, 9, 32), B)
        w.plate(c + g * 34 * (i - 1.5) + x * 12 + n1 * 42, g, n1, (8, 8, 54), C)
    for i in range(5):
        w.part = "churn"
        hoop(w, c + g * 24 * (i - 2) - x * 12 + n1 * 26, n1, g, 8, 6, 20, 6, (A,), tilt=0.1)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.5 < t < 1.4 and abs(y) < 330

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k % 3], (C, A, B)[k % 3], 1 + (k * 5 % 4) // 2, 0.9, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if -1.3 < t < 0.55 and abs(z) < 265:
            return None
        return ("land", ((C if d @ S > 0 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B, C, W.BLUE, A)[(int((lat + 2) * 2.4) + int((q + 4) * 1.6)) % 4], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bed(w)
    sleeper(w)
    railway(w)
    rest(w)
    core(w)
    air.fill(w, "barrel", "train", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bottle")
    land.first(w, "eye", "mouth", "nose", "snore", "churn", "station", "hand", "train", "rail", "tie", "arm", "hair", "head", "pillow", "headboard", "quilt", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(S * -760 + UP * 900 + F * 200, UP * 500, 104, UP),
    "knee": look(at_(-1.25, -130, 230)[0], at_(-0.55, -40, 230)[0], 106, at_(-0.9)[1]),
    "along": look(at_(-0.52, 30, 380)[0], at_(0.55, 30, 170)[0], 106, at_(0.0)[1]),
    "elbow": look(at_(-0.42, 130, 170)[0], at_(0.12, 30, 190)[0], 108, at_(-0.2)[1]),
    "face": look(at_(0.3, -190, 380)[0], at_(0.8, 0, 150)[0], 104, at_(0.55)[1]),
    "station": look(at_(0.08, 240, 330)[0], at_(0.42, 90, 190)[0], 106, at_(0.25)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Rails", "cytoplasm": ("Midnight", "layers"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoleCricket", "Space", 4), ("Ichneumon", "Charge", 4), ("Alucita", "Mass", 4), ("Mantid", "Time", 4), ("OrchidMantis", "Space", 4))]
HIVES = []
