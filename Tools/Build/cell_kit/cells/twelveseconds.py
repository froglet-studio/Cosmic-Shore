"""Two brothers who mend bicycles, on a cold beach, with a thing made of sticks and bed sheets that has just left the ground.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twelveseconds"
SEED = 4233
NAME = "It Was Only Twelve Seconds"
DESCRIPTION = "Two brothers who mend bicycles, on a cold beach, with a thing made of sticks and bed sheets that has just left the ground. One is lying on it and one is running along next to it. It has two propellers, and a bicycle chain for each. It is about as high as a kitchen table. They tossed a coin for it. Five people have come out to watch, and one of them has never used a camera before. The birds are being quite polite."
ORIGIN = {
    "maker": "a bicycle shop, and a great deal of looking at birds",
    "today": "sticks, and a bed sheet",
    "needs": "somebody to toss a coin",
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


def wet(d):
    return d @ S - 0.50 - 0.05 * math.sin(5 * math.atan2(d @ F, d @ UP))


def rise(d):
    q = wet(d)
    if q > 0:
        return R - 6 + 10 * math.sin(26 * d @ S + 2 * math.sin(4 * d @ F))
    flat = min(1.0, max(0.0, (math.acos(max(-1.0, min(1.0, d @ UP))) - 0.62) / 0.35))
    x = 6 * d @ F + 5 * d @ S + 1.4 * math.sin(3 * d @ UP + 2 * d @ F)
    ridge = 1 - abs(((x / math.pi) % 1.0) - 0.62) / (0.62 if (x / math.pi) % 1.0 < 0.62 else 0.38)
    return R + 78 * ridge * flat * min(1.0, -q / 0.25)


def machine(w):
    # sticks and bed sheets
    c = UP * (LEV + 148) + F * 40
    f = W.unit(F + UP * 0.07 - S * 0.0)
    s = W.unit(S + UP * 0.05)
    u = np.cross(s, f)
    u = u if u @ UP > 0 else -u

    def at(x, z, y):
        droop = -0.00022 * z * z
        return c + f * x + s * z + u * (y + droop)
    for y in (0, 92):
        for i in range(17):
            z = (i - 8) * 40
            for x in (-22, 22):
                w.part = "sheet"
                w.plate(at(x, z, y + (4 if x < 0 else 0)), W.unit(u + f * (-0.10 if x > 0 else 0.13)), s, (41, 6, 38.5), C if i % 4 else W.BLUE)
    for i in range(9):
        z = (i - 4) * 78
        for x in (-34, 36):
            w.part = "strut"
            w.plate(at(x, z, 46), s, u, (7, 7, 82), W.BLUE)
        if i < 8:
            w.part = "wire"
            stick(w, at(37, z + 5, 6), at(37, z + 73, 86), 5, 5, A if i % 2 else B)
            stick(w, at(-35, z + 73, 6), at(-35, z + 5, 86), 5, 5, B if i % 2 else A)
    for y in (4, 46):                                             # this end goes first
        for i in range(4):
            w.part = "nose"
            w.plate(at(172, (i - 1.5) * 44, y + 10), u, s, (44, 6, 42), A)
    for m in (-1, 1):
        for y in (2, 60):
            w.part = "strut"
            stick(w, at(40, m * 62, y + (0 if y < 30 else 24)), at(156, m * 46, 18 + y * 0.5), 7, 7, W.BLUE)
            stick(w, at(-40, m * 32, y + (0 if y < 30 else 24)), at(-168, m * 20, 28 + y * 0.6), 7, 7, W.BLUE)
        w.part = "tail"
        for h in range(3):
            w.plate(at(-188, m * 20, 8 + 33 * h), s, u, (44, 6, 31), A if h != 1 else W.BLUE)
        w.part = "propeller"                                      # and a bicycle chain for each
        p = at(-72, m * 112, 48)
        a = 0.6 * m
        for g in (-1, 1):
            v = u * math.cos(a) + s * math.sin(a)
            for j in range(3):
                w.plate(p + v * g * (19 + 25 * j), W.unit(f + np.cross(v, f) * 0.5 * g), v, ((10, 17, 14)[j], 6, 24), B)
        hoop(w, p + f * 9, f, u, 10, 6, 8, 6, (C,))
        w.part = "chain"
        for q in (-1, 1):
            stick(w, p + f * 12 + u * 9 * q, at(-2, m * 30, 14 + 9 * q), 6, 5, B)
    w.part = "engine"
    w.plate(at(4, 40, 18), u, f, (32, 26, 44), B)
    w.plate(at(4, 40, 38), u, f, (22, 9, 34), W.BLUE)
    # lying down, in a good suit
    w.part = "man"
    for i, (x, wide, hue) in enumerate(((-52, 15, B), (-26, 18, B), (2, 27, B), (22, 30, B))):
        w.plate(at(x, -22, 15), u, f, (wide, 15, 26), hue)
    w.plate(at(46, -22, 23), f, u, (17, 17, 17), W.BLUE)
    w.plate(at(47, -22, 34), u, f, (20, 6, 25), A)
    for m in (-1, 1):
        stick(w, at(26, -22 + m * 16, 14), at(52, -22 + m * 20, 8), 8, 8, B)


def beach(w):
    for i in range(9):                                            # sixty feet of rail
        w.part = "rail"
        w.plate(P(-330 + 40 * i, 0, 0) if False else W.unit(P(-420 + 40 * i, 0, 0)) * (R + 16), W.unit(P(-420 + 40 * i, 0, 0)), F, (12, 12, 38), B if i % 2 else W.BLUE)
    d = W.unit(P(20, -372, 0))
    f = turned(d, F)
    s = np.cross(d, f)
    c = d * (R + 8)
    k = 1.15
    w.part = "man"                                                # run, run, run
    stick(w, c + d * 44 * k, c + (f * 32 + d * 30) * k, 13, 13, W.BLUE)
    stick(w, c + (f * 32 + d * 30) * k, c + (f * 24 + d * 2) * k, 11, 11, W.BLUE)
    stick(w, c + d * 44 * k, c + (-f * 28 + d * 22) * k, 13, 13, W.BLUE)
    stick(w, c + (-f * 28 + d * 22) * k, c + (-f * 56 + d * 30) * k, 11, 11, W.BLUE)
    w.plate(c + (f * 7 + d * 62) * k, W.unit(f - d * 0.25), W.unit(d + f * 0.25), (32 * k, 18 * k, 36 * k), B)
    w.plate(c + (f * 17 + d * 91) * k, f, d, (17 * k, 17 * k, 17 * k), W.BLUE)
    w.plate(c + (f * 18 + d * 102) * k, d, f, (20 * k, 6 * k, 25 * k), A)
    for m in (-1, 1):
        stick(w, c + (f * 10 + s * m * 19 + d * 74) * k, c + (f * (10 + 36 * m) + s * m * 24 + d * (62 + 12 * m)) * k, 9, 9, B)
    for i, (x, z, arms) in enumerate(((-250, 208, (1.2, 1.2)), (-300, 262, (0.4, 0.4)), (-215, 292, (2.6, 0.4)), (-330, -190, (0.4, 2.6)), (-370, 205, (0.4, 0.5)))):
        d = W.unit(P(x, z, 0))
        person(w, d * (R + 8), d, turned(d, P(0, 0, 140) - d * R), (A, C, B)[i % 3], (C, W.BLUE, A)[i % 3], arms, 1.0)
    d = W.unit(P(-205, 172, 0))                                   # squeeze the rubber thing
    f = turned(d, P(0, 0, 140) - d * R)
    s = np.cross(d, f)
    c = d * (R + 8)
    w.part = "camera"
    for i in range(3):
        a = math.tau * i / 3 + 0.5
        stick(w, c + (f * math.cos(a) + s * math.sin(a)) * 32, c + d * 84, 7, 7, C)
    w.plate(c + d * 102, f, d, (37, 30, 37), B)
    w.plate(c + d * 102 + f * 25, f, d, (20, 20, 20), A)
    w.plate(c + d * 106 - f * 30, W.unit(-f + d * 0.5), d, (44, 8, 40), W.BLUE)
    for q, (x, z) in enumerate(((-430, 330), (-470, 170))):       # where it lives
        d = W.unit(P(x, z, 0))
        f = turned(d, F)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        w.part = "shed"
        for i in range(4):
            for m in (-1, 1):
                w.plate(c + f * (i - 1.5) * 40 + s * m * 48 + d * 38, s, f, (72, 9, 38), W.BLUE if i % 2 else B)
                w.plate(c + f * (i - 1.5) * 40 + s * m * 26 + d * 92, W.unit(d + s * m * 0.6), f, (62, 8, 39), C if i % 2 else W.BLUE)
        w.plate(c - f * 82 + d * 40, f, s, (76, 9, 88), B)
    for i in range(16):                                           # quite polite
        a = 2.399963 * i
        d = spot(a, 0.5 + 0.9 * ((i * 0.618) % 1.0))
        c = d * (R + 250 + 170 * ((i * 0.377) % 1.0))
        f = turned(d, F * math.cos(i) + S * math.sin(i))
        s = np.cross(d, f)
        w.part = "gull"
        w.plate(c, d, f, (13, 10, 44), W.BLUE)
        w.plate(c + f * 28 + d * 2, d, f, (8, 8, 12), C)
        for m in (-1, 1):
            w.plate(c + s * m * 24 + d * 7, W.unit(d - s * m * 0.45), W.unit(s * m + d * 0.45 - f * 0.1), (19, 6, 38), W.BLUE)
            w.plate(c + s * m * 57 + d * 13 - f * 6, W.unit(d + s * m * 0.2), W.unit(s * m - d * 0.2 - f * 0.4), (13, 6, 32), A)


def others(w):
    # other people had other ideas
    for i in range(15):
        a = 2.399963 * i + 0.5
        z = -0.18 - 0.70 * (i + 0.5) / 15
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if wet(d) > -0.16:
            continue
        f = turned(d, F * math.cos(2 * i) + S * math.sin(2 * i) + UP * 0.1)
        s = np.cross(d, f)
        c = d * (rise(d) + 30)
        hue, trim = ((A, B), (C, B), (B, C))[i % 3]
        w.part = "idea"
        kind = i % 4
        if kind == 0:                                             # more wings
            for y in range(6):
                for m in (-1, 1):
                    w.plate(c + d * (12 + 27 * y) + s * m * 39, W.unit(d + f * 0.2), s, (34, 6, 74), hue if y % 2 else W.BLUE)
            for m in (-1, 1):
                for x in (-1, 1):
                    w.plate(c + s * m * 62 + f * x * 12 + d * 80, s, d, (7, 6, 160), trim)
        elif kind == 1:                                           # an umbrella, but it goes up and down
            stick(w, c - d * 26, c + d * 118, 11, 11, trim)
            hoop(w, c + d * 128, d, f, 38, 9, 46, 7, (hue, W.BLUE), 1.6)
            hoop(w, c + d * 4, d, f, 24, 6, 34, 8, (trim,))
        elif kind == 2:                                           # flapping
            for m in (-1, 1):
                for j in range(4):
                    w.plate(c + s * m * (24 + 33 * j) + d * (24 + 22 * j - 5 * j * j), W.unit(d - s * m * (0.6 - 0.35 * j)), W.unit(s * m + d * (0.6 - 0.35 * j)), (64 - 12 * j, 6, 36), hue if j % 2 else W.BLUE)
            for j in range(4):
                w.plate(c + f * (j - 1.5) * 36 + d * 6, d, f, (24 - 4 * abs(j - 1.5), 20, 34), trim)
        else:                                                     # and that one stopped quite suddenly
            for m in (-1, 1):
                for j in range(3):
                    w.plate(c + s * m * (22 + 38 * j) - d * (12 - 8 * j), W.unit(f + d * 0.5 + s * m * 0.3 * j), s, (56, 6, 36), hue)
            for j in range(4):
                w.plate(c + d * (24 + 32 * j) - f * 10 * j, f, W.unit(d - f * 0.3), (20 - 3 * j, 20 - 3 * j, 31), trim)
        p = W.unit(c + f * 108)
        person(w, p * (rise(p) + 5), p, turned(p, -f), trim, W.BLUE, (0.4, 2.2), 0.8)


def sand(w):
    def paint(d, i, h):
        if wet(d) > 0:
            return ("sea", A if math.sin(26 * d @ S + 2 * math.sin(4 * d @ F)) > 0.3 else W.BLUE, False, 0)
        x = 6 * d @ F + 5 * d @ S + 1.4 * math.sin(3 * d @ UP + 2 * d @ F)
        lee = (x / math.pi) % 1.0 > 0.62
        return ("sand", (B if lee else C if (i + h) % 3 == 0 else W.BLUE) if rise(d) > R + 12 else W.BLUE, (i + 2 * h) % 3 == 0 and d @ UP < 0.55, 0)
    ground(w, rise, 50, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    machine(w)
    beach(w)
    others(w)
    sand(w)
    core(w)
    air.fill(w, "plane", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bicycle")
    land.first(w, "man", "propeller", "chain", "wire", "strut", "engine", "nose", "tail", "sheet", "camera", "rail", "gull", "shed", "idea", "sand", "sea", "core")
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
    "whole": look(F * 660 + S * 460 + UP * 780, UP * 580, 104, UP),
    "beside": look(P(60, -390, 170), P(20, 0, 170), 104, UP),
    "under": look(P(330, 60, 60), P(-60, 0, 160), 104, UP),
    "between": look(P(40, -300, 196), P(40, 200, 186), 104, UP),
    "ideas": look(run(2.0, -90, 260), run(2.7, -110, 40), 104, W.unit(run(2.0))),
    "far": look(-F * 780 - S * 640 + UP * 420, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Pennyfarthings", "membrane": "Sandcastles", "cytoplasm": ("Onewheel", "streams"), "sky": "Seaside"}
FLORA = [
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Charge", 2), ("Firefish", "Time", 4), ("Guitarfish", "Space", 4), ("Bathypterois", "Mass", 4), ("MantisShrimp", "Time", 4))]
HIVES = []
