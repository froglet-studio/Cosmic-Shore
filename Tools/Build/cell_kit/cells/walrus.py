"""An old walrus has heaved itself up behind the core and let its tusks down in front of it, one on each side.

The tusks are not for fighting. It hooks them on the ice and pulls. This is how it gets out of the sea, and how it gets hold of anything else.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "walrus"
SEED = 487
NAME = "Long in the Tooth"
DESCRIPTION = "An old walrus has come up behind the core and hung its tusks down in front, one on each side. Fly in between the tusks, up through the whiskers, and over the folds of its neck to the ice it climbed out on to."
PARTS = {"nucleus": "Narwhals", "membrane": "Roundandup", "cytoplasm": ("Feeding", "layers"), "sky": "Backintheday"}
ORIGIN = {
    "maker": "a living walrus, resting its chin",
    "today": "a heavy creature cannot get up out of the place it lives in",
    "needs": "a creature that hauls itself along by its longest prisms: it hooks them into something solid and pulls the rest of itself after",
}
Y = W.unit(np.array([-0.06, 0.99, 0.10]))
Z = W.unit(np.array([0.52, 0.0, -0.85]) - Y * (np.array([0.52, 0.0, -0.85]) @ Y))
X = np.cross(Y, Z)
HIDE, TUSK, ICE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def walrus(w):
    trunk = B.Body(B.path(B.bezier([at(0, -640, -760), at(0, -60, -1180), at(0, 760, -760), at(0, 790, -60)], 60)),
                   [(0, 330), (0.3, 430), (0.62, 370), (0.85, 280), (1, 250)], [(0, 180), (0.3, 196), (0.62, 206), (0.85, 206), (1, 200)], back=-Z)
    w.part = "eye"
    for m in (-1, 1):
        c = at(m * 186, 902, 122)
        o = W.unit(X * m * 0.72 + Z * 0.62 + Y * 0.28)
        w.plate(c + o * 30, o, Y, (46, 14, 46), W.BLUE)
        w.ring(c + o * 14, o, 50, 28, 15, 11, TUSK, face="axis")
        w.ring(c + o * 0, o, 82, 30, 17, 16, HIDE, face="axis")
    for m in (-1, 1):                                                       # the tusks, in hoops, so that they are round
        P = B.bezier([at(m * 104, 560, 350), at(m * 225, 380, 580), at(m * 330, -20, 640), at(m * 318, -520, 500)], 60)
        P = W.resample(np.array(P), 36)
        for i, q in enumerate(P[:-1]):
            t = i / (len(P) - 1)
            r = 54 * (1 - t) ** 0.55 + 7
            w.part = "tusk"
            w.ring(q, W.unit(P[i + 1] - q), r, 33, 26, 7, W.BLUE if i % 6 == 5 else TUSK)
        w.sow(P[len(P) // 2] + X * m * 90, X * m, W.CLIMB)
    # the muzzle: two cushions stuffed with bristles
    for m in (-1, 1):
        c = at(m * 100, 640, 268)
        w.part = "muzzle"
        for d in W.fibonacci(66):
            if d @ -Z > 0.45:
                continue
            u, _ = W.tangent_pair(d)
            w.plate(c + d * np.array([1, 1, 1]) * 118, d, u, (40, 10, 40), HIDE)
        for i, d in enumerate(W.fibonacci(150)):
            f = W.unit(Z * 0.62 - Y * 0.66 + X * m * 0.50)
            if d @ f < 0.60:
                continue
            w.part = "whisker"
            g = lambda e: c + d * (130 + e) - Y * 0.0016 * e * e
            L = 84 + 50 * (1 - d @ f)
            P = [g(e) for e in (4, L * 0.5, L)]
            if min(np.linalg.norm(p) for p in P) > 480:
                w.rod(P, 12, 11, L / 2 * 0.94, W.BLUE if i % 4 == 0 else TUSK, normal=W.unit(np.cross(d, Y)), taper=lambda u: 1.2 - 0.6 * u)
    w.part = "nose"
    for m in (-1, 1):
        w.ring(at(m * 42, 772, 262), W.unit(Z * 0.8 + Y * 0.6), 30, 22, 16, 8, TUSK, face="axis")
    for m in (-1, 1):                                                       # the front flippers, spread on the ice
        base, el, palm = at(m * 380, -170, -780), at(m * 640, -330, -560), at(m * 650, -640, -110)
        arm = B.Body(B.path(B.bezier([base, el, el, palm], 28)), [(0, 150), (0.5, 112), (1, 104)], [(0, 90), (0.5, 60), (1, 40)], back=Y)
        w.part = "flipper"
        B.tufts(w, arm, 12, 38, lambda *_: HIDE, along=1, out=0.05, long=1.3, thick=10, seed=5 + m)
        g = W.unit(Z * 0.86 + X * m * 0.30 - Y * 0.30)
        for j in range(5):
            b = (j - 2) * 0.27
            d = W.unit(g * math.cos(b) + X * m * math.sin(b))
            w.part = "finger"
            w.rod([hold(palm + X * m * (j - 2) * 34 + d * e, 490, 1140) for e in (10, 70, 130, 190, 240 - 14 * abs(j - 2))], 46, 18, 55, HIDE, normal=Y, taper=lambda u: 1.1 - 0.45 * u)
            w.part = "nail"
            e = hold(palm + X * m * (j - 2) * 34 + d * 262, 490, 1140)
            w.plate(e + Y * 20, Y, d, (22, 12, 34), TUSK)
    # the hide: heavy folds, each lapping over the next
    n = 40
    for i in range(n):
        s = (i + 0.5) / n
        fold = 1 + 0.085 * (math.sin(2 * math.pi * s * 9) if 0.40 < s < 0.92 else 0.25 * math.sin(2 * math.pi * s * 15))
        m = max(10, int(37 * (1 - 0.32 * s)))
        for q in range(m):
            f = 2 * math.pi * (q + 0.5 * (i % 2)) / m
            p, o = trunk.at(s, f, 0), trunk.out(s, f)
            c = trunk.at(s, f, -1e-6)
            ax = W.unit(trunk.at(min(1, s + 0.01), f, 0) - trunk.at(max(0, s - 0.01), f, 0))
            p = p + o * 230 * (fold - 1)
            if not 486 < np.linalg.norm(p) < 1150:
                continue
            w.part = "hide"
            side = np.cross(o, ax)
            w.plate(p, W.unit(o - ax * 0.12), ax, (56, 13, 46), W.BLUE if (i * 7 + q * 3) % 31 == 0 else HIDE)
        if i % 9 == 4:
            w.sow(trunk.at(s, 0, 90), trunk.out(s, 0), W.LEDGE)
    w.part = "brow"
    for d in W.fibonacci(250):                                              # the crown of the head
        if d @ W.unit(Y * 0.62 + Z * 0.62) < -0.12:
            continue
        p = at(0, 796, -36) + (X * (d @ X) * 286 + Y * (d @ Y) * 218 + Z * (d @ Z) * 232)
        u, _ = W.tangent_pair(d)
        w.plate(p, d, u, (47, 10, 47), HIDE)


def ice(w):
    """Floes that were one sheet this morning, each tipped a little, with the water between them."""
    rm = D.Room(w)
    S = np.array([W.unit(d + 0.13 * np.array([math.sin(5 * i), math.cos(3 * i), math.sin(7 * i)])) for i, d in enumerate(W.fibonacci(64))])
    w.part = "ice"
    n = 0
    for d in W.fibonacci(6400):
        if d @ W.unit(-Y * 0.95 - Z * 0.20) < 0.36:
            continue
        c = np.sort(S @ d)[::-1]
        if c[0] - c[1] < 0.020:
            continue
        j = int(np.argmax(S @ d))
        nrm = W.unit(S[j] + 0.15 * np.array([math.sin(j * 2.1), math.cos(j * 1.3), math.sin(j * 3.7)]))
        p = d * min(1140, max(940, (1090 - 40 * (j % 3)) * (S[j] @ nrm) / max(0.3, d @ nrm)))
        if not rm.free(p, 21, 3):
            continue
        rim = c[0] - c[1] < 0.055
        w.plate(p, -nrm, W.unit(X - nrm * (X @ nrm)), (43, 26 if rim else 18, 43), W.BLUE if rim and j % 2 else ICE)
        if n % 80 == 0:
            w.sow(p - d * 28, -d, W.CLIMB)
        n += 1


def build(w):
    walrus(w)
    ice(w)
    B.first(w, "eye", "tusk", "nose", "whisker", "nail", "finger", "muzzle", "brow", "flipper", "hide")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1150).tolist(), "target": at(0, 110, 0).tolist(), "fov": 106},
    "face": {"pos": at(330, 700, 860).tolist(), "target": at(0, 730, 60).tolist(), "fov": 88},
    "neck": {"pos": at(-900, 640, -300).tolist(), "target": at(0, 420, -560).tolist(), "fov": 100},
    "ice": {"pos": at(420, -330, 980).tolist(), "target": at(-160, -480, -200).tolist(), "fov": 104},
}
FLORA = [
    {"species": "FrostFlower", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Snowflake", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Walrus", "Space"), ("Scallop", "Charge"), ("Seal", "Time"), ("Skua", "Mass"))]
HIVES = []
