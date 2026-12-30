"""Milkweed in October, the pods open and the silk going, and the last caterpillars on the stems.

Each pod is packed like a fish: brown seeds lapped in rows with their silk folded behind them. It dries, it opens along one
seam, and the wind takes them from the top, a row at a time.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "milkweed"
SEED = 1019
NAME = "Milkweed"
DESCRIPTION = "Pods like split boats, packed with seeds lapped as neatly as the scales on a fish, and the wind is taking them a row at a time. Follow the parachutes round the world to where they are going. The striped things on the stems are tigers, of a kind."
ORIGIN = {
    "maker": "a living plant, and the butterfly that can eat nothing else",
    "today": "every creature here eats whatever is nearest",
    "needs": "a fauna bound to one flora, which wears its poison and starves without it",
}
N = 15


def wind(p):
    d = W.unit(p)
    v = np.array([-d[2], 0.45 * math.sin(2.5 * d[0] + 0.6), d[0]])
    return W.unit(v - d * (v @ d))


def pod(w, c, g, out, S, dom, seed, silk, gone, k):
    """A boat with its open side to `out`, rows of seeds in it, `gone` of them already away."""
    s = np.cross(g, out)

    def f(a, v):                                                # a from one lip round the back to the other
        r = S * 0.31 * math.sin(math.pi * min(1, 0.05 + 0.93 * v ** 0.85)) ** 0.75
        b = math.pi * (0.5 + 0.17) + a * (math.tau - math.pi * 0.34)
        return c + g * S * (v - 0.45) + (s * math.cos(b) + out * math.sin(b)) * r * (1 + 0.12 * abs(2 * a - 1) ** 3) - out * S * 0.10 * math.sin(math.pi * v)
    w.part = "pod"
    T.sheet(w, f, np.linspace(0, 1, 12), np.linspace(0, 1, 11), dom, thick=8)
    w.part = "wart"
    for j in range(12):
        a, v = 0.18 + 0.64 * ((j * 0.618) % 1), 0.15 + 0.06 * j
        o = W.unit(f(a, v) - c - g * S * (v - 0.45))
        w.plate(f(a, v) + o * 17, o, g, (12, 20, 12), dom)
    w.part = "seed"
    for r in range(8):                                          # lapped rows, from the foot up; the top ones have flown
        v = 0.16 + 0.085 * r
        if r > 7.5 * (1 - gone):
            break
        for q in range(-2, 3):
            w_ = 0.125 * S * math.sin(math.pi * min(1, 0.12 + 0.9 * v))
            if abs(q) == 2 and r in (0, 7):
                continue
            p = c + g * S * (v - 0.45) + s * (q + 0.5 * (r % 2) - 0.25) * w_ + out * (S * 0.02 + 4 * (r % 2) - 5 * abs(q))
            w.plate(p, out + g * 0.42, g, (w_ * 0.86, 5, S * 0.105), seed)


def flyer(w, p, u, S, seed, silk, k):
    """A seed on its parachute, the silk spread above it."""
    x, y = W.tangent_pair(u)
    w.part = "flyer"
    w.plate(p - u * S * 0.42, x, u, (S * 0.34, 7, S * 0.42), seed)
    for j in range(11):
        a = j * math.tau / 11 + k
        o = x * math.cos(a) + y * math.sin(a)
        h = W.unit(o + u * (0.55 + 0.35 * (j % 2)))
        w.plate(p + h * S * 0.52, np.cross(h, np.cross(u, o)), h, (6, 4, S * 0.92), silk)
        w.plate(p + h * S * 1.10, np.cross(h, np.cross(u, o)), W.unit(h + o * 0.5), (5, 4, S * 0.22), silk)


def tiger(w, e, S, a, b, k):
    """A caterpillar along the curve e(t): bands, and two pairs of horns."""
    pts = [e(t) for t in np.linspace(0, 1, 40)]
    w.part = "tiger"
    T.stem(w, pts, lambda t: S * (0.80 + 0.24 * abs(math.sin(math.pi * t * 7)) - 0.35 * t ** 6), 8, S * 0.62, lambda z, i: a if z % 2 else b, thick=8, long=0.92)
    for t, z in ((0.96, 1), (0.10, -1)):
        g = W.unit(e(min(1, t + 0.02)) - e(t - 0.02)) * z
        out = W.unit(e(t))
        for q in (-1, 1):
            h = W.unit(g + out * 0.8 + np.cross(g, out) * q * 0.6)
            c = e(t) + W.unit(out) * S * 0.6 + np.cross(g, out) * q * S * 0.4
            w.rod([c + h * S * u for u in (0.45, 1.2, 1.95)], 8, 8, S * 0.7, b)


def build(w):
    feet = T.spread(N, 1019, jitter=0.4)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        seed = T.after(dom, 1 + (i // 3) % 2)
        silk = T.after(dom, 2 - (i // 3) % 2)
        g = wind(d)
        lean = g * 0.7 + T.round_about(d, i * 2.0) * 0.4
        H = (420, 350, 460)[i % 3]
        at = lambda t: d * (T.FLOOR + 5 + H * t) + lean * 80 * t * t
        w.part = "stem"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 18)], lambda t: 19 - 7 * t, 6, 34, dom, thick=7, stagger=0.5)
        for j in range(4):                                      # leaves in pairs, each pair across the last
            t = 0.16 + 0.17 * j
            if j == 3 and i % 3 == 0:
                continue
            for z in (-1, 1):
                o = T.round_about(d, i + j * math.pi / 2) * z
                s = np.cross(d, o)
                L = 205 - 22 * j
                f = lambda u, v: at(t) + o * (20 + L * v) + s * (u - 0.5) * L * 0.42 * math.sin(math.pi * (0.10 + 0.84 * v)) ** 0.7 + d * (L * (0.52 * v - 0.62 * v * v) + 15 * abs(2 * u - 1))
                w.part = "leaf"
                eaten = i % 2 == 0
                T.sheet(w, f, np.linspace(0, 1, 5), np.linspace(0, 1, 8), dom, thick=6, skip=lambda a, b: eaten and a == 0 and 2 <= b <= 4)
        for j in range(3 if i % 2 else 2):                      # pods at the top, on stalks that crook upward
            o = W.unit(T.round_about(d, i * 1.3 + j * 2.2))
            p = at(0.82 + 0.08 * j)
            e = lambda t: p + o * 86 * math.sin(math.pi * 0.5 * t) + d * 60 * t * t
            w.part = "stalk"
            w.rod([e(t) for t in np.linspace(0.18, 1, 5)], 11, 11, 24, dom)
            ax = W.unit(d + o * 0.28)
            S = 215 - 18 * j
            out = W.unit(o - ax * (o @ ax))
            pod(w, e(1.0) + ax * S * 0.50, ax, out, S, dom, seed, silk, (0.25, 0.6, 0.0)[(i + j) % 3], i + j)
        if i % 3 == 0:
            tiger(w, lambda t: at(0.40 + 0.34 * t) + W.unit(np.cross(d, lean)) * 47 + W.unit(lean) * 14 * math.sin(6 * t), 30, seed, silk, i)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + 0.6 + j * math.tau / 3), 150, 2)
            w.sow(b, b, W.BED)
    p0 = T.spread(9, 77, jitter=0.4)                            # the silk, on the wind, in long loose lines
    for z, d in enumerate(p0):
        r = 780 + 28 * z
        p = d * r
        for j in range(8):
            p = W.unit(p + wind(p) * (150 + 30 * math.sin(j * 2.1 + z))) * (r + 60 * math.sin(j * 0.9 + z))
            flyer(w, p, W.unit(W.unit(p) * 0.8 + wind(p) * 0.7 + T.round_about(W.unit(p), j * 1.9) * 0.4), 60 + 14 * math.sin(j * 1.7), W.TEAMS[z % 3], T.after(W.TEAMS[z % 3]), j)


F = T.spread(N, 1019, jitter=0.4)
D0, D1 = F[7], F[6]
G0 = wind(D0)
S0 = np.cross(D0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "pods": {"pos": (D0 * 960 + S0 * 430).tolist(), "target": (D0 * 930).tolist(), "fov": 86},
    "tiger": {"pos": (D1 * 720 + np.cross(D1, W.unit(wind(D1))) * 380).tolist(), "target": (D1 * 730).tolist(), "fov": 84},
    "silk": {"pos": (D0 * 880 - G0 * 480).tolist(), "target": (D0 * 850 + G0 * 200).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Dandelionclock", "membrane": "Shallibemother", "cytoplasm": ("Nibbling", "streams"), "sky": "Cowherd"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 9, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Marram", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Groundsel", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Lupin", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Butterfly", "Mass"), ("Butterfly", "Time"), ("Hare", "Space"), ("Ladybird", "Mass"), ("Swallow", "Time"))]
HIVES = [("Bee Hive", "Space")]
