"""A hole in the pavement that is a mile deep, and it was done this morning in chalk.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itisonlychalk"
SEED = 4282
NAME = "It Is Only Chalk"
DESCRIPTION = "It took her five hours on her hands and knees. It has got ledges and waterfalls and a little bridge, and from the one place where you are meant to stand it goes down for ever. Everybody knows, and everybody is still walking round the edge of it. There is a dog who will not go near it at all, and it is going to rain at four. Fly up the street to the mark where you are meant to stand, and then go straight in, because one of them has turned out to be real"
ORIGIN = {
    "maker": "a box of chalks and two sore knees",
    "today": "a pavement, and one place to stand",
    "needs": "the rain, at four o'clock",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.30], [0.94, 0.20, 0.30])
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


R = 694.0
MOUTH = 262.0
STEPS = 9
STAND = spot(0.0, 0.52)


def rise(d):
    return R + 2


def flat(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def hole(w):
    # five hours, and it goes down for ever
    deep = R - 478.0
    for h in range(STEPS):
        r0 = MOUTH * (1 - h / STEPS) ** 0.82
        r1 = MOUTH * (1 - (h + 1) / STEPS) ** 0.82 if h < STEPS - 1 else 0.0
        y0 = R - 4 - deep * h / STEPS
        tall = deep / STEPS
        n = max(7, int(math.tau * r0 / 48))
        hue = (C, A, B)[h % 3]
        off = 0.34 * h
        w.part = "drop"
        for j in range(n):
            a = math.tau * (j + off) / n
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(UP * (y0 - tall / 2) + o * (r0 + 4), o, np.cross(UP, o), (tall - 13, 9, math.tau * r0 / n * 0.95), hue)
        if h == STEPS - 1:
            w.plate(UP * (y0 - tall), UP, F, (58, 8, 58), W.BLUE)
            break
        w.part = "ledge"
        m = max(6, int(math.tau * (r0 + r1) / 2 / 46))
        for j in range(m):
            a = math.tau * (j + off) / m
            o = F * math.cos(a) + S * math.sin(a)
            rr = (r0 + r1) / 2
            w.plate(UP * (y0 - tall) + o * rr, UP, np.cross(UP, o), (max(9.0, (r0 - r1) * 0.84), 8, math.tau * rr / m * 0.93), W.BLUE if (j + h) % 5 else hue)
        for j in range(3):                                        # everything in it is small, which is how it is done
            a = 2.399963 * (3 * h + j)
            o = F * math.cos(a) + S * math.sin(a)
            k = 0.52 * (1 - h / STEPS) + 0.10
            p = UP * (y0 - tall + 5) + o * (r0 + r1) / 2
            if j == 0:
                w.part = "pine"
                for e in range(3):
                    hoop(w, p + UP * (22 + 26 * e) * k, UP, o, (27 - 8 * e) * k, 5, 27 * k, 6 * k, (A,) if hue != A else (B,), 0.8)
            elif h < 6:
                person(w, p, UP, np.cross(UP, o), (B, C)[j % 2], A, (0.6, 0.6), k * 0.9)
    for i, a in enumerate((2.3, 4.0)):                            # and waterfalls
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        w.part = "fall"
        for h in range(STEPS - 1):
            r0 = MOUTH * (1 - h / STEPS) ** 0.82
            y0 = R - 4 - deep * h / STEPS
            for m in (-1, 0, 1):
                w.plate(UP * (y0 - deep / STEPS / 2) + o * (r0 - 12) + t * m * (13 - h), o, UP, (11 - 0.7 * h, 6, deep / STEPS * 1.02), A if m else W.BLUE)
    w.part = "bridge"
    v = W.unit(F * 0.5 + S)
    s = np.cross(UP, v)
    r = MOUTH * (1 - 3 / STEPS) ** 0.82
    y = R - 4 - deep * 3 / STEPS
    for j in range(9):
        z = (j - 4) / 4.5
        w.plate(UP * (y + 26 - 26 * z * z) + v * z * r, W.unit(UP + v * 0.3 * z), s, (r / 4.5 * 0.9, 7, 36), C)
        for m in (-1, 1):
            w.plate(UP * (y + 44 - 26 * z * z) + v * z * r + s * m * 18, s, v, (18, 5, r / 4.5 * 0.92), C)


def artist(w):
    d = flat(-MOUTH - 66, 40)
    f = turned(d, UP - d)
    s = np.cross(d, f)
    c = d * (R + 8)
    w.part = "artist"                                             # on her hands and knees
    k = 1.7
    w.plate(c + (d * 44 - f * 6) * k, W.unit(d - f * 0.1), f, (30 * k, 19 * k, 54 * k), A)
    w.plate(c + (d * 54 + f * 36) * k, d, f, (19 * k, 21 * k, 20 * k), C)
    w.plate(c + (d * 68 + f * 36) * k, d, f, (34 * k, 7 * k, 34 * k), B)
    for m in (-1, 1):
        w.plate(c + (s * m * 10 - f * 26 + d * 20) * k, W.unit(f + d * 0.2), d, (13 * k, 13 * k, 34 * k), W.BLUE)
        w.plate(c + (s * m * 10 - f * 47 + d * 7) * k, d, f, (12 * k, 11 * k, 32 * k), W.BLUE)
        stick(w, c + (s * m * 15 + f * 18 + d * 42) * k, c + (s * m * 13 + f * 34 + d * 4) * k, 8 * k, 8 * k, C)
    w.part = "chalk"
    for i in range(9):
        e = flat(-MOUTH - 96 - 24 * (i % 3), 128 + 27 * (i // 3))
        g = turned(e, F + S * (0.5 + 0.1 * i))
        w.plate(e * (R + 15), e, g, (13, 13, 42), (C, A, B)[i % 3])
    d = flat(-MOUTH - 130, -110)                                  # and a hat for the money
    w.part = "tin"
    hoop(w, d * (R + 20), d, turned(d, F), 24, 8, 28, 7, (B,), 0.1)
    for j in range(3):
        w.plate(d * (R + 30 + 5 * j) + F * (5 * j - 5), W.unit(d + S * 0.2 * j), F, (13, 5, 13), C)


def crowd(w):
    n = 27
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if abs(math.atan2(math.sin(a), math.cos(a))) < 0.22 or math.cos(a - 3.0) > 0.86:
            continue
        r = MOUTH + 48 + 40 * (i % 3)
        d = flat(r * math.cos(a), r * math.sin(a))
        g = turned(d, (UP - d) if i % 3 else np.cross(UP, d) * (1 if i % 2 else -1))
        person(w, d * (R + 8), d, g, (B, A, W.BLUE, C)[i % 4], (C, W.BLUE, B)[i % 3], ((0.4, 0.4), (1.9, 1.9), (0.5, 2.2))[i % 3], 1.15 if i % 5 else 0.75)
    d = STAND
    f = turned(d, UP - d)
    s = np.cross(d, f)
    w.part = "mark"                                               # stand here
    for m in (-1, 1):
        w.plate(d * (R + 10) + s * m * 19, d, W.unit(f + s * m * 0.2), (20, 6, 46), C)
        w.plate(d * (R + 10) + s * m * 23 + f * 31, d, f, (17, 6, 12), C)
    hoop(w, d * (R + 9), d, f, 66, 14, 6, 9, (C,))
    d = flat(MOUTH + 210, 150)                                    # he is not going near it
    f = turned(d, d - UP * (d @ UP))
    s = np.cross(d, f)
    c = d * (R + 8)
    w.part = "dog"
    k = 1.3
    for x in (-15, 13):
        w.plate(c + (f * x + d * 34) * k, d, f, (22 * k, 22 * k, 27 * k), B)
        for m in (-1, 1):
            w.plate(c + (f * x * 1.2 + s * m * 8 + d * 12) * k, f, d, (7 * k, 7 * k, 22 * k), B)
    w.plate(c + (f * 34 + d * 52) * k, W.unit(d + f * 0.3), f, (19 * k, 18 * k, 24 * k), B)
    for m in (-1, 1):
        w.plate(c + (f * 27 + s * m * 12 + d * 52) * k, s, d, (12 * k, 5 * k, 22 * k), C)
    w.plate(c + (-f * 34 + d * 28) * k, W.unit(d + f), W.unit(d * 0.6 - f), (6 * k, 6 * k, 26 * k), B)
    person(w, d * (R + 8) - f * 74, d, f, C, A, (0.4, 1.3), 1.15)


def copies(w):
    # none of the others are real
    at = []
    for i, (a, q) in enumerate(((0.9, 1.18), (2.5, 1.05), (4.1, 1.22), (5.6, 1.55), (1.7, 1.95), (3.3, 2.1), (0.2, 2.4))):
        d = spot(a, q)
        at.append(d)
        f = turned(d, UP)
        s = np.cross(d, f)
        w.part = "picture"
        x = np.zeros(3)
        r = 118.0
        k = 0
        while r > 12:                                             # each ring a little further over
            n = max(6, int(math.tau * r / 40))
            for j in range(n):
                g = math.tau * (j + 0.5 * (k % 2)) / n
                o = f * math.cos(g) + s * math.sin(g)
                e = W.unit(d * R + x + o * r)
                w.plate(e * (R + 11), e, turned(e, np.cross(d, o)), (20, 6, math.tau * r / n * 0.93), (C, B, A)[(k + i) % 3])
            x = x + f * 5
            r -= 21
            k += 1
        for j in range(5):
            g = math.tau * j / 5 + i
            e = W.unit(d * R + (f * math.cos(g) + s * math.sin(g)) * 158)
            person(w, e * (R + 8), e, turned(e, d - e), (A, B, W.BLUE)[(i + j) % 3], (B, C, A)[j % 3], (0.4, 0.4 + 1.5 * (j % 2)), 1.05)
    return at


def city(w):
    made = [spot(a, q) for a, q in ((0.9, 1.18), (2.5, 1.05), (4.1, 1.22), (5.6, 1.55), (1.7, 1.95), (3.3, 2.1), (0.2, 2.4))]
    m0 = len(made)
    n = 0
    for i in range(420):
        z = 0.80 - 1.78 * (i + 0.5) / 420
        q = math.acos(z)
        a = 2.399963 * i
        d = spot(a, q)
        if abs(math.sin(a)) * math.sin(q) < 0.17 and math.cos(a) > 0 or q < 0.70 or any(d @ e > (0.957 if k < m0 else 0.979) for k, e in enumerate(made)):
            continue
        made.append(d)
        n += 1
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 4)
        if n % 6 == 0:
            w.part = "tree"
            stick(w, c, c + d * 60, 12, 12, W.BLUE)
            hoop(w, c + d * 82, d, f, 40, 8, 40, 10, (A,), 0.25)
            hoop(w, c + d * 115, d, f, 25, 6, 34, 10, (A, W.BLUE), 0.8)
            continue
        tall = 2 + (5 * n) % 3
        hue = (B, W.BLUE, W.BLUE, C)[n % 4]
        w.part = "awning"
        w.plate(c + f * 70 + d * 58, W.unit(d + f * 0.5), s, (44, 7, 108), (C, A, B)[n % 3])
        w.part = "window"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * 52 + s * m * 28 + d * (32 + 60 * h), f, d, (24, 7, 34), A if (n + h) % 3 else C)
        w.part = "house"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * m * 44 + d * (31 + 60 * h), f, s, (57, 9, 114), hue)
                w.plate(c + s * m * 57 + d * (31 + 60 * h), s, f, (57, 9, 76), hue)
        w.part = "roof"
        for m in (-1, 1):
            w.plate(c + f * m * 27 + d * (60 * tall + 25), W.unit(d + f * m * 0.9), s, (76, 9, 126), B if hue != B else W.BLUE)


def pavement(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q * R < MOUTH + 28:
            return None
        return ("slab", W.BLUE if (i + h) % 7 else B, (i + 2 * h) % 3 == 0 and q > 0.8, 0)
    ground(w, rise, 60, paint)
    w.part = "slab"
    n = 34
    for j in range(n):
        a = math.tau * j / n
        d = flat((MOUTH + 22) * math.cos(a), (MOUTH + 22) * math.sin(a))
        w.plate(d * (R + 3), d, turned(d, np.cross(UP, d)), (32, 12, math.tau * MOUTH / n * 1.02), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    artist(w)
    crowd(w)
    hole(w)
    copies(w)
    city(w)
    pavement(w)
    core(w)
    land.first(w, "chalk", "tin", "mark", "dog", "hat", "man", "artist", "bridge", "fall", "pine", "drop", "ledge", "picture", "awning", "window", "tree", "roof", "house", "slab", "core")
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
    "whole": look(F * 420 + UP * 1130 + S * 120, UP * 560, 104, UP),
    "mark": look(STAND * (R + 190), UP * (R - 150) - F * 60, 104, UP),
    "in": look(UP * (R + 60) + F * 110 + S * 40, UP * 480 - F * 20, 104, F),
    "up": look(UP * 530 + F * 20, UP * 900 - F * 60, 104, F),
    "copy": look(spot(1.25, 1.0) * (R + 260), spot(0.9, 1.18) * R, 104, UP),
    "far": look(-F * 940 + S * 480 + UP * 420, UP * 120, 104, UP),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Contours", "cytoplasm": ("Schoolroom", "layers"), "sky": "Pleats"}
FLORA = [
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pipa", "Charge", 4), ("Caddis", "Space", 4), ("Salamander", "Mass", 4), ("Sunbittern", "Time", 4), ("Mudskipper", "Mass", 4))]
HIVES = []
