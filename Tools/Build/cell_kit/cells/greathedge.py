"""A hedge eleven hundred miles long that was grown right across a country to stop people carrying salt.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "greathedge"
SEED = 4064
NAME = "They Grew It to Stop the Salt"
DESCRIPTION = "It is fourteen feet high and made of thorns, and there is a man every mile."
ORIGIN = {
    "maker": "a tax on salt, and a country without a wall",
    "today": "eleven hundred miles of thorns",
    "needs": "somebody to climb over it",
}
G0 = 456.0
H = W.frame([0.20, 0.93, 0.30], [0.90, 0.10, 0.42])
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
R = 474.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def line(t):
    """It goes round every village, because every village asked."""
    return 0.24 * math.sin(2 * t + 0.5) + 0.17 * math.sin(5 * t) + 0.04 * math.sin(11 * t)


def rise(d):
    t, y = away(d)
    return R + 24 * math.sin(3 * t + 2.2 * y) + 12 * math.sin(6 * y - 2 * t)


GATES = [0.10 + math.tau * k / 6 for k in range(6)]


def spot(t, a=0.0):
    d = at(t, line(t) + a)
    v = turned(d, at(t + 0.01, line(t + 0.01) + a) - d)
    return d, v, np.cross(d, v)


def ring_near(t):
    return min(abs(math.atan2(math.sin(t - g), math.cos(t - g))) for g in GATES)


def hedge(w):
    n = 128
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        if ring_near(t) < 0.075:
            continue
        d, v, s = spot(t)
        a, b = spot(math.tau * i / n)[0], spot(math.tau * (i + 1) / n)[0]
        L = np.linalg.norm(b - a) * R
        g = rise(d)
        for m in (-1, 1):
            for h in range(3):
                w.part = "hedge"
                w.plate(d * (g + 24 + 43 * h) + s * m * (25 - 4 * h + 4 * math.sin(3 * i + h)), W.unit(s * m + d * 0.12), v, (40, 11, L * 0.95), B if (i + h) % 4 else W.BLUE)
                w.part = "thorn"
                w.plate(d * (g + 30 + 43 * h) + s * m * (47 - 4 * h), v, W.unit(s * m + d * 0.5 * math.sin(2 * i + h) + v * 0.4 * math.cos(i)), (7, 7, 27), C)
        w.part = "hedge"
        w.plate(d * (g + 141), d, v, (40, 14, L * 0.95), B if i % 3 else W.BLUE)
        w.part = "thorn"
        for x in (-1, 1):
            w.plate(d * (g + 164) + v * x * L * 0.25, v, W.unit(d + s * 0.6 * math.sin(3 * i + x)), (7, 7, 30), C)
        w.part = "path"                                           # and a path along it, to walk up and down
        e = W.unit(d * R + s * 82)
        w.plate(e * (rise(e) + 7), e, v, (42, 8, L * 0.95), W.BLUE if i % 2 else A)


def gates(w):
    for k, t in enumerate(GATES):
        d, v, s = spot(t)
        g = rise(d)
        c = d * g
        w.part = "gate"
        for x in (-1, 1):
            for h in range(4):
                for o, u in ((s, v), (v, s)):
                    for m in (-1, 1):
                        w.plate(c + v * x * 58 + d * (23 + 44 * h) + o * m * 21, o, u, (41, 7, 46 if o is s else 33), A if h % 2 else W.BLUE)
            w.plate(c + v * x * 58 + d * 190, d, v, (54, 10, 54), C)
        w.plate(c + d * 158, d, v, (34, 16, 66), A)
        w.part = "bar"                                            # nothing to declare
        w.plate(c + s * 32 + d * 38 + v * 2, d, v, (9, 9, 66), C)
        e = W.unit(c + s * 62 - v * 6)
        w.part = "person"
        person(w, e * (rise(e) + 12), e, s, A, C, (2.8, 1.5), 1.0)
        for j in range(5):                                        # it has been the same queue since Monday
            a = 0.27 + 0.13 * j
            e, _, z = spot(t + 0.02 * math.sin(2 * j), a)
            f = turned(e, d - e)
            q = e * (rise(e) + 4)
            if j % 2:
                w.part = "cart"
                w.plate(q + e * 26, e, f, (42, 7, 60), B)
                for x in (-1, 1):
                    for r in range(3):
                        b = math.pi * r / 3
                        w.plate(q + np.cross(e, f) * x * 28 + e * 20, W.unit(f * math.cos(b) + e * math.sin(b)), W.unit(e * math.cos(b) - f * math.sin(b)), (7, 6, 38), C)
                for r in range(3):
                    w.part = "sack"
                    w.plate(q + e * 40 + f * (r - 1) * 18, e, np.cross(e, f), (16, 19, 34), A)
            else:
                w.part = "person"
                person(w, q, e, f, (C, B)[j % 4 == 0], A, (0.6, 0.6), 0.95)
                w.part = "sack"
                w.plate(q + e * 88, e, np.cross(e, f), (20, 17, 30), A)


def smugglers(w):
    """There is a man every mile. Only one of him, though."""
    for k in range(17):
        t = GATES[k % 6] + 0.21 + 0.11 * (k // 6) + 0.05 * math.sin(k)
        if ring_near(t) < 0.16:
            continue
        d, v, s = spot(t)
        e = W.unit(d * R + s * 84)
        z = W.unit(d * R - s * 86)
        w.part = "person"
        if k % 3 == 0:                                            # him
            person(w, e * (rise(e) + 13), e, v if k % 2 else -v, A, C, (0.4, 2.0), 1.0)
            w.part = "lamp"
            w.plate(e * (rise(e) + 62) + v * (28 if k % 2 else -28), e, v, (14, 18, 14), C)
        else:                                                     # and them
            person(w, z * (rise(z) + 4), z, turned(z, s), (B, C)[k % 2], B, (2.8, 2.8), 1.0)
            for j in range(4):
                q = (j + 0.6) / 4.4
                p0, p1 = z * (rise(z) + 104), e * (rise(e) + 22)
                w.part = "sack"
                w.plate(p0 + (p1 - p0) * q + d * 330 * q * (1 - q), W.unit(d + v * math.sin(2 * j)), W.unit(v + s * math.cos(2 * j)), (19, 17, 28), A)
            person(w, W.unit(e * R + s * 44) * (rise(e) + 4), e, -s, B, C, (2.4, 2.4), 0.95) if k % 2 else None


def country(w):
    def paint(d, i, h):
        t, y = away(d)
        side = y > line(t)
        if side:
            return ("dry", C if (i + h) % 3 == 0 else W.BLUE, (i * 5 + h) % 9 == 0, 0)
        return ("field", (A, W.BLUE, B)[(i // 2) % 3], (i * 3 + h) % 8 == 0, 0)
    ground(w, rise, 42, paint)
    for k in range(34):
        z = 1 - 2 * (k + 0.5) / 34
        b = 2.399963 * k
        d = W.unit(S2 * z + (UP * math.cos(b) + S1 * math.sin(b)) * math.sqrt(1 - z * z))
        t, y = away(d)
        if abs(y - line(t)) < 0.42 or min(np.linalg.norm(d - spot(g, a)[0]) for g in GATES for a in (0.3, 0.55, 0.8)) < 0.22:
            continue
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * rise(d)
        r = 40
        w.part = "hut"
        for j in range(8):
            o = f * math.cos(math.tau * j / 8) + s * math.sin(math.tau * j / 8)
            w.plate(c + o * r + d * 26, o, d, (math.tau * r / 8 * 0.9, 8, 44), (C, A)[y < line(t)] if j else B)
            w.plate(c + o * r * 0.70 + d * 70, W.unit(o + d * 0.8), W.unit(d - o * 0.8), (math.tau * r * 0.5 / 8 * 0.95, 6, 52), B if j % 2 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    smugglers(w)
    gates(w)
    hedge(w)
    country(w)
    core(w)
    air.fill(w, "tree", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="tent")
    land.first(w, "person", "lamp", "sack", "cart", "bar", "gate", "thorn", "hedge", "hut", "path", "dry", "field", "core")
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
    "whole": look(UP * 1020 + S2 * 620, UP * 240, 104, UP),
    "along": look(at(0.52, line(0.52) + 0.20, 660), at(0.98, line(0.98) + 0.05, 560), 104, at(0.7)),
    "gate": look(spot(GATES[0] + 0.03, 0.62)[0] * 615, spot(GATES[0])[0] * 570, 104, at(0.1, 0.3)),
    "over": look(at(GATES[1] + 0.40, line(GATES[1] + 0.40) - 0.28, 660), at(GATES[1] + 0.21, line(GATES[1] + 0.21), 600), 104, at(GATES[1] + 0.3)),
    "top": look(at(2.52, line(2.52), 720), at(3.1, line(3.1), 560), 104, at(2.8)),
    "far": look(-UP * 700 - S2 * 860, UP * 0, 104, S1),
}
PARTS = {"nucleus": "Firs", "membrane": "Stags", "cytoplasm": ("Barb", "even"), "sky": "Onemorefurrow"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("OrchidMantis", "Time", 4), ("MoleCricket", "Space", 4), ("StagBeetle", "Mass", 4), ("Dynastes", "Charge", 4), ("Spirobranchus", "Mass", 4))]
HIVES = []
