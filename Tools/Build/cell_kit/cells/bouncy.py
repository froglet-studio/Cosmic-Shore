"""Somebody's father has had a go. Everybody else has had to get off.
"""
import math

import numpy as np

import land
import world as W

KEY = "bouncy"
SEED = 2113
NAME = "Shoes Off, and One at a Time"
DESCRIPTION = "A castle made entirely of air. The towers are fat rings piled up like doughnuts, the walls are rows of sausages, and the whole floor is one great cushion going all the way round. Everybody on it is off the ground just now. Drop down the middle of a tower, which is empty, go out through an arch, and take the slide. The shoes are in pairs by the door, all but one."
ORIGIN = {
    "maker": "a fan, a very long plug, and a man who has gone for his lunch",
    "today": "walls here are laid, one stone at a time",
    "needs": "a stone that is mostly breath",
}
G0 = 462.0
H = W.frame([0.32, 0.84, 0.44], [0.91, -0.40, 0.08])
AXES = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))
SPOTS = [W.unit(H @ np.array(v, float)) for v in AXES]


def ring(w, c, u, R, r, hue, hue2, n=16, sides=6, skip=None):
    """One doughnut, blown up tight. The side that sits on the next one is left off."""
    a, b = W.tangent_pair(u)
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        if skip is not None and skip(e):
            continue
        o = a * math.cos(e) + b * math.sin(e)
        t = np.cross(u, o)
        for j in range(sides):
            q = math.tau * (j + 0.5) / sides
            m = o * math.cos(q) + u * math.sin(q)
            wide = math.tau * (R + r * math.cos(q)) / n
            if abs(math.sin(q)) > 0.95:
                continue
            w.plate(c + o * R + m * r, m, t, (2 * r * math.tan(math.pi / sides) * 0.92, 6, wide * 0.93), hue2 if i % 4 == 0 else hue)


def towers(w):
    for k, d in enumerate(SPOTS):
        a, b = W.tangent_pair(d)
        A, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        w.part = "tower"
        n = 6
        for h in range(n):
            gate = (lambda e: abs(math.remainder(e - 0.6 * k, math.pi / 2)) < 0.36) if h < 2 else None
            ring(w, d * (G0 + 32 + 50 * h), d, 104 - 2 * h, 28, A if h % 2 == 0 else W.BLUE, C, 16, 6, gate)
        top = G0 + 32 + 50 * n
        for i in range(8):                                       # battlements, which wobble
            e = math.tau * (i + 0.5) / 8
            o = a * math.cos(e) + b * math.sin(e)
            t = np.cross(d, o)
            c = d * (top + 14) + o * 98
            for q in range(4):
                g = o * math.cos(math.pi / 2 * q) + t * math.sin(math.pi / 2 * q)
                w.plate(c + g * 17, g, d, (31, 6, 52), C)
            w.plate(c + d * 29, d, o, (31, 6, 31), W.TEAMS[(k + 2) % 3])
        w.part = "flag"
        if k % 2 == 0:
            for h in range(5):                                   # a cone on some of them, held up by a ring
                r = 84 - 17 * h
                m = max(5, round(math.tau * r / 36))
                for i in range(m):
                    e = math.tau * (i + 0.5 * (h % 2)) / m
                    o = a * math.cos(e) + b * math.sin(e)
                    w.plate(d * (top + 78 + 30 * h) + o * r, W.unit(o * 0.87 + d * 0.5), W.unit(d * 0.87 - o * 0.5), (math.tau * (r - 8) / m * 0.90, 6, 31), C if h % 2 else W.TEAMS[(k + 2) % 3])
            for i in range(4):
                w.plate(d * (top + 226) + a * (12 + 17 * i) + b * 5 * math.sin(1.4 * i), W.unit(b - a * 0.4 * math.cos(1.4 * i)), a, (30 - 5 * i, 5, 16), A)
            w.plate(d * (top + 218), a, d, (7, 7, 62), W.BLUE)


def walls(w):
    """Sausages, stood on end, with every third one missing its bottom half."""
    n = 0
    for x in range(6):
        for y in range(x + 1, 6):
            p, q = SPOTS[x], SPOTS[y]
            if p @ q < -0.5 or (x, y) not in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 5)):
                continue
            A = W.TEAMS[(x + y) % 3]
            for i in range(9):
                t = 0.27 + 0.46 * (i + 0.5) / 9
                ang = math.acos(float(p @ q))
                d = W.unit(p * math.sin((1 - t) * ang) + q * math.sin(t * ang))
                f = W.unit(q - d * (q @ d))
                s = np.cross(d, f)
                arch = i in (3, 4, 5)
                h0, h1 = (118 if arch else 4), 178 + (22 if i % 2 else 0)
                w.part = "wall"
                rows = 2 if arch else 4
                for j in range(6):
                    e = math.tau * (j + 0.5) / 6
                    o = f * math.cos(e) + s * math.sin(e)
                    if abs(math.cos(e)) > 0.95:
                        continue
                    for h in range(rows):
                        w.plate(d * (G0 + h0 + (h1 - h0) * (h + 0.5) / rows) + o * 20, o, d, (21, 6, (h1 - h0) / rows * 0.94), A if i % 2 else W.BLUE)
                w.plate(d * (G0 + h1 + 8), d, f, (25, 9, 25), W.TEAMS[(x + y + 1) % 3])
            n += 1


def cushion(w):
    """Quilted, and never still."""
    w.part = "cushion"
    m = 60
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(3, round(math.tau * r / 62))
        roll = j % 3                                             # three rows of panels to a roll of the quilt
        for i in range(n):
            e = math.tau * (i + 0.5 * ((j // 3) % 2)) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            s = np.cross(d, g)
            if any(math.acos(max(-1, min(1, float(d @ c)))) < 0.155 for c in SPOTS):
                continue
            h = (-20, -9, -20)[roll]
            lean = (0.55, 0.0, -0.55)[roll] * (1 if s @ H[:, 1] < 0 else -1)
            w.plate(d * (G0 + h), W.unit(d - s * lean), g, (math.pi * G0 / m * (1.02 if roll != 1 else 0.90), 7, math.tau * r / n * 0.94), W.TEAMS[2] if (j // 3) % 4 == 0 else W.BLUE)
            if roll == 1 and (3 * i + j) % 17 == 0:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def child(w, c, u, f, tall, hue, trim, legs, arms):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: c + (s * x + f * y + u * z) * q
    w.part = "child"
    w.plate(P(0, 0, 12), f, u, (27 * q, 16 * q, 33 * q), hue)
    w.plate(P(0, 0, 43), f, u, (22 * q, 21 * q, 23 * q), W.BLUE)
    w.plate(P(0, -2, 57), u, f, (24 * q, 8 * q, 23 * q), trim)
    for z, a in zip((-1, 1), legs):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.35)
        w.plate(P(z * 8, 0, -7) + v * 20 * q, np.cross(v, s), v, (12 * q, 12 * q, 37 * q), trim)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + s * z * math.sin(a))
        w.plate(P(z * 19, 0, 24) + v * 17 * q, f, v, (9 * q, 9 * q, 32 * q), hue)


def children(w):
    n = 0
    for i, d in enumerate(W.fibonacci(46)):
        if max(float(d @ c) for c in SPOTS) > math.cos(0.36):
            continue
        a, b = W.tangent_pair(d)
        tip = (0.2, 0.7, 2.9, 1.5, 0.4, 2.2)[n % 6]
        e = 2.4 * n
        o = a * math.cos(e) + b * math.sin(e)
        u = W.unit(d * math.cos(tip) + o * math.sin(tip))
        child(w, d * (G0 + 130 + 62 * ((n * 2) % 4)), u, np.cross(d, o), 175 if n != 9 else 330, W.TEAMS[(n * 5 + n // 4) % 3], W.TEAMS[(n * 5 + n // 4) % 3], (0.5 + 0.2 * (n % 3), -0.4), (2.2, 2.5 - 0.3 * (n % 4)))
        n += 1


def slide(w):
    """Three lanes. Somebody has stopped half way."""
    for k, turn in ((1, 0.95), (4, 2.5)):
        d = SPOTS[k]
        a, b = W.tangent_pair(d)
        f = a * math.cos(turn) + b * math.sin(turn)
        s = np.cross(d, f)
        n = 17
        pts = [d * (G0 + 268 * (1 - t) ** 1.25 + 14 - 120 * t * t) + f * (134 + 330 * t) for t in np.linspace(0, 1, n + 1)]
        for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
            v = W.unit(q - p)
            m = np.cross(v, s)
            m = m if m @ d > 0 else -m
            L = np.linalg.norm(q - p)
            w.part = "slide"
            for z in (-1, 0, 1):
                w.plate((p + q) / 2 + s * z * 45, m, v, (40, 7, L * 0.94), W.BLUE if (i + z) % 2 else W.TEAMS[2])
            for z in (-1.5, -0.5, 0.5, 1.5):
                w.plate((p + q) / 2 + s * z * 45 + m * 13, m, v, (13, 20, L * 0.94), W.TEAMS[(k + 1) % 3])
        for t, z in ((5, -1), (9, 1), (12, 0)):
            p, v = pts[t], W.unit(pts[t + 1] - pts[t])
            m = np.cross(v, s)
            m = m if m @ d > 0 else -m
            child(w, p + s * z * 45 + m * 27, W.unit(m - v * 0.5), v, 104, W.TEAMS[(t + 1) % 3], W.TEAMS[t % 3], (1.5, 1.4), (2.6, 2.6))


def shoes(w):
    d = W.unit(SPOTS[0] + SPOTS[2] * 0.62 + SPOTS[1] * 0.60)
    a, b = W.tangent_pair(d)
    w.part = "shoe"
    for i in range(6):
        for j in range(4):
            for z in (-1, 1):
                if i == 4 and j == 2 and z == 1:
                    continue
                c = d * (G0 + 9) + a * (i - 2.5) * 46 + b * (j - 1.5) * 52 + a * z * 9.5
                hue = W.TEAMS[(i * 5 + j * 2) % 3]
                w.plate(c, d, b, (14, 8, 38), W.BLUE)
                w.plate(c + d * 10 - b * 7, d, b, (13, 11, 22), hue)


def build(w):
    shoes(w)
    slide(w)
    children(w)
    towers(w)
    walls(w)
    cushion(w)
    land.first(w, "child", "shoe", "slide", "flag", "tower", "wall", "cushion")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def near(d, away, turn, h, th=120, fov=86):
    d = W.unit(d)
    a, b = W.tangent_pair(d)
    return look(d * (G0 + h) + (a * math.cos(turn) + b * math.sin(turn)) * away, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 30, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 62},
    "tower": near(SPOTS[2], 460, 0.8, 330, 210),
    "slide": near(SPOTS[1], 540, 1.55, 330, 120),
    "wall": near(SPOTS[0] + SPOTS[1], 330, 2.4, 290, 90),
    "down": look(SPOTS[3] * (G0 + 500) + W.tangent_pair(SPOTS[3])[0] * 130, SPOTS[3] * G0, 84, W.tangent_pair(SPOTS[3])[1]),
    "children": near(SPOTS[0] + SPOTS[2] + SPOTS[4], 430, 4.6, 300, 190),
}
PARTS = {"nucleus": "Balloons", "membrane": "Pinwheels", "cytoplasm": ("Fairground", "streams"), "sky": "Allintogether"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Space", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5), ("Swallow", "Time", 6))]
HIVES = []
