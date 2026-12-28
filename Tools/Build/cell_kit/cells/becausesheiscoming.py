"""Little huts on wheels being pulled into the sea by horses, so that nobody can see your bathing costume.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "becausesheiscoming"
SEED = 4288
NAME = "You Must Not Look, She Is Coming Out"
DESCRIPTION = "You get in at the back in all your clothes, and a horse pulls you out until the water is up to the floor, and while it bumps along you get undressed. Then you open the other door and go down three steps straight into the sea, inside a sort of tent, and you are in up to the neck and nobody has seen anything at all except your hat. There are huts in stripes all along the beach, and a gentleman on the pier with a telescope who says that he is looking at a ship. Fly along the shore between the huts and the horses, out over the hats, and back under the pier"
ORIGIN = {
    "maker": "a doctor who said that it would do them good",
    "today": "huts, wheels, and patient horses",
    "needs": "everybody to look the other way",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.30], [0.94, 0.18, 0.32])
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


def horse(w, c, d, f, k, hue, trim, n, coat=None):
    # going as fast as it can
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "horse"
    for i in range(3):
        w.plate(at(-30 + 27 * i, 0, 60 + (2, 0, 3)[i]), d, f, ((24, 22, 25)[i] * k, (27, 25, 29)[i] * k, 26 * k), hue)
    w.plate(at(50, 0, 80), W.unit(f - d * 0.8), W.unit(d + f * 0.8), (16 * k, 19 * k, 40 * k), hue)
    w.plate(at(73, 0, 95), W.unit(d + f * 0.35), W.unit(f - d * 0.35), (14 * k, 15 * k, 34 * k), hue)
    w.part = "mane"
    w.plate(at(39, 0, 95), W.unit(d - f * 0.9), W.unit(d + f * 0.9), (6 * k, 10 * k, 38 * k), trim)
    w.plate(at(-58, 0, 63), W.unit(d + f * 0.4), W.unit(-f + d * 0.1), (8 * k, 8 * k, 36 * k), trim)
    w.part = "horse"
    a = (0.9, 0.5, -0.7, -1.0) if n % 2 else (-0.8, 1.0, 0.7, -0.5)
    for i, (x, z) in enumerate(((24, 8), (24, -8), (-32, 8), (-32, -8))):
        v = W.unit(-d * math.cos(a[i]) + f * math.sin(a[i]))
        p = at(x, z, 48)
        w.plate(p + v * 13 * k, np.cross(v, s), v, (9 * k, 10 * k, 25 * k), hue)
        g = W.unit(v - f * (0.9 if i < 2 else 0.2) * (1 if a[i] > 0 else 0.5))
        w.plate(p + (v * 26 + g * 12) * k, np.cross(g, s), g, (7 * k, 8 * k, 24 * k), trim)
    if coat is not None:                                          # it is wearing a tent
        w.part = "coat"
        for m in (-1, 1):
            for i in range(3):
                w.plate(at(-31 + 29 * i, m * 18, 49), W.unit(s * m + d * 0.15), f, (43 * k, 6 * k, 27.5 * k), coat if i % 2 == 0 else trim)


def shore(d):
    return (d @ S) - 0.045 * math.sin(4 * math.atan2(d @ F, d @ UP))


def rise(d):
    y = shore(d)
    if y > 0.10:
        return R + 6 + 6 * math.sin(26 * y)
    return R + 8 + 40 * smooth(0.34, 0.40, -y)


def onto(t, y, h=0.0):
    y = y + 0.045 * math.sin(4 * t)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.sqrt(max(0.0, 1 - y * y)) + S * y
    return W.unit(d) * (rise(W.unit(d)) + h)


def hut(w, t, y, k, hue, n, out):
    # nobody has seen anything at all except your hat
    c = onto(t, y, 6)
    d = W.unit(c)
    f = turned(d, S)
    s = np.cross(d, f)
    lift = 34 * k

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * k + d * (0 if out else 0)
    w.part = "step"
    for j in range(3):
        w.plate(at(56 + 11 * j, 0, 26 - 10 * j), d, s, (10 * k, 6 * k, 34 * k), W.BLUE)
    if out:
        w.part = "hood"                                           # a sort of tent
        for j in range(3):
            g = 0.45 * j
            w.plate(at(50 + 40 * math.sin(g + 0.3), 0, 60 + 44 * math.cos(g + 0.3)), W.unit(d * math.cos(g + 0.3) + f * math.sin(g + 0.3)), s, (24 * k, 5 * k, 58 * k), hue if j % 2 == 0 else W.BLUE)
    w.part = "hut"
    for m in (-1, 1):
        for j in range(4):
            w.plate(at(24 * j - 36, m * 34, 74), s, d, (22 * k, 7 * k, 78 * k), hue if j % 2 else W.BLUE)
        for g in (-1, 1):
            w.plate(at(g * 46, m * 23, 74), f, d, (20 * k, 7 * k, 78 * k), hue)
    w.plate(at(-46, 0, 70), f, d, (24 * k, 6 * k, 66 * k), W.BLUE)
    w.plate(at(0, 0, 33), d, f, (74 * k, 7 * k, 98 * k), C if hue != C else B)
    w.part = "roof"
    for m in (-1, 1):
        for j in (-1, 1):
            w.plate(at(j * 28, m * 21, 126), W.unit(d + s * m * 0.65), f, (50 * k, 7 * k, 54 * k), hue)
    w.part = "wheel"
    for m in (-1, 1):
        for g in (-1, 1):
            hoop(w, at(g * 34, m * 45, 22), s, d, 20 * k, 9, 8 * k, 7 * k, (C if hue != C else B,))
            w.plate(at(g * 34, m * 45, 22), s, W.unit(d + f * math.sin(n)), (6 * k, 5 * k, 32 * k), W.BLUE)


def pull(w, t, y, k, n, back):
    c = onto(t, y, 4)
    d = W.unit(c)
    f = turned(d, -S if back else S)
    horse(w, c, d, f, k, (B, W.BLUE, C)[n % 3], (C, B, W.BLUE)[n % 3], n)
    w.part = "trace"
    s = np.cross(d, f)
    for m in (-1, 1):
        stick(w, c + (d * 52 + s * m * 17 + f * 30) * k, c + (d * 42 + s * m * 21 - f * 74) * k, 5 * k, 5 * k, W.BLUE)
    person(w, c + (d * 74 - f * 4) * k, d, f, A, C, (1.2, 1.2), 0.62 * k)


def huts(w):
    n = 30
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        big = i in (2, 17)
        k = 1.75 if big else 1.0
        if abs(math.atan2(math.sin(t), math.cos(t))) < 0.16 or i in (1, 3, 16, 18):
            continue
        out = i % 3 != 1
        y = (0.26 + 0.05 * math.sin(2.3 * i)) if out else 0.02
        hut(w, t, y, k, (A, B, C)[i % 3] if not out else (B, C)[(i // 2) % 2], i, out)
        if not out:
            pull(w, t, y + 0.30, 1.05, i, False)
        if out:
            c = onto(t + 0.02, y + 0.19 * k ** 0.6, 4)            # you are in up to the neck
            d = W.unit(c)
            f = turned(d, S)
            for m in ((0,) if not big else (-1, 1)):
                p = c + np.cross(d, f) * m * 44
                w.part = "head"
                w.plate(p + d * 11 * k, d, f, (17 * k, 18 * k, 17 * k), C)
                w.part = "hat"
                w.plate(p + d * 24 * k, d, f, (34 * k, 6 * k, 34 * k), W.BLUE if i % 2 else B)
                w.plate(p + d * 30 * k, d, f, (18 * k, 7 * k, 18 * k), B if i % 2 else A)
    for i in range(24):
        t = math.tau * ((i * 0.618) % 1.0)
        y = 0.54 + 0.32 * ((i * 0.7549) % 1.0)
        if abs(math.atan2(math.sin(t), math.cos(t))) < 0.35:
            continue
        c = onto(t, y, 4)
        d = W.unit(c)
        f = turned(d, F + UP * math.sin(i))
        if i % 4 == 0:
            w.part = "sail"
            for m in (-1, 1):
                for x in range(3):
                    w.plate(c + f * (32 * x - 32) + np.cross(d, f) * m * (17 - 7 * abs(x - 1)) + d * 12, W.unit(np.cross(d, f) * m - d * 0.4), f, (24, 7, 31), B)
            stick(w, c + d * 20, c + d * 164, 7, 7, C)
            for h in range(3):
                w.plate(c + d * (58 + 33 * h) - f * (28 - 8 * h), np.cross(d, f), f, (31, 5, 56 - 16 * h), C if h % 2 else W.BLUE)
            continue
        w.part = "head"
        w.plate(c + d * 11, d, f, (18, 18, 18), C)
        w.part = "hat"
        w.plate(c + d * 24, d, f, (34, 6, 34), (B, W.BLUE)[i % 2])
        w.part = "arm"
        stick(w, c + f * 14, c + f * 32 + d * (34 if i % 3 == 0 else 6), 7, 7, C)


def pier(w):
    # he says that he is looking at a ship
    long = 13
    w.part = "pier"
    for j in range(long):
        y = -0.30 + 0.078 * j
        p = onto(0.0, y, 0)
        d = W.unit(UP * math.sqrt(1 - y * y) + S * y)
        f = turned(d, S)
        s = np.cross(d, f)
        c = d * (R + 152)
        for m in (-1, 0, 1):
            w.plate(c + s * m * 37, d, f, (35, 9, 46), W.BLUE if (j + m) % 2 else C)
        for m in (-1, 1):
            stick(w, d * (R + 4) + s * m * 46, c + s * m * 42 - d * 8, 10, 10, C)
            w.plate(c + s * m * 53 + d * 32, s, f, (7, 7, 46), C)
            w.plate(c + s * m * 53 + d * 17, s, d, (6, 6, 26), W.BLUE)
            if j % 2:
                w.plate(d * (R + 74) + s * 0, f, W.unit(s * m + d), (8, 8 - m, 118), W.BLUE)
        if j in (3, 6, 9):
            person(w, c + s * 14 + d * 5, d, f if j != 6 else -f, (B, A)[j % 2], C, (0.4, 0.4), 0.85)
    y = -0.30 + 0.078 * 12.4
    d = W.unit(UP * math.sqrt(1 - y * y) + S * y)
    f = turned(d, S)
    s = np.cross(d, f)
    c = d * (R + 150)
    w.part = "hall"
    for j in range(10):
        a = math.tau * j / 10
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + o * 92 + d * 46, o, d, (30, 8, 80), B if j % 2 else W.BLUE)
        w.plate(c + o * 72, d, np.cross(d, o), (54, 9, 42), C)
        stick(w, d * (R + 4) + o * 76, c + o * 76 - d * 8, 10, 10, C)
    for h in range(3):
        hoop(w, c + d * (104 + 25 * h), d, f, 80 - 27 * h, 11 - 2 * h, 34, 8, (B, C), 1.1)
    stick(w, c + d * 168, c + d * 226, 6, 6, W.BLUE)
    w.plate(c + d * 214 + s * 22, f, s, (22, 5, 38), A)
    y = -0.30 + 0.078 * 7.6
    d = W.unit(UP * math.sqrt(1 - y * y) + S * y)
    f = turned(d, F)
    c = d * (R + 158) + f * 28
    person(w, c, d, f, A, B, (1.7, 1.7), 1.05)
    w.part = "scope"
    v = W.unit(f - d * 0.32)
    for j in range(3):
        w.plate(c + d * 82 + f * 16 + v * (18 + 24 * j), np.cross(v, S), v, (9 + 3 * j, 9 + 3 * j, 23), C)


def town(w):
    made = []
    n = 0
    for i in range(420):
        z = 1 - 0.72 * (i + 0.5) / 420
        a = 2.399963 * i
        d = W.unit(-S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        if shore(d) > -0.44 or any(d @ e > 0.965 for e in made):
            continue
        made.append(d)
        n += 1
        f = turned(d, S)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        tall = 3 if shore(d) > -0.60 else 1 + n % 2
        hue = (W.BLUE, B, W.BLUE, C)[n % 4]
        w.part = "balcony"
        for h in range(1, tall):
            w.plate(c + f * 49 + d * (3 + 42 * h), d, s, (26, 6, 72), A)
        w.part = "window"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * 35 + s * m * 18 + d * (25 + 42 * h), f, d, (17, 6, 25), A if hue != B else C)
        w.part = "house"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * m * 29 + d * (22 + 42 * h), f, s, (40, 8, 80), hue)
                w.plate(c + s * m * 40 + d * (22 + 42 * h), s, f, (40, 8, 48), hue)
        w.part = "roof"
        w.plate(c + d * (42 * tall + 8), d, s, (74, 9, 90), B if hue != B else W.BLUE)
    for i in range(34):
        t = math.tau * (i + 0.5) / 34
        c = onto(t, -0.37, 4)
        d = W.unit(c)
        f = turned(d, S)
        person(w, c, d, f if i % 3 else np.cross(d, f), (B, A, W.BLUE)[i % 3], (C, B, W.BLUE)[(i // 2) % 3], (0.5, 0.5), 0.9)
        if i % 3 == 0:
            w.part = "parasol"
            hoop(w, c + d * 128 + f * 10, d, f, 22, 7, 30, 5, ((C, W.BLUE), (B, W.BLUE))[i % 2], 1.3)


def coast(w):
    def paint(d, i, h):
        y = shore(d)
        if y > 0.10:
            v = math.sin(26 * y)
            return ("sea", W.BLUE if v > 0.86 else A, (i + 2 * h) % 3 == 0 and y > 0.4, 0)
        if y > -0.34:
            return ("sand", W.BLUE if (i + h) % 3 else C, False, 0)
        if y > -0.44:
            return ("front", W.BLUE, False, 0)
        return ("town", W.BLUE if (i + h) % 3 else B, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pier(w)
    huts(w)
    town(w)
    coast(w)
    core(w)
    air.fill(w, "parcel", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="brolly")
    land.first(w, "scope", "hat", "head", "arm", "man", "horse", "mane", "trace", "step", "hood", "wheel", "roof", "hut", "pier", "hall", "sail", "parasol", "window", "balcony", "house", "sea", "sand", "front", "town", "core")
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
    "whole": look(S * 780 + F * 480 + UP * 760, UP * 380, 104, UP),
    "hut": look(onto(0.75, 0.62, 170), onto(0.50, 0.22, 90), 104, onto(0.6, 0.3)),
    "shore": look(onto(1.2, 0.16, 210), onto(1.85, 0.20, 50), 104, onto(1.4, 0.2)),
    "pier": look(onto(0.42, 0.30, 260), onto(-0.05, 0.26, 150), 104, onto(0.1, 0.2)),
    "under": look(onto(0.035, 0.0, 62), onto(0.0, 0.5, 90), 104, onto(0.0, 0.3)),
    "far": look(S * 640 - F * 760 + UP * 520, UP * 220, 104, UP),
}
PARTS = {"nucleus": "Carousel", "membrane": "Ripples", "cytoplasm": ("Seafront", "streams"), "sky": "Attheplugend"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Time", 2), ("Chelmon", "Charge", 4), ("HorseshoeCrab", "Mass", 4), ("Hapalochlaena", "Space", 4), ("Aurelia", "Mass", 4))]
HIVES = []
