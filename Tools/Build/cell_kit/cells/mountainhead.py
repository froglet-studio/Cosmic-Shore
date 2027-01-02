"""The night sky as a ceiling that a very tall mountain keeps bumping its head on
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mountainhead"
SEED = 4934
NAME = "Mind Your Head on the Evening"
DESCRIPTION = "The mountain has grown again. When the evening comes down it has to bend over, and there is a dent with stars round it. Mind your head on the evening, says its mother."
ORIGIN = {
    "maker": "a mountain, that has grown again",
    "today": "an evening, hung a bit low",
    "needs": "its mother, who did say",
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


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def mountain(w, c, u, f, k, hue, snow):
    """sitting down: a slope for a back, two knees, and it is snowy on top"""
    s = np.cross(u, f)
    prof = ((0, 176), (42, 164), (84, 148), (126, 130), (168, 112), (210, 96), (252, 82), (294, 66), (336, 48), (374, 27))
    for h, (z, r) in enumerate(prof):
        w.part = "peak"
        lit = h > 6
        hoop(w, c + u * (z + 22) * k - f * 26 * k, u, f, r * k, max(7, round(math.tau * r * k / 42)), 43 * k, 15, ((W.BLUE, W.BLUE, snow) if lit else (hue, hue, hue, W.BLUE)), tilt=0.38, off=h % 2)
    z = c + u * 268 * k - f * 26 * k
    for e in (-1, 1):
        o = W.unit(f + s * 0.36 * e + u * 0.2)
        w.part = "face"
        w.plate(z + o * 84 * k, o, u, (27 * k, 13, 23 * k), W.BLUE)
        w.plate(z + o * 92 * k - u * 4 * k, o, u, (13 * k, 9, 14 * k), snow)
        w.plate(z + o * 86 * k + u * 22 * k, o, W.unit(s * e + u * 0.32), (9 * k, 13, 34 * k), snow)
        w.plate(z + W.unit(f + s * 0.16 * e) * 97 * k - u * 42 * k, f, W.unit(s * e + u * 0.12), (10 * k, 11, 28 * k), snow)
        for m in range(4):                                        # knees
            w.part = "peak"
            hoop(w, c + u * (66 + 3 * m) * k + s * 78 * e * k + f * (92 + 43 * m) * k, f, u, (62, 58, 54, 50)[m] * k, round(math.tau * 56 * k / 40), 42 * k, 14, (hue, hue, W.BLUE), tilt=0, off=m % 2)


def rise(d):
    return R + 12


HX, HY = 96, 0


def lid(x, y):
    """how high the evening is"""
    q = 478 - 0.00058 * (x * x + y * y)
    return q + 118 * math.exp(-((x - HX) ** 2 + (y - HY) ** 2) / 104 ** 2)


def rest(w):
    for i in range(21):                                           # this is as low as it comes
        for j in range(21):
            x, y = 47 * (i - 10), 47 * (j - 10)
            if math.hypot(x, y) > 452:
                continue
            gx = (lid(x + 8, y) - lid(x - 8, y)) / 16
            gy = (lid(x, y + 8) - lid(x, y - 8)) / 16
            n = W.unit(-UP + F * gx + S * gy)
            v = W.unit(F + UP * gx)
            w.part = "evening"
            w.plate(P(x, y, lid(x, y)), n, v, (45 * math.hypot(1, gy), 11, 45 * math.hypot(1, gx)), B if (i * 5 + j * 7) % 9 else W.BLUE)
    for i in range(34):                                           # the ones that were out already
        a = 2.399 * i
        r = 78 * math.sqrt(i + 0.6)
        x, y = r * math.cos(a), r * math.sin(a)
        if r > 440 or math.hypot(x - HX, y - HY) < 128:
            continue
        for m in range(2):
            w.part = "star"
            v = W.unit(F * math.cos(0.785 + 1.571 * m) + S * math.sin(0.785 + 1.571 * m))
            w.plate(P(x, y, lid(x, y) - 14 - 5 * m), UP, v, (8, 7, 36), C)
    for i in range(11):                                           # and the ones that it can see now
        a = math.tau * i / 11
        w.part = "star"
        c = P(HX + 176 * math.cos(a), HY + 176 * math.sin(a), lid(HX, HY) - 150 + 14 * math.sin(3 * a))
        w.plate(c, W.unit(F * math.cos(a) + S * math.sin(a)), UP, (9, 7, 40), C)
        w.plate(c, W.unit(F * math.cos(a) + S * math.sin(a)), W.unit(F * -math.sin(a) + S * math.cos(a)), (9, 9, 40), C)
    pts = [(-70, -8), (-74, 60), (-76, 126), (-70, 190), (-54, 252), (-28, 308), (8, 356), (46, 392)]
    for h, (x, z) in enumerate(pts):                              # it has to bend over
        x1, z1 = pts[min(h + 1, len(pts) - 1)]
        x0, z0 = pts[max(h - 1, 0)]
        v = W.unit(F * (x1 - x0) + UP * (z1 - z0))
        r = (236, 214, 190, 168, 148, 128, 110, 96)[h]
        for q in range(2):
            c = P(x, 0, z) + v * 33 * (q - 0.5)
            w.part = "peak"
            rr = r - 9 * q
            hoop(w, c, v, S, rr, max(8, round(math.tau * rr / 44)), 35, 16, (A, A, A, W.BLUE) if h < 7 else (W.BLUE, W.BLUE, A), tilt=0.22, off=(h + q) % 2)
    hd = P(HX, HY, 456)
    orb(w, hd, W.unit(UP + F * 0.4), F, 92, ((W.BLUE,), (W.BLUE, W.BLUE, A)), "peak", 7, 36)
    g = W.unit(F - UP * 0.42)
    u = W.unit(UP + F * 0.42)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + W.unit(g + S * 0.36 * e + u * 0.06) * 106, g, u, (24, 13, 28), B)
        w.plate(hd + W.unit(g + S * 0.40 * e + u * 0.40) * 106, g, W.unit(S * e - u * 0.35), (10, 13, 38), B)
    w.part = "face"
    w.plate(hd + W.unit(g - u * 0.42) * 106, g, S, (10, 13, 42), B)
    for e in (-1, 1):                                             # one hand is where it hurts
        q = [P(-20, 138 * e, 262), P(60, 236 * e, 250 if e < 0 else 330), P(96, 128 * e, 330 if e < 0 else 486)]
        if e < 0:
            q[2] = P(140, -196, 176)
        tube(w, q, 30, (A, A, W.BLUE), "arm", 30)
    for i in range(9):                                            # there are trees as far up as there usually are
        a = 2.0 + 0.32 * i
        o = F * math.cos(a) + S * math.sin(a)
        for h in range(3):
            w.part = "tree"
            hoop(w, P(-74, 0, 70 + 26 * (i % 3) + 20 * h) + o * (222 - 9 * (i % 3) - 7 * h), UP, F, 19 - 5 * h, 5, 23, 8, (C, W.BLUE), tilt=0.5, off=h % 2)
    pd = (60, 330)                                                # they measure it every year, on the door
    zb = low(*pd)
    for m in range(round((lid(*pd) - 20 - zb) / 44)):
        for q in (0, 1):
            w.part = "door"
            w.plate(P(pd[0] + 150 * q, pd[1], zb + 22 + 44 * m), S, UP, (34, 24, 43), C if m % 5 else W.BLUE)
        w.part = "mark"
        w.plate(P(pd[0] + 26, pd[1] - 14, zb + 22 + 44 * m), S, F, (7, 8, 30 + 14 * (m % 3 == 0)), W.BLUE)
    for q in range(5):
        w.part = "door"
        w.plate(P(pd[0] + 37.5 * q, pd[1], lid(*pd) - 22), S, F, (34, 24, 36), C if q % 2 else W.BLUE)
    mountain(w, P(-10, -350, low(10, 350) + 20), W.unit(P(-10, -350, low(10, 350))), W.unit(S + F * 0.5), 0.78, C, B)    # its mother
    md = W.unit(P(-10, -350, low(10, 350)))
    mb = P(-10, -350, low(10, 350) + 20) + md * 318 - turned(md, W.unit(S + F * 0.5)) * 20
    orb(w, mb, md, F, 34, ((W.BLUE,), (B, W.BLUE)), "bun", 5, 23)
    for m in range(3):
        w.part = "bun"
        w.plate(mb, W.unit(F + S * (m - 1)), W.unit(md + S * 0.8 * (m - 1)), (6, 6, 108), C)
    for i in range(9):                                            # everybody underneath has got a candle, it is early
        p, d, f, s = at_(0.82 + 0.10 * (i % 2), 92 * (i - 4), 14)
        w.part = "folk"
        person(w, p, d, turned(d, -f), (B, W.BLUE, C)[i % 3], (C, B, W.BLUE)[i % 3], (0.5, 1.7), 1.05)
        w.part = "star"
        w.plate(p + d * 88 + s * 30 - f * 14, f, d, (9, 9, 20), C)

    def clear(d1, x, z):
        return d1 @ UP > 0.72 or d1 @ md > 0.90 or 0.6 < math.atan2(float(d1 @ F), float(d1 @ UP)) < 1.1 or d1 @ W.unit(P(130, 330, -80)) > 0.92

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 4 == 0:
            mountain(w, c1 + d1 * 4, d1, f1, 0.44, (A, C, B)[k // 4 % 3], W.BLUE)
        elif k % 4 == 2:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 4 % 3], C, 1 + k // 4 % 2, 1.0, (A, B)[k // 2 % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if (h // 3) % 2 else A) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "star", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="moon")
    land.first(w, "face", "star", "mark", "bun", "arm", "folk", "peak", "evening", "door", "tree", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(P(560, -640, 130), P(0, 0, 250), 108, UP),
    "bump": look(P(400, -130, 330), P(60, 0, 420), 108, UP),
    "under": look(P(330, 230, 200), P(-60, -20, 330), 112, UP),
    "mother": look(P(330, -170, 190), P(0, -310, 90), 108, UP),
    "door": look(P(290, 60, 230), P(110, 340, 170), 110, UP),
    "above": look(P(-330, -330, 640), P(90, 0, 520), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Whatkeptyou", "cytoplasm": ("Midnight", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ankylosaur", "Time", 2), ("Dimetrodon", "Charge", 2), ("Chauliodus", "Space", 4), ("Vipera", "Mass", 4), ("Kudu", "Time", 2))]
HIVES = []
