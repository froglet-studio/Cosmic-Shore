"""Nothing here is moving. Go on, stop, and look at it.

There, you see. Now lean a little to the left.
"""
import math

import numpy as np

import land
import world as W

KEY = "moire"
SEED = 1553
NAME = "It Moves When You Do"
DESCRIPTION = "Round screens stand all over the world, each made of two sets of thin bars, one just behind the other. Where the two sets nearly match, broad dark bands appear that are not really there, and they slide and turn as fast as you fly. Go through the hole in the middle of a screen, or down a tunnel of double hoops."
ORIGIN = {
    "maker": "two things almost the same, one behind the other",
    "today": "patterns here are drawn and stay where they were put (Two Stones in a Pond, Never the Same Floor Twice)",
    "needs": "a pattern that is made by the flier",
}
H = W.frame([0.53, 0.63, 0.57], [0.82, -0.10, -0.56])
G0 = 456.0
N = 16
SPOTS = W.fibonacci(N) @ H.T
TUNNELS = [(H @ np.array(a, float), H @ np.array(b, float)) for a, b in (((0.2, 1, 0.1), (1, -0.1, 0.4)), ((-0.6, 0.2, 1), (0.1, -1, 0.2)), ((-0.3, 0.5, -1), (-1, -0.4, 0.1)))]


def stand(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.9 * k
    n = W.unit(a * math.cos(t) + b * math.sin(t) + d * 0.18 * math.sin(k))
    x = W.unit(np.cross(d, n))
    y = np.cross(n, x)
    R = 138 + 21 * ((k * 5) % 4)
    return d, n, x, y, R, d * (G0 + R + 74 + 34 * (k % 3))


def bar(w, P, up, wide, hue, step=46):
    """A thin strip along a line of points."""
    P = W.resample(np.array(P), step)
    for i in range(len(P) - 1):
        g = P[i + 1] - P[i]
        L = np.linalg.norm(g)
        if L < 12:
            continue
        g = g / L
        u = W.unit(up - g * (up @ g))
        w.plate((P[i] + P[i + 1]) / 2, u, g, (wide, 5, L * 0.96), hue)


def screen(w, k):
    d, n, x, y, R, c = stand(k)
    hue, second = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    kind = k % 4
    hole = 48
    w.part = "bar"
    for z in (1, -1):
        m = c + n * 21 * z
        col = hue if z > 0 else W.BLUE
        if kind == 0:                                            # lines, turned a little against each other
            t = 0.055 * z
            u, v = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t)
            for o in np.arange(-R + 9, R - 4, 19.5):
                half = math.sqrt(max(0, R * R - o * o)) - 5
                gap = math.sqrt(max(0, hole * hole - o * o))
                for q in (1, -1):
                    if half - gap > 14:
                        bar(w, [m + v * o + u * q * gap, m + v * o + u * q * half], n, 8, col)
        elif kind == 1:                                          # rings, one set a little to the side of the other
            o = m + x * 15 * z
            for r in np.arange(hole + 6, R - 4, 19.0):
                e = np.linspace(0, math.tau, 40)
                bar(w, [o + (x * math.cos(q) + y * math.sin(q)) * r for q in e], n, 8, col, 40)
        elif kind == 2:                                          # spokes, three more in one set than in the other
            q = 30 + (3 if z > 0 else 0)
            for i in range(q):
                e = math.tau * i / q
                o = x * math.cos(e) + y * math.sin(e)
                bar(w, [m + o * (hole + (0 if i % 2 else 36)), m + o * (R - 5)], n, 8, col, 50)
        else:                                                    # straight lines behind bent ones
            for o in np.arange(-R + 9, R - 4, 19.5):
                for q in (1, -1):
                    P = []
                    for s in np.linspace(0, R, 30):
                        f = o + (9.0 * math.sin(q * s * 0.030) if z > 0 else 0.0)
                        if hole < math.hypot(s, f) < R - 5:
                            P.append(m + x * q * s + y * f)
                    if len(P) > 2:
                        bar(w, P, n, 8, col)
    w.part = "rim"
    for r, wide in ((R + 4, 58), (hole - 6, 58)):
        q = max(9, round(math.tau * r / 40))
        for i in range(q):
            e = math.tau * i / q
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(c + o * r, o, np.cross(n, o), (wide, 7, math.tau * r / q * 0.94), second)
    w.part = "stem"
    foot = d * (G0 - 6)
    top = c - y * (R + 12)
    P = W.resample(np.array([foot, top]), 34)
    for i in range(len(P) - 1):
        g = P[i + 1] - P[i]
        L = np.linalg.norm(g)
        w.plate((P[i] + P[i + 1]) / 2, n, g / L, (14, 14, L * 0.94), second if i % 2 else W.BLUE)
    for i in range(6):
        e = math.tau * i / 6
        o = x * math.cos(e) + np.cross(d, x) * math.sin(e)
        w.plate(foot + o * 26 + d * 7, W.unit(d + o * 0.6), o, (20, 7, 30), second)


def tunnel(w, k):
    """Hoops inside hoops, the inner ones a little further apart."""
    a, b = TUNNELS[k]
    a = W.unit(a)
    b = W.unit(b - a * (a @ b))
    w.part = "hoop"
    for r, gap, hue, sides in ((76, 33.0, W.TEAMS[k], 12), (56, 37.0, W.TEAMS[(k + 1) % 3], 9)):
        s = 0.0
        while s < 1010:
            q = s / 980.0 - 0.1
            R = 930 + 62 * math.sin(2.6 * q + k)
            d = a * math.cos(q) + b * math.sin(q)
            t = W.unit(b * math.cos(q) - a * math.sin(q))
            u = np.cross(t, d)
            for i in range(sides):
                e = math.tau * (i + 0.5) / sides
                o = d * math.cos(e) + u * math.sin(e)
                w.plate(d * R + o * r, o, np.cross(t, o), (9, 5, 2 * r * math.tan(math.pi / sides) * 0.95), hue if i % 4 or sides == 9 else W.BLUE)
            s += gap


def ground(w):
    """The floor does it as well. Two sets of rings round two poles that are nearly the same pole."""
    for z in (0, 1):
        A = W.unit(H @ np.array([0.16 * z, 1.0, 0.07 * z]))
        f, s = W.tangent_pair(A)
        r0 = G0 - (17 if z == 0 else 5)
        gap = 31.0
        m = int(math.pi * r0 / gap)
        for j in range(1, m):
            q = math.pi * j / m
            r = r0 * math.sin(q)
            n = max(5, round(math.tau * r / 46))
            for i in range(n):
                e = math.tau * (i + 0.5 * (j % 2)) / n
                o = f * math.cos(e) + s * math.sin(e)
                d = A * math.cos(q) + o * math.sin(q)
                w.part = "floor"
                w.plate(d * r0, d, np.cross(A, o), (12 if z else 15, 5, math.tau * r / n * 0.96), W.TEAMS[int(3 * j / m) % 3] if z else W.BLUE)
                if z and (i + 7 * j) % 37 == 0 and max(d @ p for p in SPOTS) < math.cos(0.12):
                    w.sow(d * (r0 + 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(N):
        screen(w, k)
    for k in range(3):
        tunnel(w, k)
    ground(w)
    land.first(w, "bar", "rim", "hoop", "stem", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def front(k, far, side=0.0, fov=80):
    d, n, x, y, R, c = stand(k)
    return look(c + n * far + x * side, c, fov, y)


_T = lambda k, q: (W.unit(TUNNELS[k][0]) * math.cos(q) + W.unit(TUNNELS[k][1] - W.unit(TUNNELS[k][0]) * (W.unit(TUNNELS[k][0]) @ TUNNELS[k][1])) * math.sin(q)) * (930 + 62 * math.sin(2.6 * q + k))
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "lines": front(4, 300, 60),
    "rings": front(5, 300, -70),
    "spokes": front(6, 290, 50),
    "bent": front(3, 310, 80),
    "tunnel": look(_T(0, 0.12), _T(0, 0.55), 96),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Clockwork", "cytoplasm": ("Splinter", "streams"), "sky": "Sunburst"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Time", 5), ("Hummingbird", "Charge", 5), ("Silkmoth", "Space", 4), ("Beetle", "Mass", 4))]
HIVES = []
