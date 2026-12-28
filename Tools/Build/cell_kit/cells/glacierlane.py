"""a glacier in the slow lane with everybody behind it
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "glacierlane"
SEED = 5881
NAME = "It Is Doing the Limit"
DESCRIPTION = "A glacier is out for a drive and there are nine miles of people behind it. It is doing the limit. It has got its hat on and there is a tin of sweets. It has had its indicator on since the Bronze Age."
ORIGIN = {
    "maker": "itself, it likes to get out on a Sunday",
    "today": "doing the limit, thank you very much",
    "needs": "a lay-by, if it sees one it likes",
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
    AX = W.unit(UP * 0.98 + S * 0.03)
    f = W.unit(F - AX * (F @ AX))
    s = np.cross(AX, f)
    def dr(th, a):
        return AX * math.cos(th) + (f * math.cos(a) + s * math.sin(a)) * math.sin(th)
    def guy(b0, d, g, H, R0, hue, prt, top=0.16, k9=9):           # a hill with a FRONT
        r = W.unit(np.cross(g, d))
        for h in range(k9):
            t = (h + 0.5) / k9
            R1 = R0 * (1 - (1 - top) * t ** 2.2)
            n = max(6, int(math.tau * R1 / 42))
            for i in range(n):
                a = math.tau * (i + 0.5 * (h % 2)) / n
                o1 = g * math.cos(a) + r * math.sin(a)
                c = b0 + d * H * t + o1 * R1
                if np.linalg.norm(c) < 1115:
                    w.part = prt
                    w.plate(c, W.unit(o1 + d * 1.0 * t), np.cross(d, o1), (H / k9 * (1 + 0.25 * t) - 1, 17, math.tau * R1 / n - 1), W.BLUE if (i * 5 + h * 3) % 23 == 0 else hue)
        return r
    d = AX
    r = W.unit(np.cross(f, d))
    ax9 = f                                                       # the road goes round the way that you're LOOKING
    at = lambda th, h, y=0.0: W.unit(d * math.cos(th) + r * math.sin(th) + f * y / 450.0) * (rise(W.unit(d * math.cos(th) + r * math.sin(th) + f * y / 450.0)) + h)
    N9 = 64
    for k in range(N9):
        th = math.tau * (k + 0.5) / N9
        u1 = W.unit(d * math.cos(th) + r * math.sin(th))
        t1 = W.unit(-d * math.sin(th) + r * math.cos(th))
        for j in range(-3, 4):
            c = at(th, 10, 44 * j)
            w.part = "road"
            w.plate(c, W.unit(c), t1, (42, 14, 44), W.BLUE if (j == 0 and k % 2) or (abs(j) == 3 and k % 4 == 0) else B)
    def rider(th, y):
        c = at(th, 18, y)
        u1 = W.unit(c)
        t1 = W.unit((-d * math.sin(th) + r * math.cos(th)))
        t1 = W.unit(t1 - u1 * (t1 @ u1))
        return c, u1, t1, np.cross(t1, u1)
    c, u1, t1, q1 = rider(0.10, 0)                                # it's got its HAT on
    for i in range(-3, 4):
        for h in range(2):
            for e in (-1, 1):
                w.part = "car"
                w.plate(c + u1 * (44 + 42 * h) + t1 * 48 * i + q1 * 96 * e, q1, u1, (47, 24, 41), W.BLUE if h and abs(i) == 3 else C)
        w.plate(c + u1 * 24 + t1 * 48 * i, u1, t1, (170, 16, 46), C)
    for e in (-1, 1):
        for j in range(-1, 2):
            for h in range(2):
                w.plate(c + u1 * (44 + 42 * h) + t1 * 176 * e + q1 * 56 * j, t1, u1, (54, 24, 41), W.BLUE if abs(j) == 1 and h == 0 else C)
        for z in (-1, 1):
            for i in range(8):
                a = math.tau * i / 8
                o1 = u1 * math.cos(a) + t1 * math.sin(a)
                w.part = "wheels"
                w.plate(c + u1 * 34 + t1 * 104 * e + q1 * 122 * z + o1 * 26, o1, q1, (20, 13, 22), W.BLUE if i % 2 else B)
    g0 = c + u1 * 52                                              # that's IT
    for m in range(8):
        R1 = (84, 90, 92, 90, 84, 78, 70, 54)[m]
        n9 = max(6, int(math.tau * R1 / 40))
        for i in range(n9):
            a = math.tau * (i + 0.5 * (m % 2)) / n9
            o1 = t1 * math.cos(a) + q1 * math.sin(a)
            jag = 1 + 0.08 * math.sin(5 * a + 1.7 * m)
            w.part = "ice"
            w.plate(g0 + u1 * (16 + 37 * m) - t1 * 20 + o1 * R1 * jag, W.unit(o1 + q1 * 0.2 * math.sin(3 * a)), u1, (math.tau * R1 / n9 - 2, 22, 36), W.BLUE if (i * 3 + m * 5) % 9 == 0 else A)
    for m, (R1, h) in enumerate(((104, 306), (74, 306), (58, 332), (46, 360))):
        n9 = int(math.tau * R1 / 36)
        for i in range(n9):
            a = math.tau * i / n9
            o1 = t1 * math.cos(a) + q1 * math.sin(a)
            w.part = "hat"
            w.plate(g0 + u1 * h - t1 * 20 + o1 * R1, W.unit(o1 + u1 * (5 if m < 2 else 0.4)), W.unit(np.cross(o1, u1)), (30, 13, math.tau * R1 / n9 - 2), W.BLUE if m == 2 else B)
    w.plate(g0 + u1 * 378 - t1 * 20, u1, t1, (66, 14, 66), B)
    for nv in (W.unit(t1 * 0.55 + f * 0.83),):
        qf = W.unit(np.cross(nv, u1))
        fc = g0 + u1 * 214 - t1 * 20 + nv * 92
        for e in (-1, 1):
            w.part = "eye"
            w.plate(fc + qf * 30 * e, nv, u1, (34, 24, 36), W.BLUE)
            w.plate(fc + qf * 30 * e + nv * 14 , nv, u1, (13, 12, 15), C)
            w.plate(fc + qf * 30 * e + u1 * 30, nv, W.unit(qf), (11, 18, 32), C)
        w.plate(fc - u1 * 34 + nv * 4, nv, qf, (10, 15, 34), C)
    for i in range(12):                                           # both hands, ten to TWO
        a = math.tau * i / 12
        ou = W.unit(u1 * 0.9 - t1 * 0.4)
        w.part = "wheel"
        w.plate(g0 + u1 * 116 + t1 * 96 + (ou * math.cos(a) + q1 * math.sin(a)) * 46, W.unit(ou * math.cos(a) + q1 * math.sin(a)), W.unit(-ou * math.sin(a) + q1 * math.cos(a)), (14, 14, 23), W.BLUE if i % 3 == 0 else C)
    for e in (-1, 1):
        limb(g0 + u1 * 158 + q1 * 82 * e - t1 * 14, g0 + u1 * 140 + q1 * 40 * e + t1 * 88, 22, 18, 3, (A, W.BLUE), "arm")
        w.part = "blink"                                          # it's had that on since the BRONZE Age
        w.plate(c + u1 * 66 + t1 * 196 + q1 * 78 + u1 * 34 * (e > 0), t1, u1, (24, 14, 24), W.BLUE)
    for k in range(34):                                           # there's nine MILES of them
        th = -0.42 - 0.150 * k
        c2, u2, t2, q2 = rider(th, 50 if k % 2 else -50)
        hue = (A, C, B)[k % 3]
        K = 0.95 + 0.25 * ((k * 0.618) % 1)
        w.part = "cars"
        w.plate(c2 + u2 * 20 * K, u2, t2, (52 * K, 25 * K, 62), hue)
        w.plate(c2 + u2 * 45 * K - t2 * 4, u2, t2, (44 * K, 22 * K, 36), W.BLUE)
        w.plate(c2 + u2 * 62 * K - t2 * 4, u2, t2, (42 * K, 9, 34), hue)
        for z in (-1, 1):
            w.part = "lights"
            w.plate(c2 + u2 * 20 * K + t2 * 36 + q2 * 17 * K * z, t2, u2, (12, 9, 12), W.BLUE)
        if k % 4 == 1:                                            # BEEP
            for z in range(3):
                w.part = "beep"
                w.plate(c2 + u2 * (84 + 17 * z) + t2 * (26 + 15 * z), W.unit(f), W.unit(u2 - t2 * 0.6), (9, 9, 20 + 9 * z), W.BLUE)
    for k in range(30):                                           # they've all got a VIEW
        th = math.tau * k / 30
        for e in (-1, 1):
            u2 = W.unit(d * math.cos(th) + r * math.sin(th) + f * (0.62 + 0.12 * (k % 2)) * e)
            p9 = u2 * (rise(u2) + 4)
            if clear_of(p9 + u2 * 50, 80) and (k * 3 + (e > 0)) % 4:
                g2 = turned(u2, f)
                H9 = 3 + (k * 2 + (e > 0)) % 3
                for m in range(H9):
                    R1 = 40 * (1 - m / (H9 + 0.4))
                    for i in range(5):
                        a = math.tau * (i + 0.5 * (m % 2)) / 5
                        o1 = g2 * math.cos(a) + np.cross(g2, u2) * math.sin(a)
                        w.part = "hills9"
                        w.plate(p9 + u2 * (17 + 31 * m) + o1 * R1 * 0.85, W.unit(o1 + u2 * 0.35), W.unit(u2 - o1 * 0.35), (math.tau * R1 / 5 - 1, 15, 30), W.BLUE if m == H9 - 1 else (C, A)[k % 2])
    sp = W.unit(d * math.cos(0.62) + r * math.sin(0.62) + f * 0.46)
    b9 = sp * (rise(sp) + 2)
    gs = turned(sp, f - r * 0.4)
    rod(b9, b9 + sp * 150, 14, (B,), "sign")
    for i in range(12):
        a = math.tau * i / 12
        o1 = sp * math.cos(a) + np.cross(gs, sp) * math.sin(a)
        w.part = "sign"
        w.plate(b9 + sp * 208 + o1 * 50, gs, W.unit(-sp * math.sin(a) + np.cross(gs, sp) * math.cos(a)), (19, 13, 25), C)
    w.plate(b9 + sp * 208, gs, sp, (68, 10, 68), W.BLUE)
    w.plate(b9 + sp * 208 + gs * 11, gs, sp, (13, 9, 46), C)
    MM, Z0, Z1, PA, PB = 20, -0.98, 0.98, C, A
    skip = lambda q: abs(q @ F) < 0.62

    for m in range(MM):
        z = Z0 - Z1 * (m + 0.5) / MM
        a = gold * m
        d = AX * z + (f * math.cos(a) + s * math.sin(a)) * math.sqrt(max(0, 1 - z * z))
        if not clear_of(d * 550, 110) or skip(d):
            continue
        t1 = turned(d, AX)
        p = d * (rise(d) + 6)
        hue = (PA, PB)[m % 2]
        if m % 3 == 0:
            w.part = "hall"
            hs(w, p, d, t1, hue, (PB, PA)[m % 2], 1 + m // 6 % 2, 1.05)
        elif m % 3 == 1:
            person(w, p + d * 8, d, t1, hue, W.BLUE, (0.4, 1.3), 1.15)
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
    ground(w, rise, 48, lambda d1, i, h: ("land", (B, W.BLUE, C, W.BLUE)[(i + int(3 * math.sin(h * 0.5))) // 2 % 4], (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "folk", "eye", "blink", "wheel", "hat", "arm", "ice", "car", "wheels", "cars", "lights", "beep", "sign", "road", "hills9", "hall", "tree1", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core", "core")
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
    "whole": look(F * 940 + UP * 780, UP * 580, 108, UP),
    "thelimit": look(F * 500 + UP * 760 + S * 160, UP * 680 + S * 20, 110, UP),
    "up": look(F * 160 + UP * 790 - S * 480, UP * 620 + S * 60, 110, UP),
    "east": look(S * 860 + UP * 820 + F * 480, UP * 580, 106, UP),
    "ninemiles": look(F * 300 - UP * 200 - S * 820, -S * 420 + UP * 160, 110, UP),
    "under": look(-S * 860 + UP * 780 + F * 520, UP * 520, 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Brambles", "cytoplasm": ("Hedgerow", "streams"), "sky": "Elder"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
