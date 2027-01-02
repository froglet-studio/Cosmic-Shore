"""The inside of a great turning drum, with fields all round the wall and the core for the sun.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nextdoorabove"
SEED = 3360
NAME = "The Neighbours Are on the Ceiling"
DESCRIPTION = "This is a drum, and it turns, and that is what holds everybody down. The fields go up the wall at both sides and meet at the top, with houses on them, and the houses are the right way up as far as the people in them are concerned. There are three valleys with a river in each, and between the valleys there are three long windows, so that the river next door is a bit of a walk. If you look up, past the sun, you can see somebody's washing, and the top of a hat. A girl on the other side has the same kite as you have. The strings point at each other. Take off anywhere, go straight up, and you will land."
ORIGIN = {
    "maker": "a drum that never stops turning",
    "today": "three valleys, three windows, and a sun that you could walk round",
    "needs": "somebody to wave back",
}
G0 = 456.0
H = W.frame([0.44, 0.80, 0.40], [0.88, -0.47, -0.02])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


R = 966.0
LONG = 440.0
VALLEY = math.radians(74)         # how much of the wall each valley has. What is left is window


def high(q, y, k):
    """How far the ground stands in from the wall. q runs across the valley from its middle."""
    e = abs(q) / (VALLEY / 2)
    bank = 58 * e ** 3
    return 10 + bank + 13 * math.sin(3.1 * q * 4 + k) * math.cos(y / 120 + 2 * k) * (1 - e * 0.4)


def river(y, k):
    return 0.16 * math.sin(y / 135 + 1.9 * k)


def spot(k, q, y, up=0.0):
    c = math.tau * k / 3 + q
    o, t = frame(c)
    return o * (R - high(q, y, k) - up) + Y * y, -o, t


def valleys(w):
    rows, n = 22, 27
    for k in range(3):
        for i in range(n):
            q0, q1 = VALLEY * (i / n - 0.5), VALLEY * ((i + 1) / n - 0.5)
            for j in range(rows):
                y = LONG * (2 * (j + 0.5) / rows - 1)
                dy = LONG / rows
                qm = (q0 + q1) / 2
                a, b = spot(k, q0, y)[0], spot(k, q1, y)[0]
                c0, c1 = spot(k, qm, y - dy)[0], spot(k, qm, y + dy)[0]
                v, s = b - a, c1 - c0
                off = abs(qm - river(y, k))
                wet = off < 0.052
                field = (int((qm + 2) / 0.24) * 5 + int((y + 900) / 165) * 3 + k) % 4
                hue = A if wet else (B, C, W.BLUE, B)[field]
                w.part = "river" if wet else "field"
                w.plate((a + b) / 2, np.cross(v, s), v, (np.linalg.norm(s) * 0.95, 12, np.linalg.norm(v) * 0.95), hue)
                if not wet and (4 * i + 7 * j) % 23 == 0:
                    p, u, t = spot(k, qm, y, 9)
                    w.sow(p, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def windows(w):
    """Long panes, all frame and no glass."""
    w.part = "window"
    gap = math.tau / 3 - VALLEY
    for k in range(3):
        mid = math.tau * (k + 0.5) / 3
        for i in range(4):
            o, t = frame(mid + gap * ((i + 0.5) / 4 - 0.5) * 0.94)
            for j in range(16):
                y = LONG * (2 * (j + 0.5) / 16 - 1)
                w.plate(o * (R + 8) + Y * y, o, Y, (15, 15, 2 * LONG / 16 * 0.98), W.BLUE if i in (1, 2) else A)


def ends(w):
    """The two hoops that the drum is made on, and the spokes that hold the sun."""
    for side in (-1, 1):
        n = 116
        w.part = "hoop"
        for i in range(n):
            o, t = frame(math.tau * i / n)
            w.plate(o * (R + 4) + Y * side * (LONG + 22), Y, t, (64, 24, math.tau * R / n * 0.96), A if i % 4 else B)
        w.part = "spoke"
        for i in range(6):
            o, t = frame(math.tau * (i + 0.25) / 6)
            a, b = Y * side * 520 + o * 60, Y * side * (LONG + 22) + o * (R - 34)
            for g in range(17):
                w.plate(a + (b - a) * (g + 0.5) / 17, Y, b - a, (15, 15, np.linalg.norm(b - a) / 17 * 0.97), W.BLUE)


def houses(w):
    k0 = 0
    for k in range(3):
        for i, (q, y) in enumerate(((-0.42, -300), (-0.36, -170), (0.38, -230), (0.44, 60), (-0.40, 110), (-0.34, 300), (0.36, 260), (0.41, 370))):
            p, u, t = spot(k, q, y, 6)
            s = Y
            w.part = "house"
            w.plate(p + u * 24, u, s, (46, 46, 62), W.BLUE)
            for z in (-1, 1):
                w.plate(p + u * 58 + t * z * 13, W.unit(u + t * z * 1.0), s, (40, 8, 70), (C, B, C)[(i + k) % 3])
            w.plate(p + u * 72 + s * 18 + t * 9, u, s, (11, 30, 11), B if i % 2 else A)
        for i in range(6):                                        # a wood, on the bank
            p, u, t = spot(k, 0.30 * (1 if i % 2 else -1) + 0.05 * i, -40 + 34 * i - 60 * (k == 1), 5)
            w.part = "tree"
            w.plate(p + u * 18, t, u, (9, 9, 36), W.BLUE)
            for g in range(3):
                w.plate(p + u * (44 + 19 * g), u, t, (48 - 14 * g, 16, 48 - 14 * g), A)
        for y0 in (-90, 215):                                     # a bridge over each river
            q = river(y0, k)
            w.part = "bridge"
            for g in range(7):
                p, u, t = spot(k, q + (g - 3) * 0.026, y0, 0)
                o, _ = frame(math.tau * k / 3 + q + (g - 3) * 0.026)
                w.plate(o * (R - 52 - 26 * math.cos((g - 3) * 0.5)) + Y * y0, o, t, (30, 8, 25), C)


def folk(w):
    for i, (k, q, y, arms) in enumerate(((0, -0.10, -30, (2.8, 0.3)), (1, 0.18, 30, (0.3, 2.8)), (1, -0.20, -250, (0.4, 0.4)), (2, 0.16, -120, (2.7, 2.7)), (2, -0.22, 210, (1.5, 0.3)), (0, 0.24, 180, (0.3, 1.6)))):
        p, u, t = spot(k, q, y, 8)
        w.part = "people"
        person(w, p, u, Y if i % 2 else t, (B, A, C)[i % 3], (C, C, A)[i % 3], arms, 0.95)
    for i, (k, q, y) in enumerate(((0, -0.10, -30), (1, 0.18, 30))):   # the two kites
        p, u, t = spot(k, q, y, 100)
        w.part = "kite"
        for g in range(9):
            z = p + u * (16 * g + 10) + Y * 7 * g
            w.plate(z, t, u + Y * 0.44, (4, 4, 16), W.BLUE)
        z = p + u * 190 + Y * 76
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(z + t * a * 17 + Y * b * 19, W.unit(u - Y * 0.5), Y + t * a * b * 0.0, (31, 6, 35), C if a * b > 0 else B)
    p, u, t = spot(2, 0.28, 20, 6)                                # somebody's washing
    w.part = "washing"
    for z in (-1, 1):
        w.plate(p + Y * z * 100 + u * 38, t, u, (8, 8, 76), W.BLUE)
    for g in range(6):
        w.plate(p + Y * (-80 + 32 * g) + u * (74 - 17 - 4 * (g % 2)), t, u, (24, 5, 34 + 8 * (g % 2)), (A, C, B)[g % 3])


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


def core(w):
    ball(w, 30, 10, lambda lat, q: (C, 0) if int((lat + 1.6) * 9.6) % 3 else (W.BLUE, 0))


def build(w):
    folk(w)
    houses(w)
    valleys(w)
    ends(w)
    windows(w)
    core(w)
    land.first(w, "people", "kite", "washing", "house", "tree", "bridge", "river", "field", "hoop", "window", "spoke", "core")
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
    "whole": look(Y * 1130 + frame(0.5)[0] * 210, Y * 0, 108, frame(0.0)[0] * -1),
    "valley": look(frame(math.pi)[0] * 600 + Y * 330, frame(0.0)[0] * 700 - Y * 60, 104, frame(math.pi)[0] + Y * 0.4),
    "river": look(frame(0.05)[0] * 800 + Y * 400, frame(0.0)[0] * 900 - Y * 200, 100, frame(0.0)[0] * -1),
    "across": look(frame(0.62)[0] * 760 - Y * 330, frame(-0.4)[0] * 860 + Y * 80, 106, frame(0.1)[0] * -1),
    "window": look(frame(1.05)[0] * 1100 + Y * 60, frame(3.6)[0] * 900, 104, Y),
    "kites": look(frame(1.6)[0] * 640 + Y * 160, frame(2.2)[0] * 880 + Y * 40, 100, frame(2.1)[0] * -1),
}
PARTS = {"nucleus": "Chairs", "membrane": "Spacestation", "cytoplasm": ("Marchpast", "even"), "sky": "Edge"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("ViolinBeetle", "Space", 4), ("Poodle", "Charge", 4), ("PeacockSpider", "Mass", 4), ("Paradisaea", "Time", 4), ("Butterfly", "Time", 4))]
HIVES = []
