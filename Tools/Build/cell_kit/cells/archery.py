"""Loose.

That one was the wind. So was that one. That one was a wasp.
"""
import math

import numpy as np

import land
import world as W

KEY = "archery"
SEED = 1637
NAME = "That One Was the Wind"
DESCRIPTION = "Seven archers have loosed at seven great targets, and each arrow is drawn at moment after moment of its flight, up off the string, over the top and down. Fly along beside one from the bow to the target, or thread the arc between two arrows. Every target has a few in it already, and there are always some in the grass behind."
ORIGIN = {
    "maker": "a summer club with a rope that nobody may cross",
    "today": "arcs of flight here belong to somersaults and siege engines (Mum, Watch This, Return to Sender)",
    "needs": "one arrow at many moments, and somewhere for it to go",
}
H = W.frame([0.44, 0.71, 0.55], [0.87, -0.10, -0.48])
G0 = 456.0
N = 7
SPOTS = W.fibonacci(N) @ H.T
GAP = 0.86                                                       # from bow to target, round the world


def _lanes():
    """Which way each target faces, so that its archer stands clear of everybody else."""
    taken, out = list(SPOTS), []
    for k in range(N):
        d = SPOTS[k]
        a, b = W.tangent_pair(d)
        best = max((min([math.acos(np.clip(q @ (d * math.cos(GAP) + f * math.sin(GAP)), -1, 1)) for i, q in enumerate(taken) if i != k])
                    + 0.5 * min([math.acos(np.clip(q @ (d * math.cos(GAP / 2) + f * math.sin(GAP / 2)), -1, 1)) for i, q in enumerate(taken) if i != k]), t, f)
                   for t in np.linspace(0, math.tau, 48, endpoint=False) for f in (a * math.cos(t) + b * math.sin(t),))
        f = best[2]
        out.append(f)
        taken += [d * math.cos(GAP) + f * math.sin(GAP), d * math.cos(GAP / 2) + f * math.sin(GAP / 2)]
    return out


FACE = _lanes()


def at(k, e, h, side=0.0):
    """A point e radians out from target k toward its archer: (point, up, toward the archer, sideways)."""
    d, f = SPOTS[k], FACE[k]
    u = d * math.cos(e) + f * math.sin(e)
    g = f * math.cos(e) - d * math.sin(e)
    s = np.cross(d, f)
    return u * (G0 + h) + s * side, u, g, s


def arrow(w, c, v, up, long, hue, trim, buried=0.0):
    """An arrow about c, pointing along v."""
    s = W.unit(np.cross(v, up))
    o = np.cross(s, v)
    n = 3
    for i in range(n):
        x = (i - 1) * long / n
        if x < long / 2 - buried:
            w.plate(c + v * x, o, v, (8, 8, long / n * 0.95), W.BLUE)
    if buried == 0:
        w.plate(c + v * (long / 2 + 12), o, v, (17, 7, 14), trim)
        w.plate(c + v * (long / 2 + 25), o, v, (9, 6, 11), trim)
    for j in range(3):
        a = math.tau * j / 3 + math.pi / 2
        r = s * math.cos(a) + o * math.sin(a)
        for i, wide in enumerate((19, 15)):
            w.plate(c - v * (long / 2 - 11 - 21 * i) + r * (5 + wide / 2), np.cross(v, r), v, (wide, 4, 20), hue)


def target(w, k):
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    c, u, f, s = at(k, 0.0, 172)
    tip = W.unit(f + u * 0.16)
    top = np.cross(s, tip) * -1
    top = top if top @ u > 0 else -top
    w.part = "face"
    for j in range(5):
        r = 12.5 + 25 * j
        n = max(6, round(math.tau * r / 27))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = s * math.cos(e) + top * math.sin(e)
            w.plate(c + o * r, tip, np.cross(tip, o), (23.5, 9, math.tau * r / n * 0.95), (trim, trim, W.BLUE, hue, W.BLUE)[j])
    w.part = "straw"
    for j in range(5):
        r = 14 + 25 * j
        n = max(5, round(math.tau * r / 34))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = s * math.cos(e) + top * math.sin(e)
            w.plate(c + o * r - tip * 20, tip, np.cross(tip, o), (23, 22, math.tau * r / n * 0.93), W.BLUE)
    w.part = "easel"
    for x in (-1, 1):
        a, b = c + s * 100 * x + top * 95 - tip * 40, c + s * 128 * x - u * 172 + f * 24
        v = W.unit(b - a)
        for q in range(5):
            m = a + (b - a) * (q + 0.5) / 5
            w.plate(m, tip, v, (13, 13, np.linalg.norm(b - a) / 5 * 0.95), hue)
    a, b = c + top * 118 - tip * 42, c - u * 170 - f * 135
    v = W.unit(b - a)
    for q in range(7):
        w.plate(a + (b - a) * (q + 0.5) / 7, f, v, (13, 13, np.linalg.norm(b - a) / 7 * 0.95), hue)
    w.part = "stuck"
    rng = np.random.default_rng(SEED + k)
    for q in range(5):
        e, r = math.tau * (q / 5 + 0.09 * rng.normal()), (16, 52, 84, 43, 104)[q]
        o = s * math.cos(e) + top * math.sin(e)
        v = -W.unit(tip + u * 0.22 + s * rng.normal() * 0.05)
        arrow(w, c + o * r - v * 56, v, u, 104, (hue, trim)[q % 2], hue, buried=1.0)
    w.part = "miss"
    for q in range(4):
        x = (-150, 118, 190, -60)[q] + 12 * rng.normal()
        p, uu, g, ss = at(k, -(0.42, 0.50, 0.30, 0.58)[q], 0, x)
        v = -W.unit(uu * (0.95 + 0.2 * rng.normal()) + g * 0.8)
        arrow(w, W.unit(p) * (G0 - 6) - v * 52, v, uu, 100, trim, hue, buried=1.0)


def flight(w, k):
    """Up off the string and down again; it leaves at chest height and lands in the middle, more or less."""
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    high = (290, 235, 340, 260, 310, 245, 325)[k]
    n = 40
    P = []
    for i in range(n + 1):
        t = i / n
        P.append(at(k, GAP * (1 - t) + 0.05 * t, 105 * (1 - t) + 190 * t + 4 * high * t * (1 - t), 34 * math.sin(math.pi * t) * (-1) ** k)[0])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    P = np.array(P)
    pos = lambda s: np.array([np.interp(s, L, P[:, i]) for i in range(3)])
    w.part = "flight"
    m = int((L[-1] - 190) // 112)
    for i in range(m):
        s = 125 + (L[-1] - 240) * i / max(m - 1, 1)
        c = pos(s)
        v = W.unit(pos(s + 8) - pos(s - 8))
        arrow(w, c, v, W.unit(c), 88, hue, trim)


def archer(w, k):
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    c, u, g, s = at(k, GAP + 0.10, 0)
    f = -g                                                       # looks at the target, stands side on
    q = 1.7
    P = lambda x, y, z: c + (s * x + f * y + u * z) * q
    w.part = "archer"
    w.plate(P(0, 0, 60), s, u, (22 * q, 14 * q, 27 * q), hue)
    w.plate(P(0, 2, 87), f, u, (13 * q, 13 * q, 14 * q), trim)
    w.plate(P(0, 0, 97), u, f, (21 * q, 4 * q, 21 * q), hue)
    for y in (-10, 10):
        w.plate(P(0, y, 24), s, u, (11 * q, 11 * q, 43 * q), trim)
    w.plate(P(0, 29, 72), u, f, (8 * q, 8 * q, 35 * q), hue)     # the arm that holds the bow
    w.plate(P(0, -22, 74), u, f, (8 * q, 8 * q, 21 * q), hue)    # and the one that has just let go
    w.plate(P(0, -40, 76), u, f, (7 * q, 7 * q, 13 * q), trim)
    w.part = "bow"
    lean = W.unit(u - f * 0.1)
    b = P(0, 50, 72)
    for i in range(-5, 6):
        x = i / 5.5
        z, y = 112 * math.sin(x * 1.25), -58 * (1 - math.cos(x * 1.35)) + (9 if abs(i) == 5 else 0)
        v = W.unit(lean * math.cos(x * 1.1) - f * math.sin(x * 1.0))
        w.plate(b + lean * z + f * y, s, v, (11 - 0.7 * abs(i), 13, 23), trim)
    w.part = "string"
    for i in range(-4, 5):
        w.plate(b + lean * 22 * i - f * 49, s, lean, (4, 4, 20), W.BLUE)
    w.part = "quiver"
    d = P(26, -4, 0)
    for i in range(3):
        w.plate(d + u * (14 + 24 * i), f, u, (25, 25, 21), hue if i % 2 else W.BLUE)
    for i in range(4):
        x, y = ((-6, -6), (6, -6), (6, 6), (-6, 6))[i]
        w.plate(d + u * 88 + s * x + f * y, f, u, (5, 5, 26), W.BLUE)
        w.plate(d + u * 108 + s * x + f * y, f, u, (9, 9, 12), trim)


def field(w):
    A = H[:, 1]
    m = 45
    T = np.array(SPOTS)
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            k = int(np.argmax(T @ d))
            x = d @ np.cross(T[k], FACE[k]) * G0                 # each lane is mown out from its target
            y = math.atan2(d @ FACE[k], d @ T[k])
            lane = abs(x) < 66 and 0 < y < GAP + 0.2
            line = lane and abs(y - GAP) < 0.045
            w.part = "line" if line else "grass"
            w.plate(d * (G0 - (15 if lane else 20)), d, np.cross(A, o), (29, 6, math.tau * r / n * 0.95),
                    W.TEAMS[(k + 1) % 3] if line else W.TEAMS[k % 3] if lane and int((y + 9) / 0.17) % 2 else W.BLUE)
            if not lane and (i + 5 * j) % 9 == 0:
                w.sow(d * (G0 - 13), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(N):
        archer(w, k)
        flight(w, k)
        target(w, k)
    field(w)
    land.first(w, "flight", "stuck", "archer", "bow", "string", "quiver", "miss", "face", "easel", "straw", "line", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "loose": look(at(2, GAP + 0.40, 250, 130)[0], at(2, GAP * 0.55, 260)[0], 84),
    "beside": look(at(4, GAP * 0.6, 420, 520)[0], at(4, GAP * 0.48, 260)[0], 90),
    "target": look(at(0, 0.62, 260, 60)[0], at(0, 0.0, 165)[0], 72),
    "archer": look(at(3, GAP - 0.42, 150, 190)[0], at(3, GAP + 0.08, 110)[0], 76),
    "over": look(at(5, GAP * 1.1, 520, 330)[0], at(5, GAP * 0.35, 190)[0], 86),
}
PARTS = {"nucleus": "Turbine", "membrane": "Threeturnsandstop", "cytoplasm": ("Volley", "streams"), "sky": "Brisk"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Swallow", "Space", 6), ("Beetle", "Mass", 4), ("Firefly", "Charge", 4))]
HIVES = []
