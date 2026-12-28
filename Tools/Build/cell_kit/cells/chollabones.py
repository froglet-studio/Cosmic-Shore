"""What is left of a cactus when the cactus has gone: a tube of net.

A jumping cholla holds itself up on a woven cylinder of wood, all lens-shaped holes, wound round itself. While it lives you
cannot see that for spines. Ten years dead, it stands in the desert as a lantern with the light coming through it.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "chollabones"
SEED = 1041
NAME = "Cholla Bones"
DESCRIPTION = "When a cholla cactus dies the flesh goes and leaves the thing that held it up, a tube of wood woven full of holes. A whole stand of them is here, and the long ones lying down are wide enough to fly inside. A few are still alive. Those are the ones to keep away from."
ORIGIN = {
    "maker": "living flora, long after",
    "today": "a plant that withers takes its body with it",
    "needs": "a flora with two bodies, the soft one that starves and the wooden one inside that stays standing",
}
N = 27


def net(w, pts, r, n, dom, lens=150.0, wide=15, step=30, open_=0.0):
    """A cylinder of strands that touch and part, so the holes between are lenses. `r` is a function of t."""
    P, G, X, Y = lay(pts, step)
    m = len(P)
    s = np.arange(m) * step
    for j in range(n):
        line = []
        for i in range(m):
            a = math.tau * j / n + math.pi / n * 0.90 * math.sin(math.tau * s[i] / (2 * lens) + math.pi * j) + s[i] / 420
            o = X[i] * math.cos(a) + Y[i] * math.sin(a)
            line.append(P[i] + o * r(i / (m - 1)))
        for i in range(m - 1):
            a, b = line[i], line[i + 1]
            o = (a + b) / 2 - (P[i] + P[i + 1]) / 2
            w.plate((a + b) / 2, W.unit(o), b - a, (wide, 10, np.linalg.norm(b - a) * 0.94), dom)


def lay(pts, step):
    """The path at even steps, with a frame that does not spin."""
    pts = np.asarray(pts, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    q = np.linspace(0, d[-1], max(3, round(d[-1] / step) + 1))
    P = np.stack([np.interp(q, d, pts[:, k]) for k in range(3)], 1)
    G = W.unit(np.gradient(P, axis=0))
    x = W.tangent_pair(G[0])[0]
    X = []
    for g in G:
        x = W.unit(x - g * (x @ g))
        X.append(x)
    X = np.array(X)
    return P, G, X, np.cross(G, X)


def arm(p, d, o, L, rise):
    """An elbow: out, then up."""
    return [p + o * L * 0.55 * math.sin(math.pi * 0.5 * min(1, t * 1.6)) + d * L * (0.06 * t + rise * t * t) for t in np.linspace(0, 1, 14)]


def joint(w, a, b, r, dom, spine, k):
    """One link of a living cholla, a fat sausage furred with spines."""
    g = W.unit(b - a)
    L = np.linalg.norm(b - a)
    w.part = "flesh"
    T.turned(w, (a + b) / 2, g, lambda v: (r * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.55, L * (v - 0.5)), 8, max(4, round(L / 26)), dom, thick=8, k=k)
    x, y = W.tangent_pair(g)
    w.part = "spine"
    for j in range(26):
        v = (j + 0.5) / 26
        h = j * W.GOLDEN + k
        o = x * math.cos(h) + y * math.sin(h)
        q = W.unit(o + g * (v - 0.4) * 1.1)
        w.plate(a + g * L * v + o * (r + 6) + q * 24, y, q, (5, 5, 48), spine)


def fallen(z):
    ax = W.unit(np.array([(0.9, 0.2, -0.4), (0.1, 0.8, 0.6), (-0.5, 0.4, 0.77)][z]))
    x, y = W.tangent_pair(ax)
    r = 720 + 110 * z
    return [((x * math.cos(b) + y * math.sin(b)) * math.cos(0.12 * math.sin(2 * b)) + ax * math.sin(0.12 * math.sin(2 * b))) * (r + 34 * math.sin(3 * b)) for b in np.linspace(z * 2.0, z * 2.0 + 2.5, 60)]


def standing():
    """Only where nothing long has come down."""
    lie = W.unit(np.array([p for z in range(3) for p in fallen(z)]))
    return [d for d in T.spread(N, 1041, jitter=0.4) if (lie @ d).max() < 0.948]


def build(w):
    feet = standing()
    k = 0
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        lean = T.round_about(d, i * 2.0)
        H = (520, 440, 600, 380)[i % 4]
        if i % 4 == 1:                                          # one that is alive
            spine = T.after(dom)
            at = lambda t: d * (T.FLOOR + 6 + H * t) + lean * 36 * math.sin(3 * t)
            n = 5
            for j in range(n):
                joint(w, at(j / n), at((j + 0.96) / n), 42 - 3 * j, dom, spine, j)
            for j in range(6):
                p = at(0.34 + 0.11 * j)
                o = T.round_about(d, j * W.GOLDEN + i)
                a = p + o * 44
                b = a + o * 92 + d * 52
                c = b + o * 16 + d * 104
                joint(w, a, b, 28, dom, spine, j)
                joint(w, b, c, 26, dom, spine, j + 1)
                w.part = "flower"                               # and in flower at every tip
                g = W.unit(c - b)
                x, y = W.tangent_pair(g)
                for z in range(7):
                    h = z * math.tau / 7
                    q = W.unit(g + (x * math.cos(h) + y * math.sin(h)) * 0.8)
                    w.plate(c + g * 30 + (x * math.cos(h) + y * math.sin(h)) * 26 + q * 30, np.cross(q, np.cross(g, x * math.cos(h) + y * math.sin(h))), q, (22, 6, 46), T.after(dom, 2))
            w.sow(d * (T.FLOOR + 2) + lean * 120, d, W.BED)
            continue
        R = (74, 0, 88, 64)[i % 4]
        at = lambda t: d * (T.FLOOR + 5 + H * t) + lean * 60 * math.sin(2.0 * t)
        w.part = "bone"
        net(w, [at(t) for t in np.linspace(0, 1, 18)], lambda t: R * (1 - 0.38 * t), 11, dom, wide=17)
        for j in range(4):
            t = 0.42 + 0.15 * j
            o = W.unit(T.round_about(d, i + j * 2.3))
            p = at(t) + o * R * 0.72
            w.part = "limb"
            net(w, arm(p, d, o, 250 - 26 * j, 0.55), lambda u: 34 * (1 - 0.35 * u), 6, dom, lens=74, wide=11, step=25)
        for j in range(2):
            b = T.ground(d, T.round_about(d, i + 0.8 + j * 2.4), R + 74, 2)
            w.sow(b, b, W.BED)
        k += 1
    # the fallen: three long ones, lying round the core, each a tunnel
    for z in range(3):
        path = fallen(z)
        w.part = "fallen"
        net(w, path, lambda t: 118 - 24 * t, 13, W.TEAMS[z], lens=190, wide=21, step=36)


F = standing()
D0, D1 = F[2], F[5]
S0 = np.cross(D0, T.round_about(D0, 4.0))
AX = W.unit(np.array([0.9, 0.2, -0.4]))
X0, Y0 = W.tangent_pair(AX)
ON = lambda b, r=720: ((X0 * math.cos(b) + Y0 * math.sin(b)) * math.cos(0.12 * math.sin(2 * b)) + AX * math.sin(0.12 * math.sin(2 * b))) * (r + 34 * math.sin(3 * b))
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "bones": {"pos": (D0 * 760 + S0 * 400).tolist(), "target": (D0 * 780).tolist(), "fov": 84},
    "tunnel": {"pos": ON(0.5).tolist(), "target": ON(0.95).tolist(), "fov": 100},
    "alive": {"pos": (D1 * 930 - T.round_about(D1, 10.0) * 330).tolist(), "target": (D1 * 730).tolist(), "fov": 86},
}
PARTS = {"nucleus": "Itwassoupwhenhesetoff", "membrane": "Wagontrain", "cytoplasm": ("Drought", "streams"), "sky": "Onlyresting"}
FLORA = [
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
    {"species": "Saxifrage", "element": "Charge", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Protea", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Charge"), ("Gecko", "Mass"), ("Beetle", "Space"), ("Hornet", "Charge"), ("Hummingbird", "Space"))]
HIVES = []
