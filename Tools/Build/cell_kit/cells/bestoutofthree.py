"""Two people in tin suits galloping at each other with very long poles, on purpose, in front of everybody they know.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bestoutofthree"
SEED = 4225
NAME = "It Is Best Out of Three"
DESCRIPTION = "Two people in tin suits galloping at each other with very long poles, on purpose, in front of everybody they know. There is a fence between them so that the horses do not have to be involved. He cannot see much, only a slot. He cannot hear either. What he can do is count, and it was four, and then it was three. Her scarf is on the end of the pole. A man is standing by with a hammer, to get him out again."
ORIGIN = {
    "maker": "a king with a free afternoon",
    "today": "poles",
    "needs": "somebody to fall off",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.22], [0.95, 0.00, 0.31])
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


def rise(d):
    z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * R
    k = min(1.0, max(0.0, (z - 330) / 170)) if d @ UP > 0 else 1.0
    return R - 2 + k * 16 * (1 + math.sin(6 * d @ F + 4 * d @ UP))


def knights(w):
    # one, two, three, four
    k = 1.75
    for n, (t, z, hue, trim) in enumerate(((-0.345, -52, C, B), (0.345, 52, A, B))):
        c = run(t, z, 4)
        d = W.unit(c)
        f = turned(d, F * (1 if n == 0 else -1))
        s = np.cross(d, f)
        horse(w, c, d, f, k, W.BLUE, trim, n, hue)

        def at(x, y, h):
            return c + (f * x + s * y + d * h) * k
        w.part = "tin"
        for m in (-1, 1):
            stick(w, at(2, m * 21, 74), at(26, m * 25, 50), 11 * k, 11 * k, W.BLUE)
            stick(w, at(26, m * 25, 50), at(20, m * 25, 24), 9 * k, 9 * k, W.BLUE)
            w.plate(at(25, m * 25, 20), d, f, (9 * k, 6 * k, 20 * k), hue)
        for h in range(2):
            w.plate(at(1 + 4 * h, 0, 84 + 17 * h), W.unit(f - d * 0.2), W.unit(d + f * 0.2), ((25, 33)[h] * k, 19 * k, 16 * k), (W.BLUE, hue)[h])
        hoop(w, at(12, 0, 124), d, f, 9 * k, 6, 20 * k, 6 * k, (W.BLUE,), 0.1)
        w.plate(at(22, 0, 126), f, s, (4 * k, 5 * k, 15 * k), trim)        # a slot
        w.part = "plume"
        for j in range(4):
            w.plate(at(6 - 9 * j, 0, 139 + 7 * j - 3 * j * j), W.unit(d + f * (0.5 * j - 0.3)), W.unit(-f + d * (0.5 - 0.4 * j)), (9 * k, 6 * k, 14 * k), hue)
        # the long pole, over the fence
        inside = 1 if s @ (S * -z) > 0 else -1
        w.part = "lance"
        a, b = at(-24, inside * -10 + 24 * inside, 92), at(150, inside * 40, 101)
        v = b - a
        for i in range(8):
            r = (13 - i) * 0.85 * k
            w.plate(a + v * (i + 0.5) / 8, W.unit(d - W.unit(v) * (d @ W.unit(v))), W.unit(v), (r, r, np.linalg.norm(v) / 8 * 0.96), hue if i % 2 else W.BLUE)
        w.plate(a + v * 0.28, W.unit(v), d, (26 * k, 6 * k, 26 * k), trim)
        w.part = "scarf"
        for j in range(4):
            w.plate(b - f * (6 + 13 * j) * k + d * (-10 - 5 * math.sin(1.6 * j)) * k, W.unit(s + f * 0.4 * math.cos(1.6 * j)), W.unit(f + s * 0.3 * math.sin(1.6 * j)), (15 * k, 4.5 * k, 12.5 * k), C if n else A)
        w.part = "shield"
        q = at(17, -inside * -21 * 1.0, 92) if False else at(20, inside * 23, 88)
        w.plate(q + d * 6 * k, W.unit(f + s * inside * 0.6), d, (28 * k, 6 * k, 22 * k), trim)
        w.plate(q - d * 13 * k, W.unit(f + s * inside * 0.6), d, (17 * k, 6 * k, 15 * k), hue)
        w.part = "divot"
        for j in range(7):
            p = W.unit(c - f * (120 + 31 * j) + s * 22 * (-1) ** j)
            w.plate(p * (R + 20 + 15 * (j % 3)), W.unit(p + f * 0.6 * math.sin(3 * j)), turned(p, s + f * 0.3), (15, 8, 19), B)


def fence(w):
    w.part = "fence"
    for i in range(23):
        t = (i - 11) * 0.078
        c = run(t, 0)
        d = W.unit(c)
        f = W.unit(F * math.cos(t) - UP * math.sin(t))
        for h in range(2):
            w.plate(c + d * (28 + 33 * h), S, f, (30, 10, 34.5), (C, W.BLUE, A, W.BLUE)[(i + 2 * h) % 4])
        w.plate(c + d * 82, d, f, (17, 8, 34.5), B)
    for i, (t, z) in enumerate(((0.62, -150), (-0.62, 150), (-0.70, -146), (0.72, 140), (0.10, -164), (-0.12, 166))):
        d = W.unit(run(t, z))
        f = turned(d, -S * z + UP * 0.1)
        s = np.cross(d, f)
        person(w, d * (R + 5), d, f, (B, C, A)[i % 3], (A, B, W.BLUE)[i % 3], ((2.6, 0.5), (0.5, 1.5), (0.4, 0.4))[i % 3], 0.98)
        if i in (0, 1):                                           # more poles, in case
            w.part = "rack"
            for j in range(5):
                p = d * (R + 8) + s * (54 + 15 * j) + f * -14
                stick(w, p, p + d * 178 - f * 38, 9, 9, (C, W.BLUE, A)[j % 3])
        if i == 4:                                                # and a hammer
            w.part = "rack"
            e = d * (R + 30) + s * 44
            stick(w, e, e + d * 60, 8, 8, W.BLUE)
            w.plate(e + d * 66, d, s, (20, 20, 37), B)


def stands(w):
    for m in (-1, 1):
        for row in range(4):
            for i in range(17):
                t = (i - 8) * 0.088
                z = m * (208 + 38 * row)
                c = run(t, z, 24 + 29 * row)
                d = W.unit(c)
                f = turned(d, -S * m)
                g = np.cross(d, f)
                w.part = "bench"
                w.plate(c, d, g, (39, 9, 41), W.BLUE if row % 2 else (C if m > 0 else A))
                if (i * 5 + row * 3) % 6 == 0 or row == 3 and abs(i - 8) < 3:
                    continue
                w.part = "crowd"
                hue = (B, C if m < 0 else A, B, W.BLUE)[(i + row) % 4]
                w.plate(c + d * 23, f, d, (27, 17, 34), hue)
                w.plate(c + d * 49, f, d, (15, 15, 15), W.BLUE)
                w.plate(c + d * (62 + 7 * (i % 3 == 0)), d, f, (21, 7, 21) if i % 3 else (13, 20, 13), (A, C)[(i + row) % 2])
        for i in range(-2, 3):                                    # the good seats
            c = run(i * 0.095, m * 336, 116)
            d = W.unit(c)
            f = turned(d, -S * m)
            g = np.cross(d, f)
            w.part = "box"
            w.plate(c + f * 26 + d * 6, f, g, (36, 8, 43), B)
            w.plate(c + d * (142 + 13 * (i % 2 == 0)), W.unit(d + f * 0.35), g, (92, 8, 43), C if i % 2 else B)
            w.plate(c + f * 43 + d * (122 + 13 * (i % 2 == 0)), f, g, (23, 7, 41), B if i % 2 else C)
            if abs(i) == 2:
                w.plate(c + f * 34 + g * np.sign(g @ (F * i)) * 21 + d * 66, f, d, (9, 9, 118), W.BLUE)
            if abs(i) < 2:
                person(w, c - f * 4, d, f, (C, A, C)[i + 1], B, (0.4, 2.7) if i else (1.3, 1.3), 0.95 if i else 1.1)
        for i in range(10):
            c = run((i - 4.5) * 0.168, m * 372, 0)
            d = W.unit(c)
            f = turned(d, F)
            w.part = "pole"
            for h in range(4):
                w.plate(c + d * (32 + 62 * h), S, d, (9, 9, 60), W.BLUE)
            w.part = "banner"
            for j in range(3):
                w.plate(c + d * (238 - 26 * j) + f * (22 + 3 * math.sin(2 * j)), W.unit(S + f * 0.3 * math.sin(2 * j + i)), f, (24, 6, 37 - 9 * j), (A, C, B)[(i + (m > 0)) % 3] if j != 1 else W.BLUE)


def tents(w):
    # they come with their own cook
    n = 0
    for i in range(58):
        z = 0.42 - 1.38 * (i + 0.5) / 58
        a = 2.399963 * i + 0.4
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(max(0.0, 1 - z * z))
        if d @ UP > 0 and abs(d @ S) < 0.80 and d @ UP > 0.34 or d @ UP > 0.12 and abs(d @ S) > 0.5:
            continue
        n += 1
        c = d * (rise(d) - 3)
        f = turned(d, F + S * math.sin(3 * i))
        k = 0.95 + 0.35 * ((i * 3) % 4) / 3
        hue = (C, A, B)[n % 3]
        w.part = "tent"
        hoop(w, c + d * 33 * k, d, f, 43 * k, 8, 62 * k, 8, (hue, W.BLUE))
        hoop(w, c + d * 82 * k, d, f, 32 * k, 8, 53 * k, 8, (W.BLUE, hue), 0.9)
        w.part = "pole"
        w.plate(c + d * 122 * k, f, d, (9, 9, 50 * k), B if hue != B else C)
        w.part = "banner"
        w.plate(c + d * 137 * k + f * 19, np.cross(d, f), f, (17, 6, 32), hue)
        if n % 4 == 1:
            p = W.unit(c + f * 92 * k)
            horse(w, p * (rise(p) + 4), p, turned(p, np.cross(d, f)), 0.85, (W.BLUE, C, B)[n % 3], (B, A, W.BLUE)[n % 3], n)


def field(w):
    def paint(d, i, h):
        z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * R
        if z < 178 and d @ UP > 0.25:
            return ("sand", W.BLUE if (i + 2 * h) % 7 else B, False, 0)
        return ("grass", (W.BLUE, C, W.BLUE, W.BLUE, B)[(i // 2 + h) % 5], (i + 2 * h) % 3 == 0 and d @ UP < 0.2, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    knights(w)
    fence(w)
    stands(w)
    tents(w)
    field(w)
    core(w)
    air.fill(w, "hat", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "man", "scarf", "plume", "lance", "shield", "tin", "mane", "horse", "coat", "divot", "rack", "fence", "crowd", "bench", "box", "banner", "pole", "tent", "sand", "grass", "core")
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
    "whole": look(F * 420 + S * 720 + UP * 860, UP * 540, 104, UP),
    "fence": look(run(-0.95, -26, 190), run(0.2, 0, 100), 104, UP),
    "clash": look(run(0.0, 190, 150), run(0.0, 0, 130), 104, UP),
    "slot": look(run(0.62, 62, 270), run(-0.35, -40, 130), 104, UP),
    "tents": look(run(2.2, 60, 150), run(2.9, 0, 60), 104, W.unit(run(2.2))),
    "far": look(-F * 860 - S * 520 + UP * 460, UP * 340, 104, UP),
}
PARTS = {"nucleus": "Marquees", "membrane": "Colosseum", "cytoplasm": ("Coronation", "streams"), "sky": "Castles"}
FLORA = [
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Buceros", "Charge", 4), ("Pseudobiceros", "Space", 4), ("LaceBug", "Time", 4), ("Lampris", "Mass", 4), ("Quetzal", "Mass", 4))]
HIVES = []
