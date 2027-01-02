"""Three floors of clouds round the inside of the sky, with balconies, and a big drop in the middle.
"""
import math

import numpy as np

import land
import room
import terrain
import world as W

KEY = "cloudgallery"
SEED = 5955
NAME = "The Fluffy Ones Are on Two"
DESCRIPTION = "The clouds are on three floors and it is all balconies. You go up by the moving stairs. The rain is in the basement and they do not like you to touch it. She has been in here since ten. She only came in for a small one, for over the garden, and he is sitting on the bench with all the bags."
ORIGIN = {
    "maker": "a department store, it was looking for bigger premises",
    "today": "sale must end",
    "needs": "a small one, for over the garden, in white",
}
G0 = 440.0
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


GROUND = terrain.Ground("wheel", "parasol", "shop", SEED, UP, (A, B, C))


def rise(d):
    return GROUND.rise(d)


FLOORS = ((-400.0, 800.0, 985.0), (30.0, 860.0, 1080.0), (450.0, 780.0, 975.0))          # how high each floor is, its edge, its wall


def cloud(w, c, u, f, k, hue, seed):
    """One of the ones for sale: five round lumps and a flat bottom, on a stand with a ticket."""
    s = np.cross(u, f)
    for j, (x, y, r) in enumerate(((-50, 44, 26), (-18, 62, 36), (22, 58, 32), (54, 42, 24), (2, 36, 30))):
        puff(w, c + (s * x + u * (y + 34)) * k, u, f, r * k, hue, "cloud", seed + j, 0.66, 11, hue)
    w.part = "stand"
    w.plate(c + u * 12 * k, u, f, (104 * k, 18, 62 * k), C)
    w.plate(c + (u * 26 + f * 38) * k, W.unit(f + u * 0.5), s, (22 * k, 7, 36 * k), B)


def rest(w):
    clear_of = lambda p, r: all(np.linalg.norm(p - np.asarray(q["pos"])) > r for q in SHOTS.values())
    at = lambda a, r, y: (F * math.cos(a) + S * math.sin(a)) * r + UP * y
    for i, (y, r0, r1) in enumerate(FLOORS):
        rows = 3
        for h in range(rows):                                         # the floor
            r = r0 + (r1 - r0) * (h + 0.5) / rows
            n = round(math.tau * r / 86)
            for j in range(n):
                a = math.tau * (j + 0.5 * (h % 2)) / n
                w.part = "floor"
                w.plate(at(a, r, y), UP, at(a, 1, 0), (math.tau * r / n * 0.95, 13, (r1 - r0) / rows * 0.95), (A, C, A)[i] if h else W.BLUE)
        n = round(math.tau * r0 / 92)
        for j in range(n):                                            # and the balcony: a rail to lean on, and uprights
            a = math.tau * (j + 0.5) / n
            w.part = "rail"
            w.plate(at(a, r0 - 4, y + 56), UP, np.cross(UP, at(a, 1, 0)), (17, 11, math.tau * r0 / n * 0.97), B)
            w.plate(at(a, r0 - 4, y + 28), at(a, 1, 0), UP, (11, 9, 42), B)
            w.plate(at(a, r0 - 10, y - 20), at(a, 1, 0), UP, (math.tau * r0 / n * 0.95, 11, 24), C if i != 1 else A)
        for k in range(18):                                           # what they've got in
            a = math.tau * (k + 0.5 * (i % 2)) / 18
            c, f = at(a, r1 - 62, y + 8), -at(a, 1, 0)
            if not clear_of(c + UP * 60, 130) or np.linalg.norm(c + UP * 130) > 1140:
                continue
            if k % 3 == 2:                                            # somebody having a look, and somebody who isn't
                person(w, c + f * 60 + np.cross(UP, f) * 40, UP, -f, C if i != 1 else B, W.BLUE, (0.4, 1.9), 1.1)
                person(w, c + f * 70 - np.cross(UP, f) * 40, UP, f, B, W.BLUE, (0.3, 0.3), 1.0)
            else:
                cloud(w, c, UP, f, 0.92, W.BLUE, 7 * k + i)
                if i == 0:                                            # these ones are rain
                    for g in range(7):
                        w.part = "rain"
                        w.plate(c + np.cross(UP, f) * (g - 3) * 15 + UP * (28 + 9 * (g % 3)) + f * 30, f, UP, (6, 6, 25), A)
    for m in range(12):                                               # what holds it all up
        a = math.tau * m / 12 + 0.13
        for (y0, r0, _a), (y1, r1, _b) in zip(FLOORS, FLOORS[1:]):
            w.part = "pillar"
            bar(w, at(a, r0 + 16, y0 + 10), at(a, r1 + 16, y1 - 34), 6, 24, C)
    for m in range(6):                                                # the moving stairs
        i = m % 2
        (y0, r0, _a), (y1, r1, _b) = FLOORS[i], FLOORS[i + 1]
        a0 = math.tau * m / 6 + 0.35
        n = 19
        for h in range(n):
            g = (h + 0.5) / n
            a = a0 + 0.62 * g
            c = at(a, r0 + (r1 - r0) * g - 52, y0 + (y1 - y0) * g + 8)
            v = np.cross(UP, at(a, 1, 0))
            w.part = "stair"
            w.plate(c, UP, v, (62, 9, 29), W.BLUE)
            for e in (-1, 1):
                w.part = "belt"
                w.plate(c + at(a, 1, 0) * 38 * e + UP * 38, W.unit(UP - v * 0.75), W.unit(v + UP * 0.75), (12, 12, 38), B)
            if h % 6 == 3:
                person(w, c + UP * 7, UP, v, (C, A)[m % 2], W.BLUE, (1.2, 0.4), 0.95)
    for k in range(9):                                                # and one that's got out
        t = 2.4 * k
        cloud_at = at(t, 330 + 28 * k, 690 + 20 * (k % 3))
        if k % 4 == 0 and clear_of(cloud_at, 150):
            for j, (x, z, r) in enumerate(((-60, 0, 40), (0, 22, 58), (62, 4, 44))):
                puff(w, cloud_at + at(t + 1.57, 1, 0) * x + UP * z, UP, at(t, 1, 0), r, W.BLUE, "cloud", k + j, 0.66, 13, W.BLUE)
    d = W.unit(UP + F * 0.10)                                         # him, on the bench, with the bags
    p, f = d * (rise(d) + 6), turned(d, F)
    s = np.cross(d, f)
    w.part = "bench"
    w.plate(p + d * 34, d, f, (190, 12, 56), C)
    for e in (-1, 1):
        w.plate(p + d * 16 + s * 70 * e, s, d, (30, 12, 46), C)
    person(w, p + d * 34, d, f, A, W.BLUE, (0.6, 0.6), 1.7)
    for j in range(7):
        q = p + s * (62 + 21 * (j % 3)) * (1 if j % 2 else -1) + d * (62 + 5 * (j % 3)) + f * (12 * (j % 3) - 12)
        w.part = "bag"
        w.plate(q, f, d, (34, 22, 42), (B, W.BLUE)[j % 2])
        w.plate(q + d * 28, f, s, (9, 6, 20), C)
    gold = math.pi * (3 - math.sqrt(5))
    for k in range(20):
        t, q = 0.35 + 1.2 * math.sqrt((k + 0.5) / 20), gold * k
        d = UP * math.cos(t) + at(q, 1, 0) * math.sin(t)
        if clear_of(d * 540, 110):
            person(w, d * (rise(d) + 6), d, turned(d, at(q + 2, 1, 0) + UP * 0.1), (B, C)[k % 2], W.BLUE, (0.4, 1.3), 1.25)
    GROUND.scatter(w, clear_of, 60)
    ground(w, rise, 48, GROUND.paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "folk", "bag", "bench", "stand", "belt", "stair", "rail", "pillar", "cloud", "rain", "floor", "hall", "tree1", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core")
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
    "whole": look(F * 640 + UP * 690, -F * 520 + UP * 60, 112, UP),
    "floortwo": look(F * 690 + UP * 260 - S * 230, -S * 960 + F * 100 + UP * 120, 104, UP),
    "bench": look(F * 330 + UP * 640 - S * 150, UP * 540 - F * 60, 100, UP),
    "basement": look(-F * 560 - UP * 160 + S * 330, -F * 900 - UP * 330 - S * 260, 108, UP),
    "stairs": look(S * 620 + UP * 260 - F * 200, S * 700 + UP * 240 - F * 1000, 108, UP),
    "down": look(-F * 330 + UP * 960, F * 600 - UP * 100, 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Tracery", "cytoplasm": ("Parade", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rhamphorhynchus", "Charge", 4), ("Yi", "Mass", 4), ("Microraptor", "Time", 4), ("Drongo", "Space", 4), ("Draco", "Time", 4))]
HIVES = []
