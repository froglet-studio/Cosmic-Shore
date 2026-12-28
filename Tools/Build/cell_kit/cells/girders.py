"""A town that is only half up. Everything that will be hidden is still in sight.

A tall building is a cage first. The floors are poured into it one at a time from below, the skin is hung on from the bottom, and the crane that
lifts it all climbs up on its own work, so for a while the top is all air and the foot is already somebody's front door.
"""
import math

import numpy as np

import land
import world as W

KEY = "girders"
SEED = 1181
NAME = "Topping Out"
DESCRIPTION = "Ten towers are going up at once, steel at the top and glass at the foot. Fly in one side of the cage and out of the other between the floors, dodge what the cranes are lifting, and be the first to get to the top."
ORIGIN = {
    "maker": "builders that climb what they have built to build the rest",
    "today": "colonies here are shown whole (/fauna-ladder, Big and Giant)",
    "needs": "a colony shown while it is still being made, bones first",
}
H = W.frame([0.31, 0.71, 0.63], [0.9, -0.2, -0.2])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(10)]
STOREYS = (11, 7, 9, 5, 12, 8, 10, 6, 11, 4)
BAY, TALL = 44.0, 43.0


def frame(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.9 * k + 0.2
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def tower(w, k):
    d, x, y = frame(k)
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    top = STOREYS[k]
    at = lambda u, v, h: d * (G0 - 6 + h) + x * u * BAY + y * v * BAY
    grid = (-1.5, -0.5, 0.5, 1.5)
    for s in range(top):
        h = s * TALL
        shy = 1 if s >= top - 2 and k % 2 else 0                 # the last bays are not there yet
        part = lambda u, v: not (shy and u > 0.6)
        w.part = "column"
        for u in grid:
            for v in grid:
                if part(u, v):
                    w.plate(at(u, v, h + TALL / 2), x, d, (8, 8, TALL * 0.86), team if s >= top * 0.45 else W.BLUE)
        w.part = "beam"
        for u in grid:
            for m in (-1, 0, 1):
                if part(u, m):
                    w.plate(at(u, m, h + TALL), d, y, (6, 9, BAY * 0.78), other if s >= top * 0.45 else W.BLUE)
                if part(m, u) and not (shy and m > 0):
                    w.plate(at(m, u, h + TALL), d, x, (6, 9, BAY * 0.78), other if s >= top * 0.45 else W.BLUE)
        w.part = "brace"                                         # crossed stays on two of the faces
        for z in (-1, 1):
            m = 1 if (s + (z > 0)) % 2 else -1
            w.plate(at(0, 1.5 * z, h + TALL / 2), y, W.unit(x * m * BAY + d * TALL), (3, 3, 52), third)
        w.part = "floor"
        if s < top * 0.72:
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    if (u, v) == (0, 0) or (u + 2 * v + s) % 5 == 0:
                        continue                                 # the lift shaft, and what has not been poured
                    w.plate(at(u, v, h + TALL + 8), d, x, (BAY * 0.86, 4, BAY * 0.86), W.BLUE)
        w.part = "skin"
        if s < top * 0.42:
            for z in (-1, 1):
                for m in (-1, 0, 1):
                    if (m + s + (z > 0)) % 4 == 3:
                        continue
                    w.plate(at(m, 1.70 * z, h + TALL * 0.55), y * z, d, (BAY * 0.84, 4, TALL * 0.80), third if (m + s) % 2 else team)
                    w.plate(at(1.70 * z, m, h + TALL * 0.55), x * z, d, (BAY * 0.84, 4, TALL * 0.80), team if (m + s) % 2 else third)
    crane(w, k, d, x, y, at, top)
    w.part = "hoist"                                             # the lift that runs up the outside
    w.rod([at(2.15, 0, 0), at(2.15, 0, top * TALL - 20)], 6, 6, 30, W.BLUE, normal=x, fill=0.93)
    p = at(2.15, 0.36, TALL * (1.3 + (k * 0.618 % 1) * top * 0.6))
    for z in (1, -1):
        w.plate(p + y * z * 10, y, d, (19, 4, 27), other)
        w.plate(p + d * z * 15, d, y, (19, 4, 17), other)
    w.sow(at(-2.7, 1.2, 8), d, (W.CLIMB, W.BED)[k % 2])


def crane(w, k, d, x, y, at, top):
    """Mast, cab, a long arm out one way with a load on it and a short one the other way with a weight."""
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    base, up = at(0, 0, top * TALL - 30), 128.0
    c = base + d * up
    e = 2.2 * k + 0.6
    f = x * math.cos(e) + y * math.sin(e)
    s = np.cross(d, f)
    w.part = "mast"
    for a in (-1, 1):
        for b in (-1, 1):
            w.rod([base + x * a * 8 + y * b * 8, c + x * a * 8 + y * b * 8], 4, 4, 30, team, normal=x, fill=0.95)
    for j in range(6):
        for m, (o, t) in enumerate(((x, y), (y, x))):
            z = 1 if (j + m) % 2 else -1
            for q in (1, -1):
                w.plate(base + d * (12 + 21 * j) + o * 9.5 * q, o, W.unit(d + 0.75 * t * z), (3, 3, 20), team)
    w.part = "jib"
    reach = 212.0
    for m in (-1, 1):
        w.rod([c + s * m * 8 + d * 6 - f * 74, c + s * m * 8 + d * 6 + f * reach], 4.5, 4.5, 31, team, normal=d, fill=0.95)
    w.rod([c + d * 23 - f * 20, c + d * 21 + f * (reach - 10)], 4.5, 4.5, 31, team, normal=d, fill=0.95)
    for j in range(14):
        q = 10 + j * 14.6
        z = 1 if j % 2 else -1
        for m in (-1, 1):
            w.plate(c + f * q + s * m * 4.4 + d * 14, W.unit(s * m + 0.5 * d), W.unit(f * z * 0.8 + d * 0.9 - s * m * 0.4), (3, 3, 15), W.BLUE)
    w.part = "cab"
    w.plate(c + s * 17 + d * 4, d, f, (15, 19, 22), other)
    w.rod([c + d * 10, c + d * 62], 5, 5, 25, team, normal=f, fill=0.92)
    w.rod([c + d * 60, c + d * 25 + f * 150], 3, 3, 33, W.BLUE, normal=s, fill=0.95)
    w.rod([c + d * 60, c + d * 13 - f * 66], 3, 3, 33, W.BLUE, normal=s, fill=0.95)
    for j in range(3):
        w.plate(c - f * (46 + 13 * j) - d * 9, f, s, (24, 11, 25), third)
    w.part = "load"
    out = 84 + 92 * ((k * 0.618) % 1.0)
    drop = 74 + 60 * ((k * 0.382) % 1.0)
    p = c + f * out - d * drop
    for z in (-1, 1):
        w.rod([c + f * out + s * z * 5, p + d * 34], 2.5, 2.5, 24, W.BLUE, normal=f, fill=0.93)
        w.plate(p + d * 20 + s * z * 21, f, W.unit(d * 27 - s * z * 42), (2.5, 2.5, 44), W.BLUE)
    if k % 3 == 0:                                               # girders, a skip, or a stack of glass
        for j in range(3):
            for h, t in ((-4, 16), (4, 16)):
                w.plate(p + f * (j - 1) * 20 + d * h, d, s, (t, 3, 108), other)
            w.plate(p + f * (j - 1) * 20, f, s, (5, 3, 108), W.BLUE)
    elif k % 3 == 1:
        for i in range(6):
            q = math.tau * i / 6
            o = f * math.cos(q) + s * math.sin(q)
            w.plate(p - d * 12 + o * 23, W.unit(o - 0.35 * d), W.unit(d + 0.35 * o), (21, 4, 32), other)
        w.plate(p - d * 29, d, f, (27, 5, 27), other)
    else:
        for j in range(5):
            w.plate(p + f * (j - 2) * 9 - d * 6, f, s, (38, 4, 62), other if j % 2 else W.BLUE)


def site(w):
    """Roads round each plot, a fence, stacks of steel, and holes where the next ones go."""
    for i, d in enumerate(W.fibonacci(1450) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q, x, y = frame(k)
        v = d / (d @ q) * G0 - q * G0
        far = max(abs(v @ x), abs(v @ y))
        t = W.unit(x - d * (x @ d))
        road = 142 < far < 176
        w.part = "ground"
        w.plate(d * (G0 - (20 if road else 13)), d, t, (28, 6, 29), W.TEAMS[k % 3] if 176 <= far < 200 else W.BLUE)
        if i % 53 == 0 and far > 205:
            w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.WATER)[(i // 53) % 3])
    for k in range(10):
        d, x, y = frame(k)
        g = lambda u, v, h: W.unit(d * G0 + x * u + y * v) * (G0 + h)
        w.part = "fence"
        for z in (-1, 1):
            for i in range(9):
                u = (i - 4) * 29
                if i == 4:
                    continue
                for p, n, t in ((g(u, 130 * z, 6), y, x), (g(130 * z, u, 6), x, y)):
                    w.plate(p, n, t, (24, 4, 26), W.BLUE if i % 2 else W.TEAMS[(k + 1) % 3])
        w.part = "stack"
        for m in range(3):
            for h in range(3 - m):
                w.plate(g(-104, -40 + (m + h * 0.5) * 17, 11 * h), d, x, (13, 9, 44), W.TEAMS[(k + 2) % 3])


def people(w):
    """Beams on their way from one place to another with nobody holding them."""
    for m, d in enumerate(W.fibonacci(60) @ H.T):
        c = d * (640 + 420 * ((m * 0.618) % 1.0))
        if any(np.linalg.norm(c - s * max(G0, min(G0 + STOREYS[k] * TALL + 160, c @ s))) < 178 for k, s in enumerate(SPOTS)):
            continue
        a, b = W.tangent_pair(d)
        f = W.unit(a * math.cos(2.4 * m) + b * math.sin(2.4 * m) + 0.25 * d * math.sin(m))
        s = W.unit(np.cross(d, f))
        n = np.cross(f, s)
        w.part = "girder"
        for h in (-13, 13):
            for q in (-1, 0, 1):
                w.plate(c + n * h + f * q * 46, n, f, (24, 5, 43), W.TEAMS[m % 3])
        for q in (-1, 0, 1):
            w.plate(c + f * q * 46, s, f, (20, 5, 43), W.TEAMS[m % 3] if q else W.BLUE)


def build(w):
    for k in range(10):
        tower(w, k)
    people(w)
    site(w)
    land.first(w, "load", "jib", "cab", "mast", "girder", "hoist", "column", "beam", "skin", "brace", "floor", "fence", "stack", "ground")


def by(k, side, out, up, aim=0.6, fov=84):
    d, x, y = frame(k)
    c = d * (G0 + STOREYS[k] * TALL * aim)
    return {"pos": (c + x * side + y * out + d * up).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 78, "elevation": 30, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "tower": by(0, 300, 260, 30),
    "crane": by(4, -260, 250, 60, 1.05),
    "inside": by(8, 45, 66, -20, 0.72, 100),
    "foot": by(5, 260, -230, -40, 0.4),
    "load": by(3, 250, 200, 40, 1.1),
}
PARTS = {"nucleus": "Traffic", "membrane": "Highbridge", "cytoplasm": ("Bolt", "streams"), "sky": "Downtown"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Firefly", "Charge", 7), ("Beetle", "Mass", 5), ("Silkmoth", "Time", 4))]
HIVES = []
