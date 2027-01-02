"""Seven rounds of a long sandy track with four horses each, and the corner is where it all goes wrong.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "losethewheel"
SEED = 4224
NAME = "The Corner Is Where You Lose the Wheel"
DESCRIPTION = "Seven rounds of a long sandy track with four horses each, and the corner is where it all goes wrong. They count the rounds with seven stone dolphins, and a boy tips one over each time. The blue one went in too close and now has got one wheel. The purple one is looking behind him. There is a post in the middle that came from another country. A quarter of a million people are standing on the seats, and one of them has brought a chicken."
ORIGIN = {
    "maker": "an emperor who wanted to be liked",
    "today": "horses, and corners",
    "needs": "a green one to win",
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


LONG = 225


def G(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def lap(d):
    # how far from the stone bit in the middle
    r = math.acos(max(-1.0, min(1.0, d @ UP))) * R
    a = math.atan2(d @ S, d @ F)
    x, z = r * math.cos(a), r * math.sin(a)
    return math.hypot(max(0.0, abs(x) - LONG), z)


def rise(d):
    q = lap(d)
    if q < 188:
        return R - 2
    if q < 400:
        return R + 20
    return R + 6 + 10 * math.sin(7 * d @ F + 3 * d @ S)


def track(u, q):
    # u goes round once
    side = 2 * LONG
    bend = math.pi * q
    g = (u % 1.0) * 2 * (side + bend)
    if g < side:
        return -LONG + g, -q
    g -= side
    if g < bend:
        a = g / q
        return LONG + q * math.sin(a), -q * math.cos(a)
    g -= bend
    if g < side:
        return LONG - g, q
    a = (g - side) / q
    return -LONG - q * math.sin(a), q * math.cos(a)


def chariots(w):
    for n, (u, q, hue, trim) in enumerate(((0.06, 112, C, B), (0.20, 84, A, C), (0.33, 132, B, A), (0.47, 98, C, A), (0.62, 128, A, B), (0.77, 88, B, C), (0.91, 130, C, B))):
        x, z = track(u, q)
        e, g = track(u + 0.012, q)
        d = G(x, z)
        f = turned(d, G(e, g) - d)
        s = np.cross(d, f)
        c = d * (R + 6)
        broken = n == 1
        up = W.unit(d + s * (0.5 if broken else 0.0))
        for i in range(4):
            p = W.unit(c + f * (78 - 8 * abs(i - 1.5)) + s * (i - 1.5) * 25)
            horse(w, p * (R + 5), p, turned(p, f), 0.70, hue if i % 2 else W.BLUE, trim, i + n)
        w.part = "cart"
        w.plate(c - f * 14 + up * 32, up, f, (46, 7, 40), trim)
        w.plate(c + f * 8 + up * 52, W.unit(f + up * 0.2), up, (46, 7, 40), hue)
        for m in (-1, 1):
            w.plate(c - f * 8 + s * m * 24 + up * 48, np.cross(up, f), f, (30, 6, 32), hue)
            if broken and m > 0:                                  # that is it, over there
                hoop(w, c - f * 74 + s * 58 + d * 24, W.unit(s + f * 0.8), d, 20, 7, 7, 7, (trim,))
                continue
            w.part = "wheel"
            hoop(w, c - f * 16 + s * m * 33 + d * 22, s, d, 20, 7, 7, 7, (trim,))
            w.part = "cart"
        stick(w, c + f * 10 + d * 32, c + f * 54 + d * 42, 6, 6, W.BLUE)
        w.part = "man"
        b = c - f * 12 + up * 38
        w.plate(b + up * 14, f, up, (17, 15, 27), W.BLUE)
        w.plate(b + up * 42, W.unit(f - up * 0.3), W.unit(up + f * 0.3), (27, 17, 27), hue)
        w.plate(b + up * 65 + f * 7, f, up, (15, 15, 15), W.BLUE)
        w.plate(b + up * 75 + f * 7, up, f, (19, 6, 19), trim)
        for m in (-1, 1):
            stick(w, b + up * 50 + s * m * 15, b + up * 44 + s * m * 8 + f * 38, 7, 7, hue)
        w.part = "dust"
        for j in range(5):
            p = W.unit(c - f * (62 + 24 * j) + s * (26 * (-1) ** j))
            hoop(w, p * (R + 14 + 3 * j), p, turned(p, f), 7 + 2 * j, 4, 9 + 3 * j, 6, (W.BLUE,), 0.5)


def middle(w):
    # it came from another country. They did ask, sort of
    w.part = "spine"
    for i in range(13):
        x = (i - 6) * 36
        d = G(x, 0)
        for m in (-1, 1):
            w.plate(G(x, m * 24) * (R + 18), turned(d, S * m), turned(d, F), (34, 9, 34), B if i % 2 else W.BLUE)
        w.plate(d * (R + 38), d, turned(d, F), (46, 7, 34), W.BLUE)
    w.part = "needle"
    for h in range(7):
        k = 15 - 1.4 * h
        for o in (F, -F, S, -S):
            w.plate(UP * (R + 64 + 42 * h) + o * k, o, UP, (2 * k - 6, 6, 40), C if h % 2 else W.BLUE)
    w.plate(UP * (R + 64 + 42 * 6 + 30), UP, F, (11, 22, 11), A)
    for q in (-1, 1):                                             # seven dolphins. Three have been tipped over
        for i in range(7):
            x = q * 112 + (i - 3) * 20
            d = G(x, 0)
            w.part = "dolphin"
            tip = 1.25 if i < 3 else 0.0
            v = W.unit(d * math.cos(tip) + turned(d, S * q) * math.sin(tip))
            b = d * (R + 78)
            for j in range(3):
                g = 0.9 - 0.9 * j
                y = W.unit(v * math.sin(g) + turned(d, S * q) * math.cos(g)) if tip == 0 else v
                w.plate(b + turned(d, S * q) * (j - 1) * 15 + v * (10 - 9 * abs(j - 1)), W.unit(np.cross(y, turned(d, F))), y, (9, 11 - 2 * abs(j - 1), 17), A)
        for x in (-62, 62):
            p = G(q * 112 + x, 0)
            w.plate(p * (R + 57), p, turned(p, F), (9, 32, 9), B)
        p = G(q * 112, 0)
        w.plate(p * (R + 70), p, turned(p, F), (12, 6, 142), B)
        for j in range(3):                                        # and round you go
            for m in (-1, 0, 1):
                p = G(q * (252 + 9 * abs(m - 0) * -1), m * 17)
                w.part = "post"
                w.plate(p * (R + 20 + 30 * j), turned(p, F * q), p, (15 - 3 * j, 13 - 3 * j, 28), C)


def crowd(w):
    # a quarter of a million, if you count the ones on the roof
    for row in range(5):
        q = 210 + 40 * row
        long = 2 * (2 * LONG + math.pi * q)
        n = round(long / 50)
        for i in range(n):
            u = (i + 0.5 * (row % 2)) / n
            x, z = track(u, q)
            if x < -LONG - q * 0.80:                              # that end is the gates
                continue
            d = G(x, z)
            f = turned(d, G(max(-LONG, min(LONG, x)), 0) - d)
            c = d * (R + 34 + 30 * row)
            w.part = "bench"
            w.plate(c, d, np.cross(d, f), (42, 10, long / n * 0.97), W.BLUE)
            if (i * 7 + row * 3) % 5 == 0:
                continue
            w.part = "crowd"
            hue = (A, C, A, B, C, B)[int(u * 6) % 6]        # they all sit with their own colour
            w.plate(c + d * 21, f, d, (25, 15, 32), hue)
            w.plate(c + d * 46, f, d, (15, 15, 15), W.BLUE)
            if (i + row) % 3 == 0:
                s = np.cross(d, f)
                for m in (-1, 1):
                    stick(w, c + d * 32 + s * m * 12, c + d * 70 + s * m * 21, 7, 7, hue)
    q = 408                                                       # arches, all the way round the back
    long = 2 * (2 * LONG + math.pi * q)
    n = 46
    for i in range(n):
        x, z = track(i / n, q)
        d = G(x, z)
        f = turned(d, d - UP)
        s = np.cross(d, f)
        if x < -LONG - q * 0.80:
            continue
        w.part = "arch"
        for h in range(2):
            w.plate(d * (R + 32 + 92 * h), f, d, (17, 17, 72), B if h else C)
            w.plate(d * (R + 77 + 92 * h), d, s, (20, 13, long / n * 0.96), W.BLUE)
        w.plate(d * (R + 196), f, d, (9, 9, 34), W.BLUE)
        w.plate(d * (R + 206) + s * 15, f, s, (17, 6, 27), (A, C, B)[i % 3])


def gates(w):
    for i in range(9):
        z = (i - 4) * 50
        d = G(-LONG - 178 + 0.0012 * z * z, z)
        f = turned(d, F)
        s = np.cross(d, f)
        w.part = "gate"
        w.plate(d * (R + 40), f, d, (15, 19, 80), B)
        w.plate(d * (R + 92), f, s, (24, 17, 47), C if i % 2 else W.BLUE)
        w.plate(d * (R + 112), d, s, (30, 8, 49), B)
        if i in (3, 4, 5):
            w.part = "man"
            e = d * (R + 118)
            person(w, e, d, f, (A, C, A)[i - 3], B, (2.7, 0.4) if i == 4 else (0.4, 0.4), 0.95 if i == 4 else 0.75)


def city(w):
    n = 0
    for i in range(66):
        z = 0.12 - 1.10 * (i + 0.5) / 66
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if lap(d) < 480:
            continue
        n += 1
        f = turned(d, F + S * math.sin(3 * i))
        s = np.cross(d, f)
        c = d * (rise(d) - 3)
        if i % 9 == 4:                                            # a temple
            w.part = "house"
            for h in range(2):
                w.plate(c + d * (12 + 11 * h), d, f, (118 - 18 * h, 10, 142 - 18 * h), W.BLUE)
            for x in range(4):
                for m in (-1, 1):
                    w.plate(c + f * (x - 1.5) * 34 + s * m * 36 + d * 66, s, d, (14, 14, 78), C)
            for m in (-1, 1):
                w.part = "roof"
                w.plate(c + s * m * 24 + d * 119, W.unit(d + s * m * 0.45), f, (54, 9, 132), B)
            continue
        many, hue = 1 + (i * 5) % 3, (C, W.BLUE, B, W.BLUE)[i % 4]
        w.part = "house"
        for h in range(many):
            for m in (-1, 1):
                w.plate(c + f * m * 30 + d * (26 + 46 * h), f, s, (44, 8, 74), hue)
                w.plate(c + s * m * 33 + d * (26 + 46 * h), s, f, (44, 8, 50), hue)
        w.part = "roof"
        for m in (-1, 1):
            w.plate(c + f * m * 19 + d * (46 * many + 13), W.unit(d + f * m * 0.4), s, (44, 8, 82), B if hue != B else C)

    def paint(d, i, h):
        q = lap(d)
        if q < 188:
            return ("sand", W.BLUE, False, 0)
        return ("street", (W.BLUE, B, W.BLUE, C)[(i // 2 + h) % 4], q > 480 and (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    chariots(w)
    middle(w)
    crowd(w)
    gates(w)
    city(w)
    core(w)
    air.fill(w, "wheel", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="crown")
    land.first(w, "man", "wheel", "cart", "dolphin", "mane", "horse", "dust", "post", "needle", "spine", "gate", "crowd", "bench", "arch", "house", "roof", "sand", "street", "core")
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
    "whole": look(F * 640 + S * 460 + UP * 860, UP * 500, 104, UP),
    "track": look(G(-300, -180) * (R + 135), G(60, -100) * (R + 30), 104, UP),
    "corner": look(G(395, 120) * (R + 190), G(160, -20) * (R + 40), 104, UP),
    "above": look(UP * 1040 + S * 60, UP * 480, 104, F),
    "arches": look(-UP * 60 + S * 780 + F * 260, UP * 330 + S * 380, 104, UP),
    "far": look(-F * 900 - S * 420 + UP * 420, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Horses", "membrane": "Walkingthedog", "cytoplasm": ("Farriery", "clumps"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CombJelly", "Charge", 4), ("Enhydra", "Time", 4), ("SpinyLobster", "Space", 4), ("Tridacna", "Mass", 4), ("Eunice", "Mass", 4))]
HIVES = []
