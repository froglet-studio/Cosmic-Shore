"""A forest that turned to stone, fell over, and broke: drums of trunk on a desert floor, and jewels where the wood was.

Water carried the glass in a grain at a time until there was no wood left, only its shape. Rings, bark and knots are all
still there. The weight of the ground snapped the logs clean across, as neatly as a saw, and the hollow hearts filled up
with crystal. A few still stand, on stalks of clay they protect from the rain.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "stoneforest"
SEED = 701
NAME = "Stone Forest"
DESCRIPTION = "Tree trunks turned to stone and snapped into drums, lying in rows where they fell. Some are lined with crystal and some are clean tunnels. Run a broken log from end to end, drum after drum."
ORIGIN = {
    "maker": "a drowned forest, and two hundred million years of water with glass in it",
    "today": "what dies is gone; nothing is replaced by something better",
    "needs": "dead trunks that turn slowly to crystal from the inside, richest where they have lain longest",
}
N = 13


def drum(w, a, b, R, bark, wood, heart, k, kind):
    """One length of log from a to b: bark staves, rings on the cut faces, and crystal or a tunnel within."""
    g = W.unit(b - a)
    L = np.linalg.norm(b - a)
    x, y = W.tangent_pair(g)
    n = 14
    wob = lambda q: 1 + 0.05 * math.sin(3 * q + k) + 0.03 * math.sin(5 * q)
    w.part = "bark"
    rows = max(1, int(round(L / 40)))
    for r in range(rows):
        for i in range(n):
            q = (i + 0.5 * (r % 2)) * math.tau / n
            o = x * math.cos(q) + y * math.sin(q)
            w.plate(a + g * L * (r + 0.5) / rows + o * R * wob(q), o, g, (R * wob(q) * math.tau / n * (0.90 if i % 2 else 0.80), 13 if i % 2 else 8, L / rows * 0.93), bark)
    for end, q0 in ((a, -1), (b, 1)):
        c = end + g * q0 * -4
        for z, f in enumerate((0.80, 0.60) if kind else (0.80,)):
            m = 16 if z == 0 else 12
            w.part = "ring"
            for i in range(m):
                q = (i + 0.5 * z) * math.tau / m
                o = x * math.cos(q) + y * math.sin(q)
                w.plate(c + o * R * f * wob(q), g, np.cross(g, o), (R * 0.165, 9, R * f * math.tau / m * 0.90), wood if (i * 5 + k) % 11 else W.BLUE)
    if kind == 2:                                               # a hollow heart full of crystals, all pointing in
        w.part = "crystal"
        for z in range(int(L / 21)):
            for v in range(5):
                q = z * 1.1 + v * math.tau / 5
                o = x * math.cos(q) + y * math.sin(q)
                l = R * (0.30 + 0.14 * math.sin(z * 2.3 + v * 1.7 + k))
                p = a + g * (14 + z * 21) + o * (R * 0.74 - l / 2)
                h = W.unit(-o + g * 0.35 * math.sin(z + v))
                w.add(p, W.frame(h, g), (12, 12, l), heart)
                w.add(p + h * (l / 2 + 6), W.frame(h, W.unit(g + np.cross(h, g))), (7, 7, 9), heart)


def build(w):
    feet = T.spread(N, 701, jitter=0.35)
    k = 0
    for i, d in enumerate(feet):
        bark = W.TEAMS[i % 3]
        wood, heart = T.after(bark), T.after(bark, 2)
        go = T.round_about(d, i * 2.4)
        s = np.cross(d, go)
        R0 = 74 + 13 * math.sin(i * 1.9)
        if i % 4 == 3:                                          # one still up: drums stacked on a stalk of clay
            h = T.FLOOR + 8
            w.part = "clay"
            T.stem(w, [d * (h + t) for t in (0, 60, 120, 176)], lambda t: 62 - 58 * t + 34 * t * t, 8, 30, heart, thick=12, stagger=0.5)
            h += 186
            for j in range(4):
                l = 104 + 20 * math.sin(j * 2 + i)
                o = T.round_about(d, j * 2.1 + i) * (6 + 5 * j)
                drum(w, d * h + o, d * (h + l) + o, 92 - 9 * j, bark, wood, heart, k, (1, 2, 0, 1)[(j + i) % 4])
                h += l + 15
                k += 1
            for z in range(3):
                b = T.ground(d, T.round_about(d, z * math.tau / 3 + i), 170, 2)
                w.sow(b, b, W.BED)
            continue
        t = 0.0
        for j in range(7):                                      # a fallen log: drums in a row round the core, gaps between, some rolled aside
            l = (120, 84, 150, 66, 128, 96, 110)[(j + i) % 7]
            R = R0 * (1.12 - 0.085 * j)
            r = T.FLOOR + R + 20 + 0.02 * l * l / 8
            a0, a1 = t / r, (t + l) / r
            roll = (0, 0.02, -0.03, 0.20, 0.0, -0.16, 0.05)[(j * 3 + i) % 7]
            q = lambda a, roll=roll, r=r: (d * math.cos(a) + go * math.sin(a) + s * roll) / math.sqrt(1 + roll * roll) * r
            pa, pb = q(a0), q(a1)
            if (j + i) % 5 == 3:                                # skewed
                m = (pa + pb) / 2
                v = W.unit(W.unit(pb - pa) + s * 0.8 * (1 if j % 2 else -1))
                v = W.unit(v - W.unit(m) * (v @ W.unit(m)))
                pa, pb = m - v * l / 2, m + v * l / 2
            if all(np.linalg.norm(pa) * math.acos(np.clip(W.unit((pa + pb) / 2) @ f, -1, 1)) > 170 for z, f in enumerate(feet) if z != i):
                drum(w, pa, pb, R, bark, wood, heart, k, (2, 0, 1, 2, 0)[(k + i) % 5])
                m = W.unit(pa + pb)
                if j % 3 == 1:
                    b = T.ground(m, np.cross(m, W.unit(pb - pa)), R + 62, 2)
                    w.sow(b, b, W.BED)
            k += 1
            t += l + 20 + 12 * (j % 3)
        rng = np.random.default_rng(40 + i)
        w.part = "chip"
        for z in range(16):                                     # chips round about
            o = W.unit(go * rng.normal() + s * rng.normal())
            p = T.ground(d, o, 130 + 90 * rng.random(), 14)
            w.add(p, W.frame(T.round_about(d, z), W.unit(d + o * 0.5)), (15, 11, 24), (wood, heart, bark)[z % 3])
    # far overhead: the same forest, still buried, sticking out of the roof
    for j, c in enumerate(T.spread(26, 702, jitter=0.5)):
        dom = W.TEAMS[j % 3]
        g = W.unit(-c + T.round_about(c, j * 2.2) * (0.5 + 0.5 * math.sin(j * 1.7)))
        l = 130 + 60 * math.sin(j * 2.3)
        R = 46 + 10 * math.sin(j)
        a = c * 1098
        drum(w, a + g * l, a + g * 4, R, dom, T.after(dom), T.after(dom, 2), j, 0 if j % 3 else 2)
        if j % 2:
            w.sow(a + g * (l + 16), g, W.LEDGE)


F = T.spread(N, 701, jitter=0.35)
D0 = F[4]
G0 = T.round_about(D0, 4 * 2.4)
S0 = np.cross(D0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "log": {"pos": (D0 * 640 - G0 * 190 + S0 * 250).tolist(), "target": (D0 * 500 + G0 * 170).tolist(), "fov": 88},
    "bore": {"pos": (D0 * 536 - G0 * 130).tolist(), "target": (D0 * 505 + G0 * 160).tolist(), "fov": 88},
    "stand": {"pos": (F[3] * 800 + T.round_about(F[3], 1.0) * 430).tolist(), "target": (F[3] * 810).tolist(), "fov": 84},
}
PARTS = {"nucleus": "Twoonasaw", "membrane": "Nightwood", "cytoplasm": ("Fossils", "pillars"), "sky": "Hewasageneral"}
FLORA = [
    {"species": "Ocotillo", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "CenturyPlant", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Marram", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "MapLichen", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Jerboa", "Time"), ("Fennec", "Mass"), ("Sidewinder", "Time"), ("Deathstalker", "Charge"), ("Triceratops", "Mass"), ("Pterosaur", "Space"), ("Beetle", "Space"))]
HIVES = []
