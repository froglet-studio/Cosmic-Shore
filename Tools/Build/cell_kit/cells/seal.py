"""A sea lion with the core balanced on its nose.

It lies along the inside of the wall in one long bow, tail in the air, chest on the floor of the world, neck bent straight up, and all of
that is so that one small wet nose can be exactly under the middle of the ball.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "seal"
SEED = 317
NAME = "Keep It Up"
DESCRIPTION = "A sea lion is balancing the core on its nose and has not dropped it yet. Fly between the nose and the core, down the long bow of its back, and out over the rings in the water it came up through."
PARTS = {"nucleus": "Unicycle", "membrane": "Bigtent", "cytoplasm": ("Onewheel", "streams"), "sky": "Moonroad"}
ORIGIN = {
    "maker": "a living sea lion, playing, with nobody watching",
    "today": "the core is what everybody fights over",
    "needs": "a creature that plays: one that nudges a loose crystal about and never eats it",
}
Y = W.unit(np.array([0.06, 0.99, -0.10]))
Z = W.unit(np.array([0.80, 0.0, 0.60]) - Y * (np.array([0.80, 0.0, 0.60]) @ Y))
X = np.cross(Y, Z)
HIDE, FIN, WATER = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=462.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


SPINE = B.path(B.bezier([at(0, -560, -30), at(0, -760, -40), at(0, -1010, 120), at(0, -900, 560), at(0, -420, 900), at(0, 60, 1000), at(0, 400, 960)], 120))
BODY = B.Body(SPINE, [(0, 84), (0.07, 112), (0.15, 108), (0.30, 158), (0.46, 214), (0.62, 192), (0.80, 112), (0.93, 56), (1, 40)],
              [(0, 80), (0.07, 106), (0.15, 104), (0.30, 142), (0.46, 156), (0.62, 144), (0.80, 86), (0.93, 46), (1, 32)])


def fin(w, root, go, lead, face, L, wide, n, part="flipper", dom=None):
    """A flipper: long fingers side by side, webbed, the front edge longest."""
    w.part = part
    go, lead = W.unit(go), W.unit(lead)
    for k in range(n):
        q = k / (n - 1)
        far = L * (1 - 0.52 * q ** 1.4)
        P = [hold(root + lead * (0.5 - q) * wide * (0.62 + 0.5 * t) + go * far * t - lead * 0.26 * L * t * t + W.unit(face) * 40 * math.sin(math.pi * t) * (0.5 - q), 474) for t in np.linspace(0.04, 1, 8)]
        w.rod(P, wide / n * 0.92, 21, 42, W.BLUE if k == 0 else dom or FIN, normal=lambda p: face, taper=lambda t: 1.0 - 0.35 * t ** 3)


def seal(w):
    # the head first: it is the smallest thing here and all of it matters
    nose = at(0, -478, -26)
    look = W.unit(-SPINE.tangent(0.01)) if hasattr(SPINE, "tangent") else W.unit(SPINE(0.0) - SPINE(0.03))
    fore = W.unit(-Z - look * (-Z @ look))
    w.part = "nose"
    w.ring(nose - look * 6, look, 17, 24, 22, 7, W.BLUE)
    w.part = "muzzle"
    for i, (r, n) in enumerate(((44, 11), (60, 14), (72, 16))):
        w.ring(nose - look * (24 + 21 * i), look, r, 2 * math.pi * r / n * 0.84, 19, n, FIN if i == 0 else HIDE)
    for m in (-1, 1):
        w.part = "whisker"
        for k in range(6):
            g = W.unit(X * m + fore * (0.75 - 0.30 * k) - look * (0.12 + 0.06 * k))
            r0 = nose - look * 34 + g * 58
            w.rod([hold(r0 + g * L - look * 0.0012 * L * L, 455) for L in np.linspace(4, 250, 6)], 6, 6, 44, W.BLUE, normal=look, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "eye"
        p, o = BODY.at(0.085, m * 1.05, 10), BODY.out(0.085, m * 1.05)
        w.ring(p + o * 9, o, 13, 17, 14, 6, W.BLUE, face="axis")
        w.ring(p, o, 33, 19, 13, 11, FIN, face="axis")
        w.part = "ear"
        p, o = BODY.at(0.175, m * 1.35, 12), BODY.out(0.175, m * 1.35)
        w.rod([p + o * L - look * 0.9 * L for L in (4, 26, 48, 68)], 21, 10, 21, FIN, normal=look, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "hide"

    def dom(s, f, i, k):
        if abs(f) > 2.55:
            return FIN                                                     # the pale front of the throat and belly
        return W.BLUE if i % 9 == 4 and abs(f) < 1.2 else HIDE
    BODY.lay(w, 62, 33, dom, thick=15, stagger=0.5, fill=0.90)
    for m in (-1, 1):
        s0 = 0.38
        root = BODY.at(s0, m * 1.75, 4)
        o = W.unit(root)
        fin(w, root, X * m * 1.0 - Z * 0.55 + Y * 0.30, -Z, -o, 520, 250, 9)
        root = SPINE(1.0) + X * m * 30
        fin(w, root, Y * 0.85 - Z * 0.5 + X * m * 0.62, X * m, W.unit(root), 350, 200, 7, part="tail", dom=HIDE)
    for s in (0.4, 0.6, 0.78):
        w.sow(BODY.at(s, 0, 14), BODY.out(s, 0), W.LEDGE)


def pool(w):
    """The water it is lying in, seen from under: rings going out from its chest, each one a swell with a pale crest."""
    rm = D.Room(w)
    c = W.unit(at(0, -0.86, 0.36))
    u, v = W.tangent_pair(c)

    def on(a, q, r):
        return W.unit(c * math.cos(a) + (u * math.cos(q) + v * math.sin(q)) * math.sin(a)) * r
    for ring in range(13):
        a = 0.20 + 0.112 * ring
        n = max(8, int(2 * math.pi * 1130 * math.sin(a) / 66))
        w.part = "ripple"
        for k in range(n):
            q = 2 * math.pi * (k + 0.5 * (ring % 2)) / n
            if ring > 5 and math.sin(3 * q + 0.8 * ring) > 1.55 - 0.13 * ring:      # the far rings are breaking up
                continue
            r = 1122 - 26 * math.cos(2 * q + ring)
            p = on(a, q, r)
            if not rm.free(p, 34, 5):
                continue
            z = W.unit(on(a, q + 0.02, r) - on(a, q - 0.02, r))
            o = W.unit(p)
            up = W.unit(o * 0.86 + np.cross(z, o) * 0.5)
            w.plate(p, up, z, (74, 11, 59), W.BLUE if ring % 4 == 3 else WATER)
            w.plate(p - o * 24, up, z, (19, 11, 59), WATER)
            if ring in (3, 7) and k % 9 == 0:
                w.sow(p - o * 34, -o, W.CLIMB)


def shoal(w):
    """Supper, going the other way as fast as it can, over the top."""
    rm = D.Room(w)
    w.part = "fish"
    lens = W.unit(at(1080, -120, -170))
    for i in range(110):
        t = (i * 0.618034) % 1
        a = -0.15 + 2.05 * t
        off = 0.55 * math.sin(i * 2.4) * (0.35 + 0.65 * math.sin(math.pi * t))
        p = W.unit(at(math.sin(off), math.sin(a) * math.cos(off), -math.cos(a) * math.cos(off))) * (740 + 230 * ((i * 0.7549) % 1))
        g = W.unit(at(0, math.cos(a), math.sin(a)))
        if W.unit(p) @ lens > 0.86 or not rm.free(p, 46, 6):
            continue
        o = W.unit(p)
        s = np.cross(g, o)
        for k, wd in enumerate((20, 38, 44, 32, 15)):
            w.plate(p + g * (44 - 23 * k), s, g, (wd, 24, 20), HIDE if i % 5 == 0 else FIN)
        for m in (-1, 1):
            w.plate(p - g * 76 + o * m * 15, s, W.unit(-g + o * m * 0.8), (13, 9, 36), W.BLUE)
        if i % 14 == 0:
            rm.see()


def build(w):
    seal(w)
    pool(w)
    shoal(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "whisker", "tail", "flipper")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(1080, -120, -170).tolist(), "target": at(0, -170, 200).tolist(), "fov": 98},
    "nose": {"pos": at(500, -560, -560).tolist(), "target": at(0, -600, 10).tolist(), "fov": 84},
    "tail": {"pos": at(-640, 520, 700).tolist(), "target": at(0, -200, 420).tolist(), "fov": 100},
    "shoal": {"pos": at(500, 500, -900).tolist(), "target": at(0, 260, 0).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Seal", "Space"), ("Puffin", "Charge"), ("Firefish", "Time"), ("Squid", "Mass"))]
HIVES = []
