"""An aeroplane made of straw, on a runway in the jungle, with a tower made of sticks.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sothatitwouldcomeback"
SEED = 4206
NAME = "They Built It So That the Others Would Come"
DESCRIPTION = "An aeroplane made of straw, on a runway in the jungle, with a tower made of sticks. Real ones used to come, with tins of peaches, and boots, and once a refrigerator. Then they stopped. So everybody has made it all again, exactly as it was, as well as they can remember. There is a man in the tower with half a coconut on each ear. They light the fires every evening and look up."
ORIGIN = {
    "maker": "a real one, that stopped coming",
    "today": "everybody, with some straw",
    "needs": "somebody to look down",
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


def strip(d):
    # how far from the middle of the runway
    t = math.atan2(d @ F, d @ UP)
    return abs(math.asin(max(-1.0, min(1.0, d @ S)))) if -0.95 < t < 1.25 else 9.0


def rise(d):
    q = min(1.0, max(0.0, (strip(d) - 0.24) / 0.3)) if d @ UP > -0.5 else 1.0
    return R - 6 + q * (26 + 30 * math.sin(4.4 * d @ F + 1) * math.cos(3.6 * d @ S))


def aeroplane(w):
    # they remembered nearly all of it
    d = UP
    f = W.unit(F + UP * 0.05)
    u = W.unit(UP - F * 0.05)
    c = UP * (R + 118)

    def at(x, z, y):
        return c + f * x + S * z + u * y
    w.part = "straw"
    for i, (x, r, y) in enumerate(((192, 34, -6), (158, 47, -2), (120, 54, 0), (82, 56, 0), (44, 56, 1), (6, 54, 3), (-32, 49, 7), (-70, 42, 12), (-108, 35, 18), (-146, 27, 25), (-184, 20, 32))):
        hoop(w, at(x, 0, y), f, u, r, 11, 35, 11, (C, C, W.BLUE) if i % 2 else (C,), 0.1 if x > 100 else -0.12, 0.5 * (i % 2))
    w.part = "binding"
    for x, r in ((139, 57), (63, 63), (-13, 60), (-89, 46)):      # and it is all tied with vine
        hoop(w, at(x, 0, 2 if x > -50 else 15), f, u, r, 12, 9, 9, (A,))
    w.plate(at(214, 0, -8), f, u, (42, 16, 42), B)
    w.part = "pane"
    for z in (-1, 1):                                             # you can see out, there is no glass
        w.plate(at(168, z * 22, 47), W.unit(u + f * 0.7 + S * z * 0.4), S, (26, 8, 31), A)
    w.part = "wing"
    for z in (-1, 1):
        for j in range(12):
            q = 72 + 24.5 * j
            k = 1 - 0.034 * j
            for i in range(3):
                if (i + j) % 7 == 5:
                    continue                                      # that bit fell off
                w.plate(at(62 - 34 * k * i * 1.1 - 1.4 * j, z * q, 16 + 1.1 * j + 5 * (i == 1)), u, f, (22, 8, 35 * k), C if (i + j) % 3 else W.BLUE)
        w.part = "pole"
        stick(w, at(80, z * 58, 8), at(62, z * 368, 24), 11, 11, A)
        stick(w, at(-22, z * 58, 8), at(-12, z * 368, 22), 11, 11, A)
        for j in range(3):
            stick(w, at(66, z * (90 + 88 * j), -6), at(-14, z * (150 + 88 * j), -4), 8, 8, A)
        w.part = "engine"
        for i in range(3):                                        # two baskets
            hoop(w, at(112 - 30 * i, z * 172, 10), f, u, (25, 30, 23)[i], 8, 28, 9, (B, W.BLUE), 0.0, 0.5 * (i % 2))
        w.plate(at(132, z * 172, 10), f, u, (24, 14, 24), A)
        for i in range(3):
            o = u * math.cos(0.5 + i * math.tau / 3) + S * math.sin(0.5 + i * math.tau / 3)
            for q in (30, 62):
                w.plate(at(140, z * 172, 10) + o * q, W.unit(f + np.cross(f, o) * 0.4), o, (17, 7, 30), C)
        w.part = "wheel"
        hoop(w, at(70, z * 88, -84), S, u, 23, 8, 18, 12, (B,))
        w.plate(at(70, z * 88, -84), S, u, (22, 22, 22), W.BLUE)
        stick(w, at(72, z * 74, -60), at(74, z * 62, -8), 10, 10, A)
        w.part = "tail"
        for j in range(4):
            for i in range(2):
                w.plate(at(-172 - 27 * i, z * (34 + 24 * j), 38), u, f, (22, 8, 25), C if i + j & 1 else W.BLUE)
    for j in range(4):
        for i in range(3 - j // 2):
            w.plate(at(-160 - 24 * i - 6 * j, 0, 66 + 25 * j), S, f, (23, 9, 23), (B, A, C)[(i + j) % 3])
    hoop(w, at(-190, 0, 0), S, u, 10, 6, 12, 9, (B,))


def tower(w):
    # nobody has told it to land yet
    d = spot(1.43, 0.63)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (rise(d) - 5)
    w.part = "stick"
    for h in range(4):
        q, z = 62 - 8 * h, 54 - 8 * h
        for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
            stick(w, c + f * a * q + s * b * q + d * 62 * h, c + f * a * z + s * b * z + d * 62 * (h + 1), 12, 12, C)
            n = (a if a == b else -a, b if a != b else -b)
            stick(w, c + f * a * q + s * b * q + d * (62 * h + 8), c + f * n[0] * z + s * n[1] * z + d * (62 * h + 54), 7, 7, B)
            stick(w, c + f * a * z + s * b * z + d * (62 * h + 60), c + f * n[0] * z + s * n[1] * z + d * (62 * h + 60), 8, 8, C)
    top = c + d * 254
    w.part = "tower"
    for i in range(5):
        w.plate(top + s * (i - 2) * 23, d, f, (21, 9, 112), W.BLUE if i % 2 else C)
    for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        stick(w, top + f * a * 48 + s * b * 48 + d * 4, top + f * a * 48 + s * b * 48 + d * 112, 9, 9, C)
        stick(w, top + f * a * 50 + s * b * 50 + d * 34, top + f * (a if a == b else -a) * 50 + s * (b if a != b else -b) * 50 + d * 34, 9, 7, B)
    for h in range(3):
        hoop(w, top + d * (122 + 24 * h), d, f, 74 - 25 * h, 10 - 2 * h, 38, 8, (A, A, W.BLUE), 1.4, 0.5 * (h % 2))
    q = top + d * 5 - f * 6
    person(w, q, d, W.unit(f), B, W.BLUE, (2.2, 1.0), 0.86)
    w.part = "coconut"
    for m in (-1, 1):                                             # half a coconut on each ear
        w.plate(q + d * 71 + s * m * 13, s, d, (18, 11, 18), C)
    w.plate(q + d * 88, d, s, (7, 7, 26), C)
    w.part = "tower"
    w.plate(top + f * 28 + d * 24, d, s, (24, 28, 42), B)         # a wireless, with nothing in it
    stick(w, top + d * 186, top + d * 262, 7, 7, C)
    for i in range(3):
        w.plate(top + d * (206 + 20 * i), d, s, (6, 6, 66 - 16 * i), C)


def fires(w):
    for i in range(9):
        t = -0.80 + 0.235 * i
        for m in (-1, 1):
            z = math.sin(0.285) * m
            d = W.unit(S * z + math.sqrt(1 - z * z) * (UP * math.cos(t) + F * math.sin(t)))
            if abs(t) < 0.16:
                continue
            c = d * (rise(d) + 2)
            f = turned(d, F)
            s = np.cross(d, f)
            w.part = "fire"
            for j in range(4):
                a = math.tau * j / 4 + i
                w.plate(c + (f * math.cos(a) + s * math.sin(a)) * 12 + d * 9, W.unit(d + f * math.cos(a) + s * math.sin(a)), W.unit(s * math.cos(a) - f * math.sin(a)), (9, 9, 31), B)
            for j in range(4):
                a = 2.4 * j + i
                w.plate(c + (f * math.cos(a) + s * math.sin(a)) * (12 - 3 * j) + d * (25 + 16 * j), W.unit(f * math.cos(a) + s * math.sin(a) + d * 0.3), d, (20 - 4 * j, 8, 28), C if j % 2 == 0 else A)


def everybody(w):
    # present arms. Those are bamboos
    for i in range(12):
        t = 0.50 + 0.085 * (i // 2)
        z = math.sin(0.075) * (1 if i % 2 else -1)
        d = W.unit(S * z + math.sqrt(1 - z * z) * (UP * math.cos(t) + F * math.sin(t)))
        c, f = d * (R - 3), turned(d, -F)
        person(w, c, d, f, (C, W.BLUE)[i % 2], (B, B)[i % 2], (0.5, 1.4), 0.62)
        w.part = "man"
        stick(w, c + f * 14 + np.cross(d, f) * 12 + d * 26, c + f * 12 + np.cross(d, f) * 12 + d * 94, 6, 6, A)
    for i in range(14):                                           # and everybody else looks up
        a = 3.9 + 0.17 * i
        d = spot(a, 0.52 + 0.06 * math.sin(3 * i))
        if strip(d) < 0.3:
            continue
        person(w, d * (rise(d) + 2), d, turned(d, UP), (A, C, B)[i % 3], (W.BLUE, B, C)[i % 3], ((2.5, 0.3), (0.3, 0.3), (2.6, 2.6))[i % 3], 0.6 if i % 4 else 0.42)


PUT = []


def palms(w):
    PUT.clear()
    for n in range(900):
        z = 1 - 2 * ((n * 0.7549) % 1.0)
        a = math.tau * ((n * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if strip(d) < 0.37 or d @ spot(1.43, 0.63) > 0.955 or d @ UP > 0.6 and 3.7 < math.atan2(d @ S, d @ F) % math.tau < 6.3 and d @ UP > 0.82 or any(d @ q > math.cos(0.215) for q in PUT):
            continue
        PUT.append(d)
        m = len(PUT)
        f = turned(d, F * math.cos(m) + S * math.sin(m) + UP * 0.1)
        s = np.cross(d, f)
        c = d * (rise(d) - 3)
        k = 0.85 + 0.5 * ((m * 0.618) % 1.0)
        if m % 9 == 4:                                            # a house
            w.part = "hut"
            for i in range(4):
                o = (f, s, -f, -s)[i]
                w.plate(c + o * 33 + d * 36, o, np.cross(d, o), (44, 8, 60), C if i else B)
            for h in range(2):
                hoop(w, c + d * (68 + 26 * h), d, W.unit(f + s), 45 - 26 * h, 8 - 2 * h, 38, 8, (W.BLUE, C), 0.9, 0.5 * (h % 2))
            continue
        p = [c + d * 34 * i * k + f * (2.6 * i * i) * k for i in range(5)]
        w.part = "trunk"
        for a0, b0 in zip(p, p[1:]):
            stick(w, a0, b0, 13 * k, 13 * k, B)
        w.part = "frond"
        for i in range(7):
            a = math.tau * i / 7
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(p[4] + (o * 27 + d * 9) * k, W.unit(d - o * 0.05), o, (17 * k, 6, 38 * k), A)
            w.plate(p[4] + (o * 58 - d * 4) * k, W.unit(d + o * 0.8), W.unit(o - d * 0.8), (14 * k, 6, 34 * k), A if i % 2 else W.BLUE)


def real(w):
    # there it goes, straight over
    d = spot(4.25, 1.28)
    c = d * 905
    f = turned(d, F + UP * 0.2)
    s = np.cross(d, f)
    w.part = "real"
    for i in range(6):
        hoop(w, c + f * (75 - 30 * i), f, d, (12, 17, 18, 18, 15, 10)[i], 7, 28, 7, (W.BLUE,))
    for m in (-1, 1):
        for i in range(3):
            w.plate(c + s * m * (32 + 32 * i) - f * (4 + 9 * i), d, s, (34 - 6 * i, 7, 31), A)
        w.plate(c + s * m * 24 - f * 78, d, s, (19, 6, 34), B)
    w.plate(c - f * 78 + d * 26, s, d, (22, 6, 34), B)


def country(w):
    def paint(d, i, h):
        q = strip(d)
        if q < 0.225:
            return ("runway", B if 0.19 < q else (W.BLUE if (i // 2 + h) % 3 == 0 else C), False, 0)
        return ("grass", W.BLUE if (i // 2 + h) % 3 else C if math.sin(3 * d @ S + 4 * d @ F) > 0 else B, (i + 2 * h) % 4 == 0 and q > 0.35, 0)
    ground(w, rise, 45, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    aeroplane(w)
    tower(w)
    fires(w)
    everybody(w)
    real(w)
    palms(w)
    country(w)
    core(w)
    air.fill(w, "plane", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="palm")
    land.first(w, "man", "coconut", "pane", "binding", "wheel", "engine", "wing", "pole", "straw", "tail", "stick", "tower", "fire", "real", "hut", "frond", "trunk", "runway", "grass", "core")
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
    "whole": look(F * 820 + S * 470 + UP * 720, UP * 500, 104, UP),
    "nose": look(W.unit(UP * 0.86 + F * 0.62) * 800 - S * 100, UP * 590, 104, UP),
    "tower": look(UP * 700 - S * 60 - F * 60, spot(1.43, 0.55) * 660, 104, UP),
    "runway": look(W.unit(UP * 0.42 + F * 0.9) * 560, W.unit(UP + F * 0.25) * 590, 104, UP),
    "low": look(spot(4.6, 1.05) * 590, UP * 610, 104, UP),
    "far": look(-F * 820 - S * 640 + UP * 420, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Palms", "membrane": "Palmgrove", "cytoplasm": ("Castaway", "even"), "sky": "Overgrown"}
FLORA = [
    {"species": "Frogspawn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Liverwort", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jacana", "Time", 4), ("Dytiscus", "Charge", 4), ("Caddis", "Space", 4), ("Apalone", "Mass", 4), ("TreeFrog", "Mass", 4))]
HIVES = []
