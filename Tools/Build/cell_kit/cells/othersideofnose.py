"""A headland which has been told that there is something on its nose
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "othersideofnose"
SEED = 4955
NAME = "Other Side"
DESCRIPTION = "There is a lighthouse on its nose and everybody has seen it but the headland. Other side, says the sea. No, the other side."
ORIGIN = {
    "maker": "a headland, that nobody had told",
    "today": "a sea, who thought somebody should",
    "needs": "a lighthouse, exactly there",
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



def giant(w, c, u, f, k, hue, hue2, arms, eyes=(0.0, 0.0), part="giant", rows=8):
    """somebody very big: arms are two lists of (across, up, out) from the middle of the feet"""
    s = np.cross(u, f)
    for h in range(rows):
        t = h / (rows - 1)
        r = (104 - 46 * t ** 1.4) * k
        w.part = part
        hoop(w, c + u * (24 + 34 * h) * k, u, f, r, max(8, round(math.tau * r / 38)), 38 * k, 14, (hue, hue, W.BLUE) if h % 2 else (hue, hue, hue), tilt=0.1, off=h % 2)
    top = c + u * (24 + 34 * rows + 26) * k
    for h in range(4):
        r = (42, 58, 56, 36)[h] * k
        w.part = part
        hoop(w, top + u * 29 * h * k, u, f, r, 9, 30 * k, 13, (hue, hue, hue) if h % 2 else (hue, W.BLUE, hue), tilt=(-0.3, 0, 0.1, 0.6)[h], off=h % 2)
    for q in (-1, 1):
        g = W.unit(f + s * 0.42 * q)
        w.part = "face"
        w.plate(top + u * 48 * k + g * 64 * k, g, u, (23 * k, 11, 27 * k), W.BLUE)
        w.plate(top + u * (48 + 6 * eyes[1]) * k + g * 74 * k + s * 6 * eyes[0] * k, g, u, (11 * k, 9, 13 * k), hue2)
        w.plate(top + u * 71 * k + g * 62 * k, g, W.unit(s * q + u * 0.35), (8 * k, 12, 30 * k), hue2)
    w.part = "face"
    w.plate(top + u * 26 * k + f * 66 * k, f, u, (13 * k, 20 * k, 20 * k), hue2)
    w.plate(top + u * 6 * k + f * 55 * k, f, s, (9 * k, 12, 34 * k), hue2)
    for a in arms:
        tube(w, [c + (s * x + u * z + f * o) * k for x, z, o in a], 21 * k, (hue, W.BLUE, hue), part, 27)
        x, z, o = a[-1]
        orb(w, c + (s * x + u * z + f * o) * k, u, f, 25 * k, ((hue2,), (hue2,)), "hand", 4, 17)
    return top


def rise(d):
    return R + 12


def rest(w):
    c = P(-90, 0, 10)                                             # the headland, it is a very large head
    for h in range(13):
        t = h / 12
        r = 236 * math.sin(math.pi * (0.13 + 0.80 * t)) ** 0.72
        x = 40 * math.sin(math.pi * t) - 24 * t
        w.part = "head"
        m1 = max(7, round(math.tau * r / 47))
        for m in range(m1):
            a = math.tau * (m + 0.5 * (h % 2)) / m1
            o = F * math.cos(a) + S * math.sin(a)
            p = c + UP * (16 + 33 * h) + o * r + F * x
            if float(np.linalg.norm(p)) < R + 6:
                continue
            w.plate(p, W.unit(o + UP * (1.5 * t - 0.62)), W.unit(np.cross(UP, o)), (34, 17, math.tau * r / m1 * 0.93), C if (m + 2 * h) % 6 else W.BLUE)
    tp = c + UP * 428
    for i in range(26):                                           # grass, with a parting
        a = 2.399 * i
        o = F * math.cos(a) + S * math.sin(a)
        r = 27 * math.sqrt(i + 0.4)
        w.part = "grass"
        w.plate(tp + o * r - UP * (0.0042 * r * r) - F * 12, W.unit(UP + o * 0.004 * r), W.unit(o + S), (40, 26 + 7 * (i % 3), 40), B if i % 4 else W.BLUE)
    def face(y, z):
        return c + F * (262 - 0.0017 * y * y - 0.0011 * (z - 200) ** 2) + S * y + UP * z
    for q in (-1, 1):                                             # it is having a good look for it
        e = face(82 * q, 262)
        orb(w, e, UP, F, 47, ((W.BLUE,), (W.BLUE, W.BLUE, C)), "face", 5, 29)
        g = W.unit(F * 0.85 + S * (0.62 if q > 0 else 0.45) - UP * 0.25)
        w.part = "face"
        w.plate(e + g * 50, g, UP, (30, 13, 34), B)
        w.plate(e + UP * (72 + 9 * q) + F * 10, W.unit(F + UP * 0.3), W.unit(S + UP * 0.28 * q), (17, 20, 88), A)
        hoop(w, c + S * 236 * q + UP * 212 + F * 20, S * q, UP, 33, 8, 26, 17, (C, C, W.BLUE), tilt=0.3)
    for m in range(7):                                            # the nose
        t = m / 6
        r = 28 + 25 * t
        w.part = "nose"
        hoop(w, face(0, 258 - 13 * m) + F * (2 + 21 * m), W.unit(F - UP * 0.42), UP, r, max(6, round(math.tau * r / 31)), 27, 15, (C, C, B) if m % 2 else (C,), tilt=0, off=m % 2)
    nt = face(0, 206) + F * 142
    w.part = "nose"
    for m in range(-1, 2):
        for j in range(-1, 2):
            w.plate(nt + S * 29 * m + UP * (26 * j - 8), W.unit(F - UP * 0.42 + S * 0.2 * m), UP, (28, 14, 25), C)
    lu = W.unit(UP + F * 0.30)                                    # and there it is
    lb = face(0, 236) + F * 112 + S * 14
    for h in range(7):
        w.part = "light"
        hoop(w, lb + lu * (14 + 25 * h), lu, F, 25 - 1.9 * h, 7, 25, 10, (A,) if h % 2 else (W.BLUE,), tilt=0, off=h % 2)
    hoop(w, lb + lu * 186, lu, F, 25, 8, 8, 13, (B,), tilt=0)
    orb(w, lb + lu * 206, lu, F, 15, ((W.BLUE,), (W.BLUE,)), "lamp", 3, 14)
    hoop(w, lb + lu * 234, lu, F, 12, 5, 17, 9, (B,), tilt=0.7)
    for m in range(9):                                            # it goes round, so you can see it from both sides
        for e in (-1, 1):
            w.part = "beam"
            v = W.unit(S * e + F * 0.35 * e + UP * 0.05)
            hoop(w, lb + lu * 206 + v * (40 + 31 * m), v, UP, 7 + 3.1 * m, 5, 11, 6, (W.BLUE, A), tilt=0.1, off=m % 2)
    for m in range(8):                                            # not smiling: it is being told something
        a = math.pi * (m / 7 - 0.5)
        w.part = "face"
        w.plate(face(0, 118) + S * 62 * math.sin(a) + UP * 9 * math.sin(2.2 * a) + F * 6, F, W.unit(S + UP * 0.3 * math.cos(2.2 * a)), (17, 19, 25), B)
    h1 = [c + S * -238 + UP * 60 + F * 60, c + S * -300 + UP * 96 + F * 190, c + S * -150 + UP * 178 + F * 316]     # no, the other one
    tube(w, h1, 30, (C, W.BLUE, C), "arm", 36)
    for m in range(4):
        w.part = "arm"
        w.plate(h1[-1] + S * (30 + 26 * (m == 0)) + UP * (24 - 16 * m) + F * 8, F, S, (15, 19, 74 if m == 0 else 40), C)
    sc = P(330, 236, low(330, 236) + 4)                           # the sea, being kind about it
    su = W.unit(UP + S * 0.12 + F * 0.1)
    sf = W.unit(-F * 0.8 - S * 0.62)
    sf = W.unit(sf - su * float(sf @ su))
    stp = giant(w, sc, su, sf, 0.92, A, B, ([(-62, 236, 10), (-132, 262, 60), (-60, 348, 92)], [(62, 236, 10), (112, 170, 60), (60, 196, 138)]), (0.6, 0.2))
    for m in range(9):
        a = math.pi * (m / 8 - 0.5)
        o = np.cross(su, sf) * math.sin(a) + su * math.cos(a)
        w.part = "foam"
        w.plate(stp + su * 56 + o * 74, W.unit(o + sf * 0.5), W.unit(np.cross(o, sf)), (27, 12, 30), W.BLUE)
        w.plate(stp + su * 56 + o * 96 + sf * 22, W.unit(o + sf), W.unit(np.cross(o, sf)), (18, 11, 28), W.BLUE)
    for i in range(3):                                            # they have all noticed
        d = W.unit(F * math.cos(0.9 + 0.5 * i) * 0.9 - S * 0.75 + UP * (0.10 - 0.25 * i))
        f = turned(d, UP)
        s = np.cross(d, f)
        for h in range(5):
            r = (74, 70, 58, 42, 20)[h]
            w.part = "rock"
            hoop(w, d * (R + 26 + 33 * h), d, f, r, max(5, round(math.tau * r / 33)), 34, 14, (B, B, W.BLUE), tilt=0.2 + 0.14 * h, off=h % 2)
        for q in (-1, 1):
            w.part = "face"
            w.plate(d * (R + 112) + W.unit(f + s * 0.4 * q) * 66, W.unit(f + d * 0.4), d, (22, 14, 26), W.BLUE)
            w.plate(d * (R + 118) + W.unit(f + s * 0.4 * q) * 76, W.unit(f + d * 0.4), d, (11, 9, 12), C)

    def clear(d1, x, z):
        return d1 @ UP > 0.44 or d1 @ F > 0.2 and d1 @ S < -0.4 and d1 @ UP > -0.6

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if d1 @ F > -0.1:
            if k % 5 == 0:                                        # a boat, going round it carefully
                for m in range(4):
                    for q in (-1, 1):
                        w.part = "boat"
                        w.plate(c1 + d1 * 22 + f1 * 26 * (m - 1.5) + s1 * q * (20, 25, 22, 10)[m], W.unit(s1 * q - d1 * 0.4), f1, (27, 9, 27), B)
                for m in range(3):
                    w.plate(c1 + d1 * (48 + 27 * m) - f1 * (3 + 5 * m), s1, f1, (26, 8, 58 - 17 * m), W.BLUE)
            else:
                for m in range(5):
                    w.part = "wave"
                    w.plate(c1 + d1 * (12 + 14 * math.sin(math.pi * m / 4)) + s1 * 31 * (m - 2), W.unit(d1 + f1 * 0.9), s1, (29, 12, 29), W.BLUE if m % 2 else A)
        else:
            d, f, c = d1, f1, c1
            if k % 5 == 0:
                hs(w, c1 + d1 * 2, d1, f1, (W.BLUE, C)[k // 5 % 2], A, 1, 1.0, B)
            else:
                for h, r in ((0, 38), (1, 31), (2, 19)):
                    w.part = "tree"
                    hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
                w.part = "tree"
                w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if d1 @ F > 0 else B if (h // 2) % 2 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "gulls", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "face", "lamp", "light", "foam", "hand", "beam", "nose", "grass", "arm", "giant", "head", "rock", "boat", "wave", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(860, -220, 420), P(40, 30, 220), 104, UP),
    "told": look(P(480, -90, 330), P(60, 20, 240), 106, UP),
    "nose": look(P(300, -150, 330), P(290, 30, 270), 104, UP),
    "sea": look(P(420, -130, 330), P(300, 236, 230), 104, UP),
    "up": look(P(420, 30, 130), P(200, 0, 260), 108, UP),
    "behind": look(P(-460, 330, 430), P(60, 30, 230), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Drizzle", "cytoplasm": ("Seafront", "clumps"), "sky": "Aboutthirtythousand"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zalophus", "Space", 2), ("Haliclystus", "Time", 4), ("WhaleShark", "Mass", 2), ("CoconutCrab", "Charge", 4), ("Cowfish", "Space", 4))]
HIVES = []
