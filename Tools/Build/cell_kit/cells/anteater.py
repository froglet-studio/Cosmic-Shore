"""A giant anteater walking round the core, with its tongue wound three times about it.

The tongue is as long as its own forearm and moves faster than the ants can count. It never eats a whole nest, because it means to come back.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "anteater"
SEED = 431
NAME = "Leave Some"
DESCRIPTION = "A giant anteater curls once round the core with its tongue wound three times about it, and the ants are running along the tongue the wrong way. Fly the tongue in a spiral, down the long nose, along the striped shoulder and out under the curtain of its tail."
PARTS = {"nucleus": "Youmissedabit", "membrane": "Itpicksupeverything", "cytoplasm": ("Tracks", "streams"), "sky": "Madamorderedthefish"}
ORIGIN = {
    "maker": "a living anteater, on the fortieth nest of the morning",
    "today": "a creature that finds food eats until there is none",
    "needs": "a grazer that keeps a round: it takes a little from each colony, moves on before the soldiers arrive, and comes back when the colony has mended",
}
Y = W.unit(np.array([0.05, 0.99, -0.04]))
Z = W.unit(np.array([0.36, 0.0, 0.93]) - Y * (np.array([0.36, 0.0, 0.93]) @ Y))        # toward the open side
X = np.cross(Y, Z)
COAT, STRIPE, NEST = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]
CUT = ("ground",)


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def cyl(a, r, y):
    """`a` round the core from the open side."""
    return (X * math.sin(a) + Z * math.cos(a)) * r + Y * y


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def beast(w):
    fur = lambda part, body, rows, pane, dom, long=1.9, along=1, sd=0: (setattr(w, "part", part), B.tufts(w, body, rows, pane, dom, along=along, out=0.10, long=long, thick=17, seed=11 + sd))
    spine = B.Body(B.path(np.array([cyl(a, r, y) for a, r, y in ((1.20, 800, -110), (1.60, 800, 20), (2.2, 790, 0), (2.9, 800, -70), (3.45, 800, -60), (3.85, 800, -150))])),
                   [(0, 138), (0.18, 220), (0.5, 226), (0.8, 212), (1, 124)], [(0, 146), (0.18, 260), (0.5, 250), (0.8, 236), (1, 130)], back=Y)
    skull = B.Body(B.path(np.array([hold(cyl(a, r, y), 560) for a, r, y in ((1.24, 800, -108), (1.0, 800, -150), (0.74, 800, -270), (0.48, 780, -400), (0.22, 740, -510))])),
                   [(0, 138), (0.22, 128), (0.38, 108), (0.6, 76), (1, 46)], [(0, 146), (0.22, 132), (0.38, 108), (0.6, 74), (1, 44)], back=Y)
    # eyes, ears, nose
    for m in (-1, 1):
        w.part = "eye"
        q, o = skull.at(0.40, m * 1.05, 7), skull.out(0.40, m * 1.05)
        w.plate(q + o * 18, o, skull.out(0.40, 0), (34, 16, 34), W.BLUE)
        w.ring(q + o * 9, o, 42, 25, 17, 11, NEST, face="axis")
        w.part = "ear"
        q, o = skull.at(0.20, m * 0.95, 4), skull.out(0.20, m * 0.95)
        g = W.unit(o + Y * 0.6)
        s = np.cross(g, o)
        for i, wd in enumerate((52, 72, 62, 34)):
            w.plate(q + g * (16 + 27 * i), o, g, (wd, 14, 25), STRIPE)
    w.part = "nose"
    tip, g = skull.path(1.0), W.unit(skull.path(1.0) - skull.path(0.95))
    w.ring(tip + g * 14, g, 42, 28, 20, 9, STRIPE)

    def coat(s, f, i, q):
        """The black wedge that runs up from the chest over the shoulder, with a pale line along both edges."""
        lo = 0.05 + 0.10 * abs(f)
        mid = 0.62 - 0.13 * abs(f) - 0.02
        return W.BLUE if abs(s - mid) < 0.030 else STRIPE if s < mid and abs(f) > 0.45 + 0.9 * s else COAT
    fur("head", skull, 23, 28, lambda s, f, i, q: W.BLUE if (3 * i + q) % 13 == 0 else COAT, long=1.5, along=-1, sd=1)
    fur("coat", spine, 27, 39, coat, long=1.9, sd=2)
    w.part = "mane"                                                        # a crest that stands up all along the back
    for i in range(46):
        s = 0.10 + 0.86 * i / 45
        q = spine.at(s, 0.10 * (1 if i % 2 else -1), 4)
        o = spine.out(s, 0)
        t = W.unit(spine.path(min(1, s + 0.02)) - spine.path(max(0, s - 0.02)))
        w.rod([hold(q + o * L + t * 0.0035 * L * L) for L in np.linspace(6, 118, 4)], 16, 12, 37, W.BLUE if i % 4 == 0 else COAT, normal=np.cross(o, t), taper=lambda u: 1.2 - 0.6 * u)
    # legs: the forefeet folded on their knuckles over great claws, the hind feet flat
    for k, (a, y0, fore) in enumerate(((1.36, -90, True), (1.80, -100, True), (3.30, -130, False), (3.72, -150, False))):
        r = 800 + (92 if k % 2 else -92)
        fy = -math.sqrt(1088 ** 2 - r ** 2)
        d = -0.10 if k % 2 else 0.05
        leg = B.Body(B.path(np.array([hold(q, 520, 1092) for q in (cyl(a, r, y0), cyl(a + d * 0.4, r + (14 if k % 2 else -14), (y0 + fy) * 0.48), cyl(a + d, r, fy + 40))])), [(0, 122), (0.35, 108), (0.75, 80), (1, 80)])
        fur("leg", leg, 15, 34, (lambda s, f, i, q: STRIPE if 0.66 < s < 0.82 else W.BLUE if s > 0.55 else COAT) if fore else (lambda s, f, i, q: COAT), long=1.6, sd=5 + k)
        foot = cyl(a + d, r, fy + 26)
        fwd = W.unit(cyl(a + d - 0.2, r, fy) - cyl(a + d, r, fy))
        out = W.unit(cyl(a, 1, 0))
        w.part = "claw"
        for j in range(3 if fore else 5):
            q = foot + out * (j - (1 if fore else 2)) * (40 if fore else 25)
            if fore:
                P = [q + fwd * (30 + 78 * math.sin(b)) + Y * (30 - 42 * (1 - math.cos(b))) for b in np.linspace(0, 2.5, 7)]
            else:
                P = [q + fwd * L - Y * 0.0012 * L * L for L in np.linspace(24, 104, 4)]
            w.rod([hold(p, 480, 1128) for p in P], 26 if fore else 17, 24, 34, STRIPE, normal=out, taper=lambda u: 1.2 - 0.7 * u)
    # the tail: a curtain
    bone = B.Body(B.path(np.array([hold(cyl(a, r, y), 520, 1040) for a, r, y in ((3.84, 800, -130), (4.25, 800, 60), (4.75, 800, 160), (5.25, 790, 130), (5.62, 780, -10))])), [(0, 92), (0.4, 60), (1, 24)])
    fur("tail", bone, 22, 33, lambda s, f, i, q: COAT, long=1.8, sd=20)
    w.part = "curtain"
    n = 58
    for i in range(n):
        s = 0.03 + 0.96 * i / (n - 1)
        q = bone.path(s)
        o = W.unit(q - Y * (q @ Y))
        t = W.unit(bone.path(min(1, s + 0.02)) - bone.path(max(0, s - 0.02)))
        for m in (-1, 1):
            long_ = (520 + 60 * math.sin(i * 1.9 + m)) * (0.62 + 0.38 * math.sin(math.pi * min(1, 0.15 + s)))
            P = [hold(q + o * m * (30 + 0.10 * L) * (1.3 - 0.8 * s) - Y * L + t * 0.0011 * L * L * (1 + 0.3 * math.sin(i)), 500, 1112) for L in np.linspace(26, long_, 9)]
            w.rod(P, 34, 14, 52, W.BLUE if (i + m) % 6 == 0 else COAT, normal=o, taper=lambda u: 1.2 - 0.65 * u)
    w.sow(spine.at(0.6, 0, 16), spine.out(0.6, 0), W.CLIMB)
    return tip + g * 30


def tongue(w, tip):
    """Three turns about the core, and the ants on it, all going the other way."""
    P = [tip, hold(cyl(0.02, 640, -470), 560)]
    turns = 3.0
    for t in np.linspace(0, 1, 110):
        a = -0.25 - 2 * math.pi * turns * t
        lat = -0.78 + 1.40 * t
        P.append((((X * math.sin(a) + Z * math.cos(a)) * math.cos(lat)) + Y * math.sin(lat)) * (508 + 26 * (1 - t) ** 3))
    w.part = "tongue"
    line = W.resample(np.array(P), 42)
    w.rod(line, 52, 22, 42, NEST, normal=W.unit, taper=lambda u: 1.15 - 0.5 * u)
    w.part = "ant"
    for i in range(26, len(line) - 5, 7):
        q = line[i]
        o = W.unit(q)
        g = W.unit(line[i + 1] - line[i - 1])
        s = np.cross(o, g) * (1 if i % 2 else -1)
        c = q + o * 32
        for L, wd in ((-24, 27), (0, 15), (20, 20)):
            w.plate(c + g * L, o, g, (wd, 16, 17), STRIPE)
        for L in (-12, 0, 12):
            for h in (-1, 1):
                d = W.unit(s * h + g * L * 0.03)
                w.rod([c + g * L + d * 14, c + g * L + d * 32 - o * 8], 6, 6, 18, STRIPE, normal=o)


def ground(w):
    """The nest it has opened: a broken mound under its nose, and the dry ground, in rings, all round it."""
    rm = D.Room(w)
    c = W.unit(cyl(-0.12, 0.62, -0.79))
    w.part = "nest"
    u, v = W.tangent_pair(c)
    for i in range(9):                                                      # walls of the mound, torn open on the side he came to
        r = 300 - 26 * i
        n = int(2 * math.pi * r / 47)
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            e = u * math.cos(a) + v * math.sin(a)
            if e @ Y > 0.50 - 0.05 * i and i > 2:
                continue
            q = c * (1118 - 33 * i) + e * r
            if np.linalg.norm(q) > 1140:
                q = hold(q, 480, 1140)
            if rm.free(q, 18, 3):
                w.plate(q, W.unit(e - c * 0.6), c, (2 * math.pi * r / n * 0.88, 20, 37), W.BLUE if (3 * k + i) % 10 == 0 else NEST)
    rm.see()
    w.part = "ground"
    n = 0
    for d in W.fibonacci(3300):
        if d @ Y > -0.56 - 0.05 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        near = math.acos(max(-1, min(1, d @ c)))
        if near < 0.20:
            continue
        p = d * (1136 + 7 * math.sin(26 * near))
        if not rm.free(p, 24, 3):
            continue
        g = W.unit(c - d * (c @ d))
        w.plate(p, W.unit(-d - g * 0.30 * math.cos(26 * near)), np.cross(d, g), (54, 14, 54), W.BLUE if math.sin(26 * near) > 0.8 else STRIPE)
        if n % 80 == 0:
            w.sow(p - d * 22, -d, W.CLIMB)
        n += 1


def build(w):
    tip = beast(w)
    tongue(w, tip)
    ground(w)
    B.first(w, "eye", "nose", "ear", "claw", "tongue", "ant", "curtain", "head", "mane")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 150, 1075).tolist(), "target": at(0, -90, 0).tolist(), "fov": 108},
    "nose": {"pos": at(60, -30, 1080).tolist(), "target": at(560, -330, 360).tolist(), "fov": 88},
    "tail": {"pos": at(-330, 120, 1000).tolist(), "target": at(-560, -40, 0).tolist(), "fov": 100},
    "above": {"pos": at(80, 1060, 260).tolist(), "target": at(0, 0, -40).tolist(), "fov": 108},
}
FLORA = [
    {"species": "PampasGrass", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Cholla", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Acacia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Anteater", "Charge"), ("Ant", "Space"), ("Armadillo", "Mass"), ("Hummingbird", "Time"))]
HIVES = []
