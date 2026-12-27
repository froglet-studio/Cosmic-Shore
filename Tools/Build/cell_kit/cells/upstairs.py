"""It came up in the night, very politely, a stair at a time.

By breakfast it had the kitchen and by lunch it had the clock. So everybody went up. You can still hear the telephone sometimes. Down in the street the lamps
are on, and something large goes past the baker's window, reads the prices, and goes away.
"""
import math

import numpy as np

import land
import world as W

KEY = "upstairs"
SEED = 1543
NAME = "Upstairs Only"
DESCRIPTION = "A whole town is under water up to the bedroom windows. Above the surface there are roofs, a steeple, rowing boats and people's furniture floating by, and below it the streets are still there with the lamps lit. Dive through a gap in the waves, fly down the high street past the front doors, and come up beside the church."
ORIGIN = {
    "maker": "a tide that came in and liked it",
    "today": "water here lies on the ground (Paddies, Every Way It Went)",
    "needs": "a surface with a world on both sides of it",
}
H = W.frame([0.51, 0.64, 0.57], [0.84, -0.14, -0.52])
G0 = 456.0
SEA = 648.0
SITES = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
                                                  (1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1), (-1, 1, 1), (-1, 1, -1), (-1, -1, 1), (-1, -1, -1))]


def axes(d, t=0.0):
    a, b = W.tangent_pair(d)
    f = a * math.cos(t) + b * math.sin(t)
    return f, np.cross(d, f)


def wall(w, c, u, v, d, half, lo, hi, gaps, hue, trim):
    """One side of a house, between two heights, with holes for the doors and windows. gaps are (x0, x1, h0, h1)."""
    n = max(2, round(2 * half / 34))
    m = max(1, round((hi - lo) / 33))
    for i in range(n):
        for j in range(m):
            x, h = -half + 2 * half * (i + 0.5) / n, lo + (hi - lo) * (j + 0.5) / m
            if any(x0 < x < x1 and h0 < h < h1 for x0, x1, h0, h1 in gaps):
                continue
            w.plate(c + v * x + d * h, u, d, (2 * half / n * 0.94, 7, (hi - lo) / m * 0.94), hue)
    for x0, x1, h0, h1 in gaps:                                  # sills and lintels
        for h in (h0, h1):
            w.plate(c + v * (x0 + x1) / 2 + d * h + u * 7, u, v, (8, 9, (x1 - x0) * 1.05), trim)


def house(w, d, k):
    f, s = axes(d, 0.35 + 1.3 * k)
    c = d * (G0 - 12)
    hx, hy = (72, 58) if k % 3 else (88, 60)                     # half as wide, half as deep
    top = 262 + 26 * (k % 3)
    hue, trim, roof = (W.TEAMS[(k + i) % 3] for i in range(3))
    w.part = "house"
    door = (-19, 19, 0, 72)
    up = [(-hx + 14, -hx + 48, 192, 240), (hx - 48, hx - 14, 192, 240)]
    wall(w, c + f * hy, f, s, d, hx, 6, top, [door] + up + [(-hx + 14, -hx + 46, 28, 76), (hx - 46, hx - 14, 28, 76)], hue, trim)
    wall(w, c - f * hy, -f, s, d, hx, 6, top, [(-18, 18, 192, 240)], hue, trim)
    for z in (1, -1):
        wall(w, c + s * z * hx, s * z, f, d, hy, 6, top, [(-17, 17, 196, 238)], hue, trim)
    w.part = "roof"
    rise = 74.0
    L = math.hypot(hy + 14, rise)
    for z in (1, -1):
        g = W.unit(d * rise - f * z * (hy + 14))
        nrm = W.unit(np.cross(g, s)) * (1 if np.cross(g, s) @ d > 0 else -1)
        for i in range(3):
            n = round((2 * hx + 24) / 36)
            for j in range(n):
                p = c + d * top + f * z * (hy + 14) + g * L * (i + 0.5) / 3 + s * (-hx - 12 + (2 * hx + 24) * (j + 0.5) / n)
                if (i * 3 + j + k) % 9 == 0:
                    continue                                     # slates gone
                w.plate(p, nrm, s, (L / 3 * 1.02, 6, (2 * hx + 24) / n * 0.94), roof)
    w.part = "chimney"
    for h in range(3):
        for z, u in ((1, f), (-1, f), (1, s), (-1, s)):
            w.plate(c + s * (hx - 24) + u * z * 12 + d * (top + 44 + 28 * h), u, d, (22, 6, 26), trim if h == 2 else hue)
    if k % 2 == 0:                                               # and a sheet hung out to say here we are
        w.part = "sheet"
        for i in range(3):
            for j in range(3):
                w.plate(c - f * (hy + 9 + 5 * i) + s * 21 * (j - 1) + d * (188 - 21 * i), W.unit(-f - d * 0.2), d, (19, 4, 19.5), W.BLUE if (i + j) % 2 else roof)


def church(w, d, k):
    f, s = axes(d, 0.8 * k)
    c = d * (G0 - 14)
    hue, trim, spire = (W.TEAMS[(k + i) % 3] for i in range(3))
    w.part = "house"
    for u, v in ((f, s), (-f, s), (s, f), (-s, f)):
        g = [(-15, 15, 214, 292)] + ([(-20, 20, 0, 84)] if u @ f > 0.5 else [])
        wall(w, c + u * 52, u, v, d, 52, 6, 340, g, hue, trim)
    w.part = "roof"
    for i in range(9):
        r = 66 * (1 - (i + 0.5) / 9) + 3
        n = 8
        for j in range(n):
            e = math.tau * (j + 0.5) / n
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(c + d * (346 + 27 * (i + 0.5)) + o * r, W.unit(o + d * 0.25), W.unit(d - o * 0.25), (math.tau * r / n * 0.92, 6, 26), spire if i % 3 else trim)
    w.plate(c + d * 612, f, d, (6, 6, 42), trim)
    w.part = "bell"
    m = c + d * 262
    for r, h in ((13, 22), (20, 4), (29, -15)):
        for i in range(9):
            e = math.tau * i / 9
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(m + o * r + d * h, W.unit(o + d * 0.4), d, (math.tau * r / 9 * 0.9, 5, 18), trim)
    # the nave, and its roof just showing
    w.part = "house"
    b = c - f * 146
    for z in (1, -1):
        wall(w, b + s * z * 60, s * z, f, d, 92, 6, 190, [(-70, -44, 60, 150), (-13, 13, 60, 150), (44, 70, 60, 150)], hue, trim)
        w.part = "roof"
        for i in range(2):
            g = W.unit(d * 62 - s * z * 66)
            for j in range(5):
                w.plate(b + s * z * 66 + d * 190 + g * 90 * (i + 0.5) / 2 + f * (-92 + 184 * (j + 0.5) / 5), W.unit(np.cross(g, f)), f, (43, 6, 35), spire)
        w.part = "house"


def boat(w, d, g, k, size=1.0):
    """Two people and a dog. The dog is in front."""
    g = W.unit(g - d * (g @ d))
    s = np.cross(d, g)
    c = d * (SEA + 6)
    hue = W.TEAMS[k % 3]
    w.part = "boat"
    n = 7
    for i in range(n):
        x = (i - 3) * 23 * size
        wide = 29 * size * math.cos(0.40 * (i - 3)) ** 0.8
        for z in (1, -1):
            w.plate(c + g * x + s * z * wide + d * (13 + 0.7 * (i - 3) ** 2) * size, W.unit(s * z - d * 0.35 + g * 0.10 * (i - 3)), W.unit(g - s * z * 0.13 * (i - 3)), (24 * size, 5, 23.5 * size), hue if i % 6 else W.BLUE)
        w.plate(c + g * x, d, g, (wide * 1.3, 5, 21 * size), W.BLUE)
    w.part = "crew"
    for x, h in ((-30, 34), (18, 34)):
        w.plate(c + g * x * size + d * h * size, g, d, (20 * size, 13 * size, 34 * size), W.TEAMS[(k + 1) % 3])
        w.plate(c + g * x * size + d * (h + 28) * size, g, d, (14 * size, 14 * size, 16 * size), W.TEAMS[(k + 2) % 3])
    w.plate(c + g * 56 * size + d * 28 * size, s, W.unit(g + d), (9 * size, 10 * size, 24 * size), W.TEAMS[(k + 2) % 3])
    w.part = "oar"
    for z in (1, -1):
        q = W.unit(s * z - d * 0.30 - g * 0.35)
        for i in range(3):
            w.plate(c - g * 4 * size + s * z * 28 * size + d * 30 * size + q * (14 + 27 * i) * size, W.tangent_pair(q)[0], q, ((5 if i < 2 else 13) * size, 5, 26 * size), W.TEAMS[(k + 1) % 3])


def adrift(w, d, k):
    """An armchair, a table with its legs in the air, a bath with a sail."""
    f, s = axes(d, 1.7 * k)
    up = W.unit(d + f * 0.22 * math.sin(k) + s * 0.18 * math.cos(2 * k))
    f = W.unit(f - up * (f @ up))
    s = np.cross(up, f)
    c = d * (SEA + 5)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "adrift"
    if k % 3 == 0:
        w.plate(c + up * 16, up, f, (44, 22, 46), hue)
        for i in (-1, 0, 1):
            w.plate(c - f * 29 + s * 16 * i + up * 46, W.unit(f + up * 0.2), up, (15, 10, 46), trim if i else W.BLUE)
        for z in (1, -1):
            w.plate(c + s * z * 31 + up * 32, s, f, (24, 13, 48), hue)
    elif k % 3 == 1:
        for i in (-1, 0, 1):
            w.plate(c + s * 24 * i + up * 6, up, f, (22, 7, 92), hue)
        for x in (1, -1):
            for z in (1, -1):
                w.plate(c + f * 38 * x + s * 26 * z + up * 34, f, up, (9, 9, 46), trim)
    else:
        for i in range(12):
            e = math.tau * i / 12
            o = f * math.cos(e) * 1.55 + s * math.sin(e)
            t = W.unit(-f * math.sin(e) * 1.55 + s * math.cos(e))
            w.plate(c + o * 30 + up * 19, W.unit(np.cross(t, up) - up * 0.15), t, (32, 6, 20), hue)
        w.plate(c + up * 5, up, f, (38, 5, 66), W.BLUE)
        for i in range(3):
            w.plate(c + up * (34 + 34 * i), f, up, (6, 6, 32), W.BLUE)
        for i in range(4):
            w.plate(c + up * (52 + 19 * i) + s * (27 - 5.5 * i) + f * 4, W.unit(f + s * 0.2), s, (17, 4, 47 - 11 * i), trim)


def lamps(w):
    """Down in the street, still lit."""
    n = 0
    for d in W.fibonacci(46) @ H.T:
        if max(d @ p for p in SITES) > math.cos(0.30) or n >= 18:
            continue
        a, b = W.tangent_pair(d)
        w.part = "lamp"
        for i in range(3):
            w.plate(d * (G0 + 11 + 32 * i), a, d, (9, 9, 32), W.BLUE)
        for i in range(5):
            e = math.tau * i / 5
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 + 122) + o * 14, W.unit(o - d * 0.2), d, (13, 4, 27), W.TEAMS[2])
        w.plate(d * (G0 + 147), d, a, (30, 6, 30), W.TEAMS[1])
        n += 1


def fish(w):
    """Shopping."""
    w.part = "fish"
    for i in range(20):
        d = W.unit(H @ W.fibonacci(41)[(2 * i + 1) % 41])
        if max(d @ p for p in SITES) > math.cos(0.24):
            continue
        g, s = axes(d, 1.9 * i)
        c = d * (G0 + 50 + 21 * (i % 5))
        L = 26 + 5 * (i % 4)
        hue = W.TEAMS[i % 3]
        for j, (x, tall) in enumerate(((0.9, 13), (0.3, 25), (-0.35, 22), (-0.95, 10))):
            w.plate(c + g * x * L, s, g, (tall, 11 - 2 * abs(j - 1), L * 0.60), hue if j != 2 else W.BLUE)
        for z in (1, -1):
            w.plate(c - g * L * 1.55 + d * z * 9, s, W.unit(-g + d * z * 0.8), (12, 4, 22), W.TEAMS[(i + 1) % 3])


def water(w):
    """The top of it: long ripples with gaps between, and rings spreading from every wall that breaks it."""
    w.part = "water"
    A = W.unit(H @ np.array([0.3, 1.0, 0.2]))
    f, s = axes(A)
    for q in np.arange(-1.50, 1.51, 0.074):
        r = SEA * math.cos(q)
        n = round(math.tau * r / 38)
        if n < 6:
            continue
        for i in range(n):
            e = math.tau * i / n
            lat = q + 0.030 * math.sin(5 * e + 9 * q) + 0.012 * math.sin(11 * e)
            d = A * math.sin(lat) + (f * math.cos(e) + s * math.sin(e)) * math.cos(lat)
            k = int(np.argmax([p @ d for p in SITES]))
            if SITES[k] @ d > math.cos((205 if k < 2 else 142) / SEA) or math.sin(3 * e + 14 * q) > 0.72:
                continue
            e2 = math.tau * (i + 1) / n
            l2 = q + 0.030 * math.sin(5 * e2 + 9 * q) + 0.012 * math.sin(11 * e2)
            d2 = A * math.sin(l2) + (f * math.cos(e2) + s * math.sin(e2)) * math.cos(l2)
            w.plate((d + d2) / 2 * SEA, W.unit(d + d2), W.unit(d2 - d), (17, 5, np.linalg.norm(d2 - d) * SEA * 0.94), W.TEAMS[1] if math.sin(2 * e - 11 * q) > 0.55 else W.BLUE)
    for k, p in enumerate(SITES):
        a, b = W.tangent_pair(p)
        for r in ((176, 200) if k < 2 else (112, 134)):
            n = round(math.tau * r / 34)
            for i in range(n):
                e = math.tau * i / n
                o = a * math.cos(e) + b * math.sin(e)
                d = W.unit(p * SEA + o * r)
                w.plate(d * SEA, d, np.cross(p, o), (10, 5, 31), W.TEAMS[1] if (i // 3 + k) % 2 else W.BLUE)


def ground(w):
    """Cobbles, with a kerb along both sides of every street and a line of doorsteps."""
    S = np.array(SITES)
    for i, d in enumerate(W.fibonacci(2000) @ H.T):
        c = np.sort(np.arccos(np.clip(S @ d, -1, 1)))[:2] * G0
        k = int(np.argmax(S @ d))
        t = np.cross(S[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else W.tangent_pair(d)[0]
        gap = c[1] - c[0]
        w.part = "street"
        kerb = 62 < gap < 92
        w.plate(d * (G0 - (10 if kerb else 18 if gap < 62 else 14)), d, t, (27, 6, 30), W.TEAMS[0] if kerb else W.BLUE)
        if i % 31 == 0 and gap > 100 and c[0] > 105:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 31) % 3])


def build(w):
    for k, d in enumerate(SITES):
        if k < 2:
            church(w, d, k)
        else:
            house(w, d, k)
    lamps(w)
    fish(w)
    n = 0
    for d in W.fibonacci(60) @ H.T:
        far = max(d @ p for p in SITES)
        if far > math.cos(222 / SEA):
            continue
        f, s = axes(d, 1.1 * n)
        if n % 5 < 2:
            boat(w, d, f, n, 1.15)
        else:
            adrift(w, d, n)
        n += 1
    water(w)
    ground(w)
    land.first(w, "crew", "oar", "boat", "adrift", "bell", "lamp", "fish", "chimney", "sheet", "house", "roof", "water", "street")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


_m = lambda i, j, t=0.5: W.unit(SITES[i] * (1 - t) + SITES[j] * t)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "above": look(_m(2, 6, 0.3) * 960, _m(6, 0, 0.3) * 690, 86),
    "church": look(SITES[0] * 860 + axes(SITES[0], 0)[0] * 420 + axes(SITES[0], 0)[1] * 200, SITES[0] * 760, 84),
    "street": look(_m(4, 6, 0.55) * (G0 + 62), _m(6, 10, 0.5) * (G0 + 80), 100),
    "door": look(SITES[6] * (G0 + 90) + axes(SITES[6], 0.35 + 7.8)[0] * 260, SITES[6] * (G0 + 120), 92),
    "surface": look(_m(3, 8, 0.5) * (SEA + 46), _m(8, 9, 0.5) * (SEA + 60), 94),
}
PARTS = {"nucleus": "Basalt", "membrane": "Impossiblestairs", "cytoplasm": ("Lamplight", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "TubeWorm", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 5), ("Swallow", "Time", 5), ("Spoonbill", "Space", 4), ("Firefly", "Charge", 4))]
HIVES = []
