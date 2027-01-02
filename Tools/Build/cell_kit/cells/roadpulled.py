"""A road that has been pulled, and all the hills on it are gathering up like cloth
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "roadpulled"
SEED = 4906
NAME = "Do Not Pull That"
DESCRIPTION = "Somebody has pulled the end of the road. All of the hills have bunched up at one side, and the villages have gone very close together. Everybody is being polite about it."
ORIGIN = {
    "maker": "a road, with a loose end",
    "today": "six hills, that were further apart",
    "needs": "somebody who was only looking",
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


T0, T1, N = -1.12, 0.50, 6


def fold(t):
    """how high the gathered country stands at t"""
    q = max(0.0, min(1.0, (t - T0) / (T1 - T0)))
    a = (52 + 118 * q) * smooth(0, 0.12, q)
    return 26 + a * (1 - math.cos(math.tau * N * q ** 1.25))


def tq(q):
    return T0 + (T1 - T0) * q


def rest(w):
    ts = []                                                       # walk along it in even steps
    t = T0
    while t < T1:
        ts.append(t)
        p0 = at_(t, 0, fold(t))[0]
        dt = 0.002
        while t + dt < T1 + 0.01 and np.linalg.norm(at_(t + dt, 0, fold(t + dt))[0] - p0) < 44:
            dt += 0.002
        t += dt
    ts.append(T1)
    for a, b1 in zip(ts, ts[1:]):
        for j in range(13):
            y = 45 * (j - 6)
            e = 1 if abs(y) < 200 else 1 - 0.2 * (abs(y) - 200) / 80
            pa, pb = at_(a, y, fold(a) * e)[0], at_(b1, y, fold(b1) * e)[0]
            v = W.unit(pb - pa)
            d, s = at_((a + b1) / 2, y, 0)[1], at_((a + b1) / 2, y, 0)[3]
            n = W.unit(np.cross(v, s))
            n = n if n @ d > 0 else -n
            up_ = fold(b1) > fold(a)
            w.part = "road" if j == 6 else "field"
            c = (pa + pb) / 2
            w.plate(c + (n * 9 if j == 6 else 0), n, v, (44, 15, float(np.linalg.norm(pb - pa)) * 0.97), C if j == 6 else ((A if up_ else B) if j % 4 != 1 else W.BLUE))
            if j == 6:
                w.part = "dash"
                w.plate(c + n * 20, n, v, (6, 5, 21), W.BLUE)
    hand = P(340, 0, 345)                                         # and this is who pulled it
    end = hand - F * 10 - UP * 8
    a0 = at_(T1, 0, fold(T1))[0]
    pts = [a0 + (end - a0) * m / 13 - UP * 46 * math.sin(math.pi * m / 13) for m in range(14)]
    for m in range(13):
        v = W.unit(pts[m + 1] - pts[m])
        n = W.unit(np.cross(v, S))
        n = n if n @ UP > 0 else -n
        L = float(np.linalg.norm(pts[m + 1] - pts[m]))
        w.part = "road"
        w.plate((pts[m] + pts[m + 1]) / 2, n, v, (44, 13, L * 0.96), C)
        w.part = "dash"
        w.plate((pts[m] + pts[m + 1]) / 2 + n * 11, n, v, (6, 5, L * 0.5), W.BLUE)
    for m in range(5):                                            # the end of it, that was sticking out
        w.part = "road"
        q = end + F * (30 + 34 * m) - UP * (2 + 9 * m * m)
        w.plate(q, W.unit(UP + F * 0.5 * m), W.unit(F - UP * 0.5 * m), (44, 13, 40), C)
    for i, (r, l) in enumerate(((17, 4), (18, 5), (16, 4))):      # finger and thumb, and the rest of the fist
        y = 34 * (i - 1)
        tube(w, [hand + F * 6 + UP * 14 + S * y, hand + F * 40 + UP * (66 + 8 * i) + S * y, hand + F * 110 + UP * 92 + S * y], r, (B, B, W.BLUE), "hand", 27)
    tube(w, [hand - UP * 34 + F * 8, hand - UP * 50 + F * 66, hand + F * 130 + UP * 10], 21, (B, B, W.BLUE), "hand", 30)
    for i in range(3):
        for j in range(4):
            for e in (-1, 1):
                w.part = "hand"
                w.plate(hand + F * (132 + 37 * i) + UP * (62 + 38 * e) + S * 34 * (j - 1.5), UP, F, (33, 15, 36), B)
        for e in (-1, 1):
            w.plate(hand + F * (132 + 37 * i) + UP * 62 + S * 76 * e, S, F, (64, 15, 36), B)
    for h in range(3):                                            # with a cuff
        w.part = "cuff"
        hoop(w, hand + F * (258 + 38 * h) + UP * (62 + 11 * h), W.unit(F + UP * 0.3), UP, 84 + 5 * h, 13, 32, 13, (W.BLUE,) if h == 0 else (A, A, W.BLUE), tilt=0, off=h % 2)
    k = 0
    for h in range(1, N):                                         # the villages have gone very close together
        q = (h / N) ** (1 / 1.25)
        for j in (-5, -3.6, -2.2, 2.2, 3.6, 5):
            t = tq(q)
            y = 45 * j + 8 * math.sin(3 * h + j)
            p, d, f, s = at_(t, y, fold(t) + 12)
            k += 1
            if (k * 7) % 9 < 6:
                hs(w, p, d, s if j > 0 else -s, (C, W.BLUE, A)[k % 3], (B, C)[k % 2], 1, 0.62, (A, C)[k % 2])
            else:
                w.part = "folk"
                person(w, p, d, s if j > 0 else -s, (A, B, C)[k % 3], (C, A, W.BLUE)[k % 3], ((0.3, 1.5), (2.6, 0.3))[k % 2], 0.8)
    for h in range(N):                                            # and what was on top of the hills is still there
        q = ((h + 0.5) / N) ** (1 / 1.25)
        for j in (-4.4, -2.4, 2.4, 4.4):
            t = tq(q)
            e = 1
            p, d, f, s = at_(t, 45 * j, fold(t) + 8)
            if (h + int(j)) % 3 == 0:
                for m in range(3):
                    w.part = "sheep"
                    w.plate(p + s * 25 * (m - 1) + d * 18, d, s, (17, 18, 22), W.BLUE)
                    w.plate(p + s * (25 * (m - 1) + 14) + d * 24, s, d, (9, 8, 12), B)
            else:
                for g in range(3):
                    r = 27 - 8 * g
                    w.part = "wood"
                    hoop(w, p + d * (24 + 24 * g), d, f, r, 6, 27, 9, (A, W.BLUE) if h % 2 else (C, W.BLUE), tilt=0.5, off=g % 2)
    for i, t in enumerate((-0.86, -0.42, 0.02, 0.30)):            # the traffic is being polite about it
        q = min(ts, key=lambda z: abs(z - t))
        p, d, f, s = at_(q, 0, fold(q) + 26)
        g = at_(q + 0.02, 0, fold(q + 0.02) + 26)[0] - p
        v = W.unit(g)
        n = W.unit(np.cross(v, s))
        n = n if n @ d > 0 else -n
        w.part = "car"
        w.plate(p + n * 17, n, v, (30, 17, 50), (A, B, A, B)[i])
        w.plate(p + n * 33, n, v, (24, 14, 26), W.BLUE)
    for i in range(52):                                           # it was a long road
        t = T0 - 0.04 - 3.1 * i / 52
        p, d, f, s = at_(t, 60 * math.sin(3 * (t - T0)), 0)
        p2 = at_(t - 0.06, 60 * math.sin(3 * (t - 0.06 - T0)), 0)[0]
        v = W.unit(turned(d, p2 - p))
        w.part = "road"
        w.plate(p + d * 18, d, v, (44, 12, 33), C)
        if i % 2:
            w.part = "dash"
            w.plate(p + d * 28, d, v, (6, 5, 20), W.BLUE)

    def clear(d1, x, z):
        t = math.atan2(float(d1 @ F), float(d1 @ UP))
        y = abs(float(d1 @ S)) * R
        return (y < 340 and T0 - 0.08 < t < 0.75) or y < 116

    def put(k, d1, x, z):                                         # the other side has gone very flat
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 4 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k // 4 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 104, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (A if (i // 3 + h // 3) % 2 else C) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else B) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "barrel", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="car")
    land.first(w, "dash", "car", "sheep", "folk", "window", "door", "house", "roof", "wood", "hand", "cuff", "road", "field", "tree", "land", "core", "core")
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
    "whole": look(P(120, -900, 330), P(60, 0, 130), 108, UP),
    "side": look(P(-120, -560, 160), P(0, 0, 110), 112, UP),
    "hand": look(P(110, 250, 480), P(370, 0, 370), 108, UP),
    "along": look(P(230, 230, 400), P(-120, -20, 130), 108, UP),
    "valley": look(at_(tq((3 / 6) ** 0.8), 350, 210)[0], at_(tq((3 / 6) ** 0.8), 0, 90)[0], 110, UP),
    "flat": look(at_(-1.75, 90, 260)[0], at_(-2.4, 0, 30)[0], 110, at_(-1.75)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itiscoming", "cytoplasm": ("Hedgerow", "streams"), "sky": "Noneofyourbusiness"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Charge", 4), ("Llama", "Time", 2), ("Ailurus", "Space", 4), ("Olm", "Mass", 4), ("Tapirus", "Space", 2))]
HIVES = []
