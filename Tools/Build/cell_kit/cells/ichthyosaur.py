"""An ichthyosaur going past in the dark with one eye on you, and the core is the eye.

The eye had a ring of bone round it, to keep it the right shape a long way down.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ichthyosaur"
SEED = 1113
NAME = "It Has Already Seen You"
DESCRIPTION = "No animal has ever had a bigger eye for its size. It was as wide as a dinner plate, and it had a collar of bone plates round it so that the sea could not squash it flat, and what it was for was seeing squid in a place where nobody else could see anything at all. The core is the eye. Fly in through the ring of plates and round the back of it, or go down between the teeth."
PARTS = {"nucleus": "Chromatin", "membrane": "Watchers", "cytoplasm": ("Minnow", "layers"), "sky": "Aquarium"}
ORIGIN = {
    "maker": "a living ichthyosaur a long way down",
    "today": "a creature sees as well as it is lit",
    "needs": "a creature that finds its way by one great eye, and turns the whole of itself to point the eye at you",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HIDE, BELLY, RING = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b



def eye(w):
    """Fifteen plates of bone, lapped like the leaves of a shutter."""
    n = 15
    for k in range(n):
        a = k / n * math.tau
        for j in range(3):
            r = 336 + 62 * j
            z = 408 - 58 * j
            for q in (-1, 1):
                b_ = a + (q * 0.25 + 0.16) * math.tau / n
                d = at(math.cos(b_), math.sin(b_), 0)
                w.part = "bone"
                w.plate(hold(d * r + Z * (z + 9 * q), 480, 1120), W.unit(Z * 0.8 + d * 0.5), W.unit(d - Z * 0.75), (math.tau * r / n / 2 * 0.90, 34, 72), W.BLUE if j == 0 or (q == 1 and k % 3 == 0 and j == 2) else RING)


def head(w):
    for q, d in enumerate(W.fibonacci(900)):                               # the skull, with the eye cut out of this side
        x, y, z = d @ X, d @ Y, d @ Z
        if z > 0.42 or (x > 0.80 and abs(y) < 0.45) or x < -0.86:
            continue
        p = X * x * 700 + Y * y * 640 + Z * z * 520
        w.part = "belly" if y < -0.45 else "skull"
        o = W.unit(X * x / 700 + Y * y / 640 + Z * z / 520)
        w.plate(p, o, W.unit(X - o * (X @ o) + Y * 1e-3), (54, 13, 56), W.BLUE if q % 13 == 0 else BELLY if y < -0.45 else HIDE)
    for r in (1, -1):                                                      # a very long thin smile
        for i in range(15):
            t = i / 14
            x = 560 + 38.5 * i
            wd, hg = 270 * (1 - t) ** 1.1 + 36, 250 * (1 - t) ** 1.1 + 34
            y0 = -70 - 20 * t + r * (20 + 26 * (1 - t))
            m = max(5, int(math.pi * (wd + hg) / 2 / 44))
            for q in range(m):
                f = math.pi * (q + 0.5) / m
                p = at(x, y0 + r * hg * math.sin(f), 110 + wd * math.cos(f))
                if not 474 < np.linalg.norm(p) < 1138:
                    continue
                w.part = "snout"
                w.plate(p, W.unit(at(0.25, r * math.sin(f) / hg * wd, math.cos(f))), X, (math.pi * (wd + hg) / 2 / m * 0.88, 13, 34), W.BLUE if i % 5 == 4 else HIDE if r > 0 else BELLY)
            for m_ in (-1, 1):
                w.part = "tooth"
                p = at(x + 10 * r, y0 - r * 16, 110 + m_ * (wd - 4))
                if np.linalg.norm(p) < 1130:
                    w.plate(p, Z, Y, (20, 24, 58), RING)


def body(w):
    P = [at(-560, 0, 0), at(-900, -60, 60), at(-980, 380, -60), at(-640, 820, -160), at(-60, 980, -120)]
    L = np.array([hold(p, 640, 880) for p in B.bezier(P, 90)])
    b = B.Body(B.path(L, 40), [(0, 400), (0.2, 260), (0.5, 180), (0.8, 84), (1, 40)], [(0, 400), (0.2, 260), (0.5, 180), (0.8, 84), (1, 40)], back=Y)
    def look(s, f, i, q):
        if s < 0.05:
            return None
        return ("side", W.BLUE if i % 5 == 0 else HIDE) if abs(f) < 1.9 else ("belly", BELLY)
    skin(w, b, 34, 56, 13, look)
    def fin(root, d, s, L_, wd, dom, part):
        d = W.unit(d); s = W.unit(s - d * (s @ d)); n = np.cross(d, s)
        rows = max(3, int(L_ / 46))
        for j in range(rows):
            u = (j + 0.5) / rows
            half = wd * math.sqrt(max(0.04, 1 - (1.1 * u - 0.15) ** 2)) * 0.5
            c = max(2, int(2 * half / 46))
            for q in range(c):
                v = (q + 0.5) / c * 2 - 1
                p = root + d * u * L_ + s * (v * half + 0.25 * L_ * u * u)
                w.part = part
                w.plate(hold(p, 474, 1138), n, d, (2 * half / c * 0.9, 20, L_ / rows * 0.9), W.BLUE if q in (0, c - 1) and j % 2 else dom)
    fin(at(-560, -430, 330), at(-0.25, -0.75, 0.62), -X, 430, 230, BELLY, "paddle")
    fin(at(-520, -470, -300), at(-0.35, -0.85, -0.3), -X, 380, 210, BELLY, "paddle")
    fin(b.path(0.36) + at(-150, 60, 0), at(-1, 0.6, 0.2), Y, 230, 240, HIDE, "back fin")
    e = b.path(1.0)
    fin(e, at(0.55, 0.62, 0.5), X, 330, 130, HIDE, "tail")
    fin(e, at(0.75, -0.55, 0.3), X, 330, 130, HIDE, "tail")


def shells(w):
    """What it was looking at before it was looking at you."""
    for k, (c, R) in enumerate(((at(860, 560, 160), 120), (at(560, 860, -120), 90), (at(760, -640, 250), 104), (at(380, -900, 60), 80), (at(980, 230, -340), 84))):
        N = Z * 0.8 + X * 0.4 * (-1) ** k + Y * 0.2; N = W.unit(N)
        u = W.unit(np.cross(N, Y)); v = np.cross(N, u)
        L = [c + (u * math.cos(a) + v * math.sin(a)) * R * math.exp(-0.17 * (a0 := a)) * 1.25 for a in np.linspace(0, 11, 160)]
        L = W.resample(np.array([hold(p, 500, 1125) for p in L]), 30)
        w.part = "ammonite"
        w.rod(L, 42, 62, 28, (lambda i, n: W.BLUE if i % 4 == 0 else RING), normal=N, taper=lambda t: 1.15 - 0.75 * t)
        for q in range(6):
            a = (q - 2.5) * 0.24
            d = W.unit(-v * math.cos(a) + u * math.sin(a) + N * 0.1)
            w.part = "arm"
            w.rod([hold(L[0] + d * s, 480, 1138) for s in (30, 62, 94)], 12, 12, 30, BELLY, normal=N, taper=lambda t: 1.2 - 0.5 * t)


def build(w):
    eye(w)
    head(w)
    body(w)
    shells(w)
    B.first(w, "bone", "tooth", "snout", "skull", "belly", "side", "paddle", "back fin", "tail", "ammonite", "arm")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "smile": {"pos": at(980, 60, 680).tolist(), "target": at(340, -40, 60).tolist(), "fov": 108},
    "behind": {"pos": at(-300, -340, -1070).tolist(), "target": at(-100, 60, 0).tolist(), "fov": 112},
    "below": {"pos": at(260, -960, 620).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ichthyosaur", "Mass"), ("Squid", "Time"), ("Ammon", "Space"), ("Plesiosaur", "Charge"))]
HIVES = []
