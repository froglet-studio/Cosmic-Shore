"""He talks to them, and nobody says anything about it.

He knows which end of the row gets the frost and what the pigeons did in the spring of a year you have forgotten. Everything here is late, or early, or has been
eaten, and there will be far too many beans.
"""
import math

import numpy as np

import land
import world as W

KEY = "allotment"
SEED = 1483
NAME = "Far Too Many Beans"
DESCRIPTION = "A vegetable patch covers the whole world and everything in it has grown as big as a shed. Beans climb their wigwams, cabbages open like roses, pumpkins sit about in the rows, and two watering cans are pouring by themselves. Spiral up inside a wigwam and come out at the top past the scarecrow, who has not scared anybody."
ORIGIN = {
    "maker": "a patient thing that turns over the same ground every year",
    "today": "roots are seen from underneath (Under the Garden)",
    "needs": "poles for a vine to go round, and rows",
}
H = W.frame([0.53, 0.62, 0.58], [0.8, -0.2, -0.55])
G0 = 456.0
UP = H[:, 1]


def ax(d, t=0.0):
    a, b = W.tangent_pair(d)
    f = a * math.cos(t) + b * math.sin(t)
    return f, np.cross(d, f)


def strand(w, P, team, wide, thick, size, up=None):
    P = W.resample(np.array(P), size)
    for i in range(len(P) - 1):
        g = P[i + 1] - P[i]
        L = np.linalg.norm(g)
        g = g / L
        m = (P[i] + P[i + 1]) / 2
        n = W.unit(m) if up is None else up(m)
        n = W.unit(n - g * (n @ g))
        w.plate(m, n, g, (wide, thick, L * 0.94), team(i) if callable(team) else team)
    return P


def leaf(w, p, g, n, long, wide, hue, curl=0.25):
    """Two halves folded along the middle, in three steps down its length."""
    s = np.cross(g, n)
    for j, (u, k) in enumerate(((0.18, 0.62), (0.50, 1.0), (0.82, 0.60))):
        for z in (1, -1):
            q = W.unit(n - s * z * curl)
            w.plate(p + g * long * u + s * z * wide * k * 0.24 - n * long * 0.10 * u * u, q, g, (wide * k * 0.45, 4, long * 0.31), hue)


def wigwam(w, d, k):
    f, s = ax(d, 0.5 * k)
    c = d * (G0 - 8)
    tall, foot, n = 470, 132, 8
    pole, vine, pod = (W.TEAMS[(k + i) % 3] for i in range(3))
    tip = c + d * (tall * 0.86)
    for i in range(n):
        e = math.tau * i / n
        o = f * math.cos(e) + s * math.sin(e)
        a = c + o * foot
        g = W.unit(tip + o * 9 - a)
        L = tall
        w.part = "pole"
        for j in range(12):
            w.plate(a + g * L * (j + 0.5) / 12, np.cross(g, np.cross(d, o)), g, (8, 8, L / 12 * 0.94), W.BLUE)
        x = np.cross(d, o)
        y = np.cross(g, x)
        P = []
        for t in np.linspace(0, 1, 150):
            q = math.tau * 4.5 * t + i
            P.append(a + g * (L * 0.90 * t + 8) + (x * math.cos(q) + y * math.sin(q)) * 14)
        w.part = "vine"
        strand(w, P, vine, 7, 5, 21, up=lambda m, a=a, g=g: m - a - g * ((m - a) @ g))
        for j in range(8):
            t = 0.10 + 0.10 * j
            p = a + g * L * t
            z = 1 if j % 2 else -1
            w.part = "leaf"
            h = W.unit(o * 1.0 + x * 0.7 * z + d * 0.15)
            leaf(w, p + h * 15, h, W.unit(d - h * (d @ h)), 46 - 2 * j, 38 - 2 * j, vine)
            if j % 2 == i % 2 and j < 7:
                w.part = "bean"
                b0 = p + W.unit(o - x * 0.9 * z) * 24
                for m in range(4):
                    w.plate(b0 - d * (10 + 17 * m) + o * 2.6 * m * m * 0.5, o, W.unit(-d + o * 0.17 * m), (9 if m in (1, 2) else 7, 8, 16), pod)
    w.part = "twine"
    for r, h in ((20, tall * 0.76), (22, tall * 0.79)):
        for i in range(10):
            e = math.tau * i / 10
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(c + d * h + o * (r + 14), o, np.cross(d, o), (7, 5, 20), pod)


def cabbage(w, d, k, size=1.0):
    f, s = ax(d, 1.3 * k)
    c = d * (G0 - 2)
    hue, vein = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "cabbage"
    for ring, (n, r0, open_, long, wide) in enumerate(((8, 46, 1.12, 84, 54), (7, 38, 0.72, 78, 46), (6, 30, 0.38, 70, 38), (4, 19, 0.10, 58, 30))):
        for i in range(n):
            e = math.tau * (i + 0.5 * (ring % 2)) / n
            o = f * math.cos(e) + s * math.sin(e)
            t = np.cross(d, o)
            for j in range(3):                                   # out, then up, then turned back in at the lip
                tilt = open_ + (0.35, 0.0, -0.45)[j]
                g = W.unit(d * math.cos(tilt) + o * math.sin(tilt))
                p = c + o * r0 * size
                for q in range(j):
                    ti = open_ + (0.35, 0.0, -0.45)[q]
                    p = p + (d * math.cos(ti) + o * math.sin(ti)) * long * size / 3
                p = p + g * long * size / 6
                wd = wide * size * (0.72, 1.0, 0.86)[j]
                for z in (1, -1):
                    nrm = W.unit(np.cross(t, g) + t * z * 0.30)
                    w.plate(p + t * z * wd * 0.27, nrm, g, (wd * 0.46, 4, long * size / 3 * 0.93), hue if j < 2 else W.BLUE)
                if ring < 2 and j < 2:
                    w.plate(p + np.cross(t, g) * 6, np.cross(t, g), g, (6, 5, long * size / 3 * 0.9), vein)
    for i in range(22):
        n = W.fibonacci(30)[i]
        q = W.unit(f * n[0] + s * n[2] + d * abs(n[1]))
        w.plate(c + d * 24 * size + q * 25 * size, q, W.tangent_pair(q)[0], (15 * size, 5, 16 * size), hue)


def pumpkin(w, d, k, size=1.0):
    f, s = ax(d, 0.8 * k)
    c = d * (G0 - 6 + 50 * size)
    skin, stalk = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "pumpkin"
    ribs = 10
    for i in range(ribs):
        for z in (1, -1):
            e = math.tau * (i + 0.25 * z) / ribs
            o = f * math.cos(e) + s * math.sin(e)
            t = np.cross(d, o)
            for j in range(6):
                q = math.pi * (j + 0.5) / 6
                r = 80 * size * math.sin(q) ** 0.75
                h = 54 * size * math.cos(q)
                g = W.unit(o * 80 * math.cos(q) - d * 54 * math.sin(q))
                n = W.unit(np.cross(g, t) * (1 if np.cross(g, t) @ (o * math.sin(q) + d * math.cos(q)) > 0 else -1) + t * z * 0.42)
                w.plate(c + o * r + d * h, n, g, (math.tau * r / ribs / 2 * 0.92, 5, 38 * size), skin if z > 0 or j % 5 else W.BLUE)
    w.part = "stalk"
    for j in range(3):
        for i in range(5):
            e = math.tau * i / 5
            o = f * math.cos(e) + s * math.sin(e)
            w.plate(c + d * (52 + 17 * j) * size + o * (9 - j) * size + f * 6 * j * j * size, o, W.unit(d + f * 0.4 * j), (9 * size, 5, 17 * size), stalk)
    P = [c + d * 50 * size + f * 24 * size + (f * math.cos(1.2 * t) + s * math.sin(1.2 * t)) * 105 * t * size - d * (50 * size + 34 * size) * t ** 2 * 0.95 + d * 13 * math.sin(9 * t) for t in np.linspace(0.1, 1.45, 60)]
    strand(w, [p if np.linalg.norm(p) > G0 + 8 else W.unit(p) * (G0 + 8) for p in P], stalk, 8, 6, 22)
    for j in range(3):
        p = P[24 + 15 * j]
        g = W.unit(f * math.cos(2.0 * j) + s * math.sin(2.0 * j) + d * 0.55)
        w.part = "leaf"
        leaf(w, W.unit(p) * max(np.linalg.norm(p), G0 + 12), g, W.unit(d - g * (g @ d)), 62 * size, 56 * size, stalk)


def can(w, d, k):
    """Tipped over in the air, with nobody holding it, and the water comes out in a dozen threads."""
    f, s = ax(d, 2.2 + 1.9 * k)
    body, trim, water = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.BLUE
    c = d * (G0 + 440)
    u = W.unit(d * math.cos(0.42) + f * math.sin(0.42))          # the can's own up, tipped toward its spout
    v = np.cross(s, u) * (1 if np.cross(s, u) @ f > 0 else -1)
    w.part = "can"
    n = 20
    for j in range(5):
        r = 86 - 3.0 * j
        for i in range(n):
            e = math.tau * i / n
            o = v * math.cos(e) + s * math.sin(e)
            w.plate(c + u * (34 * j - 68) + o * r, o, u, (math.tau * r / n * 0.93, 6, 32.5), trim if j in (0, 4) else body)
    for r, m in ((22, 7), (58, 14)):
        for i in range(m):
            e = math.tau * i / m
            o = v * math.cos(e) + s * math.sin(e)
            w.plate(c - u * 88 + o * r, u, o, (math.tau * r / m * 0.86, 5, 34), body)
            if i < m * 0.55 and r > 30:
                w.plate(c + u * 88 - o * r, u, o, (math.tau * r / m * 0.86, 5, 34), trim)
    a, b = c - u * 52 + v * 92, c + u * 78 + v * 262
    g = W.unit(b - a)
    x, y = W.tangent_pair(g)
    L = np.linalg.norm(b - a)
    for j in range(7):
        r = 25 - 1.7 * j
        for i in range(7):
            e = math.tau * i / 7
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(a + g * L * (j + 0.5) / 7 + o * r, o, g, (math.tau * r / 7 * 0.9, 5, L / 7 * 0.94), body)
    for j, r in enumerate((22, 36, 50)):                         # the rose
        for i in range(12):
            e = math.tau * i / 12
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(b + g * (10 + 13 * j) + o * r, W.unit(o - g * 0.9), W.unit(g + o), (math.tau * r / 12 * 0.9, 5, 17), trim)
    w.part = "handle"
    P = [c + u * (62 + 78 * math.sin(q)) - v * (10 + 96 * math.cos(q)) for q in np.linspace(-0.45, 2.7, 40)]
    P = [p for p in P if (p - c) @ u > 92 or np.linalg.norm((p - c) - u * ((p - c) @ u)) > 96]
    strand(w, P, trim, 19, 9, 24, up=lambda m: m - c)
    w.part = "water"
    for i in range(7):
        e = math.tau * i / 6
        o = (x * math.cos(e) + y * math.sin(e)) * (0 if i == 6 else 38)
        p0 = b + g * 44 + o
        vel = g * 150 + o * 1.3
        drop = [p0 + vel * t - d * 265 * t * t for t in np.linspace(0, 1.9, 70)]
        drop = [p for p in drop if np.linalg.norm(p) > G0 + 6]
        Q = W.resample(np.array(drop), 34)
        for j in range(len(Q) - 1):
            h = W.unit(Q[j + 1] - Q[j])
            w.plate((Q[j] + Q[j + 1]) / 2, W.unit(np.cross(h, s)), h, (6, 6, 27 if j % 3 else 15), water)


def scarecrow(w, d, k):
    f, s = ax(d, 1.0 + 2.6 * k)
    c = d * (G0 - 8)
    coat, straw, hat = (W.TEAMS[(k + i) % 3] for i in range(3))
    at = lambda x, y, h: c + s * x + f * y + d * h
    w.part = "scarecrow"
    for i in range(6):
        w.plate(at(0, 0, 20 + 38 * i), f, d, (15, 15, 36), W.BLUE)
    for j in range(7):                                           # the coat, wider at the hem, torn
        h = 176 + 26 * j
        r = 66 - 4.4 * j + (5 if j == 6 else 0)
        n = 14
        for i in range(n):
            if j == 0 and i % 3 == k:
                continue
            e = math.tau * i / n
            o = s * math.cos(e) * 1.15 + f * math.sin(e) * 0.72
            t = W.unit(-s * math.sin(e) * 1.15 + f * math.cos(e) * 0.72)
            w.plate(c + d * h + o * r, W.unit(np.cross(d, t) * -1), d, (math.tau * r * 0.95 / n * 0.92, 6, 25), W.BLUE if i in (3, 4) and j < 6 else hat if (i + 2 * j) % 11 == 0 else coat)
    for z in (1, -1):
        g = W.unit(s * z - d * 0.10)
        x, y = f, np.cross(g, f)
        for j in range(6):
            r = 21 + 1.5 * j
            for i in range(7):
                e = math.tau * i / 7
                o = x * math.cos(e) + y * math.sin(e)
                w.plate(at(0, 0, 322) + g * (66 + 25 * j) + o * r, o, g, (math.tau * r / 7 * 0.92, 5, 24), coat)
        for i in range(8):                                       # straw hands
            e = math.tau * i / 8
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(at(0, 0, 322) + g * 236 + o * 18, W.unit(o - g * 0.5), W.unit(g + o * 0.55), (6, 4, 46), straw)
    head = at(0, 0, 398)
    for i, n in enumerate(W.fibonacci(64)):
        q = W.unit(s * n[0] + f * n[2] + d * n[1])
        w.plate(head + q * 41, q, W.tangent_pair(q)[0], (18, 5, 18.5), straw)
    for z in (1, -1):
        w.plate(head + W.unit(f + s * 0.36 * z + d * 0.18) * 49, W.unit(f + s * 0.36 * z), W.unit(d + s * 0.4 * z), (9, 5, 21), W.BLUE)
    for i in range(5):
        x = (i - 2) * 0.17
        w.plate(head + W.unit(f + s * x - d * (0.42 - 1.4 * x * x)) * 48, W.unit(f + s * x), W.unit(s + d * 2.4 * x), (6, 5, 9), W.BLUE)
    for j, (r, h, m) in enumerate(((66, 32, 16), (88, 28, 20))):
        for i in range(m):
            e = math.tau * i / m
            o = s * math.cos(e) + f * math.sin(e)
            w.plate(head + d * h + o * r, d, o, (math.tau * r / m * 0.9, 5, 21), hat)
    for j in range(4):
        r = 44 - 7 * j
        for i in range(10):
            e = math.tau * i / 10
            o = s * math.cos(e) + f * math.sin(e)
            w.plate(head + d * (46 + 21 * j) + o * r + s * 3 * j * j, W.unit(o + d * 0.3), W.unit(d - o * 0.3), (math.tau * r / 10 * 0.9, 5, 20), W.BLUE if j == 0 else hat)
    w.part = "crow"                                              # quite at home
    for z, x in ((1, 118), (1, 176), (-1, 140)):
        p = at(z * x, 0, 352 - 0.10 * x)
        g = W.unit(s * z * 0.4 + f)
        t = np.cross(d, g)
        w.plate(p + d * 14, t, W.unit(g + d * 0.45), (19, 17, 38), hat)
        w.plate(p + d * 33 + g * 19, t, g, (15, 14, 15), hat)
        w.plate(p + d * 32 + g * 33, t, g, (5, 5, 12), straw)
        w.plate(p + d * 4 - g * 25, t, W.unit(-g - d * 0.4), (5, 15, 22), W.BLUE)


def place(e, q):
    return UP * math.sin(q) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(q)


def tools(w):
    """A fork left standing in the ground, and a spade beside it."""
    for k, (e, q) in enumerate(((0.52, 0.0), (2.62, 0.0), (4.71, 0.0))):
        d = place(e, q)
        f, s = ax(d, 0.7 + k)
        g = W.unit(d + f * 0.16)
        c = d * (G0 - 6)
        w.part = "tool"
        for z, kind in ((-46, 0), (46, 1)):
            p = c + s * z
            if kind == 0:
                for i in range(4):
                    for j in range(2):
                        w.plate(p + s * (i - 1.5) * 17 + g * (20 + 36 * j), f, g, (6, 6, 34), W.BLUE)
                w.plate(p + g * 80, f, s, (11, 8, 62), W.BLUE)
            else:
                for i in (-1, 0, 1):
                    w.plate(p + s * i * 19 + g * 44, W.unit(f - s * 0.16 * i), g, (18, 5, 76), W.BLUE)
            for j in range(6):
                w.plate(p + g * (104 + 32 * j), f, g, (12, 12, 30), W.TEAMS[(k + 1) % 3])
            for i in (1, -1):
                w.plate(p + g * 302 + s * 14 * i, f, W.unit(g + s * 0.55 * i), (9, 9, 34), W.TEAMS[k % 3])
            w.plate(p + g * 322, f, s, (11, 11, 50), W.TEAMS[k % 3])


def ground(w):
    """Dug over in ridges, and a path of planks between the beds."""
    for i, d in enumerate(W.fibonacci(2200) @ H.T):
        q = math.asin(max(-1, min(1, d @ UP))) * G0
        t = np.cross(UP, d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else H[:, 0]
        ridge = math.sin(q / 9.2)
        path = abs(abs(q) - 182) < 15
        w.part = "path" if path else "soil"
        if path:
            w.plate(d * (G0 - 7), d, np.cross(d, t), (22, 6, 30), W.TEAMS[2])
        else:
            w.plate(d * (G0 - 15 + 5 * ridge), W.unit(d + np.cross(d, t) * 0.4 * math.cos(q / 9.2)), t, (25, 6, 29), W.TEAMS[0] if ridge > 0.55 else W.BLUE)
        if i % 37 == 0:
            w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 37) % 3])


WIGWAMS = [place(e, 0.86) for e in (0.0, 2.09, 4.19)] + [place(e, -0.86) for e in (1.05, 3.14, 5.24)]
CANS = [place(1.05, 0.80), place(4.19, -0.80)]
CROWS = [UP, -UP]


def build(w):
    for k, d in enumerate(WIGWAMS):
        wigwam(w, d, k)
    for k, d in enumerate(CANS):
        can(w, d, k)
    for k, d in enumerate(CROWS):
        scarecrow(w, d, k)
    n = 0
    for i in range(12):
        if i % 4 == 1:                                           # the tools stand here
            continue
        (cabbage if i % 2 else pumpkin)(w, place(math.tau * i / 12, 0.0), n, 0.95 + 0.12 * (i % 3))
        n += 1
    for e, q in ((3.14, 0.82), (5.24, 0.82), (0.0, -0.82), (2.09, -0.82)):
        cabbage(w, place(e, q), n, 1.3)
        n += 1
    tools(w)
    ground(w)
    land.first(w, "bean", "crow", "stalk", "scarecrow", "can", "handle", "vine", "leaf", "twine", "cabbage", "pumpkin", "tool", "pole", "water", "path", "soil")


def look(p, t, fov=82):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "wigwam": look(place(0.62, 0.55) * 860, WIGWAMS[0] * 660, 84),
    "inside": look(WIGWAMS[1] * 500 + place(2.6, 0.7) * 1, WIGWAMS[1] * 900 + UP * 30, 100),
    "can": look(place(0.45, 0.30) * 1010, CANS[0] * 800, 88),
    "scarecrow": look(UP * 850 + ax(UP, 1.0)[0] * 400 + ax(UP, 1.0)[1] * 90, UP * 760, 82),
    "rows": look(place(0.35, 0.22) * 760, place(1.05, 0.0) * 480, 88),
}
PARTS = {"nucleus": "Rootball", "membrane": "Allotments", "cytoplasm": ("Butterfly", "streams"), "sky": "Andthenthemouse"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Beetle", "Mass", 5), ("Hummingbird", "Space", 5), ("Firefly", "Charge", 4))]
HIVES = []
