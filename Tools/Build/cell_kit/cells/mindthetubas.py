"""Two hundred people with trombones and drums, walking about a field until they are a picture of a ship.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindthetubas"
SEED = 4218
NAME = "From Down There It Is Just Walking"
DESCRIPTION = "Two hundred people with trombones and drums, walking about a field until they are a picture of a ship. None of them can see it. Each one has a small card that says how many steps, and which way. The ship goes along, and its funnel smokes, and the smoke is eleven clarinets. In a minute they will all be an anchor. One of the drummers has turned left."
ORIGIN = {
    "maker": "a field, a whistle, and two hundred people who can count",
    "today": "steps",
    "needs": "a sharp turn to the right",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.93, 0.05, 0.34])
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


def G(x, z):
    # where you stand, on the field: x up the picture, z along it
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def rise(d):
    if d @ UP > 0.55:
        return R - 2
    return R - 2 + 26 * min(1.0, (0.55 - d @ UP) / 0.3) * (1 + 0.5 * math.sin(6 * d @ F + 4 * d @ S))


def player(w, d, look, n, hue, tool, k=0.80):
    # everybody has got a small card
    c = d * (rise(d) + 3)
    f = turned(d, look)
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "leg"
    m = 1 if n % 2 else -1
    stick(w, at(-3, -m * 9, 2), at(0, -m * 8, 42), 13 * k, 13 * k, W.BLUE)
    stick(w, at(0, m * 8, 42), at(22, m * 9, 36), 12 * k, 12 * k, W.BLUE)
    stick(w, at(22, m * 9, 34), at(17, m * 9, 8), 10 * k, 10 * k, W.BLUE)
    w.part = "coat"
    w.plate(at(0, 0, 58), f, d, (33 * k, 19 * k, 33 * k), hue)
    w.part = "hat"
    w.plate(at(0, 0, 84), f, d, (17 * k, 17 * k, 17 * k), W.BLUE)
    w.plate(at(0, 0, 100), d, f, (47 * k, 9 * k, 47 * k), hue)      # you can see these from the church
    w.part = "brass"
    if tool == 0:                                                 # trombone
        w.plate(at(38, 6, 78), s, f, (7 * k, 6 * k, 66 * k), hue)
        w.plate(at(76, 6, 78), f, d, (27 * k, 9 * k, 27 * k), hue)
    elif tool == 1:                                               # drum
        w.plate(at(27, 0, 50), d, f, (38 * k, 25 * k, 38 * k), hue)
        w.plate(at(27, 0, 65), d, f, (33 * k, 5 * k, 33 * k), W.BLUE)
    elif tool == 2:                                               # tuba. Mind it
        hoop(w, at(-4, 0, 126), W.unit(d + f * 0.4), s, 23 * k, 6, 22 * k, 8 * k, (hue,), -0.5)
    else:                                                         # clarinet
        stick(w, at(10, 0, 80), at(34, 0, 48), 9 * k, 9 * k, hue)


SHIP = (("funnel", B, 2, [(x, z) for x in (58, 100, 142) for z in (-66, -24, 18)]),
        ("cabin", B, 0, [(x, z) for x in (-26, 16) for z in range(-150, 151, 42)]),
        ("hull", C, 2, [(-68 - 40 * k, z) for k in range(3) for z in range(-280 + 62 * k, 282 - 40 * k, 42)]),
        ("mast", C, 0, [(x, 206) for x in range(-26, 190, 39)]),
        ("sea", A, 1, [(-212 - 40 * k + 15 * math.cos(math.tau * z / 168), z) for k in range(2) for z in range(-300 + 40 * k, 301 - 40 * k, 42)]),
        ("smoke", A, 3, [(180 + 9 * k + 24 * (j % 2) * 1.7, -58 - 40 * k + 8 * j) for k in range(6) for j in range(2 if k < 2 else 3)] + [(262, -150), (272, -192), (262, -234)]),
        ("bunting", A, 3, [(150 - 24 * k, 168 - 40 * k) for k in range(3)]))


def walk(line, gap):
    out, left = [], 0.0
    for (a, b), (e, g) in zip(line, line[1:]):
        L = math.hypot(e - a, g - b)
        while left < L - 1e-6:
            out.append((a + (e - a) * left / L, b + (g - b) * left / L))
            left += gap
        left -= L
    return out


def ship(w):
    n, near = 0, []
    for name, hue, tool, line in SHIP:
        for x, z in line:
            if any((x - e) ** 2 + (z - g) ** 2 < 31 ** 2 for e, g in near):
                continue
            near.append((x, z))
            n += 1
            wrong = name == "sea" and n % 17 == 5
            player(w, G(x, z), -S if wrong else S, n, hue, tool)  # one of the drummers has turned left


def leader(w):
    # up a ladder, with a whistle
    d = G(-345, 0)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * R
    w.part = "ladder"
    for m in (-1, 1):
        for q in (-1, 1):
            stick(w, c + s * m * 34 + f * q * 48, c + s * m * 20 + f * q * 7 + d * 170, 9, 9, B)
    for h in range(6):
        w.plate(c + d * (20 + 26 * h) - f * (43 - 6.6 * h), d, s, (13, 7, 58 - 4 * h), W.BLUE)
    w.plate(c + d * 176, d, f, (46, 9, 58), B)
    person(w, c + d * 181, d, f, C, A, (2.6, 1.7), 0.95)
    for i, (z, col) in enumerate(((-372, C), (372, B))):          # and one out in front, with a stick
        d = G(-40, z)
        f = turned(d, S)
        person(w, d * (R + 2), d, f, col, A, (2.7, 0.5), 1.05)
        w.part = "ladder"
        q = d * (R + 128) + np.cross(d, f) * 40
        stick(w, q - f * 40, q + f * 40, 8, 8, W.BLUE)
        w.plate(q + f * 48, f, d, (19, 19, 19), A)


def stands(w):
    # nobody can see it from down here either, except at the back
    for side in (-1, 1):
        for row in range(5):
            r = 0.93 + 0.085 * row
            n = 15 + row
            for i in range(n):
                a = side * math.pi / 2 + (i - (n - 1) / 2) * 0.115
                d = spot(a, r)
                f = turned(d, UP)
                s = np.cross(d, f)
                c = d * (R + 24 + 33 * row)
                w.part = "bench"
                w.plate(c, d, s, (39, 9, 57 + 3 * row), (B, W.BLUE)[row % 2])
                if (i * 5 + row * 7) % 6 == 0:
                    continue
                w.part = "crowd"
                col = (C, A, B, W.BLUE)[(i * 3 + row * 5) % 4]
                w.plate(c + d * 24, f, d, (28, 17, 34), col)
                w.plate(c + d * 51, f, d, (16, 16, 16), W.BLUE)
                w.plate(c + d * 63, d, f, (24, 7, 24), (A, C, B)[(i + row) % 3])
                if (i + row * 2) % 5 == 0:
                    stick(w, c + d * 36 + s * 15, c + d * 78 + s * 27, 8, 8, col)
        for i in (-1, 1):                                         # lights
            d = spot(side * math.pi / 2 + i * 1.03, 0.98)
            f = turned(d, UP)
            s = np.cross(d, f)
            w.part = "light"
            for h in range(6):
                w.plate(d * (R + 26 + 48 * h), f, d, (18 - h, 18 - h, 46), W.BLUE if h % 2 else C)
            for x in range(3):
                for y in range(2):
                    w.plate(d * (R + 300 + 34 * y) + s * (x - 1) * 35 + f * 7, W.unit(f - d * 0.4), s, (30, 10, 32), A)


def anchor(w):
    # in a minute. It is all marked out
    down = -UP
    def at(x, z):
        a, r = math.atan2(z, x), math.hypot(x, z) / R
        return down * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)
    arc = [(-150 + 0.0042 * z * z, z) for z in range(-170, 171, 20)]
    lines = (((130, 0), (-150, 0)), ((78, -92), (78, 92)), arc, ((-28, -170), (-76, -128)), ((-28, 170), (-76, 128)),
             [(166 + 36 * math.cos(math.tau * i / 12), 36 * math.sin(math.tau * i / 12)) for i in range(13)])
    n = 0
    for q, line in enumerate(lines):
        for x, z in walk(line, 29):
            d = at(x, z)
            n += 1
            w.part = "mark"
            w.plate(d * (rise(d) + 17), d, turned(d, F + S * 0.9), (22, 9, 25), (C, A, B)[q % 3])
            if n % 11 == 4:                                       # they are early
                player(w, d * 1.0, F, n, (C, A, B)[q % 3], n % 4, 0.86)
    for i in range(5):                                            # five buses, and everybody's sandwiches
        t = (0.3 + 1.257 * i)
        d = W.unit(-UP * 0.32 + F * math.cos(t) + S * math.sin(t))
        f = turned(d, np.cross(d, UP))
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        w.part = "bus"
        for j in range(4):
            for m in (-1, 1):
                w.plate(c + f * (j - 1.5) * 47 + s * m * 31 + d * 32, s, f, (32, 8, 45), (C, B, A)[i % 3])
                w.plate(c + f * (j - 1.5) * 47 + s * m * 31 + d * 63, s, f, (24, 7, 38), W.BLUE)
            w.plate(c + f * (j - 1.5) * 47 + d * 81, d, f, (68, 9, 45), (C, B, A)[i % 3])
        for x in (-1, 1):
            w.plate(c + f * x * 95 + d * 46, f, d, (56, 8, 56), (C, B, A)[i % 3])
            for m in (-1, 1):
                w.plate(c + f * x * 60 + s * m * 38 + d * 13, s, f, (26, 7, 26), B if i % 3 != 1 else C)


def field(w):
    def paint(d, i, h):
        if d @ UP > 0.60:
            return ("grass", W.BLUE, False, 0)
        return ("park", (W.BLUE, B, W.BLUE, C)[(i // 2 + h) % 4], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 46, paint)
    w.part = "line"
    for j in range(-4, 5):                                        # it is really for something else, on Saturdays
        for i in range(-6, 7):
            x, z = i * 46, j * 84
            if math.hypot(x, z) < 380:
                d = G(x, z)
                w.plate(d * (R + 8), d, turned(d, F), (7, 6, 43), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ship(w)
    leader(w)
    stands(w)
    anchor(w)
    field(w)
    core(w)
    air.fill(w, "trumpet", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="drum")
    land.first(w, "coat", "brass", "hat", "leg", "man", "ladder", "light", "crowd", "bench", "mark", "bus", "line", "grass", "park", "core")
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
    "whole": look(F * 640 + S * 420 + UP * 880, UP * 500, 104, UP),
    "above": look(UP * 1010 - F * 60, UP * 470, 104, F),
    "among": look(G(-5, -330) * (R + 150), G(-40, 60) * (R + 70), 104, UP),
    "leader": look(G(-470, 70) * (R + 270), G(-60, 0) * (R + 20), 104, UP),
    "low": look(-UP * 900 + F * 240 + S * 100, -UP * 480, 104, F),
    "far": look(-F * 820 - S * 560 + UP * 480, UP * 320, 104, UP),
}
PARTS = {"nucleus": "Band", "membrane": "Orchestra", "cytoplasm": ("Fanfare", "streams"), "sky": "Bigwheel"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lyrebird", "Charge", 4), ("Amblyrhynchus", "Space", 4), ("Murex", "Mass", 4), ("SpinyLobster", "Time", 4), ("FanWorm", "Mass", 4))]
HIVES = []
