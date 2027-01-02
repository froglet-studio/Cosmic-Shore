"""A paper mill, where one wet sheet goes over and under a hundred hot rollers as fast as a car and must never tear.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mustnottear"
SEED = 4049
NAME = "It Is Nine Miles Long and It Must Not Tear"
DESCRIPTION = "At that end it is soup. At this end it is a roll of paper as big as a bus. In between it is one sheet, and it goes over and under and over and under, and everybody listens to it all day long. And just now it went quiet."
ORIGIN = {
    "maker": "a forest, boiled",
    "today": "one sheet of paper, going past",
    "needs": "somebody who has not taken their eyes off it since six o'clock",
}
G0 = 456.0
H = W.frame([0.24, 0.90, 0.36], [0.78, 0.04, 0.62])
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
S1, S2 = X, Z
IN, OUT, RAD = 612.0, 776.0, 35.0
N = 38                                                            # rollers, low and high in turn
A0, A1 = 0.16, 5.62
TORN = 23


def ring(a):
    return S1 * math.cos(a) + S2 * math.sin(a), -S1 * math.sin(a) + S2 * math.cos(a)


def centre(k):
    o, f = ring(A0 + (A1 - A0) * k / (N - 1))
    return o * (OUT if k % 2 else IN)


def rollers(w):
    for k in range(N):
        a = A0 + (A1 - A0) * k / (N - 1)
        o, f = ring(a)
        c = centre(k)
        hot = k > 11
        for j in range(8):
            b = math.tau * j / 8
            x = o * math.cos(b) + f * math.sin(b)
            for m in (-1, 1):
                w.part = "roller"
                w.plate(c + x * (RAD - 5) + UP * m * 74, x, UP, (math.tau * RAD / 8 * 0.84, 9, 142), (C if k % 2 else A) if hot else (A if k % 2 else B))
        w.part = "axle"
        for m in (-1, 1):
            w.plate(c + UP * m * 172, o, UP, (17, 17, 42), W.BLUE)
            w.plate(c + UP * m * 184, UP, o, (46, 10, 46), A if hot else C)
    for m in (-1, 1):                                             # the frame that holds all of them
        for r in (IN, OUT):
            n = 44
            for i in range(n):
                a = A0 + (A1 - A0) * (i + 0.5) / n
                o, f = ring(a)
                w.part = "frame"
                w.plate(o * r + UP * m * 206, UP, f, (30, 13, (A1 - A0) * r / n * 0.96), W.BLUE)
        for k in range(0, N, 3):
            o, f = ring(A0 + (A1 - A0) * k / (N - 1))
            w.plate(o * (IN + OUT) / 2 + UP * m * 206, UP, o, (24, 13, OUT - IN - 40), B)


def hue(k):
    return A if k < 8 else W.BLUE


def paper(w):
    """Over, and under, and over, and under."""
    r = RAD + 6
    def touch(k):
        """Where the sheet leaves roller k for the next one: a line that crosses between the two."""
        p, q = centre(k), centre(k + 1)
        d = W.unit(q - p)
        s = np.cross(UP, d)
        L = np.linalg.norm(q - p)
        z = 1 if k % 2 == 0 else -1                               # round the inside of the low ones, the outside of the high ones
        sin = 2 * r / L
        cos = math.sqrt(max(0.0, 1 - sin * sin))
        n = d * sin + s * z * cos
        return p + n * r, q - n * r, n
    legs = []
    for z0 in (1, -1):
        legs = []
        ok = True
        for k in range(N - 1):
            p, q = centre(k), centre(k + 1)
            d = W.unit(q - p)
            s = np.cross(UP, d)
            L = np.linalg.norm(q - p)
            z = z0 if k % 2 == 0 else -z0
            sin = 2 * r / L
            cos = math.sqrt(max(0.0, 1 - sin * sin))
            n = d * sin + s * z * cos
            legs.append((p + n * r, q - n * r, n))
        o, f = ring(A0)
        if legs[0][2] @ f < 0:                                    # it leaves a low roller on its far side
            break
    for k, (p, q, n) in enumerate(legs):
        v = W.unit(q - p)
        L = np.linalg.norm(q - p)
        if k in (TORN, TORN + 1):
            continue
        m = 2
        for j in range(m):
            for y in (-1, 1):
                w.part = "paper"
                w.plate(p + v * L * (j + 0.5) / m + UP * y * 70, n, v, (136, 5, L / m * 0.96), hue(k))
        if k:                                                     # and round the roller
            c = centre(k)
            e0, e1 = W.unit(legs[k - 1][1] - c), W.unit(p - c)
            out = W.unit(centre(k)) * (1 if k % 2 else -1)
            for j in range(4):
                t = (j + 0.5) / 4
                th0 = math.atan2(e0 @ np.cross(UP, out), e0 @ out)
                th1 = math.atan2(e1 @ np.cross(UP, out), e1 @ out)
                th = th0 + (th1 - th0) * t
                x = out * math.cos(th) + np.cross(UP, out) * math.sin(th)
                w.part = "paper"
                w.plate(c + x * (r + 2), x, UP, (abs(th1 - th0) * r / 4 * 0.9, 5, 274), hue(k))


def torn(w):
    """Oh no."""
    p = centre(TORN)
    o, f = ring(A0 + (A1 - A0) * TORN / (N - 1))
    c = o * (OUT + 46)
    for k in range(34):                                           # it does not stop because you want it to
        t = k / 34
        g = lambda t: c + f * (30 - 260 * t + 60 * math.sin(9 * t)) + o * (300 * t ** 0.8 + 46 * math.sin(15 * t)) + UP * (150 * math.sin(6.5 * t))
        a, b = g(t), g(t + 1 / 34)
        if np.linalg.norm(b) > 1130:
            break
        v = W.unit(b - a)
        w.part = "torn"
        w.plate((a + b) / 2, W.unit(turned(v, o) + np.cross(v, o) * 0.6 * math.sin(7 * t)), v, (190 - 70 * t, 6, np.linalg.norm(b - a) * 0.95), C if k % 4 == 3 else W.BLUE)


def reel(w):
    """As big as a bus, and it goes in one day."""
    o, f = ring(A1 + 0.27)
    c = o * 690
    for h, (r, m) in enumerate(((128, 26), (96, 20), (62, 13), (26, 6))):
        for j in range(m):
            b = math.tau * j / m
            x = o * math.cos(b) + f * math.sin(b)
            for z in (-1, 1):
                w.part = "reel"
                if h == 0:
                    w.plate(c + x * r + UP * z * 72, x, UP, (math.tau * r / m * 0.95, 9, 140), W.BLUE)
                w.plate(c + x * (r - 16) + UP * z * 146, UP, np.cross(UP, x), (28, 6, math.tau * (r - 16) / m * 0.93), (C, W.BLUE, C, A)[h])
    o, f = ring(A0 - 0.20)                                        # and this is where it is soup
    c = o * 640
    for j in range(12):
        b = math.pi * (0.55 + 0.9 * (j + 0.5) / 12) + math.pi * 0.0
        x = -o * math.cos(b - math.pi) * 1.0 + f * math.sin(b - math.pi)
        w.part = "vat"
        w.plate(c - o * 70 * math.sin(math.pi * (j + 0.5) / 12) + f * 96 * math.cos(math.pi * (j + 0.5) / 12), W.unit(-o * math.sin(math.pi * (j + 0.5) / 12) + f * math.cos(math.pi * (j + 0.5) / 12)), UP, (24, 10, 300), B)
    for j in range(5):
        w.part = "soup"
        w.plate(c + o * (4 + 5 * (j % 2)) + f * (-64 + 32 * j), o, UP, (30, 8, 280), A)


def minders(w):
    for k in range(20):
        z = 1 - 2 * (k + 0.5) / 20
        a = 2.399963 * k
        d = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        w.part = "person"
        person(w, d * 463, d, turned(d, UP + S1 * 0.3), (A, B, C)[k % 3], (C, A)[k % 2], (2.7, 2.7) if k % 5 == 0 else (0.7, 0.7), 0.86)
    for m in (-1, 1):                                             # up on the frame, running
        for k in range(8):
            a = A0 + (A1 - A0) * (TORN + (k - 7) * 1.5) / (N - 1)
            o, f = ring(a)
            w.part = "person"
            person(w, o * (IN + OUT) / 2 + UP * m * 215 + o * 20 * (-1) ** k, UP * m, f, (C, A, B)[k % 3], (A, C)[k % 2], (2.4, 1.2), 0.86)


def floor(w):
    def paint(d, i, h):
        return ("floor", W.BLUE if (i + h) % 2 else B, (i * 2 + h) % 3 == 0, 0)
    ground(w, lambda d: 458.0, 34, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    minders(w)
    torn(w)
    paper(w)
    reel(w)
    rollers(w)
    floor(w)
    core(w)
    air.fill(w, "page", "washing", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "person", "torn", "paper", "soup", "vat", "reel", "axle", "roller", "frame", "floor", "core")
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
    "whole": look(S1 * 640 + UP * 760 + S2 * 700, UP * 0, 104, UP),
    "through": look(ring(1.0)[0] * 535 + UP * 40, ring(1.7)[0] * 640, 106, UP),
    "between": look(ring(2.0)[0] * 880 + UP * 250, ring(2.7)[0] * 690, 104, UP),
    "torn": look(ring(A0 + (A1 - A0) * TORN / (N - 1) - 0.85)[0] * 960 + UP * 160, ring(A0 + (A1 - A0) * TORN / (N - 1))[0] * 880, 104, UP),
    "reel": look(ring(A1 + 0.75)[0] * 900 + UP * 210, ring(A1 + 0.20)[0] * 690, 104, UP),
    "far": look(-S1 * 300 + UP * 1080 - S2 * 200, UP * 0, 104, S1),
}
PARTS = {"nucleus": "Bells", "membrane": "Girders", "cytoplasm": ("Firstline", "layers"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Porcupine", "Time", 1), ("Koala", "Space", 2), ("Phrynosoma", "Charge", 4), ("Cordylus", "Mass", 4), ("Vinegaroon", "Space", 4))]
HIVES = []
