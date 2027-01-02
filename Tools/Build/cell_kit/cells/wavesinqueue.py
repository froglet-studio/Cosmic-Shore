"""Nine waves behind a rope, waiting to be told they can go in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wavesinqueue"
SEED = 4739
NAME = "It Says It Has Booked"
DESCRIPTION = "Nine waves are standing behind a rope, waiting to be let onto the beach one at a time. The beach has a man with a whistle. The next one is up on its toes. The big one at the back says it has booked. One that has been is coming back round to go again."
ORIGIN = {
    "maker": "a man with a whistle, on the beach",
    "today": "nine waves, and one rope",
    "needs": "the next one to come down off its toes",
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
    return R + 12 + 5 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def wave(w, t, z, wide, tall, hue, part, toes=0, head=1):
    """standing up, with the top just turning over"""
    c, d, f, s = put_(t, z, 0)
    f = f * head
    s = np.cross(d, f)
    line = [(-0.62, 0.0), (-0.44, 0.24), (-0.30, 0.48), (-0.17, 0.70), (0.0, 0.88), (0.21, 0.99), (0.43, 1.0), (0.61, 0.90), (0.70, 0.74)]
    line = [(x * tall * 0.62, y * tall + toes) for x, y in line]
    m = max(3, round(wide / 40))
    for i in range(len(line) - 1):
        (x0, y0), (x1, y1) = line[i], line[i + 1]
        g = W.unit(f * (x1 - x0) + d * (y1 - y0))
        L = math.hypot(x1 - x0, y1 - y0)
        for j in range(m):
            u = (j + 0.5) / m * 2 - 1
            w.part = part
            w.plate(c + f * ((x0 + x1) / 2 - 16 * u * u) + d * ((y0 + y1) / 2 - 10 * u * u) + s * wide / 2 * u, W.unit(np.cross(g, s) + s * 0.12 * u * (1 if np.cross(g, s) @ f < 0 else -1)), g, (wide / m * 0.95, 14, L * 1.05), W.BLUE if i >= 6 else (hue if (i * 2 + j) % 7 else W.BLUE))
    for i in range(3):                                            # the front of it
        for j in range(m):
            u = (j + 0.5) / m * 2 - 1
            q = (i + 0.5) / 3
            w.part = part
            w.plate(c + f * (tall * (0.04 - 0.1 * q) - 16 * u * u) + d * (tall * 0.6 * q + toes) + s * wide / 2 * u * 0.96, f, d, (wide / m * 0.92, 13, tall * 0.2 * 0.95), hue)
    y = tall * 0.47 + toes
    w.part = "eye"
    for e in (-1, 1):
        w.plate(c + f * (tall * 0.0 + 14) + d * y + s * wide * 0.17 * e, f, d, (wide * 0.13, 13, tall * 0.13), W.BLUE)
        w.plate(c + f * (tall * 0.0 + 24) + d * (y - 3) + s * wide * 0.17 * e, f, d, (wide * 0.055, 9, tall * 0.06), B)
    if toes:
        for i in range(m * 2):
            w.part = "toe"
            w.plate(c + f * 4 + s * wide * ((i + 0.5) / (2 * m) - 0.5) * 0.9 + d * toes / 2, f, d, (11, 16, toes), W.BLUE if i % 2 else hue)
    for i in range(m + 1):                                        # it is only froth
        u = 2 * i / m - 1
        w.part = "froth"
        w.plate(c + f * line[-1][0] + d * (line[-1][1] - 16) + s * wide / 2 * u * 0.94, f, W.unit(d + s * 0.3 * (-1) ** i), (15, 13, 27), W.BLUE)


def queue(w):
    for k in range(9):                                            # the big one at the back says it has booked
        tall = 104 + 9 * k + (92 if k == 8 else 0) - 26 * (k == 3)
        wave(w, 0.06 - 0.27 * k - 0.06 * (k == 8), 12 * math.sin(2 * k), 150 + 5 * k + 62 * (k == 8), tall, A, "wave", 27 if k == 0 else 0)
    for k in range(3):                                            # coming back round to go again
        wave(w, 0.55 - 0.62 * k, 292 + 22 * k, 104, 78, C, "again", 0, -1)
    c0 = None
    for e in (-1, 1):                                             # behind a rope
        for i in range(19):
            t = 0.22 - 0.135 * i
            z = 158 * e + 20 * smooth(1.6, 2.2, -t) * e
            c, d, f, s = put_(t, z)
            for h in range(3):
                w.part = "post"
                w.plate(c + d * (15 + 27 * h), f, d, (13, 13, 25), C)
            w.plate(c + d * 90, d, f, (21, 14, 21), W.BLUE)
            n = put_(t - 0.135, 158 * e, 0)[0]
            for j in range(3):
                q = (j + 0.5) / 3
                p = c + (n - c) * q
                w.part = "rope"
                w.plate(p + W.unit(p) * (76 - 22 * math.sin(math.pi * q)), W.unit(p), W.unit(n - c - W.unit(p) * 60 * (0.5 - q) * -1), (10, 10, 23), B)
    for j in range(7):                                            # and it goes across, here
        c, d, f, s = put_(0.25, 46 * (j - 3))
        w.part = "rope"
        w.plate(c + d * (62 - 14 * math.cos((j - 3) * 0.45)), d, s, (12, 12, 44), B)


def beach(w):
    c, d, f, s = put_(0.62, -118)                                 # has a man with a whistle
    g = turned(d, -f + s * 0.5)
    x = np.cross(d, g)
    for i in (-1, 1):
        for j in (-1, 1):
            for h in range(5):
                w.part = "chair"
                w.plate(c + g * (44 - 4 * h) * i + x * (40 - 4 * h) * j + d * (18 + 34 * h), g, d, (12, 12, 32), W.BLUE if h % 2 else B)
    w.plate(c + d * 184, d, g, (74, 13, 74), B)
    for h in range(3):
        w.plate(c - g * 38 + d * (206 + 31 * h), g, d, (70, 11, 29), B)
    w.part = "man"
    person(w, c + d * 192, d, g, C, W.BLUE, (2.6, 1.3), 1.35)
    c, d, f, s = put_(0.62, 60)
    for h in range(4):                                            # one at a time, please
        w.part = "sign"
        w.plate(c + d * (16 + 29 * h), f, d, (11, 11, 27), W.BLUE)
    w.plate(c + d * 158, -f, d, (118, 11, 76), B)
    for i in range(3):
        w.plate(c + d * (178 - 20 * i) - f * 9, -f, s, (8, 6, (84, 62, 74)[i]), W.BLUE)
    for k in range(17):
        c, d, f, s = put_(1.0 + 0.11 * (k % 5), 84 * (k // 5) - 130 + 26 * math.sin(3 * k))
        if k % 3 == 0:
            w.part = "umbrella"
            for h in range(3):
                w.plate(c + d * (15 + 29 * h), f, d, (7, 7, 27), W.BLUE)
            hoop(w, c + d * 92, d, f, 30, 9, 9, 33, ((C, B, A)[k // 3 % 3], W.BLUE), tilt=0.35)
        else:
            w.part = "folk"
            person(w, c, d, -f, (B, A, C)[k % 3], (C, W.BLUE, A)[k // 3 % 3], ((0.4, 0.4), (2.2, 0.4))[k % 2], 0.72)


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return abs(y) < 210 and (t < 0.8 or t > 2.6) or -1.1 < t < 0.9 and 0 < y < 400 or 0.4 < t < 1.7 and abs(y) < 240

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        t = math.atan2(d @ F, d @ UP)
        if t < 0.1 or t > 2.6:
            w.part = "wavelet"
            for i in range(3):
                w.plate(c + f * (22 * i - 22) + d * (8 + 17 * (i == 1)), W.unit(d + f * 0.5 * (i - 1)), S, (24, 8, 58), A if i else W.BLUE)
        else:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k % 3], (C, B, B)[k % 3], 1 + (k * 5 % 4) // 2, 0.95, A)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if 0.3 + 0.04 * math.sin(z / 40) > t > -2.5 and abs(z) < 136:
            return ("lane", B if (i + h) % 4 else W.BLUE, False, 0)
        if t < 0.12 + 0.05 * math.sin(z / 50) or t > 2.6:
            return ("sea", A if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("sand", (C if t < 1.8 else B) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(4 * q) * 0.35 > lat else ((C if lat < 0.7 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    queue(w)
    beach(w)
    rest(w)
    core(w)
    air.fill(w, "shell", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "eye", "toe", "froth", "rope", "man", "folk", "post", "sign", "umbrella", "chair", "wave", "again", "wavelet", "window", "door", "house", "roof", "tree", "lane", "sea", "sand", "land", "core", "core")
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
    "whole": look(S * -700 + UP * 900 + F * 420, UP * 480, 104, UP),
    "next": look(at_(0.58, -20, 110)[0], at_(-0.05, 0, 90)[0], 108, at_(0.3)[1]),
    "side": look(at_(0.1, -330, 170)[0], at_(-0.35, 0, 90)[0], 106, at_(-0.1)[1]),
    "along": look(at_(-0.68, 60, 260)[0], at_(-2.0, 0, 130)[0], 106, at_(-1.2)[1]),
    "booked": look(at_(-1.55, -140, 220)[0], at_(-2.2, 0, 130)[0], 106, at_(-1.9)[1]),
    "man": look(at_(1.05, 40, 230)[0], at_(0.45, -80, 190)[0], 106, at_(0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Thisoneisoverdue", "cytoplasm": ("Seafront", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Murex", "Space", 4), ("Pagurus", "Mass", 4), ("Megaptera", "Time", 2), ("Hammerhead", "Charge", 2), ("Shark", "Mass", 2))]
HIVES = []
