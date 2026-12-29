"""There is a man on the television who knows about this. He waves his arm across the whole of the sea and says that it will brighten up from the west.

It is a perfectly good map. The only thing wrong with it is that it is flat, and everybody who has ever been rained on knows that it is not.
"""
import math

import numpy as np

import land
import world as W

KEY = "isobars"
SEED = 1571
NAME = "Brightening Up from the West"
DESCRIPTION = "The weather map stands up off the page and wraps the whole world. Lines of equal pressure climb into hills where the air is high and wind down into bowls where it is low, two fronts march along with their teeth and bumps, and arrows blow round every centre. Follow one line as far as it goes, or ride the wind down into a low."
ORIGIN = {
    "maker": "air that is heavier in some places than in others",
    "today": "weather here is the storm itself (Dust Devils, Rainy Day)",
    "needs": "the drawing of a storm, at the size of the storm",
}
H = W.frame([0.51, 0.65, 0.56], [0.84, -0.11, -0.53])
G0 = 456.0
# where, how much, how wide. Highs are hills of air and lows are holes in it.
CENTRES = [(W.unit(H @ np.array(v, float)), a, s) for v, a, s in (
    ((1, 0.25, 0.1), 1.0, 0.50), ((-0.9, -0.3, 0.5), 0.95, 0.46), ((0.1, -0.95, -0.4), 0.9, 0.48), ((-0.2, 0.75, -0.8), 1.0, 0.46),
    ((0.25, 0.7, 0.85), -1.0, 0.44), ((-0.95, 0.45, -0.25), -0.85, 0.38), ((0.6, -0.55, 0.75), -0.95, 0.42), ((0.75, -0.2, -0.85), -1.0, 0.44))]
MID, RISE = 690.0, 215.0


def pressure(D):
    D = np.atleast_2d(D)
    p = np.zeros(len(D))
    for c, a, s in CENTRES:
        p += a * np.exp(-(np.arccos(np.clip(D @ c, -1, 1)) / s) ** 2)
    return p


def height(p):
    return MID + RISE * p


def slope(d):
    a, b = W.tangent_pair(d)
    e = 0.004
    P = pressure(np.array([W.unit(d + a * e), W.unit(d - a * e), W.unit(d + b * e), W.unit(d - b * e)]))
    return (a * (P[0] - P[1]) + b * (P[2] - P[3])) / (2 * e)


def line_from(d, level):
    """Walk along where the pressure stays the same until it comes back to where it started."""
    step = 0.020
    P = [d]
    for _ in range(620):
        g = slope(P[-1])
        n = np.linalg.norm(g)
        if n < 0.02:
            return P, False
        t = np.cross(P[-1], g / n)
        m = W.unit(P[-1] + t * step / 2)
        g2 = slope(m)
        q = W.unit(P[-1] + np.cross(m, W.unit(g2)) * step)
        g3 = slope(q)
        q = W.unit(q - g3 * (pressure(q)[0] - level) / max(0.05, g3 @ g3))
        P.append(q)
        if len(P) > 6 and np.linalg.norm(q - d) < step * 0.8:
            return P + [d], True
    return P, False


def isobars(w):
    """Every line there is at eleven pressures. Each one is found once and then followed all the way round."""
    D = W.fibonacci(2600) @ H.T
    p = pressure(D)
    w.part = "isobar"
    for q, level in enumerate((-0.84, -0.66, -0.48, -0.30, -0.13, 0.13, 0.30, 0.48, 0.66, 0.84)):
        done = np.zeros((0, 3))
        left = [D[i] for i in np.where(np.abs(p - level) < 0.045)[0]]
        hue = W.TEAMS[0] if level > 0 else W.TEAMS[1]
        while left:
            d = left[0]
            g = slope(d)
            d = W.unit(d - g * (pressure(d)[0] - level) / max(0.05, g @ g))
            P, _ = line_from(d, level)
            A = np.array(P)
            left = [x for x in left[1:] if np.max(A @ x) < math.cos(0.085)]
            if len(P) < 9:
                continue
            Q = W.resample(A * height(level), 40)
            old, done = done, np.vstack([done, Q])                # never the same stretch twice
            for j in range(len(Q) - 1):
                g = W.unit(Q[j + 1] - Q[j])
                c = (Q[j] + Q[j + 1]) / 2
                if len(old) and np.min(np.linalg.norm(old - c, axis=1)) < 30:
                    continue
                o = W.unit(c)
                bold = q in (0, 3, 6, 9)
                w.plate(c, W.unit(o - g * (o @ g)), g, (22 if bold else 13, 6, np.linalg.norm(Q[j + 1] - Q[j]) * 0.96), hue if bold or j % 5 else W.BLUE)


FRONTS = [((CENTRES[4], CENTRES[7]), 1), ((CENTRES[6], CENTRES[5]), 0)]


def fronts(w):
    """One with teeth, which is cold, and one with bumps, which is warm. They stand on edge like a wave coming."""
    for (A, B), cold in FRONTS:
        a, b = A[0], W.unit(B[0] - A[0] * (A[0] @ B[0]))
        far = math.acos(np.clip(A[0] @ B[0], -1, 1))
        n = np.cross(a, b)
        hue, trim = (W.TEAMS[1], W.BLUE) if cold else (W.TEAMS[2], W.BLUE)
        P = []
        for t in np.linspace(0.10, 0.90, 200):
            q = far * t
            d = W.unit(a * math.cos(q) + b * math.sin(q) + n * 0.30 * math.sin(math.pi * t) * (1 if cold else -1))
            P.append(d * (height(pressure(d)[0]) + 26))
        P = W.resample(np.array(P), 38)
        for j in range(len(P) - 1):
            g = W.unit(P[j + 1] - P[j])
            c = (P[j] + P[j + 1]) / 2
            u = W.unit(c - g * (c @ g))
            s = np.cross(u, g) * (1 if cold else -1)
            w.part = "front"
            for h in (0, 1):
                w.plate(c + u * (14 + 27 * h), s, g, (25, 7, 36), hue)
            if j % 3 == 1:
                w.part = "tooth"
                m = c + u * 27
                for r in range(3):
                    wide = 84 * (1 - (r + 0.4) / 3) if cold else 84 * math.sqrt(1 - ((r + 0.4) / 3) ** 2)
                    w.plate(m + s * (18 + 25 * r), u, g, (23, 8, wide), hue)


def winds(w):
    """Clockwise round the highs and outward, the other way round the lows and in. Nobody has ever got it to go straight there."""
    for k, (c, amp, s) in enumerate(CENTRES):
        w.part = "wind"
        a, b = W.tangent_pair(c)
        low = amp < 0
        for i in range(6):
            e0 = math.tau * i / 6 + 0.4 * k
            P = []
            for t in np.linspace(0, 1, 60):
                q = s * (1.30 - 1.02 * t) if low else s * (0.28 + 1.02 * t)
                e = e0 + (1.9 * t if low else -1.9 * t)
                d = c * math.cos(q) + (a * math.cos(e) + b * math.sin(e)) * math.sin(q)
                P.append(d * (height(pressure(d)[0]) - 44))
            P = W.resample(np.array(P), 34)
            for j in range(len(P) - 1):
                g = W.unit(P[j + 1] - P[j])
                m = (P[j] + P[j + 1]) / 2
                u = W.unit(m - g * (m @ g))
                if j < len(P) - 2:
                    w.plate(m, u, g, (9, 5, 32), W.BLUE)
                else:
                    x = np.cross(u, g)
                    for z in (1, -1):
                        v = W.unit(g - x * z * 0.75)
                        w.plate(m + x * z * 12 - g * 2, u, v, (11, 6, 40), W.TEAMS[2])
        # and the word for it, H or L, standing at the top or at the bottom
        w.part = "letter"
        R = height(pressure(c)[0]) + (66 if not low else 30)
        x, y = np.cross(c, b), b                                 # right, for somebody looking down at it: an L has a right way round
        z = 1.35
        bars = [((-26, 0), (0, 1), 84), ((26, 0), (0, 1), 84), ((0, 0), (1, 0), 32)] if not low else [((-20, 0), (0, 1), 84), ((8, -34), (1, 0), 38)]
        for (px, py), (ux, uy), L in bars:
            m = 2 if L > 50 else 1
            v = x * ux + y * uy
            for q in range(m):
                w.plate(c * R + (x * px + y * py + v * L * ((q + 0.5) / m - 0.5)) * z, c, v, (18 * z, 14, L / m * z * 0.95), W.TEAMS[1] if low else W.TEAMS[0])


def skies(w):
    """In the lows it rains. A bank of cloud goes round and slants of rain come down out of it."""
    rng = np.random.default_rng(SEED)
    for k, (c, amp, s) in enumerate(CENTRES):
        if amp > 0:                                              # and in the highs there is a sun, with rays
            a, b = W.tangent_pair(c)
            w.part = "sun"
            R = height(pressure(c)[0]) + 150
            for i in range(16):
                e = math.tau * i / 16
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(c * R + o * 40, o, np.cross(c, o), (18, 9, 14.5), W.TEAMS[2])
                w.plate(c * R + o * (76 if i % 2 else 86), c, o, (9, 7, 26 if i % 2 else 46), W.TEAMS[2])
            continue
        a, b = W.tangent_pair(c)
        w.part = "cloud"
        for r, h in ((0.62, 0), (0.80, 16), (0.98, 2)):
            q = s * r
            R = 880 + h
            n = round(math.tau * R * math.sin(q) / 44)
            for i in range(n):
                e = math.tau * i / n + 0.2 * r
                if math.sin(2 * e + 1.7 * k) < -0.45:
                    continue
                o = a * math.cos(e) + b * math.sin(e)
                d = c * math.cos(q) + o * math.sin(q)
                w.plate(d * (R + 9 * math.sin(6 * e)), d, np.cross(c, o), (38, 7, 41), W.BLUE)
        w.part = "rain"
        for i in range(34):
            e, q = rng.uniform(0, math.tau), s * rng.uniform(0.55, 1.0)
            if math.sin(2 * e + 1.7 * k) < -0.3:
                continue
            o = a * math.cos(e) + b * math.sin(e)
            d = c * math.cos(q) + o * math.sin(q)
            v = W.unit(-d + 0.25 * np.cross(c, o))
            for j in range(3):
                w.plate(d * 850 + v * (20 + 46 * j + 30 * (i % 3) / 3), o, v, (5, 5, 25), W.TEAMS[1])


def ground(w):
    """Land and sea underneath, as a printed map has them, with the lines of latitude ruled across."""
    A = H[:, 1]
    m = int(math.pi * G0 / 32)
    f, s = H[:, 0], H[:, 2]
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 42))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = f * math.cos(e) + s * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            x, y, z = d @ f, d @ A, d @ s
            v = math.sin(2.7 * x + 1.1 * y + 0.6) + math.sin(3.1 * y - 2.2 * z + 1.9) + math.sin(3.4 * z + 1.7 * x - 0.4) + 0.4 * math.sin(9 * x + 7 * y) + 0.3 * math.sin(11 * z - 6 * y)
            land_ = v > 0.55
            coast = 0.25 < v <= 0.55
            w.part = "map"
            w.plate(d * (G0 - (10 if land_ else 14 if coast else 20)), d, np.cross(A, o), (28, 6, math.tau * r / n * 0.95), (W.TEAMS[0] if v < 1.05 else W.BLUE) if land_ else W.TEAMS[2] if coast else W.BLUE)
            if land_ and (i + 3 * j) % 7 == 0:
                w.sow(d * (G0 - 6), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    winds(w)
    skies(w)
    fronts(w)
    isobars(w)
    ground(w)
    land.first(w, "letter", "tooth", "front", "sun", "wind", "isobar", "rain", "cloud", "map")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def near(k, far, h, th, fov=84):
    c, amp, s = CENTRES[k]
    a, b = W.tangent_pair(c)
    return look(c * h + a * far, c * th, fov, c)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "high": near(0, 400, 1010, 820),
    "low": near(4, 330, 800, 520, 88),
    "front": look(W.unit(CENTRES[4][0] + CENTRES[7][0] - 0.35 * np.cross(CENTRES[4][0], CENTRES[7][0])) * 860, W.unit(CENTRES[4][0] + CENTRES[7][0] + 0.45 * np.cross(CENTRES[4][0], CENTRES[7][0])) * 640, 88),
    "under": look(W.unit(CENTRES[0][0] + 0.45 * CENTRES[4][0]) * 520, CENTRES[0][0] * 860, 100),
    "between": look(W.unit(CENTRES[3][0] + CENTRES[5][0]) * 760, CENTRES[3][0] * 840, 92),
}
PARTS = {"nucleus": "Meander", "membrane": "Greatwave", "cytoplasm": ("Rain", "streams"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Crane", "Space", 5), ("Firefly", "Charge", 4), ("Ram", "Mass", 4))]
HIVES = []
