"""A field of wheat flattened in the night into rings and rings of rings, by two men with a plank.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itwasnotus"
SEED = 4046
NAME = "It Was Not Us"
DESCRIPTION = "It is as neat as a clock and as big as a village, and people have come from all over to stand in the middle of it and feel something. Two men behind it have a plank, and they are trying not to laugh. And now somebody else has come to look, from rather further away."
ORIGIN = {
    "maker": "two men, a plank, a piece of string and a hat with a wire on it",
    "today": "a message, to nobody, from Dave",
    "needs": "everybody to have a wonderful time",
}
G0 = 456.0
H = W.frame([0.18, 0.95, 0.26], [0.70, 0.20, 0.69])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z
R = 470.0
TALL = 62.0


def polar(d):
    return math.acos(max(-1.0, min(1.0, d @ UP))), math.atan2(d @ S2, d @ S1)


def place(t, b, r=1.0):
    return (UP * math.cos(t) + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sin(t)) * r


SPOTS = [(0.0, 0.0, 0.25)]
for _q in range(6):
    for _j, (_t, _r) in enumerate(((0.60, 0.19), (1.03, 0.135), (1.33, 0.085))):
        SPOTS.append((_t, math.tau * _q / 6 + 0.13 * _j, _r))


def flat(d):
    """0 is standing. Anything else is which ring it is in."""
    t, b = polar(d)
    for k, (tt, bb, r) in enumerate(SPOTS):
        e = np.linalg.norm(d - place(tt, bb))
        if e < r:
            return k + 1
    if 1.50 < t < 1.60:
        return 51
    for q in range(6):                                            # the paths that join them
        for j in range(3):
            p = place(*(SPOTS[0] if j == 0 else SPOTS[3 * q + j])[:2])
            o = place(*SPOTS[1 + 3 * q + j][:2])
            L = np.linalg.norm(o - p)
            v = (o - p) / L
            x = (d - p) @ v
            if 0 < x < L and np.linalg.norm(d - p - v * x) < 0.034:
                return 60
    return 0


def field(w):
    n = 2500
    lie = {}
    for k in range(n):
        z = 1 - 2 * (k + 0.5) / n
        b = 2.399963 * k
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        t, a = polar(d)
        if t > 1.86:
            continue
        g = flat(d)
        if 0 < g < 50:
            continue
        if g:
            f = turned(d, np.cross(UP, d) + S1 * 1e-4)
            w.part = "lying"
            w.plate(d * (R + 3), W.unit(d + f * 0.12), f, (25, 6, 34), A)
        else:
            f = turned(d, S1 + S2 * 0.3)
            w.part = "wheat"
            w.plate(d * (R + TALL), W.unit(d + f * 0.18 * math.sin(9 * a + 5 * t)), f, (30, 9, 32), C)
            e = 0.052
            if any(flat(W.unit(d + turned(d, W.unit(v)) * e)) for v in (S1, S2, UP, -S1, -S2, -UP)):
                w.part = "stalk"
                w.plate(d * (R + TALL / 2 - 4), f, d, (24, 7, TALL - 14), C if k % 2 else W.BLUE)


def rings(w):
    """One of them stood in the middle and held the string."""
    for k, (t, b, r) in enumerate(SPOTS):
        c = place(t, b)
        x = turned(c, S1 + S2 * 0.2)
        y = np.cross(c, x)
        m = max(2, round(r * R / 25))
        for i in range(m):
            rr = r * (i + 0.5) / m
            n = max(3, round(math.tau * rr * R / 34))
            for j in range(n):
                e = math.tau * (j + 0.5 * (i % 2)) / n
                o = x * math.cos(e) + y * math.sin(e)
                d = c * math.cos(rr) + o * math.sin(rr)
                f = np.cross(c, o) * (1 if k % 2 else -1)
                w.part = "lying"
                w.plate(d * (R + 3), W.unit(d + f * 0.10), f, (r * R / m * 0.93, 6, math.tau * math.sin(rr) * R / n * 0.93), (A, W.BLUE)[(m - 1 - i) % 2])


def believers(w):
    for j in range(9):                                            # ommmm
        b = math.tau * j / 9
        d = place(0.115, b)
        w.part = "person"
        person(w, d * (R + 7), d, turned(d, UP), (A, B, W.BLUE)[j % 3], (C, A, B)[j % 3], (2.75, 2.75), 0.86)
    for q in range(6):
        for j in range(2):
            t, b, r = SPOTS[1 + 3 * q + j]
            d = place(t, b)
            w.part = "person"
            person(w, d * (R + 7), d, turned(d, S1 * math.sin(q) + S2 * math.cos(q + j)), (B, A)[j], (A, C)[j], ((2.7, 0.6), (1.9, 1.9), (0.5, 0.5))[(q + j) % 3], 0.80)


BACK = 2.35


def dave(w):
    """What plank?"""
    d = place(BACK, 0.9)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 1)
    for m in (-1, 1):
        w.part = "dave"
        person(w, c + s * m * 62, d, W.unit(f + s * m * -0.5), (A, C)[m > 0], (C, B)[m > 0], (1.35, 0.7), 1.7)
    for x in (-1, 0, 1):
        w.part = "plank"
        w.plate(c + f * 50 + s * x * 80 + d * 74, W.unit(f + d * 0.3), s, (30, 11, 77), C)
    for m in (-1, 1):                                             # with string on it
        p, q = c + f * 52 + s * m * 112 + d * 84, c + f * 20 + s * m * 40 + d * 168
        w.part = "string"
        bar(w, p, q, 3, 6, W.BLUE)
    for j in range(15):                                           # that is the hedge that they are behind
        for h in range(2):
            e = place(1.93 + 0.03 * h, 0.9 - 0.62 + 1.24 * (j + 0.5 * h) / 15)
            w.part = "hedge"
            w.plate(e * (R + 26 + 32 * h), W.unit(turned(e, UP) + e * 0.2), turned(e, np.cross(UP, e)), (38, 34, 38), B)


def visitors(w):
    """We have never seen anything like it."""
    c = UP * 985 + S1 * 150
    u = W.unit(UP + S1 * 0.24)
    x = turned(u, S1)
    y = np.cross(u, x)
    for r, z, n, wide, tip, hue in ((132, 0, 22, 66, 0.35, A), (132, -13, 22, 66, -0.35, B), (66, 17, 12, 62, 0.42, W.BLUE), (62, -21, 12, 60, -0.25, C)):
        for j in range(n):
            b = math.tau * j / n
            o = x * math.cos(b) + y * math.sin(b)
            w.part = "saucer"
            w.plate(c + o * r + u * z, W.unit(u * (1 if z >= 0 else -1) + o * abs(tip)), np.cross(u, o), (wide, 7, math.tau * r / n * 0.9), hue)
    for j in range(9):
        b = math.tau * j / 9
        o = x * math.cos(b) + y * math.sin(b)
        w.part = "dome"
        w.plate(c + o * 38 + u * 48, W.unit(o + u * 0.5), u, (24, 6, 46), W.BLUE)
    for m in (-1, 1):                                             # noses against the glass
        w.part = "them"
        w.plate(c + u * 46 + y * m * 13, y, u, (17, 14, 44), C)
        w.plate(c + u * 76 + y * m * 13, u, x, (24, 21, 26), C)
    p = c - u * 34
    for k in range(20):                                           # and a light, so that they can see it properly
        t = (k + 0.5) / 20
        b = 2.399963 * k
        o = x * math.cos(b) + y * math.sin(b)
        q = p + (UP * 560 - p) * t
        w.part = "beam"
        w.plate(q + o * (30 + 46 * t), o, W.unit(UP * 560 - p), (7, 5, 60), A if k % 2 else W.BLUE)


def back(w):
    def paint(d, i, h):
        if polar(d)[0] < 1.84:
            return ("soil", B if (i + h) % 2 else W.BLUE, False, 0)
        return ("grass", B if (i + h) % 3 else W.BLUE, (i * 2 + h) % 2 == 0 and np.linalg.norm(d - place(BACK, 0.9)) > 0.34, 0)
    ground(w, lambda d: R - 14, 36, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dave(w)
    believers(w)
    visitors(w)
    rings(w)
    field(w)
    back(w)
    core(w)
    air.fill(w, "star", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="sheep")
    land.first(w, "person", "dave", "plank", "string", "them", "dome", "saucer", "beam", "stalk", "wheat", "lying", "hedge", "soil", "grass", "core")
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
    "whole": look(UP * 1130 + S1 * -330 + S2 * 120, UP * 300, 104, S1),
    "in": look(place(0.44, 0.10, 560), place(0.0, 0.0, 520), 104, place(0.3, 0.1)),
    "row": look(place(1.40, 0.95, 600), place(0.80, 0.55, 490), 104, place(1.1, 0.8)),
    "dave": look(place(BACK - 0.05, 0.9 + 0.62, 680), place(BACK, 0.9, 540), 104, place(BACK, 1.2)),
    "up": look(place(0.12, 3.4, 640), UP * 960 + S1 * 140, 104, S1 * -1),
    "far": look(S1 * 1000 + UP * 480 + S2 * 420, UP * 180, 104, UP),
}
PARTS = {"nucleus": "Hats", "membrane": "Notscared", "cytoplasm": ("Threshing", "even"), "sky": "Onemorefurrow"}
FLORA = [
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Opisthocomus", "Charge", 4), ("Cicada", "Time", 5), ("Toucan", "Space", 4), ("Actias", "Mass", 4), ("Acherontia", "Charge", 4))]
HIVES = []
