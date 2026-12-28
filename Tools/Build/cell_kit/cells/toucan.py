"""A toucan with the core in its bill, about to toss it back.

The bill is the cell: two long shells that close round the core, one arched over it and one under, with saw teeth along the edges and a
lane between them on either side. The bird behind is two blocks of colour. Figs hang all round from the tree it is robbing.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "toucan"
SEED = 197
NAME = "The Berry"
DESCRIPTION = "A toucan holds the core in its bill like a berry. Fly the gap between the two halves of the bill, past the saw teeth and the long feathered tongue, and out among the figs."
PARTS = {"nucleus": "Pegasus", "membrane": "Rainforest", "cytoplasm": ("Canopybar", "even"), "sky": "Waders"}
ORIGIN = {
    "maker": "a living fig that wants its fruit swallowed whole, and the living bird that obliges",
    "today": "crystals are taken in passing and leave no seed",
    "needs": "fruit: a crystal that a creature carries off and drops somewhere new, where a plant comes up",
}
Y = W.unit(np.array([-0.14, 0.97, 0.20]))
Z = W.unit(np.array([0.72, 0.0, -0.70]) - Y * (np.array([0.72, 0.0, -0.70]) @ Y))      # the way the bill points
X = np.cross(Y, Z)
PLUME, BIB, BILL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def arc(deg, r, x=0.0):
    a = math.radians(deg)
    return (Z * math.cos(a) + Y * math.sin(a)) * r + X * x


def at(x, y, z):
    return X * x + Y * y + Z * z


UPPER = B.Body(lambda s: arc(150 - 156 * s, 668 + 70 * math.sin(math.pi * s) + 160 * s * s), [(0, 290), (0.3, 262), (0.6, 206), (0.85, 122), (1, 34)], [(0, 176), (0.3, 188), (0.6, 158), (0.85, 100), (1, 34)])
LOWER = B.Body(lambda s: arc(206 + 136 * s, 636 + 60 * math.sin(math.pi * s) + 150 * s * s), [(0, 262), (0.3, 232), (0.6, 176), (0.85, 98), (1, 28)], [(0, 118), (0.3, 126), (0.6, 100), (0.85, 66), (1, 24)])
HC = at(0, 190, -770)
HEAD = B.Body(lambda s: HC + Y * (-330 + 640 * s) + Z * (30 * math.sin(math.pi * s)), [(0, 260), (0.3, 340), (0.6, 336), (0.85, 230), (1, 66)], [(0, 210), (0.3, 296), (0.6, 292), (0.85, 200), (1, 56)], back=-Z)
BREAST = B.Body(B.path([at(0, -120, -800), at(0, -430, -760), at(0, -790, -560), at(0, -960, -180)], 60), [(0, 280), (0.35, 330), (0.7, 250), (1, 130)], [(0, 190), (0.35, 200), (0.7, 150), (1, 80)])


def bill(w):
    for body, up in ((UPPER, 1), (LOWER, -1)):
        def paint(s, f, i, k, up=up):
            if s > 0.86:
                return W.BLUE
            if s < 0.07:
                return W.BLUE
            if up > 0 and abs(f) < 0.62:                 # a pale blaze down the ridge
                return BIB
            return BILL
        w.part = "bill"
        body.lay(w, 34, 62, paint, thick=17, stagger=0.5, fill=0.92, skip=lambda s, f, i, k: abs(f) > 2.25 and (i + k) % 3 == 0)
        w.part = "tooth"
        n = 25
        for m in (-1, 1):
            for i in range(n):
                s = 0.07 + 0.78 * (i + 0.5) / n
                c, z, o, b = body.frame(s)
                p = body.at(s, m * 1.86, 16)
                g = W.unit(-o * 0.85 + b * m * 0.4 + z * 0.55 * -1)
                w.plate(p, W.unit(np.cross(g, z)), g, (body.length(30) * 0.78 / n * 0.80, 24, 74 * (1.1 - 0.5 * s)), BIB)
    w.part = "nostril"
    for m in (-1, 1):
        p, o = UPPER.at(0.09, m * 0.5, 14), UPPER.out(0.09, m * 0.5)
        w.ring(p, o, 26, 15, 16, 9, W.BLUE, face="axis")
    w.part = "tongue"                                    # long, thin and edged like a feather
    P = [arc(200 + 112 * t, 506 - 24 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 26)]
    w.rod(P, 30, 13, 44, PLUME, normal=lambda p: p, taper=lambda t: 1.15 - 0.6 * t)
    for i in range(3, 25):
        z = W.unit(P[i] - P[i - 1])
        for m in (-1, 1):
            g = W.unit(X * m + z * 0.8)
            L = 78 * (1.1 - i / 34)
            w.plate(P[i] + g * L * 0.72, W.unit(P[i]), g, (13, 7, L), PLUME)


def bird(w):
    w.part = "head"
    B.tufts(w, HEAD, 15, 56, lambda s, f, i, k: BIB if s < 0.42 and abs(f) > 1.0 else PLUME, along=-1, out=0.10, thick=16, seed=1,
            skip=lambda s, f, i, k: abs(f) > 2.4 and 0.25 < s < 0.75)
    w.part = "breast"
    B.tufts(w, BREAST, 19, 58, lambda s, f, i, k: PLUME if abs(f) < 1.5 or s > 0.55 else BILL if s > 0.44 else BIB, along=1, out=0.12, thick=16, seed=2)
    for m in (-1, 1):
        w.part = "eye"                                   # bare bright skin round a dark eye
        p, o = HEAD.at(0.64, m * 1.66, 18), HEAD.out(0.64, m * 1.66)
        for r, wide, n, dom, h in ((22, 46, 7, W.BLUE, 34), (62, 30, 14, BIB, 26), (100, 44, 20, BILL, 12), (142, 34, 27, W.BLUE, -6)):
            w.ring(p + o * h, o, r, wide, 16, n, dom, face="axis")
        w.part = "wing"                                  # folded, in three tiers
        for tier, (n, L, s0) in enumerate(((7, 190, 0.05), (8, 270, 0.20), (8, 380, 0.34))):
            for k in range(n):
                f = m * (0.40 + 1.0 * k / (n - 1))
                r = BREAST.at(s0, f, 34 - 8 * tier)
                z = BREAST.frame(s0)[1]
                P = []
                for t in np.linspace(0, 1, 7):
                    q = r + z * L * t + BREAST.out(s0, f) * 16 * math.sin(math.pi * t)
                    d = np.linalg.norm(q)
                    P.append(q if d < 1130 else q * 1130 / d)
                w.rod(P, 58, 10, 44, W.BLUE if tier == 2 and k % 2 else PLUME, normal=BREAST.out(s0, f), taper=lambda t: 0.8 + 0.35 * math.sin(math.pi * min(1, max(0, t))))
        w.part = "foot"                                  # two toes in front, two behind, round the perch
        hip = BREAST.at(0.74, m * 1.9, -10)
        a = at(m * 150, -790, 90)
        w.rod([hip + (a - hip) * t for t in np.linspace(0, 1, 5)], 44, 40, 42, W.BLUE, normal=Z)
        for k, (dx, dz) in enumerate(((-34, 1), (34, 1), (-34, -1), (34, -1))):
            Q = [a + X * dx * (0.4 + t) + Z * dz * 100 * math.sin(2.5 * t) - Y * (104 * (1 - math.cos(2.5 * t))) * 0.6 + Y * 6 for t in np.linspace(0, 1, 6)]
            w.rod(Q, 32, 27, 34, BILL, normal=X)
    w.part = "tail"
    for k in range(7):
        q = (k - 3) / 3
        P = []
        for t in np.linspace(0, 1, 9):
            p = at(q * 70, -985, -170) + (Z * 0.98 + X * q * 0.30 + Y * 0.06) * 520 * t
            d = np.linalg.norm(p)
            P.append(p if d < 1135 else p * 1135 / d)
        w.rod(P, 74, 13, 56, W.BLUE if k % 2 else PLUME, normal=Y, taper=lambda t: 0.8 + 0.4 * t)


def fig_tree(w):
    rng = np.random.default_rng(SEED)
    w.part = "perch"
    B.Body(B.path([at(-880, -560, 300), at(-420, -880, 130), at(0, -900, 60), at(420, -880, 60), at(900, -520, 200)], 60), lambda s: 74 - 26 * abs(2 * s - 1)).lay(
        w, 28, 44, lambda s, f, i, k: W.BLUE if (i * 5 + k) % 9 == 0 else PLUME, thick=13, stagger=0.5)
    view = W.unit(X * 1.0 + Z * 0.45)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 260, 0.2):                   # great paddle leaves on long stalks from the wall
        if n >= 26 or d @ view > 0.20:
            continue
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        g = W.unit((u * math.cos(a) + v * math.sin(a)) - d * 0.55)
        L = rng.uniform(260, 380)
        mid = d * 1090 + g * (90 + L * 0.5)
        if np.linalg.norm(mid) < 620 or W.unit(d * 1090 + g * (100 + L)) @ view > 0.30 or not all(rm.free(d * 1090 + g * q, 78, 8) for q in (110, 110 + L * 0.5, 100 + L)):
            continue
        nrm = W.unit(-d - g * (-d @ g))
        s = np.cross(g, nrm)
        w.part = "leaf"
        P = [d * 1120 + g * q - nrm * 60 * (q / (100 + L)) ** 2 for q in np.linspace(0, 100 + L, 12)]
        w.rod(P, 17, 15, 44, W.BLUE, normal=nrm)
        dom = PLUME if n % 3 else BIB
        for i in range(3, 12):
            t = (i - 3) / 8
            half = L * 0.30 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.8
            for m in (-1, 1):
                q = W.unit(s * m + g * 0.42)
                w.plate(P[i] + q * (half * 0.52 + 5) - nrm * half * 0.10, W.unit(nrm + s * m * 0.28), q, (L / 9 * 0.92, 9, half * 0.94), dom)
        if n % 3 == 0:
            w.sow(P[6] + nrm * 16, nrm, W.LEDGE)
        rm.see()
        n += 1
    n = 0
    for d in D.scatter(rng, 260, 0.16):                  # and the figs, in twos and threes
        c = d * rng.uniform(900, 1030)
        if n >= 26 or d @ view > 0.42 or not rm.free(c, 96, 12):
            continue
        u, v = W.tangent_pair(d)
        w.part = "fig"
        for q in range(2 + n % 2):
            a = q * math.tau / 3 + n
            o = u * math.cos(a) + v * math.sin(a)
            R = rng.uniform(34, 46)
            p = c + o * 52
            stalk = [d * (np.linalg.norm(c) + 90), p + d * R * 1.5]
            w.rod(stalk, 11, 11, 40, W.BLUE, normal=u)
            f = B.Body(lambda s: p + d * R * (1.5 - 2.6 * s), [(0, R * 0.22), (0.35, R * 0.62), (0.7, R), (0.92, R * 0.66), (1, R * 0.3)], back=u)
            f.lay(w, 5, R * 0.72, BIB if n % 3 else BILL, thick=9, stagger=0.5)
        if n % 5 == 0:
            w.sow(c - d * 90, -d, W.BASKET)
        rm.see()
        n += 1


def build(w):
    bill(w)
    bird(w)
    fig_tree(w)
    B.first(w, "eye", "tooth", "foot")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    B.plots(w, W.LEDGE, 5, air=(640, 1080))
    B.plots(w, W.WATER, 9, air=(540, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (X * 1160 + Z * 160 + Y * 120).tolist(), "target": (-Z * 130 - Y * 30).tolist(), "fov": 106},
    "gape": {"pos": (Z * 1150 + X * 260 - Y * 60).tolist(), "target": (-Z * 100).tolist(), "fov": 92},
    "bird": {"pos": (X * 940 - Z * 260 + Y * 420).tolist(), "target": (HC * 0.7).tolist(), "fov": 98},
    "under": {"pos": (X * 520 + Z * 820 - Y * 660).tolist(), "target": (Y * 60 - Z * 160).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Time"), ("Toucan", "Space"), ("TreeFrog", "Time"), ("Hummingbird", "Charge"), ("LeafInsect", "Mass"), ("Butterfly", "Space"))]
HIVES = []
