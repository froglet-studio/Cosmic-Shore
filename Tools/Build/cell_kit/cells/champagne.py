"""It was the uncle again.
"""
import math

import numpy as np

import land
import world as W

KEY = "champagne"
SEED = 2083
NAME = "Who Took One from the Bottom"
DESCRIPTION = "Six towers of glasses stand on a round table with the cloth still on. Over each one a bottle as big as a ship tips a little more in at the top, and it runs down from rim to rim to rim. Five of them are doing beautifully. Fly between the stems, under a floor of glasses with the light coming down through it, and mind the tower that has a gap in it."
ORIGIN = {
    "maker": "a hotel, for somebody else's wedding",
    "today": "what is poured here goes down a hill",
    "needs": "a waterfall that has to fill every pool before it may go on to the next",
}
G0 = 456.0
H = W.frame([0.36, 0.84, 0.40], [0.90, -0.42, 0.05])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0.05, 0.07), (0.07, 1, 0.05), (0.05, 0.07, 1), (-1, 0.07, 0.05), (0.05, -1, 0.07), (0.07, 0.05, -1))]
WIDE = 92.0                                                      # from one glass to the next
TALL = 88.0                                                      # from one floor to the next
FLOORS = 4
TRAY = G0 + 52


def glass(w, c, u, a, size, A, full=True, part="glass"):
    """A wide one, on a stem. c is where the foot stands."""
    b = np.cross(u, a)
    q = size / 100.0
    w.part = part
    m = 8
    for ring, (z, r, lean, deep) in enumerate(((63, 25, 1.05, 27), (82, 43.5, 0.42, 25))):
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + (u * z + o * r) * q, W.unit(o * math.cos(lean) - u * math.sin(lean)), W.unit(u * math.cos(lean) + o * math.sin(lean)), (math.tau * r / m * 0.90 * q, 4, deep * 0.9 * q), A if ring else W.BLUE)
    w.plate(c + u * 31 * q, a, u, (7 * q, 7 * q, 50 * q), W.BLUE)
    w.plate(c + u * 3 * q, u, a, (44 * q, 5 * q, 44 * q), A)
    if full:
        w.part = "wine"
        w.plate(c + u * 78 * q, u, a, (52 * q, 5, 52 * q), W.TEAMS[2])


def bottle(w, tip, v, size, A, C):
    """Pouring from tip, the bottle running back from it along -v."""
    x, y = W.tangent_pair(v)
    y = np.cross(v, x)
    P = ((0, 15), (10, 15), (12, 12), (70, 13), (100, 22), (124, 41), (140, 46), (262, 46), (272, 38))
    zs, rs = [p[0] for p in P], [p[1] for p in P]
    q = size / 100.0
    w.part = "bottle"
    n = 17
    for j in range(n):
        z = 272 * (j + 0.5) / n
        r = float(np.interp(z, zs, rs))
        dr = (float(np.interp(z + 4, zs, rs)) - float(np.interp(z - 4, zs, rs))) / 8
        m = 8 if r < 20 else 12
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2 if m == 12 else 0)) / m
            o = x * math.cos(e) + y * math.sin(e)
            g = W.unit(-v + o * dr)
            label = 9 <= j <= 13 and i % 12 < 6
            w.plate(tip - v * z * q + o * r * q, W.unit(o + v * dr), g, (math.tau * r / m * 0.90 * q, 6, 272 / n * 0.93 * q), C if label and j in (9, 13) else W.BLUE if label else C if j < 4 else A)
    for r, m in ((12, 5), (30, 10)):
        for i in range(m):
            e = math.tau * i / m
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(tip - v * (264 if r == 12 else 270) * q + o * r * q, v, np.cross(v, o), (17 * q, 6, math.tau * r / m * 0.9 * q), A)


def towers(w):
    for k, d in enumerate(SPOTS):
        a0, b0 = W.tangent_pair(d)
        t = 0.5 + 0.7 * k
        a, b = a0 * math.cos(t) + b0 * math.sin(t), b0 * math.cos(t) - a0 * math.sin(t)
        A, C = W.TEAMS[(0, 1, 0, 1, 0, 1)[k]], W.TEAMS[(1, 0, 1, 0, 1, 0)[k]]
        gap = k == 0
        for h in range(FLOORS):
            n = FLOORS - h
            for i in range(n):
                for j in range(n):
                    x, y = (i - (n - 1) / 2) * WIDE, (j - (n - 1) / 2) * WIDE
                    c = d * (TRAY + 8 + TALL * h) + a * x + b * y
                    u = d
                    if gap:
                        if h == 0 and i == n - 1 and j == n - 1:
                            continue
                        lost = (i + j) / max(1, 2 * (n - 1)) if n > 1 else 0.6
                        if h and lost > 0.45:                    # and these have noticed
                            f = W.unit(a + b)
                            s = lost * h
                            c = c + f * (46 * s) - d * (30 * s)
                            u = W.unit(d + f * 0.42 * s + (a - b) * 0.16 * (i - j))
                    glass(w, c, u, a, 100, A, not (gap and u is not d))
                    if h and not gap and (i in (0, n - 1) or j in (0, n - 1)):   # over the edge and down one floor
                        w.part = "drip"
                        out = W.unit(a * (0 if 0 < i < n - 1 else (1 if i else -1)) + b * (0 if 0 < j < n - 1 else (1 if j else -1))) if n > 1 else W.unit(a + b)
                        for q in range(3):
                            w.plate(c + d * (84 - 21 * q) + out * (52 + 3.5 * q), out, W.unit(-d + out * 0.12), (13, 5, 19), W.TEAMS[2])
        if not gap:
            tip = d * (TRAY + 8 + TALL * FLOORS + 96) + a * 34
            v = W.unit(-d * 0.62 - a)
            bottle(w, tip, v, 100, C, W.TEAMS[2])
            w.part = "stream"
            for i in range(5):
                f = (i + 0.5) / 5
                w.plate(tip - a * 34 * f + d * (2 - 84 * f), a, W.unit(-d - a * 0.35 * (1 - f)), (17, 13, 17), W.TEAMS[2])
        else:                                                    # the one that was in the way, on its way down
            for i in range(5):
                e = 0.9 * i
                f = W.unit(a + b)
                glass(w, d * (TRAY + 70 + 62 * i) + f * (252 + 26 * i) + (a - b) * 44 * math.sin(2.1 * i), W.unit(f * math.cos(e) + d * math.sin(e)), W.unit(a - b), 100, A, False)
            f = W.unit(a + b)                                    # whoever it was
            person(w, W.unit(d * G0 + f * 356) * (G0 + 2), W.unit(d * G0 + f * 356), W.unit(f), 176, C, W.TEAMS[2])
        w.part = "tray"
        side = FLOORS * WIDE / 2 + 24
        m = 8
        for i in range(m):
            for j in range(m):
                x, y = (i - 3.5) * 2 * side / m, (j - 3.5) * 2 * side / m
                w.plate(d * (TRAY) + a * x + b * y, d, a, (2 * side / m * 0.94, 7, 2 * side / m * 0.94), C if (i + j) % 2 else W.BLUE)
        for z, o, l in ((1, a, b), (-1, a, b), (1, b, a), (-1, b, a)):
            for i in range(m):
                w.plate(d * (TRAY + 6) + o * z * (side + 7) + l * (i - 3.5) * 2 * side / m, W.unit(o * z + d), l, (18, 7, 2 * side / m * 0.94), W.TEAMS[2])
                w.plate(d * (TRAY - 30) + o * z * (side - 6) + l * (i - 3.5) * 2 * side / m, o, d, (2 * side / m * 0.90, 7, 48), W.BLUE)
        bubbles(w, d, a, b, k)


def person(w, base, u, f, tall, hue, trim):
    """Walking off, quite casually, with a glass."""
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.part = "uncle"
    w.plate(P(0, 0, 60), f, u, (26 * q, 17 * q, 30 * q), hue)
    w.plate(P(0, 0, 87), f, u, (14 * q, 14 * q, 16 * q), W.BLUE)
    w.plate(P(0, 0, 97), u, f, (21 * q, 4 * q, 21 * q), hue)
    w.plate(P(0, 0, 104), f, u, (14 * q, 14 * q, 12 * q), hue)
    w.plate(P(0, 9.5, 74), f, s, (6 * q, 3 * q, 13 * q), trim)
    for x, z in ((7, 1), (-7, -1)):
        v = W.unit(-u + f * 0.36 * z)
        w.plate(P(x, 0, 45) + v * 23 * q, np.cross(v, s), v, (10 * q, 10 * q, 43 * q), hue)
    for x, a in ((18, 2.1), (-18, -0.5)):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 72) + v * 17 * q, np.cross(v, s), v, (9 * q, 9 * q, 32 * q), hue)
    glass(w, P(18, 31, 88), u, f, 72, trim, True, "uncle")


def bubbles(w, d, a, b, k):
    """Going up, as they do."""
    w.part = "bubble"
    for i in range(16):
        e = 2.4 * i + k
        r = 262 + 24 * math.sin(3.1 * i)
        c = d * (560 + 32 * i) + (a * math.cos(e) + b * math.sin(e)) * r * (1 - 0.018 * i)
        n = W.unit(a * math.cos(e) + b * math.sin(e))
        x, y = W.tangent_pair(n)
        rr = 9 + 1.0 * i
        for j in range(6):
            q = math.tau * j / 6
            o = x * math.cos(q) + y * math.sin(q)
            w.plate(c + o * rr, o, np.cross(n, o), (5, 4, math.tau * rr / 6 * 0.86), W.TEAMS[2] if i % 3 == 0 else W.BLUE)


def cloth(w):
    """White, in folds, with roses that somebody will take home."""
    w.part = "cloth"
    m = 38
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(3, round(math.tau * r / 44))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            fold = math.sin(5 * e + 4 * lat) * math.sin(4 * lat - 3 * e)
            hem = abs(math.sin(3 * lat + 2 * e)) < 0.07
            w.plate(d * (G0 - 16 + 7 * fold), W.unit(d + g * 0.16 * math.cos(5 * e + 4 * lat)), g, (math.pi * G0 / m * 0.92, 8, math.tau * r / n * 0.92), W.TEAMS[1] if hem else W.BLUE)
            if max(float(d @ s) for s in SPOTS) < math.cos(0.60) and (3 * i + 5 * j) % 9 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    towers(w)
    cloth(w)
    land.first(w, "stream", "uncle", "wine", "glass", "bottle", "drip", "tray", "bubble", "cloth")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def tower(k, away, turn, h, th=250, fov=88):
    d = SPOTS[k]
    a0, b0 = W.tangent_pair(d)
    e = turn + 0.5 + 0.7 * k
    return look(d * (G0 + h) + (a0 * math.cos(e) + b0 * math.sin(e)) * away, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 38, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 62},
    "tower": tower(1, 480, 1.3, 330, 260),
    "gap": tower(0, 470, 1.6, 300, 220),
    "rims": tower(2, 370, 2.4, 420, 200),
    "under": tower(3, 330, 0.8, 95, 210, 92),
    "bottle": tower(4, 400, -1.2, 560, 420),
}
PARTS = {"nucleus": "Druse", "membrane": "Filings", "cytoplasm": ("Uncorked", "streams"), "sky": "Balloons"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Orchid", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Calla", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Time", 5), ("Hummingbird", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
