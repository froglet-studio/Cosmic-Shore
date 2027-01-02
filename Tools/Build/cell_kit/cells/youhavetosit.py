"""A ship on the rocks in a storm, a rope from it to the top of a cliff, and somebody coming along the rope in a pair of trousers.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "youhavetosit"
SEED = 4275
NAME = "You Have to Sit in the Trousers"
DESCRIPTION = "The ship has run on the rocks and no boat can get to it, so the people on the cliff have fired a rocket over the mast with a line on it. Now there is a thick rope from the mast to a wooden post, and a ring with canvas trousers sewn into it that goes out empty and comes back with somebody in. The captain is last, and there is a parrot. Fly out along the rope over the waves to the ship, go round the mast, and come back in with the next one"
ORIGIN = {
    "maker": "a rocket, a thin line, and then a thick one",
    "today": "canvas, and a cork ring",
    "needs": "somebody to pull",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.30], [0.94, 0.14, 0.32])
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


TOPS = 290.0
SHIP = spot(0.0, 0.98)
POST = UP * (R + TOPS + 92) + F * 118
MAST = SHIP * (R + 410) - F * 30


def edge(d):
    a = math.atan2(d @ S, d @ F)
    return math.acos(max(-1.0, min(1.0, d @ UP))) - (0.45 + 0.05 * math.sin(3 * a + 1) + 0.03 * math.sin(7 * a))


def swell(d):
    return math.sin(8 * (d @ F) + 2.4 * math.sin(3 * d @ S + d @ UP))


def rise(d):
    if edge(d) < 0:
        return R + TOPS + 5 * math.sin(9 * d @ F) * math.sin(8 * d @ S)
    return R + 26 + 24 * swell(d)


def cliff(w):
    w.part = "cliff"
    n = 36
    for h in range(8):
        for j in range(n):
            a = math.tau * (j + 0.5 * (h % 2)) / n
            q = 0.45 + 0.05 * math.sin(3 * a + 1) + 0.03 * math.sin(7 * a)
            d = spot(a, q)
            o = W.unit(d - UP * (d @ UP))
            p = d * (R + 18 + 36.5 * h) + o * (30 - 4.6 * h + 8 * math.sin(5 * j + 3 * h))
            t = np.cross(UP, o)
            w.plate(p, W.unit(o + t * 0.35 * math.sin(3 * j + h)), t, (34.5, 26, math.tau * (R + 36 * h) * math.sin(q) / n * 0.98), B if (2 * j + h) % 4 else W.BLUE)


def line_(w):
    v = POST - MAST
    long = float(np.linalg.norm(v))
    v = v / long
    up = W.unit(UP - v * (UP @ v))
    s = np.cross(up, v)

    def at(q):
        return MAST + v * long * q - up * 34 * math.sin(math.pi * q)
    q = 0.42
    c = at(q)
    hang = up
    up = W.unit(c)
    v = W.unit(np.cross(s, up))
    w.part = "sitter"                                             # nobody has ever looked good in it
    k = 1.6
    b = c - up * 80 * k
    for m in (-1, 1):
        stick(w, c - up * 6, b + (s * m * 17 + up * 26) * k, 4 * k, 4 * k, W.BLUE)
        w.plate(b + (s * m * 9 - up * 14) * k, v, up, (17 * k, 18 * k, 32 * k), C)
        w.plate(b + (s * m * 10 + v * 3 - up * 40) * k, v, up, (10 * k, 10 * k, 22 * k), A)
        w.plate(b + (s * m * 10 + v * 8 - up * 53) * k, up, v, (11 * k, 6 * k, 20 * k), A)
        stick(w, b + (s * m * 16 + up * 38) * k, b + (s * m * 14 + up * 74) * k, 7 * k, 7 * k, A)
    w.plate(b + up * 28 * k, v, up, (25 * k, 15 * k, 32 * k), A)
    w.plate(b + up * 57 * k, v, up, (18 * k, 18 * k, 21 * k), C)
    w.plate(b + up * 71 * k, up, v, (22 * k, 7 * k, 22 * k), B)
    w.part = "ring"
    hoop(w, b + up * 7 * k, up, v, 32 * k, 10, 17 * k, 15 * k, (C,))
    w.part = "rope"
    up = hang
    v = W.unit(POST - MAST)
    n = 34
    for i in range(n):
        a, e = at(i / n), at((i + 1) / n)
        w.plate((a + e) / 2, up, W.unit(e - a), (16, 16, long / n * 0.97), C)
    w.part = "whip"
    for i in range(13):
        g = 0.0 + (q - 0.03) * (i + 0.5) / 13
        w.plate(at(g) - up * 26, up, v, (6, 6, long * q / 13 * 0.8), W.BLUE)


def shore(w):
    d = W.unit(POST - F * 0)
    w.part = "post"
    for m in (-1, 1):
        stick(w, POST - UP * 92 + S * m * 34 - F * 10, POST + UP * 16 - S * m * 8, 13, 13, B)
    stick(w, POST - UP * 88 - F * 96, POST - UP * 4 - F * 8, 11, 11, C)
    for i in range(9):                                            # and pull
        p = POST - UP * 92 - F * (92 + 34 * i) + S * (15 * (-1) ** i)
        u = W.unit(p)
        p = u * (R + TOPS + 7)
        person(w, p, u, turned(u, F), (A, C, W.BLUE)[i % 3], (C, A, B)[i % 3], (1.25, 1.35), 0.95)
    for i, (x, z) in enumerate(((60, 120), (20, 165), (90, -118), (30, -160), (-60, 180), (-90, -170))):
        u = W.unit(UP * (R + TOPS) + F * x + S * z)
        person(w, u * (R + TOPS + 7), u, turned(u, F), (A, W.BLUE, C)[i % 3], (C, B, A)[i % 3], (2.4, 0.4) if i % 2 else (0.4, 0.4), 0.95)
        if i % 2 == 0:
            w.part = "lantern"
            w.plate(u * (R + TOPS + 60) + F * 26, u, F, (17, 23, 17), C)
    u = W.unit(UP * (R + TOPS) + F * 40 + S * 72)                 # that was the rocket
    for g in range(3):
        a = math.tau * g / 3
        stick(w, u * (R + TOPS + 5) + (F * math.cos(a) + S * math.sin(a)) * 26, u * (R + TOPS + 56), 7, 7, W.BLUE)
    w.part = "rocket"
    v = W.unit(F + UP * 0.35)
    w.plate(u * (R + TOPS + 62), np.cross(v, S), v, (15, 15, 70), A)


def ship(w):
    d = W.unit(SHIP + S * 0.02)
    g = turned(d, S)
    lean = W.unit(d - F * 0.32 + d * 0.1)
    lean = W.unit(lean - g * (lean @ g))
    s = np.cross(lean, g)
    c = d * (R + 34)

    def at(x, z, h):
        return c + g * x + s * z + lean * h
    w.part = "hull"
    n = 11
    for i in range(n):
        x = 38 * (i - 5)
        q = 1 - (abs(i - 5) / 5.6) ** 2.6
        for h in range(4):
            y = (16 + 15 * h) * q + 3
            for m in (-1, 1):
                if m < 0 and i in (6, 7) and h < 2:               # that is where the rock came in
                    continue
                w.plate(at(x, m * y, 4 + 23 * h + 10 * (abs(i - 5) / 5) ** 2), W.unit(s * m - lean * 0.35), W.unit(g - s * m * 0.35 * (i - 5) / 5), (22, 9, 38), W.BLUE if h == 2 else C)
    w.part = "deck"
    for i in range(1, n - 1):
        w.plate(at(38 * (i - 5), 0, 78), lean, g, (88 * (1 - (abs(i - 5) / 5.6) ** 2), 7, 36), W.BLUE)
    w.part = "mast"
    for i, x in enumerate((-116, 0, 112)):
        t = (225, 292, 190)[i]
        top = MAST if i == 1 else at(x, 0, t)
        stick(w, at(x, 0, 80), top, 14, 14, C)
        for j, h in enumerate((0.48, 0.82)):
            p = at(x, 0, 80) + (top - at(x, 0, 80)) * h
            w.part = "yard"
            v = W.unit(s + lean * 0.2 * (-1) ** (i + j))
            w.plate(p + g * 12, lean, v, (9, 9, 150 - 44 * j), C)
            w.part = "sail"                                       # what there is of them
            for e in range(4):
                if (e + i + j) % 3 == 0:
                    continue
                w.plate(p + g * 14 + v * (33 - 8 * j) * (e - 1.5) - lean * 32, W.unit(g + s * 0.3 * math.sin(e)), lean, (27 - 6 * j, 6, 50 - 9 * (e % 2)), W.BLUE if e % 2 else A)
            w.part = "mast"
    for i, (x, z) in enumerate(((-60, 14), (-28, -12), (36, 12), (66, -10), (150, 0))):
        person(w, at(x, z, 82), lean, -s if i % 2 else s, (B, A, W.BLUE)[i % 3], (A, C, B)[i % 3], (2.5, 2.3) if i < 4 else (0.4, 0.4), 0.72)
    w.part = "parrot"
    p = at(166, 0, 148)
    w.plate(p, g, lean, (11, 13, 24), A)
    w.plate(p + lean * 17, g, lean, (11, 12, 11), A)
    w.plate(p + lean * 16 + s * 9, lean, s, (6, 6, 9), C)
    w.plate(p - lean * 19 - s * 6, g, lean, (7, 5, 19), B)


def rocks(w):
    n = 0
    for i in range(64):
        a = 2.399963 * i
        r = 0.17 + 0.05 * math.sqrt(i)
        d = W.unit(SHIP + (S * math.cos(a) * 1.5 + turned(SHIP, UP) * math.sin(a)) * r)
        q = abs(d @ S)
        if q < 0.50 and abs(math.acos(min(1.0, d @ UP)) - 0.98) < 0.17 or edge(d) < 0.12 or i % 2:
            continue
        n += 1
        w.part = "rock"
        t = turned(d, F * math.sin(n) + S * math.cos(n))
        v = W.unit(d + t * 0.35)
        w.plate(d * (R + 40), t, v, (48, 40, 96), B)
        w.plate(d * (R + 80) + t * 10, W.unit(t + d * 0.3), W.unit(v + t * 0.3), (26, 24, 60), W.BLUE if n % 3 else B)
        w.part = "foam"
        for j in range(3):
            o = W.unit(t * math.cos(2.1 * j) + np.cross(d, t) * math.sin(2.1 * j))
            w.plate(d * (R + 62 + 12 * j) + o * 46, W.unit(o + d), np.cross(d, o), (24, 7, 40), W.BLUE)


def coast(w):
    d = spot(3.0, 1.75)                                           # which was the one thing they needed to see
    f = turned(d, UP)
    s = np.cross(d, f)
    for r in range(3):
        for j in range(7 - r):
            a = math.tau * j / (7 - r)
            o = f * math.cos(a) + s * math.sin(a)
            w.part = "rock"
            w.plate(d * (R + 24 + 26 * r) + o * (78 - 20 * r), W.unit(o + d * 0.4), np.cross(d, o), (36, 24, 62), B)
    w.part = "light"
    for h in range(8):
        hoop(w, d * (R + 88 + 27 * h), d, f, 40 - 2.1 * h, 8, 25, 12, (W.BLUE,) if h % 2 else (C,), 0.05)
    hoop(w, d * (R + 312), d, f, 26, 8, 28, 7, (A, W.BLUE))
    w.plate(d * (R + 312), d, f, (22, 26, 22), C)
    hoop(w, d * (R + 336), d, f, 17, 7, 28, 8, (B,), 1.0)
    made = [d, UP, SHIP]
    n = 0
    for i in range(200):
        z = 0.55 - 1.5 * (i + 0.5) / 200
        d = spot(2.399963 * i, math.acos(max(-1.0, z)))
        if edge(d) < 0.3 or any(d @ e > (0.80 if e is SHIP else 0.93) for e in made):
            continue
        made.append(d)
        n += 1
        f = turned(d, F * math.cos(n) + S * math.sin(n))
        s = np.cross(d, f)
        c = d * (rise(d) + 8)
        if n % 3 == 0:
            w.part = "boat"
            u = W.unit(d + f * 0.4)
            g = np.cross(s, u)
            for m in (-1, 1):
                w.plate(c + s * m * 24 + u * 14, W.unit(s * m - u * 0.4), g, (30, 8, 110), C)
                for e in (-1, 1):
                    stick(w, c + s * m * 22 + u * 30 + g * 26 * e, c + s * m * 92 + u * 2 + g * (26 * e - 20), 6, 6, W.BLUE)
            w.plate(c + u * 3, u, g, (44, 8, 106), C)
            for e in (-1, 0, 1):
                person(w, c + u * 6 + g * 34 * e, u, -g, (A, B, A)[e + 1], C, (1.2, 1.2), 0.72)
        elif n % 3 == 1:
            w.part = "crate"
            w.plate(c + d * 8, W.unit(d + f * 0.3), W.unit(f - d * 0.3), (42, 40, 48), C if n % 2 else B)
            w.plate(c + s * 56, W.unit(d - s * 0.3), f, (12, 8, 90), W.BLUE)
        else:
            w.part = "gull"
            p = c + d * 110
            w.plate(p, d, f, (13, 12, 36), W.BLUE)
            for m in (-1, 1):
                w.plate(p + s * m * 27 + d * 7, W.unit(d - s * m * 0.4), W.unit(s * m + d * 0.4), (17, 5, 40), W.BLUE)
                w.plate(p + s * m * 60 + d * 9, W.unit(d + s * m * 0.3), W.unit(s * m - d * 0.3), (11, 5, 30), A)


def sea(w):
    def paint(d, i, h):
        if edge(d) < 0:
            return ("grass", C, False, 0)
        if edge(d) < 0.05:
            return None
        v = swell(d)
        return ("sea", W.BLUE if v > 0.45 or abs(v + 0.1) < 0.22 else B if v < -0.84 else A, (i + 2 * h) % 2 == 0 and d @ UP < 0.45, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    line_(w)
    ship(w)
    shore(w)
    cliff(w)
    coast(w)
    rocks(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="chair")
    land.first(w, "sitter", "ring", "parrot", "lantern", "rocket", "rope", "whip", "hat", "man", "post", "mast", "yard", "sail", "deck", "hull", "light", "rock", "foam", "boat", "crate", "gull", "cliff", "grass", "sea", "core")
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
    "whole": look(F * 640 + S * 900 + UP * 640, UP * 500 + F * 330, 104, UP),
    "out": look(POST + UP * 95 - F * 60 + S * 40, MAST - UP * 60, 104, UP),
    "sitter": look(MAST * 0.58 + POST * 0.42 + S * 250 - W.unit(MAST + POST) * 215, MAST * 0.58 + POST * 0.42 - W.unit(MAST + POST) * 105, 104, UP),
    "ship": look(SHIP * (R + 250) + S * 390 + UP * 60, SHIP * (R + 130), 104, SHIP),
    "home": look(MAST + F * 60 + S * 60 + UP * 60, POST - UP * 90, 104, UP),
    "far": look(-F * 800 + S * 640 + UP * 440, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Lightkeepers", "membrane": "Rocklight", "cytoplasm": ("Overboard", "streams"), "sky": "Thunderhead"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Balistoides", "Charge", 4), ("Lybia", "Mass", 4), ("EagleRay", "Space", 2), ("Thunnus", "Time", 4), ("Murex", "Time", 4))]
HIVES = []
