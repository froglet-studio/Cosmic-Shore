"""A treasure ship going down so slowly that they are still handing out the plates.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlythegoldplates"
SEED = 4409
NAME = "Women, Children, and the Dinner Service"
DESCRIPTION = "It is going down, but not in any hurry, and there are nine hundred gold plates on board. They are passing them along the deck from hand to hand and into the boats. The boats are now lower in the water than the ship is. On the bottom there are already forty plates, laid out quite neatly, and an octopus sitting at the end."
ORIGIN = {
    "maker": "a captain who had signed for all of it",
    "today": "one ship, nine hundred plates and a small hole",
    "needs": "a rock that was not on the map",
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


TOPW = 262.0
AIM = W.unit(F - UP * 0.30)                                        # she is going down by the front
ACR = W.unit(UP - AIM * (UP @ AIM))
MID = G(-20, 268, 0)
HALF = 232.0


def rise(d):
    x, z = flat(d)
    if d @ UP < 0.25:
        return table(d, 400, 1.0)
    return table(d, 400, 1.0) + 7 * math.sin(x / 41) * math.sin(z / 37)


def shape(a, t):
    """the side of a ship at a (-1 the back, 1 the front) and t (0 the keel, 1 the rail): out and up"""
    wide = 82 * (max(0.0, 1 - abs(a) ** 3.2 * (1.0 if a > 0 else 0.45))) ** 0.6
    top = 32 + (66 * a * a if a < 0 else 34 * a * a)
    y = -84 + 22 * max(0, a) ** 3 + (84 + top - 22 * max(0, a) ** 3) * t
    return wide * math.sin(0.5 * math.pi * min(1.0, 0.16 + 1.25 * t)) ** 0.9 * (1 - 0.14 * max(0, t - 0.7) / 0.3), y


def P(a, y, z=0.0):
    return MID + AIM * a + ACR * y + S * z


def plate_(w, c, n, r, hue=C):
    """a gold plate"""
    f = W.unit(np.cross(n, F * 0.31 + S * 0.72 + UP * 0.2))
    w.plate(c, n, f, (r * 1.25, 3, r * 1.25), hue)
    hoop(w, c + n * 2, n, f, r, 7, r * 0.42, 3, (hue,), tilt=-1.2)


def ship(w):
    n, m = 18, 7
    w.part = "hull"
    for i in range(n):
        a0, a1 = 2 * i / n - 1, 2 * (i + 1) / n - 1
        a = (a0 + a1) / 2
        for j in range(m):
            t = (j + 0.5) / m
            z, y = shape(a, t)
            z0, y0 = shape(a, t - 0.5 / m)
            z1, y1 = shape(a, t + 0.5 / m)
            za, _ = shape(max(-1, a - 0.05), t)
            zb, _ = shape(min(1, a + 0.05), t)
            tall = math.hypot(z1 - z0, y1 - y0)
            slope = (zb - za) / (0.1 * HALF)
            for g in (-1, 1):
                if g > 0 and i == 12 and j in (2, 3):             # and that is the hole
                    continue
                up = W.unit(ACR * (y1 - y0) + S * g * (z1 - z0))
                along = W.unit(AIM + S * g * max(-1.4, min(1.4, slope)))
                w.plate(P(a * HALF, y, g * z), W.unit(np.cross(along, up)) * g, along, (tall * 0.96, 8, 2 * HALF / n * 0.96 * math.hypot(1, max(-1.4, min(1.4, slope)))), W.BLUE if j == 5 else B)
    w.part = "stern"
    for h in range(4):
        z, y = shape(-0.97, 0.38 + 0.18 * h)
        for g in (-1, 1):
            w.plate(P(-HALF - 5, y, g * z * 0.5), -AIM, S, (27, 7, z * 0.92), W.BLUE if h % 2 else B)
        if h > 1:
            for k in range(3):
                w.plate(P(-HALF - 12, y, 19 * (k - 1)), -AIM, ACR, (12, 5, 17), C)
    w.part = "lantern"
    hoop(w, P(-HALF - 4, 128), ACR, AIM, 12, 7, 21, 5, (C, W.BLUE))
    w.part = "deck"
    for i in range(13):
        a = -0.86 + 1.62 * i / 12
        z, y = shape(a, 0.86)
        for k in range(3):
            w.plate(P(a * HALF, y - 9, z * 0.62 * (k - 1)), ACR, AIM, (z * 0.58, 6, 28), W.BLUE if (i + k) % 3 else A)
    w.part = "mast"
    for a, tall in ((-128, 196), (-8, 262), (112, 214)):
        for h in range(4):
            stick(w, P(a, 24 + (tall - 24) * h / 4), P(a, 24 + (tall - 24) * (h + 0.95) / 4), 13 - 2 * h, 13 - 2 * h, B)
        for h, (y, half) in enumerate(((tall * 0.52, 88), (tall * 0.86, 62))):
            stick(w, P(a + 9, y, -half), P(a + 9, y, half), 8, 8, B)
            w.part = "sail"
            for k in range(6):
                z = half * (2 * (k + 0.5) / 6 - 1)
                if a == -8 and h == 0:                            # nobody has had time to take this one in
                    for q in range(3):
                        w.plate(P(a + 15 + 11 * math.sin(math.pi * (q + 0.5) / 3), y - 17 - 27 * q, z), W.unit(AIM + ACR * 0.4 * (q - 1)), ACR, (half / 3 * 0.95, 4, 25), A if (k + q) % 4 else W.BLUE)
                else:
                    w.plate(P(a + 11, y - 9 - 3 * (k % 2), z), AIM, S, (15, 14, half / 3 * 0.9), A)
            w.part = "mast"
    stick(w, P(212, 60), P(318, 104), 10, 10, B)
    w.part = "flag"
    for k in range(4):
        w.plate(P(-8 - 17 * k - 9, 270 - 3 * k, 4 * math.sin(1.7 * k)), W.unit(S + AIM * 0.3 * math.cos(1.7 * k)), AIM, (22 - 3 * k, 4, 15), C)


def hands(w):
    for k in range(9):                                            # hand to hand
        a = -190 + 42 * k
        z, y = shape(a / HALF, 0.86)
        c = P(a, y - 5, 0.52 * z)
        person(w, c, ACR, -S, (A, C, B)[k % 3], W.BLUE, (1.5, 1.5), 0.68)
        w.part = "plate"
        plate_(w, c + ACR * 50 + AIM * 21, W.unit(S + ACR * 0.3), 11)
    w.part = "stack"
    for k in range(4):
        z, y = shape(-0.55 + 0.17 * k, 0.86)
        for h in range(5 + k % 2 * 3):
            w.plate(P((-0.55 + 0.17 * k) * HALF, y - 2 + 6 * h, -0.44 * z), ACR, W.unit(AIM + S * math.sin(h)), (24, 4, 24), C)
    c = P(-212, 88, 0)                                            # he is counting them
    person(w, c, ACR, AIM, B, C, (1.4, 2.7), 0.92)


def boats(w):
    for k, (x, z, f) in enumerate(((-104, 158, F), (56, 172, F + S * 0.3), (-60, -166, F), (128, -158, F - S * 0.4), (290, 60, S))):
        f = W.unit(f)
        s = np.cross(UP, f)
        c = G(x, TOPW - 6, z)                                     # they are lower than the ship is
        w.part = "boat"
        for i in range(7):
            a = 20 * (i - 3)
            t = 24 - 2.1 * (i - 3) ** 2
            for g in (-1, 1):
                w.plate(c + f * a + s * g * t + UP * 11, W.unit(s * g - UP * 0.35 + f * 0.17 * (i - 3)), f, (25, 5, 19), B if i % 2 else W.BLUE)
            w.plate(c + f * a - UP * 1, UP, f, (2 * t, 5, 19), W.BLUE)
        w.part = "stack"
        for m in range(3):
            for h in range(4 + (m + k) % 4):
                w.plate(c + f * 26 * (m - 1) + UP * (6 + 6 * h), UP, W.unit(f + s * math.sin(2 * h + m)), (22, 4, 22), C)
        person(w, c + f * 48 + UP * 5, UP, -f, (A, B)[k % 2], W.BLUE, (1.6, 1.6), 0.56)
        person(w, c - f * 48 + UP * 5, UP, f, (B, A)[k % 2], W.BLUE, (2.7, 2.7), 0.56)


def going(w):
    w.part = "plate"
    for k in range(13):                                           # some of them have missed
        t = k / 12
        c = G(122 + 128 * t + 17 * math.sin(2.1 * k), 226 - 196 * t, 98 + 40 * t + 15 * math.cos(1.7 * k))
        plate_(w, c, W.unit(UP + F * math.sin(1.9 * k) + S * math.cos(2.3 * k)), 15)
    w.part = "bubble"
    for k in range(30):
        q = 2.4 * k
        w.plate(P(116 + 9 * math.sin(q), -30 + 3 * k, 92 + 9 * math.cos(q) + k) + UP * 2 * k, UP, F, (5 + k % 4, 5, 5 + k % 4), W.BLUE)
    w.part = "place"                                              # it is laid for forty
    for i in range(10):
        for g in (-1, 1):
            for j in range(2):
                c = G(-190 + 46 * i, 12, (31 + 0 * j) * g) if j == 0 else G(-190 + 46 * i, 12, 78 * g)
                plate_(w, c, UP, 15)
                w.plate(c + F * 21, UP, S, (4, 3, 21), W.BLUE)
    c = G(-272, 6, 0)
    w.part = "octopus"
    for h in range(4):
        hoop(w, c + UP * (54 + 24 * h) - F * 9 * h, W.unit(UP - F * 0.36), F, (27, 38, 41, 29)[h], 10, 24, 8, (B,), off=0.5 * (h % 2), tilt=(-0.4, -0.2, 0.2, 0.8)[h])
    w.part = "eye"
    for g in (-1, 1):
        w.plate(c + UP * 66 + F * 37 + S * 17 * g, W.unit(F + S * g * 0.5), UP, (15, 7, 17), C)
        w.plate(c + UP * 66 + F * 42 + S * 19 * g, W.unit(F + S * g * 0.5), UP, (12, 5, 5), W.BLUE)
    w.part = "arm_"
    for k in range(8):
        q = math.tau * (k + 0.5) / 8
        v = F * math.cos(q) + S * math.sin(q)
        t = np.cross(UP, v)
        p = c + UP * 34 + v * 24
        for h in range(6):
            r = 24 + 25 * (h + 1)
            y = 32 * math.exp(-0.9 * h) + 9 + (34 * max(0, h - 3) if k in (0, 7) else 0)
            o = c + v * r + t * 13 * math.sin(1.3 * h + k) + UP * y
            stick(w, p, o, 17 - 2.2 * h, 15 - 2 * h, B if h % 2 else W.BLUE)
            p = o
        if k in (0, 7):
            w.part = "plate"
            plate_(w, p + UP * 16, W.unit(UP + v * 0.5), 13)
            w.part = "arm_"


def sea(w):
    w.part = "water"
    for i in range(22):
        x = -388 + 37 * i
        for j in range(17):
            z = 37 * (j - 8)
            if math.hypot(x, z) > 396 or (i + 2 * j) % 5 in (1, 3) or abs(z) < 104 and -270 < x < 250:
                continue
            m = math.sin(x / 44 + z / 80)
            if any(abs(x - a) < 78 and abs(z - b) < 40 for a, b in ((-104, 158), (56, 172), (-60, -166), (128, -158), (290, 60))):
                continue
            w.plate(G(x, TOPW + 7 * m, z), W.unit(UP - F * 0.3 * math.cos(x / 44 + z / 80)), S, (31, 5, 35), W.BLUE if m > 0.8 else A)
    w.part = "weed"
    for k in range(38):
        q = 2.4 * k
        r = 210 + 4.6 * k
        c = G(r * math.cos(q), 2, r * math.sin(q))
        for h in range(3 + k % 3):
            stick(w, c + UP * 30 * h + F * 7 * math.sin(h + k), c + UP * (30 * h + 28) + F * 7 * math.sin(h + 1 + k), 11 - h, 5, B if k % 3 else C)

    def clear(d, x, z):
        return d @ UP > 0.40

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        w.part = "coral"
        hue = (C, B, A)[k % 3] if d @ F < 0 else (A, B)[k % 2]
        for m in range(6):
            q = math.tau * m / 6
            v = W.unit(d + (f * math.cos(q) + np.cross(d, f) * math.sin(q)) * (0.35 + 0.2 * (m % 2)))
            stick(w, c + v * 6, c + v * (44 + 11 * (k % 3)), 12, 12, hue)
            if m % 2:
                stick(w, c + v * 58, c + v * 58 + W.unit(v + f * 0.8) * 26, 8, 8, hue)
    spread(w, 150, clear, put)


def bed(w):
    def paint(d, i, h):
        if d @ UP > 0.40:
            return ("land", A if (i + h) % 4 else W.BLUE, False, 0)
        if d @ F > 0:
            return ("land", C, (i + h) % 2 == 0, 0)
        return ("land", B, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    hands(w)
    boats(w)
    going(w)
    ship(w)
    sea(w)
    bed(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hands(w)
    boats(w)
    going(w)
    ship(w)
    sea(w)
    bed(w)
    core(w)
    air.fill(w, "crown", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="anchor")
    land.first(w, "plate", "hat", "arm", "man", "eye", "stack", "place", "octopus", "arm_", "lantern", "flag", "bubble", "mast", "sail", "boat", "deck", "stern", "hull", "weed", "coral", "water", "land", "core", "core")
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
    "whole": look(F * 660 + S * 780 + UP * 1050, UP * 680, 104, UP),
    "side": look(G(90, 440, 380), G(-20, 300, 0), 104, UP),
    "under": look(G(300, 120, 230), G(-40, 170, 0), 104, UP),
    "table": look(G(250, 74, 12), G(-272, 50, 0), 104, UP),
    "deck": look(P(-216, 210, 14), P(60, 30, 0), 104, UP),
    "far": look(-F * 860 - S * 700 + UP * 860, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Hewashesyoudry", "cytoplasm": ("Minnow", "streams"), "sky": "Notseenyou"}
FLORA = [
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Grapevine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hymenocera", "Mass", 4), ("AngelShark", "Charge", 4), ("Octopus", "Time", 4), ("SpiderCrab", "Space", 4), ("Flounder", "Time", 4))]
HIVES = []
