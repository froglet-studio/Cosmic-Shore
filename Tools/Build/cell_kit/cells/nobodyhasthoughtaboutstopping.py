"""Twelve people on water skis behind one boat, standing on each other.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodyhasthoughtaboutstopping"
SEED = 4207
NAME = "Nobody Has Thought About Stopping"
DESCRIPTION = "Twelve people on water skis behind one boat, standing on each other. There are five at the bottom, then four, then two, and then somebody's little sister with a flag. It took them all summer to learn how to get up there. They are going very fast and waving to everybody on the bank, and the man driving has just begun to wonder."
ORIGIN = {
    "maker": "a lake, and a summer with nothing on",
    "today": "one boat",
    "needs": "somebody to say when",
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


def rise(d):
    return R - 8 + 9 * math.sin(9 * d @ F + 2 * d @ S) + 6 * math.sin(8 * d @ S - 3 * d @ UP)


def run(t, z=0.0, h=0.0):
    # along the way that the boat goes
    q = z / R
    d = W.unit(UP * math.cos(t) + F * math.sin(t) + S * q)
    return d * (R + h)


K = 1.16


def skier(w, c, u, f, col, hat, n, base):
    s = np.cross(u, f)
    w.part = "man"
    for m in (-1, 1):
        stick(w, c + (s * m * 9 + u * 3) * K, c + (s * m * 8 + u * 38 - f * 4) * K, 13 * K, 14 * K, W.BLUE)
        if base:
            w.part = "ski"
            for i in range(3):
                w.plate(c + (s * m * 11 + f * (30 * i - 22) + u * (-4 + (6 if i == 2 else 0))) * K, W.unit(u - f * (0.35 if i == 2 else 0.05)), f, (12 * K, 7, 29 * K), A)
            w.part = "man"
    w.plate(c + (u * 52 - f * 3) * K, f, u, (31 * K, 19 * K, 30 * K), col)
    w.plate(c + (u * 79) * K, f, u, (18 * K, 18 * K, 19 * K), W.BLUE)
    w.plate(c + (u * 92 - f * 1) * K, u, f, (21 * K, 8 * K, 22 * K), hat)


def pyramid(w):
    d = UP
    f, u = F, W.unit(UP - F * 0.10)
    n = 0
    hold = run(0.62, 0, 76)                                       # what they are all holding on to
    for row, many in enumerate((5, 4, 2, 1)):
        for i in range(many):
            z = (i - (many - 1) / 2) * (66 if row < 3 else 0) * K
            if row == 2:
                z = (i - 0.5) * 66 * K
            c = UP * (R + 10) + u * row * 70 * K + S * z
            n += 1
            skier(w, c, u, f, (B, C, B, C)[row], (C, B, C, A)[row], n, row == 0)
            w.part = "man"
            for m in (-1, 1):
                if row == 3:                                      # his little sister, with a flag
                    b = 0.75
                    stick(w, c + (u * 62 + S * m * 16) * K, c + (u * (62 + 34 * math.sin(b)) + S * m * (16 + 34 * math.cos(b))) * K, 10 * K, 10 * K, C)
                elif row == 0:
                    stick(w, c + (u * 60 + S * m * 18) * K, c + (u * 48 + f * 33 + S * m * 5) * K, 10 * K, 10 * K, B)
                else:
                    o = 1.0 if m * z > 0 and abs(z) > (many - 1.5) / 2 * 60 * K else 0
                    stick(w, c + (u * 60 + S * m * 18) * K, c + (u * (60 + 16 * o) + S * m * (47 if o else 32)) * K, 10 * K, 10 * K, (B, C, B)[row])
            if row == 0:
                w.part = "rope"
                a = c + (u * 48 + f * 38) * K
                w.plate(a, u, S, (7, 7, 26), A)
                b = run(0.62, z * 0.12, 60)
                m1 = [a + (b - a) * (j / 5) + UP * (-(16 * (j / 5) * (1 - j / 5))) for j in range(6)]
                for p, q in zip(m1, m1[1:]):
                    stick(w, p, q, 6, 6, A)
    top = UP * (R + 10) + u * 210 * K
    w.part = "flag"
    for m in (-1, 1):
        q = top + (u * 92 + S * m * 44) * K
        stick(w, q, q + u * 74 + S * m * 16, 7, 7, A)
        for i in range(4):
            w.plate(q + u * (56 + 3 * math.sin(2 * i)) + S * m * 14 - f * (18 + 24 * i) + S * 7 * math.sin(1.6 * i), W.unit(S + f * 0.4 * math.cos(1.6 * i)), f, (42, 8, 23), (A, C, A, B)[i])


def boat(w):
    # he has just begun to wonder
    t = 0.80
    d = run(t) / R
    f = W.unit(F * math.cos(t) - UP * math.sin(t) + d * 0.20)
    u = W.unit(d - f * (d @ f))
    c = run(t, 0, 24)

    def at(x, z, y):
        return c + f * x + S * z + u * y
    w.part = "hull"
    for i in range(7):
        x = -90 + 32 * i
        q = 44 if i < 3 else 44 - 3.0 * (i - 2) ** 2
        for m in (-1, 1):
            w.plate(at(x, m * q, 18), W.unit(S * m - u * 0.35 + f * 0.11 * max(0, i - 2)), W.unit(f - S * m * 0.18 * max(0, i - 2)), (38, 9, 32), C)
            w.plate(at(x, m * q * 0.55, -7), W.unit(-u + S * m * 0.5), f, (q * 0.98, 9, 31), B)
        if i > 3:
            w.plate(at(x, 0, 38), u, f, (2 * q - 6, 9, 31), (A, C, A)[i - 4])
        elif i != 1:
            w.plate(at(x, 0, 12), u, f, (72, 8, 31), W.BLUE)
    w.plate(at(-106, 0, 18), -f, S, (38, 9, 84), C)
    w.plate(at(-124, 0, 26), -f, u, (32, 30, 62), B)              # as loud as it looks
    w.plate(at(-122, 0, 62), u, f, (26, 12, 32), A)
    w.part = "pane"
    for m in (-1, 1):
        w.plate(at(27, m * 18, 62), W.unit(f - u * 0.8 + S * m * 0.3), S, (36, 7, 34), A)
    w.part = "man"
    person(w, at(-10, -14, 14), u, f, A, B, (1.2, 1.2), 0.66)
    person(w, at(-52, 14, 14), u, -f, B, C, (2.4, 0.6), 0.66)     # one looks forward and one looks back
    w.part = "rope"
    stick(w, at(-70, 0, 20), at(-70, 0, 62), 10, 10, C)


def wake(w):
    # it has got as far as the bank already
    w.part = "wake"
    for i in range(22):
        t = 0.60 - 0.062 * i
        for m in (-1, 1):
            z = 62 + 13.5 * i
            h = 16 * math.exp(-i / 9)
            for j in range(2):
                p = run(t, m * (z + 26 * j), 6 + h * (1.6 - j))
                q = run(t - 0.03, m * (z + 26 * j + 7), 6 + h * (1.6 - j))
                w.plate(p, W.unit(p / np.linalg.norm(p) + S * m * (-0.8 if j else 0.5)), W.unit(p - q), (24, 9, 29), W.BLUE if j else A)
    w.part = "spray"
    for i in range(5):                                            # and one each from the skis
        for j in range(6):
            z = (i - 2) * 66 * K
            for m in (-1, 1):
                p = run(-0.06 - 0.05 * j, z + m * (12 + 3.5 * j), 8 + 15 * math.sin(math.pi * (j + 0.8) / 7))
                w.plate(p, W.unit(S * m * 0.9 + UP * 0.6), W.unit(-F + UP * 0.4 * (1 - j / 3)), (15 - j, 7, 21), W.BLUE if (i + j) % 2 else A)
    for i in range(12):
        a = 0.35 * math.sin(1.9 * i)
        p = run(0.55 - 0.018 * i, 60 * a, 12 + 28 * math.sin(math.pi * (i + 1) / 13))
        w.plate(p, W.unit(UP + S * a), W.unit(-F + UP * 0.6), (18, 7, 24), W.BLUE)


def bank(w):
    # and wave
    for m in (-1, 1):
        for row in range(4):
            for i in range(19):
                t = -0.86 + 0.108 * i
                y = math.asin(0.74) + 0.072 * row
                d = W.unit(S * m * math.sin(y) + math.cos(y) * (UP * math.cos(t) + F * math.sin(t)))
                f = turned(d, -S * m)
                c = d * (R + 10 + 30 * row)
                w.part = "stand"
                w.plate(c, d, np.cross(d, f), (38, 11, 0.108 * math.cos(y) * (R + 20) * 0.95), W.BLUE if row % 2 else C)
                if (i * 5 + row * 3 + (m > 0)) % 7 < 4:
                    person(w, c + d * 7, d, f, (B, A, C, B)[(i + 2 * row) % 4], (C, B, A)[(i + row) % 3], ((2.6, 0.4), (0.3, 2.4), (2.5, 2.7))[(i + row) % 3], 0.52)
        for i in range(9):                                        # flags all along the back
            t = -0.86 + 0.24 * i
            y = math.asin(0.74) + 0.31
            d = W.unit(S * m * math.sin(y) + math.cos(y) * (UP * math.cos(t) + F * math.sin(t)))
            w.part = "pole"
            w.plate(d * (R + 120), F, d, (9, 9, 236), W.BLUE)
            for j in range(3):
                w.plate(d * (R + 214 - 6 * j) + turned(d, -F) * (17 + 26 * j), W.unit(np.cross(d, F) + F * 0.3 * (-1) ** j), turned(d, F), (40 - 9 * j, 8, 25), (A, B, C)[i % 3])


def others(w):
    # there is always somebody practising
    for q, t in enumerate((2.45, 3.45, 4.35)):
        d = run(t) / R
        f = W.unit(F * math.cos(t) - UP * math.sin(t))
        w.part = "ramp"
        for i in range(6):
            h = 8 + 17 * i
            w.plate(run(t + 0.062 * i, 0, h), W.unit(d - f * 0.5), W.unit(f + d * 0.5), (118, 11, 35), (C, B, A)[q] if i % 2 else W.BLUE)
            for m in (-1, 1):
                w.plate(run(t + 0.062 * i, m * 56, h / 2 - 8), S, d, (28, 10, h + 8), B)
        p = run(t + 0.52, 0, 170 - 20 * q)
        e = p / np.linalg.norm(p)
        g = W.unit(turned(e, f) - e * 0.15)
        person(w, p, W.unit(e + g * 0.3), g, (B, A, C)[q], (A, C, B)[q], (1.5, 1.5), 0.95)
        w.part = "ski"
        for m in (-1, 1):
            for i in range(3):
                w.plate(p + S * m * 14 + g * (34 * i - 26) + e * (-5 + 8 * i), W.unit(e - g * 0.3), W.unit(g + e * 0.3 + S * m * 0.2), (14, 7, 31), C)
    w.part = "buoy"
    for i in range(24):
        t = math.tau * (i + 0.5) / 24
        for m in (-1, 1):
            if 0.3 < t < 1.1:
                continue
            c = run(t, m * 205, 0)
            d = W.unit(c)
            hoop(w, c + d * 12, d, F if abs(d @ F) < 0.9 else UP, 14, 6, 22, 9, (C if m > 0 else B,), 0.2)
            hoop(w, c + d * 34, d, F if abs(d @ F) < 0.9 else UP, 8, 5, 22, 7, (W.BLUE,), 0.4)


def lake(w):
    def paint(d, i, h):
        k = math.sin(9 * d @ F + 2 * d @ S) + 0.7 * math.sin(8 * d @ S - 3 * d @ UP)
        if abs(d @ S) > 0.72:
            return ("grass", (B, C)[(i // 2 + h) % 2], (i + 2 * h) % 4 == 0 and d @ UP < 0.1, 0)
        return ("water", A if k > 1.3 else W.BLUE, (i + 2 * h) % 5 == 0 and d @ UP < 0.3, 0)
    ground(w, rise, 44, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pyramid(w)
    boat(w)
    wake(w)
    bank(w)
    others(w)
    lake(w)
    core(w)
    air.fill(w, "boat", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="balloon")
    land.first(w, "man", "ski", "flag", "rope", "pane", "hull", "ramp", "buoy", "pole", "stand", "wake", "spray", "water", "grass", "core")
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
    "whole": look(F * 760 + S * 330 + UP * 860, UP * 560, 104, UP),
    "behind": look(UP * 690 - F * 340 + S * 60, UP * 660 + F * 100, 104, UP),
    "boat": look(run(1.12, 40, 120), UP * 620, 104, UP),
    "bank": look(W.unit(S * 0.80 + UP * 0.62 - F * 0.35) * 640, UP * 600 + F * 60, 104, UP),
    "low": look(run(0.36, 10, 34), UP * 660, 104, UP),
    "far": look(-F * 940 - S * 330 + UP * 330, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Shipyard", "cytoplasm": ("Splashing", "streams"), "sky": "Seaside"}
FLORA = [
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DesertRose", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sturgeon", "Mass", 4), ("Macrochelys", "Space", 4), ("Shoebill", "Time", 4), ("Egret", "Charge", 4), ("Chelmon", "Mass", 4))]
HIVES = []
