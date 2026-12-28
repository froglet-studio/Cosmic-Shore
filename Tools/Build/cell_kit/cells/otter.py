"""An otter afloat on its back with the core on its belly, held in both paws like a shell it is about to open.

It has rolled itself in kelp so as not to drift, as otters do, and the long ribbons go on up all round it. The rest of the raft floats
about in twos, each two holding paws.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "otter"
SEED = 151
NAME = "The Raft"
DESCRIPTION = "A great otter floats on its back with the core held on its belly. Slide along its side between fur and light, round the paws, and out among the pairs that float holding hands."
PARTS = {"nucleus": "Pleasedonotgetup", "membrane": "Kelpforest", "cytoplasm": ("Whelk", "layers"), "sky": "Kelpbeds"}
ORIGIN = {
    "maker": "a raft of living otters, rolled in the kelp so that none drifts off while it sleeps",
    "today": "creatures of a kind keep near each other, but nothing ties one to another",
    "needs": "two creatures that hold on to each other, and a creature that rolls in a plant to stay where it is",
}
Y = W.unit(np.array([-0.18, 0.95, 0.26]))                # up, out of the water
Z = W.unit(np.array([0.55, 0.0, 0.83]) - Y * (np.array([0.55, 0.0, 0.83]) @ Y))      # from tail to head
X = np.cross(Y, Z)
FUR, PALE, KELP = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def arc(deg, r, x=0.0):
    """deg from straight ahead of the core, up over the top; -90 is under it."""
    a = math.radians(deg)
    return (Z * math.cos(a) + Y * math.sin(a)) * r + X * x


BODY = B.Body(lambda s: arc(-168 + 138 * s, 672 + 26 * math.sin(math.pi * s)),
              [(0, 86), (0.12, 168), (0.32, 286), (0.55, 272), (0.80, 236), (1, 150)],
              [(0, 78), (0.12, 140), (0.32, 176), (0.55, 172), (0.80, 160), (1, 126)])
TAIL = B.Body(lambda s: arc(-164 - 62 * s, 676 + 170 * s), [(0, 92), (0.5, 88), (0.85, 60), (1, 20)], [(0, 66), (0.5, 40), (0.85, 24), (1, 12)])
HC = arc(9, 880)                                        # the head, lifted to look at what it holds
LOOK = W.unit(Y * 0.80 - Z * 0.52)
CROWN = W.unit(Z * 0.88 + Y * 0.42 - LOOK * ((Z * 0.88 + Y * 0.42) @ LOOK))
HEAD = B.Body(lambda s: HC + LOOK * (-130 + 335 * s), [(0, 120), (0.22, 226), (0.45, 246), (0.66, 196), (0.86, 134), (1, 70)],
              [(0, 112), (0.22, 200), (0.45, 208), (0.66, 150), (0.86, 100), (1, 52)], back=CROWN)


def limb(w, pts, sizes, rows, pane, dom):
    B.Body(B.path(pts, 50), sizes).lay(w, rows, pane, dom, thick=9, stagger=0.5)


def otter(w):
    w.part = "fur"
    B.tufts(w, BODY, 38, 58, lambda s, f, i, k: PALE if abs(f) > 1.95 else (FUR), seed=1)
    w.part = "tail"
    B.tufts(w, TAIL, 15, 46, lambda s, f, i, k: W.BLUE if i % 5 == 4 else FUR, along=1, out=0.10, seed=2)
    w.part = "head"
    B.tufts(w, HEAD, 17, 42, lambda s, f, i, k: PALE if s > 0.70 or abs(f) > 1.9 else FUR, out=0.06, thick=9, seed=3)
    b = np.cross(CROWN, LOOK)
    nose = HEAD.at(0.99, 0, 0)
    for r, n in ((0, 1), (30, 6)):
        for k in range(n):
            a = k * math.tau / n
            w.plate(nose + LOOK * (14 - r * 0.2) + (b * math.cos(a) * 1.2 + CROWN * math.sin(a) * 0.8) * r * 1.25, LOOK, CROWN, (40, 16, 33), W.BLUE)
    for m in (-1, 1):
        w.part = "eye"
        p, o = HEAD.at(0.72, m * 0.66, 24), HEAD.out(0.72, m * 0.66)
        for r, n in ((9, 3), (27, 8)):
            w.ring(p + o * (10 - r * 0.2), o, r, 17, 14, n, W.BLUE, face="axis")
        w.part = "ear"
        p, o = HEAD.at(0.24, m * 1.0, 16), HEAD.out(0.24, m * 1.0)
        w.ring(p, W.unit(LOOK + o * 0.3), 42, 30, 18, 9, FUR, face="axis")
        w.part = "whisker"
        for k in range(5):
            a = HEAD.at(0.90, m * (1.0 + 0.22 * k), 6)
            g = W.unit(b * m + CROWN * (0.7 - 0.36 * k) - LOOK * 0.12)
            w.rod([a + g * 190 * t - LOOK * 34 * t * t for t in np.linspace(0, 1, 6)], 7, 7, 38, PALE, normal=LOOK)
        w.part = "arm"
        s = BODY.at(0.93, m * 1.75, -20)
        paw = W.unit(Z * 0.70 + Y * 0.34 + X * m * 0.62) * 500
        limb(w, [s, arc(-16, 690, m * 400), arc(10, 590, m * 480), paw], [(0, 82), (0.45, 64), (0.8, 52), (1, 44)], 14, 40, lambda q, f, i, k: W.BLUE if i % 5 == 4 else FUR)
        w.part = "paw"
        up = W.unit(paw)
        go = W.unit(-X * m * 0.9 + Y * 0.45 - up * (up @ (-X * m * 0.9 + Y * 0.45)))
        for k in range(5):
            a = (k - 2) * 0.30
            g = go * math.cos(a) + np.cross(up, go) * math.sin(a)
            w.rod([B.over(up, g, t, 482 + 26 * math.sin(math.pi * min(1, t / 0.36))) for t in np.linspace(0.10, 0.36, 6)], 34, 24, 30, PALE, normal=W.unit, taper=lambda t: 1.1 - 0.4 * t)
        w.part = "foot"                                  # the big webbed hind feet, sticking up out of the water
        hip = BODY.at(0.13, m * 1.7, -20)
        heel = arc(-176, 800, m * 380)
        limb(w, [hip, arc(-160, 790, m * 330), heel], [(0, 88), (0.6, 62), (1, 44)], 8, 42, FUR)
        up2 = W.unit(-Z * 0.72 + Y * 0.42 + X * m * 0.42)
        ax = W.unit(np.cross(up2, W.unit(heel)))
        toes = [W.unit(up2 * math.cos(a) + ax * math.sin(a)) for a in (-0.56, -0.28, 0, 0.28, 0.56)]
        face = np.cross(up2, ax)
        for k, g in enumerate(toes):
            L = 235 - 16 * abs(k - 2)
            w.rod([heel + g * L * t for t in np.linspace(0.08, 1, 6)], 31, 23, 38, FUR, normal=face, taper=lambda t: 1.1 - 0.3 * t)
        for a, c in zip(toes[:-1], toes[1:]):            # the web between the toes
            g = W.unit(a + c)
            for t in (70, 112, 154):
                w.plate(heel + g * t, face, g, (t * 0.27 * 0.60, 7, 37), PALE)


def kelp(w):
    """Ribbons: three laid over the otter and round it, the rest rising past it to the light, with floats and frilled blades."""
    rng = np.random.default_rng(SEED)
    w.part = "belt"
    for j, s in enumerate((0.30, 0.46, 0.62)):
        P = [BODY.at(s + 0.05 * math.sin(f * 2 + j), f, 34) for f in np.linspace(-2.45, 2.45, 36)]
        w.rod(P, 46, 11, 44, lambda i, n: W.BLUE if i % 6 == 5 else KELP, normal=lambda p, s=s: p - BODY.path(s))
    rm = D.Room(w)
    n = 0
    for k in range(70):
        a = k * W.GOLDEN
        R = 880 + 190 * ((k * 0.381) % 1)
        base = X * math.cos(a) * R + Z * math.sin(a) * R
        top = math.sqrt(max(0, 1110 ** 2 - R * R))
        if top < 260:
            continue
        ph = rng.uniform(0, math.tau)
        P = np.array([base * (1 - 0.10 * t * t) + Y * top * (2 * t - 1) + (X * math.sin(ph + 4.4 * t) + Z * math.cos(ph + 3.6 * t)) * 46 for t in np.linspace(0, 1, 34)])
        if not all(rm.free(p, 34, 30) for p in P[::2]):
            continue
        w.part = "stipe"
        w.rod(P, 27, 22, 62, KELP, normal=lambda p: p - Y * (p @ Y))
        w.part = "blade"
        C = W.resample(P, 92)
        for i in range(1, len(C) - 1):
            q = ph + i * 2.4
            g = W.unit(X * math.cos(q) + Z * math.sin(q) + Y * 0.75)
            w.add(C[i] + g * 21, W.frame(g), (17, 17, 23), W.BLUE)
            s = np.cross(g, Y)
            w.rod([C[i] + g * (36 + 128 * t) - Y * 46 * t * t + s * 9 * math.sin(6 * t) for t in np.linspace(0, 1, 5)], 42, 13, 33, KELP, normal=np.cross(s, g), taper=lambda t: 0.75 + 0.6 * math.sin(math.pi * min(1, max(0, t))) - 0.35 * t)
            if i % 4 == 2:
                w.sow(C[i] - g * 14, -g, W.LEDGE)
        rm.see()
        n += 1
        if n >= 11:
            break


def pup(w, c, up, z, b, G, team, hold):
    """A small otter on its back; `hold` is the side its arm goes out on."""
    at = lambda f, s, h: c + (z * f + b * s + up * h) * G
    t = W.TEAMS[team]
    w.part = "small otter"
    B.Body(lambda s: at(-88 + 166 * s, 0, 16 * (2 * s - 1) ** 2), [(0, 12 * G), (0.25, 31 * G), (0.6, 33 * G), (1, 22 * G)], back=up).lay(w, 7, 25 * G, lambda s, f, i, k: W.BLUE if i == 5 else t, thick=12, stagger=0.5)
    B.Body(lambda s: at(82 + 62 * s, 0, 22 + 12 * s), [(0, 20 * G), (0.4, 32 * G), (1, 16 * G)], back=up).lay(w, 3, 24 * G, t, thick=7, stagger=0.5)
    for m in (-1, 1):
        w.plate(at(100, 27 * m, 46), up, z, (14 * G, 7, 14 * G), W.BLUE)
        w.rod([at(-84, 14 * m, 20), at(-112, 27 * m, 48)], 24 * G, 11 * G, 33 * G, t, normal=z)
        w.rod([at(52, 27 * m, 16), at(50, 62 * m, 26)] if m == hold else [at(52, 26 * m, 16), at(38, 24 * m, 40), at(30, 4 * m, 46)], 15 * G, 13 * G, 25 * G, t, normal=up)
    w.rod([at(-92, 0, 14), at(-128, 0, 12), at(-164, 0, 24)], 24 * G, 12 * G, 33 * G, t, normal=up)


def raft(w):
    rng = np.random.default_rng(SEED + 1)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 160, 0.20):
        G = rng.uniform(0.95, 1.2)
        c = d * 960
        if d @ Y > 0.35 or not rm.free(c, 150 * G, 12):
            continue
        z = W.tangent_pair(d)[0]
        a = rng.uniform(0, math.tau)
        z = W.unit(z * math.cos(a) + np.cross(d, z) * math.sin(a))
        b = np.cross(-d, z)
        for m in (-1, 1):
            pup(w, c + b * m * 66 * G, -d, z, b, G, (0, 0, 1)[(n + (m > 0)) % 3], -m)
        w.sow(c - d * 50, -d, W.BASKET)
        rm.see()
        n += 1
        if n >= 14:
            break


def build(w):
    otter(w)
    kelp(w)
    raft(w)
    B.first(w, "eye", "ear", "whisker", "paw", "foot")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.LEDGE, 5, parts=("stipe",))
    B.plots(w, W.BASKET, 8, air=(640, 1050))
    B.plots(w, W.WATER, 9, air=(620, 1060))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (X * 900 + Y * 700 - Z * 420).tolist(), "target": (Z * 60 - Y * 40).tolist(), "fov": 98},
    "face": {"pos": (Y * 880 - Z * 620 + X * 300).tolist(), "target": (HC * 0.8).tolist(), "fov": 82},
    "feet": {"pos": (-Z * 900 + Y * 760 + X * 180).tolist(), "target": (Z * 60 - Y * 60).tolist(), "fov": 92},
    "side": {"pos": (X * 760 - Y * 120 - Z * 520).tolist(), "target": (Z * 500 - Y * 260).tolist(), "fov": 94},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Snowflake", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Crab", "Time"), ("Seahorse", "Time"), ("Copepod", "Time"), ("Glasscud", "Charge"), ("Ray", "Space"))]
HIVES = []
