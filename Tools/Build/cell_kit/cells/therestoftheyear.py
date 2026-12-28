"""Firemen in a cold street doing handstands on the tops of bamboo ladders, which other firemen are holding up with hooks.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "therestoftheyear"
SEED = 4296
NAME = "The Rest of the Year They Put Out Fires"
DESCRIPTION = "It is the first week of January and there is a great crowd. Eleven of them stand in a ring with hooks on long poles and hold one ladder straight up, with nothing for it to lean on, and a twelfth goes up it like a cat. At the top it is as high as a roof. Then hands off, feet up, and out flat like a flag with only a stomach on the end of a pole. It used to be how you saw where the smoke was. Fly down the street between the ladders, up the tallest one to the person on top, and through the arches of water at the end"
ORIGIN = {
    "maker": "firemen, who are not at work today",
    "today": "bamboo, hooks, and a good breakfast",
    "needs": "somebody at the top who is not thinking about it",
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


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def rise(d):
    return R + 4 + 12 * smooth(0.27, 0.31, abs(d @ S)) + 9 * math.sin(6 * d @ F + 5 * d @ S) * smooth(0.5, 0.8, abs(d @ S))


LADDERS = [(0.0, 330, 1.5, 0), (0.62, 215, 1.0, 1), (-0.62, 215, 1.0, 2), (1.35, 240, 1.0, 3), (-1.35, 240, 1.0, 0), (2.1, 215, 1.0, 1), (-2.1, 215, 1.0, 2), (2.85, 240, 1.0, 3)]


def ladder(w, t0, high, k, pose):
    d, f, s = axes(0, 0, t0)
    c = d * (R + 8)
    u = W.unit(d + s * 0.05 + f * 0.03)
    n = int(high / 42)
    w.part = "pole"
    for g in (-1, 1):
        for h in range(n):
            w.plate(c + s * 19 * k * g + u * (high * (h + 0.5) / n), f, u, (11 * k, 11 * k, high / n * 0.94), A)
    w.part = "rung"
    for h in range(2 * n - 1):
        w.plate(c + u * (high * (h + 0.8) / (2 * n)), f, s, (7 * k, 6 * k, 30 * k), A)
    top = c + u * (high + 6)
    kk = 1.05 * k                                                 # hands off, feet up
    if pose == 0:
        person(w, top + u * 104 * kk, -u, f, C, B, (2.2, 0.2), kk)
    elif pose == 1:
        person(w, top - f * 44 * kk + d * 8, f, d, C, B, (1.57, 1.57), kk)
    elif pose == 2:
        v = W.unit(s + d * 0.35)
        person(w, top - v * 14 * kk, v, d, C, B, (2.7, 2.7), kk)
    else:
        person(w, top, u, f, C, B, (1.57, 1.57), kk)
    m = 11 if k > 1.2 else 8
    for i in range(m):                                            # nobody down here is looking anywhere else
        a = math.tau * (i + 0.5) / m
        o = f * math.cos(a) + s * math.sin(a)
        p = c + o * (88 + 14 * k) * 1.0
        person(w, p, d, -o, C, W.BLUE, (2.3, 1.7), 0.95)
        w.part = "hook"
        a0, a1 = p + d * 66 - o * 12, c + u * (118 + 14 * (i % 3)) * (1.25 if k > 1.2 else 1.0) + o * 25 * k
        stick(w, a0, a1, 6, 6, B)
    p = c + f * 176 + s * 40                                      # this goes in front, and it spins
    person(w, p, d, f, C, W.BLUE, (2.5, 2.5), 1.0)
    w.part = "mop"
    stick(w, p + d * 60 + f * 14, p + d * 150 + f * 14, 7, 7, B)
    for i in range(8):
        a = math.tau * i / 8
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(p + f * 14 + d * 148 + o * 20, W.unit(o + d * 0.3), d, (13, 5, 50), W.BLUE)
    w.plate(p + f * 14 + d * 184, d, f, (30, 16, 30), B)


def ladders(w):
    for t0, h, k, pose in LADDERS:
        ladder(w, t0, h, k, pose)


def pumps(w):
    for t0 in (0.32, -0.32, 1.0, -1.0, 1.75, -1.75):
        d, f, s = axes(0, 0, t0)
        for g in (-1, 1):
            p = at(0, 104 * g, 8, t0)
            e, f2, s2 = axes(0, 104 * g, t0)
            w.part = "pump"
            w.plate(p + e * 26, e, f2, (40, 32, 52), B)
            for q in (-1, 1):
                hoop(w, p + e * 18 + f2 * 34 * q, s2, e, 17, 8, 8, 7, (C,))
            stick(w, p + e * 45, p + e * 78, 9, 9, C)
            n = 9
            w.part = "water"
            for j in range(n - 1):                                # right over the street and into the other one
                if g > 0:
                    break
                y0, y1 = (j / (n - 1)) * 2 - 1, ((j + 1) / (n - 1)) * 2 - 1
                a, b = at(0, 88 * y0, 236 - 150 * y0 * y0, t0), at(0, 88 * y1, 236 - 150 * y1 * y1, t0)
                w.plate((a + b) / 2, W.unit(np.cross(b - a, f)), W.unit(b - a), (15, 9, float(np.linalg.norm(b - a)) * 0.93), A)
            for q in range(5):
                w.plate(at(0, g * (70 + 7 * q), 40 + 0 * q, t0) + f2 * (20 + 13 * q) + e * (110 + 8 * math.sin(3 * q)), e, f2, (8, 8, 11), A)


def crowd(w):
    n = 0
    for i in range(116):
        t = math.tau * i / 116
        for g in (-1, 1):
            for row in range(2):
                if (i + row) % 2 or (row and i % 5 == 0):
                    continue
                n += 1
                z = g * (158 + 34 * row)
                d, f, s = axes(0, z, t)
                person(w, d * (rise(d) + 3), d, -s * g, (W.BLUE, B, A, W.BLUE)[n % 4], (B, W.BLUE, B)[n % 3], (2.5, 0.5) if n % 4 == 0 else (2.1, 2.1) if n % 4 == 1 else (0.4, 0.4), 0.86 if n % 5 else 0.55)
    for i in range(44):
        t = math.tau * (i + 0.5) / 44
        for g in (-1, 1):
            d, f, s = axes(0, g * 272, t)
            home(w, d, -s * g, W.BLUE if (i + g) % 3 else B, B if (i + g) % 3 else W.BLUE, 0.80, 2, C)
            if i % 2 == 0:
                w.part = "lantern"
                e, f2, s2 = axes(0, g * 224, t)
                hoop(w, e * (rise(e) + 92), e, f2, 9, 6, 27, 6, (C,))


def town(w):
    def paint(d, i, h):
        y = abs(d @ S)
        if y < 0.29:
            return ("street", W.BLUE, False, 0)
        if y < 0.62:
            return ("yard", C if (i + h) % 2 else W.BLUE, False, 0)
        return ("yard", A if (i + 2 * h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint)
    made = []
    k = 0
    for i in range(200):
        z = 1 - 2 * (i + 0.5) / 200
        a = 2.399963 * i
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        if abs(d @ S) < 0.72 or any(d @ e > 0.95 for e in made):
            continue
        made.append(d)
        k += 1
        home(w, d, turned(d, F + UP * math.sin(k)), (W.BLUE, B)[k % 2], C, 0.9, 1)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ladders(w)
    pumps(w)
    crowd(w)
    town(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "hat", "head", "arm", "man", "rung", "pole", "hook", "mop", "water", "lantern", "pump", "window", "house", "roof", "street", "yard", "core")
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
    "whole": look(F * 520 + S * 640 + UP * 1080, UP * 560, 104, UP),
    "street": look(at(-250, 96, 210), at(20, 0, 210), 104, UP),
    "top": look(at(-170, 110, 520), at(60, 0, 330), 104, UP),
    "arch": look(at(-60, 0, 150, 0.32), at(160, 0, 150, 0.32), 104, at(0, 0, 0, 0.32)),
    "up": look(at(60, 60, 40), at(-6, 0, 330), 104, F),
    "far": look(-F * 860 - S * 520 + UP * 640, UP * 280, 104, UP),
}
PARTS = {"nucleus": "Paperlamps", "membrane": "Snakesladders", "cytoplasm": ("Splashing", "layers"), "sky": "Pagodas"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Smilodon", "Mass", 2), ("MuskOx", "Space", 2), ("Corgi", "Time", 4), ("Saiga", "Charge", 4), ("Starling", "Charge", 5))]
HIVES = []
