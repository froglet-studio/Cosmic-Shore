"""A drilling platform in a storm with a helicopter that is trying to land on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "bigpipes"
SEED = 3961
NAME = "It Is a Bit Breezy Out There"
DESCRIPTION = "An oil platform on four legs in high waves, with a derrick, a flame on a long arm and a helicopter coming in."
ORIGIN = {
    "maker": "something at the very bottom that somebody wanted",
    "today": "a town on four legs",
    "needs": "the wind to stop, only for a minute",
}
G0 = 456.0
H = W.frame([0.95, 0.24, -0.19], [-0.24, 0.95, 0.19])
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


HALF = 176.0


def rise(d):
    q = math.atan2(d @ Y, d @ X)
    a = math.acos(max(-1, min(1, float(d @ Z))))
    return 480 + 27 * math.sin(9 * a + 1.5 * math.sin(2 * q)) + 9 * math.sin(5 * q + 7 * a)


def legs(w):
    """All of that is standing on these."""
    for x in (-1, 1):
        for y in (-1, 1):
            c = X * x * 138 + Y * y * 138
            for h in range(9):
                z = 455 + 40 * (h + 0.5)
                for i in range(8):
                    a = math.tau * (i + 0.5) / 8
                    o = X * math.cos(a) + Y * math.sin(a)
                    w.part = "leg"
                    w.plate(c + o * 29 + Z * z, o, Z, (23, 9, 38), C if h % 2 else B)
    for k in range(4):
        a, b = [(X * p + Y * q) * 138 for p, q in (((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1)), ((1, -1), (1, 1)))[k]]
        v = W.unit(b - a)
        for z0, z1 in ((560, 660), (660, 760)):
            w.part = "brace"
            bar(w, a + v * 40 + Z * z0, b - v * 40 + Z * z1, 4, 13, B if z0 < 600 else W.BLUE)
            bar(w, b - v * 40 + Z * z0 - np.cross(v, Z) * 17, a + v * 40 + Z * z1 - np.cross(v, Z) * 17, 4, 13, W.BLUE if z0 < 600 else B)


def decks(w):
    for k, (z, R) in enumerate(((822, HALF + 22), (884, HALF - 14))):
        n = 8
        g = 2 * R / n
        for i in range(n):
            for j in range(n):
                x, y = -R + g * (i + 0.5), -R + g * (j + 0.5)
                if abs(x) < 30 and abs(y) < 30:
                    continue
                w.part = "deck"
                w.plate(Z * z + X * x + Y * y, Z, X, (g * 0.94, 11, g * 0.94), W.BLUE if (i + j + k) % 3 else (B, A)[k])
        for i in range(12):
            for ax, bx in ((X, Y), (Y, X)):
                for s in (-1, 1):
                    if k:
                        continue
                    w.part = "rail"
                    w.plate(Z * (z + 27) + ax * s * R + bx * (-R + 2 * R * (i + 0.5) / 12), ax, bx, (8, 6, 2 * R / 12 * 0.92), C)


def rooms(w):
    """Everybody sleeps in a box, in turns."""
    for i in range(3):
        for h in range(3):
            c = Z * (912 + 40 * h) - X * 118 + Y * (-104 + 62 * i)
            hue = (C, A, B)[(i + h) % 3]
            for s in (-1, 1):
                w.part = "room"
                w.plate(c + X * s * 26, X, Y, (36, 8, 57), hue)
                w.plate(c + Y * s * 27, Y, X, (36, 6, 44), W.BLUE)
    for i in range(3):
        w.part = "room"
        w.plate(Z * 1032 - X * 118 + Y * (-104 + 62 * i), Z, X, (58, 8, 62), W.BLUE)


def derrick(w):
    """It goes all the way down. They have not told anybody what they heard."""
    base, top = Z * 892, Z * 1140
    feet = [(X * x + Y * y) * 48 for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for k in range(4):
        a, b = feet[k], feet[(k + 1) % 4]
        w.part = "derrick"
        bar(w, base + a, top + a * 0.24, 6, 12, C)
        for h in range(4):
            t0, t1 = h / 4.2 + 0.06, (h + 1) / 4.2 + 0.03
            p, q = base + (top - base) * t0 + a * (1 - 0.76 * t0), base + (top - base) * t1 + b * (1 - 0.76 * t1)
            g = W.unit(q - p)
            w.plate((p + q) / 2 + W.unit(a + b) * 3, W.unit(a + b), g, (7, 6, np.linalg.norm(q - p) * 0.74), A if h % 2 else W.BLUE)
    for i in range(17):
        w.part = "pipe"
        w.plate(Z * (470 + 40 * i), X, Z, (15, 15, 37), A if i % 2 else C)


def flame(w):
    a, b = Z * 890 + X * 165 + Y * 120, Z * 975 + X * 330 + Y * 235
    w.part = "arm"
    bar(w, a, b, 6, 13, B, W.BLUE)
    v = W.unit(b - a)
    lean = W.unit(Z * 0.55 + Y * 0.9 - X * 0.1)
    for h in range(5):
        R = (17, 27, 29, 20, 9)[h]
        c = b + v * 14 + lean * (20 + 31 * h)
        x, y = W.tangent_pair(lean)
        for i in range(6):
            o = x * math.cos(math.tau * i / 6 + 0.4 * h) + y * math.sin(math.tau * i / 6 + 0.4 * h)
            w.part = "flame"
            w.plate(c + o * R, W.unit(o + lean * 0.3 * (h - 2)), lean, (R * 1.0, 7, 33), C if h < 3 else A)


def helicopter(w):
    """It has had three goes at this already."""
    pad = Z * 1052 + X * -118 - Y * 42
    for j in range(12):
        o = X * math.cos(math.tau * j / 12) + Y * math.sin(math.tau * j / 12)
        w.part = "pad"
        w.plate(pad + o * 47, Z, o, (24, 7, 40), A if j % 2 else W.BLUE)
    c = Z * 1030 - X * 300 - Y * 210
    f = W.unit(X * 0.72 + Y * 0.5 - Z * 0.20)
    u = W.unit(Z + X * 0.34 - f * ((Z + X * 0.34) @ f))
    s = np.cross(u, f)
    for i, r in enumerate((16, 30, 34, 29, 17)):
        for j in range(7):
            o = u * math.cos(math.tau * j / 7) + s * math.sin(math.tau * j / 7)
            w.part = "machine"
            w.plate(c + f * (52 - 25 * i) + o * r, W.unit(o + f * (0.7 if i == 0 else 0)), f, (r * 0.86, 6, 24), W.BLUE if i == 1 else C)
    for i in range(4):
        w.plate(c - f * (80 + 25 * i) + u * 9, u, f, (13 - 2 * i, 13 - 2 * i, 24), C if i % 2 else A)
    w.plate(c - f * 172 + u * 24, s, u, (20, 5, 40), A)
    for j in range(4):
        o = W.unit(f * math.cos(math.tau * j / 4 + 0.4) + s * math.sin(math.tau * j / 4 + 0.4))
        for g in range(3):
            w.part = "blade"
            w.plate(c + u * 50 + o * (24 + 40 * g), u, o, (12, 4, 37), A if g % 2 == 0 else B)
    for z in (-1, 1):
        w.plate(c - u * 44 + s * z * 22, u, f, (6, 6, 92), B)


def crew(w):
    for i in range(9):
        x, y = ((130, -130), (150, 20), (60, -150), (-20, 160), (100, 158), (-150, 170), (178, 100), (40, 120), (178, -60))[i]
        w.part = "people"
        f = W.unit(-Y * 0.9 - X * 0.2)
        u = W.unit(Z * 0.93 + f * 0.36)
        person(w, Z * 830 + X * x + Y * y, u, W.unit(f - u * (f @ u)), (C, A, C)[i % 3], B, ((2.85, 0.6), (0.6, 2.85), (2.85, 2.85))[i % 3], 0.5)
    for i in range(4):                                            # those are the hats
        c = Z * (925 + 20 * i) + Y * (300 + 58 * i) + X * (60 - 40 * i)
        u = W.unit(Z + X * math.sin(2 * i) + Y * math.cos(3 * i))
        w.part = "hat"
        w.plate(c, u, W.tangent_pair(u)[0], (34, 5, 34), (C, A)[i % 2])
        w.plate(c + u * 11, u, W.tangent_pair(u)[0], (20, 14, 20), (C, A)[i % 2])


def others(w):
    """There is a small one, too, which only has a light on it, and a boat that is staying well out of the way."""
    for k, d in enumerate((W.unit(-Z * 0.7 + X * 0.7), W.unit(-Z * 0.8 - Y * 0.6), W.unit(Y * 0.95 - Z * 0.3))):
        x, y = W.tangent_pair(d)
        for i in range(3):
            o = x * math.cos(math.tau * i / 3) + y * math.sin(math.tau * i / 3)
            w.part = "leg"
            bar(w, d * 462 + o * 52, d * 640 + o * 26, 5, 14, C if k % 2 else B)
        w.part = "deck"
        for i in range(6):
            o = x * math.cos(math.tau * i / 6) + y * math.sin(math.tau * i / 6)
            w.plate(d * 650 + o * 30, d, o, (33, 10, 44), A if i % 2 else W.BLUE)
        w.part = "lamp"
        for h in range(3):
            w.plate(d * (674 + 25 * h), x, d, (22 - 4 * h, 22 - 4 * h, 23), (B, W.BLUE, C)[h])
    for i, d in enumerate(W.fibonacci(46)):
        if d @ Z < 0.72:
            w.sow(d * (rise(d) + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def sea(w):
    def paint(d, i, h):
        r = rise(d)
        return ("sea", A if r > 498 else (B if r < 466 else W.BLUE), False, 0)
    ground(w, rise, 38, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    crew(w)
    helicopter(w)
    derrick(w)
    flame(w)
    rooms(w)
    decks(w)
    legs(w)
    others(w)
    sea(w)
    core(w)
    air.fill(w, "trumpet", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="gulls")
    land.first(w, "people", "hat", "blade", "machine", "pad", "pipe", "derrick", "flame", "arm", "room", "rail", "deck", "brace", "leg", "lamp", "sea", "core")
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
    "whole": look(Z * 830 + X * 700 - Y * 420, Z * 830, 106, Z),
    "under": look(Z * 610 + X * 330 + Y * 60, Z * 760 - X * 60, 110, Z),
    "lands": look(Z * 1120 - X * 400 - Y * 40, Z * 1010 - X * 210 - Y * 130, 106, Z),
    "deck": look(Z * 960 + X * 290 - Y * 250, Z * 860, 104, Z),
    "sea": look(Z * 555 - X * 420 + Y * 330, Z * 790, 110, Z),
    "far": look(X * 990 + Y * 330 + Z * 260, Z * 300, 108, Z),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Blowintothisend", "cytoplasm": ("Overboard", "streams"), "sky": "Lighthouses"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Time", 2), ("Puffer", "Charge", 4), ("Pagurus", "Mass", 4), ("Tursiops", "Space", 2), ("Hymenocera", "Mass", 4))]
HIVES = []
