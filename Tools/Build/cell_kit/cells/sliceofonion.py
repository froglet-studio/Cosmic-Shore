"""A bull's-eye of rock rings as wide as a city that was once the inside of a hill.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sliceofonion"
SEED = 3949
NAME = "A Hill With the Top Rubbed Off"
DESCRIPTION = "A dome of rock layers worn flat until it is a target of rings, ridges and valleys, seen from space by astronauts."
ORIGIN = {
    "maker": "a hill that was pushed up and then rubbed out",
    "today": "an onion with the top off",
    "needs": "a hundred million years of weather",
}
G0 = 456.0
H = W.frame([0.16, 0.24, 0.96], [0.22, 0.95, -0.21])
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


LAYERS = ((0.26, 600.0, "C"), (0.52, 712.0, "A"), (0.80, 836.0, "B"), (1.10, 972.0, "C"))
HUE = {"A": A, "B": B, "C": C}


def rise(d):
    """Hard rock stands up and soft rock does not. Each ridge leans outwards, because the hill did."""
    a = math.acos(max(-1, min(1, float(d @ Z))))
    r = 466 + 3 * math.sin(8 * (d @ X)) * math.sin(7 * (d @ Y))
    for t, _, _ in LAYERS:
        x = a - t
        if x < 0:
            r += 56 * smooth(-0.045, 0.0, x)
        elif x < 0.20:
            r += 56 * (1 - x / 0.20)
    return r


def shells(w):
    """This is the hill. It is not there any more, but this is where it was."""
    for k, (t, top, hue) in enumerate(LAYERS):
        base, R = 470 * math.cos(t), 470 * math.sin(t)
        H = top - base
        ribs = 10 + 4 * k
        n = 8 + 2 * k
        for i in range(ribs):
            a = math.tau * (i + 0.5 * (k % 2)) / ribs
            o = X * math.cos(a) + Y * math.sin(a)
            if abs(math.remainder(a, math.tau)) < 0.36 + 0.24 * k:  # and here is where somebody has had a slice
                continue
            for j in range(n):
                g = math.pi / 2 * (j + 0.9) / (n + 0.6)
                if j == n - 1 and i % 2:
                    continue
                p = Z * (base + H * math.sin(g)) + o * R * math.cos(g)
                v = W.unit(Z * H * math.cos(g) - o * R * math.sin(g))
                nn = W.unit(np.cross(np.cross(v, o), v))
                L = math.hypot(H * math.cos(g), R * math.sin(g)) * math.pi / 2 / (n + 0.6)
                worn = 1 - 0.65 * g / (math.pi / 2)
                w.part = "ghost"
                w.plate(p, nn, v, (50 * worn + 4, 8, L * (0.60 + 0.25 * worn)), HUE[hue] if j % 3 else W.BLUE)
        for h in range(2):                                        # what the wind has not got round to yet
            m = round(math.tau * R / 46)
            for i in range(m):
                if math.sin(5 * math.tau * i / m + 2 * k) + 0.6 * math.sin(11 * math.tau * i / m) < 0.25 + 0.7 * h:
                    continue
                a = math.tau * (i + 0.5 * h) / m
                o = X * math.cos(a) + Y * math.sin(a)
                g = 0.10 + 46 * (h + 0.5) / H
                p = Z * (base + H * math.sin(g) + 38) + o * R * math.cos(g)
                w.part = "crag"
                w.plate(p, W.unit(o + Z * 0.25), Z, (math.tau * R / m * 0.92, 16, 42), HUE[hue] if (i + h) % 2 else W.BLUE)


def visitors(w):
    """You can see it from up here. You cannot see it from down there at all."""
    c = Z * 1050 + X * 150                                        # a tin with a window
    ax, x, y = X, Y, Z
    for h in range(4):
        r = (34, 48, 48, 40)[h]
        for j in range(10):
            a = math.tau * j / 10
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "tin"
            w.plate(c + ax * (h * 34 - 50) + o * r, o, ax, (math.tau * r / 10 * 0.94, 8, 32), (C, W.BLUE, B, W.BLUE)[h])
    for z in (-1, 1):
        w.part = "wing"
        for i in range(3):
            w.plate(c + x * z * (78 + 42 * i), y, x, (54, 6, 38), A if i % 2 else B)
    w.part = "people"
    person(w, c - Z * 160 - X * 60, -Z, X, C, W.BLUE, (2.8, 1.2), 0.9)
    for i in range(6):
        w.part = "rope"
        t = (i + 0.5) / 6
        w.plate(c - Z * (50 + 62 * t) - X * 60 * t, X, W.unit(Z * 62 + X * 60), (5, 5, 13), A)
    for i in range(9):                                            # and the ones who have walked over it for three days
        a = 0.35 + 0.115 * i
        t = 0.70
        d = W.unit((X * math.cos(a) + Y * math.sin(a)) * math.sin(t) + Z * math.cos(t))
        f = W.unit(-X * math.sin(a) + Y * math.cos(a))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        hue = (A, C, B)[i % 3]
        w.part = "camel"
        w.plate(c + d * 46, d, f, (20, 20, 44), hue)
        w.plate(c + d * 63, d, f, (14, 13, 18), hue)
        w.plate(c + f * 31 + d * 60, f, d, (9, 9, 34), hue)
        w.plate(c + f * 41 + d * 80, d, f, (9, 9, 20), hue)
        for g in (-14, 14):
            for z in (-1, 1):
                w.plate(c + f * g + s * z * 7 + d * 17, f, d, (6, 6, 33), W.BLUE)
    for i in range(48):
        a = 2.39996 * i
        t = (0.13, 0.40, 0.68, 0.98, 1.36, 1.75, 2.2, 2.7)[i % 8]
        d = W.unit((X * math.cos(a) + Y * math.sin(a)) * math.sin(t) + Z * math.cos(t))
        w.sow(d * (rise(d) + 2), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def rings(w):
    """The ground, in its own rings round Z."""
    rows = 40
    for r in range(rows):
        a = math.pi * (r + 0.5) / rows
        n = max(5, round(math.tau * 480 * math.sin(a) / 52))
        k = sum(a > t - 0.05 for t, _, _ in LAYERS)
        for i in range(n):
            q = math.tau * (i + 0.5 * (r % 2)) / n
            o = X * math.cos(q) + Y * math.sin(q)
            d = W.unit(o * math.sin(a) + Z * math.cos(a))
            e = 0.02
            d1, d0 = (W.unit(o * math.sin(a + g) + Z * math.cos(a + g)) for g in (e, -e))
            v = W.unit(d1 * rise(d1) - d0 * rise(d0))
            t = np.cross(d, v)
            nn = W.unit(np.cross(v, t))
            nn = nn if nn @ d > 0 else -nn
            high = rise(d) > 494
            hue = (B, W.BLUE, B, W.BLUE, C)[k]
            if high:
                hue = HUE[LAYERS[min(3, max(0, k - 1))][2]]
            elif a > 1.40:
                hue = (W.BLUE, B, W.BLUE, C, A)[r % 5]
            w.part = "ridge" if high else "sand"
            w.plate(d * rise(d), nn, W.unit(t), (math.pi * 480 / rows * 0.95, 9, math.tau * 480 * math.sin(a) / n * 0.95), hue)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    visitors(w)
    shells(w)
    rings(w)
    core(w)
    air.fill(w, "camel", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "tin", "wing", "rope", "camel", "crag", "ghost", "ridge", "sand", "core")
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
    "whole": look(X * 980 + Z * 780 + Y * 160, Z * 470, 104, Z),
    "above": look(Z * 1130 - X * 150 - Y * 120, Z * 300, 108, Y),
    "inside": look(Z * 505 + X * 60 - Y * 90, Z * 760 + Y * 190, 112, X),
    "between": look(X * 610 + Z * 720, Z * 560 - X * 60, 108, Z),
    "camels": look(W.unit(X * 0.75 + Y * 0.28 + Z * 0.72) * 640, W.unit(X * 0.35 + Y * 0.60 + Z * 0.72) * 520, 104, W.unit(X * 0.5 + Y * 0.4 + Z * 0.7)),
    "far": look(X * 980 + Z * 330 - Y * 260, Z * 240, 106, Z),
}
PARTS = {"nucleus": "Peaks", "membrane": "Mudflat", "cytoplasm": ("Slicing", "layers"), "sky": "Grooves"}
FLORA = [
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Rosette", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rupicola", "Space", 4), ("Llama", "Time", 2), ("Styracosaurus", "Charge", 2), ("Pterosaur", "Space", 2), ("Ankylosaur", "Mass", 2))]
HIVES = []
