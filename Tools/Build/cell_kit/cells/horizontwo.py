"""The edge of the map, where they have run out of paper.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "horizontwo"
SEED = 5616
NAME = "It Carries On, on the Back"
DESCRIPTION = "He was doing ever so well. Then he got to the edge. There's half a hill, and there's a village with no other side, and you've to turn over."
ORIGIN = {
    "maker": "whoever was doing the map",
    "today": "half a hill, and then the table",
    "needs": "you to turn over",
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


def look_out(w, c, u, f, r, k, hue, brow=0.35, glance=(0.0, 0.0)):
    """two eyes and a pair of eyebrows, on something round"""
    s = np.cross(u, f)
    for q in (-1, 1):
        g = W.unit(f + s * 0.40 * q)
        w.part = "face"
        w.plate(c + g * r, g, u, (29 * k, 13, 32 * k), W.BLUE)
        w.plate(c + g * (r + 12) + s * 6 * glance[0] * k + u * 6 * glance[1] * k, g, u, (12 * k, 10, 14 * k), hue)
        w.plate(c + g * (r - 2) + u * 29 * k, g, W.unit(s * q + u * brow), (10 * k, 14, 37 * k), hue)


def rise(d):
    return R + 12


def rest(w):
    def rod(a, b0, wide, hue, part, step=40):
        v = b0 - a
        n = max(1, round(float(np.linalg.norm(v)) / step))
        for e in range(n):
            w.part = part
            w.plate(a + v * (e + 0.5) / n, W.unit(np.cross(v, F * 0.4 + S * 0.3 + UP * 0.31)), W.unit(v), (wide, wide, float(np.linalg.norm(v)) / n * 0.95), hue[e % len(hue)])

    def limb(a, b0, r0, r1, n, cols, part):
        ax = W.unit(b0 - a)
        for h in range(n):
            g = (h + 0.5) / n
            r = r0 * (1 - g) + r1 * g
            w.part = part
            hoop(w, a * (1 - g) + b0 * g, ax, S if abs(float(ax @ S)) < 0.9 else F, r, max(6, round(math.tau * r / 38)), float(np.linalg.norm(b0 - a)) / n * 0.95, 16, cols if h % 4 else (cols[-1],) * 2, off=h % 2)

    def hill(c, u, f, k, hue, part="queue", sm=1, eye=None):
        for h in range(5):
            r = (44, 43, 37, 28, 15)[h] * k
            w.part = part
            hoop(w, c + u * (12 + 24 * h) * k, u, f, r, max(5, round(r / 5.4 / k)), 25 * k, 14, (hue, hue, W.BLUE), tilt=0.08 + 0.13 * h, off=h % 2)
        for q in (-1, 1):
            w.part = "eye"
            w.plate(c + (f * 46 + np.cross(u, f) * 15 * q + u * 62) * k, f, u, (13 * k, 12, (17 if sm else 7) * k), (A if hue != A else C) if eye is None else eye)

    gold = math.pi * (3 - math.sqrt(5))
    clear_of = lambda p, r: all(np.linalg.norm(p - np.asarray(q["pos"])) > r for q in SHOTS.values())
    AX = W.unit(UP * 0.98 + S * 0.03)                             # he was doing ever so WELL
    f = W.unit(F - AX * (F @ AX))
    s = np.cross(AX, f)
    ED = 0.10                                                     # then he got to the EDGE
    def sheet(x, y):                                              # x round it, y from the edge back
        lat = y
        o1 = f * math.sin(ED - lat) + (AX * math.cos(x) + s * math.sin(x)) * math.cos(ED - lat)
        lift = 40 + 190 * max(0.0, 1 - lat / 0.42) ** 2           # it's CURLING up
        return o1 * (rise(o1) + lift), o1
    NX, NY = 48, 17
    for i in range(NX):
        for j in range(NY):
            x = -1.95 + 3.90 * (i + 0.5) / NX
            y = 0.02 + 1.20 * (j + 0.5) / NY
            p, d = sheet(x, y)
            px, _ = sheet(x + 0.01, y)
            py, _ = sheet(x, y + 0.01)
            gx, gy = (px - p) / 0.01, (py - p) / 0.01
            if not clear_of(p, 78):
                continue
            n1 = W.unit(np.cross(gx, gy))
            n1 = n1 if n1 @ d > 0 else -n1
            riv = abs(x - 0.55 - 0.22 * math.sin(7 * y)) < 0.055
            rd = abs(x + 0.40 - 0.16 * math.sin(5 * y + 1)) < 0.05
            grid = i % 8 == 0 or j % 6 == 5
            w.part = "paper"
            w.plate(p, n1, W.unit(gx), (np.linalg.norm(gy) * 1.20 / NY * 0.98, 13, np.linalg.norm(gx) * 3.90 / NX * 0.98), A if riv else (C if rd else (W.BLUE if grid or j == 0 else B)))
    for (x, y, k) in ((-1.35, 0.30, 0), (-0.95, 0.62, 1), (-0.05, 0.26, 2), (1.05, 0.34, 0), (0.95, 0.80, 1), (1.5, 0.62, 2), (-1.6, 0.86, 2), (0.05, 0.86, 0), (-0.62, 0.98, 2)):
        p, d = sheet(x, y)
        fw = W.unit(f - d * (f @ d))
        r = np.cross(d, fw)
        if not clear_of(p + d * 60, 116):
            continue
        if k == 0:                                                # there's HALF a hill
            for i in range(5):
                R0 = 128 - 24 * i
                n = max(4, int(math.pi * R0 / 46))
                for q in range(n):
                    a = math.pi / 2 + math.pi * (q + 0.5) / n
                    o1 = fw * math.cos(a) + r * math.sin(a)
                    w.part = "hill"
                    w.plate(p + o1 * R0 + d * (22 + 34 * i), W.unit(o1 + d * 0.8), np.cross(d, o1), (44, 14, math.pi * R0 / n - 1), A if i % 2 else W.BLUE)
        elif k == 1:                                              # and a VILLAGE with no other side
            for q in range(4):
                c = p + r * (64 * q - 96)
                for h in range(2):
                    w.part = "village"
                    w.plate(c + d * (24 + 38 * h), fw, r, (37, 14, 56), (C, A)[q % 2])
                    w.plate(c + d * (24 + 38 * h) - r * 29 - fw * 28, r, fw, (37, 12, 42), (C, A)[q % 2])
                w.plate(c + d * 96 - fw * 24, W.unit(d - fw * 0.7), r, (62, 12, 62), W.BLUE)
        else:
            for q in range(3):
                for h in range(3):
                    w.part = "tree1"
                    hoop(w, p + r * (62 * q - 62) - fw * 20 * (q % 2) + d * (20 + 32 * h), d, fw, 33 - 10 * h, 7 - h, 30, 12, (A,), tilt=0.45)
    PT = W.unit(f * 0.40 + AX * 0.86 - s * 0.32)                  # that's his PENCIL. it's gone off the end
    tip = PT * (rise(PT) + 210)
    g = W.unit(PT * 0.80 + f * 0.36 - s * 0.36 + AX * 0.12)
    u1 = turned(g, AX)
    for h in range(3):
        w.part = "pencil"
        hoop(w, tip + g * (18 + 32 * h), g, u1, 9 + 15 * h, 6, 31, 12, (A if h == 0 else W.BLUE,), tilt=0.45)
    for h in range(7):
        c = tip + g * (118 + 48 * h)
        if np.linalg.norm(c) > 1110:
            break
        hoop(w, c, g, u1, 42, 6, 47, 18, (C if h < 5 else (W.BLUE if h == 5 else B),))
    hc = tip + g * 150
    for q in range(4):
        w.part = "hand"
        o1 = u1 * math.cos(0.75 * q - 1.0) + np.cross(g, u1) * math.sin(0.75 * q - 1.0)
        for h in range(2):
            w.plate(hc + o1 * (62 + 2 * h) + g * (26 * q - 30) - np.cross(g, o1) * (20 - 44 * h), o1, np.cross(g, o1), (29, 25, 43), A)
    for i in range(13):                                           # that's just the TABLE
        lat = -0.14 - 1.25 * (i + 0.5) / 13
        n = max(5, int(math.tau * 520 * math.cos(lat) / 64))
        for q in range(n):
            a = math.tau * (q + 0.5 * (i % 2)) / n
            d = -f * math.sin(lat) * 1 + (AX * math.cos(a) + s * math.sin(a)) * math.cos(lat)
            w.part = "table"
            if clear_of(d * 520, 80):
                w.plate(d * (rise(d) + 14), d, np.cross(f, d), (1.25 * 500 / 13 * 0.98, 12, math.tau * 500 * math.cos(lat) / n - 1), C if i % 3 else W.BLUE)
    for (x, y, k) in ((0.62, 0.42, 0), (-0.5, 0.62, 1), (1.9, 0.50, 2), (3.3, 0.62, 0), (-1.8, 0.40, 1)):
        d = W.unit(f * math.cos(y * 1.6) + (AX * math.cos(x) + s * math.sin(x)) * math.sin(y * 1.6))
        t1 = turned(d, AX)
        r1 = np.cross(d, t1)
        p = d * (rise(d) + 24)
        if not clear_of(p + d * 50, 118):
            continue
        if k == 0:                                                # there's a cup of TEA been put on Norway
            w.part = "cup"
            for h in range(3):
                hoop(w, p + d * (26 + 40 * h), d, t1, 54 + 9 * h, 10, 39, 14, (B if h % 2 else W.BLUE,))
            for q in range(5):
                a = -1.2 + 0.6 * q
                w.plate(p + d * (64 + 34 * math.sin(a)) + t1 * (78 + 30 * math.cos(a)), r1, W.unit(d * math.cos(a) - t1 * math.sin(a)), (15, 15, 22), B)
        elif k == 1:                                              # and his GLASSES
            for e in (-1, 1):
                w.part = "cup"
                hoop(w, p + d * 40 + r1 * 58 * e, W.unit(t1 + d * 0.25), d, 46, 10, 15, 13, (B,))
                w.plate(p + d * 44 + r1 * 108 * e - t1 * 60, r1, t1, (13, 11, 122), B)
            w.plate(p + d * 48, t1, r1, (13, 11, 22), B)
        else:                                                     # a RUBBER. it's been busy
            w.part = "cup"
            for h in range(2):
                w.plate(p + t1 * (46 * h - 23) + d * 26, d, t1, (72, 52, 45), W.BLUE if h else B)
    for m in range(26):                                           # they're all stood at the edge LOOKING
        x = -1.85 + 3.70 * (m + 0.5) / 26
        p, d = sheet(x, 0.10 + 0.05 * (m % 2))
        if clear_of(p + d * 50, 96) and d @ PT < 0.97:
            person(w, p + d * 12, d, W.unit(f - d * (f @ d)), (A, C)[m % 2], W.BLUE, (2.0, 0.4) if m % 3 == 0 else (0.4, 0.4), 0.9)
    for m in range(80):                                           # it carries ON, on the back
        a = gold * m
        z = 0.42 + 0.54 * (m + 0.5) / 80
        d = -f * z + (AX * math.cos(a) + s * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ AX > 0.55 or not clear_of(d * 560, 112):
            continue
        t1 = turned(d, AX)
        if d @ AX > 0.05:
            continue
        if m % 2:
            w.part = "hall"
            hs(w, d * (rise(d) + 5), d, t1, (A, C)[m // 2 % 2], (C, A)[m // 2 % 2], 1 + m // 4 % 2, 1.1)
        else:
            for h in range(3):
                w.part = "tree1"
                hoop(w, d * (rise(d) + 44 + 34 * h), d, t1, 46 - 14 * h, 8 - h, 32, 14, (A,), tilt=0.45)

    def clear(d1, x, z):
        return True

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 5 < 2:
            hs(w, c1 + d1 * 2, d1, f1, (W.BLUE, B, A)[k // 2 % 3], (C, C, B)[k // 2 % 3], 1 + k // 2 % 2, 1.05, C)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 100, clear, put)
    ground(w, rise, 48, lambda d1, i, h: ("land", (B, W.BLUE, A, W.BLUE)[(i + int(3 * math.sin(h * 0.5))) // 2 % 4], (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "folk", "pencil", "hand", "cup", "village", "hill", "tree1", "paper", "table", "hall", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core", "core")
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
    "whole": look(-F * 620 + UP * 830 + S * 210, F * 230 + UP * 560, 108, UP),
    "edge": look(F * 760 + UP * 760 + S * 330, F * 120 + UP * 600 - S * 60, 104, UP),
    "up": look(-F * 330 - S * 60 + UP * 470, UP * 900 + F * 60, 112, F),
    "east": look(S * 512 + UP * 284 + F * 10, S * 560 + F * 660 + UP * 60, 110, UP),
    "table": look(F * 860 - UP * 130 + S * 420, F * 400 + UP * 130, 110, UP),
    "under": look(-F * 420 - UP * 460 - S * 160, F * 300 - UP * 660, 110, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Labyrinths", "cytoplasm": ("Workbench", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
