"""A hill eating the evening in bed and leaving crumbs which are the town lights
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillcrumbs"
SEED = 4927
NAME = "You Will Be Sleeping on That"
DESCRIPTION = "The hill has had its supper in bed. The crumbs have gone everywhere and they have all come on. You will be sleeping on that, says the moon."
ORIGIN = {
    "maker": "a hill, that had its supper in bed",
    "today": "a moon, that did say",
    "needs": "a dustpan",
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


def sheet(w, xs, ys, z, col, part, tile, thick=11):
    """one cloth over whatever is underneath: z(x, y) is its height, col(i, j) its colour or None"""
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            h = col(i, j)
            if h is None:
                continue
            e = 12
            tx = F * 2 * e + UP * (z(x + e, y) - z(x - e, y))
            ty = S * 2 * e + UP * (z(x, y + e) - z(x, y - e))
            n = np.cross(tx, ty)
            n = W.unit(n if n @ UP > 0 else -n)
            t = W.unit(tx)
            w.part = part
            w.plate(P(x, y, z(x, y)), n, t, (tile * 0.95 * min(1.5, float(np.linalg.norm(ty)) / 24), thick, tile * 0.95 * min(1.5, float(np.linalg.norm(tx)) / 24)), h)


def mountain(w, c, u, f, k, hue, snow):
    """sitting down: a slope for a back, two knees, and it is snowy on top"""
    s = np.cross(u, f)
    prof = ((0, 176), (42, 164), (84, 148), (126, 130), (168, 112), (210, 96), (252, 82), (294, 66), (336, 48), (374, 27))
    for h, (z, r) in enumerate(prof):
        w.part = "peak"
        lit = h > 6
        hoop(w, c + u * (z + 22) * k - f * 26 * k, u, f, r * k, max(7, round(math.tau * r * k / 42)), 43 * k, 15, ((W.BLUE, W.BLUE, snow) if lit else (hue, hue, hue, W.BLUE)), tilt=0.38, off=h % 2)
    z = c + u * 268 * k - f * 26 * k
    for e in (-1, 1):
        o = W.unit(f + s * 0.36 * e + u * 0.2)
        w.part = "face"
        w.plate(z + o * 84 * k, o, u, (27 * k, 13, 23 * k), W.BLUE)
        w.plate(z + o * 92 * k - u * 4 * k, o, u, (13 * k, 9, 14 * k), snow)
        w.plate(z + o * 86 * k + u * 22 * k, o, W.unit(s * e + u * 0.32), (9 * k, 13, 34 * k), snow)
        w.plate(z + W.unit(f + s * 0.16 * e) * 97 * k - u * 42 * k, f, W.unit(s * e + u * 0.12), (10 * k, 11, 28 * k), snow)
        for m in range(4):                                        # knees
            w.part = "peak"
            hoop(w, c + u * (66 + 3 * m) * k + s * 78 * e * k + f * (92 + 43 * m) * k, f, u, (62, 58, 54, 50)[m] * k, round(math.tau * 56 * k / 40), 42 * k, 14, (hue, hue, W.BLUE), tilt=0, off=m % 2)


def rise(d):
    return R + 12


def rest(w):
    def z(x, y):                                                  # the blanket, it is the valley as well
        g = 74 + 20 * math.sin(x / 62 + 0.6) * math.cos(y / 70)
        for e in (-1, 1):                                         # and those are its feet
            g += 74 * math.exp(-((x - 268) / 46) ** 2 - ((y - 62 * e) / 44) ** 2)
        q = max(0, abs(y) - 218)
        p = max(0, x - 318)
        return g - q * 1.7 - p * 1.7
    xs = [38 * i - 30 for i in range(11)]
    ys = [38 * (j - 7) for j in range(15)]
    sheet(w, xs, ys, z, lambda i, j: W.BLUE if (i % 4 == 0 or j % 5 == 0) and (i + j) % 2 else (A, B, A, A, B)[(i // 2 + 2 * (j // 2)) % 5], "blanket", 38, 13)
    for j in range(13):                                           # turned back at the top
        y = 38 * (j - 6)
        w.part = "blanket"
        w.plate(P(-66, y, z(-30, y) + 20), W.unit(UP - F * 0.2), S, (50, 16, 36), W.BLUE if j % 4 else C)
    for i in range(15):                                           # the bed
        for e in (-1, 1):
            x = -262 + 42 * i
            w.part = "bed"
            w.plate(P(x, 246 * e, 26), S, F, (44, 20, 41), C if i % 4 else W.BLUE)
    for j in range(13):
        y = 40 * (j - 6)
        for h in range(7):
            if h > 4 and abs(j - 6) > (6 - (h - 4) * 2.4):
                continue
            w.part = "bed"
            w.plate(P(-282, y, 20 + 46 * h), F, UP, (38, 20, 45), C if (j + h) % 5 else W.BLUE)
        for h in range(3):
            w.part = "bed"
            w.plate(P(372, y, -46 + 42 * h), F, UP, (38, 20, 41), C if (j + h) % 5 else W.BLUE)
    for x in (-282, 372):
        for e in (-1, 1):
            zb = low(x, 262)
            zt = 262 if x < 0 else 86
            n = round((zt - zb) / 44)
            for m in range(n):
                w.part = "bed"
                hoop(w, P(x, 262 * e, zb + 22 + 44 * m), UP, F, 19, 6, 42, 9, (C, C, W.BLUE), tilt=0, off=m % 2)
            orb(w, P(x, 262 * e, zt + 24), UP, F, 28, ((C,), (W.BLUE, C)), "bed", 4, 21)
    for e in (-1, 1):                                             # two pillows, for its back
        for h in range(4):
            for j in range(5):
                w.part = "pillow"
                w.plate(P(-244 + 9 * h + 12 * math.sin(math.pi * j / 4), 112 * e + 42 * (j - 2), 90 + 42 * h), W.unit(F + UP * 0.2), UP, (40, 20, 41), W.BLUE if (h + j) % 4 else A)
    mountain(w, P(-118, 0, 66), UP, F, 1.0, B, W.BLUE)            # it does not do this every night
    for j in range(6):                                            # the tray
        for i in range(4):
            w.part = "tray"
            w.plate(P(96 + 40 * i, 40 * (j - 2.5), 172), UP, F, (39, 10, 39), C if (i in (0, 3) or j in (0, 5)) else W.BLUE)
    for h, r in enumerate((26, 60, 92)):                          # half of the evening is still on the plate
        for m in range(3 + 3 * h):
            a = math.pi * (m + 0.5) / (3 + 3 * h)
            o = S * math.cos(a) + UP * math.sin(a)
            w.part = "sunset"
            w.plate(P(150, 0, 184) + o * r, F, np.cross(F, o), (31, 22, math.pi * r / (3 + 3 * h) * 0.94), (C, C, B)[h] if m else W.BLUE)
    for i in range(11):
        a = math.pi * i / 10
        w.part = "sunset"
        w.plate(P(150, 0, 184) + (S * math.cos(a) + UP * math.sin(a)) * 124, F, S * math.cos(a) + UP * math.sin(a), (8, 10, 24), C)
    n = 0
    for i in range(80):                                           # and these are the crumbs, they have all come on
        x = 70 + 5.1 * (i * 29 % 61) - 20
        y = 7.4 * ((i * 17 % 59) - 29)
        if abs(x - 156) < 92 and abs(y) < 128 or x > 300 and abs(y) < 120:
            continue
        zz = z(x, y)
        nn = W.unit(UP + S * (0.9 if y > 218 else -0.9 if y < -218 else 0))
        c = P(x, y, zz + 16) + nn * 6
        v = turned(nn, F * math.cos(i) + S * math.sin(i))
        k = 0.8 + 0.3 * (i % 3)
        w.part = "crumb"
        w.plate(c, nn, v, (24 * k, 24, 27 * k), W.BLUE if i % 4 else B)
        w.plate(c + nn * 18, W.unit(nn + v * 0.7), v, (26 * k, 9, 20 * k), C)
        w.plate(c + v * 16 * k - nn * 2, v, nn, (10, 6, 12), C)
        if i % 9 == 0:
            for m in range(2):
                w.plate(c + nn * (34 + 22 * m), v, nn, (13 - 4 * m, 13 - 4 * m, 22), C if m else W.BLUE)
        n += 1
    mc = P(130, 372, 330)                                         # the moon did say
    g = W.unit(-S * 0.92 - F * 0.35 - UP * 0.28)
    orb(w, mc, UP, F, 92, ((C, C, W.BLUE), (C,)), "moon", 8, 35)
    x = W.unit(np.cross(UP, g))
    uu = np.cross(g, x)
    for e in (-1, 1):
        w.part = "face"
        w.plate(mc + W.unit(g + x * 0.36 * e + uu * 0.12) * 105, g, uu, (17, 12, 22), B)
        w.plate(mc + W.unit(g + x * 0.38 * e + uu * 0.46) * 105, g, W.unit(x * e + uu * 0.35), (9, 12, 34), B)
    w.part = "face"
    w.plate(mc + W.unit(g - uu * 0.4) * 105, g, x, (10, 12, 34), B)
    for i in range(3):
        a = 2.1 * i + 0.5
        o = W.unit(-g + x * math.cos(a) * 1.2 + uu * math.sin(a) * 1.2)
        w.part = "face"
        hoop(w, mc + o * 104, o, UP, 14, 5, 17, 8, (W.BLUE,), tilt=1.2)
    dp = W.unit(P(150, 440, low(150, 440)))                       # it has brought the dustpan
    f1 = turned(dp, UP)
    s1 = np.cross(dp, f1)
    for i in range(4):
        for j in range(4):
            w.part = "pan"
            w.plate(dp * (R + 30 + 7 * i) + f1 * (36 * (1.5 - i)) + s1 * 36 * (j - 1.5), W.unit(dp + f1 * 0.2), f1, (35, 9, 35), A if (i + j) % 4 else W.BLUE)
    for m in range(4):
        w.plate(dp * (R + 62 + 8 * m) - f1 * (88 + 30 * m), dp, f1, (18, 14, 29), A)
    for i in range(10):                                           # there have been birds
        a = 2.399 * i
        d = W.unit(UP * 0.55 + F * math.cos(a) + S * math.sin(a))
        c = d * (R + 200 + 20 * (i % 4))
        v = turned(d, F * math.sin(a) - S * math.cos(a))
        s1 = np.cross(d, v)
        w.part = "bird"
        w.plate(c, d, v, (14, 11, 34), B)
        for e in (-1, 1):
            w.plate(c + s1 * 24 * e + d * 7, W.unit(d - s1 * e * 0.4), W.unit(s1 * e + d * 0.4), (17, 6, 36), B if i % 2 else W.BLUE)

    def clear(d1, x, z):
        return d1 @ UP > 0.52 or d1 @ dp > 0.94

    def put(k, d1, x, z):                                         # the other hills went to bed at a sensible time
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 4 == 0:
            for h in range(4):
                r = 62 * math.cos(0.36 * h)
                w.part = "hill"
                hoop(w, c1 + d1 * (16 + 24 * h), d1, f1, r * (0.96 - 0.12 * h), max(5, round(math.tau * r / 38)), 30, 13, ((A, A, W.BLUE), (B, B, W.BLUE))[k // 4 % 2], tilt=0.30 + 0.25 * h, off=h % 2)
        elif k % 4 == 2:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 4 % 3], C, 1, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 114, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if d1 @ UP > 0.45 else (A if (h // 3) % 2 else C)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "lamp", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="cup")
    land.first(w, "face", "crumb", "sunset", "tray", "peak", "moon", "pan", "pillow", "blanket", "bed", "bird", "hill", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(640, -620, 420), P(20, 0, 130), 106, UP),
    "supper": look(P(420, -60, 330), P(-60, 0, 210), 106, UP),
    "crumbs": look(P(60, -190, 250), P(290, 60, 70), 110, UP),
    "moon": look(P(-60, -230, 360), P(130, 360, 300), 104, UP),
    "behind": look(P(-520, -330, 420), P(60, 60, 130), 106, UP),
    "low": look(P(470, 210, 60), P(40, 40, 170), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Heneedstogo", "cytoplasm": ("Midnight", "even"), "sky": "Marbling"}
FLORA = [
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Caligo", "Charge", 4), ("Duskbat", "Mass", 4), ("Wisp", "Space", 4), ("SeaAngel", "Time", 4))]
HIVES = []
