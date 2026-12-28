"""Thirty oil pumps in a field, great iron beams with a head like a horse, all nodding, and none of them in time.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "yesyesyes"
SEED = 3915
NAME = "Yes, Yes, Yes"
DESCRIPTION = "They will agree to anything. There are thirty of them, out in a field, with nobody about, and all day and all night they say yes. Down goes the big iron head, right down, and it thinks about it, and up it comes. Under each one there is a hole no wider than a plate and two miles deep, and every nod brings up about a cupful. They were all started at different times, so there is always one going down as another comes up, and if you look at the whole field at once it makes you want to agree with something. Somebody has painted that one to look like a grasshopper. The cows are used to it. The one by the gate stopped in the summer, with its head up, and it has a nest on it now."
ORIGIN = {
    "maker": "a hole two miles deep and no wider than a plate",
    "today": "a field that agrees with you",
    "needs": "a cupful at a time",
}
G0 = 456.0
H = W.frame([-0.16, 0.96, 0.24], [0.95, 0.20, -0.21])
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


PUMPS = [W.unit(X * v[0] + Y * v[1] + Z * v[2]) for v in W.fibonacci(23)]


def rise(d):
    return 462 + 5 * math.sin(5 * (d @ X)) * math.sin(4 * (d @ Y) + 1)


def axes(k):
    u = PUMPS[k]
    x, y = W.tangent_pair(u)
    a = 0.9 + 0.35 * math.sin(2.7 * k)
    f = x * math.cos(a) + y * math.sin(a)
    return u, f, np.cross(u, f)


def pump(w, k):
    """Two legs, a beam on top, the head at one end and the weight going round at the other."""
    u, f, s = axes(k)
    K = 1.0 if k % 5 else 1.5
    hue = (C, A, B)[k % 3]
    c = u * (rise(u) + 8)
    P = lambda a, h, b=0.0: c + (f * a + u * h + s * b) * K
    phase = 2.39996 * k
    tilt = 0.42 * math.sin(phase) if k != 11 else 0.36
    H = 196
    w.part = "leg"
    for z in (-1, 1):
        for g in (-1, 1):
            a, b = P(52 * g, 4, 34 * z), P(6 * g, H - 10, 11 * z)
            v = W.unit(b - a)
            w.plate((a + b) / 2, W.unit(s * z), v, (13 * K, 11 * K, np.linalg.norm(b - a)), hue)
        for h in (0.3, 0.62):
            w.plate(P(0, H * h, 34 * z * (1 - h) + 11 * z * h), s, f, (9 * K, 8 * K, 104 * K * (1 - h) + 10), W.BLUE)
    v = W.unit(f * math.cos(tilt) + u * math.sin(tilt))
    n = np.cross(s, v) * -1
    n = n if n @ u > 0 else -n
    top = P(0, H)
    w.part = "beam"
    for i in range(6):
        for z in (-1, 1):
            w.plate(top + v * (44 * i - 104) * K + s * z * 11 * K, s, v, (32 * K, 6 * K, 43 * K), hue)
        w.plate(top + v * (44 * i - 104) * K + n * 19 * K, n, v, (28 * K, 7 * K, 43 * K), W.BLUE)
    w.part = "head"                                               # it is part of a circle, so that the rope hangs straight
    h0 = top + v * 142 * K
    for i in range(6):
        a = 0.62 - 0.30 * i
        e = v * math.cos(a) + n * math.sin(a)
        for z in (-1, 1):
            w.plate(top + e * 152 * K + s * z * 13 * K, s, W.unit(n * math.cos(a) - v * math.sin(a)), (40 * K, 7 * K, 47 * K), C if hue != C else A)
        w.plate(top + e * 175 * K, e, W.unit(n * math.cos(a) - v * math.sin(a)), (35 * K, 7 * K, 52 * K), hue)
    for z in (-1, 1):                                             # somebody has given it eyes
        w.part = "eye"
        w.plate(top + (v * math.cos(0.35) + n * math.sin(0.35)) * 152 * K + s * z * 20 * K, s, v, (17 * K, 6 * K, 17 * K), W.BLUE)
    w.part = "rod"
    r = 184 * K
    low = c + f * r + u * 26 * K
    high = top + f * r + u * (20 * math.sin(tilt)) * K
    m = 3
    for i in range(m):
        w.plate(low + (high - low) * (i + 0.5) / m, f, u, (6 * K, 6 * K, np.linalg.norm(high - low) / m * 0.97), W.BLUE)
    w.part = "well"
    for j in range(6):
        a = math.tau * j / 6
        e = f * math.cos(a) + s * math.sin(a)
        w.plate(c + f * r + e * 17 * K + u * 14 * K, e, u, (17 * K, 6 * K, 34 * K), B if hue != B else C)
    w.part = "crank"
    ax = P(-128, 62)
    an = -phase
    for z in (-1, 1):
        e = f * math.cos(an) + u * math.sin(an)
        w.plate(ax + e * 20 * K + s * z * 32 * K, s, e, (16 * K, 9 * K, 88 * K), W.BLUE)
        for i in range(3):
            g = an + 0.42 * (i - 1)
            e2 = f * math.cos(g) + u * math.sin(g)
            w.plate(ax + e2 * 62 * K + s * z * 32 * K, s, W.unit(u * math.cos(g) - f * math.sin(g)), (30 * K, 13 * K, 29 * K), C if hue != C else B)
        b = top - v * 124 * K + s * z * 20 * K
        a1 = ax - e * 14 * K + s * z * 20 * K
        w.plate((a1 + b) / 2, s, W.unit(b - a1), (9 * K, 7 * K, np.linalg.norm(b - a1)), hue)
    w.part = "box"
    block(w, P(-128, 0), u, f, (44 * K, 48 * K, 74 * K), hue)
    if k == 11:                                                   # this one stopped, and there is a nest on it
        t = top + v * 78 * K + n * 40 * K
        for i in range(10):
            a = math.tau * i / 10
            e = f * math.cos(a) + s * math.sin(a)
            w.part = "nest"
            w.plate(t + e * 34 + u * 10 * (i % 2), W.unit(e + u * 0.5), W.unit(np.cross(u, e) + u * 0.2 * (-1) ** i), (11, 7, 19), C if i % 2 else B)


def pumps(w):
    for k in range(len(PUMPS)):
        pump(w, k)


def pipes(w):
    """It all goes down the same pipe in the end."""
    for k, u in enumerate(PUMPS):
        best = sorted(((float(u @ v), j) for j, v in enumerate(PUMPS) if j > k), reverse=True)[:1]
        for g, j in best:
            v = PUMPS[j]
            T = math.acos(g)
            n = max(4, round(T * 480 / 60))
            s = W.unit(np.cross(u, v))
            for i in range(n):
                t = T * (i + 0.5) / n
                d = (u * math.sin(T - t) + v * math.sin(t)) / math.sin(T)
                for z in (-1, 1):
                    w.part = "pipe"
                    w.plate(d * (rise(d) + 21) + s * (118 + 13 * z), d, np.cross(s, d), (17, 15, T * 480 / n * 0.95), A if i % 4 else C)


def tanks(w):
    spots = []
    for v in W.fibonacci(90):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if all(math.acos(min(1, d @ p)) > 0.40 for p in PUMPS) and all(d @ q < 0.85 for q in spots):
            spots.append(d)
    for k, d in enumerate(spots[:7]):
        x, y = W.tangent_pair(d)
        R, H = 60, 74 + 24 * (k % 3)
        n = 14
        for j in range(n):
            a = math.tau * j / n
            e = x * math.cos(a) + y * math.sin(a)
            for h in range(2):
                w.part = "tank"
                w.plate(d * (rise(d) + 8 + H * (h + 0.5) / 2) + e * R, e, d, (math.tau * R / n * 0.95, 8, H / 2 * 0.95), W.BLUE if h == 0 else B)
        for rr, m in ((18, 5), (44, 11)):
            for j in range(m):
                a = math.tau * j / m
                e = x * math.cos(a) + y * math.sin(a)
                w.plate(d * (rise(d) + 12 + H + 10 * (rr == 18)) + e * rr, W.unit(d + e * 0.3), np.cross(d, e), (25, 7, math.tau * rr / m * 0.94), A)


def cows(w):
    for i in range(26):
        d = dirn(2.39996 * i + 0.5, math.asin(1 - 2 * (i + 0.5) / 26))
        if any(d @ p > 0.968 for p in PUMPS):
            continue
        x, y = W.tangent_pair(d)
        f = x * math.cos(i) + y * math.sin(i)
        s = np.cross(d, f)
        c = d * (rise(d) + 8)
        w.part = "cow"
        w.plate(c + d * 36, d, f, (24, 26, 54), W.BLUE if i % 2 else C)
        w.plate(c + d * 42 + f * 1, d, f, (27, 16, 20), C if i % 2 else W.BLUE)
        w.plate(c + d * 26 + f * 37, W.unit(f - d * 0.5), s, (17, 25, 16), W.BLUE)
        for a in (-19, 19):
            for z in (-1, 1):
                w.plate(c + d * 11 + f * a + s * z * 8, f, d, (6, 6, 22), W.BLUE)


def field(w):
    def paint(d, i, h):
        k = max(range(len(PUMPS)), key=lambda j: PUMPS[j] @ d)
        g = PUMPS[k] @ d
        if g > 0.965:
            return ("yard", W.BLUE, False, 0)
        return ("grass", B if (h // 2) % 2 else A if (h // 2) % 4 == 0 else W.BLUE, (i + h) % 5 == 0, 0)
    ground(w, rise, 30, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pumps(w)
    tanks(w)
    pipes(w)
    cows(w)
    field(w)
    core(w)
    air.fill(w, "bucket", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="car")
    land.first(w, "eye", "nest", "head", "rod", "crank", "beam", "leg", "well", "box", "cow", "tank", "pipe", "yard", "grass", "core")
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
    "whole": look(eye(0.3, 960, 300), Y * 0, 106, Y),
    "yes": look(axes(5)[0] * 640 + axes(5)[2] * 400 + axes(5)[1] * 90, axes(5)[0] * 640, 100, axes(5)[0]),
    "head": look(axes(10)[0] * 700 + axes(10)[1] * 520 + axes(10)[2] * 120, axes(10)[0] * 690, 92, axes(10)[0]),
    "under": look(axes(4)[0] * 530 - axes(4)[1] * 60 + axes(4)[2] * 210, axes(4)[0] * 640 + axes(4)[1] * 60, 106, axes(4)[0]),
    "field": look(dirn(4.3, 0.5) * 730, dirn(4.9, 0.2) * 590, 106, dirn(4.5, 0.4)),
    "far": look(eye(3.3, 900, -480), Y * 0, 108, Y),
}
PARTS = {"nucleus": "Anvil", "membrane": "Harvesthome", "cytoplasm": ("Gallop", "even"), "sky": "Longears"}
FLORA = [
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Charge", 4), ("SwordBill", "Mass", 4), ("Equus", "Time", 2), ("Helix", "Space", 4), ("Mantid", "Mass", 4))]
HIVES = []
