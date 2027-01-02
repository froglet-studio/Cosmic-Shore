"""A mountain that has got a cold, and everybody in the valley is holding on.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountaincoldnose"
SEED = 4706
NAME = "It Has Got Its Mouth Open Again"
DESCRIPTION = "It has been going to since Tuesday. All the slates have been tied down. They have put a scarf round it, and it took nine villages' knitting. The snow has gone pink at the end. A man has been up with a hot lemon in a reservoir. The cable car has stopped half way, with people in it, looking right up. Down in the street they are all standing with one hand on their hat. There. No. It has gone again. Fly up over the scarf, in front of the nose, past the cable car, and down along the street where they are holding on."
ORIGIN = {
    "maker": "a draught, over the pass",
    "today": "a mountain, and a street right in front of it",
    "needs": "everybody to hold on to something",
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
    """the big one is all of this side"""
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 12 + 100 * (1 - smooth(0.35, 0.95, a)) + 7 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z))


FACE = UP * (R + 330)


def prof(la):
    """a long head, and it is a point at the top"""
    q = (la + 1.45) / 2.9
    return 208 * (1 - 0.86 * smooth(0.45, 1.0, q)) * (0.82 + 0.18 * smooth(0, 0.3, q)), -210 + 560 * q


def head(w):
    """it has got its mouth open again"""
    rows = 17
    for i in range(rows):
        la = -1.45 + 2.9 * i / (rows - 1)
        r, y = prof(la)
        n = max(6, round(math.tau * r / 44))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            b = math.remainder(a, math.tau)
            o = F * math.cos(a) + S * math.sin(a)
            if (b / 0.44) ** 2 + ((y + 78) / 66) ** 2 < 1:        # there
                continue
            if any(math.hypot((b - 0.5 * e) / 0.2, (y - 118) / 26) < 1 for e in (-1, 1)):
                continue
            q = r * (1 + 0.05 * math.sin(4 * a + i))
            snow = y > 232 + 26 * math.sin(3 * a)
            w.part = "snow" if snow else "rock"
            w.plate(FACE + UP * y + o * q, W.unit(o + UP * (0.42 if y > 40 else 0.05)), UP, (math.tau * r / n * 0.94, 15, 34), W.BLUE if snow or (i * 3 + j) % 7 == 0 else B)
    for e in (-1, 1):                                             # shut tight
        a = 0.5 * e
        o = F * math.cos(a) + S * math.sin(a)
        r = prof(0.24)[0] + 4
        t = W.unit(np.cross(UP, o))
        w.part = "eye"
        for i in range(5):
            w.plate(FACE + UP * (118 - 11 * abs(i - 2)) + o * r + t * 19 * (i - 2), o, W.unit(t - UP * 0.5 * (i - 2) / 2), (12, 13, 18), C)
        w.part = "brow"
        for i in range(3):
            w.plate(FACE + UP * (164 + 9 * (i - 1) * e) + o * (r - 12) + t * 25 * (i - 1), o, W.unit(t + UP * 0.35 * e), (17, 22, 23), W.BLUE)
    w.part = "nose"                                               # pink at the end
    c = FACE + UP * 26 + F * 208
    for la in (-0.9, -0.3, 0.3, 0.9):
        m = max(5, round(math.tau * 52 * math.cos(la) / 27))
        for j in range(m):
            a = math.tau * j / m
            v = (F * math.cos(a) + S * math.sin(a)) * math.cos(la) + UP * math.sin(la)
            if v @ F > -0.5:
                w.plate(c + v * 52, v, turned(v, UP), (math.tau * 52 * math.cos(la) / m * 0.92, 12, 29), C)
    w.part = "lip"
    n = 18
    for i in range(n):
        a = math.tau * i / n
        b, y = 0.5 * math.cos(a), -78 + 80 * math.sin(a)
        o = F * math.cos(b) + S * math.sin(b)
        w.plate(FACE + UP * y + o * 212, o, W.unit(-math.sin(a) * W.unit(np.cross(UP, o)) + UP * math.cos(a)), (15, 22, 29), C if i % 3 else W.BLUE)
    w.part = "drop"
    for i in range(3):
        w.plate(c + F * 20 - UP * (62 + 17 * i), F, UP, (17 - 4 * i, 15 - 4 * i, 15), A)


def scarf(w):
    """nine villages' knitting"""
    for h in range(5):
        r = 246 + 9 * math.sin(1.4 * h)
        n = 40
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "scarf"
            w.plate(UP * (R + 36 + 22 * h) + o * r, W.unit(o + UP * 0.2), W.unit(np.cross(UP, o)), (20, 19, math.tau * r / n * 0.93), (A, C, A, W.BLUE, A)[(i // 3 + h) % 5])
    for i in range(17):                                           # and one end has blown over the hill
        t = 0.62 + 0.056 * i
        for g in range(3):
            p, d, f, s = at_(t, 246 + 26 * (g - 1) + 14 * math.sin(0.8 * i), 0)
            w.part = "scarf"
            w.plate(d * (rise(d) + 34 + 11 * math.sin(0.9 * i)), W.unit(d + f * 0.3 * math.cos(0.9 * i)), f, (24, 9, 0.056 * R * 1.1), (A, C, A, W.BLUE)[(i // 2) % 4])


def car(w):
    """looking right up"""
    a, b = FACE + UP * 60 + S * 330 + F * 210, at_(1.5, 210, 190)[0]
    e = W.unit(a - b)
    L = float(np.linalg.norm(a - b))
    n = int(L / 42)
    top, d0 = a, W.unit(a)
    for i in range(n):
        w.part = "cable"
        c = b + e * L * (i + 0.5) / n
        w.plate(c, turned(e, UP), e, (6, 6, 38), W.BLUE)
    m = FACE - UP * 40 + F * 392 + S * 128
    u = UP
    w.part = "hanger"
    for i in range(3):
        w.plate(m + u * (62 + 24 * i), F, u, (8, 8, 23), C)
    w.part = "cabin"
    for g in (-1, 1):
        w.plate(m + S * 36 * g, S, u, (64, 8, 26), C)
        w.plate(m + S * 36 * g + u * 26, S, F, (22, 8, 66), C)
        w.plate(m + S * 36 * g - u * 26, S, F, (22, 8, 66), C)
        w.plate(m + F * 36 * g - u * 26, F, S, (22, 8, 60), C)
    w.plate(m + u * 43, u, F, (78, 9, 78), W.BLUE)
    w.plate(m - u * 41, u, F, (78, 9, 78), W.BLUE)
    c, d, f, s = at_(-0.72, 0, 0)                                 # a man has been up, with a hot lemon
    q = FACE + F * 246 - UP * 150 - S * 210
    w.part = "mug"
    for h in range(3):
        hoop(w, q + UP * 27 * h, UP, F, 58, 13, 26, 12, (A,) if h != 1 else (A, W.BLUE), tilt=0.06)
    for i in range(3):
        for j in range(3):
            w.plate(q + UP * 54 + F * 31 * (i - 1) + S * 31 * (j - 1), UP, F, (29, 9, 29), C)


def street(w):
    """standing with one hand on their hat"""
    n = 0
    for i in range(11):
        t = 1.02 + 0.128 * i
        for e in (-1, 1):
            n += 1
            p, d, f, s = at_(t, 118 * e, 0)
            c = d * rise(d)
            hs(w, c + d * 2, W.unit(d + f * 0.0), -s * e, (A, W.BLUE, B, A)[n % 4], (B, B, C)[n % 3], 1 + n % 2, 1.0)
            w.part = "rope"                                       # all the slates have been tied down
            for g in range(3):
                h = (84 if n % 2 == 0 else 128)
                w.plate(c + d * (h + 12) - s * e * (30 * (g - 1)), W.unit(d - s * e * 0.4 * (g - 1)), s, (6, 6, 28), C)
        for g in (-1, 1):
            if (i * 3 + g) % 4 == 0:
                continue
            p, d, f, s = at_(t + 0.04 * g, 38 * g + 8 * math.sin(3 * i), 0)
            w.part = "folk"
            v = W.unit(d + f * 0.24)                              # leaning
            person(w, d * (rise(d) + 1), v, turned(v, -f), (C, B, W.BLUE, C)[(i + g) % 4], (A, C, C, B)[(i + g) % 4], (2.9, 0.5), 1.0)


def rest(w):
    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return d @ UP > 0.56 or abs(z) < 190 and 0.8 < t < 2.5 or 180 < z < 330 and 0.5 < t < 1.65

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 0:
            hs(w, c + d * 3, d, f, (A, W.BLUE, B)[k // 4 % 3], (B, C, C)[k // 4 % 3], 1 + k % 3 // 2, 0.95)
        else:                                                     # they are all leaning already
            v = W.unit(d + f * 0.3)
            w.part = "tree"
            for h, r in ((0, 27), (1, 20), (2, 12)):
                hoop(w, c + v * (30 + 25 * h), v, W.unit(np.cross(np.cross(v, f), v)), r, 7, 27, 8, ((A, A, W.BLUE), (C, W.BLUE), (A,))[k % 3], tilt=0.62)
            w.plate(c + v * 9, f, d, (9, 9, 16), C)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 72 and 0.8 < t < 2.6:
            return ("road", W.BLUE, False, 0)
        if d @ UP > 0.6:
            return ("rock", B if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (A, C, W.BLUE, C)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.cos(3 * lat) * math.cos(2 * q) > 0.25 else (B if (q + lat) % 1 > 0.4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    car(w)
    head(w)
    scarf(w)
    street(w)
    rest(w)
    core(w)
    air.fill(w, "pillow", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "eye", "brow", "nose", "lip", "drop", "cabin", "hanger", "cable", "mug", "snow", "rock", "scarf", "rope", "folk", "window", "door", "house", "roof", "tree", "road", "land", "core", "core")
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
    "whole": look(F * 900 + UP * 820 + S * 420, UP * 560, 104, UP),
    "face": look(FACE + F * 620 - UP * 40 - S * 120, FACE + UP * 20, 106, UP),
    "in": look(FACE + F * 330 - UP * 82, FACE - UP * 60, 108, UP),
    "street": look(at_(2.3, 0, 100)[0], at_(1.2, 0, 230)[0], 106, at_(1.7)[1]),
    "car": look(FACE + F * 470 + S * 330 - UP * 90, FACE + F * 220 + S * 40, 106, UP),
    "scarf": look(at_(0.95, 330, 170)[0], at_(0.45, 120, 130)[0], 106, at_(0.6)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Withastraw", "cytoplasm": ("Pinewood", "streams"), "sky": "Hedoeswave"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "PowderPuff", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chameleon", "Charge", 2), ("Siskin", "Mass", 4), ("Megaloceros", "Time", 2), ("Elasmotherium", "Space", 2), ("Narwhal", "Charge", 2))]
HIVES = []
