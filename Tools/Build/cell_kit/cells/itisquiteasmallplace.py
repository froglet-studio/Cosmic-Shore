"""The deck of a ship that aeroplanes land on, with one of them about to try.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisquiteasmallplace"
SEED = 4221
NAME = "It Looked Bigger on the Map"
DESCRIPTION = "The deck of a ship that aeroplanes land on, with one of them about to try. There are four wires, and a hook, and he has got to catch one. People in yellow shirts wave things and people in purple shirts have the petrol. Nobody in a green shirt is allowed to say. The runway is going up and down. It is also going away from him, at thirty miles an hour."
ORIGIN = {
    "maker": "somebody who wanted a runway, and had only got a sea",
    "today": "four wires and a hook",
    "needs": "one more go",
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


DECK = 104.0


def rise(d):
    return R - 6 + 17 * math.sin(9 * d @ F + 3 * d @ S) + 8 * math.sin(11 * d @ S - 4 * d @ UP)


def plane(w, c, f, u, k, hue, trim, hook=0, folded=0):
    # one careful owner
    s = np.cross(u, f)

    def at(x, z, y):
        return c + (f * x + s * z + u * y) * k
    w.part = "plane"
    for i in range(7):
        r = (6, 11, 14, 15, 15, 13, 10)[i]
        hoop(w, at(74 - 25 * i, 0, 0), f, u, r * k, 5, 24 * k, 6 * k, (hue, hue, W.BLUE) if i in (2,) else (hue,), 0.0, 0.5 * (i % 2))
    w.plate(at(48, 0, 15), W.unit(u + f * 0.3), f, (13 * k, 9 * k, 34 * k), W.BLUE)
    for m in (-1, 1):
        for j in range(1 if folded else 3):
            w.plate(at(4 - 15 * j, m * (27 + 24 * j), 1), u, W.unit(s * m - f * 0.55), ((60 - 14 * j) * k, 6 * k, 26 * k), hue if j < 2 else trim)
        if folded:
            w.plate(at(-10, m * 41, 22), s, f, (42 * k, 6 * k, 44 * k), trim)
        w.plate(at(-74, m * 21, 1), u, W.unit(s * m - f * 0.5), (24 * k, 5 * k, 28 * k), trim)
        w.plate(at(-64, m * 11, 26), W.unit(s * m + u * 0.3), W.unit(u - f * 0.45), (28 * k, 5 * k, 38 * k), trim)
        w.plate(at(-88, m * 6, 0), f, u, (10 * k, 7 * k, 15 * k), C if hue != C else A)
    for x, z in ((54, 0), (-22, 18), (-22, -18)):
        stick(w, at(x, z, -10), at(x, z, -27), 5 * k, 5 * k, W.BLUE)
        w.plate(at(x, z, -31), s, f, (12 * k, 7 * k, 12 * k), trim)
    if hook:
        stick(w, at(-66, 0, -12), at(-104, 0, -48), 6 * k, 6 * k, A)
        w.plate(at(-108, 0, -51), f, u, (13 * k, 6 * k, 8 * k), A)


def ship(w):
    w.part = "deck"
    for i in range(22):
        x = -462 + 44 * i
        for j in range(7):
            z = (j - 3) * 43
            if i > 18 and abs(j - 3) > 21 - i + 1 or j == 0 and (i < 4 or i > 14):
                continue
            c = P(x, z, DECK)
            line = j == 3 and i % 2
            w.plate(c, UP, F, (41, 11, 42), C if line else W.BLUE)
    w.part = "hull"
    for i in range(21):
        x = -452 + 44 * i
        half = 118 - max(0, i - 14) ** 1.7 * 3.6 - (12 if i == 0 else 0)
        for h in range(5):
            y = DECK - 26 - 40 * h
            p = half * (1 - 0.085 * h)
            foot = math.sqrt(max(0.0, R * R - x * x - p * p)) - LEV
            if y < foot - 14 or p < 14:
                continue
            for m in (-1, 1):
                w.plate(P(x, m * p, y), W.unit(S * m - UP * 0.10 + F * (0.0 if i < 15 else 0.10 * (i - 14))), W.unit(F - S * m * (0.0 if i < 15 else 0.10 * (i - 14))), (38, 11, 42.5), W.BLUE if h == 1 and i % 3 == 0 else C)
    for h in range(4):
        for z in (-82, -41, 0, 41, 82):
            w.plate(P(-478, z, DECK - 26 - 40 * h), F, S, (38, 11, 39), C if (h + z // 41) % 2 else B)
    w.part = "wire"                                               # there are four of these
    for q in range(4):
        x = -330 + 50 * q
        for j in range(6):
            w.plate(P(x, (j - 2.5) * 41, DECK + 13 + 5 * (2.6 - abs(j - 2.5))), UP, S, (7, 7, 39), A)
        for m in (-1, 1):
            w.plate(P(x, m * 128, DECK + 12), UP, F, (13, 18, 17), A)
    w.part = "tower"
    for h in range(5):
        a, b = ((150, 50), (150, 50), (118, 46), (92, 42), (60, 36))[h]
        c = P(70, 126, DECK + 28 + 42 * h)
        for m in (-1, 1):
            for x in (-0.25, 0.25):
                w.plate(c + S * m * b / 2 + F * x * a, S, F, (40, 9, a / 2 * 0.96), (B, W.BLUE)[h % 2])
            w.plate(c + F * m * a / 2, F, S, (40, 9, b * 0.8), (W.BLUE, B)[h % 2])
        w.plate(c + UP * 21, UP, F, (b, 6, a), B)
    for h in range(5):
        w.plate(P(70, 126, DECK + 252 + 28 * h), S, UP, (12 - h, 12 - h, 27), W.BLUE)
    for q, (y, long) in enumerate(((288, 76), (330, 52))):
        for i in range(3):
            w.plate(P(70, 126, DECK + y) + W.unit(F + S * (q - 0.4)) * long * 0.36 * (i - 1), W.unit(S - F * (q - 0.4)), W.unit(F + S * (q - 0.4)), (22, 7, long * 0.34), A)


def crew(w):
    # everybody's shirt means something
    for i, (x, z, look, col, arms) in enumerate(((-400, 104, -F, A, (2.7, 2.7)), (-396, -110, -F, A, (2.5, 2.5)), (-120, 96, -F, C, (0.4, 1.3)), (-60, -98, -F, B, (0.4, 0.4)),
                                                (-20, 92, F, B, (0.5, 2.4)), (190, -92, F, A, (1.5, 2.7)), (214, 96, -S, C, (0.4, 0.5)), (318, 58, F, A, (0.2, 1.5)), (-210, 116, -S, C, (2.4, 0.5)), (150, 40, -F, B, (1.5, 1.5)))):
        person(w, P(x, z, DECK + 7), UP, W.unit(look), col, (C, B, A, W.BLUE)[i % 4], arms, 0.74)
        if i < 2:
            w.part = "bat"
            for m in (-1, 1):
                w.plate(P(x, z + m * 40, DECK + 112), F, UP, (26, 6, 26), C)


def planes(w):
    # not on Tuesdays
    c = P(-560, 0, DECK + 178)
    f = W.unit(F * 0.97 - UP * 0.20)
    plane(w, c, f, W.unit(UP * 0.97 + F * 0.20), 1.45, C, A, 1)
    for q, (x, z, a, hue, trim, fold) in enumerate(((250, -78, 0.5, C, B, 1), (330, -44, 0.5, A, B, 1), (168, -96, 0.5, C, A, 1), (380, 26, 0.05, C, W.BLUE, 0), (-100, -92, 0.4, A, C, 1))):
        plane(w, P(x, z, DECK + 40), W.unit(F * math.cos(a) + S * math.sin(a)), UP, 0.82, hue, trim, 0, fold)
    for i, (t, z) in enumerate(((-1.75, 90), (-2.05, -60), (-2.35, 60))):  # and these are all waiting
        d = W.unit(run(t, z))
        g = W.unit(run(t + 0.02, z) - run(t, z))
        plane(w, d * (R + 210 + 26 * i), g, d, 1.15, (A, C, B)[i], (C, B, A)[i], 0)


def escorts(w):
    for q, (a, r) in enumerate(((1.5, 1.25), (-1.5, 1.35), (0.35, 1.65), (2.7, 1.75), (4.4, 2.3), (1.6, 2.35))):
        d = spot(a, r)
        f = turned(d, F * 1.0 + UP * 0.01)
        s = np.cross(d, f)
        c = d * (R + 4)
        w.part = "escort"
        for i in range(7):
            r2 = (22, 26, 27, 26, 22, 15, 7)[i]
            for m in (-1, 1):
                w.plate(c + f * (i - 3) * 37 + s * m * r2 + d * 14, W.unit(s * m - d * 0.3 + f * 0.12 * max(0, i - 3)), W.unit(f - s * m * 0.12 * max(0, i - 3)), (38, 8, 36), (B, C, C)[q % 3])
            w.plate(c + f * (i - 3) * 37 + d * 32, d, f, (r2 * 1.8, 7, 36), W.BLUE)
        for h in range(3):
            w.plate(c - f * 14 + d * (50 + 27 * h), d, f, (34 - 8 * h, 25, 72 - 20 * h), (C, B, A)[(q + h) % 3])
        stick(w, c - f * 14 + d * 118, c - f * 14 + d * 176, 7, 7, A)
        w.part = "foam"
        for j in range(5):
            for m in (-1, 1):
                e = W.unit(c - f * (150 + 34 * j) + s * m * (20 + 15 * j))
                w.plate(e * (rise(e) + 14), e, turned(e, f - s * m * 0.4), (13, 7, 31), A)
    w.part = "foam"
    for j in range(13):                                           # where it has been
        t = -1.12 - 0.085 * j
        for m in (-1, 0, 1):
            e = W.unit(run(t, m * (52 + 7 * j)))
            if m or j % 2:
                w.plate(e * (rise(e) + 14), e, turned(e, F * math.cos(t) - UP * math.sin(t)), (26, 7, 37), A if m else W.BLUE)


def sea(w):
    def paint(d, i, h):
        k = math.sin(9 * d @ F + 3 * d @ S) + 0.6 * math.sin(11 * d @ S - 4 * d @ UP)
        return ("sea", (A if k > 1.05 else B if k < -1.05 else W.BLUE), (i + 2 * h) % 4 == 0 and d @ UP < 0.5, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    planes(w)
    ship(w)
    crew(w)
    escorts(w)
    sea(w)
    core(w)
    air.fill(w, "plane", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "man", "bat", "plane", "wire", "tower", "deck", "hull", "escort", "foam", "sea", "core")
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
    "whole": look(-F * 620 + S * 700 + UP * 720, UP * 560, 104, UP),
    "landing": look(P(-700, -110, 330), P(-150, 0, 120), 104, UP),
    "deck": look(P(-250, -70, DECK + 60), P(-540, 0, DECK + 150), 104, UP),
    "tower": look(P(250, 150, DECK + 200), P(-300, 0, DECK + 60), 104, UP),
    "low": look(run(0.9, 260, 40), P(150, 0, DECK), 104, UP),
    "far": look(F * 860 - S * 520 + UP * 420, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Turbine", "membrane": "Itwasbyatree", "cytoplasm": ("Airshow", "streams"), "sky": "Mostofhim"}
FLORA = [
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lybia", "Time", 4), ("Aurelia", "Charge", 4), ("Mola", "Space", 2), ("FanWorm", "Mass", 4), ("Tridacna", "Space", 4))]
HIVES = []
