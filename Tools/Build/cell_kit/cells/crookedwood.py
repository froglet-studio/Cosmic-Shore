"""The Crooked Wood: four hundred pines in Poland, every one bent at the knee the same way, and nobody will say why.

They leave the ground sideways, all to the north, swing round in a quarter circle and then go up as straight as any
mast. The guess is that somebody bent them young to make ribs for ships, and then a war came, and nobody returned for
them. One tree in the middle is perfectly straight.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "crookedwood"
SEED = 823
NAME = "The Crooked Wood"
DESCRIPTION = "Every pine in this wood leaves the ground sideways, the same way as all the rest, and then goes straight up. Nobody knows who bent them. Run the wood low, under the knees, and count them, for one tree is straight."
ORIGIN = {
    "maker": "living pines, and somebody who bent them young and never came back",
    "today": "a plant stands straight up from the ground it was given",
    "needs": "a sapling that keeps the bend a pilot's wake gave it, for the rest of its life",
}
N = 38
NORTH = W.unit(np.array([0.34, 0.90, -0.28]))


def build(w):
    feet = [d for d in T.spread(N, 823, jitter=0.35)]
    straight = max(range(N), key=lambda i: 1 - abs(float(feet[i] @ NORTH)))
    for i, d in enumerate(feet):
        side = W.unit(np.cross(NORTH, d))                       # all of them the same way round the world
        dom = W.TEAMS[i % 3]
        green = T.after(dom)
        K = 0 if i == straight else 172 + 26 * math.sin(i * 1.7)
        H = 660 + 45 * math.sin(i * 2.9)
        s2 = np.cross(d, side)

        def path(t, d=d, side=side, K=K, H=H, s2=s2, i=i):      # t 0..1: a quarter turn, then a mast
            if K == 0:
                return d * (T.FLOOR + 4 + H * t)
            if t < 0.34:
                q = t / 0.34 * math.pi / 2
                p = d * (T.FLOOR + 30) + side * K * math.sin(q) + d * K * 0.92 * (1 - math.cos(q))
            else:
                q = (t - 0.34) / 0.66
                u = W.unit(d * (T.FLOOR + 30 + K * 0.92) + side * K)
                p = d * (T.FLOOR + 30 + K * 0.92) + side * K + (d * 0.75 + u * 0.25) * (H - K) * q - side * 22 * math.sin(math.pi * q)
            return p + s2 * 6 * math.sin(7 * t + i)
        pts = [path(t) for t in np.linspace(0, 1, 40)]
        r = lambda t: 27 - 16 * t + 6 * math.exp(-((t - 0.17) / 0.12) ** 2)
        w.part = "trunk"
        T.stem(w, pts, r, 6, 36, dom, thick=9, stagger=0.5, furrow=0.0)
        w.part = "root"
        for j in range(5):
            o = W.unit(-side * 0.7 + T.round_about(d, j * math.tau / 5 + i))
            a = T.ground(d, o, 16, 26)
            b = T.ground(d, o, 95 + 20 * math.sin(j + i), 16)
            w.rod([a + (b - a) * t for t in (0.1, 0.5, 0.95)], 15, 10, 36, dom, normal=W.unit, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "bough"
        for j in range(9):                                      # thin tops: boughs only near the light, turned up at the ends
            t = 0.70 + 0.30 * j / 8
            p = path(t)
            u = W.unit(p)
            o = T.round_about(u, j * W.GOLDEN + i)
            L = 118 * (1.15 - 0.75 * (t - 0.70) / 0.30)
            e = lambda q: p + o * L * q + u * L * (0.55 * q * q - 0.12 * q)
            if np.linalg.norm(e(1)) > 1120:
                continue
            w.part = "bough"
            w.rod([e(q) for q in np.linspace(0.12, 1, 4)], 8, 8, 32, dom, normal=u, taper=lambda t: 1.2 - 0.5 * t)
            w.part = "needle"
            for z, q in enumerate((0.55, 0.80, 1.0)):
                g = W.unit(e(q) - e(q - 0.1))
                for m in range(4):
                    h = W.unit(T.round_about(g, m * math.pi / 2 + z + j) * 0.95 + g * 0.55 + u * 0.25)
                    w.plate(e(q) + h * 20, np.cross(h, g), h, (17, 4, 38), green)
        for j in range(2):                                      # short snags, where boughs were
            t = 0.46 + 0.10 * j
            p = path(t)
            o = T.round_about(W.unit(p), j * 2.6 + i)
            w.add(p + o * (r(t) + 11), W.frame(o, W.unit(p)), (7, 7, 26), dom)
        b = T.ground(d, -side, 74, 2)
        w.sow(b, b, W.BED)
        b = T.ground(d, side + s2 * 0.4, 112, 2)
        w.sow(b, b, W.BED)
        if i % 4 == 0:
            p = path(0.20)
            w.sow(p + W.unit(p) * 40, W.unit(p), W.LEDGE)
    # a floor of moss in low swells, combed the way the trees went
    w.part = "moss"
    for k, d in enumerate(W.fibonacci(620)):
        s = np.cross(NORTH, d)
        if np.linalg.norm(s) < 0.2 or max(float(d @ f) for f in feet) > 0.997:
            continue
        lift = 21 + 12 * max(0, math.sin(9 * float(d @ NORTH) + 3 * math.sin(4 * float(d @ T.round_about(NORTH, 0)))))
        w.plate(d * (T.FLOOR + lift), d, s, (30, 6, 44), W.TEAMS[int(3 * (0.5 + 0.499 * math.sin(3.1 * float(d @ NORTH) + 2 * float(d[0]))))])
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell; a pine's bark is dark at the foot and orange above
    detail.paint(w, trunk=lambda c, _i: W.TEAMS[2] if (c @ c) ** 0.5 > 740 else W.TEAMS[1], needle=W.TEAMS[0], bough=W.TEAMS[2], root=W.TEAMS[2], moss=W.TEAMS[0])


_f = T.spread(N, 823, jitter=0.35)
_i = max(range(N), key=lambda i: 1 - abs(float(_f[i] @ NORTH)))
D0 = _f[_i]
S0 = W.unit(np.cross(NORTH, D0))
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "knees": {"pos": (D0 * 500 - NORTH * 470).tolist(), "target": (D0 * 560).tolist(), "fov": 92},
    "low": {"pos": (W.unit(D0 - S0 * 0.62 + NORTH * 0.10) * 640).tolist(), "target": (W.unit(D0 + S0 * 0.10) * 560).tolist(), "fov": 98},
    "masts": {"pos": (D0 * 780 - S0 * 420 + NORTH * 60).tolist(), "target": (D0 * 740).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Firs", "membrane": "Moons", "cytoplasm": ("Pinewood", "layers"), "sky": "Everythingup"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 14, "cap": 21, "sites": W.BED, "scale": 1.0},
    {"species": "FallFern", "element": "Space", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Morel", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Charge", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Stag", "Charge"), ("Wolf", "Mass"), ("Owl", "Time"), ("Hare", "Space"), ("Raccoon", "Charge"), ("Beetle", "Mass"))]
HIVES = [("Bee Hive", "Space")]
