"""Four radio masts half a mile tall and as thin as ladders, held up by nothing but wires that do not agree.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wouldliketoliedown"
SEED = 3900
NAME = "It Would Like to Lie Down"
DESCRIPTION = "It is half a mile tall and you could put your arms round it. It has no legs. It comes down to a point at the bottom, like a pencil, and it stands on a china ball the size of a grapefruit. What it would like to do is lie down. But there are fifteen wires, and each of them is pulling it over a different way, and none of them will give in, and so it stands there, and hums. It is sending out the shipping forecast. Once a month Dilys goes up in a lift the size of a cupboard to change the bulb, and takes a flask. She says that it moves about at the top, but not in a nasty way. The cows underneath can hear the forecast in their teeth."
ORIGIN = {
    "maker": "something to say, and a long way to say it",
    "today": "a pencil that stands on its point",
    "needs": "fifteen wires that cannot agree",
}
G0 = 456.0
H = W.frame([0.15, 0.97, -0.19], [0.96, -0.09, 0.27])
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


MASTS = [W.unit(X * a + Y * b + Z * c) for a, b, c in ((0.05, 1, 0.08), (0.94, -0.33, 0.05), (-0.47, -0.30, 0.82), (-0.44, -0.36, -0.82))]
TOPS = (1085.0, 1020.0, 1050.0, 990.0)
HUES = (C, B, A, C)


def rise(d):
    a = min(math.acos(max(-1, min(1, d @ m))) for m in MASTS)
    return 474 + 11 * math.sin(6 * (d @ X) + 3 * (d @ Z)) * math.sin(5 * (d @ Y) + 1) * smooth(0.1, 0.4, a)


def fields(w):
    """Fields, with hedges round them, and one ploughed."""
    def paint(d, i, h):
        q, t = math.atan2(d @ Z, d @ X), d @ Y
        a, b = math.floor(4.5 * q / math.pi + 0.35 * math.sin(3 * t)), math.floor(3.4 * t + 0.25 * math.sin(4 * q))
        fa, fb = (4.5 * q / math.pi + 0.35 * math.sin(3 * t)) % 1, (3.4 * t + 0.25 * math.sin(4 * q)) % 1
        if min(fa, 1 - fa) < 0.06 or min(fb, 1 - fb) < 0.07:
            return ("hedge", A, i % 2 == 0, -8)
        kind = (a * 5 + b * 3) % 7
        if kind == 0:
            return ("plough", C if h % 2 else B, 0, 0)
        if kind == 3:
            return ("crop", B, 0, 0)
        return ("grass", W.BLUE, i % 6 == 0, 0)
    ground(w, rise, 48, paint)


def rope(w, a, b, n, hue, fat=6, drop=0.0):
    pts = [a + (b - a) * i / n - W.unit(a) * drop * math.sin(math.pi * i / n) for i in range(n + 1)]
    for x, y in zip(pts, pts[1:]):
        t = W.unit(y - x)
        w.plate((x + y) / 2, W.tangent_pair(t)[0], t, (fat, fat, np.linalg.norm(y - x) * 0.96), hue)


def masts(w):
    for k, (m, top, hue) in enumerate(zip(MASTS, TOPS, HUES)):
        x, y = W.tangent_pair(m)
        dirs = [x * math.cos(math.tau * j / 3) + y * math.sin(math.tau * j / 3) for j in range(3)]
        base = 486.0
        n = 26
        w.part = "foot"
        w.plate(m * 480, m, x, (60, 18, 60), W.BLUE)
        w.plate(m * 498, x, m, (17, 17, 15), A if hue is not A else C)
        for h in range(n):                                        # three thin legs, and a zigzag between them
            r = base + 30 + (top - base - 30) * (h + 0.5) / n
            L = (top - base - 30) / n
            a = 15 * min(1, 0.25 + h / 3)
            band = hue if (h // 4) % 2 == 0 else W.BLUE           # painted in bands, so that you do not fly into it
            for e in dirs:
                w.part = "mast"
                w.plate(m * r + e * a, e, m, (8, 8, L * 0.97), band)
            for j in range(3):
                e, g = dirs[j], dirs[(j + 1) % 3]
                f = W.unit(e + g)
                s = W.unit(g - e)
                v = W.unit(m * L * 0.8 + s * a * (1.5 if h % 2 else -1.5))
                w.part = "brace"
                w.plate(m * r + f * a * 0.5, f, v, (4, 4, L * 0.78), band)
        w.part = "lamp"
        for h in range(3):
            w.plate(m * (top - 7 + (h - 2) * (top - base) / 3), x, m, (28, 28, 20), C if hue is not C else B)
        w.plate(m * (top + 30), x, m, (7, 7, 44), hue)
        for h in range(5):                                        # fifteen wires
            r = base + (top - base) * (h + 1) / 5.3
            reach = (0.42, 0.42, 0.70, 0.70, 0.88)[h]
            for j, e in enumerate(dirs):
                g = W.unit(e + W.unit(np.cross(m, e)) * 0.0)
                d = W.unit(m * math.cos(reach) + g * math.sin(reach))
                a, b = m * r + e * 18, d * (rise(d) + 22)
                w.part = "wire"
                N = max(6, round(np.linalg.norm(b - a) / 62))
                rope(w, a, b, N, hue if h % 2 == 0 else W.BLUE, 5, 14)
                for i in (1, 2):                                  # with china eggs on them
                    p = a + (b - a) * (0.25 * i) - W.unit(a) * 14 * math.sin(math.pi * 0.25 * i)
                    w.part = "egg"
                    w.plate(p, W.tangent_pair(W.unit(b - a))[0], W.unit(b - a), (15, 15, 21), A if hue is not A else B)
                if h in (1, 3, 4):
                    w.part = "block"
                    w.plate(d * (rise(d) + 27), d, g, (34, 24, 52), W.BLUE)


def waves(w):
    """And what it is saying."""
    for k, (m, top, hue) in enumerate(zip(MASTS, TOPS, HUES)):
        x, y = W.tangent_pair(m)
        for j in range(6):
            R = 62 + 58 * j
            r = top - 26 - 5.0 * j * j - 14 * j
            n = 12 + 7 * j
            for i in range(n):
                if (i + 2 * j) % 7 == 0:
                    continue
                a = math.tau * i / n
                e = x * math.cos(a) + y * math.sin(a)
                w.part = "wave"
                w.plate(m * r + e * R, W.unit(e + m * (0.55 - 0.05 * j)), y * math.cos(a) - x * math.sin(a), (17 - j, 5, math.tau * R / n * 0.90), hue if j % 2 == 0 else W.BLUE)


def dilys(w):
    m, top = MASTS[0], TOPS[0]
    x, y = W.tangent_pair(m)
    w.part = "lift"
    p = m * 830 + x * 44
    for u, v in ((x, y), (y, x)):
        for z in (-1, 1):
            w.plate(p + u * z * 20 - m * 8, u, m, (38, 5, 32), A)
    w.plate(p - m * 26, m, x, (40, 6, 40), A)
    w.plate(p + m * 78, m, x, (44, 6, 44), A)
    w.part = "people"
    person(w, p - m * 22, m, x, B, C, (2.6, 0.5), 0.85)
    for k, (d0, hue) in enumerate(zip(MASTS, HUES)):              # the hut, and somebody with headphones on
        x, y = W.tangent_pair(d0)
        d = W.unit(d0 + (x * math.cos(0.5) + y * math.sin(0.5)) * 0.24)
        c, u, f, s = set_up(d, rise(d) + 2, x)
        w.part = "hut"
        block(w, c, u, f, (92, 62, 74), W.BLUE)
        for z in (-1, 1):
            w.plate(c + f * z * 20 + u * 80, W.unit(u + f * z * 0.8), s, (52, 7, 104), hue)
        w.plate(c + f * 40 + u * 26 + s * 14, f, u, (26, 5, 50), hue)
        w.part = "people"
        person(w, c + f * 92 - s * 20, u, f, (A, C, B, A)[k], hue, (0.3, 2.8), 0.9)


def cows(w):
    n = 0
    for i in range(90):
        d = W.unit(np.array([math.sin(2.4 * i), math.cos(1.9 * i + 1), math.sin(3.3 * i + 2)]))
        if min(math.acos(max(-1, min(1, d @ m))) for m in MASTS) < 0.16 or n >= 30:
            continue
        n += 1
        c, u, f, s = set_up(d, rise(d) + 5, X * math.cos(i) + Y * math.sin(1.7 * i) + Z * 0.3)
        hue = C if i % 3 else B
        w.part = "cow"
        w.plate(c + u * 44, u, f, (38, 36, 78), hue)
        w.plate(c + u * (54 if i % 2 else 22) + f * 52, f, u, (22, 24, 28), W.BLUE)
        for z in (-1, 1):
            for y in (-1, 1):
                w.plate(c + s * z * 13 + f * y * 28 + u * 12, s, u, (9, 9, 25), W.BLUE)
            w.plate(c + u * (72 if i % 2 else 40) + f * 52 + s * z * 14, f, W.unit(s * z + u), (5, 5, 15), A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    dilys(w)
    masts(w)
    waves(w)
    cows(w)
    fields(w)
    core(w)
    air.fill(w, "gulls", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="lamp")
    land.first(w, "people", "lift", "lamp", "egg", "foot", "mast", "block", "brace", "wire", "hut", "cow", "wave", "hedge", "plough", "crop", "grass", "core")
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
    "whole": look(eye(1.0, 900, 640), Y * 180, 108, Y),
    "up": look(MASTS[0] * 560 + X * 150 + Z * 60, MASTS[0] * 980, 106, X),
    "dilys": look(MASTS[0] * 900 + W.tangent_pair(MASTS[0])[0] * 230 + W.tangent_pair(MASTS[0])[1] * 70, MASTS[0] * 850, 84, MASTS[0]),
    "wires": look(W.unit(MASTS[1] + MASTS[2] * 0.75) * 760, MASTS[1] * 720, 104, MASTS[1]),
    "cows": look(W.unit(MASTS[3] + MASTS[1] * 0.55) * 580, MASTS[3] * 640, 104, MASTS[3]),
    "top": look(MASTS[2] * 1060 + X * 200, MASTS[2] * 520, 104, Y),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Itisforyou", "cytoplasm": ("Filament", "layers"), "sky": "Giraffes"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Shark", "Mass", 2), ("Chelmon", "Time", 4), ("MoleCricket", "Charge", 4), ("SpinyLobster", "Space", 4), ("Solaster", "Mass", 4))]
HIVES = []
