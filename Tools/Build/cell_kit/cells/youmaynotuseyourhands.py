"""A long line of people walking to a temple on a rock in the sea, each with a tower of fruit balanced on the head.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "youmaynotuseyourhands"
SEED = 4294
NAME = "You Are Not Allowed to Use Your Hands"
DESCRIPTION = "Every family has built one, taller than the person who has to walk underneath it. There are apples in rings, then oranges, then rice cakes in pink and green, then a roast duck, and a fan of palm leaves on the very top. They go in one line down through the rice fields and along the beach, without hurrying and without looking down, to the temple on the rock while the sea is out. The gods get the smell of it. After that everybody takes theirs home and eats it. Fly along the line under the fruit, across the wet sand, and up the steps through the split gate"
ORIGIN = {
    "maker": "somebody's aunt, who started at four in the morning",
    "today": "apples, oranges, rice cakes and one duck",
    "needs": "a level road and a steady neck",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def route(q):
    # down through the rice, along the beach and out over the sand
    if q < 0.55:
        k = q / 0.55
        return spot(3.6 - 2.5 * k + 0.35 * math.sin(7 * k), 2.55 - 1.55 * k)
    if q < 0.80:
        k = (q - 0.55) / 0.25
        return spot(1.1 - 1.25 * k, 1.00 - 0.07 * math.sin(math.pi * k))
    k = (q - 0.80) / 0.20
    return spot(-0.15 + 0.10 * math.sin(math.pi * k), 1.00 - 0.70 * k)


WAY = [route(i / 160) for i in range(161)]


def close(d):
    return max(float(d @ e) for e in WAY)


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    if q < 0.27:
        return R + 84
    if q < 1.08:
        return R + 6 + 10 * smooth(0.82, 0.95, q)
    v = q + 0.07 * math.sin(3 * math.atan2(d @ S, d @ F))
    return R + 18 + 19 * max(0, math.floor((v - 1.05) / 0.155))


def tower(w, p, d, f, k, n):
    # apples, oranges, rice cakes, and a duck
    s = np.cross(d, f)
    w.part = "tray"
    w.plate(p + d * 5 * k, d, f, (50 * k, 8 * k, 50 * k), W.BLUE)
    h = 20.0
    for j, hue in enumerate((C, C, A, B, C) if n % 2 else (C, B, C, A)):
        r = 26 - 3.2 * j
        m = 7 if j < 3 else 6
        w.part = "fruit"
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(p + (o * r + d * h) * k, W.unit(o + d * 0.3), np.cross(d, o), (21 * k, 13 * k, math.tau * r / m * 0.90 * k), hue)
        h += 22
    w.part = "duck"
    if n % 3 == 0:
        w.plate(p + d * h * k, W.unit(d + f * 0.2), f, (19 * k, 17 * k, 32 * k), C)
        for g in (-1, 1):
            stick(w, p + (d * (h + 6) + s * 9 * g - f * 8) * k, p + (d * (h + 24) + s * 13 * g - f * 20) * k, 6 * k, 6 * k, C)
        h += 14
    w.part = "fan"
    for i in range(5):
        a = 0.42 * (i - 2)
        v = d * math.cos(a) + s * math.sin(a)
        w.plate(p + d * h * k + v * 25 * k, f, v, (13 * k, 5 * k, 38 * k), A if i % 2 else W.BLUE)


def line(w):
    q, n = 0.02, 0
    while q < 0.985:
        d = route(q)
        f = turned(d, route(min(1.0, q + 0.01)) - route(q - 0.01))
        k = 1.7 if n == 23 else 1.1 if n % 4 else 1.25
        c = d * (rise(d) + 5)
        person(w, c, d, f, (B, W.BLUE, A)[n % 3], W.BLUE, (0.35, 0.35) if n % 5 else (2.7, 0.35), k)
        tower(w, c + d * 101 * k, d, f, k, n)
        n += 1
        step = 0.0
        while step < 96 * k and q < 1:
            e = route(q + 0.002)
            step += float(np.linalg.norm(e - route(q))) * R
            q += 0.002


def temple(w):
    d0 = UP
    f = W.unit(route(0.97) - UP * float(route(0.97) @ UP))       # it faces the way they come
    s = np.cross(UP, f)
    top = UP * (R + 88)
    for h in range(4):                                            # up you go
        w.part = "step"
        for g in (-1, 0, 1):
            e = W.unit(UP * R + f * (164 + 17 * h) + s * 30 * g)
            w.plate(e * (R + 74 - 20 * h), e, s, (22, 15, 28), C)
    for g in (-1, 1):                                             # one gate, cut in half
        for h in range(7):
            r = 34 - 4 * h + (9 if h % 3 == 2 else 0)
            w.part = "gate"
            w.plate(top + f * 104 + s * g * (22 + r / 2 + 2) + UP * (13 + 25 * h), f, s, (23, 34 - 3 * h, r), C if h % 3 == 2 else W.BLUE)
    c = top - f * 34
    h = 0.0
    for j in range(6):
        r = 74 - 9.5 * j
        w.part = "shrine"
        hoop(w, c + UP * (h + 17), UP, f, r * 0.52, 8, 34, 10, (W.BLUE, C))
        w.part = "tier"
        for i in range(10):
            a = math.tau * i / 10
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(c + UP * (h + 42) + o * r * 0.80, W.unit(UP + o * 0.45), np.cross(UP, o), (r * 0.62, 9, math.tau * r * 0.80 / 10 * 0.95), B)
        h += 45
    stick(w, c + UP * h, c + UP * (h + 62), 9, 9, C)
    for g in (-1, 1):
        w.part = "parasol"
        p = top + f * 34 + s * g * 88
        stick(w, p - UP * 4, p + UP * 112, 6, 6, W.BLUE)
        hoop(w, p + UP * 118, UP, f, 25, 8, 38, 6, (C, W.BLUE), 1.25)
        person(w, top + f * 62 + s * g * 62, UP, f, W.BLUE, C, (1.7, 1.7), 0.95)


def folk(w):
    n = 0
    for i in range(70):
        q = 0.03 + 0.93 * i / 70
        d = route(q)
        t = turned(d, route(q + 0.01) - route(q - 0.01))
        for g in (-1, 1):
            if (i + g) % 3 == 0 or (q > 0.8 and i % 2):
                continue
            e = W.unit(d + np.cross(d, t) * g * (0.145 + 0.03 * ((i * 0.618) % 1)))
            if e @ UP > 0.92 or close(e) > math.cos(0.12):
                continue
            n += 1
            person(w, e * (rise(e) + 4), e, turned(e, d - e), (W.BLUE, B, W.BLUE, A)[n % 4], (B, C, W.BLUE)[n % 3], (1.6, 1.6) if n % 3 else (2.5, 0.5), 0.9 if n % 4 else 0.6)
    made = []
    k = 0
    for i in range(320):
        e = spot(2.399963 * i, math.acos(0.42 - 1.40 * (i + 0.5) / 320))
        if close(e) > math.cos(0.27) or any(e @ g > 0.962 for g in made):
            continue
        made.append(e)
        k += 1
        f = turned(e, UP)
        s = np.cross(e, f)
        c = e * (rise(e) + 2)
        if k % 4 == 1:
            w.part = "palm"
            top = c + e * 126 + f * 22
            stick(w, c, c + e * 66 + f * 5, 14, 14, C)
            stick(w, c + e * 66 + f * 5, top, 12, 12, C)
            for j in range(7):
                a = math.tau * j / 7
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(top + o * 28 + e * 8, W.unit(e + o * 0.1), o, (17, 6, 42), A)
                w.plate(top + o * 60 - e * 8, W.unit(e + o * 0.9), W.unit(o - e * 0.8), (13, 5, 30), A)
        elif k % 4 == 2:
            person(w, c, e, f, B, C, (1.0, 1.5), 1.0)             # somebody has to do the rice
            w.part = "rice"
            for j in range(6):
                w.plate(c + f * 36 + s * (22 * j - 55) + e * 13, s, e, (12, 6, 25), A)
        elif k % 4 == 3:
            w.part = "hutch"
            for g in (-1, 1):
                for q in (-1, 1):
                    stick(w, c + f * 24 * g + s * 24 * q, c + f * 24 * g + s * 24 * q + e * 52, 8, 8, W.BLUE)
            w.part = "thatch"
            for h in range(2):
                hoop(w, c + e * (62 + 25 * h), e, f, 40 - 22 * h, 7, 40, 9, (B,), 0.95)


def island(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.27:
            return ("rock", W.BLUE, False, 0)
        if q < 0.84:
            return ("sand", C, False, 0) if close(d) > math.cos(0.105) else ("sea", A, (i + h) % 4 == 0 and q > 0.45, 0)
        if q < 1.06:
            return ("sand", C if (i + h) % 5 else W.BLUE, False, 0)
        v = q + 0.07 * math.sin(3 * math.atan2(d @ S, d @ F))
        if close(d) > math.cos(0.075):
            return ("sand", C, False, 0)
        return ("field", (B, C, W.BLUE, A)[int(math.floor((v - 1.05) / 0.155)) % 4], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    line(w)
    temple(w)
    folk(w)
    island(w)
    core(w)
    air.fill(w, "flower", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="lantern")
    land.first(w, "hat", "head", "arm", "man", "duck", "fruit", "tray", "fan", "step", "gate", "shrine", "tier", "parasol", "rice", "thatch", "hutch", "palm", "rock", "sand", "sea", "field", "core")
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
    "whole": look(F * 700 - S * 300 + UP * 860, UP * 330, 104, UP),
    "fruit": look(route(0.86) * (R + 210) + S * 210, route(0.93) * (R + 160), 104, UP),
    "sand": look(route(0.73) * (R + 100) + UP * 40, UP * (R + 190), 104, UP),
    "temple": look(UP * (R + 260) + F * 330 - S * 160, UP * (R + 180), 104, UP),
    "rice": look(route(0.25) * (R + 440), route(0.40) * (R + 150), 104, route(0.3)),
    "far": look(-F * 760 + S * 520 + UP * 560, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Fiveroofs", "membrane": "Insidepyramid", "cytoplasm": ("Windfalls", "streams"), "sky": "Gateways"}
FLORA = [
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WhaleShark", "Charge", 2), ("SpanishDancer", "Space", 4), ("SpinyLobster", "Mass", 4), ("Hymenocera", "Time", 4), ("Zanclus", "Charge", 4))]
HIVES = []
