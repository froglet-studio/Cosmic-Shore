"""Tea on round hills: every hedge follows one height all the way round.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "twoleavesand"
SEED = 3211
NAME = "The Top Two Leaves and Nothing Else"
DESCRIPTION = "Every hedge goes round the hill at one height, and the one above it does the same, and it has been like that for so long that the hills have come to look like something wound out of thick green rope. There is just room between two hedges for one person going sideways. You take the top two leaves and nothing else, and you drop them over your shoulder into the basket without looking, and you go on to the next one, and there are eleven million. The house at the top smells wonderful. It is nearly four in the afternoon, and everybody has stopped for a cup of coffee. Fly low along a row with a hedge on each side, right round a hill, and hop over into the next."
ORIGIN = {
    "maker": "hands, one hedge at a time, for two hundred years",
    "today": "clipped flat every nine days, so it never gets to be a tree",
    "needs": "a plant that is happy to be a line",
}
G0 = 456.0
H = W.frame([0.32, 0.88, 0.35], [0.86, -0.10, -0.50])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

_big = land.noise(812, 3.0)
TALL = 300.0
ROWS = 17


def high(d):
    """Round tops and round feet."""
    n = _big(np.asarray(d, float))
    return np.clip(0.5 + 0.40 * n, 0.0, 1.25) ** 1.25


def ground(d):
    return G0 + 6 + TALL * float(high(d))


def slope(d, u):
    e = 0.015
    return (high(W.unit(d + u * e)) - high(W.unit(d - u * e))) / (2 * e)


def lay(w, at, kind):
    V, _F = land.ball()
    H = high(V)
    r = G0 + 6 + TALL * at
    for i, run in enumerate(land.lines(H, at)):
        long = land.span(run) * r
        if long < 130:
            continue
        mid, go, size = land.even(run, max(4, round(long / 50)))
        for j, (d, v, s) in enumerate(zip(mid, go, size)):
            u = np.cross(d, v)
            g = float(slope(d, u))
            u, g = (-u, -g) if g < 0 else (u, g)
            g = g * TALL / r
            gap = TALL / ROWS / max(g, 0.05)                      # how far to the next row, on the level
            n = W.unit(d - u * g)
            up = W.unit(u + d * g)
            yield d, v, s * r, n, up, min(gap, 95) * math.hypot(1, g), g, i, j


def hedges(w):
    for k in range(ROWS):
        at = 0.05 + (k + 0.5) / ROWS
        r = G0 + 6 + TALL * at
        for d, v, s, n, up, gap, g, i, j in lay(w, at, 0):
            if gap < 23:
                continue
            wide = min(38.0, gap * 0.60)
            w.part = "hedge"                                      # flat on top, two round shoulders
            fresh = (k + i) % 4 == 1
            hue = C if fresh else A
            w.plate(d * r + n * 28, n, v, (wide * 0.62, 11, s * 1.02), hue)
            for z in (-1, 1):
                m = W.unit(n * 0.55 + up * z)
                w.plate(d * r + n * 17 + up * z * wide * 0.44, m, v, (20, 9, s * 1.02), hue if z > 0 else (W.BLUE if not fresh else C))


def soil(w):
    for k in range(ROWS + 2):
        at = 0.0 + k / ROWS
        r = G0 + 6 + TALL * at
        for d, v, s, n, up, gap, g, i, j in lay(w, max(at, 0.012), 1):
            w.part = "path"
            w.plate(d * r - n * 7, n, v, (min(gap * 0.9, 84), 9, s * 0.98), B if (k % 5 == 2) else W.BLUE)


def spots(lo, hi, apart, count):
    out = []
    for d in np.asarray(W.fibonacci(700), float):
        if lo < high(d) < hi and all(d @ e < apart for e in out):
            out.append(d)
        if len(out) == count:
            break
    return out


def pickers(w):
    for k, d in enumerate(spots(0.35, 0.9, 0.86, 22)):
        x, y = W.tangent_pair(d)
        g = x * slope(d, x) + y * slope(d, y)
        f = W.unit(g if np.linalg.norm(g) > 0.01 else x)
        s = np.cross(d, f)
        c = d * (ground(d) + 12)
        w.part = "people"
        person(w, c, d, s if k % 2 else f, (B, C, B)[k % 3], (C, B, W.BLUE)[k % 3], ((1.2, 1.2), (1.2, 2.9))[k % 2], 1.0)
        b = s if k % 2 else f
        w.part = "creel"                                          # the basket that hangs down the back
        x2 = np.cross(d, b)
        for i in range(6):
            a = math.tau * i / 6
            o = x2 * math.cos(a) + b * math.sin(a)
            w.plate(c - b * 27 + d * 52 + o * 14, o, d, (14, 5, 36), B if k % 3 == 1 else C)


def houses(w):
    for k, d in enumerate(spots(1.0, 1.4, 0.55, 4)):
        s, f = W.tangent_pair(d)
        c = d * (ground(d) + 6)
        K = 1.5 if k == 0 else 0.9
        P = lambda x, y, z: c + (s * x + f * y + d * z) * K
        w.part = "house"
        for g in range(2 if k == 0 else 1):
            b = 66 - 18 * g
            z0 = 74 * g
            for i in range(4):
                a = math.tau * i / 4
                o, t = s * math.cos(a) + f * math.sin(a), f * math.cos(a) - s * math.sin(a)
                for m in range(-1, 2):
                    w.plate(c + (o * b + t * m * b * 0.66 + d * (z0 + 22)) * K, o, d, (b * 0.62 * K, 8 * K, 44 * K), W.BLUE if m == 0 else B)
                for h in range(3):                                # a roof that turns up at the corners
                    rr = b + 26 - 24 * h
                    w.plate(c + (o * rr * 0.93 + d * (z0 + 51 + 11 * h + 4 * (h == 0))) * K, d + o * (0.35 + 0.15 * h), t, (27 * K, 7 * K, 2 * rr * 0.93 * K), C)
        w.plate(P(0, 0, 74 * (2 if k == 0 else 1) + 18), s, d, (11 * K, 11 * K, 40 * K), A)
    w.part = "people"
    d = spots(1.0, 1.4, 0.55, 4)[0]
    s, f = W.tangent_pair(d)
    for k in range(6):                                            # everybody, having coffee
        a = 0.5 + 0.42 * k
        e = W.unit(d + (s * math.cos(a) + f * math.sin(a)) * 0.225)
        person(w, e * (ground(e) + 34), e, d if k % 2 else np.cross(e, d), (A, B, C)[k % 3], (C, A, B)[k % 3], (2.0, 0.3), 1.0)


def lorry(w):
    d = spots(0.10, 0.22, 0.4, 3)[-1]
    s, f = W.tangent_pair(d)
    c = d * (ground(d) + 22)
    w.part = "lorry"
    P = lambda x, y, z: c + s * x + f * y + d * z
    w.plate(P(0, -14, 14), d, f, (58, 10, 104), B)
    for x in (-1, 1):
        w.plate(P(29 * x, -14, 32), s, f, (28, 6, 104), B)
        for y in (-48, 0, 48):
            w.plate(P(31 * x, y, 0), s, f, (26, 11, 26), W.BLUE)
    w.plate(P(0, 56, 28), f, d, (54, 34, 52), C)
    w.plate(P(0, 74, 38), f, d, (44, 5, 22), W.BLUE)
    for k in range(9):                                            # heaped up to well past the rails
        w.plate(P(-18 + 18 * (k % 3), -48 + 34 * (k // 3), 38 + 9 * (k == 4)), d + s * 0.3 * (k % 3 - 1), f, (24, 22, 34), A)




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


def core(w):
    ball(w, 26, 8, lambda lat, q: (W.BLUE, -6))


def plots(w):
    k = 0
    for d in np.asarray(W.fibonacci(520), float):
        if high(d) < 0.09:
            w.sow(d * (ground(d) + 4), d, (W.BED, W.CLIMB, W.LEDGE)[k % 3])
            k += 1


def build(w):
    houses(w)
    pickers(w)
    lorry(w)
    hedges(w)
    soil(w)
    core(w)
    land.first(w, "people", "creel", "lorry", "house", "hedge", "path", "core")
    plots(w)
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




_t = spots(1.0, 1.4, 0.55, 4)
_s, _f = W.tangent_pair(_t[0])
_v = spots(0.10, 0.25, 0.3, 4)
_x, _y = W.tangent_pair(_v[0])
SHOTS = {
    "whole": look(W.unit(_t[0] + _s * 0.9) * 1120, _t[0] * 480, 100, _t[0]),
    "house": look(W.unit(_t[0] + _f * 0.62) * 900, _t[0] * 790, 88, _t[0]),
    "hills": look(W.unit(_t[1] + _s * 0.55) * 960, W.unit(_t[1] - _s * 0.25) * 640, 102, _t[1]),
    "valley": look(_v[0] * (ground(_v[0]) + 90), W.unit(_v[0] + _x * 0.5) * 690, 106, _v[0]),
    "valley2": look(_v[1] * (ground(_v[1]) + 110), W.unit(_v[1] - W.tangent_pair(_v[1])[1] * 0.5) * 690, 106, _v[1]),
    "row": look(W.unit(_t[2] + _f * 0.42) * 850, W.unit(_t[2] - _f * 0.1) * 720, 104, _t[2]),
}
PARTS = {"nucleus": "Feast", "membrane": "Pagodatower", "cytoplasm": ("Teatime", "layers"), "sky": "Sunflowers"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Squirrel", "Mass", 3), ("Gallus", "Charge", 4), ("Badger", "Space", 4), ("Meleagris", "Time", 4), ("Helix", "Time", 4))]
HIVES = []
