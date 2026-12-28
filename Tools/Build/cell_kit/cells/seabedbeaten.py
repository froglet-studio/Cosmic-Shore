"""The bottom of the sea has been taken up to be beaten.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seabedbeaten"
SEED = 4696
NAME = "Mind, There Is a Lot of Sand in It"
DESCRIPTION = "It is over a line between two mountains and there are forty women with carpet beaters. They do it every thousand years whether it needs it or not. A lot of anchors have come out. The sea is stood in the yard in baths. Underneath where it was there is newspaper, and people keep stopping to read it. The flatfish did not get off in time and have a pattern now. There is a burn by the vents. Somebody has found the other earring. It has to be back down before the tide wants it and nobody has marked which way round. Fly along the line with it hanging both sides, through the dust, and over the floor where it has been taken up."
ORIGIN = {
    "maker": "forty women, and a very good drying day",
    "today": "the bottom of the sea, and somewhere to hang it",
    "needs": "it back down by the time the tide comes",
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


HL = 408.0                                                        # how high the line is


def rise(d):
    return table(d, 452, 0.42)


def sag(z):
    return HL - 40 * (1 - (z / 400) ** 2)


def mountains(w):
    """a line between two of them"""
    for e in (-1, 1):
        for i in range(11):
            r = 122 * (1 - i / 11.5) ** 0.85 + 8
            w.part = "mountain"
            hoop(w, G(0, 16 + 40 * i, 436 * e), UP, F, r, max(6, round(math.tau * r / 46)), 41, 13, (W.BLUE,) if i > 7 else ((B, B, W.BLUE) if i % 2 else (B,)), tilt=0.36, off=0.3 * i)
        w.part = "hook"
        w.plate(G(0, HL + 8, 424 * e), UP, S, (22, 22, 26), C)
    w.part = "rope"
    for i in range(22):
        z = -400 + 36.4 * (i + 0.5)
        w.plate(G(0, sag(z) + 11, z), UP, S, (9, 9, 34), C if i % 2 else W.BLUE)


def sheet(w):
    """the flatfish did not get off in time"""
    for j in range(-8, 9):
        z = 44 * j
        for e in (-1, 1):
            n = 8 if e > 0 else 7
            pts = []
            for i in range(n + 1):
                q = i / n
                x = e * (12 + 60 * q + 26 * math.sin(3.2 * q + 0.7 * j) * q + (30 * q * q if j % 5 == 2 else 0))
                pts.append(G(x, sag(z) - 4 - (300 if e > 0 else 262) * q, z))
            for i in range(n):
                v = pts[i + 1] - pts[i]
                L = float(np.linalg.norm(v))
                v = W.unit(v)
                nn = W.unit(np.cross(v, S))
                c = (pts[i] + pts[i + 1]) / 2
                deep = math.sin(0.5 * j + 0.9 * i) + math.cos(0.8 * i - 0.4 * j) > 0.45
                w.part = "seabed"
                w.plate(c, nn, v, (41, 11, L * 0.92), W.BLUE if i == n - 1 else (A if deep else C))
                o = nn if nn @ F * e > 0 else -nn
                if (i * 5 + j * 3) % 7 == 0:                      # coral, and what lives there
                    w.part = "coral"
                    for g in (-1, 0, 1):
                        w.plate(c + o * 22 + S * 10 * g, S, W.unit(o + S * 0.7 * g - UP * 0.3), (8, 8, 28), B)
                elif (i * 3 + j * 5) % 11 == 4:
                    w.part = "flatfish"
                    w.plate(c + o * 11, o, W.unit(S + v * 0.5), (25, 6, 34), B if deep else A)
                    w.plate(c + o * 11 + W.unit(S + v * 0.5) * 25, o, W.unit(S + v * 0.5), (16, 5, 11), B if deep else A)


def beaters(w):
    """whether it needs it or not"""
    for k in range(16):
        e = (-1) ** k
        z = 49 * (k - 7.5)
        x = e * (178 + 14 * (k % 3))
        c = G(x, 3, z)
        f = -F * e
        w.part = "woman"
        person(w, c, UP, f, (B, C, W.BLUE, A)[k % 4], (C, B, A, W.BLUE)[k % 4], (0.5, 2.5), 1.08)
        s = np.cross(UP, f)
        q = c + UP * 112 + s * 32 + f * 26
        v = W.unit(UP * 0.8 + f)
        w.part = "beater"
        for i in range(2):
            w.plate(q + v * (13 + 25 * i), s, v, (6, 6, 23), C)
        hoop(w, q + v * 71, W.unit(np.cross(v, s)), v, 17, 7, 6, 6, (C,), tilt=0)
    for k in range(66):                                           # mind, there is a lot of sand in it
        a = 2.4 * k
        q = (k + 0.5) / 66
        w.part = "dust"
        x = (92 + 150 * q) * (1 if k % 2 else -1) + 16 * math.sin(a)
        w.plate(G(x, 118 + 230 * ((k * 0.618) % 1), 340 * math.sin(1.7 * k)), W.unit(F * math.sin(a) + UP), W.unit(S + F * math.cos(a)), (14, 12, 17), W.BLUE if k % 3 else C)
    w.part = "anchor"                                             # a lot of these have come out
    for k in range(5):
        c = G(150 * (-1) ** k + 30 * math.sin(k), 26, 142 * (k - 2) + 24)
        v = W.unit(UP + F * 0.7 * (-1) ** k)
        s = S
        for i in range(3):
            w.plate(c + v * (22 * i - 8), s, v, (11, 11, 21), A)
        w.plate(c + v * 34, v, s, (9, 9, 44), A)
        for e in (-1, 1):
            w.plate(c - v * 20 + s * 19 * e, W.unit(np.cross(v, s)), W.unit(s * e + v * 0.6), (11, 11, 26), A)


def baths(w):
    """the sea is stood in the yard"""
    for k in range(14):
        e = 1 if k % 2 else -1
        x, z = e * 292, 98 * (k // 2 - 3)
        c = G(x, 0, z)
        w.part = "tub"
        for g in (-1, 1):
            w.plate(c + F * 50 * g + UP * 26, W.unit(F * g - UP * 0.2), S, (42, 9, 70), W.BLUE)
            w.plate(c + S * 38 * g + UP * 26, W.unit(S * g - UP * 0.2), F, (42, 9, 88), W.BLUE)
        w.part = "seawater"
        for i in range(2):
            w.plate(c + F * (43 * i - 21) + UP * 38, W.unit(UP + F * 0.14 * (-1) ** i), F, (60, 8, 40), A)
        w.part = "flatfish"
        if k % 3 == 0:                                            # this one had most of a whale in it
            for i in range(3):
                w.plate(c + F * (24 * i - 24) + UP * (62 + 13 * (i == 1)), F, UP, (42, 40, 22), B)
            for g in (-1, 1):
                w.plate(c - F * 48 + UP * 88 + S * 15 * g, F, W.unit(S * g + UP * 0.5), (18, 7, 28), B)
        else:
            w.plate(c + UP * 56, S, W.unit(UP + F * 0.6), (15, 9, 31), C)
            w.plate(c + UP * 38 - F * 12, S, W.unit(UP - F * 0.4), (13, 5, 13), C)


def rest(w):
    def clear(d, x, z):
        return d @ UP > 0.62 or abs(math.asin(max(-1, min(1, d @ S))) * R) > 330 and d @ UP > 0.35

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 0:                                            # it did not expect to be so far from home
            w.part = "boat"
            m = np.cross(d, f)
            v = W.unit(d + m * 0.5)
            q = np.cross(f, v)
            for i in range(3):
                for e in (-1, 1):
                    w.plate(c + d * 26 + f * (38 * i - 38) + q * (15 if i != 1 else 21) * e, W.unit(q * e - v * 0.5), f, (32, 8, 36), (B, A)[k // 4 % 2])
        elif k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, C)[k // 2 % 3], (C, B, B)[k // 2 % 3], 1 + k % 3 // 2, 0.95)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.62 and rise(d) * (d @ UP) > BASE - 1:       # and people keep stopping to read it
            x, z = BASE * (d @ F) / (d @ UP), BASE * (d @ S) / (d @ UP)
            if abs(x) > 245:
                return ("yard", C if (i + h) % 4 else W.BLUE, False, 0)
            return ("paper", B if int((z + 900) / 24) % 4 == 0 and int((x + 900) / 70) % 5 else W.BLUE, False, 0)
        return ("land", (C, A, W.BLUE, B)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(2 * q) + math.cos(5 * lat) > 0.2 else (C if int((lat + 2) * 9) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    beaters(w)
    sheet(w)
    mountains(w)
    baths(w)
    rest(w)
    core(w)
    air.fill(w, "shell", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "beater", "woman", "coral", "flatfish", "anchor", "dust", "hook", "rope", "mountain", "seabed", "seawater", "tub", "boat", "window", "door", "house", "roof", "tree", "paper", "yard", "land", "core", "core")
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
    "whole": look(F * 820 + UP * 900 + S * 300, UP * 640, 102, UP),
    "side": look(G(330, 210, -250), G(60, 220, 60), 106, UP),
    "tent": look(G(0, 128, -300), G(0, 190, 160), 108, UP),
    "line": look(G(-150, 470, -330), G(20, 330, 40), 104, UP),
    "baths": look(G(330, 130, 380), G(270, 40, -60), 106, UP),
    "news": look(G(-230, 100, 330), G(-120, 60, -100), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Netting", "cytoplasm": ("Seafront", "clumps"), "sky": "Trench"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelmon", "Mass", 4), ("Tursiops", "Charge", 2), ("Puffer", "Space", 4), ("Porpita", "Time", 4), ("Amblyrhynchus", "Mass", 4))]
HIVES = []
