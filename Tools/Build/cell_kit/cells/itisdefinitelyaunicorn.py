"""A giraffe being walked off a ship and up a hundred steps to an emperor, who has been told that it is a unicorn.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisdefinitelyaunicorn"
SEED = 4478
NAME = "It Has Got Two of Them, but Never Mind"
DESCRIPTION = "The ship is as long as a street, and it has been away for two years, and nobody at home has ever seen one of these. So it has got a red ribbon on. They are bringing it up the steps in front of everybody, on two ropes, with a man walking in front with an umbrella on a very long pole, in case. The emperor has read about unicorns. It says that they are kind, and that they do not tread on the grass, and that they only turn up when somebody is being a very good emperor. It has got its head in at the second floor window and is eating the curtains."
ORIGIN = {
    "maker": "an admiral who did not like to say",
    "today": "a very long ship, a red ribbon and two ropes",
    "needs": "an emperor who is being very good",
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


def rise(d):
    return table(d, 470, 1.0)


STEP = 15.0
RUN_ = 21.0


def stairh(x):
    """how high the steps are"""
    return max(0.0, min(13.0, math.floor((60 - x) / RUN_))) * STEP


def stairs(w):
    w.part = "step"
    for m in range(13):
        x = 60 - RUN_ * (m + 0.5)
        for j in range(8):
            z = 52 * (j - 3.5)
            w.plate(G(x, STEP * (m + 1) - 4, z), UP, S, (20, 7, 50), C if j in (3, 4) else W.BLUE)
    w.part = "balustrade"
    for g in (-1, 1):
        for m in range(7):
            x = 60 - 2 * RUN_ * (m + 0.5)
            y = 2 * STEP * (m + 0.5)
            w.plate(G(x, y + 26, 222 * g), F, UP, (12, 18, 38), B)
            w.plate(G(x, y + 52, 222 * g), W.unit(UP + F * STEP / RUN_), W.unit(F - UP * STEP / RUN_), (22, 9, 50), W.BLUE)
        for m in range(7):                                        # the side of it
            x = 60 - 2 * RUN_ * (m + 0.5)
            h = 2 * STEP * (m + 0.5) + 4
            w.plate(G(x, h / 2, 212 * g), S, UP, (39, 9, h), B)
    w.part = "terrace"
    for i in range(4):
        for j in range(8):
            w.plate(G(-213 - 53 * i - 26, 13 * STEP - 4, 56 * (j - 3.5)), UP, F, (53, 9, 50), W.BLUE if (i + j) % 2 else B)
    for j in range(8):
        for h in range(3):
            w.plate(G(-428, 33 + 63 * h, 56 * (j - 3.5)), F, UP, (53, 10, 60), B)


def palace(w):
    Y = 13 * STEP
    for lev, (wide, deep, y, high) in enumerate(((330, 130, 0, 96), (230, 90, 146, 70), (120, 60, 262, 54))):
        c = G(-330, Y + y, 0)
        w.part = "pillar"
        n = (8, 6, 4)[lev]
        for m in range(n):
            for g in (-1, 1):
                w.plate(c + S * wide * (m / (n - 1) - 0.5) + F * deep / 2 * g + UP * high / 2, F, UP, (13, 13, high), C)
        w.part = "screen"
        for m in range(n - 1):
            if lev == 1 and m == 2:
                continue                                          # that is the window that it has found
            w.plate(c + S * wide * ((m + 0.5) / (n - 1) - 0.5) + F * (deep / 2 - 14) + UP * high * 0.5, F, UP, (wide / (n - 1) - 18, 5, high * 0.8), A if m % 2 else W.BLUE)
        w.part = "eaves"
        for g in (-1, 1):
            for m in range(7):
                e = (m + 0.5) / 7 - 0.5
                up = 60 * abs(e) ** 2.4 * 2.2
                for i in range(2):
                    r = deep / 2 + 26 - 34 * i
                    w.plate(c + S * (wide + 70 - 30 * i) * e + F * r * g + UP * (high + 8 + 25 * i + up * (1 - 0.4 * i)), W.unit(UP + F * g * (0.55 + 0.25 * i)), S, (39, 7, (wide + 70 - 30 * i) / 7 * 0.95), B if (m + i) % 4 else C)
        w.part = "ridge"
        w.plate(c + UP * (high + 52), F, S, (12, 12, wide * 0.7), C)
    person(w, G(-248, Y + 3, 34), UP, F, C, B, (0.7, 0.7), 1.15)            # him
    for g in (-1, 1):
        for m in range(4):
            person(w, G(-240, Y + 3, (90 + 34 * m) * g), UP, F, A if m % 2 else B, W.BLUE, (0.5, 0.5), 0.85)


def unicorn(w):
    """definitely"""
    k = 1.62
    x0 = -44.0
    c = G(x0, stairh(x0) - 6, 0)
    f = -F
    u = UP
    s = np.cross(u, f)

    def q(x, y, z=0.0):
        return c + (f * x + u * y + s * z) * k
    w.part = "giraffe"
    for m in range(4):
        y = 104 + 7 * m
        hoop(w, q(-32 + 21 * m, y), W.unit(f + u * 0.3), u, (18, 22, 23, 21)[m] * k, 8, 20 * k, 6 * k, (C, C, W.BLUE) if m % 2 else (C, W.BLUE, C))
    for x, z in ((-30, 12), (-34, -12), (34, 12), (28, -12)):
        foot = max(-4.0, (stairh(x0 - x * k) - stairh(x0)) / k + 6)
        top = 92 if x < 0 else 108
        for m in range(4):
            w.plate(q(x + 2 * (m % 2), foot + (top - foot) * (m + 0.5) / 4, z), f, u, (10 * k, 10 * k, (top - foot) / 4 * 0.95 * k), C if m % 2 else W.BLUE)
    for m in range(8):                                            # and then there is the neck
        p, e = q(44 + 6.5 * m, 128 + 21 * m), q(44 + 6.5 * (m + 1), 128 + 21 * (m + 1))
        v = W.unit(e - p)
        w.plate((p + e) / 2, W.unit(np.cross(s, v)), v, ((23 - 1.4 * m) * k, (21 - 1.3 * m) * k, 20.5 * k), C if m % 2 else W.BLUE)
        w.plate((p + e) / 2 - W.unit(np.cross(s, v)) * -13 * k + W.unit(np.cross(s, v)) * -26 * k * 0, s, v, (3 * k, 27 * k - m, 9 * k), B)
    w.part = "head"
    w.plate(q(104, 304), W.unit(u + f * 0.3), f, (18 * k, 17 * k, 24 * k), C)
    w.plate(q(124, 296), W.unit(u + f * 0.3), f, (13 * k, 12 * k, 20 * k), W.BLUE)
    for g in (-1, 1):
        w.plate(q(98, 322, 6 * g), s, u, (4 * k, 4 * k, 18 * k), B)          # two of them, but never mind
        w.plate(q(98, 334, 6 * g), s, u, (7 * k, 7 * k, 6 * k), B)
        w.plate(q(92, 310, 16 * g), f, W.unit(s * g + u * 0.4), (8 * k, 4 * k, 17 * k), C)
        w.plate(q(106, 308, 10 * g), s, f, (5 * k, 3 * k, 6 * k), B)
    w.part = "ribbon"
    hoop(w, q(70, 208), W.unit(u + f * 0.3), f, 17 * k, 8, 8 * k, 4 * k, (A,))
    for g in (-1, 1):
        w.plate(q(52, 206, 13 * g), W.unit(f * -1 + u * 0.2), W.unit(s * g + u * 0.5), (12 * k, 4 * k, 22 * k), A)
    w.part = "rope"
    for g in (-1, 1):
        a, b = q(72, 212, 10 * g), G(x0 - 110, stairh(x0 - 110) + 56, 88 * g)
        for m in range(5):
            stick(w, a + (b - a) * (m + 0.04) / 5, a + (b - a) * (m + 0.95) / 5, 5, 5, W.BLUE)
        for m in range(3):
            x = x0 - 112 + 27 * m
            person(w, G(x, stairh(x) + 2, (92 + 13 * m) * g), UP, W.unit(-F - S * g * 0.3), A, B, (1.7, 1.7), 0.8)
    x = x0 - 118                                                  # in case
    person(w, G(x, stairh(x) + 2, 20), UP, -F, A, B, (2.4, 2.4), 0.95)
    w.part = "umbrella"
    for m in range(6):
        w.plate(G(x + 13 + 10 * m, stairh(x) + 78 + 74 * m, 20 - 3 * m), F, W.unit(UP + F * 0.13), (6, 6, 70), W.BLUE)
    for m in range(3):
        hoop(w, G(x + 78, stairh(x) + 516 + 13 * (2 - m), 2), UP, F, 24 + 23 * m, 9, 25, 5, (B, C), tilt=0.45 + 0.12 * m)


def ship(w):
    c = G(424, 0, 0)                                              # and that is only the front of it
    w.part = "gangway"
    for m in range(9):
        a, b = G(112 + 25 * m, 4 + 8.5 * m, 0), G(112 + 25 * (m + 1), 4 + 8.5 * (m + 1), 0)
        v = W.unit(b - a)
        w.plate((a + b) / 2, W.unit(np.cross(S, v)) * (1 if np.cross(S, v) @ UP > 0 else -1), v, (62, 6, 25), C if m % 2 else W.BLUE)


def junk(w, d, f, k, hue):
    c = d * (rise(d) + 4)
    s = np.cross(d, f)

    def q(x, y, z=0.0):
        return c + (f * x + d * y + s * z) * k
    w.part = "hull"
    for m in range(7):
        x = -90 + 30 * m
        wide = (44, 56, 62, 62, 56, 44, 26)[m]
        top = (46, 34, 26, 24, 26, 32, 42)[m]
        for g in (-1, 1):
            for h in range(2):
                w.plate(q(x, top * (h + 0.5) / 2 + 3, wide * (0.40 + 0.09 * h) * g), W.unit(s * g - d * 0.2), f, (top / 2 * 0.94 * k, 6 * k, 28.5 * k), hue if h else B)
        w.plate(q(x, top - 6), d, f, (wide * 0.74 * k, 5 * k, 28 * k), W.BLUE)
    w.part = "sail"
    for x, high in ((-52, 110), (6, 150), (62, 104)):
        w.plate(q(x, 24 + high / 2), f, d, (8 * k, 8 * k, high * k), W.BLUE)
        for m in range(5):
            y = 46 + (high - 34) * (m + 0.5) / 5
            w.plate(q(x + 7, y, 5), W.unit(f + s * 0.25), s, ((high - 34) / 5 * 0.9 * k, 4 * k, (74 - 5 * m) * k), C if m % 2 else hue)


def fleet(w):
    for q, r, a, hue in ((0.0, 1.16, 1.4, C), (0.62, 1.30, 1.5, B), (-0.62, 1.32, 1.2, B), (0.28, 1.86, 1.5, C), (-0.38, 1.92, 1.8, B), (1.05, 1.72, 1.3, C)):
        d = W.unit(UP * math.cos(r) + (F * math.cos(q) + S * math.sin(q)) * math.sin(r))
        t = turned(d, S)
        f = W.unit(t * math.cos(a - 1.4) + np.cross(d, t) * math.sin(a - 1.4))
        junk(w, d, f, 1.15, hue)


def crowd(w):
    n = 0
    for k in range(90):
        g = 1 if k % 2 else -1
        x = 330 - 14.0 * (k // 2) * 0.62
        z = (62 + 30 * (k % 5)) * g
        if x < 78 or math.hypot(x, z) > 445:
            continue
        n += 1
        person(w, G(x, 3, z), UP, W.unit(-S * g - F * 0.7), (A, B, W.BLUE, A)[n % 4], (W.BLUE, C, B)[n % 3], ((0.5, 0.5), (2.6, 2.6), (0.4, 2.5))[n % 3], 0.72)
    w.part = "banner"
    for g in (-1, 1):
        for m in range(5):
            c = G(320 - 56 * m, 0, 236 * g)
            if math.hypot(320 - 56 * m, 236) > 440:
                continue
            w.plate(c + UP * 84, F, UP, (7, 7, 164), W.BLUE)
            for h in range(3):
                w.plate(c + UP * (146 - 32 * h) + F * 17, S, UP, (29, 4, 30), (C, B)[(m + h) % 2])


def sea(d):
    return d @ F > 0.70


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.60 or d @ F > 0.56

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, C, W.BLUE)[k % 3], (B, B, C)[k % 3], 1.15, 1 + (k % 3 == 0), A)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if sea(d):
            return ("sea", A if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 14)
        if d @ UP > 0.68:
            return ("court", A if (i + h) % 3 == 0 else W.BLUE, False, 0)
        return ("land", (C if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(6 * q) > -0.4 else (C, 0))


def build(w):
    unicorn(w)
    stairs(w)
    ship(w)
    palace(w)
    fleet(w)
    crowd(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    unicorn(w)
    stairs(w)
    ship(w)
    palace(w)
    fleet(w)
    crowd(w)
    city(w)
    core(w)
    air.fill(w, "tree", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "ribbon", "head", "umbrella", "rope", "giraffe", "hat", "arm", "man", "banner", "sail", "hull", "gangway", "step", "ridge", "eaves", "screen", "pillar", "balustrade", "terrace", "window", "house", "roof", "court", "sea", "land", "core", "core")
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
    "whole": look(F * 660 - S * 680 + UP * 1080, UP * 640, 104, UP),
    "walk": look(G(250, 260, -210), G(-90, 330, 0), 104, UP),
    "up": look(G(110, 90, 100), G(-150, 400, 0), 108, UP),
    "emperor": look(G(-200, 470, -210), G(-130, 400, 10), 104, UP),
    "steps": look(G(330, 150, 14), G(-250, 300, 0), 104, UP),
    "far": look(F * 960 + S * 360 + UP * 640, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Zoogarden", "cytoplasm": ("Seafront", "layers"), "sky": "Listening"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Space", 4), ("Zalophus", "Time", 2), ("Solaster", "Mass", 4), ("BlanketOctopus", "Charge", 4), ("FeatherStar", "Space", 4))]
HIVES = []
