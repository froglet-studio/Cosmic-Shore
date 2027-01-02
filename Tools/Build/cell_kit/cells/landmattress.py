"""The horizon being turned over like a mattress.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "landmattress"
SEED = 4852
NAME = "Mind the Village"
DESCRIPTION = "You have got to turn the land over twice a year, or it goes flat where the town is. Somebody takes that end, and somebody takes this end. Mind the village. It is all roots and moles and one old boot under there, and it smells of March."
ORIGIN = {
    "maker": "two people, one at each end",
    "today": "the country, and somewhere to put your feet",
    "needs": "everybody to hold on",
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


def rise(d):
    return R + 16 + 13 * math.sin(6 * float(d @ F) + 5 * float(d @ S)) * (1 - smooth(0.62, 0.78, float(d @ UP)))


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def prof(q):
    """from the edge that is still down, up, and just starting to go over"""
    a = 0.20 + 1.95 * q ** 0.85
    return a


PTS = [(-150.0, 26.0)]
for k_ in range(40):
    a_ = 0.95 + 0.95 * (k_ / 39) ** 1.3
    PTS.append((PTS[-1][0] + 14.2 * math.cos(a_), PTS[-1][1] + 14.2 * math.sin(a_)))


def on(q):
    i = min(39, int(q * 40))
    a, b = PTS[i], PTS[i + 1]
    t = q * 40 - i
    v = W.unit(F * (b[0] - a[0]) + UP * (b[1] - a[1]))
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, v, np.cross(v, S)


def rest(w):
    ny, nq = 15, 13
    for i in range(nq):                                           # you have got to turn it over
        q = (i + 0.5) / nq
        x, z, v, o = on(q)
        if o @ F > 0:
            o = -o                                                # o is the side that was underneath
        for j in range(ny):
            y = 46 * (j - 7)
            dip = 7 * math.cos(math.pi * i) * math.cos(math.pi * j)
            w.part = "turf"
            w.plate(P(x, y, z) - o * (15 + dip), o, v, (43, 14, 41), A if (3 * i + j) % 7 else W.BLUE)
            w.part = "under"
            w.plate(P(x, y, z) + o * (15 + dip), o, v, (43, 14, 41), B if (i + 2 * j) % 6 else W.BLUE)
        for e in (-1, 1):
            w.part = "edge"
            w.plate(P(x, 348 * e, z), S, v, (52, 13, 42), C if i % 2 else W.BLUE)
    x, z, v, o = on(0.999)
    for j in range(ny):
        w.part = "edge"
        w.plate(P(x, 46 * (j - 7), z) + v * 9, v, S, (52, 13, 43), C if j % 2 else W.BLUE)
    for k in range(15):                                           # mind the village
        q = (0.16, 0.36, 0.56, 0.76, 0.92)[k % 5]
        y = 226 * (k // 5 - 1) + 44 * (-1) ** k
        x, z, v, o = on(q)
        if o @ F > 0:
            o = -o
        c = P(x, y, z) - o * 24
        if k % 4 == 3:
            for h, r in ((0, 36), (1, 28), (2, 16)):
                w.part = "tree"
                hoop(w, c - o * (34 + 30 * h), -o, v, r, 8 - h, 32, 10, (C, C, W.BLUE), tilt=0.5, off=h % 2)
        else:
            hs(w, c, W.unit(-o + UP * 0.12), v, (W.BLUE, B)[k % 2], C, 1 + (k % 5 == 1), 0.95, A if k % 2 == 0 else C)
    for k in range(6):                                            # everybody is holding on
        q = 0.26 + 0.13 * k
        x, z, v, o = on(q)
        if o @ F > 0:
            o = -o
        w.part = "folk"
        person(w, P(x, 60 * (k - 2.5) + 30 * (-1) ** k, z) - o * 26, W.unit(-o + UP * 0.5), v, (C, B)[k % 2], (B, C)[k % 2], (2.9, 2.9), 0.72)
    for k in range(22):                                           # it is all roots
        q = 0.06 + 0.90 * ((k * 0.618) % 1)
        y = 320 * (2 * ((k * 0.382 + 0.13) % 1) - 1)
        x, z, v, o = on(q)
        if o @ F > 0:
            o = -o
        p = P(x, y, z) + o * 24
        g = o
        for m in range(4):
            g = W.unit(g - UP * 0.24 + S * 0.35 * math.sin(2 * m + k))
            w.part = "root"
            w.plate(p + g * 17, np.cross(g, S), g, (14 - 2.4 * m, 13 - 2.4 * m, 35), C if k % 3 else W.BLUE)
            p = p + g * 34
    for k, (q, y) in enumerate(((0.62, -150), (0.40, 170), (0.80, 60))):       # and moles
        x, z, v, o = on(q)
        if o @ F > 0:
            o = -o
        p = P(x, y, z) + o * 20
        orb(w, p + o * 34, o, v, 33, ((A,), (A, W.BLUE)), "mole", 5, 23)
        w.part = "mole"
        w.plate(p + o * 72, v, o, (13, 13, 20), C)
        for e in (-1, 1):
            w.plate(p + o * 52 + S * 34 * e, o, S, (20, 9, 22), C)
    x, z, v, o = on(0.24)                                         # and one old boot
    if o @ F > 0:
        o = -o
    p = P(x, -20, z) + o * 26
    for m in range(3):
        w.part = "boot"
        hoop(w, p + o * (20 + 27 * m), o, S, 24, 7, 26, 11, (C, C, W.BLUE), tilt=0, off=m % 2)
    for m in range(2):
        w.plate(p + o * 14 + S * (34 + 25 * m), o, S, (36 - 7 * m, 26, 27), C)
    for i in range(9):                                            # what is under that
        for j in range(5):
            cx, cy = 66 * (j - 1) + 10, 74 * (i - 4)
            d = W.unit(P(cx, cy, 0))
            for h in range(3):
                w.part = "spring"
                hoop(w, d * (R - 2 + 21 * h), d, F, 24 - 3 * (h == 1), 7, 9, 9, (W.BLUE, C) if h == 1 else (C,), tilt=0, off=h % 2)
    for e in (-1, 1):                                             # you take that end
        d = W.unit(P(-60, 446 * e, 0))
        w.part = "giant"
        person(w, d * (R + 18), d, turned(d, -S * e + F * 0.4), (C, B)[e > 0], (B, C)[e > 0], (1.9, 1.9), 2.7)

    def clear(d, x, z):
        return d @ UP > 0.50 and abs(d @ S) < 0.92 or d @ UP > 0.4

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 7 == 0:                                            # pillows, off the bed
            for i in range(3):
                for j in range(2):
                    w.part = "pillow"
                    w.plate(c + f * 43 * (j - 0.5) + s * 43 * (i - 1) + d * 27, W.unit(d + s * 0.35 * (i - 1) + f * 0.35 * (2 * j - 1)), f, (41, 30, 41), W.BLUE if (i + j) % 2 else B)
        elif k % 7 in (2, 5):
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 2, 0.95, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((C, C, W.BLUE), (A, A, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        bare = d @ UP > 0.74
        return ("land", ((B if (i // 2 + h) % 2 else W.BLUE) if bare else (C if (h // 3) % 2 else A if d @ UP > 0 else B) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if int((lat + 1.6) * 5) % 2 else C) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "bed", "fence", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="house")
    land.first(w, "mole", "boot", "folk", "root", "window", "door", "house", "roof", "tree", "giant", "turf", "under", "edge", "spring", "pillow", "land", "core", "core")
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
    "whole": look(P(760, -430, 380), P(0, 0, 230), 104, UP),
    "village": look(P(330, 160, 330), P(-60, -40, 250), 106, UP),
    "under": look(P(-470, -190, 230), P(-90, 40, 290), 106, UP),
    "roots": look(P(-260, 250, 80), P(-80, -100, 330), 110, UP),
    "end": look(P(260, 760, 250), P(-60, 330, 190), 104, UP),
    "bed": look(P(320, -210, 140), P(-60, 60, 130), 110, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tussock", "cytoplasm": ("Meadow", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Mass", 4), ("Greyhound", "Time", 4), ("Corgi", "Charge", 4), ("Tapirus", "Space", 2), ("Dryocopus", "Space", 4))]
HIVES = []
