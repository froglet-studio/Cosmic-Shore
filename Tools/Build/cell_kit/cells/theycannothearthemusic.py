"""Somebody tap dancing on the top wing of an old aeroplane, a mile up, with a band playing in the one beside it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theycannothearthemusic"
SEED = 4482
NAME = "They Cannot Hear the Music Up There"
DESCRIPTION = "It was a bet, and then it was a poster. The pilot has been told to keep it level and on no account to look up. On the top wing, held on by nothing but good shoes, somebody in a tall hat is doing the second verse. The band is in the other aeroplane, a trumpet, a banjo and a drum, playing as loud as they can, and not one note of it gets across. So the dancer watches the drummer's elbows. Down below the whole town has come out into the fields and is clapping, half a beat late, because that is how long it takes to get there."
ORIGIN = {
    "maker": "somebody who said I bet you can't",
    "today": "an old aeroplane, good shoes and no rope at all",
    "needs": "a drummer with very big elbows",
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
    return R + 8 + 9 * math.sin(4 * (d @ F)) * math.sin(3 * (d @ S) + 1)


def plane(w, c, u, f, k, hue, wing):
    s = np.cross(u, f)

    def q(x, y, z=0.0):
        return c + (f * x + u * y + s * z) * k
    w.part = "body"
    for m, (x, r) in enumerate(((66, 20), (46, 24), (26, 25), (2, 25), (-22, 23), (-46, 20), (-70, 16), (-94, 12), (-118, 8))):
        hoop(w, q(x, 0), f, u, r * k, 9, 22.5 * k, 6 * k, (hue, hue, W.BLUE) if m % 3 == 0 else (hue,), tilt=0.16 if m > 3 else 0, off=0.5 * (m % 2))
    w.part = "engine"
    hoop(w, q(82, 0), f, u, 15 * k, 9, 10 * k, 9 * k, (W.BLUE,))
    w.part = "propeller"
    for g in (-1, 1):
        w.plate(q(93, 27 * g, 9 * g), W.unit(f + s * g * 0.4), W.unit(u * g + s * 0.33 * g), (10 * k, 4 * k, 52 * k), W.BLUE)
    w.plate(q(95, 0), f, u, (11 * k, 11 * k, 11 * k), C)
    N = 6
    for lev, (y, x, span) in enumerate(((-20, 22, 150), (62, 34, 172))):
        w.part = "wing"
        for g in (-1, 1):
            for m in range(N):
                z = (span - 12) * (m + 0.5) / N + 12
                for i in range(2):
                    w.plate(q(x + 17 * (0.5 - i) * 2 * 0.98, y + (3 if lev else 0) * z / 100 - 2.4 * i, z * g), W.unit(u - f * 0.10 * (1 if i else -0.6)), s, (33 * k, 6 * k, (span - 12) / N * 0.95 * k), wing if m % 3 != 1 else W.BLUE)
        if lev:
            for i in range(2):
                w.plate(q(x + 17 * (0.5 - i) * 2 * 0.98, y - 2.4 * i, 0), W.unit(u - f * 0.10 * (1 if i else -0.6)), s, (33 * k, 6 * k, 23 * k), W.BLUE)
    w.part = "strut"
    for g in (-1, 1):
        for z in (62, 126):
            for x in (14, 42):
                stick(w, q(x - 5, -15, z * g), q(x + 6, 58 + 0.03 * z, z * g), 5 * k, 4 * k, C)
            stick(w, q(28, -12, z * g - 3 * g), q(34, 56, z * g - 46 * g), 2.5 * k, 2.5 * k, W.BLUE)
        stick(w, q(26, 26, 9 * g), q(33, 56, 17 * g), 5 * k, 4 * k, C)
        w.part = "wheel"
        hoop(w, q(32, -54, 34 * g), s, u, 14 * k, 9, 8 * k, 6 * k, (W.BLUE,))
        w.part = "strut"
        stick(w, q(30, -24, 14 * g), q(32, -48, 28 * g), 5 * k, 4 * k, W.BLUE)
        w.part = "tail"
        for m in range(2):
            w.plate(q(-112, 4, (14 + 24 * m) * g), u, s, (30 * k, 5 * k, 22 * k), wing)
    w.part = "tail"
    for m in range(3):
        w.plate(q(-112 - 3 * m, 16 + 15 * m), s, u, ((34 - 4 * m) * k, 5 * k, 14 * k), hue if m % 2 else W.BLUE)
    return q


PC = UP * 838 + S * 20
PU = W.unit(UP + S * 0.05)
PF = W.unit(F - PU * (F @ PU))


def dancer(w):
    k = 1.72
    q = plane(w, PC, PU, PF, k, C, A)
    c = q(34, 69)
    u = PU
    f = np.cross(PF, PU) * -1                                     # facing the band
    if f @ S > 0:
        f = -f
    s = np.cross(u, f)
    h = 1.25

    def p(x, y, z=0.0):
        return c + (f * x + u * y + s * z) * h
    w.part = "dancer"
    for a, b, wd in ((p(4, 3, 9), p(2, 27, 7), 12), (p(2, 28, 7), p(0, 54, 5), 15), (p(26, 28, -30), p(22, 38, -17), 12), (p(20, 40, -16), p(2, 55, -5), 15)):
        stick(w, a, b, wd, wd, B)
    w.plate(p(11, 2, 10), u, f, (12 * h, 5 * h, 24 * h), C)       # the good shoes
    w.plate(p(33, 27, -33), W.unit(u + f * 0.6), W.unit(f - u * 0.6), (12 * h, 5 * h, 24 * h), C)
    for m in range(3):
        w.plate(p(0, 65 + 14 * m, 0), f, u, ((26 + 3 * m) * h, 17 * h, 13 * h), B)
    w.plate(p(10, 80, 0), f, u, (12 * h, 5 * h, 36 * h), W.BLUE)
    for g in (-1, 1):
        w.plate(p(-13, 48, 8 * g), W.unit(f + u * 0.3), W.unit(u + f * 0.35), (14 * h, 5 * h, 34 * h), B)       # tails
        a, b, e = p(0, 100, 19 * g), p(5, 106 if g > 0 else 84, 44 * g), p(12, 136 if g > 0 else 70, 62 * g)
        stick(w, a, b, 9, 9, B)
        stick(w, b, e, 9, 9, B)
        if g < 0:
            stick(w, e + (e - b) * 0.12, e + W.unit(f + s * g) * 66, 5, 5, W.BLUE)       # a stick
    w.part = "face"
    w.plate(p(2, 119, 0), f, u, (20 * h, 19 * h, 22 * h), W.BLUE)
    w.part = "tophat"
    w.plate(p(2, 133, 0), u, f, (38 * h, 4 * h, 38 * h), B)
    hoop(w, p(2, 150, 0), u, f, 12.5 * h, 9, 28 * h, 5, (B, B, C))
    for x, dy in ((14, 34), (-34, 32)):                           # the pilot has been told not to look up
        o = q(x, 20)
        person(w, o - PU * 26, PU, PF, W.BLUE, C, (0.6, 0.6), 0.86)


def band(w):
    k = 1.55
    c = W.unit(UP * 0.90 - S * 0.52 + F * 0.10) * 890
    u = W.unit(UP + S * -0.34)
    f = W.unit(F - u * (F @ u))
    q = plane(w, c, u, f, k, B, C)
    s = np.cross(u, f)
    for m, z in enumerate((-96, 0, 96)):
        o = q(34, 69 + 0.03 * abs(z), z)
        v = -s if s @ S < 0 else s                                # towards the dancer
        person(w, o, u, v, A, W.BLUE, ((1.6, 1.6), (1.1, 1.5), (2.2, 1.7))[m], 1.12)
        w.part = "music"
        if m == 0:                                                # a trumpet
            a = o + u * 100 + v * 26
            stick(w, a, a + v * 44, 6, 6, C)
            hoop(w, a + v * 54, v, u, 15, 9, 15, 4, (C,), tilt=-0.7)
        elif m == 1:                                              # a banjo
            a = o + u * 58 + v * 24
            hoop(w, a, v, u, 19, 10, 9, 5, (C,))
            w.plate(a, v, u, (25, 4, 25), W.BLUE)
            stick(w, a + W.unit(u + f * 0.8) * 24, a + W.unit(u + f * 0.8) * 80, 6, 5, C)
        else:                                                     # and a drum
            a = o + u * 46 + v * 38
            hoop(w, a, u, v, 25, 11, 26, 5, (B, C))
            w.plate(a + u * 15, u, v, (34, 4, 34), W.BLUE)
            for g in (-1, 1):
                stick(w, a + u * 22 + f * 5 * g, a + u * 50 + f * 34 * g, 4, 4, C)
    person(w, q(-34, 20) - u * 24, u, f, W.BLUE, B, (0.6, 0.6), 0.80)


def banner(w):
    w.part = "banner"                                             # and then it was a poster
    a = PC - PF * 245 - PU * 10
    for m in range(9):
        t = 34 * m
        c = a - PF * t + PU * 9 * math.sin(0.8 * m)
        for h in range(3):
            w.plate(c + PU * (30 * (h - 1)), S, PF, (28, 5, 32), W.BLUE if h == 1 and m % 2 else (B if h != 1 else C))
    stick(w, PC - PF * 212, a + PF * 22, 4, 4, W.BLUE)


def clouds(w):
    w.part = "cloud"
    for o, r0 in ((W.unit(UP * 0.62 + S * 0.78 + F * 0.12) * 880, 56), (W.unit(UP * 0.72 + F * 0.66 - S * 0.2) * 900, 48), (W.unit(UP * 0.55 - F * 0.72 + S * 0.42) * 850, 60), (W.unit(UP * 0.35 - S * 0.93 - F * 0.1) * 860, 54)):
        v = W.unit(o)
        t0 = turned(v, F)
        for x, k in ((-1.25, 0.7), (0, 1.0), (1.2, 0.75)):
            r = r0 * k
            c = o + t0 * r0 * x + v * r * 0.3
            n = max(3, int(2 * r / 24))
            for m in range(n):
                t = ((m + 0.5) / n * 2 - 1) * r * 0.9
                rr = math.sqrt(max(16.0, r * r - t * t))
                hoop(w, c + v * t, v, t0, rr, max(6, int(rr / 5.2)), 2 * r * 0.9 / n * 0.95, 8, (W.BLUE,), tilt=t / r * 0.9, off=0.5 * (m % 2))


def town(w):
    def field(d):
        x, z = d @ F, d @ S
        return d @ UP > 0.72

    def clear(d, x, z):
        return d @ UP > 0.66

    def put(k, d, x, z):
        if k % 6 == 4:
            c = d * (rise(d) + 4)
            f = turned(d, F)
            w.part = "tree"
            w.plate(c + d * 24, f, d, (14, 14, 46), C)
            for m in range(4):
                hoop(w, c + d * (62 + 27 * m), d, f, (34, 44, 38, 20)[m], 8, 28, 10, (A,), tilt=(-0.3, 0, 0.3, 0.8)[m])
        else:
            home(w, d, turned(d, UP), (W.BLUE, B, W.BLUE)[k % 3], (C, B, C)[k % 3], 1.2, 1 + (k % 4 == 0), A)
    spread(w, 122, clear, put)
    n = 0
    for v in W.fibonacci(1500):                                   # half a beat late
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if d @ UP < 0.76 or abs(d @ S) < 0.05:
            continue
        n += 1
        if n > 130:
            break
        person(w, d * (rise(d) + 6), d, turned(d, F if n % 2 else S), (B, C, W.BLUE, B)[n % 4], (W.BLUE, A, C)[n % 3], (2.7, 2.7) if n % 3 else (1.3, 1.3), 0.86)

    def paint(d, i, h):
        if d @ UP > 0.72:
            if abs(d @ S) < 0.045:
                return ("road", W.BLUE, False, 0)
            j = int(math.floor((d @ F) * 5 + 50)) + int(math.floor((d @ S) * 4 + 50))
            return ("field", A if j % 3 else C, (i + h) % 4 == 0, 0)
        return ("land", (B if d @ S > 0 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat) > -0.4 else (B, 0))


def build(w):
    dancer(w)
    band(w)
    banner(w)
    clouds(w)
    town(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dancer(w)
    band(w)
    banner(w)
    clouds(w)
    town(w)
    core(w)
    air.fill(w, "plane", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="note")
    land.first(w, "face", "tophat", "dancer", "music", "hat", "arm", "man", "propeller", "engine", "wheel", "strut", "tail", "wing", "body", "banner", "cloud", "tree", "window", "house", "roof", "road", "field", "land", "core", "core")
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
    "whole": look(-S * 900 + F * 760 + UP * 1090, UP * 700, 104, UP),
    "dance": look(PC + PU * 210 - S * 250 + PF * 170, PC + PU * 170, 104, PU),
    "band": look(PC + PU * 250 + S * 230 - PF * 60, PC - S * 420 + PU * 20, 106, PU),
    "along": look(PC - PF * 330 + PU * 200 - S * 60, PC + PF * 120 + PU * 130, 104, PU),
    "crowd": look(W.unit(UP + F * 0.38 + S * 0.05) * 660, PC - S * 160, 108, UP),
    "far": look(S * 960 + F * 500 + UP * 1060, UP * 740, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Stillgoinground", "cytoplasm": ("Seventyeight", "streams"), "sky": "Timeofitslife"}
FLORA = [
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lyrebird", "Charge", 4), ("Parasaurolophus", "Time", 2), ("Opisthocomus", "Space", 4), ("Theraphosa", "Mass", 4), ("Cacatua", "Charge", 4))]
HIVES = []
