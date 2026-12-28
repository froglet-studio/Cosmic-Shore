"""A fighting fish flaring at its own reflection, with the core between the two of them.

Every fin is open as far as it goes. The rays leave the back, the tail and the belly in one unbroken fan, fold in and out like a
curtain, and end in a comb. Across the glass the same fish does exactly the same, in another colour.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "betta"
SEED = 257
NAME = "The Rival"
DESCRIPTION = "A fighting fish has met its own reflection. Weave along the folds of the great fins, burst through the ripples where the glass is, and come out on the other side, where everything is the same and the other way round."
PARTS = {"nucleus": "Afteryou", "membrane": "Fishofthedayagain", "cytoplasm": ("Reef", "layers"), "sky": "Rightout"}
ORIGIN = {
    "maker": "a living fighting fish, and still water that shows it itself",
    "today": "a creature sees prey, danger and its own kind, and never itself",
    "needs": "a mirror: a surface that answers a creature or a vessel with its own moves, the other way round",
}
Y = W.unit(np.array([0.14, 0.98, 0.10]))
Z = W.unit(np.array([0.30, -0.10, 0.95]) - Y * (np.array([0.30, -0.10, 0.95]) @ Y))      # towards the first look
X = np.cross(Y, Z)
SKIN = W.TEAMS[0]
FINS = {1: W.TEAMS[1], -1: W.TEAMS[2]}
RAYS = 96


def fish(w, m):
    e = X * m                                                              # from the glass outward: he faces the glass
    fin = FINS[m]
    spine = B.path([e * 482 - Y * 10, e * 560 + Y * 16, e * 680 + Y * 18, e * 800 + Y * 2, e * 880], 60)
    body = B.Body(spine, [(0, 16), (0.12, 40), (0.35, 60), (0.7, 40), (1, 18)], [(0, 20), (0.12, 58), (0.35, 104), (0.7, 84), (1, 46)], back=Y)
    w.part = "scale"
    body.lay(w, 19, 27, lambda s, f, i, k: W.BLUE if (i + k) % 7 == 0 and s > 0.3 else SKIN, thick=9, stagger=0.5, fill=0.9)

    def root(u):
        """Along the outline of the fish: u from -1 (behind the chin) by 0 (the end of the tail) to 1 (behind the head)."""
        side = 1 if u > 0 else -1
        a = abs(u)
        if a < 0.34:                                                       # the tail root, a short upright line
            return e * 896 + Y * side * 46 * a / 0.34
        s = 1 - (a - 0.34) / 0.66 * 0.70
        c = spine(s)
        return c + Y * side * (body.tall(s) + 10)

    def ray(u, k):
        side = 1 if u >= 0 else -1
        a = abs(u)
        ang = 1.42 * a ** 0.80 * side                                      # where on the wall its end lies
        far = 1128 - (60 if k % 3 else 0) - 60 * math.exp(-((a - 0.36) / 0.05) ** 2)
        tip = (e * math.cos(ang) + Y * math.sin(ang)) * far
        p = root(u)
        way = W.unit(e * (0.9 - 0.75 * a) + Y * side * a * 1.1)
        mid = p + way * 0.42 * np.linalg.norm(tip - p)
        C = B.bezier([p, mid, tip * 0.93 + e * 40, tip], 17)
        out = []
        for i, q in enumerate(C):
            t = i / 16
            fold = 150 * t ** 1.3 * math.sin(u * 15.0 + 1.1 * t) + 46 * t * math.sin(u * 37 + 2)
            q = q + Z * fold
            r = np.linalg.norm(q)
            out.append(q * (min(1140, max(452, r)) / r))
        return np.array(out)

    R = [ray(-1 + 2 * (k + 0.5) / RAYS, k) for k in range(RAYS)]
    for k in range(RAYS - 1):
        a, b = R[k], R[k + 1]
        w.part = "fin"
        last = 16 if k % 3 == 0 else 14
        i = 0
        while i < last:
            j = i + 1
            q = (a[i] + a[j] + b[i] + b[j]) / 4
            along = (a[j] + b[j] - a[i] - b[i]) / 2
            across = (b[i] + b[j] - a[i] - a[j]) / 2
            L = np.linalg.norm(along)
            g = along / L
            across = across - g * (across @ g)
            wide = np.linalg.norm(across)
            if wide > 10 and L > 12:
                t = (i + 0.5) / 16
                dom = W.BLUE if k % 4 == 0 and t > 0.2 else SKIN if t > 0.86 else fin
                w.plate(q, np.cross(across, along), g, (min(46, wide * 0.86), 5, L * 0.90), dom)
            i += 1
    for s in (-1, 1):
        w.part = "eye"
        p, o = body.at(0.125, s * math.pi / 2 * 0.86, 5), body.out(0.125, s * math.pi / 2)
        w.ring(p + o * 6, o, 13, 17, 12, 7, W.BLUE, face="axis")
        w.ring(p, o, 31, 14, 12, 12, fin, face="axis")
        w.part = "gill"                                                    # the covers thrown open, and the dark beard behind them
        c = spine(0.30)
        for r, n, d in ((104, 7, fin), (150, 9, SKIN), (194, 11, fin)):
            for k in range(n):
                a = (k + 0.5) / n * math.pi * 1.1 - math.pi * 0.55
                o2 = Z * s * math.cos(a) - Y * math.sin(a)
                g = W.unit(o2 + e * 0.45)
                w.plate(c + g * r + Z * s * 18, W.unit(e - g * (e @ g)), g, (r * math.pi * 1.1 / n * 0.84, 7, 38), d)
        w.part = "pectoral"                                                # rowing, to stay where it is
        c = body.at(0.46, s * 1.7, 8)
        for k in range(9):
            a = (k - 4) * 0.17
            g = W.unit(Z * s * math.cos(a) + Y * math.sin(a) + e * 0.55)
            w.rod([c + g * L_ + e * 40 * (L_ / 230) ** 2 for L_ in np.linspace(46, 250, 5)], 27, 5, 40, SKIN if k % 2 else W.BLUE, normal=e, taper=lambda t: 0.35 + 0.7 * t)
        w.part = "streamer"                                                # the two long feelers under the chin
        c = body.at(0.30, math.pi - s * 0.4, 8)
        P = B.bezier([c, c - Y * 160 + Z * s * 70, c - Y * 300 + Z * s * 220 + e * 60, c - Y * 420 + Z * s * 200 - e * 60, c - Y * 560 + Z * s * 330 + e * 30], 15)
        w.rod([p if np.linalg.norm(p) < 1110 else W.unit(p) * 1110 for p in P], 25, 7, 40, fin, normal=e, taper=lambda t: 1.2 - 0.8 * t)
    for s in (0.42, 0.62):
        w.sow(body.at(s, math.pi / 2, 10), Z, W.CLIMB)


def glass(w):
    """The still surface between them, seen only by its rings."""
    w.part = "ripple"
    for j, r in enumerate((540, 612, 694, 786, 888, 1000, 1112)):
        n = int(math.tau * r / 62)
        for k in range(n):
            if (k + 2 * j) % 9 in (3, 4) :
                continue
            a = (k + 0.5) / n * math.tau
            o = Z * math.cos(a) + Y * math.sin(a)
            if abs(o @ Z) < 0.16 or o @ Z > 0.62:
                continue
            w.plate(o * r, X, np.cross(X, o), (13 + 1.2 * j, 9, 52), W.BLUE if (k // 9) % 3 else SKIN)


def nest(w):
    """The raft of bubbles it is guarding, at the top."""
    w.part = "bubble"
    rm = D.Room(w)
    n = 0
    for i, d in enumerate(W.fibonacci(420)):
        if d @ Y < 0.80 or n > 30:
            continue
        r = 1070 - 70 * ((i * 0.618) % 1)
        size = 34 + 22 * ((i * 0.38) % 1)
        if not rm.free(d * r, size, 8):
            continue
        u, v = W.tangent_pair(d)
        w.ring(d * r, u, size, 15, 8, 9, SKIN if n % 3 else W.BLUE)
        w.ring(d * r, v, size * 0.78, 13, 8, 7, SKIN)
        rm.see()
        if n % 4 == 0:
            w.sow(d * (r - size - 12), -d, W.LEDGE)
        n += 1


def build(w):
    for m in (-1, 1):
        fish(w, m)
    glass(w)
    nest(w)
    B.first(w, "eye", "scale", "gill", "streamer", "pectoral")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.LEDGE, 5, air=(600, 1080))
    B.plots(w, W.BASKET, 6, air=(560, 1050))
    B.plots(w, W.WATER, 9, air=(560, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1160 + Y * 60).tolist(), "target": [0, 0, 0], "fov": 92},
    "side": {"pos": (Z * 880 + X * 700 + Y * 200).tolist(), "target": (X * 200).tolist(), "fov": 104},
    "glass": {"pos": (Z * 1060 - X * 330 + Y * 280).tolist(), "target": (Y * 60 + X * 240).tolist(), "fov": 96},
    "fold": {"pos": (X * 620 + Y * 720 + Z * 520).tolist(), "target": (X * 780 - Y * 100 - Z * 60).tolist(), "fov": 96},
}
FLORA = [
    {"species": "TubeWorm", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "GiantKelp", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koi", "Charge"), ("Koi", "Space"), ("Minnow", "Time"), ("WaterStrider", "Mass"))]
HIVES = []
