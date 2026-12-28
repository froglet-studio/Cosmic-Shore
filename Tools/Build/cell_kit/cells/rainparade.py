"""Somebody who has come to rain on a parade, with his own cloud, and a chair
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "rainparade"
SEED = 5402
NAME = "Have You Got a Licence for That"
DESCRIPTION = "There is a parade. It has got a band and a big paper swan. And there is a man who has come to rain on it. He has brought his own cloud, it is on a string, and he has got a folding chair and a flask. He has set it up over the trombones. The swan is not looking well."
ORIGIN = {
    "maker": "a Mister Pocock, he sent off for it",
    "today": "one parade, one cloud, and a folding chair",
    "needs": "a swan that does not mind the wet",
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
    AX = W.unit(S * 0.94 + UP * 0.30)                             # left right left right. is that a SPOT. I felt a spot. left right left
    a1 = turned(AX, UP)
    a2 = np.cross(AX, a1)
    a2 = a2 if a2 @ F > 0 else -a2
    dk = lambda a, y: W.unit((a1 * math.cos(a) + a2 * math.sin(a)) * math.cos(y) + AX * math.sin(y))
    N = 84
    for i in range(N):
        a = math.tau * i / N
        for j in range(-3, 4):
            d = dk(a, 0.083 * j)
            w.part = "road"
            w.plate(d * (rise(d) + 7), d, dk(a + 0.02, 0.083 * j) - d, (0.083 * 480 * 0.95, 13, math.tau * 478 / N * 0.97), W.BLUE if (i % 6 < 3) == (abs(j) == 3) and abs(j) == 3 else (B if abs(j) == 3 else (C if (i // 2) % 2 else W.BLUE)))
    AC = 0.42                                                     # it's only got the one setting. it's got a STRING. he's let it out a bit over the trombones
    CD = dk(AC, 0)
    c1 = turned(CD, AX)
    c2 = np.cross(CD, c1)
    for i in range(17):
        rr = 24 + 47 * i
        if rr > 640:
            break
        n = max(7, round(math.tau * rr / 62))
        for g in range(n):
            a = math.tau * (g + 0.5 * (i % 2)) / n
            o1 = c1 * math.cos(a) + c2 * math.sin(a)
            edge = 560 + 70 * math.sin(5 * a) + 34 * math.sin(9 * a + 1)
            if rr > edge:
                continue
            bump = 30 * math.sin(rr / 44) * math.sin(4 * a + rr / 90)
            for side in (0, 1):
                puff = 105 * math.sqrt(max(0, 1 - (rr / edge) ** 2)) * side
                rad = 872 + bump + puff
                h = math.sqrt(rad ** 2 - min(rr, 700) ** 2 * 0.72)
                p = CD * h + o1 * rr
                if not clear_of(p, 90) or np.linalg.norm(p) > 1120:
                    continue
                w.part = "cloud"
                w.plate(p, W.unit(CD * (1 if side else -1) + o1 * (0.4 * rr / 560 + 0.3 * math.cos(rr / 44))), o1, (math.tau * rr / n * 0.95, 17, 46), (A if (g + i) % 5 else W.BLUE) if side == 0 else (W.BLUE if (g + i) % 3 else A))
    for m in range(170):                                          # and it's only on THEM. it's stopped at the kerb. it's gone round a bus
        rr = 520 * math.sqrt((m + 0.5) / 170)
        a = gold * m
        o1 = c1 * math.cos(a) + c2 * math.sin(a)
        d = W.unit(CD * 700 + o1 * rr)
        for h in range(3):
            r1 = 560 + 95 * h + 47 * ((m * 7) % 5) / 2.5
            p = d * r1
            if clear_of(p, 70) and r1 < 790:
                w.part = "rain"
                w.plate(p, turned(d, c1), d, (9, 9, 56), W.BLUE if (m + h) % 3 else A)
    def march(a, y, k, hue, hat, what):
        d = dk(a, y)
        f = W.unit(dk(a + 0.02, y) - dk(a - 0.02, y))
        s = np.cross(d, f)
        p = d * (rise(d) + 14)
        if not clear_of(p + d * 60, 120):
            return
        w.part = "folk"
        person(w, p, d, f, hue, hat, (1.5, 1.3), k)
        b = p + d * 58 * k + f * 30 * k
        if what == 0:                                             # a trombone. it's filling UP
            rod(b + s * 8, b + s * 8 + f * 120 * k + d * 16, 9, (C, W.BLUE), "horn", 26)
            hoop(w, b + s * 8 + f * 132 * k + d * 18, f, d, 21 * k, 8, 20, 9, (C,))
        elif what == 1:                                           # the big drum
            w.part = "drum"
            hoop(w, b + f * 24 - d * 4, s, d, 45 * k, 12, 42, 12, (C, C, W.BLUE))
            for e in (-1, 1):
                w.plate(b + f * 24 - d * 4 + s * 22 * e, s, d, (62 * k, 7, 62 * k), W.BLUE)
        elif what == 2:
            rod(b, b + d * 92 * k, 8, (W.BLUE,), "horn", 30)
            for h in range(3):
                w.part = "horn"
                w.plate(b + d * (62 + 0 * h) * k - f * (18 + 27 * h) + s * 6 * math.sin(2 * h), W.unit(s + f * 0.3 * math.cos(2 * h)), d, (26, 7, 52 * k), (B, C)[int(a * 7) % 2] if h != 1 else W.BLUE)
    for g in range(44):
        a = 0.95 + 0.118 * g
        if 1.72 < a < 2.55:
            continue
        for q in (-1, 0, 1):
            march(a, 0.115 * q, 1.12, (B, B, W.BLUE)[(g // 4) % 3], C, (0, 1, 2, 0)[(g // 3) % 4] if (g + q) % 2 == 0 or (g // 3) % 4 == 0 else 3)
    d = dk(2.13, 0)                                               # that's the swan. it's PAPER. it took the infants since January. oh, its neck's going
    f = W.unit(dk(2.15, 0) - dk(2.11, 0))
    s = np.cross(d, f)
    p = d * (rise(d) + 34)
    for h in range(9):
        z = (h - 4) / 4.5
        w.part = "swan"
        hoop(w, p + f * 27 * (h - 4) + d * (62 + 16 * z * z), f, d, 74 * math.sqrt(1 - z * z * 0.9), 11, 26, 13, (W.BLUE, W.BLUE, B))
    for e in (-1, 1):
        for h in range(4):
            for q in range(3):
                w.part = "swan"
                w.plate(p + d * (92 + 25 * h) + s * (72 + 15 * h) * e + f * (42 - 44 * q - 12 * h), W.unit(s * e + d * 0.4), W.unit(-f + d * 0.4), (24, 9, 46), W.BLUE if q < 2 else B)
    nk = [p + f * 104 + d * 92, p + f * 158 + d * 158, p + f * 168 + d * 232, p + f * 206 + d * 268, p + f * 252 + d * 238, p + f * 264 + d * 188]
    for q0, q1 in zip(nk, nk[1:]):
        limb(q0, q1, 24, 21, 3, (W.BLUE, B), "swan")
    w.part = "swan"
    w.plate(nk[-1] - d * 28 + f * 6, f, d, (24, 21, 42), C)
    for e in (-1, 1):
        w.plate(nk[-1] + s * 22 * e + d * 8, s, d, (13, 8, 13), B)
        for b in (-1, 1):
            hoop(w, p + s * 56 * e + f * 78 * b - d * 10, s, d, 25, 8, 16, 10, (B, C))
    dm = dk(AC - 0.62, 0.36)                                      # him. he's got a flask. he's got a RAINCOAT on, that's how you know. he's waving
    f = W.unit(CD - dm * (CD @ dm))
    s = np.cross(dm, f)
    p = dm * (rise(dm) + 8)
    for h in range(3):
        w.part = "chair"
        w.plate(p + f * (24 - 34 * h) + dm * (30 + 22 * h), W.unit(dm + f * 0.62), s, (38, 11, 74), B if h % 2 else W.BLUE)
    for e in (-1, 1):
        w.plate(p + s * 42 * e + dm * 36, s, W.unit(dm - f * 0.7), (13, 10, 118), B)
        w.plate(p + s * 42 * e + dm * 26 + f * 5, s, W.unit(dm + f * 0.6), (13, 10, 70), B)
    w.part = "folk"
    person(w, p + dm * 34 - f * 4, dm, f, C, B, (2.7, 1.2), 1.6)
    q0 = p + dm * 130 + s * 52
    q1 = CD * 838 - c1 * 0 + W.unit(dm - CD * (dm @ CD)) * 330
    for g in range(15):
        x = (g + 0.5) / 15
        z = q0 + (q1 - q0) * x - dm * 40 * math.sin(math.pi * x)
        w.part = "string"
        w.plate(z, turned(W.unit(q1 - q0), dm), q1 - q0, (8, 8, np.linalg.norm(q1 - q0) / 15 * 0.98), C)
    for m in range(70):                                           # hooray. hooray. it's GOOD, isn't it. can you see. I can see a flask
        a = math.tau * (m // 2) / 35 + 0.05
        y = (0.42 + 0.10 * (m % 3) / 2) * (1 if m % 2 else -1)
        d = dk(a, y)
        if not clear_of(d * 550, 115) or np.linalg.norm(d - dm) < 0.24:
            continue
        w.part = "folk"
        person(w, d * (rise(d) + 8), d, W.unit(-AX * y - d * (-AX * y @ d)), (A, C, W.BLUE)[m % 3], (C, B, A)[m % 3], (2.7, 0.4) if m % 2 else (2.5, 2.5), 1.0 + 0.1 * (m % 3))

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
    land.first(w, "swan", "horn", "drum", "chair", "folk", "string", "rain", "road", "cloud", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core", "core")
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
    "whole": look(-F * 520 + UP * 470 + S * 420, F * 330 + UP * 640 - S * 40, 104, UP),
    "swan": look(F * 860 - UP * 40 - S * 430, F * 500 - UP * 300 + S * 90, 84, UP),
    "up": look(-F * 210 - S * 330 + UP * 480, UP * 900 + F * 160, 112, F),
    "east": look(S * 512 + UP * 284 + F * 10, S * 560 + F * 660 + UP * 60, 110, UP),
    "dry": look(-F * 330 + UP * 500 + S * 230, -F * 700 - UP * 160, 104, UP),
    "under": look(F * 420 - UP * 420 - S * 160, -F * 300 - UP * 760, 110, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Isitmeantobethiscold", "cytoplasm": ("Puddle", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
