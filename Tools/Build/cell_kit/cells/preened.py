"""What a bird mends every morning. A feather is not a leaf: it is hundreds of ribs held side by side by hooks too small to see.

Two ribs run beside each other all the way round the core, on the line a tennis ball is sewn along. From one, rows of hooked threads arch
over; from the other, rows of ridged threads arch back, and where they cross each hook has hold of a ridge. That makes a vault with a
road under it. In two places it has come undone and the threads stand wide open, waiting for a bird to draw its beak along them.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "preened"
SEED = 733
NAME = "Preened"
DESCRIPTION = "The inside of a feather, where two ribs run side by side right round the core. Hooked threads arch over from one and catch the ridged threads of the other. Race down the vault they make, and burst out where a bird has yet to draw its beak."
ORIGIN = {
    "maker": "a bird, which grew the feather once and closes it again every morning with its beak",
    "today": "Plume and Peacock plants grow whole feathers; nothing in one can come apart and be mended",
    "needs": "a seam that opens where a vessel rams it, and closes again behind a creature that walks along it",
}
HOOKED, RIB, RIDGED = W.TEAMS
TILT = W.frame([0.22, 0.58, 0.78], [0.86, -0.50, 0.10])
A, B = 0.735, 0.265                                              # how deep the seam swings: more B, narrower necks
GAPS = [(0.60, 0.42), (3.86, 0.34)]                              # where it is undone: the middle, and how far either way
HALF, LOW, TOP = 176.0, 566.0, 842.0


def seam(t):
    return TILT @ W.unit(np.array([A * math.cos(t) + B * math.cos(3 * t), A * math.sin(t) - B * math.sin(3 * t), 2 * math.sqrt(A * B) * math.sin(2 * t)]))


def walk(step):
    """Points an even step apart along the seam, each with its way forward, its side, and how far undone it is."""
    T = np.linspace(0, math.tau, 6001)
    P = np.array([seam(t) for t in T])
    S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) * 700
    n = round(S[-1] / step)
    out = []
    for s in np.arange(n) * S[-1] / n:
        t = float(np.interp(s, S, T))
        d, go = seam(t), W.unit(seam(t + 1e-3) - seam(t - 1e-3))
        undone = 0.0
        for m, wide in GAPS:
            f = abs((t - m + math.pi) % math.tau - math.pi) / wide
            undone = max(undone, 0.5 + 0.5 * math.cos(math.pi * min(1, max(0, (f - 0.55) / 0.45))) if f < 1 else 0.0)
        out.append((d, go, np.cross(d, go), undone))
    return out


def place(f, x, y, r):
    """A point x to the side and y along the seam from frame f, r from the middle of the world."""
    d, go, side, _ = f
    return W.unit(d + side * x / r + go * y / r) * r


def ribs(w):
    """The two ribs: hollow, six-sided, with a pale keel along the top that every thread stands on."""
    F = walk(54)
    n = len(F)
    for s in (-1, 1):
        L = np.array([place(f, s * HALF, 0, LOW) for f in F])
        for i in range(n):
            c, t = (L[i] + L[(i + 1) % n]) / 2, L[(i + 1) % n] - L[i]
            u = W.unit(c)
            v = np.cross(W.unit(t), u)
            w.part = "rib"
            for q in range(6):
                if q == 3 and i % 3 == 0:                        # a hatch in the floor now and then
                    continue
                e = math.tau * q / 6
                o = u * math.cos(e) + v * math.sin(e)
                w.plate(c + o * 38, o, t, (41, 6.4, np.linalg.norm(t) * 0.90), RIB)
            w.part = "keel"
            w.plate(c + u * 52, v, t, (15, 8, np.linalg.norm(t) * 0.80), W.BLUE)
            if i % 9 == 4:
                w.sow(c + u * 66 - v * s * 8, u, W.LEDGE)
            if i % 9 == 0:
                w.sow(c - u * 46, -u, W.CLIMB)


def threads(w):
    """Hooked from one side, ridged from the other, leaning opposite ways so that every one crosses many."""
    F = walk(41)
    rng = np.random.default_rng(SEED)
    for i, f in enumerate(F):
        z = f[3]
        for s in (-1, 1):
            wild = float(rng.normal()) * z
            lean = 215 * (1 - 0.6 * z) + 46 * wild
            pts = []
            for q in np.linspace(0, 1, 34):
                shut = (HALF * (1 - 1.62 * q), LOW + 64 + (TOP - LOW - 64) * math.sin(q * math.pi * 0.56) + (24 if s < 0 else -10) * q)
                wide = (HALF * (1 + 0.62 * q ** 1.4) + 30 * wild * q, LOW + 64 + 455 * q)
                x, r = (a * (1 - z) + b * z for a, b in zip(shut, wide))
                pts.append(place(f, s * x, -s * lean * q, r))
            pts = np.array(pts)
            w.part = "hooked" if s < 0 else "ridged"
            w.rod(pts, 14, 16, 42, HOOKED if s < 0 else RIDGED, normal=lambda c: W.unit(c))
            t = W.unit(pts[-1] - pts[-3])
            inn = -W.unit(pts[-1])
            if s < 0:
                w.part = "hook"                                  # four hooks near the tip, each a claw of two pieces
                for k in (33, 27, 21):
                    p, g = pts[k], W.unit(pts[k] - pts[k - 2])
                    a = W.unit(inn * 0.75 + g * 0.65)
                    side = np.cross(g, inn)
                    w.plate(p + a * 24, side, a, (9, 8, 27), W.BLUE)
                    b = W.unit(inn * 0.55 - g * 0.85)
                    w.plate(p + a * 39 + b * 12, side, b, (9, 8, 20), W.BLUE)
            elif z > 0.5:
                w.part = "ridge"                                 # with nothing holding them the ridges show
                for k in (14, 20, 26, 32):
                    w.plate(pts[k] - W.unit(pts[k]) * 4 + f[1] * 15, f[1], t, (22, 6, 12), W.BLUE)
            if z > 0.9 and i % 5 == 0:
                w.sow(pts[-1] + t * 12, t, W.BASKET)


def down(w):
    """Soft down from the root of the feather, lying where the seam does not go: loose threads with knots along them."""
    S = np.array([f[0] for f in walk(60)])
    w.part = "down"
    k = 0
    for d in W.fibonacci(120):
        near = (S @ d).max()
        if near > math.cos(0.44):
            continue
        a, b = W.tangent_pair(d)
        k += 1
        for m in range(7):
            e = math.tau * m / 7 + k
            o = a * math.cos(e) + b * math.sin(e)
            pts = np.array([d * (446 + 250 * q ** 0.8) + o * (19 + 118 * q ** 1.5) + np.cross(d, o) * 26 * math.sin(5 * q + m) for q in np.linspace(0, 1, 16)])
            w.rod(pts, 9, 8, 36, (HOOKED, RIB, RIDGED)[k % 3])
            for q in (6, 10, 14):
                t = W.unit(pts[q + 1] - pts[q - 1])
                side = W.unit(np.cross(t, o))
                w.plate(pts[q] + side * 13, side, t, (17, 6, 19), W.BLUE)
        w.sow(d * 452, d, (W.BED, W.WATER)[k % 2])


def build(w):
    ribs(w)
    threads(w)
    down(w)
    land.first(w, "rib", "keel", "hook")
    room.open_starts(w)


def eye(p, q, fov=90, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return s if up is None else dict(s, up=np.asarray(up).round(3).tolist())


_F = walk(20)
_N = len(_F)


def at(share, x, r):
    return place(_F[int(share * _N) % _N], x, 0, r)


SHOTS = {
    "whole": eye(at(0.36, 0, 1150), at(0.36, 0, 300), 96, _F[int(0.36 * _N)][1]),
    "vault": eye(at(0.30, 0, 660), at(0.345, 0, 680), 98, _F[int(0.30 * _N)][0]),
    "undone": eye(at(0.02, 0, 690), at(0.09, 0, 800), 100, _F[int(0.02 * _N)][0]),
    "above": eye(at(0.40, 130, 1030), at(0.47, 0, 800), 90, _F[int(0.40 * _N)][0]),
    "down": eye(W.unit(at(0.25, 420, 800)) * 860, W.unit(at(0.25, 700, 700)) * 520, 90, _F[int(0.25 * _N)][0]),
}
PARTS = {"nucleus": "Windings", "membrane": "Plumage", "cytoplasm": ("Pappus", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glasscud", "Time"), ("Wisp", "Space"), ("Spore", "Mass"), ("Isopod", "Charge"), ("Plume", "Time"))]
HIVES = []
