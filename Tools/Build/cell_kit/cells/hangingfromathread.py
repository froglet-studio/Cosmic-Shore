"""A bridge with no road, only a hanging platform on wires which carries six cars across the river.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hangingfromathread"
SEED = 3945
NAME = "It Is a Bridge and Also a Ferry"
DESCRIPTION = "A transporter bridge with two tall towers and a high beam, and a little platform hanging on wires with cars and a bicycle on it, while a ship goes under."
ORIGIN = {
    "maker": "a road that was in the way of the ships",
    "today": "half a bridge, going backwards and forwards",
    "needs": "a very long thread",
}
G0 = 456.0
H = W.frame([0.14, 0.24, 0.96], [0.20, 0.95, -0.22])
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


TOP = 1010.0

BRIDGES = (0.0, 2.6)

def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)


def rise(d):
    a = abs(math.asin(max(-1, min(1, float(d @ Y)))))
    return 466 + 36 * smooth(0.30, 0.36, a) + 4 * math.sin(7 * (d @ X)) * math.sin(6 * (d @ Z)) * smooth(0.5, 0.8, a)


def bar(w, a, b, n, th, team, other=None):
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def bridge(w, q, at, hue, two):
    """There are two towers. There is no road."""
    e, s = frame(q)
    wide = 330
    for z in (-1, 1):                                             # a tower with its feet apart
        foot = [e * 452 + Y * z * (wide + x * 58) + s * g * 74 for x in (-1, 1) for g in (-1, 1)]
        head = [e * TOP + Y * z * (wide + x * 24) + s * g * 40 for x in (-1, 1) for g in (-1, 1)]
        for a, b in zip(foot, head):
            w.part = "tower"
            bar(w, a, b, 9, 19, hue)
        for h in range(5):
            t0, t1 = (h + 0.25) / 5.2, (h + 1.1) / 5.2
            for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)):
                p = foot[a] * (1 - t0) + head[a] * t0
                r = foot[b] * (1 - t0) + head[b] * t0
                p2 = foot[b] * (1 - t1) + head[b] * t1
                g = W.unit(r - p)
                w.part = "brace"
                bar(w, p + g * 16, r - g * 16, 1, 11, W.BLUE)
                g = W.unit(p2 - p)
                out = W.unit(np.cross(g, e))
                w.plate((p + p2) / 2 + out * 2, out, g, (9, 7, np.linalg.norm(p2 - p) * 0.72), W.BLUE if h % 2 else two)
    n = 21
    span = 2 * wide + 210                                         # and a very high thing between them, for nobody
    for g in (-1, 1):
        for i in range(n):
            y = -span / 2 + span * (i + 0.5) / n
            w.part = "beam"
            w.plate(e * (TOP + 22) + s * g * 48 + Y * y, s, Y, (15, 14, span / n * 0.94), hue)
            w.plate(e * (TOP + 86) + s * g * 48 + Y * y, s, Y, (15, 14, span / n * 0.94), hue)
            w.part = "lattice"
            w.plate(e * (TOP + 54) + s * g * 48 + Y * y, s, W.unit(e * (1 if i % 2 else -1) * 44 + Y * span / n), (9, 8, 47), W.BLUE if i % 4 < 2 else two)
    for i in range(n):
        y = -span / 2 + span * (i + 0.5) / n
        w.part = "beam"
        if i % 2 == 0:
            w.plate(e * (TOP + 18) + Y * y, e, s, (13, 9, 76), W.BLUE)
    y = Y * at                                                    # that is it. That is the bridge.
    w.part = "trolley"
    w.plate(e * (TOP - 4) + y, e, Y, (112, 11, 150), two)
    for g in (-1, 1):
        for x in (-2, -1, 1, 2):
            a = e * (TOP - 14) + y + s * g * 46 + Y * x * 26
            b = e * 652 + y + s * g * 62 + Y * x * 50
            w.part = "wire"
            bar(w, a, b, 6, 5.5, two if abs(x) == 2 else W.BLUE)
    deck = e * 560 + y
    w.part = "deck"
    for i in range(5):
        w.plate(deck + Y * (-96 + 48 * i), e, s, (45, 13, 172), hue if i % 2 else two)
    for g in (-1, 1):
        for x in range(5):
            w.part = "rail"
            w.plate(deck + s * g * 82 + Y * (-96 + 48 * x) + e * 28, s, e, (8, 8, 40), W.BLUE)
            w.plate(deck + s * g * 82 + Y * (-96 + 48 * x) + e * 53, s, Y, (9, 9, 45), hue)
    for g in (-1, 1):                                             # the little house for whoever drives it
        w.part = "cabin"
        w.plate(e * 652 + y + s * g * 62, s, Y, (26, 12, 214), hue)
    for i, (g, x) in enumerate(((-1, -60), (1, -60), (-1, 34), (1, 34))):
        car(w, deck + s * g * 36 + Y * x + e * 8, e, Y, (A, C, B, W.BLUE)[(i + (hue == C)) % 4])
    bicycle(w, deck + Y * 100 + e * 8, e, s)


def car(w, c, u, f, hue):
    s = np.cross(u, f)
    w.part = "car"
    w.plate(c + u * 17, u, f, (34, 17, 66), hue)
    w.plate(c + u * 34 - f * 4, u, f, (29, 14, 34), W.BLUE if hue != W.BLUE else A)
    for z in (-1, 1):
        for x in (-20, 20):
            w.part = "wheel"
            w.plate(c + u * 7 + f * x + s * z * 20, s, f, (13, 5, 13), B if hue != B else C)


def bicycle(w, c, u, f):
    """It is thruppence for a bicycle."""
    s = np.cross(u, f)
    for x in (-24, 24):
        for j in range(8):
            o = u * math.cos(math.tau * j / 8) + f * math.sin(math.tau * j / 8)
            w.part = "bicycle"
            w.plate(c + u * 18 + f * x + o * 15, o, np.cross(s, o), (4, 4, 11), C)
    w.plate(c + u * 34, s, f, (4, 4, 40), A)
    w.part = "people"
    person(w, c + u * 6 - s * 22, u, f, A, C, (1.2, 0.6), 0.72)


def queues(w):
    """And everybody else is waiting."""
    for q in BRIDGES:
        for z in (-1, 1):
            for i in range(7):
                lat = z * (0.88 + 0.135 * i)
                p = q + 0.055 * (1 if z > 0 else -1)
                d = dirn(p, lat)
                f = W.unit(-Y * z + d * (Y @ d) * z)
                c = d * (rise(d) + 7)
                if i in (3, 5):
                    w.part = "people"
                    person(w, c, d, f, (A, C, B)[(i + (z > 0)) % 3], W.BLUE, (0.5, 2.6) if i == 3 else (0.4, 0.4), 0.85)
                else:
                    car(w, c, d, f, (C, A, B, W.BLUE)[(i + (z > 0)) % 4])


def ships(w):
    """Hoot."""
    for k, q in enumerate((0.50, 3.62)):
        d, f = frame(q)
        s = np.cross(d, f)
        c = d * 470
        for i in range(9):
            x = -168 + 42 * i
            wide = 64 * (1 - max(0, (x - 40) / 170) ** 2 * 0.8)
            for z in (-1, 1):
                for h in range(2):
                    w.part = "ship"
                    w.plate(c + f * x + s * z * (wide - 8 + 9 * h) + d * (24 + 34 * h), W.unit(s * z - d * 0.25 + f * (0.6 if x > 60 else 0)), f, (33, 10, 41), (C, B)[k] if h else W.BLUE)
            w.part = "shipdeck"
            w.plate(c + f * x + d * 66, d, s, (38, 8, 2 * wide - 22), W.BLUE if i % 2 else A)
        for h in range(3):
            for z in (-1, 1):
                w.part = "bridgehouse"
                w.plate(c - f * 84 + s * z * (42 - 7 * h) + d * (88 + 35 * h), s, f, (32, 9, 100 - 22 * h), A if h % 2 else W.BLUE)
                w.plate(c - f * (84 + z * (50 - 11 * h)) + d * (88 + 35 * h), f, s, (32, 9, 72 - 14 * h), A if h % 2 else W.BLUE)
        for j in range(8):
            o = f * math.cos(math.tau * j / 8) + s * math.sin(math.tau * j / 8)
            for h in range(2):
                w.part = "funnel"
                w.plate(c - f * 84 + o * 21 + d * (200 + 32 * h), o, d, (16, 7, 30), (B, C)[k] if h == 0 else W.BLUE)


def banks(w):
    for i in range(44):
        q = math.tau * (i // 2) / 22 + 0.1
        z = 1 if i % 2 else -1
        if min(abs(math.sin((q - b) / 2)) for b in BRIDGES) < 0.17:
            continue
        for row in range(2):
            d = dirn(q, z * (0.56 + 0.30 * row))
            c = d * (rise(d) + 5)
            f = W.unit(-Y * z + d * (Y @ d) * z)
            if (i + row) % 3 == 0:
                round_tree(w, c, d, 1.0, (A, B, C)[i % 3])
            else:
                cottage(w, c, d, f, 1.0, (C, B, A)[(i + row) % 3], (B, A, C)[(i + row) % 3])
    for i in range(28):
        d = dirn(math.tau * i / 28 + 0.05, (0.42 if i % 2 else -0.42))
        w.sow(d * (rise(d) + 2), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def country(w):
    def paint(d, i, h):
        a = abs(math.asin(max(-1, min(1, float(d @ Y)))))
        if a < 0.31:
            return ("river", A if (2 * i + h) % 5 < 2 else W.BLUE, False, 0)
        if a < 0.40:
            return ("wharf", C, False, 0)
        return ("grass", B if (i + h) % 3 == 0 else W.BLUE, a > 0.95 and (i + h) % 3 == 0, 0)
    ground(w, rise, 30, paint)


def bridges(w):
    bridge(w, BRIDGES[0], -70, C, A)
    bridge(w, BRIDGES[1], 120, B, A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bridges(w)
    ships(w)
    queues(w)
    banks(w)
    country(w)
    core(w)
    air.fill(w, "case", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="car")
    land.first(w, "people", "bicycle", "car", "wheel", "deck", "rail", "cabin", "wire", "trolley", "tower", "beam", "brace", "lattice", "funnel", "bridgehouse", "ship", "shipdeck", "house", "roof", "trunk", "leaf", "river", "wharf", "grass", "core")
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
    "whole": look(frame(0.62)[0] * 1090 + Y * 260, frame(0.05)[0] * 640, 106, frame(0.1)[0]),
    "under": look(frame(0.52)[0] * 790, frame(-0.05)[0] * 760, 108, frame(0.2)[0]),
    "deck": look(frame(0.33)[0] * 690 + Y * 60, frame(0.0)[0] * 590 - Y * 70, 104, frame(0.1)[0]),
    "beam": look(frame(-0.16)[0] * 1010 - Y * 470, frame(0.02)[0] * 960 + Y * 120, 106, frame(0)[0]),
    "wait": look(dirn(0.2, 1.18) * 660, dirn(0, 0.45) * 640, 106, dirn(0.1, 0.8)),
    "far": look(frame(1.9)[0] * 1060 - Y * 330, frame(2.4)[0] * 420, 106, Y),
}
PARTS = {"nucleus": "Railway", "membrane": "Cranes", "cytoplasm": ("Fare", "streams"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Salamander", "Space", 4), ("Calopteryx", "Time", 4), ("Sturgeon", "Charge", 4), ("Cygnus", "Mass", 4), ("Gerris", "Mass", 4))]
HIVES = []
