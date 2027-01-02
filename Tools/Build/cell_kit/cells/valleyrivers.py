"""A valley that is trying on different rivers in a shop
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "valleyrivers"
SEED = 4936
NAME = "Have You Got It in a Longer One"
DESCRIPTION = "The valley is trying on rivers. That one is too tight round the bends, and the blue one trails on the ground. Have you got it in a longer one, it says."
ORIGIN = {
    "maker": "a valley, that wants something for best",
    "today": "a rail of rivers",
    "needs": "somebody with pins in their mouth",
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


def rise(d):
    return R + 12


def ribbon(w, pts, wide, cols, n, part="water", tile=34):
    """a river, lying about or hanging up: n is which way is out"""
    for i, (a, b_) in enumerate(zip(pts, pts[1:])):
        v = b_ - a
        L = float(np.linalg.norm(v))
        v = v / L
        o = n(i) if callable(n) else n
        o = W.unit(o - v * float(o @ v))
        x = np.cross(v, o)
        for j in range(wide):
            w.part = part
            w.plate((a + b_) * 0.5 + x * tile * (j - (wide - 1) / 2), o, v, (tile * 0.95, 10, L * 0.97), cols[(i + j) % len(cols)])


def rest(w):
    def z(x, y):                                                  # it is about a size fourteen
        g = 44 + 232 * (1 - math.exp(-(y / 118) ** 2)) * math.exp(-(max(0, abs(y) - 190) / 74) ** 2)
        return g * math.exp(-(max(0, abs(x) - 190) / 110) ** 4) + 10 * math.sin(x / 40) * math.sin(y / 50)
    xs = [41 * (i - 6) for i in range(13)]
    ys = [41 * (j - 8) for j in range(17)]
    sheet(w, xs, ys, z, lambda i, j: C if (3 * i + 5 * j) % 11 else W.BLUE, "valley", 41, 14)
    for e in (-1, 1):                                             # the front of it, it is looking down to see
        for m in range(4):
            for h in range(4):
                y = (130 + 41 * m) * e
                zt = z(236, y)
                zb = low(250, y) + 16
                w.part = "valley"
                w.plate(P(262, y, zb + (zt - zb) * (h + 0.5) / 4), F, UP, (40, 14, (zt - zb) / 4 * 0.95), C if (m + h) % 4 else W.BLUE)
        c = P(196, 186 * e, 288)
        orb(w, c, UP, F, 46, ((W.BLUE,), (W.BLUE,)), "eye", 6, 27)
        w.part = "eye"
        w.plate(c + W.unit(F - UP * 0.35 - S * 0.25 * e) * 58, W.unit(F - UP * 0.35), UP, (27, 11, 31), B)
        w.plate(c + UP * 50 + F * 26, W.unit(F + UP * 0.5), W.unit(S + UP * 0.12 * e), (22, 13, 74), C)
    for i in range(16):                                           # there are some farms on it, they are staying on for this
        x, y = -190 + 25 * i, (-1) ** i * (150 + 34 * (i % 3))
        n = W.unit(UP - S * 0.35 * (-1) ** i)
        if i % 3 == 0:
            hs(w, P(x, y, z(x, y) - 2), UP, F, (B, W.BLUE)[i % 2], B, 1, 0.62, A)
        else:
            for h in range(2):
                w.part = "tree"
                hoop(w, P(x, y, z(x, y) + 18 + 20 * h), UP, F, 18 - 6 * h, 5, 23, 8, (A, B), tilt=0.5, off=h)
    path = [P(-250 + 38 * i, 22 * math.sin(0.9 * i), z(-250 + 38 * i, 22 * math.sin(0.9 * i)) + 18) for i in range(14)]
    ribbon(w, path, 3, (A, A, W.BLUE), UP)                        # and the blue one trails on the ground
    tail = []
    for i in range(34):
        t = 0.62 + 0.034 * i
        tail.append(at_(t, 132 * math.sin(4.4 * (t - 0.62)), 30)[0])
    ribbon(w, [path[-1], P(300, 0, -40)] + tail, 3, (A, A, W.BLUE), lambda i: W.unit(tail[min(max(0, i - 2), 33)]))
    for q in range(3):                                            # these are all rivers
        a0 = 1.75 + 1.08 * q
        for m in range(9):
            a = a0 + 0.098 * m
            d = W.unit(UP * 0.44 + (F * math.cos(a) + S * math.sin(a)))
            f = turned(d, F * -math.sin(a) + S * math.cos(a))
            w.part = "rail"
            w.plate(d * (R + 282), d, f, (15, 15, 66), W.BLUE if m % 3 else B)
            if m in (0, 8):
                for h in range(7):
                    w.part = "rail"
                    w.plate(d * (R + 32 + 37 * h), f, d, (16, 16, 36), B)
            else:                                                 # a long one, a wide one, one with a waterfall
                o = np.cross(f, d)
                k = (m * 3 + q) % 4
                pp = [d * (R + 262 - 30 * h) + o * 15 * math.sin(1.15 * h + m) + f * 5 * math.sin(0.8 * h) for h in range((8, 6, 8, 7)[k])]
                ribbon(w, pp, 1, ((A, A, W.BLUE), (B, W.BLUE), (A, B), (W.BLUE, A))[k], f, "stock", 46)
                w.part = "rail"
                w.plate(d * (R + 268), f, W.unit(o), (9, 9, 50), C)
    md = W.unit(P(330, -330, low(330, 330)))                      # the mirror
    f = turned(md, UP)
    n = W.unit(-F * 0.4 + S * 0.8 + UP * 0.2)
    v = turned(n, UP)
    x = np.cross(n, v)
    mc = md * (R + 30) + v * 160
    for h in range(8):
        for e in (-1, 1):
            w.part = "mirror"
            w.plate(mc + v * 40 * (h - 3.5) + x * 118 * e, n, v, (24, 20, 39), B)
    for m in range(6):
        for e in (-1, 1):
            w.part = "mirror"
            w.plate(mc + v * 172 * e + x * 40 * (m - 2.5), n, x, (24, 20, 39), B)
    for h in range(5):                                            # it does look nice from here
        for e in (-1, 1):
            w.part = "mirror"
            w.plate(mc + v * (34 * h - 84) + x * (26 + 13 * h) * e, n, v, (30 + 9 * h, 7, 32), C)
        w.plate(mc + v * (34 * h - 84), n, v, (18, 8, 32), A)
    for i, (t, y, k) in enumerate(((0.70, 250, 1.7), (0.86, -92, 1.5))):   # that is the assistant
        p, d, f, s = at_(t, y, 14)
        w.part = "folk"
        person(w, p, d, turned(d, -f - s * (0.4 if i == 0 else 0)), (B, W.BLUE)[i], C, ((1.0, 1.9), (0.5, 1.2))[i], k)
    for m in range(8):                                            # and the tape, it has run out
        p, d, f, s = at_(0.70, 250, 14)
        w.part = "tape"
        p0, p1 = p + d * 116 - f * 30, P(250, 60, 70)
        w.plate(p0 + (p1 - p0) * (m + 0.5) / 8 - d * 20 * math.sin(math.pi * (m + 0.5) / 8), UP, p1 - p0, (13, 6, 30), C if m % 3 else W.BLUE)
    for i in range(7):                                            # the boxes that they came in
        d = W.unit(at_(1.42 + 0.17 * (i % 3), 210 + 72 * (i // 3), 0)[0])
        f = turned(d, F + S * 0.3 * (-1) ** i)
        s = np.cross(d, f)
        for h in range(1 + i % 3):
            w.part = "box"
            w.plate(d * (R + 40 + 34 * h), d, f, (74, 32, 58), (B, C, W.BLUE)[(i + h) % 3])
        w.plate(d * (R + 70 + 34 * (i % 3)), W.unit(d + s * 0.7), f, (52, 8, 58), W.BLUE)

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        y = float(d1 @ S) * R
        a = math.atan2(float(d1 @ S), float(d1 @ F))
        return d1 @ UP > 0.60 or 0.4 < t < 1.9 and abs(y - 132 * math.sin(4.4 * (t - 0.62))) < 92 or d1 @ md > 0.90 or 0.18 < d1 @ UP and (a > 1.5 or a < -1.2) or 1.2 < t < 2.0 and 150 < y < 400

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, C)[k // 3 % 3], (C, B, B)[k // 3 % 3], 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 110, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (B if (i // 2 + h // 2) % 2 else W.BLUE) if d1 @ UP > -0.1 else (C if (i + 2 * h) % 6 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 2 else C) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "case", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="hat")
    land.first(w, "eye", "tape", "folk", "water", "stock", "rail", "mirror", "window", "door", "house", "roof", "tree", "valley", "box", "land", "core", "core")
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
    "whole": look(P(700, -520, 420), P(30, 0, 100), 108, UP),
    "trying": look(P(560, 60, 300), P(100, 0, 170), 108, UP),
    "down": look(P(-200, 20, 230), P(260, 0, 60), 108, UP),
    "rail": look(W.unit(UP * 0.62 + F * math.cos(2.0) + S * math.sin(2.0)) * 960, W.unit(UP * 0.44 + F * math.cos(2.14) + S * math.sin(2.14)) * 610, 106, UP),
    "mirror": look(P(440, -90, 190), P(330, -330, 60), 106, UP),
    "tail": look(at_(1.7, 30, 330)[0], at_(0.9, 0, 40)[0], 108, at_(1.3)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Ithasmymoney", "cytoplasm": ("Puddle", "streams"), "sky": "Pencil"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cygnus", "Mass", 4), ("Otter", "Mass", 2), ("Tadpole", "Time", 4), ("Kudu", "Space", 2), ("Minnow", "Charge", 5))]
HIVES = []
