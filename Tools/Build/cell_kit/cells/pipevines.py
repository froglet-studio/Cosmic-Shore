"""Dutchman's pipes: a vine whose flowers are bent tubes, made to keep a fly in for one night and then let it go.

The mouth is a heart, blotched like meat, and the way in goes down, round the bend and up into a round room at the back.
Hairs inside point one way. In the morning they wither, and the fly leaves dusted, and never learns.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "pipevines"
SEED = 839
NAME = "Dutchman's Pipes"
DESCRIPTION = "Flowers bent like smoking pipes, hung from ropes of vine. Go in at the blotched heart, down the throat, round the bend, and up into the round room at the back, where a hole has been bitten for you to leave by."
ORIGIN = {
    "maker": "a living vine that keeps flies overnight and lets them out in the morning",
    "today": "a way in is always a way out",
    "needs": "a passage that only lets you through one way until the cell turns over",
}
N = 17


def pipe(w, top, d, o, S, dom, face, k):
    """`top` where the stalk holds it, `o` the way the mouth looks. The pouch, the bend and the heart."""
    s = np.cross(d, o)
    path = []
    for t in np.linspace(0, 1, 60):                             # down from the pouch, round, and up to the mouth
        if t < 0.40:
            q = t / 0.40
            path.append(top - d * S * (0.10 + 1.55 * q) - o * S * 0.10 * math.sin(math.pi * q))
        else:
            q = (t - 0.40) / 0.60 * math.pi * 0.93
            path.append(top - d * S * 1.65 + o * S * 0.62 * (1 - math.cos(q)) - d * S * 0.66 * math.sin(q) + d * S * 0.30 * max(0, q - 1.6) ** 1.5)
    r = lambda t: S * (0.30 + 0.25 * math.exp(-((t - 0.17) / 0.13) ** 2) + 0.06 * math.exp(-((t - 0.62) / 0.14) ** 2) - 0.20 * math.exp(-(t / 0.035) ** 2) + 0.12 * max(0, t - 0.86) / 0.14)
    w.part = "tube"
    n = 12
    T.stem(w, path, r, n, S * 0.27, dom, thick=6, long=0.95, skip=lambda t, a, kk, i: 0.10 < t < 0.24 and i in (1, 2, 3))
    p, g, x, y = T.frames(W.resample(path, S * 0.27))
    e, g = p[-1], g[-1]
    up = W.unit(d - g * (d @ g))
    side = np.cross(up, g)
    R0 = r(1.0)

    def heart(a, v):                                            # the face: from the rim outward, a point below and two lobes above
        lob = 1.0 + 0.36 * math.cos(a) ** 2 * (1 if math.cos(a) < 0 else 0.30) - 0.42 * math.exp(-((math.pi - abs(a - math.pi) if a > math.pi else a) / 0.30) ** 2)
        q = R0 + v * S * 0.98 * lob
        return e + (up * math.cos(a) + side * math.sin(a)) * q + g * S * (0.16 * math.sin(math.pi * v) - 0.42 * v * v + 0.10 * math.cos(3 * a) * v)
    w.part = "heart"
    T.sheet(w, heart, np.linspace(0, math.tau, 27), (0, 0.30, 0.62, 1.0), lambda i, j: dom if (i * 7 + j * 5 + k) % 6 == 0 else face, thick=6)
    w.part = "hair"
    for j in range(2):
        for i in range(8):
            a = (i + 0.5 * j) * math.tau / 8
            m = len(p) - 2 - 2 * j
            u = x[m] * math.cos(a) + y[m] * math.sin(a)
            h = W.unit(-u * 0.55 - W.unit(p[m + 1] - p[m]))
            w.add(p[m] + u * r(m / (len(p) - 1)) * 0.86 + h * S * 0.09, W.frame(h, u), (4.5, 4.5, S * 0.18), face)


def heartleaf(w, c, g, up, L, dom, k):
    """A leaf like a playing card's heart, dished, with the notch at the stalk."""
    s = np.cross(up, g)

    def f(u, v):
        half = L * 0.60 * math.sin(math.pi * min(1, 0.20 + 0.80 * v) ** 0.72) ** 0.85 + 2
        back = 0.30 * L * abs(2 * u - 1) ** 1.6 * (1 - v)
        return c + g * (L * v - back) + s * (2 * u - 1) * half + up * L * (0.20 * (2 * u - 1) ** 2 - 0.22 * v * v)
    w.part = "leaf"
    T.sheet(w, f, (0, 0.25, 0.5, 0.75, 1), (0, 0.28, 0.55, 0.80, 1.0), dom, thick=4)


def build(w):
    dirs = T.spread(N, 839, jitter=0.3)
    teams = T.share([(100, 78, 90, 112)[i % 4] ** 2 for i in range(N)])
    for i, d in enumerate(dirs):
        S = (100, 78, 90, 112)[i % 4]
        o = T.round_about(d, i * 2.2)
        top = d * (1035 - 50 * (i % 3))
        dom = teams[i]
        w.part = "stalk"
        w.rod([top + d * z + o * 9 * math.sin(z * 0.05) for z in np.linspace(-4, 78, 5)], 14, 13, 24, dom, normal=o)
        pipe(w, top, d, o, S, dom, T.after(dom, 1 + i % 2), i)
    # the vines: ropes of two, wound round one another, under the roof and down to the ground
    near = [sorted(range(N), key=lambda j: -float(dirs[i] @ dirs[j]))[1:4] for i in range(N)]
    done = set()
    k = 0
    for i in range(N):
        for j in near[i][:2]:
            if (min(i, j), max(i, j)) in done:
                continue
            done.add((min(i, j), max(i, j)))
            a, b = dirs[i], dirs[j]
            dom = W.TEAMS[k % 3]
            ax = W.unit(np.cross(a, b))
            q = math.acos(float(np.clip(a @ b, -1, 1)))
            c = lambda t: (a * math.cos(q * t) + np.cross(ax, a) * math.sin(q * t)) * (1112 - (30 + 60 * (k % 2)) * math.sin(math.pi * t))
            L = q * 1100
            for z in (0, 1):
                def f(t, z=z):
                    u = W.unit(c(t))
                    h = t * L / 46 + z * math.pi
                    return c(t) + (ax * math.cos(h) + u * math.sin(h)) * 13
                w.part = "vine"
                w.rod([f(t) for t in np.linspace(0, 1, 90)], 17, 15, 32, dom, normal=W.unit)
            for z in range(4):
                t = 0.18 + 0.21 * z
                u = W.unit(c(t))
                g = W.unit(ax * (1 if z % 2 else -1) + W.unit(c(t + 0.01) - c(t)) * 0.5 - u * 0.55)
                heartleaf(w, c(t) - u * 22 + g * 22, g, W.unit(-u - g * (-u @ g)) * -1, 108 + 14 * math.sin(k + z), dom, z)
            k += 1
    gaps = sorted(W.fibonacci(90), key=lambda g: max(float(g @ d) for d in dirs))[:7]
    for i, d in enumerate(gaps):                                # and the old stems that carried it up
        dom = W.TEAMS[(i + 1) % 3]
        o, s = W.tangent_pair(d)
        for z in range(3):
            pts = [d * h + (o * math.cos(h * 0.011 + z * math.tau / 3 + i) + s * math.sin(h * 0.011 + z * math.tau / 3 + i)) * (24 + 26 * math.exp(-(h - 430) / 60)) for h in np.linspace(452, 1105, 60)]
            w.part = "vine"
            w.rod(pts, 25, 20, 36, dom, normal=d if False else (lambda p, d=d: W.unit(p - d * (p @ d))))
        for z in range(5):
            h = 560 + 115 * z
            a = z * 2.4 + i
            g = W.unit(o * math.cos(a) + s * math.sin(a) + d * 0.15)
            heartleaf(w, d * h + g * 52, g, W.unit(d - g * (d @ g)), 120, dom, z)
        w.sow(d * 700 + o * 44, o, W.LEDGE)
        for z in range(4):
            b = T.ground(d, T.round_about(d, z * math.pi / 2 + i), 145, 2)
            w.sow(b, b, W.BED)


D0 = T.spread(N, 839, jitter=0.3)[3]
O0 = T.round_about(D0, 3 * 2.2)
S0 = np.cross(D0, O0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "pipe": {"pos": (D0 * 860 + S0 * 470 + O0 * 60).tolist(), "target": (D0 * 880 + O0 * 60).tolist(), "fov": 80},
    "mouth": {"pos": (D0 * 930 + O0 * 470).tolist(), "target": (D0 * 900 + O0 * 90).tolist(), "fov": 86},
    "wood": {"pos": (D0 * 560 - O0 * 330).tolist(), "target": (D0 * 900 + O0 * 40).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Shehasletitgrow", "cytoplasm": ("Swingby", "twine"), "sky": "Parting"}
FLORA = [
    {"species": "Monstera", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Heliconia", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "FallFern", "element": "Space", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Butterfly", "Charge"), ("Gecko", "Space"), ("Silkmoth", "Time"), ("LeafInsect", "Space"), ("Hummingbird", "Mass"), ("TreeFrog", "Time"))]
HIVES = []
