"""Three thousand reindeer all going round and round in one enormous circle, and the small ones are in the middle.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thesmallonesinthemiddle"
SEED = 4243
NAME = "The Small Ones Are in the Middle"
DESCRIPTION = "Three thousand reindeer all going round and round in one enormous circle, and the small ones are in the middle. It is what they do when they are worried. If you want to catch one you have to say which one, and it is never where it was. The big ones go round on the outside and nobody can see where it starts. From the top it looks like the bath going out. In a minute somebody is going to open the gate."
ORIGIN = {
    "maker": "a wolf, or somebody who might have been one",
    "today": "snow",
    "needs": "somebody to say which one",
}
G0 = 456.0
H = W.frame([0.95, 0.10, 0.26], [0.05, 0.94, 0.32])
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


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 2 + min(1.0, max(0.0, (q - 1.45) / 0.3)) * (22 + 20 * math.sin(6 * d @ F + 4 * d @ S))


def deer(w, c, d, f, k, hue, n, horns=True):
    s = np.cross(d, f)
    w.part = "deer"
    w.plate(c + (d * 48 - f * 13) * k, d, f, (25 * k, 29 * k, 37 * k), hue)
    w.plate(c + (d * 50 + f * 21) * k, d, f, (24 * k, 31 * k, 27 * k), hue)
    w.plate(c + (d * 62 + f * 44) * k, W.unit(d + f * 0.2 - d * 0.5), W.unit(f + d * 0.35), (15 * k, 18 * k, 31 * k), W.BLUE)
    w.plate(c + (d * 66 + f * 66) * k, W.unit(d + f * 0.35), W.unit(f - d * 0.35), (13 * k, 13 * k, 26 * k), hue)
    a = 0.8 * math.sin(1.9 * n)
    for x, g in ((-24, a), (24, -a)):
        v = W.unit(-d + f * g)
        w.plate(c + (d * 32 + f * x) * k + v * 15 * k, f, v, (19 * k, 9 * k, 33 * k), hue)
    if horns:
        w.part = "antler"
        for m in (-1, 1):
            p = c + (d * 76 + f * 56 + s * m * 6) * k
            q = p + (d * 20 - f * 20 + s * m * 15) * k
            e = q + (d * 24 + f * 12 + s * m * 7) * k
            stick(w, p, q, 6 * k, 6 * k, A)
            stick(w, q, e, 6 * k, 6 * k, A)


def circle(w):
    # it is one line, if you had time
    n = 0
    t, r = 0.0, 74.0
    while r < 545:
        a = t
        d = spot(a, r / R)
        e = spot(a + 0.02, (r + 0.02 * 9.5) / R)
        f = turned(d, e - d)
        k = min(1.12, 0.44 + (r - 74) / 330 * 0.62)
        small = r < 250
        if not (r > 500 and 0.2 < a % math.tau < 0.75):
            deer(w, d * (rise(d) + 4), d, f, k, C if small else B, n, not small)
        n += 1
        step = 128 * k / (R * math.sin(r / R))
        t += step
        r += step * (68 if small else 88) / math.tau
    d = spot(2.0, 0.045)                                          # that one. No, that one
    for i, (a, x) in enumerate(((0.3, 0.035), (2.6, 0.05), (4.5, 0.05))):
        d = spot(a, x)
        person(w, d * (R + 6), d, turned(d, F * math.cos(a) + S * math.sin(a)), A, C, (2.6, 0.5) if i else (1.6, 2.7), 1.0)
    w.part = "rope"
    d0, f0 = spot(0.3, 0.035), F * math.cos(0.3) + S * math.sin(0.3)
    last = d0 * (R + 118)
    for j in range(1, 12):
        g = j / 11
        p = spot(0.3 + 0.35 * g, 0.035 + 0.36 * g) * (R + 120 + 96 * math.sin(math.pi * g) - 20 * g)
        stick(w, last, p, 6, 6, W.BLUE, 1.0)
        last = p
    p = spot(0.65, 0.40)
    hoop(w, p * (R + 100), W.unit(p + F * 0.3), turned(p, S), 26, 9, 18, 6, (W.BLUE,))


def fence(w):
    # and in a minute
    n = 58
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        gate = 0.24 < a < 0.70
        if gate:
            continue
        d = spot(a, 1.31)
        f = turned(d, -F * math.sin(a) + S * math.cos(a))
        size = math.tau * R * math.sin(1.31) / n
        w.part = "fence"
        for h in range(3):
            w.plate(d * (R + 24 + 26 * h), np.cross(d, f), f, (15, 7, size * 0.95), W.BLUE if h != 1 else A)
        if i % 2 == 0:
            w.plate(d * (R + 48) - np.cross(d, f) * 12, f, d, (11, 11, 104), A)
    for m, a in ((-1, 0.24), (1, 0.70)):                          # it goes in here
        for j in range(9):
            d = spot(a + m * 0.055 * j, 1.35 + 0.085 * j)
            e = spot(a + m * 0.055 * (j + 1), 1.35 + 0.085 * (j + 1))
            f = turned(d, e - d)
            w.part = "fence"
            for h in range(3):
                w.plate(d * (rise(d) + 24 + 26 * h), np.cross(d, f), f, (15, 7, 40), W.BLUE if h != 1 else A)
        d = spot(a + m * 0.20, 1.24)
        person(w, d * (R + 5), d, turned(d, UP), A, B, (1.5, 1.5) if m > 0 else (2.6, 0.5), 1.0)
    for i in range(17):                                           # everybody's cousin
        a = 0.95 + 5.0 * i / 16
        d = spot(a, 1.43)
        person(w, d * (rise(d) + 4), d, turned(d, UP), (A, C, W.BLUE)[i % 3], (C, A, C)[i % 3], (0.4, 2.5) if i % 4 == 0 else (0.4, 0.5), (0.95, 0.62)[i % 3 == 2])


def camp(w):
    n = 0
    for i in range(34):
        z = -0.20 - 0.78 * (i + 0.5) / 34
        a = 2.399963 * i + 0.4
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        f = turned(d, UP + S * 0.3)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if i % 3 == 0:                                            # with the poles sticking out of the top
            w.part = "tent"
            for j in range(9):
                g = math.tau * (j + 0.5) / 9
                if j == 0:
                    continue
                o = f * math.cos(g) + s * math.sin(g)
                v = W.unit(d * 1.5 - o)
                for h in range(3):
                    x = 0.17 + 0.29 * h
                    w.plate(c + o * 62 * (1 - x) + d * 104 * x, np.cross(v, np.cross(d, o)), v, (44 * (1 - x) * 0.95, 8, 34), C if (j + h) % 2 else W.BLUE)
            w.part = "pole"
            for j in range(3):
                g = math.tau * j / 3
                o = f * math.cos(g) + s * math.sin(g)
                stick(w, c + d * 100 - o * 3, c + d * 138 + o * 20, 6, 6, B)
            w.part = "smoke"
            for j in range(5):
                w.plate(c + d * (156 + 30 * j) + f * 9 * j * math.sin(j + i) + s * 5 * j, W.unit(d + f * 0.4 * math.sin(2 * j)), turned(d, f * math.cos(j) + s * math.sin(j)), (24 + 5 * j, 8, 24 + 5 * j), W.BLUE)
        elif i % 3 == 1:
            w.part = "sledge"
            for m in (-1, 1):
                w.plate(c + s * m * 19 + d * 9, d, f, (7, 8, 96), A)
                w.plate(c + s * m * 19 + f * 54 + d * 18, W.unit(d - f * 0.9), W.unit(f + d * 0.9), (7, 7, 25), A)
            for j in range(3):
                w.plate(c + f * (j - 1) * 28 + d * 24, d, f, (44, 17, 25), (C, B, C)[j])
            deer(w, W.unit(c + f * 128) * (rise(W.unit(c + f * 128)) + 4), W.unit(c + f * 128), turned(W.unit(c + f * 128), f), 0.95, B, i)
        else:
            deer(w, c + d * 2, d, turned(d, s + f * math.sin(i)), 0.95, B, i)


def snow(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 1.25:
            a = math.atan2(d @ S, d @ F)
            k = (q * R / 88 - a / math.tau) % 1.0
            return ("track", W.BLUE, False, 0)
        return ("snow", C if (i + 2 * h) % 7 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 1.45, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    circle(w)
    fence(w)
    camp(w)
    snow(w)
    core(w)
    air.fill(w, "sledge", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="flake")
    land.first(w, "man", "rope", "antler", "deer", "fence", "pole", "sledge", "tent", "smoke", "track", "snow", "core")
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
    "whole": look(F * 460 + S * 420 + UP * 920, UP * 480, 104, UP),
    "above": look(UP * 1070 + F * 60, UP * 470, 104, F),
    "among": look(spot(2.6, 0.80) * (R + 92), spot(3.15, 0.74) * (R + 60), 104, spot(2.8, 0.8)),
    "middle": look(spot(4.2, 0.62) * (R + 210), UP * (R + 40), 104, UP),
    "gate": look(spot(0.47, 1.75) * (R + 170), spot(0.47, 1.0) * (R + 60), 104, spot(0.47, 1.3)),
    "far": look(-F * 860 + S * 480 - UP * 260, -UP * 60, 104, UP),
}
PARTS = {"nucleus": "Antlers", "membrane": "Stags", "cytoplasm": ("Tracks", "streams"), "sky": "Bounceandagain"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Coneflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tadpole", "Charge", 4), ("Apalone", "Mass", 4), ("Symphysodon", "Time", 4), ("Dytiscus", "Space", 4), ("Catfish", "Mass", 4))]
HIVES = []
