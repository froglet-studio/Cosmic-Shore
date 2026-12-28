"""They were here last year too.
"""
import math

import numpy as np

import land
import world as W

KEY = "roadworks"
SEED = 1831
NAME = "Expect Delays Until Spring"
DESCRIPTION = "One road goes round the world, and all of it is being dug up. Follow the cones down the one lane that is open, past a hole with the pipes showing, two great diggers with their buckets in the air, a roller, a lorry tipping out gravel and a machine laying a black ribbon of road, and past everybody who has stopped to lean on a shovel. At the far end is the queue."
ORIGIN = {
    "maker": "the council, in partnership with the other council",
    "today": "roads here are finished and moving (Rush Hour, Woven Roads)",
    "needs": "four hundred cones, and no explanation",
}
H = W.frame([0.24, 0.93, 0.28], [0.95, -0.19, -0.25])
A = H[:, 1]
G0 = 502.0                                                       # high, so that there is something to dig down into


def at(e, y=0.0, h=0.0):
    """A point over the road: e round the world, y across it (toward A), h above it."""
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    q = y / G0
    d = o * math.cos(q) + A * math.sin(q)
    return d * (G0 + h)


class Spot:
    """A flat piece of road to stand a machine on: x along the road, y across it, z up."""

    def __init__(self, e, y=0.0, turn=0.0, big=1.0):
        self.u = W.unit(at(e, y))
        go = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
        ac = np.cross(self.u, go)
        self.x = go * math.cos(turn) + ac * math.sin(turn)
        self.y = np.cross(self.u, self.x)
        self.o = self.u * (G0 - 8)
        self.q = big

    def __call__(self, x, y, z):
        return self.o + (self.x * x + self.y * y + self.u * z) * self.q

    def d(self, x, y, z):
        return self.x * x + self.y * y + self.u * z

    def box(self, w, c, size, hue, tip=0.0):
        """A box with its long side along x, tipped nose up by `tip`: a prism to each of its layers."""
        x, y, z = c
        lx, ly, lz = size
        v = self.d(math.cos(tip), 0, math.sin(tip))
        n = self.d(-math.sin(tip), 0, math.cos(tip))
        w.plate(self(x, y, z), n, v, (ly * self.q, lz * self.q, lx * self.q), hue)

    def bar(self, w, a, b, wide, hue, thick=None):
        p, q = self(*a), self(*b)
        v = q - p
        n = W.unit(np.cross(v, self.y)) if np.linalg.norm(np.cross(v, self.y)) > 1e-6 else self.u
        w.plate((p + q) / 2, n, v, (wide * self.q, (thick or wide) * self.q, np.linalg.norm(v) * 0.96), hue)


def track(w, s, y, long, high, hue):
    """A crawler track: links round a long loop."""
    r = high / 2
    straight = long - high
    loop = 2 * straight + math.tau * r
    n = round(loop / 17)
    for i in range(n):
        t = loop * i / n
        if t < straight:
            x, z, a = t - straight / 2, high, 0.0
        elif t < straight + math.pi * r:
            q = (t - straight) / r
            x, z, a = straight / 2 + r * math.sin(q), r + r * math.cos(q), -q
        elif t < 2 * straight + math.pi * r:
            x, z, a = straight / 2 - (t - straight - math.pi * r), 0.0, math.pi
        else:
            q = (t - 2 * straight - math.pi * r) / r
            x, z, a = -straight / 2 - r * math.sin(q), r - r * math.cos(q), math.pi - q
        w.plate(s(x, y, z), s.d(math.sin(-a) * -1, 0, math.cos(a)), s.d(0, 1, 0), (loop / n * 0.88 * s.q, 7 * s.q, 34 * s.q), hue)
    for i in range(4):
        w.plate(s((i - 1.5) * straight / 3.2, y, r), s.d(0, 1, 0), s.d(1, 0, 0), (high * 0.55 * s.q, 24 * s.q, high * 0.55 * s.q), W.BLUE)


def digger(w, e, y, turn, swing, hue, trim, dip):
    base = Spot(e, y, turn, 1.0)
    w.part = "digger"
    for z in (-1, 1):
        track(w, base, 48 * z, 172, 44, W.BLUE)
    s = Spot(e, y, turn + swing, 1.0)
    s.box(w, (0, 0, 57), (70, 70, 14), trim)
    for i in range(3):                                           # the body
        s.box(w, (-34, 0, 74 + 21 * i), (112 - 6 * i, 112, 19), hue)
    s.box(w, (-96, 0, 85), (16, 104, 38), trim)
    for (x, wide) in ((26, 8), (72, 8)):                         # the cab
        for q in (-1, 1):
            s.bar(w, (x, 34 + 20 * q, 68), (x, 34 + 20 * q, 140), wide, hue)
    s.box(w, (49, 34, 145), (66, 54, 9), hue)
    s.box(w, (49, 34, 70), (60, 50, 8), hue)
    s.box(w, (40, 34, 92), (18, 18, 34), trim)                   # and who is in it
    s.box(w, (42, 34, 117), (12, 12, 12), W.BLUE)
    # boom, stick, bucket
    k0, k1, k2 = (30, -18, 84), (150, -18, 232 - 40 * dip), (262, -18, 176 - 128 * dip)
    mid = (84, -18, 196 - 20 * dip)
    s.bar(w, k0, mid, 26, hue, 22)
    s.bar(w, mid, k1, 24, hue, 20)
    s.bar(w, (k1[0] - 16, -18, k1[2] + 9), k2, 20, hue, 17)
    s.bar(w, (52, -18, 92), (112, -18, 194 - 26 * dip), 8, W.BLUE)
    s.bar(w, (112, -18, 234 - 30 * dip), (172, -18, 238 - 58 * dip), 8, W.BLUE)
    c = np.array(k2)
    for i in range(6):
        q = 0.5 + 0.52 * i
        w.plate(s(c[0] - 2 + 31 * math.cos(q + 1.2), -18, c[2] - 32 + 31 * math.sin(q + 1.2)), s.d(math.cos(q + 1.2), 0, math.sin(q + 1.2)), s.d(0, 1, 0), (16, 7, 62), trim)
    for z in (-1, 1):
        w.plate(s(c[0] - 6, -18 + 34 * z, c[2] - 32), s.d(0, 1, 0), s.d(1, 0, 0), (40, 6, 42), trim)
    q = 0.5 + 0.52 * 5 + 1.2
    for i in range(5):
        w.plate(s(c[0] - 2 + 40 * math.cos(q + 0.42), -18 + (i - 2) * 13, c[2] - 32 + 40 * math.sin(q + 0.42)), s.d(math.cos(q), 0, math.sin(q)), s.d(-math.sin(q), 0, math.cos(q)), (7, 6, 17), W.BLUE)


def drum(w, s, x, y, z, r, wide, hue, n=12):
    for i in range(n):
        q = math.tau * i / n
        w.plate(s(x + r * math.cos(q), y, z + r * math.sin(q)), s.d(math.cos(q), 0, math.sin(q)), s.d(0, 1, 0), (math.tau * r / n * 0.92 * s.q, 8 * s.q, wide * s.q), hue)


def wheel(w, s, x, y, r, hue):
    drum(w, s, x, y, r, r - 4, 20, W.BLUE, 9)
    w.plate(s(x, y, r), s.d(0, 1, 0), s.d(1, 0, 0), (r * s.q, 22 * s.q, r * s.q), hue)


def roller(w, e, y, hue, trim):
    s = Spot(e, y, 0.0, 1.15)
    w.part = "machine"
    drum(w, s, 62, 0, 37, 36, 86, W.BLUE, 14)
    drum(w, s, -62, 0, 37, 36, 86, W.BLUE, 14)
    for z in (-1, 1):
        s.box(w, (62, 50 * z, 48), (56, 8, 16), hue)
        s.box(w, (-62, 50 * z, 48), (56, 8, 16), hue)
    s.box(w, (0, 0, 60), (62, 78, 34), hue)
    s.box(w, (52, 0, 88), (66, 76, 14), hue)
    s.box(w, (-52, 0, 88), (66, 76, 14), hue)
    for x in (-34, 22):
        for z in (-1, 1):
            s.bar(w, (x, 32 * z, 96), (x, 32 * z, 158), 6, trim)
    s.box(w, (-6, 0, 163), (82, 84, 8), hue)
    s.box(w, (-10, 0, 108), (16, 22, 34), trim)
    s.box(w, (-8, 0, 133), (13, 13, 13), W.BLUE)


def lorry(w, e, y, turn, hue, trim):
    s = Spot(e, y, turn, 1.2)
    w.part = "machine"
    for x in (76, -22, -62):
        for z in (-1, 1):
            wheel(w, s, x, 34 * z, 19, trim)
    s.box(w, (6, 0, 39), (190, 40, 10), W.BLUE)
    for i in range(3):
        s.box(w, (84, 0, 56 + 21 * i), (46 - 8 * (i > 1), 74, 19), hue if i != 1 else trim)
    tip = 0.62                                                   # tipping
    v, n = s.d(math.cos(tip), 0, math.sin(tip)), s.d(-math.sin(tip), 0, math.cos(tip))
    p = s(-86, 0, 46)
    for i in range(3):
        w.plate(p + v * (24 + 46 * i) * s.q, n, v, (76 * s.q, 7 * s.q, 43 * s.q), hue)
        for z in (-1, 1):
            w.plate(p + v * (24 + 46 * i) * s.q + n * 23 * s.q + s.y * 40 * z * s.q, s.y, v, (40 * s.q, 6 * s.q, 43 * s.q), hue)
    w.plate(p + v * 143 * s.q + n * 23 * s.q, v, s.y, (40 * s.q, 6 * s.q, 74 * s.q), hue)
    s.bar(w, (26, 0, 44), (12, 0, 102), 9, W.BLUE)
    w.part = "gravel"
    rng = np.random.default_rng(SEED)
    for i in range(46):
        q = i / 46
        c = s(-92 - 40 * q + rng.uniform(-9, 9), rng.uniform(-30, 30), 52 * (1 - q) ** 1.4 + 8 + rng.uniform(0, 8))
        t = W.unit(rng.normal(size=3))
        b, _ = W.tangent_pair(t)
        w.plate(c, t, b, (11, 9, 12), W.TEAMS[i % 3] if i % 3 else W.BLUE)


def paver(w, e, y, hue, trim):
    """The machine that lays the ribbon."""
    s = Spot(e, y, 0.0, 1.25)
    w.part = "machine"
    for z in (-1, 1):
        track(w, s, 30 * z, 92, 28, W.BLUE)
    s.box(w, (-4, 0, 48), (100, 80, 26), hue)
    s.box(w, (-20, 0, 72), (52, 70, 18), trim)
    for z in (-1, 1):                                            # the hopper
        w.plate(s(72, 34 * z, 58), s.d(0, -z, 0.7), s.d(1, 0, 0), (52 * s.q, 6 * s.q, 54 * s.q), hue)
        for x in (-38, 14):
            s.bar(w, (x, 30 * z, 82), (x, 30 * z, 136), 6, trim)
        s.box(w, (-30, 14 * z, 98), (14, 18, 30), W.TEAMS[1] if z > 0 else W.TEAMS[2])
        s.box(w, (-29, 14 * z, 120), (11, 11, 11), W.BLUE)
    s.box(w, (-12, 0, 140), (84, 82, 7), hue)
    s.box(w, (-78, 0, 12), (24, 132, 20), trim)                  # the screed


def cone(w, p, u, tall, hue):
    a, b = W.tangent_pair(u)
    w.plate(p + u * 3, u, a, (tall * 0.62, 4, tall * 0.62), hue)
    for h, r, long, h2 in ((0.24, 0.42, 0.32, hue), (0.55, 0.28, 0.24, W.BLUE), (0.84, 0.16, 0.28, hue)):
        w.plate(p + u * tall * h, a, u, (tall * r, tall * r, tall * long), h2)


def cones(w):
    """The one lane that is open."""
    w.part = "cone"
    n = 104
    for i in range(n):
        e = math.tau * i / n
        for y in (LANE(e) - 36, LANE(e) + 36):
            p = at(e, y, -9)
            cone(w, p, W.unit(p), 36, W.TEAMS[2])


def LANE(e):
    """Where the open lane is, across the road."""
    return 96 * math.sin(e * 2 + 0.6) * (1 - 0.25 * math.sin(3 * e))


def road(w):
    n = 112
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        long = math.tau * G0 / n
        go = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
        lane = LANE(e)
        w.part = "lane"
        for y in (-20, 20):                                      # the lane that is open, in a colour of its own
            p = at(e, lane + y, -14)
            w.plate(p, W.unit(p), go, (37, 6, long * 0.96), W.TEAMS[0])
        w.part = "road"
        for j in range(-5, 6):
            y = 36 * j
            if abs(y - lane) < 57 or in_hole(e, y):
                continue
            p = at(e, y, -17)
            fresh = 3.65 < e < 4.62 and 18 < y < 150
            w.plate(p, W.unit(p), go, (33.5, 6, long * 0.95), W.TEAMS[1] if fresh else W.BLUE)
        w.part = "kerb"
        for y in (-204, 204):
            p = at(e, y, -8)
            w.plate(p, W.unit(p), go, (15, 16, long * 0.94), W.TEAMS[1] if i % 2 else W.TEAMS[2])


HOLES = ((0.42, 1.18, -190, -24), (2.72, 3.22, 20, 190))


def in_hole(e, y):
    return any(e0 < e < e1 and y0 < y < y1 for e0, e1, y0, y1 in HOLES)


def holes(w):
    """Everything that was under the road, with nobody sure whose it is."""
    for h, (e0, e1, y0, y1) in enumerate(HOLES):
        n = round((e1 - e0) * G0 / 38)
        for i in range(n):
            e = e0 + (e1 - e0) * (i + 0.5) / n
            go = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            long = (e1 - e0) * G0 / n
            w.part = "hole"
            for y in (y0, y1):
                p = at(e, y, -44)
                w.plate(p, A, go, (54, 7, long * 0.94), W.TEAMS[2])
            m = round((y1 - y0) / 34)
            for j in range(m):
                p = at(e, y0 + (y1 - y0) * (j + 0.5) / m, -74)
                w.plate(p, W.unit(p), go, (31, 6, long * 0.93), W.BLUE)
        m = round((y1 - y0) / 34)
        for e in (e0, e1):
            go = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            for j in range(m):
                p = at(e, y0 + (y1 - y0) * (j + 0.5) / m, -44)
                w.plate(p, go, A, (54, 7, 31), W.TEAMS[2])
        w.part = "pipe"
        mid = (y0 + y1) / 2
        for y, r, hue, lift in ((mid - 44, 22, W.TEAMS[0], -42), (mid + 6, 13, W.TEAMS[1], -34), (mid + 44, 17, W.TEAMS[2], -46)):
            pts = [at(e, y + 10 * math.sin(6 * e + y), lift) for e in np.linspace(e0 + 0.02, e1 - 0.02, 30)]
            land.tube(w, np.array(pts), lambda f, r=r: r * 0.86, 6, 36.0, lambda k, i, n, hue=hue: W.BLUE if k % 5 == 4 else hue, 5)
        w.part = "barrier"                                       # so that nobody else falls in
        n = round((e1 - e0) * G0 / 58)
        for i in range(n):
            e = e0 + (e1 - e0) * (i + 0.5) / n
            go = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            for y in (y0 - 14 if h else y1 + 14,):
                p = at(e, y, 0)
                u = W.unit(p)
                for q in range(4):
                    w.plate(p + u * 34 + go * (q - 1.5) * 13, A, go, (13, 5, 12.4), W.TEAMS[2] if q % 2 else W.TEAMS[1])
                for x in (-1, 1):
                    w.plate(p + u * 10 + go * 21 * x, A, u, (6, 6, 34), W.BLUE)


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def crew(w):
    """Nine to watch and one to dig."""
    spots = [(0.33, -60), (0.30, -100), (0.36, -140), (1.28, -70), (1.25, -120), (1.32, -165), (2.60, 60), (2.64, 110), (2.58, 160), (3.34, 80), (3.38, 130), (4.72, 60), (4.75, 120), (5.30, -60)]
    for i, (e, y) in enumerate(spots):
        if abs(y - LANE(e)) < 52:
            y += 90 if y > LANE(e) else -90
        p = at(e, y, -12)
        u = W.unit(p)
        go = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
        f = go if i % 14 in (0, 1, 2, 6, 7, 8) else -go
        hue = W.TEAMS[(i + 1) % 3]
        w.part = "worker"
        person(w, p, u, f, 100, W.TEAMS[2] if i % 2 else W.TEAMS[1], hue, 0.12, (0.9, 0.7))
        w.plate(p + u * 101, u, f, (24, 9, 27), W.TEAMS[2])
        if i % 3 != 1:                                           # the shovel, for leaning on
            q = p + f * 30 + np.cross(u, f) * 14
            w.plate(q + u * 48, f, u, (5, 5, 78), W.BLUE)
            w.plate(q + u * 9, f, u, (20, 5, 26), hue)
            w.plate(q + u * 90, u, np.cross(u, f), (5, 5, 18), hue)


def signs(w):
    """Which nobody reads."""
    for i, (e, y, kind) in enumerate(((0.06, 150, 0), (1.52, 160, 1), (2.36, -150, 0), (3.50, -160, 1), (4.92, -170, 0), (5.62, 168, 1))):
        if abs(y - LANE(e)) < 80:
            y = -y
        p = at(e, y, -10)
        u = W.unit(p)
        go = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
        s = np.cross(go, u)
        w.part = "sign"
        for x in (-1, 1):
            w.plate(p + s * 26 * x + u * 34, go, u, (8, 8, 66), W.BLUE)
        c = p + u * 128
        if kind == 0:                                            # a triangle, with somebody opening an umbrella in it
            for q in range(3):
                a = math.tau * q / 3 + math.pi / 2
                o = s * math.cos(a) + u * math.sin(a)
                t = np.cross(go, o)
                for m in range(3):
                    w.plate(c - o * 32 + t * 34 * (m - 1), go, t, (15, 9, 32 if m == 1 else 30), W.TEAMS[2])
            w.plate(c + u * 8, go, W.unit(u + s * 0.25), (11, 7, 22), W.TEAMS[1])
            w.plate(c + u * 25 + s * 6, go, u, (9, 7, 9), W.TEAMS[1])
            w.plate(c - u * 11 - s * 5, go, W.unit(u + s * 0.4), (6, 6, 20), W.TEAMS[1])
            w.plate(c - u * 11 + s * 6, go, W.unit(u - s * 0.4), (6, 6, 20), W.TEAMS[1])
            w.plate(c + s * 21 - u * 4, go, W.unit(u + s * 0.7), (4, 6, 36), W.TEAMS[1])
            w.plate(c + s * 30 - u * 16, go, s, (12, 6, 17), W.TEAMS[1])
        else:                                                    # an arrow made of lamps
            for x in range(-3, 4):
                for z in range(-2, 3):
                    on_ = (z == 0) or (x >= 1 and abs(z) == 3 - x) or (x == 1 and abs(z) == 2)
                    w.plate(c + s * 20 * x + u * 18 * z, go, s, (16, 12 if on_ else 5, 18), W.TEAMS[2] if on_ else W.BLUE)
            for z in (-1, 1):
                w.plate(c + u * 50 * z, go, s, (8, 10, 142), W.TEAMS[0])
        for x in (-1, 1):
            w.plate(c + s * 48 * x + u * (62 if kind else 66), go, s, (11, 11, 11), W.TEAMS[1])


def queue(w):
    """Engines off."""
    for i in range(9):
        e = 4.98 + 0.155 * i
        slope = (LANE(e + 0.02) - LANE(e - 0.02)) / (0.04 * G0)
        s = Spot(e % math.tau, LANE(e % math.tau), math.atan(slope), 0.72)
        hue, trim = W.TEAMS[(i + 1) % 3], W.TEAMS[(i + 2) % 3]
        w.part = "car"
        for x in (-26, 26):
            for z in (-1, 1):
                w.plate(s(x, 20 * z, 9), s.d(0, 1, 0), s.d(1, 0, 0), (13, 9, 13), W.BLUE)
        if i == 4:                                               # there is always a bus
            for h in range(4):
                s.box(w, (0, 0, 25 + 19 * h), (92, 44, 17), hue if h % 2 == 0 else W.BLUE)
            continue
        s.box(w, (0, 0, 22), (88, 44, 17), hue)
        s.box(w, (-4, 0, 37), (48, 38, 13), W.BLUE)
        s.box(w, (-4, 0, 47), (42, 37, 6), hue)
        for z in (-1, 1):
            s.box(w, (46, 14 * z, 23), (5, 9, 8), trim)
    w.part = "light"                                             # and it is still red
    p = at(4.80, LANE(4.80) - 62, -10)
    u = W.unit(p)
    go = H[:, 2] * math.cos(4.80) - H[:, 0] * math.sin(4.80)
    for h in range(3):
        w.plate(p + u * (22 + 40 * h), go, u, (9, 9, 38), W.BLUE)
    for h in range(3):
        w.plate(p + u * (140 + 30 * h), go, u, (30, 16, 28), W.TEAMS[0])
        w.plate(p + u * (140 + 30 * h) + go * 12, go, u, (18, 6, 18), W.TEAMS[2] if h == 2 else W.BLUE)


def verges(w):
    """What it all used to be."""
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        if abs(lat) < 218 / G0:
            continue
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 42))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = o * math.cos(lat) + A * math.sin(lat)
            w.part = "grass"
            w.plate(d * (G0 - 18), d, np.cross(A, o), (33, 7, math.tau * r / n * 0.94), W.BLUE)
            if (i + 3 * j) % 6 == 0:
                w.sow(d * (G0 - 12), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    # heaps, and pipes that were not used, at the two ends of the world
    for z in (-1, 1):
        a, b = H[:, 0], H[:, 2]
        w.part = "heap"
        for k in range(5):
            t = math.tau * k / 5 + z
            c = W.unit(A * z + (a * math.cos(t) + b * math.sin(t)) * 0.62)
            x, y = W.tangent_pair(c)
            hue = W.TEAMS[k % 3]
            if k % 2:
                for q in range(6):                               # pipes, stacked
                    row, col = ((0, -1), (0, 0), (0, 1), (1, -0.5), (1, 0.5), (2, 0))[q]
                    p0 = c * (G0 + 14 + 40 * row) + x * 47 * col
                    land.tube(w, np.array([p0 - y * 72, p0 + y * 72]), lambda f: 19, 7, 48.0, lambda k_, i_, n_, h_=hue: h_ if k_ != 1 else W.BLUE, 5)
            else:
                for q in range(6):
                    r = 96 * (1 - q / 6.4)
                    mm = max(4, round(math.tau * r / 34))
                    for i in range(mm):
                        e = math.tau * (i + 0.5 * (q % 2)) / mm
                        o = x * math.cos(e) + y * math.sin(e)
                        w.plate(c * (G0 - 6 + 18 * q) + o * r, W.unit(c + o * 0.9), np.cross(c, o), (26, 8, math.tau * r / mm * 0.9), hue if q % 2 else W.BLUE)


def build(w):
    digger(w, 1.42, -96, math.pi, 0.25, W.TEAMS[2], W.TEAMS[1], 0.9)
    digger(w, 2.50, 130, 0.0, -0.45, W.TEAMS[2], W.TEAMS[0], 0.1)
    paver(w, 4.70, 86, W.TEAMS[0], W.TEAMS[2])
    roller(w, 4.02, 86, W.TEAMS[2], W.TEAMS[0])
    lorry(w, 5.22, 110, math.pi, W.TEAMS[1], W.TEAMS[2])
    crew(w)
    signs(w)
    holes(w)
    queue(w)
    cones(w)
    road(w)
    verges(w)
    land.first(w, "digger", "machine", "worker", "sign", "light", "car", "cone", "gravel", "pipe", "barrier", "heap", "lane", "kerb", "road", "hole", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def drive(e, y, h, e2, y2, h2, fov=84):
    return look(at(e, y, h), at(e2, y2, h2), fov, W.unit(at(e, 0)))


SHOTS = {
    "whole": look(at(1.95, 420, 560), at(1.95, 0, -250), 78, A),
    "digger": drive(1.02, 40, 170, 1.40, -80, 90),
    "lane": drive(2.02, 40, 120, 2.60, 90, 90),
    "hole": drive(0.36, 40, 150, 0.90, -110, -40),
    "paver": drive(4.28, -110, 190, 4.68, 80, 50),
    "queue": drive(4.90, -30, 135, 5.34, -85, 10),
}
PARTS = {"nucleus": "Traffic", "membrane": "Rails", "cytoplasm": ("Tracks", "streams"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Ivy", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Space", 5), ("Beetle", "Mass", 5), ("Swallow", "Time", 5), ("Firefly", "Charge", 5))]
HIVES = []
