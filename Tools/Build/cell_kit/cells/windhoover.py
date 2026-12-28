"""The wind doing the hoovering, and everybody has to lift their feet.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "windhoover"
SEED = 5686
NAME = "Lift Your Feet"
DESCRIPTION = "It's got the hoover out. It's doing under the village. They've all got their feet up, and there's a cow, and it's had one of somebody's socks."
ORIGIN = {
    "maker": "crumbs, it was the weekend",
    "today": "its hoover, it is an upright",
    "needs": "everybody to lift their feet",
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
    HR = 770                                                      # that's the HOSE. it goes all the way round
    M = 64
    for i in range(M):
        a = 0.42 + (math.tau - 0.84) * (i + 0.5) / M
        tl = 0.30 * math.sin(2 * a)
        o1 = f * math.cos(a) + s * math.sin(a)
        c = o1 * HR + AX * (60 + 190 * math.sin(a / 2) ** 8 * 0 + 150 * tl)
        v = W.unit(-f * math.sin(a) + s * math.cos(a) + AX * 0.12 * math.cos(2 * a))
        w.part = "hose"
        if clear_of(c, 130):
            hoop(w, c, v, AX, 54, 8, (math.tau - 0.84) * HR / M * 0.95, 16, (C if i % 2 else W.BLUE,))
    b = AX * (rise(AX) + 30)                                      # it's got the HOOVER out
    for x in range(-4, 5):
        for y in range(3):
            w.part = "nozzle"
            w.plate(b + s * 58 * x + f * (150 + 56 * y) + AX * (62 - 17 * y), W.unit(AX + f * 0.32), s, (55, 22, 57), W.BLUE if y == 1 and x % 2 == 0 else B)
        w.plate(b + s * 58 * x + f * 304 + AX * 8, f, s, (42, 18, 57), C)
        for h in range(2):
            w.part = "brush"
            w.plate(b + s * 58 * x + f * (330 + 16 * h) - AX * (14 + 4 * h), W.unit(f + AX), AX, (22, 9, 34), A if (x + h) % 2 else W.BLUE)
    for e in (-1, 1):
        w.part = "lamp"
        orb(w, b + s * 150 * e + f * 268 + AX * 66, f, AX, 32, ((C,), (W.BLUE,)), "lamp", 4, 22)
        hoop(w, b + s * 262 * e + f * 160 + AX * 24, s, AX, 50, 10, 30, 16, (W.BLUE if e > 0 else W.BLUE,))
    v = W.unit(AX * 0.92 - f * 0.40)                              # and that's the BAG
    bb = b + f * 96 + AX * 60
    for h in range(9):
        R1 = (56, 84, 104, 114, 116, 110, 96, 74, 46)[h]
        w.part = "bag"
        hoop(w, bb + v * (40 + 44 * h), v, f, R1, max(8, int(math.tau * R1 / 48)), 42, 17, (W.BLUE if h in (2, 6) else B,), flat=0.8)
    rod(bb - f * 20 + v * 10, bb + v * 480 - f * 30, 24, (C, W.BLUE), "pole")
    hn = bb + v * 440 - f * 60
    for i in range(25):                                           # that's the WIND. it's got its pinny on
        t = i / 24
        a = math.tau * 2.6 * t
        for j in range(3):
            R1 = 60 + 150 * t + 0 * j
            c = -f * 330 + AX * (rise(AX) - 40 + 420 * t) + (f * math.cos(a + j * math.tau / 3) + s * math.sin(a + j * math.tau / 3)) * R1
            tg = W.unit(-f * math.sin(a + j * math.tau / 3) + s * math.cos(a + j * math.tau / 3) + AX * 0.36)
            w.part = "wind"
            if clear_of(c, 82):
                w.plate(c, W.unit(c + f * 330 - AX * (AX @ c)), tg, (40 + 16 * t, 11, 62 + 40 * t), W.BLUE if j == 1 else A)
    hd = -f * 330 + AX * (rise(AX) + 470)
    orb(w, hd, AX, f, 82, ((A,), (A,)), "wface", 7, 38)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(hd + W.unit(f + s * 0.42 * e + AX * 0.1) * 94, W.unit(f + s * 0.4 * e), AX, (17, 10, 25), W.BLUE)
        orb(w, hd + f * 78 + s * 48 * e - AX * 36, f, AX, 25, ((A,), (W.BLUE,)), "wface", 4, 18)
        rod(hd - AX * 110 + s * 110 * e, hn + s * 34 * e, 34, (A, W.BLUE), "arm")
    for q in range(14):                                           # it's got its hair tied UP
        a = math.tau * q / 14
        w.part = "scarf"
        o1 = f * math.cos(a) + s * math.sin(a)
        w.plate(hd + AX * 60 + o1 * 96, W.unit(o1 + AX * 0.7), np.cross(AX, o1), (40, 11, 36), C if q % 2 else W.BLUE)
    for h in range(2):
        for e in (-1, 1):
            w.part = "scarf"
            w.plate(hd + AX * (132 + 20 * h) + s * (36 + 40 * h) * e + f * 34, f, W.unit(s * e + AX * 0.6), (30, 11, 40), C)
    for k in range(44):                                           # they've all got their FEET up
        z = 0.80 - 1.55 * (k + 0.5) / 44
        a = gold * k + 0.5
        d = dr(math.acos(z), a)
        if not clear_of(d * 590, 112) or d @ AX > 0.62 and d @ f > 0:
            continue
        g = turned(d, AX if k % 2 else f)
        r = np.cross(d, g)
        p = d * (rise(d) + 8)
        hue, h2 = ((B, C), (C, B), (A, B))[k % 3]
        if k % 3 == 0:                                            # the houses and ALL
            q0 = p + d * 62
            hs(w, q0, d, g, hue, h2, 1 + k // 3 % 2, 1.15)
            for e in (-1, 1):
                w.part = "feet"
                w.plate(q0 + r * 26 * e + g * 84 + d * 6, d, g, (19, 17, 66), W.BLUE)
                w.plate(q0 + r * 26 * e + g * 122 + d * 20, g, d, (25, 18, 40), h2)
        else:
            for h in (-1, 1):
                for e in (-1, 1):
                    w.part = "chair"
                    w.plate(p + r * 24 * h + g * 22 * e + d * 22, r, d, (9, 9, 40), W.BLUE)
            w.part = "chair"
            w.plate(p + d * 47, d, g, (62, 10, 58), h2)
            w.plate(p + d * 86 - g * 32, g, d, (62, 10, 66), h2)
            w.part = "folk"
            w.plate(p + d * 78 - g * 8, g, d, (38, 22, 46), hue)
            w.plate(p + d * 116 - g * 8, g, d, (24, 24, 24), W.BLUE)
            w.plate(p + d * 133 - g * 8, d, g, (32, 9, 38), h2)
            for e in (-1, 1):
                w.part = "feet"
                w.plate(p + r * 13 * e + g * 56 + d * 66, d, g, (14, 14, 62), W.BLUE)
                w.plate(p + r * 13 * e + g * 92 + d * 76, g, d, (16, 13, 30), hue)
    cw = b + f * 420 - s * 120 + AX * 150                         # and there's a COW
    cu = W.unit(AX * 0.6 + s * 0.8)
    cg = turned(cu, f)
    cr = np.cross(cu, cg)
    for h in range(4):
        hoop(w, cw + cg * (34 * h - 50), cg, cu, 46 - 5 * (h in (0, 3)), 8, 33, 15, (C if h % 2 else W.BLUE,))
    for x in (-1, 1):
        for e in (-1, 1):
            w.part = "cow"
            w.plate(cw + cg * 44 * x + cr * 24 * e - cu * 72 + cg * 14 * x, cr, W.unit(-cu + cg * 0.4 * x), (15, 15, 50), C)
    w.part = "cow"
    w.plate(cw + cg * 90 + cu * 28, cg, cu, (36, 44, 42), C)
    for e in (-1, 1):
        w.plate(cw + cg * 82 + cu * 58 + cr * 26 * e, cg, W.unit(cr * e + cu * 0.7), (9, 9, 28), W.BLUE)
    for k in range(16):                                           # it's had one of somebody's SOCKS
        a = gold * k
        t = k / 16
        c = b + f * (360 + 250 * t) + (s * math.cos(a) + AX * math.sin(a) * 0.6) * (60 + 190 * t) + AX * (30 + 60 * t)
        if clear_of(c, 85) and np.linalg.norm(c) > rise(W.unit(c)) + 40:
            v = W.unit(b + f * 330 - c)
            w.part = "sock"
            w.plate(c, np.cross(v, AX), v, (22, 10, 44), (C, B, A)[k % 3])
            w.plate(c + v * 24 + AX * 14, np.cross(v, AX), AX, (18, 10, 30), W.BLUE)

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
    ground(w, rise, 48, lambda d1, i, h: ("land", (C, W.BLUE, B, W.BLUE)[(i + int(3 * math.sin(h * 0.5))) // 2 % 4], (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "folk", "eye", "lamp", "wface", "scarf", "cow", "sock", "feet", "chair", "nozzle", "brush", "bag", "pole", "arm", "wind", "hose", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core", "core")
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
    "whole": look(F * 660 + UP * 900 - S * 330, UP * 760, 110, UP),
    "hoover": look(F * 690 + UP * 700 + S * 160, UP * 740, 106, UP),
    "up": look(F * 60 + S * 440 + UP * 760, UP * 860 - F * 130, 110, UP),
    "east": look(S * 512 + UP * 284 + F * 10, S * 560 + F * 660 + UP * 60, 110, UP),
    "feet": look(-F * 420 + UP * 260 + S * 560, F * 120 + UP * 330 + S * 520, 110, UP),
    "under": look(F * 760 + S * 40 + UP * 260, S * 740 + F * 60 + UP * 60, 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Roots", "cytoplasm": ("Swarm", "streams"), "sky": "Coal"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
