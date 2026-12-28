"""A cloud trying on other shapes in front of a mirror.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "cloudfitting"
SEED = 5598
NAME = "Does This One Make Me Look Like a Dog"
DESCRIPTION = "It's been in there an hour. It's done a sheep and a ship and somebody's uncle. There's a heap of them on the floor, and the assistant says it's very nice, that one."
ORIGIN = {
    "maker": "a cloud, it's been in there an hour",
    "today": "a curtain, a mirror, a heap",
    "needs": "the assistant to be honest",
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
    def shell(ax, u1, R, y0, y1, tile, fn, part, thick=17):
        u2 = np.cross(ax, u1)
        rows = max(1, int((y1 - y0) * R / tile))
        for i in range(rows):
            y = y0 + (y1 - y0) * (i + 0.5) / rows
            n = max(5, int(math.tau * R * math.cos(y) / tile))
            for q in range(n):
                a = math.tau * (q + 0.5 * (i % 2)) / n
                o1 = (u1 * math.cos(a) + u2 * math.sin(a)) * math.cos(y) + ax * math.sin(y)
                hue = fn(y, a, i, q)
                if hue is None or not clear_of(o1 * R, 90):
                    continue
                w.part = part
                w.plate(o1 * R, -o1, W.unit(np.cross(ax, o1)), ((y1 - y0) * R / rows - 1, thick, math.tau * R * math.cos(y) / n - 1), hue if hue else W.BLUE)
    AX = W.unit(UP * 0.98 + S * 0.05)                             # does this one make me look like a DOG
    f = W.unit(F - AX * (F @ AX))
    s = np.cross(AX, f)
    def cur(y, a, i, q):                                          # that's the CURTAIN. it doesn't quite meet
        x = (a + math.pi) % math.tau - math.pi
        if abs(x) < 0.46 and y > -0.05 and y < 0.92:
            return None
        if abs(abs(x) - math.pi) < 0.10:
            return None
        if y > 1.02:
            return W.BLUE if (i + q) % 5 == 0 else A
        return B if int((a + 9) * 14 / math.tau) % 2 else (B if (i + q) % 7 else W.BLUE)
    shell(AX, f, 930, -0.30, 1.40, 80, cur, "curtain")
    for q in range(56):                                           # it's on RINGS
        a = math.tau * (q + 0.5) / 56
        d = AX * math.sin(1.0) + (f * math.cos(a) + s * math.sin(a)) * math.cos(1.0)
        g = -f * math.sin(a) + s * math.cos(a)
        w.part = "rail"
        w.plate(d * 868, d, g, (30, 22, math.tau * 868 * math.cos(1.0) / 56 - 1), C)
    def dog(c, u, fw, hue, K, mir, part):                         # it's done a DOG. it's quite pleased with that
        r1 = np.cross(u, fw) * mir
        def puff(p, rr, h2=None):
            for i in range(4):
                th = math.pi * (i + 0.5) / 4
                n = max(4, int(math.tau * rr * math.sin(th) / 40))
                for q in range(n):
                    a = math.tau * (q + 0.5 * (i % 2)) / n
                    o1 = u * math.cos(th) + (fw * math.cos(a) + r1 * math.sin(a)) * math.sin(th)
                    w.part = part
                    w.plate(p + o1 * rr, o1, np.cross(u, W.unit(fw * math.cos(a) + r1 * math.sin(a))), (math.pi * rr / 4, 14, math.tau * rr * math.sin(th) / n - 1), h2 or hue)
        k = K
        puff(c + u * 128 * k - r1 * 88 * k, 58 * k)
        puff(c + u * 134 * k + r1 * 14 * k, 54 * k)
        puff(c + u * 214 * k + r1 * 112 * k, 56 * k)
        puff(c + u * 196 * k + r1 * 186 * k, 26 * k, W.BLUE)
        for (x, z) in ((-104, 16), (-72, -16), (10, 16), (42, -16)):
            for h in range(2):
                hoop(w, c + u * (20 + 38 * h) * k + r1 * x * k + fw * z * k, u, fw, 16 * k, 6, 37 * k, 11, (hue,))
        for h in range(3):
            w.part = part
            w.plate(c + u * (178 + 36 * h) * k - r1 * (142 + 15 * h) * k, fw, W.unit(u - r1 * 0.4), (30 * k, 22, 37 * k), hue)
        for e in (0, 1):
            w.plate(c + u * 238 * k + r1 * (72 + 52 * e) * k - fw * (40 + 24 * (e == 0)) * k * mir * 0 - fw * 62 * k, fw, u, (30 * k, 12, 66 * k), C)
        w.part = "eye"
        w.plate(c + u * 226 * k + r1 * 128 * k - fw * 60 * k, fw, u, (12 * k, 10, 14 * k), B)
        w.plate(c + u * 202 * k + r1 * 216 * k, r1, u, (14 * k, 12, 14 * k), C)
    c = AX * (rise(AX) + 22) + s * 20 - f * 40
    for i in range(3):                                            # there's a little STAND
        n = 5 + 6 * i
        for q in range(n):
            a = math.tau * q / n
            o1 = f * math.cos(a) + s * math.sin(a)
            w.part = "stand"
            w.plate(AX * (rise(AX) + 30) + o1 * (28 + 56 * i), AX, o1, (math.tau * (28 + 56 * i) / n - 1, 18, 55), C if i < 2 else W.BLUE)
    dog(AX * (rise(AX) + 44) - s * 20, AX, -f, A, 1.0, 1, "cloud")
    MD = W.unit(f * math.cos(0.42) + AX * math.sin(0.42))         # and that's the MIRROR
    g = W.unit(AX - MD * (AX @ MD))
    r = np.cross(MD, g)
    c = MD * 830
    HW, HH = 300, 292
    for e in (-1, 1):
        for h in range(8):
            w.part = "frame"
            w.plate(c + r * (HW + 18) * e + g * (HH * 2 / 8 * (h - 3.5)), MD, g, (38, 40, HH * 2 / 8 - 1), C)
        for j in range(8):
            w.plate(c + g * (HH + 18) * e + r * (HW * 2 / 8 * (j - 3.5)), MD, r, (38, 40, HW * 2 / 8 - 1), C)
    for q in range(26):
        a = math.tau * q / 26
        w.part = "bulb"
        w.plate(c + r * (HW + 18) * max(-1, min(1, 1.35 * math.cos(a))) + g * (HH + 18) * max(-1, min(1, 1.35 * math.sin(a))) - MD * 32, -MD, r, (24, 20, 24), W.BLUE)
    for i in range(9):
        for j in range(9):
            w.part = "glass"
            w.plate(c + MD * 118 + r * 66 * (j - 4) + g * 64 * (i - 4), MD, r, (63, 13, 65), W.BLUE if (i + j) % 4 else B)
    dog(c - g * 210 + MD * 30, g, -MD, A, 1.12, 1, "cloud")
    def heap(x, y, K, kind, hue):                                 # there's a HEAP of them on the floor
        d = W.unit(AX * math.cos(y) + (f * math.cos(x) + s * math.sin(x)) * math.sin(y))
        if not clear_of(d * 560, 118):
            return
        t1 = turned(d, AX)
        r1 = np.cross(d, t1)
        p = d * (rise(d) + 40 * K)
        if kind == 0:                                             # a SHEEP
            for j in range(3):
                w.part = "shape"
                hoop(w, p + d * 28 + r1 * 32 * (j - 1), r1, d, 36 - 6 * (j != 1), 8, 31, 17, (hue,))
            w.plate(p + d * 40 + r1 * 68, r1, d, (28, 30, 34), W.BLUE)
        elif kind == 1:                                           # a SHIP
            for i in range(-2, 3):
                w.part = "shape"
                w.plate(p + r1 * 34 * i + d * 4 * abs(i), t1, r1, (38, 40, 33), hue)
            w.plate(p + d * 72, t1, d, (12, 12, 88), W.BLUE)
            for h in range(3):
                w.plate(p + d * (44 + 26 * h) + r1 * (32 - 6 * h), t1, r1, (25, 11, 52 - 13 * h), C)
        else:                                                     # and somebody's UNCLE
            orb(w, p + d * 52, d, t1, 32, ((hue,),), "shape", 4, 26)
            w.part = "shape"
            w.plate(p + d * 90, d, t1, (84, 12, 84), W.BLUE)
            w.plate(p + d * 108, d, t1, (46, 26, 46), W.BLUE)
            w.plate(p + d * 46 - t1 * 38, t1, r1, (12, 11, 44), C)
            w.plate(p + d * 2, d, t1, (62, 38, 90), hue)
    for k in range(30):
        heap(math.pi + 2.4 * math.sin(2.4 * k), 0.62 + 0.050 * k, 1.0, k % 3, (A, B, A, C)[k % 4])
    for e in (-1, 1):                                             # that's the ASSISTANT. she says it's very nice, that one
        d = W.unit(AX + s * 0.52 * e + f * 0.24)
        if clear_of(d * 560, 90):
            person(w, d * (rise(d) + 18), d, W.unit(AX - d * (AX @ d)), B if e > 0 else C, W.BLUE, (1.6, 0.3), 1.3)
    for m in range(80):                                           # there's a QUEUE. there's always a queue
        z = 0.10 - 0.98 * (m + 0.5) / 80
        a = gold * m
        d = AX * z + (f * math.cos(a) + s * math.sin(a)) * math.sqrt(1 - z * z)
        if not clear_of(d * 550, 112):
            continue
        t1 = turned(d, AX)
        r1 = np.cross(d, t1)
        p = d * (rise(d) + 84)
        for (x, h, rr) in ((-46, 0, 30), (0, 14, 42), (48, 0, 28)):
            w.part = "waiting"
            hoop(w, p + r1 * x + d * h, d, t1, rr, max(6, int(rr / 5)), 30, 15, ((A, B, C)[m % 3],), tilt=0.25)
        w.part = "waiting"
        for e in (-1, 1):
            w.plate(p - d * 48 + r1 * 14 * e, t1, d, (10, 10, 46), W.BLUE)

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
    ground(w, rise, 48, lambda d1, i, h: ("land", (C, W.BLUE, C, W.BLUE)[(i + int(3 * math.sin(h * 0.5))) // 2 % 4], (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "folk", "eye", "bulb", "frame", "cloud", "stand", "shape", "rail", "waiting", "glass", "curtain", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core", "core")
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
    "whole": look(-F * 480 + UP * 640 - S * 60, F * 420 + UP * 590, 108, UP),
    "mirror": look(F * 210 + UP * 610 - S * 250, F * 800 + UP * 400 + S * 60, 104, UP),
    "up": look(F * 620 + UP * 540 + S * 210, UP * 610, 104, UP),
    "east": look(S * 512 + UP * 284 + F * 10, S * 560 + F * 660 + UP * 60, 110, UP),
    "heap": look(-F * 40 + UP * 860 - S * 60, -F * 600 + UP * 260, 110, UP),
    "under": look(F * 420 - UP * 420 - S * 160, -F * 300 - UP * 760, 110, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Beads", "cytoplasm": ("Feather", "even"), "sky": "Hush"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
