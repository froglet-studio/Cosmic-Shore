"""Rafts of poles on a flat green bay, with thousands of oysters hanging down from them on long ropes into the water.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "threeyearsold"
SEED = 3924
NAME = "They Do Not Like to Be Hurried"
DESCRIPTION = "It looks like nothing at all. It is a lot of poles tied together, floating on a bay, and a man on a box. But underneath, on every pole, there are ropes, and on every rope, one above another all the way down, there are oysters. They are doing nothing. It is what they are best at. They have got their mouths a little bit open, and the whole sea goes in at one side and out at the other, and comes out cleaner. It takes three years. You cannot do anything to make it quicker, and he has tried music. Now and then he pulls one up to see how it is, and it shuts. The ones on the end rope always do better, and he does not know why that is, and it annoys him. His father had the same raft, and it annoyed him as well."
ORIGIN = {
    "maker": "a green bay, with nobody in a hurry",
    "today": "a curtain that is asleep",
    "needs": "three years",
}
G0 = 456.0
H = W.frame([0.12, 0.98, 0.15], [0.98, -0.14, 0.13])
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


RAFTS = [W.unit(X * v[0] + Y * v[1] + Z * v[2]) for v in ((0.15, 0.97, 0.2), (0.95, 0.12, -0.28), (-0.35, 0.18, -0.92), (-0.88, -0.05, 0.46), (0.32, -0.30, 0.90), (0.05, -0.97, -0.22))]
TOP = 880.0


def axes(k):
    u = RAFTS[k]
    x, y = W.tangent_pair(u)
    a = 0.6 * k + 0.3
    return u, x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)


def oyster(w, c, out, down, K, wide, hue):
    """Two halves and a gap. It is thinking."""
    s = np.cross(out, down)
    for z in (-1, 1):
        n = W.unit(out * z + down * 0.30 * wide)
        w.part = "oyster"
        w.plate(c + out * z * 9 * K + down * (-3) * K, n, W.unit(down - n * (down @ n)), (37 * K, 7 * K, 45 * K), hue if z > 0 else W.BLUE)
    if wide > 0.8:
        w.part = "pearl"
        w.plate(c + down * 9 * K, out, down, (10 * K, 10 * K, 10 * K), C if hue != C else A)


def rafts(w):
    for k in range(len(RAFTS)):
        u, f, s = axes(k)
        nx, ny = 6, 5
        gx, gy = 92, 92
        for j in range(ny):                                       # poles one way
            y = (j - (ny - 1) / 2) * gy
            for i in range(nx):
                w.part = "pole"
                w.plate(u * (TOP + 7) + f * (i - (nx - 1) / 2) * gx + s * y, s, f, (15, 13, gx * 0.97), C)
        for i in range(nx):                                       # and the other
            x = (i - (nx - 1) / 2) * gx
            for j in range(ny):
                w.part = "pole"
                w.plate(u * (TOP + 23) + f * x + s * (j - (ny - 1) / 2) * gy, f, s, (15, 13, gy * 0.97), W.BLUE)
        for z in (-1, 1):                                         # barrels, to keep it all up
            for j in range(3):
                c = u * (TOP + 6) + f * z * (nx * gx / 2 + 22) + s * (j - 1) * 150
                for a in range(6):
                    q = math.tau * a / 6
                    e = u * math.cos(q) + f * math.sin(q)
                    w.part = "barrel"
                    w.plate(c + e * 25, e, s, (27, 7, 88), B)
        for i in range(nx):
            for j in range(ny):
                p = u * TOP + f * (i - (nx - 1) / 2) * gx + s * (j - (ny - 1) / 2) * gy
                m = 5 if (i * 3 + j * 5 + k) % 4 else 4
                hue = (A, B, A)[(i + j) % 3] if j not in (0, ny - 1) else C
                sway = 0.05 * math.sin(1.3 * i + k)
                down = W.unit(-u + f * sway)
                for h in range(m):
                    c = p + down * (44 + 56 * h) + s * 5 * math.sin(2 * h + i)
                    a = 1.9 * h + i + 2 * j
                    out = W.unit(f * math.cos(a) + s * math.sin(a) - down * ((f * math.cos(a) + s * math.sin(a)) @ down))
                    oyster(w, c, out, down, 0.98, 0.5 + 0.5 * math.sin(2.6 * h + 1.1 * i + 0.7 * j), hue)
                    w.part = "rope"
                    w.plate(c - down * 28, out, down, (5, 5, 13), W.BLUE)
                if (i + j + k) % 5 == 0:
                    w.sow(p + u * 32, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
        c = u * (TOP + 31) + f * 60 + s * 46                      # a man on a box
        w.part = "box"
        block(w, c, u, f, (38, 24, 38), B)
        w.part = "people"
        person(w, c + u * 32, u, f, C, A, (1.4, 1.5), 1.2)
        v = W.unit(f + u * 0.8)
        w.part = "string"
        w.plate(c + u * 118 + v * 62, s, v, (6, 6, 104), W.BLUE)
        q = c + u * 118 + v * 114
        for h in range(3):
            w.plate(q - u * (17 + 38 * h), f, u, (4, 4, 30), W.BLUE)
        oyster(w, q - u * 142, f, -u, 1.1, 0, A)


def rise(d):
    return 458 + 9 * math.sin(5 * (d @ X) + 1) * math.sin(6 * (d @ Z)) + 5 * math.sin(11 * (d @ Y))


def bed(w):
    ground(w, rise, 28, lambda d, i, h: ("bed", W.BLUE if rise(d) > 455 else A if (d @ X) > 0 else B, (i + h) % 4 == 0, 0))
    for i in range(26):                                           # weed, going with the tide
        d = dirn(2.39996 * i, math.asin(1 - 2 * (i + 0.5) / 26))
        x, y = W.tangent_pair(d)
        for b in range(3):
            q = 2.1 * b + i
            e = x * math.cos(q) + y * math.sin(q)
            last = d * (rise(d) + 6) + e * 12
            for h in range(4):
                nxt = last + W.unit(d + e * (0.15 + 0.16 * h) + x * 0.35 * math.sin(h + i)) * 38
                v = W.unit(nxt - last)
                w.part = "weed"
                w.plate((last + nxt) / 2, W.unit(np.cross(v, np.cross(d, e))), v, (21 - 4 * h, 5, 36), B if i % 2 else A)
                last = nxt


def swells(w):
    """The top of the water, only here and there, where the light is on it."""
    for i in range(150):
        v = W.fibonacci(150)[i]
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if any(d @ u > 0.90 for u in RAFTS) or math.sin(5 * (d @ X) + 3 * (d @ Y)) < 0.0:
            continue
        x, y = W.tangent_pair(d)
        a = 3 * (d @ Z)
        w.part = "swell"
        w.plate(d * (TOP + 8 * math.sin(3 * i)), W.unit(d + x * 0.12 * math.sin(i)), x * math.cos(a) + y * math.sin(a), (44, 5, 98), W.BLUE if i % 3 else A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    rafts(w)
    swells(w)
    bed(w)
    core(w)
    land.first(w, "people", "string", "box", "pearl", "pole", "barrel", "oyster", "rope", "weed", "swell", "bed", "core")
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
    "whole": look(eye(0.5, 1080, 330), Y * 60, 100, Y),
    "rows": look(axes(0)[0] * 740 + axes(0)[1] * 330 + axes(0)[2] * 46, axes(0)[0] * 740, 104, axes(0)[0]),
    "under": look(axes(1)[0] * 560 + axes(1)[1] * 150, axes(1)[0] * 860 - axes(1)[1] * 60, 106, axes(1)[1]),
    "man": look(axes(3)[0] * 1050 + axes(3)[1] * 330 - axes(3)[2] * 120, axes(3)[0] * 920, 96, axes(3)[0]),
    "bay": look(W.unit(RAFTS[4] + RAFTS[1] * 0.7) * 660, RAFTS[4] * 730, 106, RAFTS[4]),
    "far": look(eye(3.6, 1060, -420), Y * 0, 104, Y),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Throughtheeye", "cytoplasm": ("Quayside", "layers"), "sky": "Nursery"}
FLORA = [
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Liverwort", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macrochelys", "Time", 4), ("Hapalochlaena", "Charge", 4), ("Cotylorhiza", "Mass", 4), ("FlyingFrog", "Space", 3), ("Scallop", "Space", 4))]
HIVES = []
