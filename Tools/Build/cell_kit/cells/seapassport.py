"""The sea having its photograph taken for a passport and not allowed any waves
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "seapassport"
SEED = 4914
NAME = "Try Not to Move Your Face"
DESCRIPTION = "The sea needs a new one. It has got to sit on the stool with nothing on its head. Try not to move your face, says the machine. It has done four, and it has got a boat in all of them."
ORIGIN = {
    "maker": "a sea, that wants to go abroad",
    "today": "a stool, that winds up",
    "needs": "no smiling",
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


def seahead(w, c, u, f, k, mood, boat):
    """the sea, from the shoulders up"""
    s = np.cross(u, f)
    for h in range(3):
        r = (96, 88, 62)[h] * k
        w.part = "sea"
        hoop(w, c + u * (16 + 33 * h) * k, u, f, r, max(6, round(math.tau * r / (38 * k))), 36 * k, 13 * k, (A, A, W.BLUE) if h % 2 else (A,), tilt=(0, 0.2, 0.7)[h], off=h % 2)
    hd = c + u * 172 * k
    orb(w, hd, u, f, 68 * k, ((A,), (A, A, W.BLUE)), "sea", 6, 34 * k)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + W.unit(f + s * 0.38 * e + u * 0.12) * 82 * k, f, u, (20 * k, 10 * k, 28 * k), W.BLUE)
        w.plate(hd + W.unit(f + s * (0.36 * e + 0.05 * mood) + u * 0.1) * 91 * k, f, u, (10 * k, 9 * k, 13 * k), B)
        w.plate(hd + W.unit(f + s * 0.4 * e + u * (0.5 + 0.06 * mood * e)) * 82 * k, f, W.unit(s * e + u * 0.2 * mood), (8 * k, 11 * k, 30 * k), B)
    w.part = "face"
    w.plate(hd + W.unit(f - u * 0.42) * 82 * k, f, W.unit(s + u * 0.16 * mood), (9 * k, 11 * k, (34 - 7 * abs(mood)) * k), B)
    top = hd + u * 80 * k
    for i in range(4):                                            # it has wetted it down
        for e in (-1, 1):
            w.part = "foam"
            w.plate(top + s * e * (15 + 24 * i) * k - u * 5.5 * i * i * k, W.unit(u + s * e * 0.34 * i), W.unit(s * e - u * 0.34 * i), (62 * k, 12 * k, 25 * k), W.BLUE if i % 2 else A)
    if boat is not None:
        q = top + u * 26 * k + s * boat * 60 * k - u * abs(boat) * 14 * k
        for e in (-1, 1):
            w.part = "boat"
            w.plate(q + f * 13 * k * e, W.unit(f * e - u * 0.4), s, (21 * k, 7 * k, 62 * k), C)
        w.part = "boat"
        w.plate(q + u * 46 * k, f, u, (7 * k, 7 * k, 62 * k), W.BLUE)
        w.plate(q + u * 48 * k + s * 21 * k, f, u, (30 * k, 6 * k, 46 * k), C)


def rest(w):
    for i in range(9):                                            # the floor of the booth
        for j in range(7):
            w.part = "floor"
            w.plate(P(46 * (i - 4) - 150, 46 * (j - 3), 26), UP, F, (45, 12, 45), W.BLUE if (i + j) % 2 else B)
    for h in range(11):
        z = 56 + 44 * h
        for j in range(8):                                        # the machine, it is at this end
            y = 46 * (j - 3.5)
            if 4 <= h <= 6 and 2 <= j <= 5:
                continue
            w.part = "booth"
            w.plate(P(56, y, z), F, UP, (45, 14, 43), C if h % 4 else W.BLUE)
        for j in range(8):
            w.part = "booth"
            w.plate(P(-360, 46 * (j - 3.5), z), F, UP, (45, 12, 43), W.BLUE if h > 1 else C)
        for i in range(9):
            w.part = "booth"
            x = 46 * (i - 4) - 150
            w.plate(P(x, 184, z), S, UP, (45, 14, 43), C if (h % 4 and i % 8) else W.BLUE)
            if h > 3 and i < 6:                                   # with a curtain, that is not quite across
                w.part = "drape"
                w.plate(P(x, -184 + 8 * (-1) ** i, z), W.unit(-S + F * 0.45 * (-1) ** i), UP, (43, 11, 43), B if h != 4 else W.BLUE)
    for i in range(10):
        for j in range(9):
            w.part = "booth"
            w.plate(P(46 * (i - 4.5) - 152, 46 * (j - 4), 546), UP, F, (45, 13, 45), C if (i + j) % 2 else B)
    for i in range(4):                                            # look in here, please
        for m in range(2):
            w.part = "lens"
            w.plate(P(50, 46 * (i - 1.5), 254 + 44 * m), F, UP, (44, 9, 42), B)
    for h, r in enumerate((58, 40, 22)):
        w.part = "lens"
        hoop(w, P(34 - 17 * h, 0, 276), F, UP, r, max(6, round(math.tau * r / 26)), 20, 10, (W.BLUE, C) if h % 2 == 0 else (B,), tilt=0, off=h)
    for e in (-1, 1):
        for h in range(5):
            w.part = "flash"
            w.plate(P(42, 134 * e, 190 + 46 * h), F, UP, (34, 11, 38), W.BLUE if h % 2 else C)
    for h in range(6):                                            # the stool goes round
        w.part = "stool"
        hoop(w, P(-170, 0, 48 + 20 * h), UP, F, 26 if h % 2 else 34, 6, 20, 15, (B, W.BLUE), tilt=0.4, off=h % 2)
    w.part = "stool"
    hoop(w, P(-170, 0, 170), UP, F, 62, 11, 22, 40, (B, C), tilt=0)
    seahead(w, P(-170, 0, 190), UP, F, 0.9, 0, None)             # try not to move your face
    for g in range(4):                                            # it has done four
        # they come out in a strip, and the strip comes out for a long way
        t = 0.80 + 0.46 * g
        p, d, f, s = at_(t, 0, 0)
        c = d * (R + 46)
        for i in range(5):
            for j in range(6):
                edge = i in (0, 4) or j in (0, 5)
                w.part = "photo" if edge else "back"
                w.plate(c + f * 46 * (i - 2) + s * 46 * (j - 2.5), d, f, (45, 13, 45), W.BLUE if edge else (B, C, B, C)[g])
        v = W.unit(-f)                                            # and it has got a boat in all of them
        seahead(w, c + f * 66 + d * 8, W.unit(v * 0.35 + d), W.unit(d * 0.35 + f), 0.72, (1, -1, 2, -2)[g], (0.0, -0.8, 0.7, 0.2)[g])
    for m in range(5):
        t = 0.30 + 0.075 * m
        p, d, f, s = at_(t, 0, 0)
        for j in range(4):
            w.part = "photo"
            w.plate(d * (R + 40) + s * 46 * (j - 1.5), d, f, (45, 11, 38), W.BLUE)
    for i in range(7):                                            # and there is a queue
        t = -1.0 - 0.27 * i
        p, d, f, s = at_(t, -30 + 20 * (i % 2), 0)
        k = (1.0, 0.8, 0.5, 0.95, 0.7, 0.4, 0.85)[i]
        hue = (B, C, A)[i % 3]
        for h in range(4):
            r = (60, 56, 44, 26)[h] * k
            w.part = "queue"
            hoop(w, d * (R + 24) + d * (18 + 34 * h) * k, d, f, r, max(5, round(math.tau * r / (34 * k))), 35 * k, 12, (hue, hue, W.BLUE), tilt=(0, 0, 0.3, 0.9)[h], off=h % 2)
        for e in (-1, 1):
            w.part = "face"
            w.plate(d * (R + 24) + d * 96 * k + f * 48 * k + s * 16 * e * k, f, d, (14 * k, 9, 22 * k), W.BLUE)
        w.part = "photo"
        w.plate(d * (R + 24) + d * 52 * k + f * 68 * k, W.unit(f + d * 0.4), s, (30 * k, 7, 40 * k), C if hue != C else B)

    def clear(d1, x, z):
        return d1 @ UP > 0.62 or abs(float(d1 @ S)) * R < 176

    def put(k, d1, x, z):                                         # this is where the sea was, it has left a note
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            for e in (-1, 1):
                for i in range(3):
                    w.part = "boat"
                    w.plate(c1 + d1 * 24 + f1 * 38 * (i - 1) + s1 * (27 - 9 * abs(i - 1)) * e + d1 * 6 * e, W.unit(s1 * e - d1 * 0.5), f1, (30, 9, 37), C if i % 2 else B)
            for m in range(3):
                w.part = "boat"
                w.plate(c1 + W.unit(d1 + s1 * 0.4) * (56 + 34 * m), W.unit(s1 - d1 * 0.4), W.unit(d1 + s1 * 0.4), (9, 9, 33), W.BLUE)
        elif k % 3 == 1:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 3 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 116, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A, C, B)[h // 3 % 3] if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="page")
    land.first(w, "face", "lens", "flash", "foam", "boat", "sea", "stool", "photo", "back", "drape", "queue", "floor", "booth", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(330, -640, 430), P(-60, 0, 230), 110, UP),
    "sitting": look(P(20, -40, 330), P(-170, 0, 330), 108, UP),
    "machine": look(P(-300, -60, 420), P(40, 0, 290), 108, UP),
    "strip": look(at_(0.70, 130, 400)[0], at_(1.35, 0, 30)[0], 112, at_(0.7)[1]),
    "photo": look(at_(1.72, 60, 330)[0], at_(1.26, 0, 60)[0], 106, at_(1.0)[1]),
    "queue": look(at_(-0.85, 200, 270)[0], at_(-1.55, 0, 40)[0], 110, at_(-0.85)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Labyrinths", "cytoplasm": ("Seafront", "layers"), "sky": "Edge"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aurelia", "Charge", 4), ("Chelmon", "Time", 4), ("Heterocentrotus", "Mass", 4), ("Harlequin", "Space", 4), ("Parthenope", "Time", 4))]
HIVES = []
