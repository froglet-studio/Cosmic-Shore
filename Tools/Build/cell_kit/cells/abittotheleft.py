"""A mountain on two hundred wheels, being pushed across the plain because it was in the way of the view.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "abittotheleft"
SEED = 4591
NAME = "Bit More, Bit More, Whoa"
DESCRIPTION = "The lady at the hotel wrote four letters about it. It has still got its snow on, and the railway that goes up it, and some climbers who have not been told. There are nine elephants pulling at the front and everybody from the village is pushing at the back, and a man is walking in front of it with a red flag. There is a big hole where it used to be. Fly underneath, in between the axles, and out past the man with the flag."
ORIGIN = {
    "maker": "the lady at the hotel, who wrote four letters",
    "today": "one mountain, two hundred wheels",
    "needs": "somewhere else to put it",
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


def pit(d):
    """where it used to be"""
    t = math.atan2(d @ F, d @ UP) + 1.75
    return math.hypot(t * R, math.asin(max(-1.0, min(1.0, d @ S))) * R)


def rise(d):
    return table(d, 330, 0.55) + 46 * smooth(250, 200, pit(d)) * smooth(150, 200, pit(d)) + 5 * math.sin(7 * (d @ X)) * math.cos(6 * (d @ Z))


DECK = 104


def peak(x, z):
    r = math.hypot(x / 1.05, z / 0.92)
    q = math.atan2(z, x)
    g = max(0.0, 1 - r / 292)
    return 400 * g ** 1.25 * (1 + 0.16 * math.sin(3 * q + 0.6) * (1 - g)) + 70 * math.exp(-((x + 130) ** 2 + (z - 70) ** 2) / 3000) + 60 * math.exp(-((x - 120) ** 2 + (z + 85) ** 2) / 2600)


def mountain(w):
    for h in range(11):
        r0 = 286 * (1 - h / 11)
        r1 = 286 * (1 - (h + 1) / 11)
        rm = (r0 + r1) / 2
        m = max(6, int(math.tau * rm / 42))
        for j in range(m):
            q = math.tau * (j + 0.5 * (h % 2)) / m
            c, s = math.cos(q) * 1.05, math.sin(q) * 0.92
            y0, y1 = peak(r0 * c, r0 * s), peak(r1 * c, r1 * s)
            a, b = G(r0 * c, DECK + 14 + y0, r0 * s), G(r1 * c, DECK + 14 + y1, r1 * s)
            v = W.unit(b - a)
            t = W.unit(-F * math.sin(q) * 1.05 + S * math.cos(q) * 0.92)
            n = np.cross(t, v)
            n = n if n @ UP > 0 else -n
            y = (y0 + y1) / 2
            snow = y > 205 + 34 * math.sin(3.7 * q)
            w.part = "snow" if snow else "rock"
            w.plate((a + b) / 2, W.unit(n), v, (math.tau * rm / m * 0.96, 13, np.linalg.norm(b - a) * 0.96), (W.BLUE if (j + h) % 4 else A) if snow else (B if (2 * j + h) % 5 else W.BLUE) if y > 70 else (A if j % 3 else B))
    w.part = "climber"                                            # who have not been told
    for i in range(5):
        x, z = 118 - 20 * i, 66 - 11 * i
        p = G(x, DECK + 22 + peak(x, z), z)
        person(w, p, UP, W.unit(-F - S * 0.5), C, C if i % 2 else A, (2.7, 1.4), 0.4)
        if i:
            stick(w, p + UP * 24, last + UP * 24, 4, 4, A)
        last = p
    w.part = "railway"
    for i in range(34):                                           # it goes round, and round again
        q0, q1 = 0.36 * i, 0.36 * (i + 1)
        P = []
        for q, k in ((q0, i), (q1, i + 1)):
            r = 268 - 6.4 * k
            x, z = r * math.cos(q) * 1.05, r * math.sin(q) * 0.92
            P.append(G(x, DECK + 27 + peak(x, z), z))
        w.plate((P[0] + P[1]) / 2, UP, W.unit(P[1] - P[0]), (17, 6, np.linalg.norm(P[1] - P[0]) * 0.96), C if i % 2 else W.BLUE)
        if i in (12, 13, 14):
            w.part = "train"
            v = W.unit(P[1] - P[0])
            c = (P[0] + P[1]) / 2 + UP * 22
            w.plate(c, UP, v, (25, 29, 44), C)
            w.plate(c + UP * 19, UP, v, (32, 7, 51), A)
            w.part = "railway"


def cart(w):
    w.part = "deck"
    for i in range(12):
        for j in range(11):
            x, z = -308 + 56 * i, -270 + 54 * j
            if (x / 335) ** 2 + (z / 300) ** 2 > 1.15:
                continue
            w.plate(G(x, DECK, z), UP, F, (51, 14, 53), C if (i + j) % 2 else W.BLUE)
    w.part = "axle"
    for i in range(11):
        x = -270 + 54 * i
        half = 268 * math.sqrt(max(0.05, 1 - (x / 345) ** 2))
        for e in (-1, 1):
            for k in range(3):
                w.plate(G(x, 47, e * half * (k + 0.5) / 3), UP, S, (13, 13, half / 3 * 0.95), B)
        w.part = "wheel"
        for z in [half * g for g in (-1, -0.62, -0.24, 0.24, 0.62, 1)]:
            hoop(w, G(x, 48, z), S, UP, 24, 8, 17, 9, (C, C, W.BLUE), off=0.1 * i)
        w.part = "axle"


def pullers(w):
    """nine elephants"""
    n = 0
    for row in range(3):
        for col in (-1, 0, 1):
            t = 0.93 + 0.27 * row + 0.05 * abs(col)
            p, d, f, s = at_(t, 132 * col, 0)
            c = d * rise(d)
            n += 1
            lean = W.unit(f + d * -0.08)
            w.part = "elephant"
            for h in range(5):
                r = (31, 40, 43, 40, 29)[h]
                hoop(w, c + d * 84 + f * (-50 + 25 * h), f, d, r, 9, 25, 9, (B, B, W.BLUE) if h != 2 else (C,), off=0.5 * (h % 2))
            for x in (-36, 34):
                for e in (-1, 1):
                    w.plate(c + f * (x + 7 * e * (1 if x > 0 else -1)) + s * 22 * e + d * 22, f, W.unit(d + f * 0.14 * e), (21, 21, 42), B)
            for h in range(2):
                hoop(w, c + d * 104 + f * (74 + 19 * h), f, d, 26 - 6 * h, 8, 19, 9, (B, W.BLUE), tilt=0.1 + 0.4 * h)
            for e in (-1, 1):
                w.plate(c + d * 104 + f * 68 + s * 46 * e, W.unit(f - s * 0.45 * e), d, (43, 6, 54), A)
                w.plate(c + d * 76 + f * 106 + s * 13 * e, d, W.unit(f - d * 0.1), (6, 6, 34), W.BLUE)
            for h in range(4):
                w.plate(c + d * (84 - 19 * h) + f * (108 + 5 * h * (1 if h < 2 else -0.4)), f, d, (13 - 2 * h, 13 - 2 * h, 20), B)
            person(w, c + d * 128 + f * 46, d, f, C if n % 2 else A, C, (1.2, 1.2), 0.42)
            w.part = "rope"
            a = c + d * 82 - f * 62
            b = G(316, 86, 74 * col) if row == 0 else None
            if b is not None:
                for i in range(5):
                    stick(w, a + (b - a) * i / 5, a + (b - a) * (i + 1) / 5, 8, 8, C)
            else:
                q, dd, ff, ss = at_(t - 0.27, 132 * col, 0)
                e = dd * rise(dd) + dd * 132 + ff * 20
                for i in range(3):
                    stick(w, a + (e - a) * i / 3, a + (e - a) * (i + 1) / 3, 8, 8, C)
    w.part = "flagman"
    p, d, f, s = at_(1.92, 0, 0)
    c = d * rise(d)
    person(w, c, d, f, W.BLUE, B, (0.2, 2.4), 1.25)
    w.plate(c + d * 158 + s * 42 + f * 6, f, d, (8, 8, 74), W.BLUE)
    for i in range(3):
        for j in range(2):
            w.plate(c + d * (168 + 25 * j) + s * (62 + 26 * i) + f * (6 + 6 * math.sin(1.7 * i)), W.unit(f + s * 0.3 * math.cos(1.7 * i)), d, (24, 6, 24), C)


def pushers(w):
    w.part = "pusher"
    n = 0
    for row in range(3):
        for j in range(9 - row):
            z = -220 + 55 * j + 27 * row
            x = -352 * math.sqrt(max(0.3, 1 - (z / 420) ** 2)) - 44 * row
            d = W.unit(G(x, 0, z))
            n += 1
            person(w, d * rise(d), W.unit(UP * 0.92 + F * 0.4), F, (C, A, B)[n % 3], (A, C, C)[n % 3], (1.6, 1.6), 0.9)


def country(w):
    w.part = "hotel"                                              # she can see the sea now
    p, d, f, s = at_(-2.75, 0, 0)
    c = d * rise(d)
    f = -f
    for h in range(4):
        for j in range(5):
            w.part = "window"
            w.plate(c + s * (j - 2) * 44 * 1 + f * 43 + d * (30 + 46 * h), f, d, (20, 5, 26), C if (j + h) % 3 else A)
            w.part = "hotel"
            w.plate(c + s * (j - 2) * 44 + f * 34 + d * (30 + 46 * h), f, d, (42, 10, 44), W.BLUE if h % 2 else B)
            w.plate(c + s * (j - 2) * 44 - f * 34 + d * (30 + 46 * h), f, d, (42, 10, 44), W.BLUE)
    for e in (-1, 1):
        w.plate(c + f * e * 27 + d * 212, W.unit(d + f * e * 0.8), s, (66, 10, 232), C)
    w.part = "lady"
    person(w, c + f * 96, d, f, A, C, (0.3, 2.7), 1.1)
    w.part = "rut"                                                # and it has left two hundred marks
    for k in range(9):
        t = -0.98 - 0.052 * k
        for z in (-200, -125, -50, 50, 125, 200):
            p, d, f, s = at_(t, z, 0)
            w.plate(d * (rise(d) + 5), d, f, (15, 6, 23), W.BLUE)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return (abs(z) < 285 and -1.25 < t < 2.15) or d @ UP > 0.7 or pit(d) < 275 or (abs(z) < 170 and (t < -2.35 or t > 2.9))

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 3 == 0:
            home(w, d, f, (B, C, W.BLUE)[k % 9 // 3], (C, A, C)[k % 9 // 3], 1.05, 1 + k % 2)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h in range(3):
            hoop(w, c + d * (36 + 23 * h), d, f, (25, 17, 8)[h], (7, 6, 4)[h], 25, 7, (A, A, W.BLUE), tilt=0.75)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        g = pit(d)
        if g < 165:
            return ("hole", C if g > 95 else (B if (i + h) % 2 else W.BLUE), False, 0)
        return ("land", (B, W.BLUE, A, B, C, C)[(i // 2 + h) % 6], (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat - 0.35 * math.sin(2 * q)) < 0.12 else (B if int(q * 3) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mountain(w)
    cart(w)
    pullers(w)
    pushers(w)
    country(w)
    core(w)
    air.fill(w, "chair", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "climber", "train", "railway", "flagman", "rope", "wheel", "axle", "elephant", "pusher", "lady", "window", "snow", "rock", "deck", "hotel", "rut", "house", "roof", "tree", "hole", "land", "core", "core")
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
    "whole": look(F * 760 - S * 720 + UP * 900, UP * 660 + F * 90, 104, UP),
    "front": look(at_(1.72, 210, 190)[0], G(60, 200, 0), 104, at_(1.1)[1]),
    "under": look(G(-217, 75, -90), G(200, 80, -90), 108, UP),
    "up": look(G(300, DECK + 90, 190), G(0, DECK + 300, 0), 106, UP),
    "behind": look(at_(-1.64, 275, 220)[0], G(-120, 180, 0), 104, at_(-0.8)[1]),
    "far": look(-F * 860 + S * 520 + UP * 820, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Hydrodam", "cytoplasm": ("Meadow", "even"), "sky": "Onlybit"}
FLORA = [
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Space", 2), ("Ankylosaur", "Mass", 2), ("Pachycephalosaurus", "Charge", 2), ("MuskOx", "Time", 2), ("Kentrosaurus", "Time", 2))]
HIVES = []
