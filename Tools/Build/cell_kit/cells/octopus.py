"""An octopus going for a walk with its house. The house is half a coconut, and it is sitting on the core to keep the lid down.

It found the shell in two pieces and saw at once what they were for.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "octopus"
SEED = 659
NAME = "It Is Moving House"
DESCRIPTION = "An octopus is walking across the sea bed on the tips of two arms, with half a coconut held under it and the core inside for furniture. The other half of the coconut is on its head. Fly along an arm with the suckers beside you, under the bowl, and up between its eyes."
PARTS = {"nucleus": "Krakenship", "membrane": "Seaserpent", "cytoplasm": ("Eelgrass", "layers"), "sky": "Fancorals"}
ORIGIN = {
    "maker": "a living octopus and a coconut that had finished with its coconut",
    "today": "nothing in the cell picks anything up",
    "needs": "hands: a creature that gathers hard things other creatures have left, fits them together, and gets inside when it is worried",
}
Y = W.unit(np.array([0.06, 0.96, 0.26]))
Z = W.unit(np.array([0.92, 0.0, 0.40]) - Y * (np.array([0.92, 0.0, 0.40]) @ Y))
X = np.cross(Y, Z)
SEA, OCTO, NUT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def cup(w, up, r, lo, hi, name):
    """Half a coconut: hairy outside, with a white lining."""
    a, b = W.tangent_pair(up)
    for layer, (rr, dom, pane) in enumerate(((r, NUT, 56), (r - 40, W.BLUE, 62))):
        rows = int((hi - lo) * rr / pane)
        for i in range(rows):
            t = lo + (hi - lo) * (i + 0.5) / rows
            n = max(4, int(2 * math.pi * rr * math.sin(t) / pane))
            for j in range(n):
                f = 2 * math.pi * (j + 0.5 * (i % 2)) / n
                d = up * math.cos(t) + (a * math.cos(f) + b * math.sin(f)) * math.sin(t)
                along = -up * math.sin(t) + (a * math.cos(f) + b * math.sin(f)) * math.cos(t)
                w.part = name if layer == 0 else "lining"
                w.plate(d * (rr + (9 * math.sin(j * 2.7 + i) if layer == 0 else 0)), W.unit(d + np.cross(d, along) * (0.12 * math.sin(i + j) if layer == 0 else 0)), along,
                        (2 * math.pi * rr * math.sin(t) / n * 0.86, 20 if layer == 0 else 12, (hi - lo) * rr / rows * 0.88), dom)


def octopus(w):
    c = at(0, 800, -90)
    bag = B.Body(B.path(B.bezier([at(0, 590, 60), at(30, 800, 40), at(90, 960, -130), at(150, 900, -330)], 30), 24), [(0, 200), (0.35, 178), (0.7, 214), (1, 90)], [(0, 170), (0.35, 160), (0.7, 180), (1, 70)], back=Z)
    skin(w, bag, 17, 44, 18, lambda s, f, i, q: ("bag", W.BLUE if math.sin(i * 1.7 + 2 * math.sin(q * 1.1)) > 0.80 else OCTO))
    for m in (-1, 1):
        e = at(m * 176, 715, 215)
        o = W.unit(X * m * 0.5 + Z * 0.9 + Y * 0.1)
        w.part = "eye"
        w.plate(e + o * 62, o, X, (32, 16, 92), W.BLUE)                     # a slot, always level
        w.ring(e + o * 44, o, 74, 36, 22, 13, SEA, face="axis")
        w.part = "socket"
        ball(w, e, (np.cross(Y, o), Y, o), (108, 100, 60), 60, (36, 16, 36), OCTO, lambda d: d[2] < 0.55)
    w.part = "funnel"
    for j in range(4):
        w.ring(at(0, 596 - 6 * j, 250 + 38 * j), W.unit(Z - Y * 0.2), 40 + 5 * j, 36, 14, 8, SEA if j == 3 else OCTO)
    # eight arms: two to walk on, four to hold the bowl, two to balance with
    kinds = ((0.60, "walk"), (2.0, "hold"), (1.32, "wave"), (2.8, "hold"), (-0.60, "walk"), (-2.0, "hold"), (-1.32, "wave"), (-2.8, "hold"))
    for k, (f, kind) in enumerate(kinds):
        d = X * math.sin(f) + Z * math.cos(f)
        t = np.cross(Y, d) * (1 if f > 0 else -1)
        if kind == "walk":
            P = [d * 170 + Y * 600, d * 700 + Y * 470, d * 860 - Y * 180 + t * 120, d * 700 - Y * 640 + t * 160, d * 560 - Y * 930 + t * 60, d * 760 - Y * 940 - t * 120]
        elif kind == "hold":
            P = [d * 170 + Y * 600, d * 640 + Y * 460, d * 770 - Y * 40, d * 640 - Y * 480 + t * 90, d * 330 - Y * 730 + t * 190, d * 60 - Y * 760 + t * 330]
        else:
            P = [d * 170 + Y * 600, d * 620 + Y * 600, d * 900 + Y * 330, d * 1010 + Y * 80 + t * 150, d * 900 + Y * 240 + t * 420, d * 800 + Y * 440 + t * 300]
        P = [hold(p, 590, 1070) for p in B.bezier(P, 60)]
        arm = B.Body(B.path(P, 50), [(0, 92), (0.3, 70), (0.7, 40), (1, 13)], [(0, 80), (0.3, 62), (0.7, 36), (1, 12)], back=Z)
        def look(s, f_, i, q):
            return ("arm", W.BLUE if i % 9 == 4 and abs(f_) < 1.6 else OCTO)
        skin(w, arm, 34, 40, 17, look)
        for j in range(17):                                                # suckers, on the side toward the bowl
            s = 0.10 + 0.84 * j / 16
            p, z, u_, b_ = arm.frame(s)
            o = -W.unit(p - z * (p @ z)) if kind != "wave" else W.unit(np.cross(z, t))
            r = 26 * (1.1 - 0.75 * s)
            q = p + o * (max(arm.wide(s), arm.tall(s)) + 14)
            if 476 < np.linalg.norm(q) < 1130:
                w.part = "sucker"
                w.ring(q, o, r, 17, 14, 6, SEA, face="axis")


def floor(w):
    """Footprints, if that is what they are."""
    st = 58.0
    for i in range(-17, 18):
        for j in range(-17, 18):
            x, z = (i + 0.5 * (j % 2)) * st, j * st
            r = math.hypot(x, z)
            y = -985 + 0.00030 * r * r + 14 * math.sin(0.017 * (x + 0.6 * z) + math.sin(0.007 * z))
            p = at(x, y, z)
            if np.linalg.norm(p) < 1140 and np.linalg.norm(p) > 900:
                w.part = "sand"
                w.plate(p, Y, X, (50, 15, 48), SEA if (2 * i + j) % 7 else W.BLUE)


def build(w):
    octopus(w)
    cup(w, -Y, 570, 0.10, 1.38, "bowl")
    cup(w, W.unit(Y * 0.86 - Z * 0.50 + X * 0.14), 1075, 0.05, 0.50, "hat")
    floor(w)
    B.first(w, "eye", "socket", "funnel", "arm", "bag", "sucker", "hat", "bowl", "lining", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1165).tolist(), "target": at(0, 20, 0).tolist(), "fov": 110},
    "face": {"pos": at(-120, 700, 1040).tolist(), "target": at(0, 700, 160).tolist(), "fov": 88},
    "arm": {"pos": at(900, 60, 640).tolist(), "target": at(260, 60, 300).tolist(), "fov": 100},
    "under": {"pos": at(-420, -760, 700).tolist(), "target": at(80, -380, 0).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Octopus", "Mass"), ("Crab", "Charge"), ("Brittlestar", "Time"), ("Scallop", "Space"))]
HIVES = []
