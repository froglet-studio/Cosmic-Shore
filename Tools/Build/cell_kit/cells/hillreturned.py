"""A quarry handing its hill back a barrow at a time
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillreturned"
SEED = 4947
NAME = "You Said Thursday"
DESCRIPTION = "The quarry only borrowed the hill. It is bringing it back now, a barrow at a time, and some of it is the wrong way up. You said Thursday, says the hill."
ORIGIN = {
    "maker": "a quarry, that borrowed it",
    "today": "a hill, in bits",
    "needs": "quite a lot of barrows",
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


def tree(w, p, u, f, k, hue):
    s = np.cross(u, f)
    w.part = "trunk"
    w.plate(p + u * 20 * k, f, u, (11 * k, 11 * k, 38 * k), W.BLUE)
    for h in range(3):
        w.part = "tree"
        hoop(w, p + u * (52 + 22 * h) * k, u, f, (27, 25, 13)[h] * k, max(4, 7 - h), 25 * k, 10 * k, (hue, hue, W.BLUE) if h else (hue,), tilt=(-0.2, 0.25, 0.8)[h], off=h % 2)


def rest(w):
    a = 0.62                                                      # this end is the hill, nearly
    u = W.unit(UP * math.cos(a) + F * math.sin(a))
    f = W.unit((F * math.cos(a) - UP * math.sin(a)) * 0.35 - S * 0.94)      # it is facing you
    f = W.unit(f - u * float(f @ u))
    s = np.cross(u, f)
    c = u * (R + 12)
    n = 11
    for h in range(n):
        t = h / (n - 1)
        r = 204 * (1 - t ** 1.9) + 26
        m1 = max(6, round(math.tau * r / 46))
        for m in range(m1):
            if h > 6 and (m + 3 * h) % 7 in (2, 3) or h > 8 and m % 3 == 0:      # those have not come yet
                continue
            aa = math.tau * (m + 0.5 * (h % 2)) / m1
            o = f * math.cos(aa) + s * math.sin(aa)
            w.part = "hill"
            bad = (5 * m + 3 * h) % 11 == 0                       # that is not where that goes
            w.plate(c + u * (24 + 35 * h) + o * (r + (12 if bad else 0)), W.unit(o + u * (0.2 + 0.7 * t)), W.unit(u + np.cross(o, u) * (0.5 if bad else 0)), (math.tau * r / m1 * 0.9, 18, 34), C if bad else B if (m + h) % 6 else W.BLUE)
    for i, (aa, h, ok) in enumerate(((0.9, 3, 1), (2.0, 5, 0), (2.9, 2, 1), (3.9, 6, 0), (4.9, 3, 0), (5.5, 7, 1), (1.4, 8, 1))):      # some of it is the wrong way up
        o = f * math.cos(aa) + s * math.sin(aa)
        r = 204 * (1 - (h / 10) ** 1.9) + 40
        tree(w, c + u * (30 + 35 * h) + o * (r + (0 if ok else 14)), W.unit(o * 0.7 + u) if ok else W.unit(o * 0.7 - u), W.unit(np.cross(o, u)), 1.25, A)
    for q in (-1, 1):                                             # and it is not at all pleased
        g = W.unit(f + s * 0.26 * q + u * 0.25)
        p = c + u * 232 + W.unit(f + s * 0.26 * q) * 190
        w.part = "face"
        w.plate(p, g, u, (41, 15, 38), W.BLUE)
        w.plate(p + g * 11 - u * 2 - s * 6, g, u, (17, 10, 20), C)
        w.plate(p + u * 31 - s * 3 * q, g, W.unit(s * q + u * 0.55), (13, 17, 60), A)
        arm = [c + u * 170 + s * 176 * q + f * 70, c + u * 116 + s * 156 * q + f * 172, c + u * (112 + 22 * q) - s * 62 * q + f * 222]     # it has folded them
        tube(w, arm, 25, (B, B, C), "arm", 34)
        orb(w, arm[-1], u, f, 27, ((C,), (C,)), "arm", 4, 18)
    w.part = "face"
    w.plate(c + u * 186 + f * 205, W.unit(f + u * 0.25), u, (24, 28, 32), C)
    for q in (-1, 0, 1):
        w.plate(c + u * (156 - 9 * abs(q)) + f * 214 + s * 25 * q, W.unit(f + u * 0.2), W.unit(s - u * 0.5 * q), (10, 13, 27), A)
    ft = c + f * 254 + s * 60 + u * 12                            # that is its foot, tapping
    for m in range(4):
        w.part = "boot"
        w.plate(ft + f * 24 * (m - 1) + u * (10 + 9 * m), W.unit(u - f * 0.4), f, (52 - 5 * m, 22, 26), C)
    a = -0.86                                                     # and that end is the quarry
    v = W.unit(UP * math.cos(a) + F * math.sin(a))
    e = W.unit(-S - v * float(-S @ v))
    e2 = np.cross(v, e)
    cq = v * (R + 12)
    for h in range(7):                                            # it goes down in steps
        r = 104 + 25 * h
        m1 = round(math.tau * r / 50)
        for m in range(m1):
            aa = math.tau * (m + 0.5 * (h % 2)) / m1
            if math.cos(aa) > 0.93:                         # a way in
                continue
            o = e * math.cos(aa) + e2 * math.sin(aa)
            p = v * (14 + 27 * h)
            w.part = "step"
            w.plate(cq + p + o * r, v, o, (math.tau * r / m1 * 0.94, 15, 24), C if (m + h) % 6 else W.BLUE)
            w.plate(cq + p + v * 14 + o * (r + 12), -o, v, (math.tau * r / m1 * 0.94, 11, 26), W.BLUE if (m + 2 * h) % 4 == 0 else (A if h % 3 == 1 else C))
    for h in range(8):
        r = 282 - 6 * h
        m1 = round(math.tau * r / 52)
        for m in range(m1):
            aa = math.tau * (m + 0.5 * (h % 2)) / m1
            if math.cos(aa) > 0.95:
                continue
            o = e * math.cos(aa) + e2 * math.sin(aa)
            p = cq + v * (182 - 34 * h) + o * r
            if float(np.linalg.norm(p)) < R + 16:
                continue
            w.part = "wall"
            w.plate(p, o, v, (50, 14, 32), B if (m + h) % 5 else W.BLUE)
    for q in (-1, 1):                                             # it is ever so sorry
        o = W.unit(-e + e2 * 0.42 * q)
        p = cq + v * 212 + o * 262
        w.part = "face"
        orb(w, p + v * 24, v, e, 34, ((W.BLUE,), (W.BLUE, W.BLUE, C)), "face", 5, 21)
        w.part = "face"
        w.plate(p + v * 28 + W.unit(e - v * 0.3) * 36, W.unit(e - v * 0.3), v, (22, 11, 24), B)
        w.plate(p + v * 70, v, W.unit(e2 * q - v * 0.6), (15, 11, 54), A)
    crane = cq + e2 * 210 + v * 190                               # it had one of these, for the lifting
    for m in range(7):
        w.part = "crane"
        w.plate(crane + v * (22 + 34 * m), e, v, (17, 17, 33), A if m % 2 else W.BLUE)
    for m in range(9):
        q = crane + v * 256 - e2 * 30 * (m - 2)
        w.plate(q, v, e2, (15, 15, 29), A if m % 2 else W.BLUE)
    for m in range(4):
        w.plate(crane + v * (232 - 34 * m) - e2 * 172, e, v, (6, 6, 32), W.BLUE)
    w.part = "load"
    w.plate(crane + v * 92 - e2 * 172, v, W.unit(e + e2), (52, 36, 52), B)
    N = 17
    for i in range(N):                                            # here it all comes
        t = -0.46 + 0.86 * i / (N - 1)
        full = i % 2 == 0
        p, d, f1, s1 = at_(t, 40 if full else -46, 12)
        g = f1 if full else -f1
        sg = np.cross(d, g)
        w.part = "barrow"
        w.plate(p + d * 40 + g * 34, d, g, (39, 9, 52), A)
        for q in (-1, 1):
            w.plate(p + d * 54 + g * 34 + sg * 23 * q, W.unit(sg * q + d * 0.4), g, (24, 8, 52), A if i % 3 else W.BLUE)
            w.plate(p + d * 42 - g * 6 + sg * 17 * q, d, g, (6, 6, 34), W.BLUE)
        hoop(w, p + d * 18 + g * 64, sg, d, 14, 6, 14, 9, (W.BLUE,), tilt=0)
        if full:
            if i % 4 == 0:
                tree(w, p + d * 60 + g * 34, W.unit(d + sg * 0.5), g, 0.8, B)
            else:
                for m in range(3):
                    w.part = "load"
                    w.plate(p + d * (62 + 17 * m) + g * (34 + 5 * m), W.unit(d + g * 0.3 * (m - 1)), W.unit(g + sg * (m - 1)), (34 - 6 * m, 16, 38 - 8 * m), B)
        w.part = "folk"
        person(w, p - g * 34, d, g, (C, W.BLUE, B)[i % 3], (B, C, A)[i % 3], (0.9, 0.9), 1.0)

    def clear(d1, x, z):
        return d1 @ u > 0.80 or d1 @ v > 0.74 or abs(float(d1 @ S)) < 0.24 and d1 @ UP > 0.3

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 7 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, C)[k // 7 % 3], (C, B, B)[k // 7 % 3], 1, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if d1 @ F < -0.2 else A if (h // 2) % 2 else B) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "bucket", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cog")
    land.first(w, "face", "boot", "trunk", "tree", "arm", "load", "barrow", "folk", "crane", "hill", "step", "wall", "window", "door", "house", "roof", "land", "core", "core")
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
    "whole": look(P(40, -860, 420), P(40, 0, 60), 104, UP),
    "hill": look(P(250, -400, 270), P(290, 0, 110), 106, UP),
    "quarry": look(P(-420, -330, 240), P(-400, 40, -30), 108, W.unit(UP - F * 0.8)),
    "barrows": look(at_(-0.30, -120, 210)[0], at_(0.30, 40, 40)[0], 108, UP),
    "sorry": look(at_(-0.70, -330, 330)[0], at_(-0.95, 190, 130)[0], 104, UP),
    "over": look(P(0, -30, 640), P(20, 0, 60), 108, F),
}
PARTS = {"nucleus": "Peel", "membrane": "Rails", "cytoplasm": ("Dig", "even"), "sky": "Firstprizeagain"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Styracosaurus", "Time", 2), ("Rupicola", "Charge", 4), ("Pachycephalosaurus", "Space", 2), ("Dimetrodon", "Mass", 2), ("Tyrannosaurus", "Time", 2))]
HIVES = []
