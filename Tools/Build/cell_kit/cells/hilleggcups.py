"""Hills in egg cups, with their hats on to keep them warm.
"""
import math

import numpy as np

import land
import room
import terrain
import world as W

KEY = "hilleggcups"
SEED = 6023
NAME = "Do You Take the Top Off Yours"
DESCRIPTION = "They have put the hills in cups so that they do not roll. Each one has got a little hat. If you take the hat off then there is a village, and it says shut the door. He takes the top off his with one go. She taps hers all the way round. There is one that is upside down and it is only a joke. Every year somebody falls for it."
ORIGIN = {
    "maker": "A hill that would not stay where it was put",
    "today": "The same hills, and they have had their hats washed",
    "needs": "Seventeen new hills in new egg cups round the world, twelve knitted hats, three villages, a spoon, a knife and a joke",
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


GROUND = terrain.Ground("peaks", "haystack", "dome", SEED, UP, (A, B, C))


def rise(d):
    return GROUND.rise(d)


CUPS = [W.unit(np.array(d)) for d in W.fibonacci(17)]
OPEN, TAPPED, JOKE, SLICED = {2, 9, 14}, 6, 11, 4                     # hat off, tapped all the way round, upside down, and done in one go


def egg(q):
    """How wide a hill is, q of the way up it."""
    return 118 * math.sqrt(max(0.0, 1 - (max(0.0, q - 0.12) / 0.90) ** 2.3)) * (1.0 if q > 0.12 else 0.93 + 0.6 * q)


def rest(w):
    clear_of = lambda p, r: all(np.linalg.norm(p - np.asarray(q["pos"])) > r for q in SHOTS.values())
    for k, d in enumerate(CUPS):
        f = turned(d, UP + F * 0.02)
        s = np.cross(d, f)
        low = max(640.0, rise(d) + 34)
        c = d * low
        if not clear_of(d * 850, 210):
            continue
        w.part = "cup"                                                # the cup: a foot, a stalk and a bowl
        for y, r, n, wide, tilt in ((4, 92, 14, 36, 0.9), (20, 58, 10, 34, 0.7), (48, 34, 8, 44, 0.0), (84, 46, 8, 34, -0.7), (112, 82, 12, 44, -0.75), (148, 114, 14, 48, -0.35), (190, 128, 16, 44, -0.08)):
            hoop(w, c + d * y, d, f, r, n, wide, 11, (B,), tilt=tilt)
        hoop(w, c + d * 214, d, f, 131, 18, 13, 19, (W.BLUE,))        # a gold line round the edge
        base = c + d * 176
        if k == JOKE:                                                 # an empty one, the wrong way up, and it's only a joke
            for y, r, n in ((58, 116, 13), (100, 104, 12), (138, 76, 9), (164, 36, 5)):
                hoop(w, base + d * y, d, f, r, n, 44, 10, (A,), tilt=0.3 + (y - 58) / 90)
            for i in range(9):                                        # with a hole in it round the back, where it was eaten
                a = math.tau * i / 9
                p = base + d * (96 + 26 * math.sin(a)) + (f * math.cos(0.30 * math.cos(a)) + s * math.sin(0.30 * math.cos(a))) * 113
                w.part = "crack"
                w.plate(p, f, W.unit(-d * math.cos(a) + s * math.sin(a)), (11, 11, 23), C)
            continue
        top = 0.70 if k in OPEN or k == SLICED else 1.0
        rows = 7
        for h in range(rows):                                         # the hill
            q = (h + 0.5) / rows
            if q > top:
                continue
            r = egg(q)
            n = max(5, round(math.tau * r / 56))
            lean = math.atan2(egg(q - 0.04) - egg(q + 0.04), 0.08 * 240)
            hoop(w, base + d * (34 + 240 * q), d, f, r, n, 240 / rows * 0.98 / max(0.45, math.cos(lean)), 11, (A,), tilt=lean, off=0.5 * (h % 2)) if r > 12 else None
            w.part = "hill"
        w.part = "cup"
        y = 34 + 240 * top
        if k in OPEN or k == SLICED:                                  # the top's off
            for m, r in ((6, 30), (11, 74)):
                for j in range(m):
                    a = math.tau * j / m
                    g = f * math.cos(a) + s * math.sin(a)
                    w.part = "hill"
                    w.plate(base + d * (y - 5) + g * r, d, g, (math.tau * r / m * 0.93, 10, 42), W.BLUE if r < 50 else A)
            if k in OPEN:                                             # and there's a village
                for j in range(3):
                    a = math.tau * j / 3 + k
                    g = f * math.cos(a) + s * math.sin(a)
                    hs(w, base + d * y + g * 50, d, g, W.BLUE, C, 1, 0.52)
                person(w, base + d * y, d, f, C, W.BLUE, (2.6, 1.6), 0.5)
            else:                                                     # and he did it with one go
                q = base + d * (y + 78) + s * 118
                u = W.unit(d + s * 0.9)
                w.part = "hill"
                for z, r, n in ((0, 82, 10), (32, 62, 8), (56, 26, 5)):
                    hoop(w, q + u * z, u, f, r, n, 34, 10, (A,), tilt=0.3 + z / 60)
                w.part = "knife"
                bar(w, base + d * (y + 24) - s * 250, base + d * (y + 24) + s * 40, 3, 13, C)
                w.plate(base + d * (y + 24) + s * 104, d, s, (34, 8, 128), C)
        elif k == TAPPED:                                             # she taps hers all the way round
            for j in range(16):
                a = math.tau * j / 16
                g = f * math.cos(a) + s * math.sin(a)
                w.part = "crack"
                w.plate(base + d * (34 + 240 * 0.72 + 8 * (-1) ** j) + g * (egg(0.72) + 10), g, W.unit(np.cross(d, g) + d * 0.7 * (-1) ** j), (10, 9, 40), C)
            q = base + d * 262 + f * 118
            w.part = "spoon"
            bar(w, q + d * 26 + f * 34, q + d * 74 + f * 200, 3, 13, C)
            hoop(w, q, W.unit(d + f * 0.4), f, 26, 8, 14, 22, (C,), tilt=0.7)
        else:                                                         # a hat, with a bobble
            for h, (z, r, n) in enumerate(((168, 109, 12), (200, 102, 11), (232, 84, 10), (262, 60, 8), (288, 32, 5))):
                w.part = "hat"
                hoop(w, base + d * z, d, f, r, n, 32, 12, (C if h else W.BLUE,), tilt=0.12 + 0.24 * h, off=0.5 * (h % 2))
            w.part = "bobble"
            puff(w, base + d * 322, d, f, 25, C, "bobble", tile=0.8, n=9, alt=C)
        if k in OPEN:                                                 # the hat that came off it
            q = c + s * 190 + d * 60
            u = W.unit(d * 0.5 + s)
            for h, (z, r, n) in enumerate(((0, 104, 12), (32, 94, 11), (62, 66, 9), (88, 34, 5))):
                w.part = "hat"
                hoop(w, q + u * z, u, f, r, n, 32, 12, (C if h else W.BLUE,), tilt=0.14 + 0.28 * h, off=0.5 * (h % 2))
    for k in range(7):                                                # him, and her, and everybody waiting for theirs
        d = W.unit(CUPS[(3 * k + 1) % 17] + CUPS[(3 * k + 4) % 17] * 0.8 + F * 0.05)
        c = d * (rise(d) + 5)
        if clear_of(c, 130) and max(float(d @ q) for q in CUPS) < 0.975:
            person(w, c, d, turned(d, CUPS[(3 * k + 1) % 17]), C, W.BLUE, (0.9, 2.2) if k % 2 else (0.5, 0.5), 1.3)
    GROUND.scatter(w, clear_of)
    ground(w, rise, 48, GROUND.paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    rest(w)
    core(w)
    land.first(w, "spoon", "crack", "knife", "bobble", "hat", "cup", "hill", "hall", "tree1", "prop", "window", "out", "house", "roof", "door", "tree", "land", "core")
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
    "whole": look(F * -1500 - S * 67 + UP * 758, UP * 0, 72, UP),
    "village": look(CUPS[9] * 1190 + turned(CUPS[9], UP) * 190, CUPS[9] * 960, 80, UP),
    "between": look(W.unit(F * 0.94 + S * 0.23 - UP * 0.26) * 960, UP * 260 - S * 120, 94, UP),
    "taps": look(CUPS[6] * 1010 + turned(CUPS[6], UP) * 330 + np.cross(CUPS[6], UP) * 160, CUPS[6] * 900, 86, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Knitting", "cytoplasm": ("Kitchen", "even"), "sky": "Dawn"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rosette", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Quetzal", "Time", 4), ("Casuarius", "Mass", 2), ("Buceros", "Space", 4), ("Argusianus", "Charge", 4), ("Styracosaurus", "Mass", 2))]
HIVES = []
