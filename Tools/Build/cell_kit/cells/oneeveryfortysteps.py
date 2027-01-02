"""A dark town with one person in it carrying a long pole, and behind that person all the lamps are lit.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "oneeveryfortysteps"
SEED = 4237
NAME = "It Is Always Dark Just Ahead of Him"
DESCRIPTION = "A dark town with one person in it carrying a long pole, and behind that person all the lamps are lit. There is one every forty steps. He turns the tap with the hook and in goes the little flame. The children follow him as far as the corner. By the time that he has done the last one it is nearly time to go round again and put them all out. The cats know what time he comes."
ORIGIN = {
    "maker": "a town council, in 1820, after somebody fell in the canal",
    "today": "pipes",
    "needs": "a person who does not mind going home last",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.94, 0.02, 0.33])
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


TURNS = 7.0


def way(k):
    # one street, from one end of the town to the other. He is at a half
    a = math.pi * (0.07 + 0.86 * k)
    b = math.tau * TURNS * (k - 0.5)
    return F * math.cos(a) + (UP * math.cos(b) + S * math.sin(b)) * math.sin(a)


def rise(d):
    return R - 1


def steps(gap):
    # as far as that, every time
    out, k, last = [], 0.0, way(0.0)
    while k < 1.0:
        k += 0.0004
        p = way(k)
        if np.linalg.norm(p - last) * R >= gap:
            out.append(k)
            last = p
    return out


def lamp(w, d, f, lit, k=1.0):
    c = d * (R + 3)
    s = np.cross(d, f)
    w.part = "post"
    w.plate(c + d * 9 * k, d, f, (22 * k, 16 * k, 22 * k), B if lit else W.BLUE)
    w.plate(c + d * 66 * k, f, d, (9 * k, 9 * k, 98 * k), B if lit else W.BLUE)
    w.plate(c + d * 106 * k, d, s, (7 * k, 6 * k, 38 * k), B if lit else W.BLUE)
    w.part = "lamp"
    g = c + d * 136 * k
    for j in range(4):
        a = math.tau * (j + 0.5) / 4
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(g + o * 13 * k, W.unit(o - d * 0.25), W.unit(d + o * 0.25), (20 * k, 6, 33 * k), C if lit else A)
    w.plate(g + d * 24 * k, d, f, (32 * k, 8 * k, 32 * k), C if lit else W.BLUE)
    if lit:
        for j in range(8):
            a = math.tau * j / 8
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(g + o * 45 * k + d * (4 - 9 * (j % 2)) * k, s if j % 4 == 0 else np.cross(d, o), W.unit(o), (7, 6, 25 * k), C)


def him(w):
    # he is quite tall, but it is mostly the pole
    d = way(0.5)
    f = W.unit(way(0.502) - way(0.498))
    s = np.cross(d, f)
    d2 = way(0.5)
    person(w, d2 * (R + 4), d2, f, B, A, (2.3, 1.9), 2.1)
    w.part = "pole"
    a = d * (R + 128) - f * 64 + s * 40
    b = d * (R + 306) + f * 118
    stick(w, a, b, 10, 10, W.BLUE)
    w.part = "lamp"
    for j in range(6):
        g = math.tau * j / 6
        v = f * math.cos(g) + s * math.sin(g)
        w.plate(b + d * 18 + v * 11, v, W.unit(d - v * 0.35), (13, 7, 36), C)
    w.part = "post"                                               # this one now
    p = d * (R + 3) + f * 172
    u = d
    w.plate(p + u * 12, u, f, (46, 20, 46), W.BLUE)
    for h in range(4):
        w.plate(p + u * (52 + 60 * h), f, u, (17, 17, 57), W.BLUE)
    w.part = "lamp"
    for j in range(6):
        g = math.tau * j / 6
        v = f * math.cos(g) + s * math.sin(g)
        w.plate(p + u * 306 + v * 34, W.unit(v - u * 0.25), W.unit(u + v * 0.25), (30, 8, 68), A if v @ f > -0.2 else C)
    hoop(w, p + u * 352, u, f, 22, 6, 34, 9, (W.BLUE,), 0.6)
    for i in range(7):                                            # as far as the corner
        k = 0.488 - 0.0047 * i
        e = way(k)
        person(w, e * (R + 4) + np.cross(e, f) * (16 if i % 2 else -16), e, W.unit(way(k + 0.002) - way(k - 0.002)), (C, B, A)[i % 3], C, (2.4, 0.5) if i % 2 else (0.5, 1.3), 0.56 + 0.06 * (i % 3))


def town(w):
    ks = steps(118.0)
    for i, k in enumerate(ks):
        if 0.478 < k < 0.522:
            continue
        d = way(k)
        f = W.unit(way(k + 0.001) - way(k - 0.001))
        s = np.cross(d, f)
        side = 1 if i % 2 else -1
        e = W.unit(d * R + s * 34 * side)
        lamp(w, e, turned(e, f), k < 0.5)
    for i, k in enumerate(steps(92.0)):                           # everybody is in
        b = k + 0.5 * 0.86 / 0.86 / TURNS                         # half way to the next street
        if b > 0.985:
            break
        d = way(b)
        if d @ UP > 0.86 and abs(b - 0.5) < 0.2:
            pass
        f = W.unit(way(b + 0.001) - way(b - 0.001))
        a = math.pi * (0.07 + 0.86 * b)
        e = W.unit(F * math.cos(a - 0.0) + (d - F * (d @ F)) / max(1e-6, np.linalg.norm(d - F * (d @ F))) * math.sin(a))
        lane = W.unit(way(b + 0.5 / TURNS) + way(b)) if b + 0.5 / TURNS < 1 else d
        # between this turn of the street and the next one
        th = math.tau * TURNS * (k - 0.5)
        mid = math.pi * (0.07 + 0.86 * (k + 0.5 / TURNS))
        h_ = F * math.cos(mid) + (UP * math.cos(th) + S * math.sin(th)) * math.sin(mid)
        if mid > math.pi * 0.95:
            continue
        lit = k + 0.5 / TURNS < 0.5
        d = h_
        f = turned(d, f)
        s = np.cross(d, f)
        c = d * (R + 2)
        tall = (56, 84, 70, 100)[i % 4]
        if d @ UP > 0.84:
            tall = 46
        w.part = "house"
        wall, tile = (W.BLUE, B) if lit else (A if i % 2 else W.BLUE, W.BLUE)
        for m in (-1, 1):
            w.plate(c + s * m * 36 + d * tall * 0.5, s, d, (74, 8, tall * 0.98), wall)
            w.plate(c + f * m * 37 + d * tall * 0.5, f, d, (62, 8, tall * 0.98), wall)
            w.part = "roof"
            w.plate(c + s * m * 22 + d * (tall + 17), W.unit(d + s * m * 0.8), f, (54, 8, 82), tile)
            w.part = "window"
            for x in (-1, 1):
                w.plate(c + s * m * 43 + f * x * 18 + d * tall * 0.58, s, d, (17, 6, 24), C if lit else (B if (i + x) % 5 == 0 else W.BLUE))
            w.part = "house"
        w.part = "roof"
        w.plate(c + f * 24 + d * (tall + 46), f, d, (16, 16, 34), tile if lit else A)
        if i % 5 == 2:                                            # they know what time he comes
            w.part = "cat"
            g = c - f * 14 + d * (tall + 38)
            w.plate(g + d * 10, d, f, (12, 21, 17), B)
            w.plate(g + d * 27 + f * 6, d, f, (12, 12, 12), B)
            stick(w, g - f * 10 + d * 4, g - f * 28 + d * 20, 5, 5, B)


def cobbles(w):
    def paint(d, i, h):
        lit = d @ F > 0.0
        a = math.acos(max(-1.0, min(1.0, d @ F)))
        k = (a / math.pi - 0.07) / 0.86
        th = math.atan2(d @ S, d @ UP) / math.tau
        off = (TURNS * (k - 0.5) - th + 0.5) % 1.0 - 0.5
        if abs(off) < 0.17:
            return ("street", (C if (i + h) % 3 == 0 else W.BLUE) if lit else W.BLUE, False, 0)
        return ("yard", (C if (i + h) % 2 == 0 else W.BLUE) if lit else (B if (i + h) % 4 == 0 else W.BLUE), (i + 2 * h) % 2 == 0 and abs(off) > 0.38, 0)
    ground(w, rise, 50, paint, F)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    him(w)
    town(w)
    cobbles(w)
    core(w)
    air.fill(w, "lamp", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "man", "pole", "lamp", "cat", "window", "post", "roof", "house", "street", "yard", "core")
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
    "whole": look(S * 640 + UP * 860, UP * 520, 104, UP),
    "behind": look(F * 330 + UP * 760 - S * 60, UP * 660 - F * 60, 104, UP),
    "street": look(way(0.374) * (R + 78), way(0.402) * (R + 84), 104, way(0.388)),
    "ahead": look(-F * 420 + UP * 700 + S * 90, UP * 620 + F * 60, 104, UP),
    "lit": look(F * 1080, F * 300, 104, UP),
    "far": look(S * 1000 + UP * 340, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Lamp", "membrane": "Gables", "cytoplasm": ("Kindling", "even"), "sky": "Armsfolded"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Opabinia", "Space", 4), ("Zeus", "Mass", 4), ("VampireSquid", "Time", 4), ("Vipera", "Charge", 4), ("Orthocone", "Time", 4))]
HIVES = []
