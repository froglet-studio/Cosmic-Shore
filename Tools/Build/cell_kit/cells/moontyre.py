"""The moon with a flat tyre being pumped up at the side of the road
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moontyre"
SEED = 4877
NAME = "It Has Been Going Down Since the Fourteenth"
DESCRIPTION = "The moon has got a slow puncture. It has been going down since the fourteenth. They have pulled over and got the pump out, and one of them is listening for the hiss."
ORIGIN = {
    "maker": "the moon, since the fourteenth",
    "today": "one pump and a jack",
    "needs": "somebody to listen for the hiss",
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


def rise(d):
    return R + 12


def rest(w):
    m0 = UP * (R + 372)                                           # it has got a flat bit
    f, u, s = F, UP, S
    rr = 262
    for h in range(15):
        la = math.pi * ((h + 0.5) / 15 - 0.5)
        z = rr * math.sin(la)
        r = rr * math.cos(la)
        if z < -178:
            continue
        if z < -96:                                               # and it has gone out sideways there
            r = rr * (0.93 + 0.17 * smooth(-96, -178, z))
        k = max(7, round(math.tau * r / 52))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k
            o = f * math.cos(a) + s * math.sin(a)
            n = W.unit(o * math.cos(la) + u * math.sin(la)) if z > -96 else W.unit(o + u * 0.12)
            w.part = "moon"
            w.plate(m0 + o * r + u * z, n, W.unit(np.cross(n, np.cross(u, o))), (math.tau * r / k * 0.96, 15, 53), W.BLUE if (3 * i + 5 * h) % 11 == 0 else C)
    for i, (a, la, r) in enumerate(((0.9, 0.5, 46), (2.2, 0.15, 34), (3.7, 0.6, 54), (5.2, 0.3, 38), (4.4, 1.0, 30), (1.5, 0.95, 28), (3.0, -0.1, 30))):
        n = W.unit((f * math.cos(a) + s * math.sin(a)) * math.cos(la) + u * math.sin(la))
        w.part = "crater"
        hoop(w, m0 + n * (rr + 13), n, u, r, round(math.tau * r / 26), 15, 14, (B,), tilt=0.3)
    for e in (-1, 1):                                             # it is being very good about it
        w.part = "face"
        w.plate(m0 + W.unit(f + s * 0.3 * e + u * 0.34) * (rr + 13), f, u, (29, 13, 50), W.BLUE)
        w.plate(m0 + W.unit(f + s * 0.34 * e + u * 0.62) * (rr + 13), W.unit(f + u * 0.5), W.unit(s * e - u * 0.35), (17, 13, 68), B)
        for m in range(3):
            w.plate(m0 + W.unit(f + s * 0.12 * (m + 0.5) * e + u * (0.02 - 0.02 * m * m)) * (rr + 13), f, s, (17, 13, 29), B)
    q = W.unit(P(-20, 372, low(-20, 372)))                        # the pump, and two people on it
    fq = turned(q, -S)
    sq = np.cross(q, fq)
    c = q * (R + 16)
    for h in range(6):
        w.part = "pump"
        hoop(w, c + q * (24 + 40 * h), q, fq, 44, 8, 38, 13, (A, A, W.BLUE), tilt=0, off=h % 2)
    for h in range(5):
        w.part = "pump"
        w.plate(c + q * (262 + 34 * h), fq, q, (19, 19, 32), W.BLUE)
    for m in range(7):
        w.part = "pump"
        w.plate(c + q * 430 + sq * 38 * (m - 3), q, sq, (23, 23, 37), B)
    for e in (-1, 1):
        w.part = "folk"
        person(w, c + sq * 104 * e, q, W.unit(-sq * e), (B, C)[e > 0], A, (1.6, 1.6), 2.3)
        for h in range(3):
            w.part = "pump"
            w.plate(c + sq * 104 * e + q * 6 + fq * 30 * (h - 1), q, fq, (62, 14, 29), W.BLUE)
    pts = [c - fq * 40 + q * 30, P(40, 330, 26), P(130, 300, 24), P(190, 232, 34), P(172, 172, 78)]
    tube(w, pts, 15, (B, B, W.BLUE), "hose", 18)                  # the pipe goes round to the valve
    j = W.unit(P(-262, -120, low(-262, -120)))                    # and a jack under one side
    for i in range(4):
        for e in (-1, 1):
            w.part = "jack"
            w.plate(j * (R + 40 + 37 * i), F, W.unit(j * 0.55 + S * e * (1 if i % 2 else -1)), (17, 15 + 3 * (e > 0), 98), A)
        w.plate(j * (R + 21 + 37 * i), j, S, (21, 11, 21), W.BLUE)
    w.part = "folk"
    d = W.unit(P(212, -232, low(212, -232)))                      # listening for the hiss
    person(w, d * (R + 12), d, turned(d, -F + S * 0.6), A, B, (0.3, 2.6), 2.0)
    for m in range(9):
        w.part = "hiss"
        o = W.unit(F * 0.75 - S * 0.66)
        w.plate(P(200, -176, 92) + o * (18 + 25 * m) + UP * (9 * m + 11 * math.sin(2 * m)), UP, W.unit(o + UP * 0.6 * math.cos(2 * m)), (10 + m, 8, 22), W.BLUE)
    for i in range(108):                                          # the road, and they have pulled over
        t = math.tau * i / 108
        c, d, f1, s1 = at_(t, -10, 0)
        for m in range(4):
            y = 88 * (m - 1.5) - 330
            v = W.unit(d * R + s1 * y)
            w.part = "road"
            w.plate(v * (R + 24), v, turned(v, f1), (74, 9, 29), B if m in (1, 2) else (C if i % 2 else W.BLUE))
        if i % 3 == 0:
            v = W.unit(d * R - s1 * 330)
            w.part = "line"
            w.plate(v * (R + 33), v, turned(v, f1), (13, 7, 46), W.BLUE)
    for i in range(9):                                            # everybody has slowed down for a look
        t = 0.9 + 0.62 * i
        c, d, f1, s1 = at_(t, 0, 0)
        v = W.unit(d * R - s1 * (330 + 62 * (1 if i % 2 else -1)))
        g = W.unit(turned(v, f1)) * (1 if i % 2 else -1)
        q1 = np.cross(v, g)
        hue = (A, C, W.BLUE)[i % 3]
        for a in range(3):
            for e in (-1, 1):
                w.part = "car"
                w.plate(v * (R + 56) + g * 34 * (a - 1) + q1 * 25 * e, q1, g, (29, 8, 32), hue)
            w.plate(v * (R + 76 + (24 if a < 2 else 0)) + g * 34 * (a - 1), v, g, (56, 9, 32), hue)
        for e in (-1, 1):
            w.part = "light"
            w.plate(v * (R + 58) + g * 57 + q1 * 17 * e, g, v, (12, 7, 12), C if hue != C else A)
            for a in (-1, 1):
                w.plate(v * (R + 42) + g * 31 * a + q1 * 34 * e, q1, g, (19, 8, 19), B)
    d = W.unit(P(430, 0, 0))                                      # they have put the triangle out
    g = turned(d, F)
    q1 = np.cross(d, g)
    cs = [d * (R + 40) - q1 * 78, d * (R + 40) + q1 * 78, d * (R + 178)]
    for a in range(3):
        p, p2 = cs[a], cs[(a + 1) % 3]
        for m in range(1, 4):
            w.part = "triangle"
            w.plate(p + (p2 - p) * m / 4, g, W.unit(p2 - p), (19, 11, 37), C)

    def clear(d, x, z):
        return d @ UP > 0.55 or abs(math.asin(max(-1, min(1, float(d @ S)))) * R + 330) < 230 or d @ W.unit(P(430, 0, 40)) > 0.93

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 4 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 3 // 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: None if abs(math.asin(max(-1, min(1, float(d @ S)))) * R + 330) < 150 else ("land", (A if (h // 4) % 2 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 4) % 2 else B) if (int(q * 5) + int(lat * 6)) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "wheel", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="car")
    land.first(w, "face", "crater", "hiss", "folk", "light", "triangle", "hose", "jack", "pump", "car", "line", "moon", "road", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(620, 420, 640), P(0, 0, 230), 108, UP),
    "face": look(P(560, -30, 330), P(0, 0, 330), 108, UP),
    "pump": look(P(330, 330, 250), P(-40, 300, 170), 112, UP),
    "hiss": look(P(400, -330, 170), P(130, -140, 190), 108, UP),
    "road": look(at_(-1.5, -330, 150)[0], at_(-0.75, -330, 110)[0], 110, at_(-1.1)[1]),
    "under": look(P(-420, -260, 90), P(-60, 0, 330), 112, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tussock", "cytoplasm": ("Midnight", "layers"), "sky": "Leadlight"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PaperLantern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Actias", "Mass", 4), ("Tomopteris", "Charge", 4), ("Vipera", "Time", 4), ("Wisp", "Space", 4), ("Deinopis", "Time", 4))]
HIVES = []
