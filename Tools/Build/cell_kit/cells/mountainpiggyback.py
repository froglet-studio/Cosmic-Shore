"""Small mountain riding on the shoulders of the big one to see a parade.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountainpiggyback"
SEED = 4828
NAME = "Can You See Now"
DESCRIPTION = "The little mountain could not see, so it is up on its father's shoulders. Can you see now. It is a parade of clouds and it has been going past since nine. The little one has got hold of him by the trees, and he would like it not to."
ORIGIN = {
    "maker": "a small mountain, who could not see",
    "today": "its father, and a parade",
    "needs": "it to let go of the trees",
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



def rise(d):
    return R + 12


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


DAD = ((-40, 262), (6, 250), (52, 236), (98, 220), (144, 202), (190, 182), (236, 162), (282, 142), (326, 120), (362, 92))
BOY = ((352, 60), (384, 88), (420, 92), (456, 82), (492, 68), (528, 52), (560, 34), (586, 14))


def peak(w, prof, hue, snow, part, trees=0):
    for h, (a, b) in enumerate(zip(prof, prof[1:])):
        z, r = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        n = max(6, round(math.tau * r / 44))
        w.part = part
        hoop(w, P(0, 0, z), UP, F, r, n, math.hypot(b[0] - a[0], b[1] - a[1]) * 0.97, 15, (W.BLUE,) if z > snow else ((hue, hue, hue, W.BLUE, hue) if h % 2 else (hue,)), tilt=math.atan2(b[1] - a[1], b[0] - a[0]), off=h % 2)


def face(w, z, r, k, hue, up, open_):
    for e in (-1, 1):
        n = W.unit(F + S * 0.36 * e)
        w.part = "face"
        w.plate(P(0, 0, z) + n * (r + 12), W.unit(n + UP * 0.2), UP, (44 * k, 13, 44 * k), W.BLUE)
        w.plate(P(0, 0, z + 7 * up) + n * (r + 21), W.unit(n + UP * 0.2), UP, (20 * k, 10, 22 * k), hue)
        for m in range(2):
            w.plate(P(0, 0, z + 36 * k + 6 * up) + W.unit(F + S * (0.24 + 0.2 * m) * e) * (r + 10), n, W.unit(S * e + UP * (0.3 - 0.5 * m)), (10 * k, 16, 24 * k), hue)
    for h in range(3):
        w.part = "nose"
        w.plate(P(r + 14 + 8 * h * k, 0, z - (14 + 19 * h) * k), F, UP, ((20 + 9 * h) * k, 26, 19 * k), hue)
    for m in range(7):
        a = (m - 3) * 0.15
        w.part = "face"
        w.plate(P(0, 0, z - 88 * k + (3.2 * (m - 3) ** 2) * k) + W.unit(F + S * a) * (r + 18), F, W.unit(S + UP * 0.30 * (m - 3)), (13 * k, 12, 22 * k), hue)
    if open_:
        for m in range(3):
            w.plate(P(r + 20, 20 * (m - 1) * k, z - 72 * k), F, UP, (18 * k, 10, 13 * k), W.BLUE)


def family(w):
    peak(w, DAD, B, 999, "father")
    peak(w, BOY, C, 505, "child")
    face(w, 232, 172, 1.25, C, 0, False)
    face(w, 470, 82, 0.78, B, 0, True)
    for e in (-1, 1):
        pts = (P(20, 56 * e, 402), P(112, 78 * e, 380), P(142, 82 * e, 330), P(196, 84 * e, 268))      # its legs hang down in front
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            v = W.unit(b - a)
            L = float(np.linalg.norm(b - a))
            w.part = "leg"
            hoop(w, (a + b) / 2, v, S, 25 - 2 * i, 8, L * 0.96, 11, (C, C, W.BLUE), tilt=0)
        w.part = "shoe"
        w.plate(P(214, 84 * e, 246), UP, F, (34, 28, 66), A)
        pts = (P(-10, 206 * e, 214), P(110, 244 * e, 226), P(196, 176 * e, 262), P(206, 116 * e, 282))   # and he has got hold of them
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            v = W.unit(b - a)
            L = float(np.linalg.norm(b - a))
            for m in range(2):
                w.part = "arm"
                hoop(w, a + v * L * (m + 0.5) / 2, v, UP, 32 - 3 * i, 8, L / 2 * 0.96, 12, (B, B, W.BLUE), tilt=0, off=m)
        a, b = P(30, 88 * e, 436), P(64, 128 * e, 374)            # by the trees
        v = W.unit(b - a)
        w.part = "arm2"
        hoop(w, (a + b) / 2, v, F, 17, 7, float(np.linalg.norm(b - a)), 10, (C, W.BLUE), tilt=0)
    for k in range(17):                                           # which are his hair
        a = 0.7 + 4.9 * k / 16
        for j in range(2):
            r = 118 + 34 * j
            z = 352 - 34 * j
            o = F * math.cos(a) + S * math.sin(a)
            u = W.unit(UP + o * 0.4)
            c = P(0, 0, z) + o * r
            for h, rr in ((0, 19), (1, 12)):
                w.part = "tree"
                hoop(w, c + u * (16 + 28 * h), u, W.unit(np.cross(u, o)), rr, 6 - h, 29, 9, (A, A, W.BLUE), tilt=0.45)
    w.part = "flag"                                               # it has got a flag
    for m in range(3):
        w.plate(P(60, -132, 420 + 42 * m), F, UP, (7, 7, 41), W.BLUE)
    for m in range(2):
        w.plate(P(60, -158 - 32 * m, 520 - 5 * m), F, UP, (31, 6, 42 - 14 * m), A if m == 0 else B)


def float_(w, k, t):
    """clouds, going past since nine"""
    c, d, f, s = at_(1.02, 0, 0)
    a = t
    d = W.unit(UP * math.cos(1.04) + (F * math.cos(a) + S * math.sin(a)) * math.sin(1.04))
    g = W.unit(-F * math.sin(a) + S * math.cos(a))
    s = np.cross(d, g)
    c = d * (R + 12)
    hue = ((A, W.BLUE), (W.BLUE, A), (A, C))[k % 3]
    for x, y, z, r in ((-58, 0, 92, 50), (0, 0, 104, 66), (60, 0, 94, 52), (6, 0, 158, 44)):
        orb(w, c + g * x + s * y + d * z, W.unit(d + g * 0.2), g, r, (hue[:1], hue), "cloud", 0, 32)
    if k % 3 == 0:                                                # one with a drum
        w.part = "drum"
        hoop(w, c + g * 128 + d * 104, W.unit(g + d * 0.3), d, 40, 10, 34, 11, (C, C, W.BLUE), tilt=0)
        w.plate(c + g * 148 + d * 110, W.unit(g + d * 0.3), d, (58, 8, 58), W.BLUE)
    elif k % 3 == 1:                                              # one with a hat
        w.part = "drum"
        for h in range(2):
            hoop(w, c + d * (208 + 32 * h) + g * 6, d, g, 25, 8, 31, 10, (C, B), tilt=0.05)
    else:                                                         # and one that has brought a banner
        for m in range(4):
            w.part = "drum"
            w.plate(c + g * (50 * m - 75) + d * (222 + 5 * (-1) ** m), s, g, (40, 7, 48), C if m % 2 else W.BLUE)
    for e in (-1, 1):
        for q in (-1, 1):
            w.part = "boot"
            w.plate(c + g * (30 * q + 12 * e) + s * 20 * e + d * 24, g, d, (17, 15, 42), B)


def rest(w):
    family(w)
    for k in range(9):
        float_(w, k, -1.75 + 3.5 * k / 8)
    for k in range(30):                                           # everybody else came early
        a = -1.6 + 3.2 * (k + 0.5) / 30
        q = 0.735 + 0.05 * (k % 2)
        d = W.unit(UP * math.cos(q) + (F * math.cos(a) + S * math.sin(a)) * math.sin(q))
        o = W.unit(turned(d, F * math.cos(a) + S * math.sin(a)))
        w.part = "folk"
        person(w, d * rise(d), d, o, (B, W.BLUE, C)[k % 3], (C, B, B)[k % 3], (2.6, 0.5) if k % 3 == 0 else (0.6, 1.4), 0.92)

    def clear(d, x, z):
        q = math.acos(max(-1.0, min(1.0, float(d @ UP))))
        a = math.atan2(d @ S, d @ F)
        return q < 0.70 or 0.66 < q < 1.30 and abs(a) < 2.0

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.3)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 3, d, f, (C, W.BLUE)[k % 2], (B, C)[k % 2], 1 + k % 2, 1.05, A)
        elif k % 3 == 1:                                          # other mountains, who can see perfectly well
            for h, r in ((0, 72), (1, 54), (2, 35), (3, 16)):
                w.part = "father"
                hoop(w, c + d * (20 + 42 * h), d, f, r, max(5, round(math.tau * r / 42)), 45, 13, (W.BLUE,) if h == 3 else (B, B, B, W.BLUE), tilt=0.42, off=h % 2)
        else:
            for h, r in ((0, 38), (1, 30), (2, 18)):
                w.part = "tree"
                hoop(w, c + d * (44 + 32 * h), d, f, r, 8 - h, 34, 10, (A, A, W.BLUE), tilt=0.5)
            w.plate(c + d * 14, f, d, (12, 12, 28), C)
    spread(w, 158, clear, put)

    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, float(d @ UP))))
        if 0.86 < q < 1.26:                                       # the road
            return ("land", C if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", ((A if d @ UP > 0.25 else (B if d @ UP > -0.4 else C)) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if lat > 0 else C) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "toy", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="tree")
    land.first(w, "face", "nose", "flag", "folk", "shoe", "leg", "arm2", "arm", "boot", "drum", "cloud", "child", "father", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(900, 260, 400), P(0, 0, 230), 104, UP),
    "faces": look(P(560, -60, 380), P(0, 0, 330), 104, UP),
    "parade": look(at_(1.10, -420, 170)[0], at_(1.00, 60, 110)[0], 108, at_(1.0)[1]),
    "view": look(P(-150, 90, 610), at_(1.05, 0, 100)[0], 110, UP),
    "crowd": look(at_(1.46, 130, 170)[0], P(0, 0, 330), 108, at_(1.1)[1]),
    "back": look(P(-480, 330, 420), P(0, 0, 330), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bunting", "cytoplasm": ("Parade", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Space", 2), ("Hornet", "Charge", 4), ("Agapornis", "Mass", 4), ("Parasaurolophus", "Time", 2), ("Pachycephalosaurus", "Charge", 2))]
HIVES = []
