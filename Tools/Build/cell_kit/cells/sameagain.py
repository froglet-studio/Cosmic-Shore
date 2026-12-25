"""Shapes that are made of themselves, five kinds, each from one rule said over and over.

A triangle with the middle taken out leaves three triangles. A square with a right angle on its shoulder grows two more. A strip folded in half
and half again opens into a dragon. The ground is circles, and in every gap between circles the largest circle that will go.
"""
import math

import numpy as np

import land
import world as W

KEY = "sameagain"
SEED = 1063
NAME = "And So On"
DESCRIPTION = "Pyramids made of pyramids, trees made of squares, dragons made by folding one strip in half nine times. Fly in at the largest door and there is a smaller one behind it, and a smaller one, for as long as you still fit."
ORIGIN = {
    "maker": "a grower that knows one move and has never stopped making it",
    "today": "the MandelbulbFlora and NestedGyroid plants grow by one rule each (ECOSYSTEM 7)",
    "needs": "a growth that starts again from every tip at half the size",
}
H = W.frame([0.44, 0.71, 0.55], [0.8, -0.5, 0.0])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(12)]
KIND = ("pyramid", "tree", "flake", "dragon") * 3


def axes(k, turn=1.0):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.3 * k * turn
    return d, a * math.cos(t) + b * math.sin(t), -a * math.sin(t) + b * math.cos(t)


def pyramid(w, k):
    """Four half-size copies at the corners, four times over; only the smallest are laid, each as its six edges... or its faces, turn about."""
    d, a, b = axes(k)
    size = 330.0
    c = d * (G0 + 12 + size * 0.42)
    X = np.array([a + d * 0, a * -0.5 + b * 0.866, a * -0.5 - b * 0.866]) * size * 0.577
    V = [c - d * size * 0.40 + x for x in X] + [c + d * size * 0.416]
    if k % 8 == 0:                                               # one of them stands on its point
        V = [2 * c - v + d * 30 for v in V]
    cells = [(np.array(V), 0)]
    for depth in range(3):
        cells = [(np.array([(T[i] + T[j]) / 2 for j in range(4)]), 4 * m + i) for T, m in cells for i in range(4)]
    for T, m in cells:
        o = T.mean(0)
        top = (m // 16) % 4
        colour = W.TEAMS[(top + k) % 3] if top < 3 else W.BLUE
        for i in range(4):                                       # a face: one plate, smaller than the triangle it stands for, turned with it
            q = [j for j in range(4) if j != i]
            f = T[q].mean(0)
            n = f - o
            tip = T[q[0]] - f
            w.part = "pyramid"
            w.plate(f - W.unit(tip) * 1.5, n, tip, (size / 8 * 0.42, 4, size / 8 * 0.48), colour if i % 2 else W.BLUE)


def tree(w, k):
    """Each square carries two more on a triangle of its own, the left always a little the larger, and the whole thing curls."""
    d, a, b = axes(k)
    lean = 0.72
    foot = d * (G0 + 4) - a * 52
    todo = [(foot, a, d, 104.0, 0, 0.0)]
    while todo:
        p, x, y, s, n, _ = todo.pop()
        if n > 7 or s < 8.5:
            continue
        m = p + (x + y) * s / 2
        z = np.cross(x, y)
        deep = 26 * 0.86 ** n
        colour = W.TEAMS[(n // 2 + k) % 3] if n % 2 else W.BLUE
        w.part = "tree"
        if s > 30:                                               # a large square is a frame, so it can be flown through
            r = s * 0.13
            for u, v in ((x, y), (y, x)):
                for q in (1, -1):
                    w.plate(m + u * q * (s / 2 - r / 2 - 1), z, v, (r, deep, s * 0.95 if u is x else s * 0.95 - 2 * r - 3), colour)
        else:
            w.plate(m, z, y, (s * 0.88, deep * 0.6, s * 0.88), colour)
        l, r = s * math.cos(lean), s * math.sin(lean)
        x1, y1 = x * math.cos(lean) + y * math.sin(lean), y * math.cos(lean) - x * math.sin(lean)
        t = 0.13 * (1 if k % 2 else -1)                          # a slight twist out of the plane, so the two halves do not lie flat
        x1t, x2 = W.unit(x1 + z * t), None
        y1t = W.unit(np.cross(z, x1t))
        e = lean - math.pi / 2
        x2 = x * math.cos(e) + y * math.sin(e)
        x2t = W.unit(x2 - z * t)
        y2t = W.unit(np.cross(z, x2t))
        base = p + y * s
        todo.append((base, x1t, y1t, l, n + 1, 0))
        todo.append((base + x1 * l, x2t, y2t, r, n + 1, 0))


def flake(w, k, R0=262.0):
    """The coast with no length: every straight piece gets a point put in the middle of it, four times."""
    d, a, b = axes(k)
    c = d * (G0 + 350)
    x, y = W.unit(d + 0.0 * a), a                                # it stands on edge, so a pilot goes through it
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    for ring, (R, depth, colour, off) in enumerate(((R0, 3, team, 0), (R0 * 0.67, 3, W.BLUE, 28), (R0 * 0.43, 2, other, 56), (R0 * 0.24, 2, W.BLUE, 84))):
        P = [np.array([math.cos(e), math.sin(e)]) * R for e in (math.pi / 2, math.pi / 2 - math.tau / 3, math.pi / 2 - 2 * math.tau / 3)]
        for _ in range(depth):
            Q = []
            for i in range(len(P)):
                p, q = P[i], P[(i + 1) % len(P)]
                g = (q - p) / 3
                tip = p + g + np.array([g[0] * 0.5 - g[1] * 0.866, g[0] * 0.866 + g[1] * 0.5])
                Q += [p, p + g, tip, p + 2 * g]
            P = Q
        w.part = "flake"
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]
            p3, q3 = (c + y * v[0] + x * v[1] + b * off for v in (p, q))
            g = q3 - p3
            w.plate((p3 + q3) / 2, b, g, (5, 22, np.linalg.norm(g) * 0.80), colour)


def dragon(w, k):
    """One strip, folded in half nine times the same way and opened to a right angle at every crease."""
    d, a, b = axes(k)
    turns = []
    for _ in range(9):
        turns = turns + [1] + [-t for t in turns[::-1]]
    p, h = np.zeros(2), 0
    pts = [p.copy()]
    for t in turns + [0]:
        p = p + np.array([(1, 0), (0, 1), (-1, 0), (0, -1)][h % 4])
        pts.append(p.copy())
        h += t
    P = np.array(pts, float)
    P -= (P.min(0) + P.max(0)) / 2
    step = 17.0
    lift = np.linspace(-1, 1, len(P))                            # it climbs as it goes, so no two folds lie in one another
    c = d * (G0 + 330)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    n = len(P) - 1
    for i in range(n):
        q0, q1 = (c + a * P[j][0] * step + d * P[j][1] * step + b * lift[j] * 105 for j in (i, i + 1))
        g = q1 - q0
        w.part = "dragon"
        w.plate((q0 + q1) / 2, np.cross(g, b), g, (13, 4.5, np.linalg.norm(g) * 0.84), W.BLUE if (i // 64) % 4 == 3 else team[(i // 64) % 4])


def drift(w):
    """The same coast again and again between the large things, each a third of the one before, thinning out toward the wall."""
    for m, d in enumerate(W.fibonacci(40) @ H.T):
        if max(d @ s for s in SPOTS) > math.cos(0.36):
            continue
        a, b = W.tangent_pair(d)
        c = d * (640 + 400 * ((m * 0.618) % 1.0))
        n = W.unit(a * math.cos(2.4 * m) + b * math.sin(2.4 * m) + 0.3 * d)
        x, y = W.tangent_pair(n)
        for R, depth, colour in ((66, 2, W.TEAMS[m % 3]), (22, 1, W.BLUE)):
            P = [np.array([math.cos(e), math.sin(e)]) * R for e in (0.0, -math.tau / 3, -2 * math.tau / 3)]
            for _ in range(depth):
                P = [v for i in range(len(P)) for p, q in ((P[i], P[(i + 1) % len(P)]),) for g in ((q - p) / 3,)
                     for v in (p, p + g, p + g + np.array([g[0] * 0.5 - g[1] * 0.866, g[0] * 0.866 + g[1] * 0.5]), p + 2 * g)]
            w.part = "drift"
            for i in range(len(P)):
                p, q = (c + x * v[0] + y * v[1] for v in (P[i], P[(i + 1) % len(P)]))
                w.plate((p + q) / 2, n, q - p, (4.5, 13, np.linalg.norm(q - p) * 0.80), colour)


def circles(w):
    """The ground: the largest circle that fits, then the next, each with rings inside it."""
    rng = np.random.default_rng(SEED)
    V = W.unit(rng.normal(size=(60000, 3)))
    room = np.full(len(V), 0.46)
    got = []
    while len(got) < 260:
        i = int(np.argmax(room))
        r = min(float(room[i]), 0.40)
        if r * G0 < 13:
            break
        got.append((V[i], r))
        room = np.minimum(room, np.arccos(np.clip(V @ V[i], -1, 1)) - r)
    for k, (d, r) in enumerate(got):
        a, b = W.tangent_pair(d)
        R = r * G0
        size = 0 if R > 110 else 1 if R > 45 else 2 if R > 24 else 3
        q = R - 4
        j = 0
        while q > 7:
            th = q / G0
            ring = [(d * math.cos(th) + (a * math.cos(e) + b * math.sin(e)) * math.sin(th)) * (G0 - 6) for e in np.linspace(0, math.tau, max(24, int(q)))]
            w.part = "circle"
            w.rod(np.array(ring), 11 if size < 2 else 7, 7, min(29, max(9, q * 0.75)), W.TEAMS[(size + k) % 3] if j == 0 and size else W.BLUE, normal=lambda c: c, fill=0.90)
            q = q * (0.80 if size == 0 else 0.62) - 4
            j += 1
        if R > 30 and k % 2 == 0:
            w.sow(d * G0, d, (W.BED, W.CLIMB, W.WATER)[(k // 2) % 3])


def build(w):
    for k in range(12):
        {"pyramid": pyramid, "tree": tree, "flake": flake, "dragon": dragon}[KIND[k]](w, k)
    drift(w)
    circles(w)


def by(k, x, y, h, th=250, fov=84):
    d, a, b = axes(k)
    return {"pos": (d * (G0 + h) + a * x + b * y).tolist(), "target": (d * (G0 + th)).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 28, "elevation": 24, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "pyramid": by(8, 330, 210, 300, 190),
    "tree": by(1, 90, 370, 220, 170),
    "flake": by(2, 130, -380, 340, 320),
    "dragon": by(3, 60, 420, 330, 310),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Veins", "cytoplasm": ("Snowflake", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Time", 6), ("Firefly", "Charge", 6), ("Beetle", "Mass", 6), ("Hummingbird", "Space", 4))]
HIVES = []
