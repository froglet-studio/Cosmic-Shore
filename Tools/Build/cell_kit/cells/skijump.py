"""It is mostly a matter of not changing your mind.
"""
import math

import numpy as np

import land
import world as W

KEY = "skijump"
SEED = 2137
NAME = "Still Going"
DESCRIPTION = "Three ski jumps, each as high as the sky here allows, and three people who have let go of the bar. You can see every moment of all three jumps at once, from the crouch to the landing. Go down the run behind them, off the end, and keep level for as long as you can. Two of them put their arms up at the bottom. The third is in one place and the skis are in two others."
ORIGIN = {
    "maker": "a village with one hill and nothing else to do in February",
    "today": "everybody here can fly, so nobody has ever had to jump",
    "needs": "a long way down, and a little lip at the end of it",
}
G0 = 458.0
H = W.frame([0.30, 0.88, 0.34], [0.92, -0.32, 0.06])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
PLANES = ((X, Y), (Y, Z), (Z, X))                                # three jumps, square to one another
RUN = (0.22, 1.18)                                               # where the run starts and where it stops, in radians
AIR = (1.24, 2.72)
LANE = 58.0


def at(k, e, r, x=0.0):
    """(place, up, the way they are going, right)."""
    a, b = PLANES[k]
    u = a * math.cos(e) + b * math.sin(e)
    f = b * math.cos(e) - a * math.sin(e)
    s = np.cross(u, f)
    return u * r + s * x, u, f, s


def run(t):
    return 622 + 470 * (1 - t) ** 1.9 + 16 * max(0, t - 0.88) / 0.12


def air(t):
    return 662 + 250 * t - 424 * t * t


def jumper(w, p, u, f, hue, trim, lean=1.0, vee=0.22, crouch=False, arms=2.9, skis=True, K=1.25, tip=0.18):
    """lean is how far the body has gone forward over the skis, from standing up."""
    s = np.cross(u, f)
    if skis:
        w.part = "ski"
        for z in (-1, 1):
            g = W.unit(f + s * z * vee + u * tip)
            m = W.unit(u - g * (u @ g))
            c = p + s * z * (13 + 40 * vee) * K
            for i in range(4):
                w.plate(c + g * (i - 1.4) * 42 * K, m, g, (16 * K, 6, 40 * K), trim)
            w.plate(c + g * 112 * K + m * 8 * K, W.unit(m - g * 0.7), W.unit(g + m * 0.7), (15 * K, 6, 24 * K), trim)
    w.part = "jumper"
    v = u * math.cos(lean) + f * math.sin(lean)
    m = u * math.sin(lean) - f * math.cos(lean)                  # the back
    if crouch:
        hip = p + (u * 38 - f * 26) * K
        knee = p + (u * 34 + f * 22) * K
        for z in (-1, 1):
            for a, b in ((p, knee), (knee, hip)):
                q = (a + b) / 2 + s * z * 12 * K
                w.plate(q, s, b - a, (15 * K, 15 * K, np.linalg.norm(b - a) * 0.88), hue)
        v = W.unit(f + u * 0.32)
        m = W.unit(u - f * 0.32)
    else:
        hip = p + v * 62 * K
        for z in (-1, 1):
            foot = p + s * z * 13 * K
            top = hip + s * z * 9 * K
            w.plate((foot + top) / 2, m, top - foot, (15 * K, 15 * K, 56 * K), hue)
    w.plate(hip + v * 27 * K, m, v, (33 * K, 21 * K, 52 * K), hue)
    w.plate(hip + v * 66 * K + m * 4 * K, m, v, (22 * K, 22 * K, 23 * K), trim)
    for z in (-1, 1):
        g = W.unit(v * math.cos(arms) + s * z * math.sin(arms))
        w.plate(hip + v * 44 * K + s * z * 23 * K + g * 24 * K, m, g, (10 * K, 10 * K, 46 * K), hue)


def ramp(w, k):
    n = 44
    A = W.TEAMS[k]
    es = np.linspace(*RUN, n + 1)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        w.part = "run"
        p, q = at(k, es[i], run(t0))[0], at(k, es[i + 1], run(t1))[0]
        c, u, f, s = at(k, (es[i] + es[i + 1]) / 2, run((t0 + t1) / 2))
        v = W.unit(q - p)
        m = W.unit(np.cross(v, s))
        m = m if m @ u > 0 else -m
        L = np.linalg.norm(q - p)
        for z in (-1, 0, 1):
            w.plate(c + s * z * 38, m, v, (35, 8, L * 0.94), W.BLUE if z else (A if i % 4 == 0 else W.BLUE))
        for z in (-1, 1):
            w.plate(c + s * z * LANE + m * 13, s, v, (30, 7, L * 0.94), A)
        if i % 5 == 2:                                           # the legs, crossed the way legs should be
            w.part = "trestle"
            for z in (-1, 1):
                top = c + s * z * 46 - m * 9
                e = (es[i] + es[i + 1]) / 2
                foot = at(k, e, G0 - 4, z * 66)[0]
                L2 = np.linalg.norm(top - foot)
                h = max(2, round(L2 / 62))
                for j in range(h):
                    w.plate(foot + (top - foot) * (j + 0.5) / h, s, top - foot, (15, 15, L2 / h * 0.94), W.BLUE if j % 2 else A)
                for j in range(h):
                    a = foot + (top - foot) * (j + 0.08) / h
                    o = at(k, e, G0 - 4, -z * 66)[0]
                    o = o + (c - s * z * 46 - m * 9 - o) * (j + 0.92) / h
                    if j % 2 == (z > 0):
                        w.plate((a + o) / 2, f, o - a, (9, 9, np.linalg.norm(o - a) * 0.80), W.BLUE)
    w.part = "gate"                                              # a hut at the top, and a bar to let go of
    c, u, f, s = at(k, RUN[0] - 0.035, run(0) - 8)
    for z in (-1, 1):
        w.plate(c + s * z * 62 + u * 22, s, u, (62, 9, 70), A)
    w.plate(c - f * 30 + u * 22, f, u, (110, 9, 70), W.BLUE)
    c, u, f, s = at(k, RUN[0] + 0.03, run(0.03) + 22)
    w.plate(c, f, s, (9, 9, 96), W.TEAMS[(k + 1) % 3])


def flight(w, k):
    A, C = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    for t in (0.36, 0.80):
        e = RUN[0] + (RUN[1] - RUN[0]) * t
        p, u, f, s = at(k, e, run(t))
        q = at(k, e + 0.02, run(t + 0.02 / (RUN[1] - RUN[0])))[0]
        g = W.unit(q - p)
        m = W.unit(u - g * (u @ g))
        jumper(w, p + m * 14, m, g, A, C, crouch=True, vee=0.0, arms=2.95, tip=0.0)
    n = 5
    for i in range(n):
        t = (i + 0.25) / n
        e = AIR[0] + (AIR[1] - AIR[0]) * t
        p, u, f, s = at(k, e, air(t))
        q = at(k, e + 0.02, air(t + 0.02 / (AIR[1] - AIR[0])))[0]
        g = W.unit(q - p)
        m = W.unit(u - g * (u @ g))
        if k == 2 and i >= 3:                                    # something has gone wrong
            jumper(w, p, W.unit(m * (0.2 if i == 3 else -0.9) + g + s * 0.5), W.unit(g * 0.3 - m), A, C, lean=0.2, arms=1.6, skis=False)
            w.part = "ski"
            for z in (-1, 1):
                h = W.unit(m * (1.2 if z > 0 else 0.4) + s * z * (0.6 + 0.4 * i) + g * 0.3)
                c = p + s * z * (120 + 60 * (i - 3)) + m * 70
                for j in range(4):
                    w.plate(c + h * (j - 1.5) * 50, W.tangent_pair(h)[0], h, (20, 6, 47), C)
            continue
        jumper(w, p, m, g, A, C, lean=0.35 + 0.72 * min(1, 2.6 * t + 0.25) if i < 4 else 0.45, vee=0.1 + 0.26 * min(1, 3 * t), arms=2.85 if i < 4 else 1.7)
    if k != 2:
        for e, arms in ((2.86, 1.6), (3.22, 0.35)):
            p, u, f, s = at(k, e, G0 + 8)
            jumper(w, p, u, f, A, C, lean=0.12, vee=0.0, arms=arms, tip=0.0)
    else:
        p, u, f, s = at(k, 2.95, G0 + 16)
        jumper(w, p, W.unit(f + u * 0.25), -u, A, C, lean=0.0, arms=0.8, skis=False)


def hill(w):
    """Snow, with a line across it for every few yards, and everybody who could walk here."""
    m = 44
    w.part = "snow"
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 46))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            g = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.90, 8, math.tau * r / n * 0.90), W.BLUE)
            if (3 * i + 5 * j) % 13 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    c = 0
    for k in range(3):
        w.part = "line"
        for i in range(9):
            e = 1.95 + 0.105 * i
            for z in range(-2, 3):
                p, u, f, s = at(k, e, G0 - 3, 36 * z)
                w.plate(p, u, s, (10 if i != 5 else 22, 6, 33), W.TEAMS[(k + 1) % 3] if i != 5 else W.TEAMS[(k + 2) % 3])
        w.part = "crowd"
        for i in range(15):
            for z in (-1, 1):
                for row in (0, 1) if i % 3 else (0,):
                    c += 1
                    p, u, f, s = at(k, 1.92 + 0.094 * (i + 0.5 * row), G0 - 6, z * (128 + 40 * row))
                    hue = W.TEAMS[(c * 5 + c // 4) % 3]
                    w.plate(p + u * 22, f, u, (22, 15, 42), W.BLUE)
                    w.plate(p + u * 58, f, u, (28, 17, 28), hue)
                    w.plate(p + u * 84, f, u, (17, 17, 19), W.BLUE)
                    if c % 5 == 0:                               # a flag
                        w.plate(p + u * 104 - s * z * 21, f, u, (6, 6, 92), W.BLUE)
                        w.plate(p + u * 134 - s * z * 21 + f * 24, s, f, (30, 5, 42), hue)
    w.part = "pine"
    for i, d in enumerate(W.fibonacci(70)):
        if any(abs(float(d @ np.cross(a, b))) < 0.43 for a, b in PLANES):
            continue
        a, b = W.tangent_pair(d)
        tall = 0.8 + 0.12 * (i % 4)
        w.plate(d * (G0 + 14), a, d, (16, 16, 44), W.BLUE)
        for h in range(5):
            r = (58 - 11 * h) * tall
            for q in range(7):
                e = math.tau * (q + 0.5 * (h % 2)) / 7
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (G0 + 40 + 36 * h * tall) + o * r * 0.62, W.unit(o * 0.8 + d), W.unit(d - o * 1.1), (max(9, math.tau * r * 0.5 / 7), 7, 44 * tall), W.TEAMS[0] if h % 2 == 0 else W.BLUE)


def build(w):
    for k in range(3):
        flight(w, k)
        ramp(w, k)
    hill(w)
    land.first(w, "jumper", "ski", "gate", "run", "trestle", "line", "crowd", "pine", "snow")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


SHOTS = {
    "whole": {"azimuth": 45, "elevation": 35, "radius": 1000, "distance": 1.0, "centreOrigin": True, "fov": 68},
    "side": look(at(0, 1.95, 830, -500)[0], at(0, 1.9, 610)[0], 90, at(0, 1.9, 1)[1]),
    "top": look(at(1, 0.40, 985, 14)[0], at(1, 1.30, 640)[0], 84, at(1, 0.6, 1)[1]),
    "front": look(at(1, 2.60, 800, -200)[0], at(1, 1.7, 650)[0], 84),
    "fall": look(at(2, 2.35, 860, 420)[0], at(2, 2.25, 600)[0], 88),
    "ramp": look(at(2, 0.9, 760, 600)[0], at(2, 0.75, 720)[0], 92),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Contours", "cytoplasm": ("Snowday", "streams"), "sky": "Cloudtops"}
FLORA = [
    {"species": "Lupin", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Mass", 4), ("Swallow", "Space", 5), ("Silkmoth", "Time", 4), ("Firefly", "Charge", 4))]
HIVES = []
