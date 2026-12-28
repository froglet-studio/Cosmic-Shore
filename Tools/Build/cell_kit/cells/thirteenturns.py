"""Four men tied by the feet come down off the top of a pole on ropes that unwind.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thirteenturns"
SEED = 4067
NAME = "Thirteen Times Round and Then the Ground"
DESCRIPTION = "There are five of them. The one who stays at the top is playing the flute."
ORIGIN = {
    "maker": "a drought, and somebody who thought of asking from closer up",
    "today": "five people, one pole, and four ropes wound round the top of it",
    "needs": "somebody who will not look down",
}
G0 = 456.0
H = W.frame([0.23, 0.92, 0.32], [0.89, 0.04, 0.45])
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


UP = Y                                                            # the pole
S1, S2 = X, Z
R = 470.0
TOP = 1062.0


def at(a, b, r=1.0):
    return (UP * math.cos(a) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(a)) * r


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def rope(w, p, q, th, hue, n):
    v = W.unit(q - p)
    L = np.linalg.norm(q - p)
    for i in range(n):
        w.part = "rope"
        w.plate(p + v * L * (i + 0.5) / n, W.unit(np.cross(v, UP)), v, (th, th, L / n * 0.94), hue if i % 4 else W.BLUE)


def flyer(w, p, u, out, hue):
    """u is where the feet are, which is up. The arms are out, because that is the whole point of it."""
    s = np.cross(u, out)
    w.part = "flyer"
    for m in (-1, 1):
        w.plate(p + s * m * 8 - u * 24, out, u, (13, 13, 46), W.BLUE)
        w.plate(p + s * m * 8 - u * 4 + out * 4, out, u, (13, 18, 10), C)
        w.plate(p + s * m * 32 - u * 76, u, W.unit(s * m - u * 0.25), (12, 12, 44), C)
        w.plate(p + s * m * 60 - u * 84, u, W.unit(s * m - u * 0.1), (11, 11, 20), W.BLUE)
    w.plate(p - u * 68, out, u, (32, 17, 42), hue)
    w.plate(p - u * 68 + out * 12, out, W.unit(u + s * 0.5), (12, 5, 46), C)
    w.plate(p - u * 101, out, u, (17, 17, 19), W.BLUE)
    for j in range(5):                                            # a fan, a mirror and some ribbons
        g = (j - 2) * 0.5
        w.plate(p - u * (112 + 13 * math.cos(g)) - out * 7 + s * 17 * math.sin(g), out, W.unit(-u * math.cos(g) + s * math.sin(g)), (10, 5, 24), (C, A)[j % 2])
    for j in range(3):
        w.plate(p - u * (112 + 12 * j) - out * (17 + 13 * j) + s * 5 * math.sin(2 * j), s, W.unit(-out - u * 0.6), (9, 5, 19), (A, C, B)[j])


def pole(w):
    n = 13                                                        # there is a step for every turn
    h = (TOP - R - 6) / n
    for k in range(n):
        z = R + 6 + h * (k + 0.5)
        for j in range(4):
            o = around(math.pi * j / 2 + 0.4)
            w.part = "pole"
            w.plate(UP * z + o * 9, o, UP, (15, 5, h * 0.95), B if (k + j) % 2 else W.BLUE)
        o = around(0.4 + math.pi / 4 + math.pi * (k % 2))
        w.part = "step"
        w.plate(UP * (z + h * 0.35) + o * 22, UP, np.cross(UP, o), (9, 8, 40), C)
    w.part = "frame"
    for j in range(4):
        b = math.pi * j / 2
        w.plate(UP * (TOP - 34) + around(b) * 60, UP, np.cross(UP, around(b)), (11, 11, 108), C)
        w.plate(UP * (TOP - 40) + around(b) * 33, UP, around(b), (7, 7, 46), W.BLUE)
    w.part = "drum"
    for j in range(6):
        o = around(math.tau * j / 6)
        w.plate(UP * (TOP - 5) + o * 17, o, UP, (18, 5, 20), A)
    w.plate(UP * (TOP + 8), UP, S1, (30, 6, 30), W.BLUE)
    w.part = "person"                                             # it is about as wide as a dinner plate
    person(w, UP * (TOP + 12), UP, W.unit(S1 + S2 * 0.4), A, C, (1.9, 2.1), 0.72)


def flight(w):
    for k in range(4):                                            # caught at a different turn, all four of them
        q = (0.30, 0.52, 0.74, 0.93)[k]
        b = math.pi / 2 * k + 0.35
        r = 60 + 330 * q
        z = TOP - 34 - 420 * q
        e = UP * (TOP - 34) + around(b) * 60
        p = UP * z + around(b) * r
        u = W.unit(e - p)
        rope(w, e, p, 7, A, 9)
        out = W.unit(around(b) - u * (around(b) @ u))
        flyer(w, p, u, out, (C, A, B, A)[k])
        m = 26                                                    # where it has just been, going round
        for j in range(1, m):
            g = q - 0.0085 * j
            if g < 0.06:
                break
            c = b - math.tau * 13 * 0.0085 * j * 0.30
            x = UP * (TOP - 34 - 420 * g - 70) + around(c) * (60 + 330 * g + 20)
            w.part = "wake"
            w.plate(x, UP, np.cross(around(c), UP), (13 - 0.33 * j, 6, 40), C if j % 2 else B)


def dancers(w):
    for k in range(10):
        b = math.tau * k / 10
        d = at(0.30, b)
        f = turned(d, at(0.30, b + 0.1) - d)
        c = d * (R + 5)
        w.part = "person"
        person(w, c + d * (10 if k % 2 else 0), d, f, (B, A)[k % 2], C, (2.4, 0.7), 0.9)
        s = np.cross(d, f)
        for j in range(9):                                        # with a wheel of feathers on, bigger than themselves
            g = math.tau * j / 9
            w.part = "wheel"
            w.plate(c + d * (112 + (10 if k % 2 else 0) + 25 * math.sin(g)) + s * 25 * math.cos(g) - f * 11, f, W.unit(d * math.sin(g) + s * math.cos(g)), (14, 5, 27), (C, A, W.BLUE)[j % 3])


def crowd(w):
    for r, (a, n) in enumerate(((0.56, 26), (0.70, 32), (0.83, 38))):
        for k in range(n):
            b = math.tau * (k + 0.5 * (r % 2)) / n
            if abs(math.atan2(math.sin(4 * b), math.cos(4 * b))) < 0.5:
                continue
            d = at(a, b)
            w.part = "person"
            person(w, d * (R + 5 + 12 * r), d, turned(d, UP), (B, C, A)[(k * 5 + r) % 3], (C, A, B)[(k + r) % 3], ((0.5, 0.5), (2.6, 0.5), (0.5, 0.5), (2.8, 2.8))[(k * 3 + r) % 4], 0.84)


def town(w):
    for r, a in enumerate((1.12, 1.42, 1.74, 2.08, 2.42)):
        n = int(20 * math.sin(a))
        for k in range(n):
            b = math.tau * (k + 0.5 * (r % 2)) / n
            d = at(a, b)
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (R + 3)
            if r == 0 and k == n // 2:                            # the church lets them use the square
                for m in (-1, 1):
                    for h in range(4):
                        w.part = "church"
                        w.plate(c + s * m * 46 + d * (24 + 46 * h) + f * 20, f, d, (42, 9, 44), W.BLUE if h % 2 else C)
                    w.plate(c + s * m * 46 + d * 202 + f * 20, f, d, (30, 14, 30), A)
                    w.plate(c + s * m * 72 + d * 60, s, f, (112, 8, 90), W.BLUE)
                for h in range(3):
                    w.plate(c + d * (24 + 46 * h) + f * 24, f, s, (44, 8, 44), A if h == 1 else W.BLUE)
                continue
            H = 58 + 20 * ((k * 3 + r) % 3)
            hue = (A, B, C, W.BLUE)[(k * 3 + r) % 4]
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 32 + d * H / 2, f, s, (H, 7, 92), hue)
                w.plate(c + s * m * 45 + d * H / 2, s, f, (H, 7, 56), hue)
                w.part = "roof"
                w.plate(c + f * m * 20 + d * (H + 14), W.unit(d + f * m * 0.7), s, (50, 7, 106), C if hue != C else B)
    for k in range(12):                                           # little flags, from the pole to the roofs
        b = math.tau * (k + 0.5) / 12
        p, q = UP * (R + 330), at(1.12, b) * (R + 110)
        for j in range(13):
            t = (j + 1.2) / 14
            x = p + (q - p) * t - UP * 150 * t * (1 - t)
            if np.linalg.norm(x) < R + 100:
                x = W.unit(x) * (R + 128)
            w.part = "bunting"
            w.plate(x, np.cross(UP, around(b)), W.unit(around(b) * 0.4 + UP), (20, 5, 24), (C, A, B)[(j + k) % 3])


def square(w):
    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a < 0.44:
            return ("ring", C if (i + h) % 2 else W.BLUE, False, 0)
        if a < 0.98:
            return ("square", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("street", A if (i + 2 * h) % 4 == 0 else W.BLUE, (i * 5 + h) % 7 == 0 and a > 1.2, 0)
    ground(w, lambda d: R, 40, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    flight(w)
    pole(w)
    dancers(w)
    crowd(w)
    town(w)
    square(w)
    core(w)
    air.fill(w, "hat", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="note")
    land.first(w, "flyer", "person", "rope", "drum", "frame", "wheel", "step", "pole", "wake", "bunting", "church", "roof", "house", "ring", "square", "street", "core")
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
    "whole": look(at(0.80, 0.9, 1080), UP * 640, 104, UP),
    "top": look(UP * 1130 + around(2.2) * 90, UP * 760 + around(0.6) * 170, 104, around(0.6)),
    "under": look(at(0.50, 1.5, 560), UP * 940, 104, -around(1.5)),
    "flyer": look(UP * 800 + around(0.35 + math.pi) * -20 + around(1.4) * 250, UP * 760 + around(2.0) * 260, 104, UP),
    "crowd": look(at(0.92, 2.6, 590), UP * 640, 104, UP),
    "far": look(at(2.0, 4.0, 1150), UP * 300, 104, UP),
}
PARTS = {"nucleus": "Storm", "membrane": "Windingthemoon", "cytoplasm": ("Overthebar", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cacatua", "Time", 4), ("Agapornis", "Charge", 4), ("Lyrebird", "Mass", 4), ("Corythosaurus", "Space", 2), ("Velociraptor", "Space", 2))]
HIVES = []
