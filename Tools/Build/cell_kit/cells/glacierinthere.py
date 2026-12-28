"""A volcano queueing to use the bathroom with a towel over its arm
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "glacierinthere"
SEED = 4956
NAME = "There Is a Glacier In There"
DESCRIPTION = "The volcano has got to be at work by eight. It has been knocking since six. There is a glacier in there, says the hill on the stairs, he will be ages."
ORIGIN = {
    "maker": "a landing, with one door",
    "today": "a volcano, up since six",
    "needs": "a glacier, singing",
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
    X0 = -70                                                      # the wall, with a door in it
    for i in range(-8, 9):
        for h in range(13):
            y, z = 40 * i, 20 + 38 * h
            if z < low(abs(X0), min(300, abs(y))) - (0 if abs(y) < 300 else 40) + 8:
                continue
            door = abs(y - 60) < 82 and z < 372
            if door:
                continue
            w.part = "wall"
            w.plate(P(X0, y, z), F, UP, (38, 17, 36), (C if (i // 2 + h) % 2 else B) if (i + 3 * h) % 7 else W.BLUE)
    for h in range(9):                                            # shut
        for m in range(4):
            y, z = 60 + 37 * (m - 1.5), 28 + 38 * h
            if h == 8 and m in (1, 2):
                w.part = "glass"
                w.plate(P(X0, y, z), F, UP, (30, 6, 28), W.BLUE)
                continue
            w.part = "door"
            w.plate(P(X0 + (5 if h % 4 == 0 or m in (0, 3) else -4), y, z), F, UP, (35, 15, 36), A if (m + h) % 5 else W.BLUE)
    for h in range(10):
        for e in (-1, 1):
            w.part = "frame"
            w.plate(P(X0 + 14, 60 + 90 * e, 22 + 38 * h), F, UP, (21, 20, 36), W.BLUE)
    for m in range(5):
        w.part = "frame"
        w.plate(P(X0 + 14, 60 + 41 * (m - 2), 386), F, S, (21, 20, 39), W.BLUE)
    orb(w, P(X0 + 30, 112, 186), F, UP, 13, ((C,), (C,)), "knob", 3, 13)
    for m in range(9):                                            # that is him, singing
        q = P(X0 - 10 + 13 * m, 60 + 26 * math.sin(1.3 * m), 420 + 27 * m)
        w.part = "tune"
        if m % 3 == 2:
            w.plate(q, F, UP, (8, 8, 42), A)
            w.plate(q - UP * 21 - S * 10, F, S, (17, 11, 24), A)
        else:
            hoop(w, q, UP, F, 13 + 2.4 * m, 6, 16, 9, (W.BLUE, A), tilt=0.4)
    c = P(-262, 60, low(262, 60))
    for h in range(8):                                            # behind it: he has used all the hot
        r = (112, 118, 116, 106, 90, 72, 52, 26)[h]
        w.part = "glacier"
        hoop(w, c + UP * (30 + 37 * h), UP, F, r, max(6, round(math.tau * r / 40)), 38, 15, (W.BLUE, W.BLUE, A) if h % 2 else (W.BLUE, A, W.BLUE), tilt=0.2, off=h % 2)
    for q in (-1, 1):
        w.part = "face"
        w.plate(c + UP * 226 - F * 88 + S * 36 * q, -F, UP, (26, 14, 12), B)          # eyes shut, for the high part
        w.plate(c + UP * 262 - F * 74 + S * 38 * q, -F, W.unit(S * q + UP * 0.4), (10, 14, 36), B)
    hoop(w, c + UP * 172 - F * 112, -F, UP, 23, 8, 19, 14, (C,), tilt=0)
    for m in range(8):                                            # with a brush
        w.part = "tune"
        w.plate(c + UP * (160 + 27 * m) - F * 128 + S * (112 - 6 * m), S, UP, (13, 13, 26), C)
    for m in range(9):
        o = S * math.cos(2.4 * m) + F * math.sin(2.4 * m)
        w.plate(c + UP * 372 - F * 128 + S * 66 + o * 15, W.unit(o), UP, (9, 9, 34), B)
    bt = P(-262, 60, low(262, 60) + 10)                           # the bath
    for h in range(2):
        w.part = "bath"
        hoop(w, bt + UP * (20 + 38 * h), UP, F, 156 + 9 * h, 24, 38, 13, (C, C, W.BLUE) if h else (C,), tilt=-0.2, off=h % 2)
    for m in range(1, 17, 2):
        a = 2.399 * m
        orb(w, bt + UP * 92 + (F * math.cos(a) + S * math.sin(a)) * (126 + 7 * (m % 4)), UP, F, 15 + 3 * (m % 3), ((W.BLUE,), (W.BLUE,)), "suds", 3, 15)
    v0 = P(132, -4, low(132, 4) + 8)                              # and that is who is waiting
    vf = W.unit(-F * 0.62 - S * 0.78)
    u = UP
    s = np.cross(u, vf)
    for h in range(10):
        r = (142, 130, 117, 104, 92, 81, 71, 62, 55, 51)[h]
        w.part = "volcano"
        hoop(w, v0 + u * (24 + 33 * h), u, vf, r, max(8, round(math.tau * r / 38)), 36, 15, (B, B, C) if h % 2 else (B, B, B, W.BLUE), tilt=0.3, off=h % 2)
    w.part = "lava"
    hoop(w, v0 + u * 350, u, vf, 52, 10, 20, 24, (C,), tilt=0)
    for m in range(13):                                           # it is trying not to
        a = 2.399 * m
        o = vf * math.cos(a) + s * math.sin(a)
        w.part = "lava"
        w.plate(v0 + u * (372 + 17 * m) + o * (15 + 4.6 * m), W.unit(o), W.unit(u + o * 0.4), (17, 15, 25), C if m % 3 else W.BLUE)
    for m in range(5):
        for a in (0.9, -1.1, 2.6):
            o = vf * math.cos(a) + s * math.sin(a)
            w.part = "lava"
            w.plate(v0 + u * (326 - 31 * m) + o * (70 + 10.5 * m), W.unit(o + u * 0.3), u, (21 - 2 * m, 13, 30), C)
    for q in (-1, 1):
        g = W.unit(vf + s * 0.36 * q)
        w.part = "face"
        w.plate(v0 + u * 238 + g * 92, W.unit(g + u * 0.3), u, (31, 14, 33), W.BLUE)
        w.plate(v0 + u * 236 + g * 103 - s * 4, W.unit(g + u * 0.3), u, (13, 10, 15), A)
        w.plate(v0 + u * 266 + g * 88, W.unit(g + u * 0.3), W.unit(s * q + u * 0.6), (11, 16, 44), C)
    w.part = "face"
    w.plate(v0 + u * 172 + vf * 122, W.unit(vf + u * 0.3), s, (12, 15, 56), C)
    arm = [v0 + u * 236 + s * 82, v0 + u * 206 + s * 156 + vf * 40, v0 + u * 168 + s * 112 + vf * 128]     # a towel, over that one
    tube(w, arm, 21, (B, W.BLUE), "arm", 28)
    for h in range(4):
        for j in range(3):
            w.part = "towel"
            w.plate(v0 + s * (158 + 8 * (h % 2)) + vf * (44 + 31 * (j - 1)) + u * (196 - 31 * h), s, u, (30, 9, 30), A if h % 2 else W.BLUE)
    arm = [v0 + u * 236 - s * 82, v0 + u * 262 - s * 150 + vf * 60, v0 + u * 288 - s * 110 + vf * 172]       # and it is knocking with that one
    tube(w, arm, 21, (B, W.BLUE), "arm", 28)
    orb(w, arm[-1], u, vf, 24, ((B,), (B,)), "arm", 4, 16)
    for q in (-1, 1):                                             # slippers
        for m in range(3):
            w.part = "towel"
            w.plate(v0 + vf * (150 + 23 * m) + s * 58 * q + u * 12, W.unit(u + vf * 0.2 * m), vf, (48 - 6 * m, 20, 26), A)
    N = 9
    for i in range(N):                                            # everybody else is on the stairs
        t = 0.66 + 0.15 * i
        for j in range(5):
            p, d, f, s1 = at_(t, 47 * (j - 2), 30)
            w.part = "stair"
            w.plate(p + d * 12, d, s1, (56, 17, 45), C if i % 2 else B)
            w.plate(p - d * 8 + f * 31, f, s1, (31, 11, 45), W.BLUE)
        for e in (-1, 1):
            p, d, f, s1 = at_(t, 128 * e, 30)
            w.part = "frame"
            w.plate(p + d * 48, s1, d, (10, 10, 82), W.BLUE)
            w.plate(p + d * 94, d, f, (17, 14, 72), A)
        if i % 2 and i < 8:                                       # hills, with a sponge each
            p, d, f, s1 = at_(t, -46 if i % 4 == 1 else 46, 54)
            for h in range(4):
                r = (46, 45, 37, 21)[h]
                w.part = "hill"
                hoop(w, p + d * (16 + 29 * h), d, f, r, max(5, round(math.tau * r / 29)), 30, 13, ((A, A, W.BLUE), (C, C, W.BLUE))[i // 2 % 2], tilt=(-0.1, 0.1, 0.35, 0.8)[h], off=h % 2)
            for q in (-1, 1):
                w.part = "face"
                w.plate(p + d * 78 - f * 42 + s1 * 15 * q, -f, d, (16, 13, 19), W.BLUE)
                w.plate(p + d * 78 - f * 50 + s1 * 15 * q, -f, d, (8, 9, 9), B)
            w.part = "towel"
            w.plate(p + d * 58 - f * 40 + s1 * 41, W.unit(s1 - f), d, (30, 9, 45), W.BLUE)

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        return d1 @ UP > 0.40 or 0 < t < 2.05 and abs(float(d1 @ S)) * R < 170

    def put(k, d1, x, z):                                         # the wallpaper goes all the way round
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        s1 = np.cross(d1, f1)
        c1 = d1 * rise(d1)
        if k % 3 == 0:                                            # a duck
            for m in range(3):
                w.part = "duck"
                hoop(w, c1 + d1 * 22 + f1 * 21 * (m - 1), f1, d1, (17, 25, 17)[m], 6, 21, 10, (C,), tilt=0.2 * (1 - m), off=m % 2)
            orb(w, c1 + d1 * 58 + f1 * 22, d1, f1, 17, ((C,), (C,)), "duck", 3, 16)
            w.part = "duck"
            w.plate(c1 + d1 * 56 + f1 * 43, d1, f1, (15, 7, 19), B)
        elif k % 3 == 1:                                          # a sponge, on a rope
            for m in range(4):
                a = 2.399 * m
                w.part = "suds"
                w.plate(c1 + d1 * (17 + 17 * m) + (f1 * math.cos(a) + s1 * math.sin(a)) * 13, d1, f1, (36, 17, 36), A if m % 2 else W.BLUE)
        else:                                                     # and a bottle of something
            for m in range(4):
                w.part = "bottle"
                hoop(w, c1 + d1 * (15 + 25 * m), d1, f1, (27, 27, 24, 11)[m], (7, 7, 7, 4)[m], 25, 11, (B, B, W.BLUE) if m % 2 else (B,), tilt=(0, 0, 0.3, 0)[m], off=m % 2)
            w.plate(c1 + d1 * 118, d1, f1, (22, 15, 22), C)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A, B, C)[(i // 2 + h // 2) % 3] if (i + 2 * h) % 7 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "duck", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "face", "knob", "glass", "tune", "lava", "arm", "towel", "suds", "duck", "bottle", "hill", "door", "frame", "volcano", "glacier", "bath", "stair", "wall", "land", "core", "core")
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
    "whole": look(P(700, -480, 470), P(20, 20, 190), 104, UP),
    "knock": look(P(330, -290, 330), P(40, 10, 230), 106, UP),
    "inside": look(P(-560, -100, 330), P(-230, 60, 200), 106, UP),
    "stairs": look(at_(1.75, 60, 230)[0], at_(0.85, 0, 110)[0], 106, UP),
    "crater": look(P(200, 150, 560), P(120, 0, 330), 104, F),
    "over": look(P(-120, 330, 560), P(-100, 40, 200), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Neverputmuchin", "cytoplasm": ("Puddle", "streams"), "sky": "Pencil"}
FLORA = [
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Space", 2), ("Elasmotherium", "Charge", 2), ("Walrus", "Mass", 1), ("Mammuthus", "Time", 2), ("Triceratops", "Mass", 2))]
HIVES = []
