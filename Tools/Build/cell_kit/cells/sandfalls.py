"""Sand running over the edge of a desert in long falls, down to a sea.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sandfalls"
SEED = 4017
NAME = "The Desert Is Leaking"
DESCRIPTION = "At the edge of the desert there is a cliff, and the sand goes over it, all day and all night, in long yellow falls that do not make a sound. Somebody has come out with a broom."
ORIGIN = {
    "maker": "a desert that has run out of room",
    "today": "sand, and nothing under it",
    "needs": "a dustpan as well",
}
G0 = 456.0
H = W.frame([0.30, 0.90, -0.32], [0.84, 0.10, 0.54])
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
TOP = 560.0


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


def edge(a):
    """How far down the desert comes, on this side."""
    return 0.02 + 0.10 * math.sin(3 * a + 0.6) + 0.055 * math.sin(7 * a)


def angles(d):
    return math.atan2(d @ S2, d @ S1), math.asin(max(-1.0, min(1.0, d @ UP)))


def dune(a, lat):
    s = 9.0 * lat + 0.9 * math.sin(2 * a) + 0.4 * math.sin(5 * a + 1)
    t = (s / math.tau) % 1.0
    return (t / 0.72 if t < 0.72 else (1 - t) / 0.28), t < 0.72    # a long back and a short face


def desert(w):
    m = 21
    for h in range(m):
        for_n = max(6, round(math.tau * TOP * math.cos(0.16 + 1.40 * (h + 0.5) / m) / 62))
        for i in range(for_n):
            a = math.tau * (i + 0.5 * (h % 2)) / for_n
            e = edge(a)
            f0, f1 = h / m, (h + 1) / m
            l0, l1 = e + (1.53 - e) * f0, e + (1.53 - e) * f1
            lat = (l0 + l1) / 2
            q, back = dune(a, lat)
            fade = min(1.0, 5 * (f0 + f1) / 2)
            H = lambda l: TOP + 34 * dune(a, l)[0] * fade
            p0, p1 = spot(a, l0) * H(l0), spot(a, l1) * H(l1)
            r = (p0 + p1) / 2
            v = W.unit(p1 - p0)
            t = W.unit(np.cross(UP, spot(a, lat)))
            n = W.unit(np.cross(t, v))
            n = n if n @ r > 0 else -n
            w.part = "dune"
            wide = math.tau * TOP * math.cos(lat) / for_n * 0.96
            w.plate(r, n, t, (min(np.linalg.norm(p1 - p0), 74) * 0.95, 12, wide), C if back else B)
            if (i + 3 * h) % 13 == 0:
                w.sow(r + n * 8, n, W.CLIMB)


def cliff(w):
    n = 46
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        d = spot(a, edge(a) - 0.03)
        if pour(a) > 0.35:
            continue
        for j in range(3):
            w.part = "cliff"
            r = 480 + 31 * j
            out = d * r - UP * (6 + 9 * ((i * 5 + j * 3) % 4))
            w.plate(out, W.unit(d * 0.35 - UP), d, (40, 14, 30), (W.BLUE, B, W.BLUE)[(i + j) % 3])


FALLS = 11


def pour(a):
    k = a / math.tau * FALLS
    x = abs((k % 1.0) - 0.5) * 2                                  # nothing in the middle of a fall
    return max(0.0, 1 - x / 0.42)


def falls(w):
    """It is quite slow. It has been at it since before there was anybody to look."""
    for k in range(FALLS):
        a0 = math.tau * (k + 0.5) / FALLS
        wide = 4 + (k * 5) % 3
        for x in range(wide):
            a = a0 + (x - (wide - 1) / 2) * 0.052
            e = edge(a)
            n = 9
            pts = []
            for j in range(n + 1):
                t = j / n
                lat = e - 0.035 - 0.30 * t ** 0.62 - 0.12 * t * t
                r = (TOP + 9) + 30 * math.sin(min(1.0, 2.4 * t) * math.pi / 2) - (TOP + 39 - 474) * t ** 2.1
                pts.append(spot(a, lat) * r)
            for j, (p, q) in enumerate(zip(pts, pts[1:])):
                v = W.unit(q - p)
                s = W.unit(np.cross(UP, p))
                w.part = "fall"
                w.plate((p + q) / 2, W.unit(np.cross(s, v)), v, (24, 8, np.linalg.norm(q - p) * 0.93), C if (x + j) % 4 else A)
        d = spot(a0, edge(a0) - 0.50)                             # a heap at the bottom, sliding into the water
        x, y = W.tangent_pair(d)
        for j in range(15):
            b = 2.399963 * j
            r = 25 * math.sqrt(j)
            o = x * math.cos(b) + y * math.sin(b)
            q = W.unit(d * 470 + o * r)
            w.part = "heap"
            w.plate(q * (506 - 0.36 * r), W.unit(d + o * 0.42), np.cross(d, o), (36, 9, 36), C)


def sea(w):
    def rise(d):
        a, lat = angles(d)
        return 460 + 9 * math.sin(13 * lat + 2 * math.sin(3 * a))

    def paint(d, i, h):
        a, lat = angles(d)
        if lat > edge(a) - 0.04:
            return None if (i + h) % 2 else ("under", W.BLUE, False, 0)
        s = math.sin(13 * lat + 2 * math.sin(3 * a))
        return ("sea", A if s > 0.25 else W.BLUE if s > -0.6 else B, (i * 2 + h) % 5 == 0, 0)
    ground(w, rise, 34, paint)


def sweeping(w):
    """He started at eight."""
    for k, a in enumerate((0.95, 2.62, 4.4)):
        lat = edge(a) + 0.075
        d = spot(a, lat)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (TOP + 26)
        w.part = "sweeper"
        person(w, c, W.unit(d + f * 0.2), f, (A, W.BLUE, A)[k], B, (1.2, 1.6), 1.05)
        w.part = "broom"
        bar(w, c + d * 84 + f * 24 + s * 8, c + d * 12 + f * 78, 3, 7, W.BLUE)
        w.plate(c + d * 8 + f * 84, W.unit(d + f * 0.3), s, (22, 9, 48), A)
    for k in range(3):                                            # and there was a house here, and there still is
        a = 1.7 + 2.0 * k
        lat = 0.62 + 0.12 * k
        d = spot(a, lat)
        f = turned(d, W.unit(UP + np.cross(UP, d)))
        s = np.cross(d, f)
        u = W.unit(d + s * 0.22)
        s = np.cross(u, turned(u, f))
        c = d * (TOP + 34)
        w.part = "house"
        for z in (-1, 1):
            w.plate(c + s * z * 37 + u * 21, s, f, (62, 8, 88), A)
            w.plate(c + f * z * 46 + u * 21, f, s, (62, 8, 66), A)
            w.plate(c + s * z * 24 + u * 70, W.unit(u + s * z * 0.9), f, (64, 8, 110), W.BLUE)
        w.plate(c + u * 96 + f * 30, s, u, (16, 16, 38), B)
    for k in range(9):                                            # camels, going the other way
        a = 5.2 + 0.115 * k
        lat = 0.42 + 0.05 * math.sin(k)
        d = spot(a, lat)
        f = turned(d, spot(a + 0.1, lat) - d)
        s = np.cross(d, f)
        c = d * (TOP + 38)
        w.part = "camel"
        w.plate(c + d * 40, d, f, (25, 22, 58), A)
        for x in (-13, 13):
            w.plate(c + d * 58 + f * x, f, d, (17, 17, 15), A)
        w.plate(c + d * 58 + f * 40, s, W.unit(d + f * 0.5), (11, 11, 42), A)
        w.plate(c + d * 79 + f * 58, d, f, (13, 13, 27), A)
        for x in (-22, 22):
            for z in (-1, 1):
                w.plate(c + d * 13 + f * x + s * z * 8, s, d, (7, 7, 36), A)


def boats(w):
    for k in range(6):
        a = math.tau * k / 6 + 0.4
        d = spot(a, -0.86 - 0.1 * (k % 2))
        f = turned(d, np.cross(UP, d))
        s = np.cross(d, f)
        c = d * 474
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + s * z * 14 + d * 10, W.unit(s * z - d * 0.4), f, (22, 6, 82), W.BLUE)
        w.plate(c + d * 12 - f * 41, f, s, (22, 6, 30), W.BLUE)
        w.plate(c + d * 70, s, d, (6, 6, 122), W.BLUE)
        for j in range(4):
            w.part = "sail"
            w.plate(c + d * (40 + 24 * j) - f * (32 - 7 * j), s, f, (22, 4, 58 - 14 * j), B)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sweeping(w)
    falls(w)
    desert(w)
    cliff(w)
    boats(w)
    sea(w)
    core(w)
    air.fill(w, "star", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="camel")
    land.first(w, "broom", "sweeper", "camel", "house", "fall", "heap", "sail", "boat", "dune", "cliff", "sea", "under", "core")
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
    "whole": look(S1 * 820 + UP * 420 + S2 * 660, UP * 60, 104, UP),
    "fall": look(spot(math.tau * 1.5 / FALLS + 0.42, -0.30) * 720, spot(math.tau * 1.5 / FALLS, -0.12) * 540, 100, spot(math.tau * 1.5 / FALLS, 0.6)),
    "behind": look(spot(math.tau * 4.5 / FALLS - 0.24, -0.20) * 530, spot(math.tau * 4.5 / FALLS + 0.2, -0.16) * 560, 108, spot(math.tau * 4.5 / FALLS, 0.6)),
    "broom": look(spot(0.62, 0.30) * 740, spot(0.95, 0.10) * 610, 98, spot(0.8, 0.4)),
    "dunes": look(spot(5.0, 0.62) * 690, spot(5.7, 0.44) * 590, 104, spot(5.3, 0.55)),
    "far": look(-S1 * 860 - UP * 330 + S2 * 540, UP * 60, 108, UP),
}
PARTS = {"nucleus": "Palms", "membrane": "Wagontrain", "cytoplasm": ("Mirage", "funnel"), "sky": "Cameltrain"}
FLORA = [
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamyphorus", "Charge", 4), ("Cordylus", "Mass", 4), ("Phrynosoma", "Time", 4), ("Orycteropus", "Space", 4), ("Hapalochlaena", "Mass", 4))]
HIVES = []
