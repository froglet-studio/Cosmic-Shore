"""A wooden ship on a long arm at a fair, swinging right over the top with everybody in it hanging by their knees.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theboatgoesupside"
SEED = 4309
NAME = "Keep Your Hat On and Your Mouth Shut"
DESCRIPTION = "It is a pirate ship, it has forty people in it, and it hangs from an arm as long as a street. First it only goes up a bit and everybody says that it is not so bad. Then it goes up a bit more. Then it stops, straight up, with the whole ship upside down over the hot dogs, and it thinks. This is when all the money falls out of the pockets, and there are small boys underneath who know that. Fly up with the ship, hang there for a moment beside the front row, and then come down through the rain of pennies and shoes"
ORIGIN = {
    "maker": "a fair that comes in September",
    "today": "one ship, one long arm, and a motor",
    "needs": "a pocket with something in it",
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
    return R + 5 + 6 * math.sin(7 * d @ F + 5 * d @ S)


def ship(w, t0, piv, L, turn_, k, hue, n):
    d, f, s = axes(0, 0, t0)
    o = d * (R + piv)

    def on(phi, z, h):
        g = turn_ + phi
        v = -d * math.cos(g) + f * math.sin(g)
        return o + v * (L - h) + s * z, v, d * math.sin(g) + f * math.cos(g)
    m = 11
    for j in range(m):
        x = j - (m - 1) / 2
        phi = x * 0.118
        e = (abs(x) / 6.2) ** 2.4
        p, v, t = on(phi, 0, 0)
        for g in (-1, 1):
            for h in range(2):
                b = (30 + 13 * h) * (1 - e) + 5
                q, v, t = on(phi, g * b, 14 + 29 * h + 24 * e)
                w.part = "hull"
                w.plate(q, W.unit(s * g + v * 0.4), W.unit(t - s * g * 0.12 * x * (abs(x) > 2)), (28, 10, 0.118 * L * 0.96), hue if h else W.BLUE)
        q, v, t = on(phi, 0, 6 + 24 * e)
        w.part = "keel"
        w.plate(q, v, t, (max(12, 52 * (1 - e)), 9, 0.118 * L * 0.96), hue)
        if abs(x) < 5:                                            # everybody has let go of something
            q, v, t = on(phi, 0, 30)
            w.part = "seat"
            w.plate(q - t * 9, t, s, (24, 6, 64 * (1 - e)), W.BLUE)
            for z in (-22, 0, 22):
                if abs(z) > 34 * (1 - e):
                    continue
                q, v, t = on(phi, z, 22)
                person(w, q, -v, t if x < 0 else -t, ((A, C, B)[(j + z // 22) % 3]), (W.BLUE, C, A)[(2 * j + z // 22) % 3], (2.9, 2.7) if (j + z) % 3 else (2.9, 0.4), 0.58)
    for g in (-1, 1):                                             # the front, with somebody on it
        q, v, t = on(g * 0.72, 0, 74)
        w.part = "prow"
        w.plate(q, s, W.unit(-v + t * g * 0.7), (24, 20, 70), C)
        w.plate(q - v * 34 + t * g * 26, s, t, (22, 21, 40), C)
    w.part = "arm_"
    for g in (-1, 1):
        for y in (-1, 1):
            q, v, t = on(0.30 * y, g * 40, 34)
            top = o + s * g * 34
            for h in range(4):
                a, b = top + (q - top) * h / 4, top + (q - top) * (h + 1) / 4
                w.plate((a + b) / 2, s, W.unit(b - a), (13, 10, float(np.linalg.norm(b - a)) * 0.95), C if h % 2 else W.BLUE)
    w.part = "leg"
    for g in (-1, 1):
        for y in (-1, 1):
            a = d * (R + 6) + s * g * 108 + f * y * 150
            b = o + s * g * 66
            for h in range(6):
                p0, p1 = a + (b - a) * h / 6, a + (b - a) * (h + 1) / 6
                w.plate((p0 + p1) / 2, s, W.unit(p1 - p0), (19, 19, float(np.linalg.norm(p1 - p0)) * 0.95), hue if h % 2 else C)
        w.part = "hub"
        hoop(w, o + s * g * 66, s, d, 28, 10, 22, 10, (C, W.BLUE))
        w.part = "leg"


def ships(w):
    ship(w, 0.0, 330, 232, math.pi - 0.10, 1.0, B, 0)
    ship(w, 1.62, 285, 215, 1.05, 1.0, A, 1)                      # not so bad
    ship(w, -1.62, 285, 215, -2.0, 1.0, B, 2)                     # a bit more
    d, f, s = axes(0, 0, 0)
    for i in range(110):                                          # it thinks
        a = 2.399963 * i
        r = 13 * math.sqrt(i + 0.5)
        y = 470 - 430 * ((i * 0.618034) % 1.0)
        p = d * (R + y) + f * r * math.cos(a) * 0.9 + s * r * math.sin(a) * 0.55
        if abs(y - 330) < 46 and abs(p @ s) < 90:
            continue
        v = W.unit(d * math.sin(i) + f * math.cos(2 * i) + s * math.sin(3 * i))
        if i % 9 == 0:
            w.part = "shoe"
            t = W.unit(np.cross(v, d + f * 0.1))
            w.plate(p, v, t, (13, 9, 32), A)
            w.plate(p + v * 11 - t * 10, v, t, (13, 13, 13), A)
        elif i % 13 == 1:
            w.part = "hat"
            hoop(w, p, v, turned(v, d), 11, 6, 15, 5, (B,))
        else:
            w.part = "penny"
            w.plate(p, v, W.unit(np.cross(v, f + d * 0.3)), (12, 4, 12), C)


def fair(w):
    n = 0
    for i in range(150):
        t = math.tau * i / 150
        for g in (-1, 1):
            z = g * (178 + 30 * ((i * 0.618) % 1))
            if i % 2 == (g > 0) or i % 9 == 0:
                continue
            n += 1
            d, f, s = axes(0, z, t)
            person(w, d * (rise(d) + 3), d, -s * g if n % 3 else f, (W.BLUE, C, A, B)[n % 4], (B, W.BLUE, C)[n % 3], (2.4, 0.4) if n % 3 else (1.3, 1.3), 0.86 if n % 5 else 0.55)
    for i in range(9):                                            # who know about that
        a = math.tau * i / 9
        d = W.unit(UP * R + F * 84 * math.cos(a) + S * 60 * math.sin(a))
        person(w, d * (rise(d) + 3), W.unit(d + F * 0.3 * math.cos(a)), turned(d, UP * 0 - F * math.cos(a) - S * math.sin(a)), C if i % 2 else A, B, (2.0, 2.0), 0.55)
    made = []
    k = 0
    for i in range(420):
        z = 1 - 2 * (i + 0.5) / 420
        a = 2.399963 * i
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        if abs(z) < 0.52 or any(d @ e > 0.955 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, -S * math.copysign(1, z))
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        if k % 6 == 2:                                            # you go down it on a mat
            w.part = "slide"
            for h in range(6):
                hoop(w, c + d * (18 + 34 * h), d, f, 30 - 3 * h, 7, 33, 9, (C,) if h % 2 else (W.BLUE,))
            hoop(w, c + d * 228, d, f, 14, 7, 34, 8, (B,), 0.9)
            for h in range(22):
                g = 0.62 * h
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + d * (14 + 8.2 * h) + o * (54 - 0.9 * h), W.unit(d - o * 0.3), np.cross(d, o), (25, 6, 31), A)
        elif k % 2:
            hue = (C, B, A)[k % 3]
            w.part = "stall"
            for g in (-1, 1):
                for y in (-1, 1):
                    stick(w, c + f * 24 * g + s * 42 * y, c + f * 24 * g + s * 42 * y + d * 72, 7, 7, W.BLUE)
            w.plate(c + f * 26 + d * 24, f, s, (38, 7, 90), hue)
            for j in range(5):
                for g in (-1, 1):
                    w.plate(c + s * (20 * j - 40) + f * 17 * g + d * 86, W.unit(d + f * g * 0.6), f, (19, 6, 42), hue if j % 2 == 0 else W.BLUE)
            person(w, c - f * 4, d, f, W.BLUE, hue, (1.4, 1.4), 0.9)
        else:
            hue = (B, C, A)[k % 3]
            w.part = "tent"
            for j in range(8):
                g = math.tau * j / 8
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + o * 44 + d * 28, o, d, (32, 7, 54), hue if j % 2 else W.BLUE)
                w.plate(c + o * 27 + d * 76, W.unit(o + d * 0.9), np.cross(d, o), (54, 7, 22), W.BLUE if j % 2 else hue)
            stick(w, c + d * 96, c + d * 136, 6, 6, C)


def field(w):
    def paint(d, i, h):
        z = abs(d @ S)
        return ("grass", C if z < 0.24 and (i + h) % 2 else W.BLUE if z < 0.42 else A if (i + 2 * h) % 3 else B, z > 0.5 and (i + h) % 3 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ships(w)
    fair(w)
    field(w)
    core(w)
    air.fill(w, "pumpkin", "flags", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "head", "arm", "man", "penny", "shoe", "seat", "prow", "keel", "hull", "hub", "arm_", "leg", "slide", "stall", "tent", "grass", "core")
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
    "whole": look(F * 560 + S * 780 + UP * 960, UP * 620, 104, UP),
    "over": look(at(190, 230, 470), at(0, 0, 470), 104, UP),
    "pennies": look(at(40, 120, 60), at(-6, 0, 420), 104, F),
    "front": look(at(-240, 60, 560), at(30, 0, 480), 104, UP),
    "second": look(at(-260, 220, 230, 1.62), at(120, 0, 200, 1.62), 104, at(0, 0, 0, 1.62)),
    "far": look(-F * 860 + S * 760 + UP * 660, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Swings", "membrane": "Circusparade", "cytoplasm": ("Fairground", "clumps"), "sky": "Switchback"}
FLORA = [
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Charge", 4), ("Chiton", "Space", 4), ("CombJelly", "Time", 4), ("Flyingfish", "Charge", 5), ("Uca", "Mass", 4))]
HIVES = []
