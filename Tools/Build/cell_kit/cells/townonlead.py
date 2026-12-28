"""A town being taken for a walk by its park.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "townonlead"
SEED = 4840
NAME = "It Wants to Go Round Again"
DESCRIPTION = "The town has to go out twice a day or it chews the station. It is on a lead. It has stopped at every lamp post, and it has got its own lamp posts, so it takes ages. It wants to go round again."
ORIGIN = {
    "maker": "a park, twice a day",
    "today": "one town, and a lead",
    "needs": "it to do its business",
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



def way(t):
    return 84 * math.sin(2 * t)


def rise(d):
    t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
    return R + 16 + 16 * smooth(110, 200, abs(y - way(t)))


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def tube(w, pts, r, hue, part, tile=40):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(7, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def lamp(w, c, u, f, k=1.0, hue=C):
    for h in range(4):
        w.part = "post"
        w.plate(c + u * (20 + 39 * h) * k, f, u, (12 * k, 12 * k, 38 * k), W.BLUE if h % 2 else B)
    w.part = "bulb"
    hoop(w, c + u * 180 * k, u, f, 18 * k, 6, 30 * k, 9, (hue,), tilt=-0.25)
    w.part = "post"
    w.plate(c + u * 206 * k, u, f, (38 * k, 9, 38 * k), B)


DECK = 176


def dog(w):
    for i in range(12):                                           # its middle
        x = -262 + 43 * i
        r = 86 + 9 * math.sin(math.pi * i / 11)
        w.part = "dog"
        for j in range(9):
            a = -0.55 + (math.pi + 1.10) * j / 8 + math.pi
            o = S * math.cos(a) + UP * math.sin(a)
            w.plate(P(x, 0, DECK) + o * r, o, F, (45, 14, 41), A if (i + j) % 5 else W.BLUE)
        for j in range(5):                                        # it is flat on top, for the high street
            w.part = "street"
            w.plate(P(x, 40 * (j - 2), DECK + 44), UP, F, (38, 13, 41), (B if j == 2 else A) if (i + j) % 6 else W.BLUE)
    for x, lift, fw in ((-212, 0, 0), (150, 0, 0.3), (-172, 0, 0), (178, 1, 0.5)):
        e = -1 if x in (-212, 150) else 1
        if x == -172:                                             # it has stopped at another one
            tube(w, [P(x, 62, 138), P(x - 20, 172, 122), P(x - 52, 236, 78)], 28, (A, W.BLUE), "dog", 32)
            continue
        foot = P(x + 46 * fw, 58 * e, -26 + 66 * lift - (x * x + 3000) / 950 * (1 - lift))
        knee = P(x + 30 * fw + 14, 60 * e, 64 + 30 * lift)
        tube(w, [P(x, 56 * e, 128), knee, foot], 28, (A, W.BLUE), "dog", 32)
        w.part = "dog"
        w.plate(foot + F * 18 - UP * 8, UP, F, (56, 26, 74), W.BLUE)
    for m in range(6):                                            # its tail is a row of lamps
        p = P(-292 - 20 * m, 0, DECK + 48 + 40 * m)
        w.part = "dog"
        w.plate(p, F, W.unit(UP - F * 0.5), (24 - 2 * m, 24 - 2 * m, 42), A if m % 2 else W.BLUE)
    lamp(w, P(-404, 0, DECK + 272), UP, F, 0.42)
    tube(w, [P(216, 0, DECK + 6), P(272, 0, DECK + 66), P(316, 0, DECK + 122)], 52, (A, W.BLUE), "dog", 40)
    w.part = "collar"
    v = W.unit(F * 0.75 + UP * 0.66)
    hoop(w, P(270, 0, DECK + 66), v, S, 66, 11, 24, 12, (C, C, W.BLUE), tilt=0)
    h = P(334, 0, DECK + 152)                                        # its head is the station
    for i in range(3):
        for e in (-1, 1):
            for j in range(2):
                w.part = "head"
                w.plate(h + F * 45 * (i - 1) + S * 62 * e + UP * 44 * (j - 0.5), S, F, (42, 13, 43), A if (i + j) % 3 else W.BLUE)
            w.part = "roof"
            w.plate(h + F * 45 * (i - 1) + S * 34 * e + UP * 64, W.unit(UP + S * 0.6 * e), F, (76, 13, 43), B)
    for j in range(3):
        for g in (-1, 1):
            w.part = "head"
            w.plate(h - F * 70 + S * 41 * (j - 1) + UP * 21 * g, F, UP, (39, 13, 41), A)
            w.plate(h + F * 70 + S * 41 * (j - 1) + UP * 21 * g, F, UP, (39, 13, 41), A if g > 0 else W.BLUE)
        w.plate(h + S * 41 * (j - 1) - UP * 50, UP, F, (39, 13, 130), A)
    for i in range(3):                                            # the platform is its nose
        for j in (-1, 1):
            w.part = "head"
            w.plate(h + F * (98 + 38 * i) + S * 23 * j - UP * 4, UP, F, (44, 13, 36), A)
            w.plate(h + F * (98 + 38 * i) + S * 23 * j - UP * 40, UP, F, (42, 13, 36), W.BLUE)
            w.plate(h + F * (98 + 38 * i) + S * 47 * j - UP * 22, S, F, (30, 11, 36), A)
    w.part = "nose"
    w.plate(h + F * 200 - UP * 2, F, UP, (46, 28, 34), B)
    for m in range(3):
        w.part = "tongue"
        w.plate(h + F * (192 + 6 * m) - UP * (46 + 26 * m), W.unit(F + UP * (0.6 - 0.3 * m)), W.unit(UP - F * 0.3), (32, 9, 27), C)
    for e in (-1, 1):
        w.part = "clock"                                          # both of its eyes say ten past
        hoop(w, h + F * 80 + S * 31 * e + UP * 26, F, UP, 22, 9, 9, 10, (C,), tilt=0)
        w.plate(h + F * 80 + S * 31 * e + UP * 26, F, UP, (12, 9, 14), B)
        for m in range(3):
            w.part = "ear"
            w.plate(h - F * 14 + S * (82 + 5 * m) * e + UP * (40 - 38 * m), W.unit(S * e + UP * 0.2), UP, (54 - 6 * m, 11, 37), B if m % 2 else W.BLUE)


def rest(w):
    dog(w)
    for i in range(12):                                           # the high street
        e = -1 if i % 2 else 1
        x = -240 + 84 * (i // 2)
        if x > 190:
            continue
        c = P(x, 62 * e, DECK + 52)
        hs(w, c, UP, -S * e, (B, W.BLUE, C)[i % 3], (C, B, B)[i % 3], 1 + (i % 4 == 1), 0.78, C if i % 3 != 2 else A)
    for k in range(5):
        lamp(w, P(-200 + 84 * k, 0, DECK + 50), UP, F, 0.50)
    for k in range(8):
        w.part = "folk"
        person(w, P(-226 + 58 * k, 20 * (-1) ** k, DECK + 51), UP, F * (-1) ** k, (A, C, W.BLUE)[k % 3], (C, B, A)[k % 3], (0.6, 2.6) if k % 3 == 0 else (0.6, 0.6), 0.62)
    lamp(w, P(-196, 300, -112), W.unit(P(-196, 300, 0)), F, 1.15)

    c, d, f, s = at_(1.16, 20, 0)                                 # the park has got the other end
    b = d * (R + 20)
    for h, r in enumerate((104, 98, 88, 74)):
        w.part = "park"
        hoop(w, b + d * (22 + 44 * h), d, f, r, round(math.tau * r / 42), 43, 14, (C, C, C, W.BLUE), tilt=0.16, off=h % 2)
    for m in range(9):                                            # trees for hair
        a = 2.39996 * m
        r = 15 * math.sqrt(m) * 1.55
        o = f * math.cos(a) + s * math.sin(a)
        p = b + d * (204 + 12 * (m % 3)) + o * r * 1.35
        w.part = "tree"
        w.plate(p, f, d, (13, 13, 44), W.BLUE)
        hoop(w, p + d * 40, d, f, 27, 7, 34, 11, (C, B, W.BLUE) if m % 2 else (C,), tilt=0.5)
        hoop(w, p + d * 68, d, f, 13, 5, 26, 10, (C,), tilt=0.7)
    for e in (-1, 1):                                             # it is looking at the time
        w.part = "face"
        w.plate(b - f * 90 + s * 27 * e + d * 146, -f, d, (19, 13, 24), W.BLUE)
        w.plate(b - f * 98 + s * 27 * e + d * 142, -f, d, (10, 9, 13), B)
        w.plate(b - f * 97 + s * 17 * e + d * 106, -f, W.unit(s * e - d * 0.12), (10, 11, 33), B)
    hand = b + d * 236 - f * 176 - s * 40
    tube(w, [b + d * 140 - s * 84, b + d * 158 - s * 146 - f * 70, hand], 25, (C, W.BLUE), "park", 29)
    tube(w, [b + d * 140 + s * 84, b + d * 80 + s * 132], 25, (C, W.BLUE), "park", 29)
    for m in range(7):                                            # benches for buttons, and a path for a belt
        a = math.tau * m / 7
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "belt"
        w.plate(b + o * 106 + d * 84, o, d, (72, 10, 22), B if m % 2 else W.BLUE)
    tie = P(276, 0, DECK + 140)
    for i in range(16):                                           # a lead
        q, q1 = i / 16, (i + 1) / 16
        a = tie * (1 - q) + hand * q - d * 74 * math.sin(math.pi * q)
        z = tie * (1 - q1) + hand * q1 - d * 74 * math.sin(math.pi * q1)
        w.part = "lead"
        w.plate((a + z) / 2, S, W.unit(z - a), (15, 13, float(np.linalg.norm(z - a)) * 0.98), B if i % 4 else W.BLUE)

    for i in range(30):                                           # it stops at every lamp post
        t = 1.62 + 4.0 * i / 29
        for e in (-1, 1):
            if (i + (e > 0)) % 3:
                continue
            c, d, f, s = at_(t, way(t) + 126 * e, 0)
            lamp(w, d * rise(d), d, f, 1.0, C if i % 2 else A)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return d @ UP > 0.60 or abs(y - way(t)) < 166 or abs(t - 1.16) < 0.4 and abs(y) < 220

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 5 == 0:                                            # somebody else's village is out too
            for i in range(3):
                w.part = "dog"
                hoop(w, c + d * 66 + f * 36 * (i - 1), f, d, 28, 8, 35, 11, (B, B, W.BLUE), tilt=0, off=i % 2)
                for e in (-1, 1):
                    if i != 1:
                        w.plate(c + f * 38 * (i - 1) + s * 19 * e + d * 22, f, d, (15, 15, 38), B)
            hs(w, c + d * 92 - f * 8, d, f, W.BLUE, C, 1, 0.52, A)
            orb(w, c + d * 104 + f * 74, d, f, 24, ((B,), (B, W.BLUE)), "dog", 4, 19)
            w.part = "nose"
            w.plate(c + d * 102 + f * 103, f, d, (13, 16, 12), C)
        elif k % 5 in (1, 3):
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], (C, B)[k % 2], 1 + k % 2, 0.95, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, (C, C, W.BLUE), tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 112, clear, put)

    def paint(d, i, h):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        q = abs(y - way(t))
        return ("land", (B if q < 96 else C if (h // 3) % 3 else A) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 5) % 2 else C) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "tree", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="lamp")
    land.first(w, "clock", "nose", "tongue", "face", "bulb", "folk", "collar", "lead", "post", "window", "door", "house", "roof", "head", "ear", "dog", "belt", "park", "street", "tree", "land", "core", "core")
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
    "whole": look(P(240, -760, 420), P(120, 0, 150), 104, UP),
    "street": look(P(-330, -30, 400), P(120, 0, 230), 108, UP),
    "face": look(P(720, -190, 330), P(330, 0, 310), 100, UP),
    "lead": look(P(260, -470, 330), P(380, 0, 190), 104, UP),
    "back": look(P(-620, 330, 250), P(-120, 40, 150), 104, UP),
    "posts": look(at_(3.0, 0, 210)[0], at_(2.3, 60, 60)[0], 110, at_(2.7)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Birdsong", "streams"), "sky": "Elder"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Harvestman", "Charge", 4), ("Dachshund", "Space", 4), ("Raccoon", "Mass", 3), ("MoonMoth", "Time", 4), ("Chauliodus", "Mass", 4))]
HIVES = []
