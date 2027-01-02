"""A round room with a whole battle painted on the wall, and real grass and a real cannon in front of it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "wherethepaintstarts"
SEED = 4287
NAME = "Nobody Can Find Where the Paint Starts"
DESCRIPTION = "You come up a dark stair in the middle and there you are, on top of a hill, with an army all the way round you. The picture is as long as a street and as high as a house and it has got no ends. In front of it there is real mud, a real cart with a wheel off and a real fence, and halfway along the fence turns into paint, and nobody has ever put their finger on the place. A child is trying. Come up the stair, go round over the real grass, and then get right up close to the wall and look along it"
ORIGIN = {
    "maker": "a painter with a very long ladder",
    "today": "canvas, paint, mud, and one real cannon",
    "needs": "somebody to stand in the middle",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.30], [0.92, 0.18, 0.38])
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


WALL = 872.0
COLS = 90
ROWS = 13
BASE = -190.0
HIGH = 60.0


def rise(d):
    return R + 3 + 10 * math.sin(4 * d @ F + 2) * math.sin(5 * d @ S)


def hills(a, k):
    return (4.6 + 0.9 * math.sin(3 * a + 1) + 0.6 * math.sin(7 * a), 6.6 + 1.1 * math.sin(2 * a + 2) + 0.5 * math.sin(9 * a))[k]


def colour(i, r):
    # forty paces long, and it has got no ends
    a = math.tau * i / COLS
    near, far = hills(a, 0), hills(a, 1)
    k = i % 30
    if k in (3, 4, 5, 6, 7) and near <= r < near + 5.2:           # a castle, and it is on fire
        q = r - near
        if k in (3, 7) or q < 2.6:
            return W.BLUE if q > 1 and k == 5 else B
        return C
    if r >= near and r < near + 1.0 and i % 2:
        return C                              # soldiers, and more soldiers
    if r < near:
        if r > 0 and (i + 2 * r) % 5 == 0 and 9 < k < 28:
            return (B, C)[(i // 15) % 2]
        return A
    if r < far:
        return B
    if 14 < k < 21 and far + 1 < r < far + 4 and (k + int(r)) % 2:
        return C                                                  # that is a shell going off
    return W.BLUE


def paint_(w):
    for r in range(ROWS):
        for i in range(COLS):
            a = math.tau * i / COLS
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "painting"
            w.plate(o * WALL + UP * (BASE + HIGH * (r + 0.5)), o, np.cross(UP, o), (HIGH * 0.965, 6, math.tau * WALL / COLS * 0.965), colour(i, r))
    w.part = "frame"
    for i in range(COLS // 2):
        a = math.tau * (i + 0.25) / COLS * 2
        o = F * math.cos(a) + S * math.sin(a)
        w.plate(o * WALL + UP * (BASE + HIGH * ROWS + 14), UP, np.cross(UP, o), (30, 20, math.tau * WALL / COLS * 1.93), C)
        if i % 3 == 0:                                            # nobody is meant to see this bit
            w.plate(o * (WALL - 30) + UP * (BASE - 74), np.cross(UP, o), UP, (14, 14, 118), W.BLUE)


def apron(w):
    rows = 7
    for r in range(rows):
        x = 492 + 55 * r
        n = round(math.tau * x / 66)
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            y = height(x)
            w.part = "field"
            w.plate(o * x + UP * y, W.unit(UP - o * 0.12), np.cross(UP, o), (52, 11, math.tau * x / n * 0.95), C if (i * 7 + 3 * r) % 11 else W.BLUE)


def height(x):
    return -212 + 0.075 * (x - 492)


def stand(a, x):
    o = F * math.cos(a) + S * math.sin(a)
    return o * x + UP * (height(x) + 8), o, np.cross(UP, o)


def cannon(w, a, x, k):
    p, o, t = stand(a, x)
    f = o
    w.part = "gun"
    v = W.unit(f + UP * 0.22)
    for j in range(4):
        hoop(w, p + (UP * 52 + v * (32 * j - 30)) * k, v, UP, (17 - 1.6 * j) * k, 8, 31 * k, 8 * k, (B,) if j != 3 else (C,))
    for m in (-1, 1):
        hoop(w, p + (UP * 38 + t * m * 31) * k, t, UP, 34 * k, 11, 10 * k, 9 * k, (C, C, W.BLUE))
        for j in range(3):
            g = math.pi * j / 3
            w.plate(p + (UP * 38 + t * m * 31) * k, t, f * math.cos(g) + UP * math.sin(g), (6 * k, 5 * k - j, 56 * k), C)
    stick(w, p + (UP * 36 - f * 12) * k, p + (UP * 8 - f * 104) * k, 13 * k, 13 * k, W.BLUE)
    for j in range(6):
        w.plate(p + (t * (74 + 15 * (j % 3)) + UP * (9 + 13 * (j // 3))) * k, UP, t, (13 * k, 13 * k, 13 * k), B)


def real(w):
    # real mud, a real cart, and a fence that turns into paint
    cannon(w, 0.0, 640, 1.7)
    cannon(w, 2.5, 700, 1.2)
    cannon(w, 4.4, 690, 1.2)
    n = 26
    for j in range(n):
        a = 0.45 + 0.030 * j
        x = min(500 + 22 * j, WALL - 14)
        p, o, t = stand(a, x)
        e, _, _ = stand(a + 0.030, min(500 + 22 * (j + 1), WALL - 14))
        w.part = "fence"
        w.plate(p + UP * 36, o, UP, (13, 13 if x < WALL - 20 else 6, 78), C)
        for h in (26, 54):
            v = e - p
            w.plate((p + e) / 2 + UP * h, W.unit(np.cross(v, UP)), W.unit(v), (11, 7, float(np.linalg.norm(v)) * 0.74), C if j % 2 else W.BLUE)
    p, o, t = stand(1.75, 640)                                    # with a wheel off
    u = W.unit(UP + t * 0.32)
    s = np.cross(u, o)
    w.part = "cart"
    for j in range(3):
        w.plate(p + u * 46 + o * (50 * j - 50), u, o, (76, 8, 47), W.BLUE)
        for m in (-1, 1):
            w.plate(p + u * 66 + o * (50 * j - 50) + s * m * 40, W.unit(s * m + u * 0.3), o, (32, 7, 47), C)
    hoop(w, p + s * 50 + u * 34, s, u, 34, 11, 10, 9, (B, B, W.BLUE))
    hoop(w, p - s * 120 + UP * 7, UP, o, 34, 11, 10, 9, (B, B, W.BLUE))
    for j in range(7):
        w.plate(p + u * (60 + 13 * (j % 2)) + o * (17 * j - 52) + s * 16 * math.sin(3 * j), W.unit(u + o * 0.4 * math.sin(j)), s, (20, 18, 30), C if j % 2 else B)
    for i, (a, x) in enumerate(((3.05, 600), (3.3, 700), (3.62, 610), (5.0, 610), (5.3, 720), (5.62, 620))):
        p, o, t = stand(a, x)
        w.part = "tent"
        for m in (-1, 1):
            for j in range(2):
                w.plate(p + t * m * 27 + UP * 40 + o * (50 * j - 25), W.unit(t * m + UP * 0.66), o, (94, 7, 48), W.BLUE if (i + j) % 2 else (C, B)[i // 3])
        stick(w, p - o * 54, p - o * 54 + UP * 108, 7, 7, C)
    for i in range(24):                                           # these are only straw
        a = math.tau * (i + 0.3) / 24
        x = 770 if i % 2 else 560
        if min(abs(math.atan2(math.sin(a - g), math.cos(a - g))) for g in (0.0, 1.75, 2.5, 4.4)) < 0.17 or 0.4 < a < 1.3:
            continue
        p, o, t = stand(a, x)
        person(w, p, UP, W.unit(t + o * 0.4), (C, B)[int(a / math.pi)], (B, C)[int(a / math.pi)], (1.5, 1.2), 0.95)
        w.part = "gun"
        stick(w, p + UP * 40 + t * 8, p + UP * 122 + t * 46, 6, 6, W.BLUE)
    p, o, t = stand(3.9, 640)
    horse(w, p, UP, t, 1.25, W.BLUE, B, 1)


def looking(w):
    c = UP * (R + 70)
    w.part = "deck"
    for r in range(4):
        x = 24 + 44 * r
        n = max(5, round(math.tau * x / 44))
        for i in range(n):
            a = math.tau * (i + 0.5 * (r % 2)) / n
            o = F * math.cos(a) + S * math.sin(a)
            if r < 2 and abs(math.atan2(math.sin(a - 3.6), math.cos(a - 3.6))) < 0.75:
                continue                                          # this is where you come up
            w.plate(c + o * x, UP, np.cross(UP, o), (41, 10, math.tau * x / n * 0.92), W.BLUE if (i + r) % 3 else C)
    for i in range(12):
        a = math.tau * i / 12
        o = F * math.cos(a) + S * math.sin(a)
        t = np.cross(UP, o)
        w.part = "deck"
        w.plate(UP * (R + 24) + o * 158, o, UP, (14, 14, 80), C)
        w.part = "rail"
        w.plate(c + o * 180 + UP * 26, t, UP, (8, 8, 46), C)
        w.plate(W.unit(c + UP * 52 + F * 0) * (R + 122) + F * 0 + (F * math.cos(a + math.pi / 12) + S * math.sin(a + math.pi / 12)) * 175, UP, np.cross(UP, F * math.cos(a + math.pi / 12) + S * math.sin(a + math.pi / 12)), (9, 9, 84), C)
        w.part = "shade"                                          # so that you can't see where it stops
        w.plate(UP * (R + 336) + (F * math.cos(a + math.pi / 12) + S * math.sin(a + math.pi / 12)) * 150, W.unit(UP + o * 0.35), np.cross(UP, F * math.cos(a + math.pi / 12) + S * math.sin(a + math.pi / 12)), (110, 7, 72), B if i % 2 else W.BLUE)
        if i % 3 == 0:
            stick(w, c + o * 150 + UP * 6, UP * (R + 316) + o * 150, 8, 8, W.BLUE)
    for i in range(11):
        a = math.tau * i / 11 + 0.1
        o = F * math.cos(a) + S * math.sin(a)
        person(w, c + o * 146 + UP * 6, UP, o, (B, A, C, W.BLUE)[i % 4], (C, W.BLUE, B)[i % 3], ((0.4, 0.4), (1.6, 0.4), (1.9, 1.9))[i % 3], 0.92 if i % 4 else 0.62)
    p, o, t = stand(1.22, WALL - 58)                              # she is going to find it if it takes all day
    person(w, p, UP, o, C, B, (1.6, 1.8), 1.0)


def hill(w):
    def paint(d, i, h):
        if d @ UP < -0.40:
            return ("under", W.BLUE if (i + h) % 3 else B, False, 0)
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        return ("grass", B if (i + 2 * h) % 4 == 0 else W.BLUE, (i + h) % 2 == 0 and q > 0.45, 0)
    ground(w, rise, 48, paint)
    n = 0
    for i in range(150):
        z = 0.84 - 1.05 * (i + 0.5) / 150
        d = spot(2.399963 * i, math.acos(z))
        if i % 4:
            continue
        n += 1
        f = turned(d, UP)
        s = np.cross(d, f)
        w.part = "bush"
        if n % 3 == 0:
            hoop(w, d * (rise(d) + 20), d, f, 26, 7, 30, 8, (B,), 0.5)
            w.plate(d * (rise(d) + 38), d, f, (30, 10, 30), B)
        elif n % 3 == 1:                                          # where one landed
            hoop(w, d * (rise(d) + 11), d, f, 36, 9, 25, 9, (C,), 1.0)
        else:
            person(w, d * (rise(d) + 5), d, f, (C, B)[n % 2], (B, C)[n % 2], (1.4, 1.4), 0.9)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    looking(w)
    real(w)
    apron(w)
    paint_(w)
    hill(w)
    core(w)
    land.first(w, "hat", "man", "horse", "mane", "gun", "fence", "cart", "rail", "deck", "shade", "tent", "painting", "frame", "field", "bush", "grass", "under", "core")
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
    "whole": look(F * 560 - S * 260 + UP * 930, UP * 180 - F * 120, 104, UP),
    "deck": look(UP * (R + 200) - F * 230 + S * 40, F * 800 + UP * 150, 104, UP),
    "cannon": look(F * 470 + S * 90 + UP * 20, F * 860 - S * 60 + UP * 190, 104, UP),
    "fence": look(stand(0.95, 610)[0] + UP * 150, stand(1.15, WALL)[0] + UP * 110, 104, UP),
    "along": look(stand(4.0, 780)[0] + UP * 300, stand(4.9, WALL - 20)[0] + UP * 250, 104, UP),
    "far": look(-F * 640 + S * 470 + UP * 760, UP * 90 + F * 200, 104, UP),
}
PARTS = {"nucleus": "Vault", "membrane": "Swords", "cytoplasm": ("Cinders", "layers"), "sky": "Scenery"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Mass", 2), ("Badger", "Time", 4), ("Rootvole", "Time", 3), ("Wisp", "Charge", 4), ("MoonMoth", "Space", 4))]
HIVES = []
