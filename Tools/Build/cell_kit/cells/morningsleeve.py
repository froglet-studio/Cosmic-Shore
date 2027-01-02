"""the morning is late because it has got its sleeve inside out
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "morningsleeve"
SEED = 4767
NAME = "It Has Got One Arm In"
DESCRIPTION = "The morning is late. It is standing at the top of the hill with one arm in and one arm out, going round and round after the other sleeve. All the birds have breathed in. The milkman is holding its hat. A bit of it has got out at the bottom and is all over the pond."
ORIGIN = {
    "maker": "the morning, which could not find its other arm",
    "today": "a coat, with the sleeve inside out",
    "needs": "the birds to hold on a minute",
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
    q = math.acos(max(-1.0, min(1.0, float(d @ UP))))
    return R + 12 + 74 * smooth(0.62, 0.12, q)


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)


TOP = R + 86


def P(x, y, z):
    return UP * (TOP + z) + F * x + S * y


def tube(w, pts, r0, r1, hues, part, tile=38):
    n = len(pts) - 1
    for i in range(n):
        v = pts[i + 1] - pts[i]
        L = float(np.linalg.norm(v))
        v = W.unit(v)
        r = r0 + (r1 - r0) * i / max(1, n - 1)
        w.part = part
        hoop(w, (pts[i] + pts[i + 1]) / 2, v, UP if abs(v @ UP) < 0.8 else F, r, max(6, round(math.tau * r / tile)), L * 0.95, 13, hues[i % len(hues)], tilt=0)


def morning(w):
    for e in (-1, 1):                                             # going round and round
        tube(w, [P(14 * e, 44 * e, 34 * h) + F * 34 * e * (1 - h / 4) for h in range(4)], 25, 29, ((A,), (A, W.BLUE)), "leg", 30)
        w.part = "shoe"
        w.plate(P(52 * e + 14, 44 * e, 10), UP, W.unit(F + S * 0.4 * e), (42, 24, 72), A)
    for h in range(7):                                            # a coat as big as a hill
        r = 142 - 11 * h
        w.part = "coat"
        hoop(w, P(0, 0, 118 + 38 * h), UP, F, r, max(8, round(math.tau * r / 46)), 38, 16, ((C, C, C, W.BLUE), (C,))[h % 2], tilt=0.27)
    for h in range(4):
        w.part = "button"
        w.plate(P(146 - 11 * (h + 1) + 9, 0, 150 + 44 * h), W.unit(F + UP * 0.2), UP, (22, 12, 22), B)
    c = P(10, -8, 452)
    g = W.unit(F * 0.5 - S * 0.86)
    orb(w, c, UP, g, 72, ((C,), (C, W.BLUE)), "head", 7, 38)
    x = np.cross(UP, g)
    for k in range(15):                                           # it had only brushed the front
        a = -0.4 + 3.94 * k / 14
        o = x * math.cos(a) + UP * math.sin(a)
        w.part = "ray"
        w.plate(c + o * 104, g, o, (19, 12, 40 if k % 2 else 58), C if k % 2 else W.BLUE)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + g * 78 + x * 25 * e + UP * 12, g, UP, (24, 12, 28), W.BLUE)
        w.plate(c + g * 87 + x * (25 * e + 6) + UP * 7, g, UP, (10, 9, 12), B)
        w.plate(c + g * 76 + x * 27 * e + UP * 38, g, W.unit(x * e - UP * 0.5), (9, 13, 30), B)
    hoop(w, c + g * 76 - UP * 27, g, UP, 11, 6, 10, 9, (B,), tilt=0)
    # one arm in
    tube(w, [P(0, 78, 350) + S * 40 * k + UP * (12 * k - 7 * k * k) + F * 9 * k for k in range(5)], 36, 29, ((C,), (C, W.BLUE)), "sleeve")
    p = P(0, 78, 350) + S * 160 + UP * (48 - 112) + F * 36
    w.part = "hand"
    for k in range(4):
        w.plate(p + S * 26 + F * 13 * (k - 1.5), UP, W.unit(S - UP * 0.4 + F * 0.2 * (k - 1.5)), (11, 13, 36), A)
    # and one arm out, and reaching
    tube(w, [P(-30, -78, 340), P(-70, -118, 352), P(-112, -136, 330), P(-142, -124, 296), P(-162, -92, 268)], 26, 20, ((A,), (A, W.BLUE)), "arm", 32)
    w.part = "hand"
    for k in range(4):
        w.plate(P(-172, -72, 258) + UP * 12 * (k - 1.5), F, W.unit(S * 0.9 - F * 0.4 + UP * 0.2 * (k - 1.5)), (11, 13, 38), A)
    pts = []                                                      # after this
    for i in range(26):
        q = i / 25
        a = 3.5 - 4.9 * q
        r = 128 + 190 * smooth(0, 0.45, q)
        pts.append(P(r * math.cos(a), r * math.sin(a), 322 - 96 * smooth(0.1, 0.9, q) + 26 * math.sin(7 * q)))
    tube(w, pts, 38, 62, ((C,), (C, C, W.BLUE), (B,)), "sleeve", 42)
    w.part = "lining"
    v = W.unit(pts[-1] - pts[-2])
    hoop(w, pts[-1] + v * 12, v, UP, 74, 13, 26, 14, (B, W.BLUE), tilt=0.4)


def town(w):
    """waiting to be got up"""
    c, d, f, s = at_(0.74, 40, 0)                                 # the milkman is holding its hat
    c = d * rise(d)
    w.part = "folk"
    person(w, c, d, W.unit(-f), W.BLUE, B, (2.5, 2.5), 1.5)
    for i, (r, y) in enumerate(((76, 176), (50, 190), (47, 214), (42, 238))):
        w.part = "hat"
        hoop(w, c + d * y, d, f, r, max(8, 14 - 2 * i), 11 if not i else 24, 30 if not i else 13, (B, B, W.BLUE) if i != 2 else (A,), tilt=0)
    w.plate(c + d * 252, d, f, (62, 12, 62), B)
    for k in range(3):
        w.part = "milk"
        hoop(w, c + s * (70 + 24 * k) + d * 16, d, f, 10, 5, 30, 7, (W.BLUE,), tilt=0)
    for k in range(27):                                           # a bit of it has got out
        r = 13 * math.sqrt(k) * 2.1
        a = 2.4 * k
        c, d, f, s = at_(-0.86 + r * math.cos(a) / R, r * math.sin(a), 9)
        w.part = "pond"
        w.plate(c, d, W.unit(f * math.cos(a) + s * math.sin(a)), (23, 9, 23), C if k % 4 else W.BLUE)
    for k in range(18):
        c, d, f, s = at_(-0.86 + 176 * math.cos(math.tau * k / 18) / R, 176 * math.sin(math.tau * k / 18), 2)
        w.part = "reed"
        for i in (-1, 1):
            w.plate(c + f * 8 * i + d * (26 + 6 * i), f, W.unit(d + s * 0.16 * i), (7, 7, 52), A)
    for k in range(24):                                           # all the birds have breathed in
        a = math.tau * k / 24
        t = 1.02 + 0.1 * math.sin(3 * a)
        d = W.unit(UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t))
        f = W.unit(turned(d, UP))
        s = np.cross(d, f)
        c = d * (rise(d) + 104)
        w.part = "post"
        w.plate(d * (rise(d) + 40), f, d, (9, 9, 78), W.BLUE)
        w.part = "bird"
        hoop(w, c, W.unit(f + d * 0.6), d, 17, 7, 30, 10, ((A, B, C)[k % 3], (A, B, C)[k % 3], W.BLUE), tilt=0)
        w.plate(c + f * 24 + d * 24, d, f, (16, 16, 18), (A, B, C)[k % 3])
        w.plate(c + f * 38 + d * 26, d, f, (6, 6, 12), C if k % 3 != 2 else B)
        w.plate(c - f * 27 - d * 8, W.unit(d + f * 0.5), f, (15, 6, 24), (A, B, C)[k % 3])


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        a = math.acos(max(-1.0, min(1.0, float(d @ UP))))
        return a < 0.80 or abs(a - 1.02) < 0.15 or math.hypot((t + 0.86) * R, y) < 235

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 2:
            hs(w, c + d * 3, d, f, (B, W.BLUE, A)[k // 2 % 3], (A, B, B)[k // 2 % 3], 1 + k % 3, 0.95, W.BLUE)
        else:
            for h, r in ((0, 28), (1, 21), (2, 13)):
                w.part = "tree"
                hoop(w, c + d * (34 + 26 * h), d, f, r, 7 - h, 28, 9, (B, B, W.BLUE), tilt=0.5)
            w.plate(c + d * 13, f, d, (10, 10, 24), A)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if math.hypot((t + 0.86) * R, y) < 160:
            return ("water", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("land", ((A if d @ UP > 0.55 else C if d @ UP > -0.45 else B) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if lat > 0.5 - 0.3 * math.cos(2 * q) else ((B if lat > -0.5 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    morning(w)
    town(w)
    rest(w)
    core(w)
    air.fill(w, "sock", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "eye", "button", "milk", "hand", "reed", "pond", "bird", "post", "ray", "shoe", "folk", "hat", "lining", "leg", "arm", "head", "sleeve", "coat", "window", "door", "house", "roof", "tree", "water", "land", "core", "core")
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
    "whole": look(F * 880 + UP * 900 - S * 380, UP * 640, 106, UP),
    "coat": look(P(470, -260, 330), P(0, 0, 290), 104, UP),
    "sleeve": look(P(330, 420, 330), P(120, 60, 260), 106, UP),
    "milkman": look(at_(1.18, -90, 240)[0], at_(0.70, 30, 200)[0], 106, at_(1.0)[1]),
    "pond": look(at_(-1.42, 60, 230)[0], at_(-0.74, 0, 60)[0], 106, at_(-1.1)[1]),
    "birds": look(W.unit(UP * 0.42 + S * 0.9) * (R + 220), P(0, 0, 230), 108, W.unit(UP * 0.6 + S * 0.7)),
}
PARTS = {"nucleus": "Peel", "membrane": "Firstclasspost", "cytoplasm": ("Birdsong", "layers"), "sky": "River"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "NestFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Time", 4), ("Ailurus", "Mass", 4), ("Lepas", "Space", 4), ("Apteryx", "Charge", 4), ("Phyllosoma", "Time", 4))]
HIVES = []
