"""An old hill who has got on a bus and everybody is offering it a seat.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillbus"
SEED = 4867
NAME = "It Would Rather Stand"
DESCRIPTION = "It got on at the church with two bags. Somebody has offered it a seat, and it would rather stand. It is only going three stops. The bus has gone very low at the back and nobody can see out."
ORIGIN = {
    "maker": "an old hill, with two bags",
    "today": "one bus",
    "needs": "somebody with nice manners",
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
    return R + 14


G = W.unit(F + UP * 0.13)                                         # it has gone very low at the back
TIP = W.unit(UP - F * 0.13)


def B0(x, y, z):
    """in the bus: x along it, z up it"""
    return P(0, 0, 118) + G * x + S * y + TIP * z


LEN, WID, TALL = 350, 135, 330


def rest(w):
    nx = 14
    for i in range(nx):
        x = LEN * (2 * (i + 0.5) / nx - 1)
        for j in range(5):
            w.part = "floor"
            w.plate(B0(x, 54 * (j - 2), 0), TIP, G, (52, 13, 2 * LEN / nx * 0.97), B if (i + j) % 2 else W.BLUE)
            if not -210 < x < 90:                                 # the hill has gone up through the roof
                w.part = "top"
                w.plate(B0(x, 54 * (j - 2), TALL), TIP, G, (52, 13, 2 * LEN / nx * 0.97), C if (i + j) % 5 else W.BLUE)
        for e in (-1, 1):
            for h in range(6):
                if h in (3, 4) and i % 3:                         # windows
                    continue
                if e > 0 and 210 < x < 320 and h < 5:             # the door
                    continue
                w.part = "side"
                w.plate(B0(x, WID * e, 28 + 55 * h), S * e, TIP, (2 * LEN / nx * 0.97, 13, 53), (W.BLUE if h == 2 else C) if h < 5 else C)
    for e in (-1, 1):
        for j in range(5):
            for h in range(6):
                if h in (3, 4) or e > 0 and h == 2 and j in (1, 2, 3) or e < 0 and h < 5 and j in (1, 2, 3):
                    continue
                w.part = "side"
                w.plate(B0((LEN + 5) * e, 54 * (j - 2), 28 + 55 * h), G * e, TIP, (52, 13, 53), C if (h + j) % 4 else W.BLUE)
    for e in (-1, 1):
        for x in (-235, 235):                                     # wheels, and the back ones have gone out sideways
            for q, r in enumerate((62, 38)):
                w.part = "wheel"
                hoop(w, B0(x, (WID + 24) * e, -22 + 14 * (x < 0)), W.unit(S * e + TIP * (0.35 if x < 0 else 0)), TIP, r, 12 - 3 * q, (28, 15)[q], 21, (B, B, W.BLUE) if q == 0 else (W.BLUE,), tilt=0, off=q)
        w.part = "lamp"
        orb(w, B0(LEN + 16, 92 * e, 64), TIP, G, 23, ((A,), (A, W.BLUE)), "lamp", 4, 18)
    for m in range(6):                                            # where it is going
        w.part = "lamp"
        w.plate(B0(LEN + 16, 36 * (m - 2.5), 304), G, TIP, (30, 9, 32), A if m % 2 else W.BLUE)
    for i in range(7):                                            # seats down both sides, all full, and one stood up
        x = 250 - 82 * i
        for e in (-1, 1):
            if x < -205 or x > 200 and e > 0:
                continue
            c = B0(x, 98 * e, 8)
            w.part = "seat"
            w.plate(c + TIP * 38, TIP, G, (54, 13, 50), B)
            w.plate(c + TIP * 68 - G * 26, G, TIP, (54, 11, 62), B)
            w.part = "folk"
            person(w, c + TIP * (0 if i == 1 and e < 0 else -14), TIP, W.unit(G * -0.9 - S * 0.6 * e), (A, W.BLUE, C)[(i + e) % 3], (C, B, A)[(i + e) % 3], (0.5, 0.5) if (i + e) % 3 else (2.0, 0.6), 0.78)
    base = B0(-70, 0, 12)                                         # it would rather stand
    prof = ((92, 0), (96, 48), (96, 96), (92, 144), (86, 192), (84, 240), (88, 288), (112, 336), (118, 380), (108, 424), (88, 464), (62, 498), (30, 522))
    for h, (r, z) in enumerate(prof):
        w.part = "hill"
        hoop(w, base + TIP * (z + 22), TIP, G, r, max(6, round(math.tau * r / 42)), 45, 14, (A, A, A, W.BLUE), tilt=(0, 0, 0, 0.1, 0.1, 0, -0.3, -0.3, 0.1, 0.35, 0.6, 1.0, 1.8)[h], off=h % 2)
    f0 = base + TIP * 186
    for e in (-1, 1):
        w.part = "face"
        w.plate(f0 + W.unit(G + S * 0.36 * e) * 104 + TIP * 20, W.unit(G + S * 0.36 * e), TIP, (17, 13, 25), B)
        for m in range(2):
            w.plate(f0 + W.unit(G + S * (0.24 + 0.24 * m) * e) * 103 + TIP * (52 - 6 * m), G, W.unit(S * e - TIP * 0.25), (15, 14, 25), W.BLUE)
        for m in range(4):                                        # it has got a moustache, which is a hedge
            w.plate(f0 + W.unit(G + S * 0.14 * (m + 0.6) * e) * (108 - 2 * m) - TIP * (18 + 5 * m * m), G, W.unit(S * e - TIP * 0.4 * m), (21 - 3 * m, 15, 26), B)
        tube(w, [base + TIP * 140 + S * 88 * e, B0(-30, 122 * e, 110) - S * 14 * e, B0(24, 88 * e, 84)], 20, (A, A, W.BLUE), "hill", 22)
        for h in range(2):                                        # two bags
            w.part = "bag"
            hoop(w, B0(30, 84 * e, 26 + 30 * h), TIP, G, 27 - 4 * h, 7, 29, 10, (C, W.BLUE) if h else (C,), tilt=0, off=h)
    for k in range(13):                                           # it brought its own trees
        a = 2.39996 * k
        r = 18 + 24 * math.sqrt(k)
        o = G * math.cos(a) + S * math.sin(a)
        z = 536 - 100 * (r / 118) ** 2.2
        for h, rr in ((0, 19), (1, 13)):
            w.part = "wood"
            hoop(w, base + TIP * (z + 18 + 21 * h) + o * r, TIP, G, rr, 7 - h, 23, 8, (B, W.BLUE) if k % 3 else (C, W.BLUE), tilt=0.6, off=h)
    hs(w, base + TIP * 494 + G * 62 + S * 20, TIP, G, C, B, 1, 0.55, A)
    w.part = "driver"
    person(w, B0(262, -74, 6), TIP, G, B, C, (1.5, 1.5), 1.0)
    w.part = "lamp"
    hoop(w, B0(316, -74, 96), W.unit(G * -0.6 + TIP), S, 31, 9, 9, 10, (A,), tilt=0)
    for i in range(46):                                           # it is only going three stops
        t = math.tau * i / 46
        c0, d0, f1, s0 = at_(t, 0, 0)
        for j in range(-3, 4):
            w.part = "road"
            w.plate(d0 * (rise(d0) + 11) + s0 * 45 * j, d0, f1, (43, 9, math.tau / 46 * R * 0.97), (W.BLUE if i % 2 else C) if j == 0 else (A if (i + j) % 5 else W.BLUE))
    for t in (1.05, 2.35, 4.2):
        c0, d0, f1, s0 = at_(t, 205, 0)
        for h in range(4):
            w.part = "stop"
            w.plate(d0 * (R + 38 + 44 * h), f1, d0, (13, 13, 42), W.BLUE)
        w.plate(d0 * (R + 226), f1, d0, (58, 11, 56), C)
        for m in range(4):
            c1, d1, f2, s1 = at_(t - 0.10 - 0.10 * m, 205, 0)
            w.part = "folk"
            person(w, d1 * (R + 18), d1, turned(d1, f1 - s1 * 0.6), (B, A, C)[m % 3], (C, B, A)[m % 3], (0.6, 2.4) if m == 0 else (0.5, 0.5), 0.95)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return abs(y) < 245 and (abs(y) < 190 or min(abs(t - 1.0), abs(t - 2.2), abs(t - 4.05)) < 0.42) or d @ UP > 0.86

    def put(k, d, x, z):
        f = turned(d, S * (-1 if d @ S > 0 else 1))
        c = d * rise(d)
        if k % 3:
            hs(w, c + d * 2, d, f, (B, W.BLUE, B)[k % 3], (C, A)[k % 2], 1 + k % 2, 1.05, A if k % 2 else C)
        else:
            k = k // 3
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", (B if (h // 3) % 2 else (A if d @ S > 0 else C)) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 5) % 2 else A) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "case", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "face", "bag", "driver", "wood", "lamp", "folk", "seat", "hill", "wheel", "floor", "top", "side", "stop", "road", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(700, 640, 420), P(0, 0, 250), 106, UP),
    "in": look(B0(300, 20, 170), B0(-70, 0, 180), 112, TIP),
    "back": look(B0(-300, 30, 190), B0(200, 0, 150), 114, TIP),
    "front": look(P(760, 120, 200), P(200, 0, 290), 104, UP),
    "top": look(B0(230, -190, 600), B0(-70, 0, 450), 106, UP),
    "stop": look(at_(0.62, 60, 230)[0], at_(1.05, 190, 110)[0], 106, at_(0.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Bunting", "cytoplasm": ("Parade", "even"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tursiops", "Space", 2), ("Cucumaria", "Time", 4), ("Uca", "Charge", 4), ("Amblyrhynchus", "Mass", 4), ("SandDollar", "Charge", 4))]
HIVES = []
