"""A valley of striped rock that goes up and down and round like the sea, and has not moved for a very long time.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodytoldtherock"
SEED = 4197
NAME = "Nobody Has Told the Rock That It Is Not Water"
DESCRIPTION = "It was sand. The wind made it into dunes, and then more dunes, on top of the other ones, and then something sat on them for a hundred and ninety million years. So it is stone now, but it still thinks that it is going somewhere. It comes down one side in stripes, red and yellow and white, and goes under itself, and up the other side, and curls over at the top. You could surf on it if you had the time. Only sixty four people are allowed in every day, and they pull the names out of a drum, and there is a man who has been trying since he had hair. The ones who get in do not say anything. They take off their boots. Go down with the stripes, along the bottom, and up the far wall as far as the curl."
ORIGIN = {
    "maker": "dunes on top of dunes, and then a lid",
    "today": "stone that still thinks that it is going somewhere",
    "needs": "one of the sixty four tickets",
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


LAY = W.unit(UP * 0.55 + F * 0.80 + S * 0.25)                      # which way up it was when it was sand
STEP = 0.066
BIG = land.noise(SEED + 1, 3.4)
FINE = land.noise(SEED + 2, 6.5)


def up(d):
    """up and down, like the sea"""
    k = BIG(d) + 0.22 * FINE(d)
    return 92 + 78 * np.tanh(0.9 * k)


def rock(w):
    V, _ = land.ball()
    phase = np.arccos(np.clip(V @ LAY, -1, 1)) + 0.0042 * up(V)
    cols = (C, C, W.BLUE, C, B, W.BLUE, C, A, W.BLUE, B)
    for j in range(2, 60):
        for run in land.lines(phase - j * STEP, 0.0):
            if land.span(run) < 0.16:
                continue
            P0, G, L = land.even(run, max(3, round(land.span(run) * 545 / 52)))
            for k, (c, g, l) in enumerate(zip(P0, G, L)):
                s = np.cross(c, g)
                m = 0.03
                z = R + float(up(c))
                gs = float(up(W.unit(c + s * m)) - up(W.unit(c - s * m))) / (2 * m)
                gg = float(up(W.unit(c + g * m)) - up(W.unit(c - g * m))) / (2 * m)
                dp = abs(math.acos(max(-1.0, min(1.0, W.unit(c + s * m) @ LAY))) - math.acos(max(-1.0, min(1.0, W.unit(c - s * m) @ LAY))) + 0.0042 * gs * 2 * m) / (2 * m)
                wide = min(62.0, STEP / max(0.25, dp) * z * math.sqrt(1 + (gs / z) ** 2) * 0.95)
                n = W.unit(c - s * gs / z - g * gg / z)
                a = W.unit(g - n * (g @ n))
                w.part = "rock"
                w.plate(c * z, n, a, (max(9.0, wide), 12, l * z * math.sqrt(1 + (gg / z) ** 2) * 0.95), cols[j % 10])
                if (k * 5 + j * 3) % 17 == 0:
                    w.sow(c * (z + 9), c, (W.BED, W.CLIMB, W.LEDGE)[k % 3])


def curls(w):
    """up the far wall, and over at the top"""
    for n, (a0, r0, turn, size) in enumerate(((0.4, 0.42, 0.9, 150), (2.6, 0.95, -0.6, 128), (4.5, 0.75, 0.2, 140), (1.2, 2.0, 1.4, 145), (5.4, 2.3, -1.0, 125), (3.4, 2.55, 0.5, 135))):
        o = spot(a0, r0)
        g = turned(o, F * math.cos(turn) + S * math.sin(turn) + UP * 0.3)
        q = np.cross(o, g)
        for i in range(21):
            t = (i - 10) / 10
            d = W.unit(o + g * 0.46 * t + q * 0.10 * math.sin(2.0 * t))
            v = turned(d, g)
            s = np.cross(d, v)
            z = R + float(up(d)) - 6
            k = size * (1 - 0.72 * t * t)
            for j in range(13):
                x = -0.35 + 0.262 * j + 0.05 * math.sin(3 * t)     # round, from under your feet to over your head
                if j > 9 and k < size * 0.5:
                    continue
                c = d * (z + k) + (s * math.sin(x) - d * math.cos(x)) * k
                m = s * math.sin(x) - d * math.cos(x)
                if c @ d < z - 14:
                    continue
                w.part = "curl"
                w.plate(c, W.unit(m + v * 0.5 * t), v, (k * 0.262 * 0.96, 13, 0.046 * (z + k * 0.7) * 0.95), (C, W.BLUE, C, B, W.BLUE, A, C, B, W.BLUE, C, A, W.BLUE, C)[j])


def lucky(w):
    """they do not say anything"""
    for i in range(15):
        d = spot(0.4 + 0.42 * i, 0.25 + 0.155 * i)
        f = turned(d, spot(0.4 + 0.42 * i + 0.4, 0.25 + 0.155 * i) - d)
        c = d * (R + float(up(d)) + 9)
        person(w, c, d, f, (A, B, W.BLUE)[i % 3], A, ((0.3, 0.3), (0.3, 2.5), (1.2, 1.2))[i % 3], 0.62)
        if i % 2:                                                 # they take off their boots
            for m in (-1, 1):
                w.part = "man"
                w.plate(c - f * 34 + np.cross(d, f) * m * 8 + d * 7, d, f, (10, 14, 22), B)
    for k in range(26):                                           # some very small trees
        z = 1 - 2 * ((k * 0.7549 + 0.2) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        c = d * (R + float(up(d)) + 6)
        f = turned(d, F if abs(d @ F) < 0.8 else S)
        w.part = "tree"
        w.plate(c + d * 13 + f * 4, f, W.unit(d + f * 0.4), (8, 8, 28), B)
        for h in range(3):
            g = 2.1 * h + k
            hoop(w, c + d * (34 + 12 * h) + f * (10 + 15 * math.cos(g)) + np.cross(d, f) * 15 * math.sin(g), d, f, 11, 5, 15, 5, (A,), 0.5)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lucky(w)
    curls(w)
    rock(w)
    core(w)
    air.fill(w, "boot", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="hat")
    land.first(w, "man", "tree", "curl", "rock", "core")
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
    "whole": look(F * 640 + S * 560 + UP * 760, UP * 420, 104, UP),
    "curl": look(spot(-0.9, 0.62) * 740, spot(0.4, 0.42) * 690, 104, UP),
    "under": look(spot(2.75, 0.72) * 720, spot(2.6, 1.0) * 680, 104, UP),
    "along": look(spot(4.1, 0.55) * 730, spot(4.7, 1.0) * 660, 104, UP),
    "top": look(UP * 1040 + S * 60, UP * 400, 104, F),
    "far": look(-F * 860 - S * 560 + UP * 460, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Meander", "membrane": "Cactusrow", "cytoplasm": ("Waiting", "streams"), "sky": "Highplace"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Geococcyx", "Charge", 4), ("Orycteropus", "Time", 4), ("Watusi", "Space", 2), ("Upupa", "Mass", 4), ("Solifuge", "Mass", 4))]
HIVES = []
