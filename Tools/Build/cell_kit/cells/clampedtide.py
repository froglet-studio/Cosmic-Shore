"""the tide has been clamped for staying too long
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "clampedtide"
SEED = 4774
NAME = "Two Hours, It Says, Quite Clearly"
DESCRIPTION = "The tide has been clamped. It said two hours on the sign and it had been in since ten past nine. There is a big yellow boot on the front wave and a ticket stuck on it. It is trying to look as though it is not the sea. The man is writing down its number, which is very long."
ORIGIN = {
    "maker": "the sea, which had only popped in",
    "today": "a big yellow boot, and a sign",
    "needs": "to have read the sign",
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
    return R + 12


def prof(u):
    """the front wave from the side: along, up"""
    KEYS = ((-330, 6), (-250, 40), (-180, 110), (-126, 212), (-62, 310), (24, 356), (102, 330), (146, 262), (136, 196))
    q = u * (len(KEYS) - 1)
    i = min(int(q), len(KEYS) - 2)
    g = q - i
    g2 = [KEYS[max(0, min(len(KEYS) - 1, i + m))] for m in (-1, 0, 1, 2)]
    return tuple(0.5 * (2 * g2[1][x] + (g2[2][x] - g2[0][x]) * g + (2 * g2[0][x] - 5 * g2[1][x] + 4 * g2[2][x] - g2[3][x]) * g * g + (3 * g2[1][x] - g2[0][x] - 3 * g2[2][x] + g2[3][x]) * g ** 3) for x in (0, 1))


def WV(u, y, out=0.0):
    """a place on it; the wave runs across, y"""
    x, z = prof(u)
    x1, z1 = prof(min(1, u + 0.01))
    x0, z0 = prof(max(0, u - 0.01))
    b = y / R
    d = W.unit(UP * math.cos(b) + S * math.sin(b))
    k = 1 - 0.55 * (abs(y) / 420) ** 2.4
    v = W.unit(F * (x1 - x0) + d * (z1 - z0))
    side = W.unit(np.cross(d, F))
    n = W.unit(np.cross(side, v))
    n = n if n @ (d - F * 0.6) > 0 else -n
    return d * (R + 14 + z * k) + F * x + n * out, n, v, d


def wave(w):
    m = 20
    n = 17
    for i in range(m):
        u = (i + 0.5) / m
        for j in range(-(n // 2), n // 2 + 1):
            y = 50 * j
            c, nn, v, d = WV(u, y)
            a = WV(min(1, u + 0.5 / m), y)[0] - WV(max(0, u - 0.5 / m), y)[0]
            b = WV(u, y + 25)[0] - WV(u, y - 25)[0]
            foam = i >= m - 2 or (i == m - 3 and j % 2)
            w.part = "foam" if foam else "wave"
            w.plate(c, nn, W.unit(a), (float(np.linalg.norm(b)) * 0.96, 14, float(np.linalg.norm(a)) * 0.96), W.BLUE if foam or (i * 3 + j) % 7 == 0 else A)
    for e in (-1, 1):                                             # as though it is not the sea
        c, nn, v, d = WV(0.60, 74 * e, 12)
        c, nn, v, d = WV(0.79, 80 * e, 14)
        s = W.unit(np.cross(d, F))
        w.part = "eye"
        w.plate(c, nn, v, (56, 12, 62), W.BLUE)
        w.plate(c + nn * 11 + s * 15 - v * 13, nn, v, (24, 11, 28), B)
        w.plate(WV(0.68, 82 * e, 13)[0], nn, W.unit(s + v * 0.1), (15, 14, 66), B)
    for k in range(9):                                            # what it had in its pockets
        c, nn, v, d = WV(0.12 + 0.05 * (k % 4), -340 + 84 * k, 12)
        s = W.unit(np.cross(d, F))
        w.part = "boat"
        hue = (C, B, W.BLUE)[k % 3]
        for e in (-1, 1):
            w.plate(c + F * 13 * e + d * 13, W.unit(F * e - d * 0.4), s, (24, 8, 58), hue)
        w.plate(c + d * 62, F, W.unit(d + s * 0.2), (36, 6, 62), W.BLUE if hue != W.BLUE else C)


def G(x, y, z=0.0):
    """in the car park: x out from the wave, y across"""
    return at_(x / R, y, z + 1)


def boot(w):
    c, d, f, s = G(178, -196, 0)                                  # the clamp
    for r, n, z in ((92, 14, 0), (50, 8, 0)):
        for i in range(n):
            a = math.tau * i / n
            o = d * math.cos(a) + f * math.sin(a)
            w.part = "boot"
            w.plate(c + d * 176 + s * 40 + o * r, s, o, (math.tau * r / n * 0.92, 20, 40), C if r == 92 or i % 2 else W.BLUE)
    w.plate(c + d * 176 + s * 40, s, d, (44, 30, 44), B)
    for i in range(5):
        w.plate(c + d * (22 + 30 * i) + s * 40 - f * 8 * (4 - i) * 0.4, s, d, (40, 26, 29), C)
    for e, z in ((1, 262), (-1, 96)):                             # its jaws
        for i in range(4):
            q = c + d * (z + 6 * e * i) + s * (40 - 38 * (i + 0.5))
            w.plate(q, d, s, (44, 26, 37), C if i % 2 else W.BLUE)
        for i in range(3):
            w.plate(c + d * (z + 24 * e) + s * -122 - f * (30 + 38 * i), d, f, (36, 26, 37), C)
    for i in range(3):
        for h in range(4):                                        # the ticket
            p, nn, v, d1 = WV(0.86, 214 + 34 * i, 16)
            w.part = "ticket"
            w.plate(p + d1 * (22 - 34 * h) + F * (12 + 5 * h), W.unit(F + d1 * 0.1), d1, (33, 9, 33), W.BLUE)
            if h:
                w.part = "ink"
                w.plate(p + d1 * (22 - 34 * h) + F * (22 + 5 * h), F, W.unit(np.cross(d1, F)), (8, 7, 27 if i < 2 else 14), B)
    c, d, f, s = G(300, 96)                                       # the sign
    for h in range(5):
        w.part = "post"
        w.plate(c + d * (22 + 41 * h), f, d, (13, 13, 40), W.BLUE)
    for i in range(-2, 3):
        for h in range(3):
            w.part = "sign"
            w.plate(c + d * (230 + 43 * h) + s * 42 * i, f, d, (41, 12, 42), B)
    for (a1, b1, a2, b2) in ((-62, 48, -30, 48), (-30, 48, -30, 14), (-30, 12, -62, 12), (-62, 12, -62, -24), (-62, -26, -28, -26), (10, 48, 10, -28), (46, 48, 46, -28), (12, 10, 44, 10)):
        p = c + d * (273 + (b1 + b2) / 2) + s * (a1 + a2) / 2 + f * 13
        v = W.unit(s * (a2 - a1) + d * (b2 - b1))
        w.part = "ink"
        w.plate(p, f, v, (11, 9, math.hypot(a2 - a1, b2 - b1) + 7), W.BLUE)
    c, d, f, s = G(282, -40)                                      # writing down its number
    w.part = "folk"
    person(w, c, d, W.unit(-f), B, C, (1.2, 1.4), 2.0)
    w.part = "ticket"
    w.plate(c + d * 122 - f * 44, W.unit(d - f * 0.5), s, (40, 8, 32), W.BLUE)


def park(w):
    for m in range(3):                                            # everybody else read it
        for j in range(-4, 5):
            c, d, f, s = G(432 + 158 * m, 84 * j)
            if m == 0 and abs(j) < 2:
                continue
            w.part = "bay"
            w.plate(c + s * 42 + d * 3, d, f, (7, 9, 104), W.BLUE)
            if (j * 3 + m) % 5 == 0:
                continue
            hue = (C, B, A, C, W.BLUE)[(j + 2 * m) % 5]
            w.part = "car"
            w.plate(c + d * 26, d, f, (48, 24, 92), hue)
            w.plate(c + d * 50 - f * 6, d, f, (42, 21, 48), W.BLUE if hue != W.BLUE else A)
            for e in (-1, 1):
                for i in (-1, 1):
                    w.plate(c + s * 31 * e + f * 27 * i + d * 14, s, d, (22, 10, 22), B if hue != B else W.BLUE)


def rest(w):
    def clear(d, x, z):
        fw = d @ F
        return d @ UP > 0.05 and abs(d @ S) < 0.78 and fw > -0.62 or d @ UP > -0.25 and fw > 0.5 and abs(d @ S) < 0.75

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if d @ F < 0.1:                                           # the rest of it is waiting outside
            s = np.cross(d, f)
            for h in range(4):
                a = 0.5 + 0.62 * h
                for i in range(-2, 3):
                    w.part = "wavelet"
                    w.plate(c + s * 30 * i + f * 44 * math.cos(a) + d * (44 * math.sin(a) * (1 - 0.1 * i * i) + 4), W.unit(f * math.cos(a) + d * math.sin(a)), s, (26, 10, 29), W.BLUE if h == 0 else (A if k % 3 else B))
        else:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k % 3], (B, C, A)[k % 3], 1 + k % 3, 0.95, A)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        if d @ F > 0.12 and d @ UP > -0.45:
            return ("tarmac", B if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        if d @ F > 0.12:
            return ("land", C if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("sea", (A if d @ UP > -0.2 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if lat < 0.3 * math.sin(3 * q) else (C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boot(w)
    park(w)
    wave(w)
    rest(w)
    core(w)
    air.fill(w, "car", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="key")
    land.first(w, "ink", "eye", "ticket", "boot", "post", "sign", "boat", "folk", "foam", "wave", "car", "bay", "wavelet", "window", "door", "house", "roof", "tarmac", "sea", "land", "core", "core")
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
    "whole": look(F * 960 + UP * 760 - S * 260, UP * 540, 106, UP),
    "boot": look(G(520, -330, 230)[0], G(120, -130, 200)[0], 106, G(300, -200)[1]),
    "curl": look(WV(0.55, 400, -90)[0], WV(0.55, -60, -120)[0], 110, UP),
    "sign": look(G(620, 110, 270)[0], G(120, 0, 210)[0], 106, G(400, 60)[1]),
    "park": look(G(860, -60, 250)[0], G(300, 0, 120)[0], 106, G(600, 0)[1]),
    "behind": look(at_(-1.22, 120, 260)[0], at_(-0.2, 0, 260)[0], 106, at_(-0.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Orbits", "cytoplasm": ("Tideline", "layers"), "sky": "Tissue"}
FLORA = [
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpinyLobster", "Time", 4), ("EagleRay", "Space", 2), ("SpanishDancer", "Charge", 4), ("AngelShark", "Mass", 4), ("SandDollar", "Charge", 4))]
HIVES = []
