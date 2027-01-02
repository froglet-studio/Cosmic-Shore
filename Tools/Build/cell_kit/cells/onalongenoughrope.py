"""A castle by a river with the king's animals in it, and the white bear out in the river, fishing, on a long rope.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onalongenoughrope"
SEED = 4380
NAME = "The Bear Is Allowed Out on Thursdays"
DESCRIPTION = "The king of Norway sent him a bear. Nobody knew what it ate. It ate a great deal, so now they take it down to the river on a long rope and it catches its own. There is also a lion, and there is an elephant, who was given wine. The people on the bridge have stopped looking where they are going."
ORIGIN = {
    "maker": "a king who had a brother in Norway",
    "today": "one white bear, one lion and an elephant",
    "needs": "a rope, and not a short one",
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


HALF = 96.0


def rise(d):
    x, z = flat(d)
    if abs(z) < HALF:
        return R + 4
    return R + 30 + 7 * math.sin(0.02 * x) * math.sin(0.02 * z)


def bear(w):
    d, f, s = axes(0, 0)
    f = W.unit(f + s * 0.25)
    s = np.cross(d, f)
    K = 2.7
    c = at(0, 0, -44)                                             # it is up to its middle
    P = lambda a, y, b=0.0: c + (f * a + d * y + s * b) * K
    w.part = "nose"
    w.plate(P(86, 66), f, s, (6 * K, 6 * K, 8 * K), B)
    for g in (-1, 1):
        w.plate(P(70, 77, 8 * g), f, s, (4.5 * K, 4 * K, 4.5 * K), B)
    w.part = "fish"                                               # one of these is not going to be enough
    for m in range(4):
        w.plate(P(84 + 2 * abs(m - 1.5), 56, 13 * (m - 1.5)), d, s, ((9, 13, 12, 8)[m] * K, 7 * K, 12.5 * K), C)
    for g in (-1, 1):
        w.plate(P(88, 56, 33) + (f * 6 * g) * K, d, W.unit(s + f * 0.8 * g), (6 * K, 3 * K, 14 * K), C)
    w.part = "head"
    w.plate(P(74, 66), f, s, (13 * K, 25 * K, 15 * K), W.BLUE)
    hoop(w, P(57, 70), f, d, 13 * K, 9, 21 * K, 6 * K, (W.BLUE,), tilt=0.35)
    w.part = "ear"
    for g in (-1, 1):
        w.plate(P(50, 86, 11 * g), f, s, (10 * K, 5 * K, 9 * K), W.BLUE)
    w.part = "collar"
    hoop(w, P(41, 62), W.unit(f + d * 0.3), d, 17.5 * K, 12, 7 * K, 6 * K, (C,))
    w.part = "bear"
    for j, (a, y, r) in enumerate(((27, 56, 21), (9, 53, 26), (-11, 52, 28), (-31, 50, 28), (-50, 46, 23))):
        hoop(w, P(a, y), f, d, r * K, 12, 20 * K, 7 * K, (W.BLUE,), off=0.5 * (j % 2), tilt=(0.35, 0.1, 0, -0.1, -0.5)[j])
    w.part = "leg"
    for g in (-1, 1):
        for a in (22, -40):
            for h in range(2):
                hoop(w, P(a, 30 - 20 * h, 15 * g), d, f, 10.5 * K, 7, 20 * K, 5 * K, (W.BLUE,), off=0.5 * h)
    w.part = "ring"
    for m in range(3):
        for j in range(20):
            q = math.tau * j / 20 + 0.1 * m
            r = 196 + 34 * m
            z = r * 0.34 * math.sin(q) * (1 + 0.1 * m)
            if abs(z) > HALF - 6:
                continue
            e = at(r * math.cos(q), z, 16)
            u = W.unit(e)
            t = W.unit(at(r * math.cos(q + 0.05), r * 0.34 * math.sin(q + 0.05), 16) - e)
            w.plate(e, u, W.unit(t - u * (t @ u)), (8, 7, math.tau * r / 20 * 0.55), W.BLUE if m % 2 else A)
    # the rope, and the man who has hold of the other end
    a = P(38, 80, 2)
    b = at(-34, 172, 100)
    w.part = "rope"
    for j in range(11):
        p = lambda t: a + (b - a) * t + d * (34 * math.sin(math.pi * t) - 56 * t * (1 - t))
        stick(w, p(j / 11), p((j + 1) / 11), 6, 6, C)
    e, ff, _ = axes(-34, 190)
    person(w, at(-34, 192, 36), W.unit(e + S * 0.45), -S, C, A, (1.5, 1.5), 1.05)


def castle(w):
    d, f, s = axes(0, 440)
    c = d * (R + 26)
    P = lambda x, y, z: c + f * x + d * y + s * z
    w.part = "wall"
    n = 3
    for h in range(4):
        for m in range(n):
            x = 60 * (m - 1)
            for g in (-1, 1):
                if h == 1 and m == 1:
                    w.part = "pane"
                    w.plate(P(x, 30 + 58 * h, 92 * g), s, d, (22, 6, 44), A)
                    w.plate(P(92 * g, 30 + 58 * h, x), f, d, (22, 6, 44), A)
                    w.part = "wall"
                    continue
                w.plate(P(x, 30 + 58 * h, 92 * g), s, f, (56, 12, 57), W.BLUE if (h + m) % 3 else B)
                w.plate(P(92 * g, 30 + 58 * h, x), f, s, (56, 12, 57), W.BLUE if (h + m) % 3 else B)
    for a in (-1, 1):
        for b in (-1, 1):
            for h in range(6):
                w.part = "turret"
                hoop(w, P(98 * a, 24 + 46 * h, 98 * b), d, f, 23, 8, 44, 8, (B, W.BLUE) if h % 2 else (B,), off=0.5 * (h % 2))
            w.part = "cone"
            hoop(w, P(98 * a, 294, 98 * b), d, f, 17, 8, 42, 6, (C,), tilt=0.75)
            w.part = "flag"
            stick(w, P(98 * a, 306, 98 * b), P(98 * a, 362, 98 * b), 4, 4, W.BLUE)
            w.plate(P(98 * a + 16, 350, 98 * b), s, f, (18, 3, 30), A)
    w.part = "tooth"
    for m in range(5):
        for g in (-1, 1):
            w.plate(P(33 * (m - 2), 256, 92 * g), s, d, (17, 12, 19), B)
            w.plate(P(92 * g, 256, 33 * (m - 2)), f, d, (17, 12, 19), B)
    # and a wall outside that, with the others in it
    w.part = "outer"
    for j in range(22):
        q = math.tau * j / 22
        o = f * math.cos(q) + s * math.sin(q)
        t = s * math.cos(q) - f * math.sin(q)
        e = W.unit(d * R + o * 214)
        if abs(math.sin(q) + 1) < 0.06:
            continue
        w.plate(e * (R + 62), W.unit(o - e * (o @ e)), t, (70, 13, math.tau * 214 / 22 * 0.93), C if j % 4 else B)
        if j % 2:
            w.plate(e * (R + 108), W.unit(o - e * (o @ e)), t, (18, 13, 28), C)


def beasts(w):
    # a lion, who is not allowed out
    d, f, s = axes(236, 250)
    c = at(236, 250, 32)
    w.part = "bar"
    for j in range(16):
        q = math.tau * j / 16
        o = f * math.cos(q) + s * math.sin(q)
        w.plate(c + o * 66 + d * 62, o, d, (6, 6, 122), W.BLUE)
    hoop(w, c + d * 126, d, f, 66, 16, 9, 9, (C,))
    hoop(w, c + d * 5, d, f, 66, 16, 9, 9, (C,))
    v = -s
    r = np.cross(d, v)
    w.part = "lion"
    for m in (-1, 1):
        w.plate(c + v * 16 * m + d * 46, d, v, (26, 28, 31), C)
        for g in (-1, 1):
            w.plate(c + v * 24 * m + r * 9 * g + d * 17, v, d, (10, 10, 32), C)
    w.plate(c + v * 46 + d * 62, v, d, (20, 18, 21), C)
    w.part = "mane"
    hoop(w, c + v * 36 + d * 61, v, d, 20, 9, 15, 7, (B,))
    # and an elephant, with a barrel
    d, f, s = axes(-250, 236)
    c = at(-250, 236, 32)
    v, K = W.unit(f - s * 0.4), 1.25
    r = np.cross(d, v)
    w.part = "elephant"
    for m in (-1, 1):
        w.plate(c + (v * 16 * m + d * 61) * K, d, v, (44 * K, 44 * K, 31 * K), B)
        for g in (-1, 1):
            w.plate(c + (v * 24 * m + r * 14 * g + d * 20) * K, r, d, (16 * K, 16 * K, 38 * K), B)
            if m > 0:
                w.plate(c + (v * 38 + r * 30 * g + d * 76) * K, W.unit(v + r * g * 0.4), d, (30 * K, 5 * K, 40 * K), B)
    w.plate(c + (v * 43 + d * 76) * K, v, d, (32 * K, 27 * K, 36 * K), B)
    for m in range(5):
        w.plate(c + (v * (62 + 5 * m) + d * (66 - 11 * m)) * K, v, d, ((13 - m) * K, (13 - m) * K, 12 * K), B)
    w.part = "barrel"
    hoop(w, c + (v * 88 + d * 16) * K, d, f, 17 * K, 8, 29 * K, 5 * K, (C, W.BLUE))


def bridge(w):
    # nobody on it is looking where they are going
    for i in range(7):
        z = 42 * (i - 3)
        d, f, s = axes(330, z)
        w.part = "deck"
        w.plate(at(330, z, 74), d, s, (84, 11, 41), W.BLUE if i % 2 else C)
        if i % 2 == 0:
            w.part = "pier"
            w.plate(at(330, z, 34), s, d, (92, 21, 66), W.BLUE)
        if i in (1, 3, 5):
            for g in (-1, 1):
                p = at(330 + 27 * g, z, 80)
                hue = (B, C, B)[i // 2]
                w.part = "shop"
                for m in (-1, 1):
                    w.plate(p + f * 15 * m + d * 33, f, d, (36, 5, 64), hue)
                    w.plate(p + s * 18 * m + d * 33, s, d, (25, 5, 64), hue)
                w.part = "gable"
                for m in (-1, 1):
                    w.plate(p + s * 11 * m + d * 74, W.unit(d + s * m), f, (30, 5, 38), W.BLUE)
        else:
            person(w, at(302, z, 80), d, -f, (A, B)[i % 4 == 0], C, (2.6, 1.6), 0.6)
    for k in range(9):                                            # and boats, keeping well over to one side
        x = 470 + 235 * k
        d, f, s = axes(x, 34 * (-1) ** k)
        c = at(x, 34 * (-1) ** k, 14)
        w.part = "boat"
        for g in (-1, 1):
            w.plate(c + s * 13 * g + d * 8, W.unit(s * g - d * 0.5), f, (22, 5, 74), C)
            w.plate(c + f * 45 * g + d * 13, W.unit(d - f * 0.8 * g), s, (24, 5, 21), C)
        w.part = "sail"
        stick(w, c, c + d * 104, 5, 5, W.BLUE)
        w.plate(c + d * 66 + f * 7, W.unit(f + d * 0.1), s, (58, 4, 56), B if k % 2 else W.BLUE)
        person(w, c + d * 5 - f * 22, d, f, A, W.BLUE, (1.4, 0.6), 0.55)


def town(w):
    def clear(d, x, z):
        if abs(z) < HALF + 48:
            return True
        return d @ axes(0, 440)[0] > math.cos(0.58) or math.hypot(x - 236, z - 250) < 118 or math.hypot(x + 250, z - 236) < 128 or abs(x + 34) < 60 and 0 < z < 240

    def put(k, d, x, z):
        home(w, d, turned(d, -S if z > 0 else S), (W.BLUE, C, B)[k % 3], (B, W.BLUE, C)[k % 3], 0.95, 1 + k % 3, A)
    spread(w, 142, clear, put)
    for k in range(34):
        x, g = 84 * k + 20 * math.sin(3 * k), 1 if k % 2 else -1
        if g > 0 and abs(x) < 70 or abs(x - 330) < 50:
            continue
        d, f, s = axes(x, g * (HALF + 26))
        person(w, d * (rise(d) + 8), d, -s * g, (A, B, C)[k % 3], (C, W.BLUE, A)[k % 3], (2.5, 0.6) if x < 420 or x > 2600 else (0.5, 0.5), 0.62)


def river(w):
    def paint(d, i, h):
        x, z = flat(d)
        if abs(z) < HALF:
            return ("water", A if (i + 2 * h) % 7 else W.BLUE, False, 0)
        return ("land", (C if z > 0 else B) if (i + 2 * h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    bear(w)
    castle(w)
    beasts(w)
    bridge(w)
    town(w)
    river(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bear(w)
    castle(w)
    beasts(w)
    bridge(w)
    town(w)
    river(w)
    core(w)
    air.fill(w, "crown", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="fish")
    land.first(w, "hat", "arm", "man", "nose", "fish", "head", "ear", "collar", "rope", "bear", "leg", "flag", "cone", "tooth", "pane", "turret", "wall", "outer", "mane", "lion", "elephant", "barrel", "bar", "gable", "shop", "deck", "pier", "sail", "boat", "ring", "window", "house", "roof", "water", "land", "core", "core")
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
    "whole": look(F * 760 - S * 640 + UP * 960, UP * 520 + S * 120, 104, UP),
    "bear": look(at(270, 20, 330), at(80, 10, 110), 104, UP),
    "rope": look(at(-190, -60, 230), at(20, 90, 90), 104, UP),
    "castle": look(at(-60, 60, 250), at(0, 430, 170), 104, UP),
    "bridge": look(at(560, 10, 130), at(280, 0, 80), 104, axes(480, 0)[0]),
    "far": look(-F * 860 - S * 640 + UP * 640, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Shehasletitgrow", "cytoplasm": ("Onceuponatime", "clumps"), "sky": "Upwelling"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Betta", "Charge", 4), ("Carassius", "Space", 4), ("Paddlefish", "Time", 4), ("Sturgeon", "Mass", 4), ("Waterscorpion", "Space", 4))]
HIVES = []
