"""A town in the wild west that is only fronts, held up with sticks round the back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nothingbehindit"
SEED = 4216
NAME = "Do Not Lean on the Bank"
DESCRIPTION = "A town in the wild west that is only fronts, held up with sticks round the back. There is a saloon with one room, painted on. Two men have been about to shoot each other since half past nine, and in a minute they will stop again for a cloud. The mountain is on wheels. Behind the sheriff there is a lady with sandwiches. The horse has eaten the last four pages, so nobody knows who wins."
ORIGIN = {
    "maker": "somebody with a camera and a bit of desert",
    "today": "fronts, and a lot of sticks",
    "needs": "the sun to come out again",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


def rise(d):
    z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * R
    q = min(1.0, max(0.0, (z - 420) / 160))
    return R - 6 + q * 34 * (1 + math.sin(5 * d @ F + 3 * d @ UP))


def front(w, t, m, wide, floors, n):
    # the bank, the barber, the other bank
    c = run(t, m * 150, -4)
    d = W.unit(c)
    a = W.unit(F * math.cos(t) - UP * math.sin(t))
    o = np.cross(a, d)
    o = o if o @ (S * m) < 0 else -o

    def at(x, y, z=0.0):
        return c + a * x + d * y + o * z
    col, trim = (C, B, A, C, B)[n % 5], (A, C, B, B, A)[n % 5]
    hh = 58 * floors
    w.part = "front"
    for h in range(floors):
        for i in range(2):
            w.plate(at((i - 0.5) * wide / 2, 58 * h + 30), o, d, (wide / 2 * 0.96, 8, 55), col)
    for i in range(3):                                            # taller than it needs to be. It has nothing behind it
        k = ((1, 1, 1), (1, 0.7, 0.4), (0.94, 0.94, 0.5))[n % 3][i]
        w.plate(at(0, hh + 14 + 25 * i), o, a, (23, 8, wide * k), col if i != 1 else trim)
    w.part = "window"
    for h in range(floors):
        for x in (-0.28, 0.28):
            w.plate(at(x * wide, 58 * h + 34, 7), o, d, (wide * 0.23, 7, 34), W.BLUE)
    w.plate(at(0, 27, 7), o, d, (25, 7, 48), trim)
    w.part = "porch"
    for i in range(3):
        w.plate(at((i - 1) * wide / 3, 66, 27), W.unit(d + o * 0.35), a, (54, 7, wide / 3 * 0.95), trim)
        w.plate(at((i - 1) * wide / 3, 7, 27), d, a, (52, 9, wide / 3 * 0.95), W.BLUE)
    for x in (-0.46, 0.46):
        w.plate(at(x * wide, 35, 49), o, d, (8, 8, 56), W.BLUE)
    w.part = "stick"                                              # and this is the rest of the town
    for x in (-0.38, 0.0, 0.38):
        for y, z in ((0.92, 128), (0.5, 72)):
            stick(w, at(x * wide, hh * y, -8), at(x * wide, 4, -z), 9, 9, C if col != C else B)
        w.plate(at(x * wide, hh * 0.5 + 12, -8), o, d, (9, 8, hh * 0.96), W.BLUE)
    stick(w, at(-0.44 * wide, 34, -14), at(0.44 * wide, hh * 0.9, -14), 8, 7, W.BLUE)
    w.plate(at(0.0, 8, -132), d, a, (24, 15, wide * 0.7), B)      # sandbags


def town(w):
    for m in (-1, 1):
        t, n = -0.98, 0
        while t < 0.98:
            wide = (104, 86, 118, 92, 110)[(n * 3 + (m > 0) * 2) % 5]
            st = wide / R * 1.10
            front(w, t + st / 2, m, wide, 2 + (n * 5 + (m > 0)) % 3 // 1 % 2 + (n % 4 == 1), n + (m > 0) * 2)
            t += st
            n += 1


def cowboy(w, c, u, f, n, k):
    # since half past nine
    s = np.cross(u, f)

    def at(x, z, y):
        return c + (f * x + s * z + u * y) * k
    w.part = "man"
    for m in (-1, 1):
        stick(w, at(0, m * 20, 3), at(-2, m * 9, 42), 12 * k, 13 * k, W.BLUE)
        w.plate(at(5, m * 21, 4), u, f, (11 * k, 8 * k, 23 * k), B)
        stick(w, at(0, m * 18, 68), at(-6, m * 34, 52), 9 * k, 9 * k, (C, B)[n])
        stick(w, at(-6, m * 34, 52), at(10, m * 30, 40), 8 * k, 8 * k, (C, B)[n])
        w.plate(at(5, m * 25, 37), s, W.unit(f - u * 0.6), (9 * k, 5 * k, 19 * k), A)
    for h in range(2):
        w.plate(at(0, 0, 50 + 17 * h), f, u, ((25, 32)[h] * k, 18 * k, 16 * k), (C, B)[n])
    w.plate(at(0, 0, 86), f, u, (18 * k, 18 * k, 19 * k), W.BLUE)
    w.part = "hat"
    w.plate(at(0, 0, 97), u, s, (30 * k, 4 * k, 44 * k), (B, C)[n])
    w.plate(at(0, 0, 107), u, f, (17 * k, 15 * k, 22 * k), (B, C)[n])
    w.plate(at(9.5, 0, 91 - 22), W.unit(f + u * 0.4), s, (9 * k, 6 * k, 20 * k), A)


def film(w):
    for n, t in enumerate((0.30, -0.30)):
        c = run(t, 0, -3)
        d = W.unit(c)
        cowboy(w, c, d, turned(d, F * (-1 if n == 0 else 1)), n, 1.45)
    # the camera is up there
    g = run(-0.62, 74, 0)
    d = W.unit(g)
    w.part = "crane"
    f = turned(d, F - S * 0.3)
    s = np.cross(d, f)
    for m in (-1, 1):
        for x in (-34, 34):
            hoop(w, g + f * x + s * m * 34 + d * 14, s, d, 12, 6, 11, 8, (B,))
    w.plate(g + d * 24, d, f, (62, 13, 88), C)
    for h in range(3):
        w.plate(g + d * (46 + 34 * h), f, d, (26, 26, 32), W.BLUE if h % 2 else C)
    top = g + d * 134
    end = UP * (R + 330) - F * 70 + S * 20
    v = end - top
    for i in range(8):
        for m in (-1, 1):
            stick(w, top + v * i / 8 + s * m * 11, top + v * (i + 0.96) / 8 + s * m * 11, 8, 8, C)
        stick(w, top + v * (i + 0.1) / 8 + s * 10 * (-1) ** i, top + v * (i + 0.9) / 8 - s * 10 * (-1) ** i, 6, 6, W.BLUE)
    w.plate(top - W.unit(v) * 46, W.unit(v), d, (42, 40, 42), B)
    e = W.unit(run(0.22, 0, 60) - end)
    r = W.unit(np.cross(e, UP))
    o = np.cross(r, e)
    w.part = "camera"
    w.plate(end - UP * 6, UP, F, (76, 8, 76), W.BLUE)
    b = end + e * 44 + UP * 36
    w.plate(b, r, e, (44, 32, 64), B)
    for i in range(3):
        w.plate(b + e * (42 + 12 * i), e, o, (18 + 7 * i, 11, 18 + 7 * i), W.BLUE if i % 2 else C)
    for m in (-1, 1):
        hoop(w, b + o * 44 - e * m * 24, r, o, 21, 9, 13, 8, (A,))
    person(w, end - e * 14 + UP * 0, UP, e, A, C, (1.5, 1.5), 0.86)
    # lamps, and somebody holding a sheet on a stick
    for i, (t, z) in enumerate(((-0.20, 92), (0.16, -92), (0.52, 88), (0.05, 96))):
        p = run(t, z, 0)
        d = W.unit(p)
        w.part = "lamp"
        for j in range(3):
            a = math.tau * j / 3
            stick(w, p + (F * math.cos(a) + S * math.sin(a)) * 26, p + d * 74, 6, 6, B)
        stick(w, p + d * 74, p + d * 138, 7, 7, B)
        e = W.unit(run(0.3 if i % 2 else -0.3, 0, 70) - p - d * 150)
        hoop(w, p + d * 152, e, d, 25, 8, 25, 8, (B, W.BLUE), -0.4)
        w.plate(p + d * 152 - e * 6, e, d, (38, 9, 38), A)
    for i, (t, z) in enumerate(((-0.40, 96), (-0.52, -30), (-0.60, 8), (-0.56, -78), (0.62, 40), (0.70, -40), (0.82, 12))):
        p = run(t, z, -2)
        d = W.unit(p)
        person(w, p, d, turned(d, UP), (A, B, C, W.BLUE)[i % 4], (C, A, B)[i % 3], ((0.6, 0.6), (1.4, 0.4), (0.4, 2.5))[i % 3], 0.78)
        if i in (1, 2):                                           # it has his name on the back
            w.part = "chair"
            f = turned(d, UP)
            w.plate(p - f * 26 + d * 58, f, np.cross(d, f), (22, 7, 44), C)
            for m in (-1, 1):
                w.plate(p - f * 14 + np.cross(d, f) * m * 24 + d * 26, np.cross(d, f), W.unit(d + f * 0.5), (7, 7, 60), W.BLUE)
    # the last four pages
    p = run(0.10, -98, 0)
    d = W.unit(p)
    f = turned(d, F + S * 0.4)
    s = np.cross(d, f)
    w.part = "horse"
    for i in range(4):
        hoop(w, p + f * (i - 1.5) * 25 + d * 78, f, d, (24, 26, 27, 23)[i], 7, 24, 10, (B, B, W.BLUE) if i % 2 else (B,), 0.0, 0.5 * (i % 2))
    for x in (-38, 34):
        for m in (-1, 1):
            stick(w, p + f * x + s * m * 12 + d * 2, p + f * x + s * m * 14 + d * 60, 11, 11, B)
    for i in range(3):
        w.plate(p + f * (56 + 13 * i) + d * (102 + 15 * i), W.unit(f - d * 0.7), W.unit(d + f * 0.7), (17, 24 - 3 * i, 22), B)
    w.plate(p + f * 106 + d * 128, W.unit(d + f * 0.4), W.unit(f - d * 0.4), (17, 19, 44), B)
    for i in range(4):
        w.plate(p + f * (134 + 5 * i) + d * (112 - 9 * i) + s * (i - 1.5) * 9, W.unit(d + s * 0.4 * (i - 1.5)), f, (19, 5, 25), A)


def lot(w):
    # they were going to do the one about Rome after lunch
    for k in range(9):                                            # a mountain, on wheels
        x = (k - 4) * 62
        p = W.unit(run(1.42, 0) + S * x * 0.98)
        h = 150 - 24 * abs(k - 4) + 24 * math.sin(2.2 * k)
        f = turned(p, UP)
        for j in range(3):
            w.part = "paint"
            w.plate(p * (R + 24 + h * (j + 0.5) / 3), f, p, (62 * (1 - 0.16 * j), 8, h / 3 * 0.97), (B, B, W.BLUE)[j] if k % 2 else (C, B, W.BLUE)[j])
        w.part = "stick"
        stick(w, p * (R + 20 + h * 0.8) - f * 8, p * (R + 2) - f * 86, 9, 9, C)
        hoop(w, p * (R + 10) + f * 8, np.cross(p, f), p, 9, 5, 9, 7, (B,))
    for i in range(7):                                            # Rome
        d = W.unit(run(2.3, (i - 3) * 74))
        f = turned(d, F)
        w.part = "paint"
        for h in range(3 + i % 2):
            w.plate(d * (R + 26 + 52 * h), f, d, (30, 10, 50), W.BLUE if h % 2 else C)
        w.plate(d * (R + 20 + 52 * (3 + i % 2)), d, f, (46, 14, 46), C)
        w.part = "stick"
        stick(w, d * (R + 120) - f * 8, d * (R + 2) - f * 90, 9, 9, B)
    for k in range(12):                                           # the sea, folded up, and a ship
        for j in range(3):
            d = W.unit(run(3.35 + 0.15 * j, (k - 5.5) * 52))
            f = turned(d, F)
            w.part = "wave"
            w.plate(d * (R + 26 + 13 * math.sin(1.6 * k + 2 * j)), f, W.unit(d + np.cross(d, f) * 0.4 * math.cos(1.6 * k + 2 * j)), (50, 8, 56), A if (k + j) % 3 else W.BLUE)
    d = W.unit(run(3.43, 20))
    f = turned(d, F)
    s = np.cross(d, f)
    w.part = "paint"
    for i in range(5):
        w.plate(d * (R + 76 + 5 * abs(i - 2)) + s * (i - 2) * 42, f, s, (48, 9, 41), C)
    for x in (-52, 40):
        w.plate(d * (R + 190) + s * x, f, d, (9, 9, 190), B)
        for h in range(3):
            w.plate(d * (R + 142 + 48 * h) + s * x + f * 9, f, s, (42, 7, 92 - 20 * h), W.BLUE)
    d = W.unit(run(4.6, -30))                                     # the moon
    f = turned(d, F)
    s = np.cross(d, f)
    w.part = "paint"
    for h in range(6):
        hoop(w, d * (R + 50 + 40 * h), d, f, (38, 46, 46, 40, 28, 12)[h], (8, 9, 9, 8, 7, 5)[h], 38, 9, (A, A, C) if h % 2 else (A, W.BLUE, A), 0.0 if h < 3 else 0.35, 0.5 * (h % 2))
    for i in range(4):
        a = math.tau * i / 4 + 0.4
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(d * (R + 40) + o * 60, np.cross(d, o), d, (46, 8, 84), C)
    for n in range(26):                                           # some of these are real
        z = 1 - 2 * ((n * 0.7549 + 0.1) % 1.0)
        a = math.tau * ((n * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(d @ S) < 0.60:
            continue
        f = turned(d, F + UP * 0.1)
        s = np.cross(d, f)
        c = d * (rise(d) - 4)
        w.part = "cactus"
        for h in range(4):
            hoop(w, c + d * (22 + 37 * h), d, f, 18 - 2 * h, 6, 35, 9, (A, W.BLUE) if h % 2 else (A,), 0.0, 0.5 * (h % 2))
        for m in (-1, 1):
            stick(w, c + s * m * 18 + d * (62 + 16 * m), c + s * m * 47 + d * (66 + 16 * m), 15, 15, A)
            stick(w, c + s * m * 45 + d * (66 + 16 * m), c + s * m * 45 + d * (122 + 16 * m), 15, 15, A)


def country(w):
    def paint(d, i, h):
        z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * R
        if z < 120 and d @ UP > 0.4:
            return ("street", W.BLUE if (i + 2 * h) % 4 else C, False, 0)
        return ("sand", (C, W.BLUE, W.BLUE, B)[(i // 2 + h) % 4], (i + 2 * h) % 3 == 0 and (d @ UP < 0.3 or z > 330), 0)
    ground(w, rise, 45, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    film(w)
    town(w)
    lot(w)
    country(w)
    core(w)
    air.fill(w, "cactus", "fence", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="barrel")
    land.first(w, "man", "hat", "camera", "chair", "horse", "lamp", "crane", "cactus", "window", "porch", "paint", "wave", "front", "stick", "street", "sand", "core")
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
    "whole": look(F * 700 + S * 480 + UP * 820, UP * 540, 104, UP),
    "street": look(run(-0.86, 0, 110), run(0.05, 0, 110), 104, UP),
    "behind": look(run(0.30, 330, 60), run(-0.25, 150, 110), 104, UP),
    "camera": look(UP * (R + 420) - F * 210 + S * 60, run(0.25, 0, 50), 104, UP),
    "low": look(run(2.0, 40, 70), run(1.42, 0, 110), 104, W.unit(run(2.0))),
    "far": look(-F * 760 + S * 620 + UP * 460, UP * 340, 104, UP),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Cactusrow", "cytoplasm": ("Drought", "streams"), "sky": "Saguaro"}
FLORA = [
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Flyingfish", "Charge", 5), ("Gallus", "Time", 4), ("SpiderCrab", "Mass", 4), ("Amblyrhynchus", "Space", 4), ("Euprymna", "Space", 4))]
HIVES = []
