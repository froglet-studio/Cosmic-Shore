"""You open her and there she is.

A little smaller, a little plainer, and exactly as pleased to see you. Open her and there she is again. The last one does not open. She has been holding her
breath since the lathe, and she is the only one who has never had anybody inside.
"""
import math

import numpy as np

import land
import world as W

KEY = "dolls"
SEED = 1471
NAME = "And Another One Inside"
DESCRIPTION = "Painted wooden dolls stand all over the world, and six of the biggest have been opened. Their bottom halves sit one inside the next like bowls, their top halves hang above one another in the air, and a small whole doll floats in between. Dive down through the hollow heads and see who is left."
ORIGIN = {
    "maker": "a shell that grows its young already grown, one inside the next",
    "today": "things here open once, if they open at all (Two Halves)",
    "needs": "the same body at five sizes, cut across the middle",
}
H = W.frame([0.50, 0.66, 0.56], [0.85, -0.15, -0.5])
G0 = 456.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
# how far up, how wide, of a doll one unit tall
BODY = ((0.0, 0.215), (0.045, 0.250), (0.14, 0.292), (0.25, 0.312), (0.36, 0.302), (0.44, 0.272), (0.52, 0.228), (0.585, 0.200),
        (0.65, 0.212), (0.73, 0.228), (0.81, 0.218), (0.885, 0.180), (0.95, 0.112), (0.992, 0.030))
CUT = 5                                                          # the row she opens at


def radius(h):
    return float(np.interp(h, [b[0] for b in BODY], [b[1] for b in BODY]))


def doll(w, c, up, front, tall, k, part="both"):
    """`c` is where her foot would be, `front` the way she faces."""
    front = W.unit(front - up * (front @ up))
    side = np.cross(up, front)
    scarf, dress, trim = (W.TEAMS[(k + i) % 3] for i in range(3))

    def on(h, e, off=0.0):
        o = front * math.cos(e) + side * math.sin(e)
        r0, r1 = radius(h - 0.01), radius(min(0.99, h + 0.01))
        n = W.unit(o * 0.02 - up * (r1 - r0))
        return c + up * h * tall + o * radius(h) * tall + n * off, n, np.cross(up, o), o

    big = tall > 200
    lo, hi = (0 if part != "top" else CUT), (len(BODY) - 1 if part != "bottom" else CUT)
    rows = list(range(lo, hi + 1)) if tall > 150 else [0, 2, 4, 6, 7, 9, 11, 13]
    w.part = "face"
    if part != "bottom" and tall > 100:
        s = tall / 300
        for z in (1, -1):
            p, n, t, _ = on(0.748, 0.40 * z, 5)
            w.plate(p, n, up, (13 * s, 5, 17 * s), W.BLUE)                       # eyes
            w.plate(p + n * 4, n, up, (6 * s, 4, 8 * s), scarf)
            p, n, t, _ = on(0.800, 0.42 * z, 5)
            w.plate(p, n, W.unit(t - up * 0.35 * z), (5 * s, 4, 23 * s), trim)   # brows
            p, n, t, _ = on(0.692, 0.62 * z, 5)
            w.plate(p, n, up, (17 * s, 4, 13 * s), dress)                        # cheeks
        p, n, t, _ = on(0.672, 0, 5)
        w.plate(p, n, t, (7 * s, 4, 21 * s), dress)
        p, n, t, _ = on(0.722, 0, 5)
        w.plate(p, n, up, (6 * s, 5, 11 * s), trim)
        for z in (1, -1):                                        # the scarf tied under her chin
            p, n, t, _ = on(0.565, 0.30 * z, 6)
            w.plate(p, n, W.unit(t * z - up * 0.7), (13 * s, 6, 36 * s), scarf)
    w.part = "flower"
    if part != "top" and tall > 100:
        s = tall / 300
        for ring, (r, m, wide) in enumerate(((0.150, 9, 24), (0.080, 6, 17))):
            for i in range(m):
                e = math.tau * i / m + 0.3 * ring
                h, a = 0.235 + r * math.cos(e), r * math.sin(e) / 0.312
                p, n, t, _ = on(h, a, 6 + 4 * ring)
                g = W.unit(up * math.cos(e) + t * math.sin(e))
                w.plate(p, n, W.unit(g - n * (g @ n)), (wide * s, 5, 21 * s), scarf if ring == 0 else trim)
        p, n, t, _ = on(0.235, 0, 13)
        w.plate(p, n, up, (17 * s, 6, 17 * s), W.BLUE)
        for z in (1, -1):                                        # two leaves
            for j in range(2):
                p, n, t, _ = on(0.12 + 0.05 * j, (0.62 + 0.14 * j) * z, 6)
                w.plate(p, n, W.unit(t * z + up * 0.7), (14 * s, 5, 32 * s), trim)
    w.part = "doll"
    n = max(11, min(22, round(math.tau * 0.3 * tall / 32)))
    for i, nxt in zip(rows, rows[1:]):
        (h0, r0), (h1, r1) = BODY[i], BODY[nxt]
        h, r = (h0 + h1) / 2, (r0 + r1) / 2
        g_up, g_out = (h1 - h0) * tall, (r1 - r0) * tall
        L = math.hypot(g_up, g_out)
        m = n if r > 0.15 else max(6, n // 2)
        for j in range(m):
            e = math.tau * j / m
            a = abs((e + math.pi) % math.tau - math.pi)
            o = front * math.cos(e) + side * math.sin(e)
            t = np.cross(up, o)
            g = (up * g_up + o * g_out) / L
            face = 0.62 < h < 0.83 and a < 0.92
            hair = 0.62 < h < 0.90 and a < 1.25 and not face
            apron = h < 0.44 and a < 1.05
            hue = W.BLUE if face else trim if hair else W.BLUE if apron else scarf if h > 0.5 else dress if (i % 3 or not big) else trim
            w.plate(c + up * h * tall + o * r * tall, np.cross(t, g), g, (math.tau * r * tall / m * 0.92, 6, L * 0.95), hue)
    if part != "both":                                           # the lip where the two halves fit
        w.part = "lip"
        r = BODY[CUT][1] * tall * (0.93 if part == "bottom" else 1.0)
        m = max(12, round(math.tau * r / 27))
        z = 0.012 if part == "bottom" else -0.006
        for j in range(m):
            e = math.tau * j / m
            o = front * math.cos(e) + side * math.sin(e)
            w.plate(c + up * (BODY[CUT][0] + z) * tall + o * r, o, np.cross(up, o), (9, 6, math.tau * r / m * 0.94), trim)


SIZES = (384, 252)
EDGES = (462, 306)                                               # how high the cut edge of each lifted half hangs


def opened(w, k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    f = a * math.cos(1.1 * k) + b * math.sin(1.1 * k)
    g = np.cross(d, f)
    c = d * (G0 - 8)
    for i, S in enumerate(SIZES):                                # bowls: the inner one a little proud of the one it sits in
        doll(w, c + d * (13 + 118 * i), d, f, S, k + i, "bottom")
        lean = 0.20 * (1 if (i + k) % 2 else -1)
        up = W.unit(d + g * lean)
        doll(w, c + d * EDGES[i] + g * 95 * lean - up * BODY[CUT][0] * S, up, f, S, k + i, "top")
    doll(w, c + d * 176, d, f, 118, k + 2)


def crowd(w):
    """The ones nobody has opened yet, in rows from tall to small like a family waiting for a photograph."""
    n = 0
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                d0 = W.unit(H @ np.array([sx, sy, sz], float))
                a, b = W.tangent_pair(d0)
                t = 0.7 * n
                x = a * math.cos(t) + b * math.sin(t)
                y = np.cross(d0, x)
                for j, (u, S) in enumerate(((-112, 232), (-14, 172), (62, 126), (119, 88))):
                    d = W.unit(d0 * G0 + x * u + y * 20 * math.cos(u / 60))
                    doll(w, d * (G0 - 8), d, y, S, n + j)
                n += 1


def ground(w):
    """A tablecloth, or a floor somebody painted: rings of petals round every open doll."""
    for i, d in enumerate(W.fibonacci(1950) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        a, b = W.tangent_pair(SPOTS[k])
        e = math.atan2(d @ b, d @ a)
        t = np.cross(SPOTS[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else a
        petal = abs(math.cos(4 * e))
        on = 150 < q < 172 or 196 + 66 * petal < q < 222 + 66 * petal or q > 318
        w.part = "floor"
        w.plate(d * (G0 - (12 if on else 16)), d, t, (26, 5, 29), W.TEAMS[(k + (1 if q < 180 else 2 if q < 318 else 0)) % 3] if on else W.BLUE)
        if i % 41 == 0 and q > 175:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 41) % 3])


def build(w):
    for k in range(6):
        opened(w, k)
    crowd(w)
    ground(w)
    land.first(w, "face", "flower", "lip", "doll", "floor")


def by(k, u, v, h, th=230, fov=82):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    f = a * math.cos(1.1 * k) + b * math.sin(1.1 * k)
    g = np.cross(d, f)
    c = d * G0
    return {"pos": (c + f * u + g * v + d * h).tolist(), "target": (c + d * th).tolist(), "fov": fov, "up": d.tolist()}


_d = W.unit(H @ np.array([1.0, 1, 1]))
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "open": by(0, 560, 190, 400, 290),
    "side": by(1, 60, 470, 260),
    "above": by(2, 330, 160, 560, 200, 84),
    "between": by(4, 210, 60, 250, 330, 100),
    "family": {"pos": (_d * (G0 + 190) + np.cross(_d, W.tangent_pair(_d)[0]) * 330).tolist(), "target": (_d * (G0 + 80)).tolist(), "fov": 80, "up": _d.tolist()},
}
PARTS = {"nucleus": "Chessmen", "membrane": "Doorwasopen", "cytoplasm": ("Confetti", "streams"), "sky": "Nearlygotone"}
FLORA = [
    {"species": "Rose", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 5), ("Hare", "Mass", 4), ("Hummingbird", "Space", 5), ("Firefly", "Charge", 5))]
HIVES = []
