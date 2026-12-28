"""After a flood: every spider in the valley climbed the trees, and wrapped them.

The water stayed for months. Nothing could leave, so they spun, and tree by tree the crowns went under one skin of web, tight
as a drum over the twigs, open underneath where a skirt of it hangs to the ground. Lines run from crown to crown.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "silktrees"
SEED = 619
NAME = "Silk Trees"
DESCRIPTION = "Trees wrapped to the last twig in one great web each. Slip up under the hem, fly round inside the veil among the boughs, and leave by a tear."
ORIGIN = {
    "maker": "living spiders in their thousands, driven up the trees by a flood, spinning because there was nowhere to go",
    "today": "a web hangs between things and is one creature's work",
    "needs": "webs that join up over a whole tree, and catch what a pilot sheds",
}
N = 12
MER, ROWS = 18, 13


def build(w):
    feet = T.spread(N, 619, jitter=0.4)
    crowns = []
    for i, d in enumerate(feet):
        wood = W.TEAMS[i % 3]
        silk = T.after(wood, 1 + (i // 3) % 2)
        x = T.round_about(d, i * 1.3)
        y = np.cross(d, x)
        H = 205 + 46 * math.sin(i * 2.3)                        # where the crown begins
        top = min(1128.0, T.FLOOR + H + 455 + 50 * math.sin(i * 1.7))
        Rx = 168 + 24 * math.sin(i * 2.9)
        axis = lambda t: d * (T.FLOOR + 6 + H * t) + x * 26 * math.sin(2.2 * t + i)
        w.part = "trunk"
        fork = axis(1)
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 9)], lambda t: 25 - 6 * t + 16 * math.exp(-8 * t), 7, 38, wood, thick=8, stagger=0.5)
        mid = d * (T.FLOOR + H + (top - T.FLOOR - H) * 0.52) + x * 26 * math.sin(2.2 + i)
        up = (top - T.FLOOR - H) * 0.50

        def veil(a, b):
            """The skin: a round crown with lobes where big boughs push it out, pinched between."""
            lobe = 1 + 0.13 * math.sin(3 * a + i) * math.cos(b) + 0.07 * math.sin(5 * a - 2 * b + 2 * i)
            o = x * math.cos(a) + y * math.sin(a)
            return mid + (o * Rx * math.cos(b) + d * up * math.sin(b)) * lobe
        rng = np.random.default_rng(1000 + i)
        goals = [mid + (veil(z * 2.39996, math.asin(max(-0.75, 1 - 1.75 * (z + 0.5) / 40))) - mid) * 0.90 for z in range(40)]
        tree = T.reach(rng, [axis(0.93), fork], goals, 36, kill=1.1, hold=0.4)
        w.part = "bough"
        T.limbs(w, tree, lambda q: 7.5 + 3.3 * q ** 0.55, wood)
        w.part = "silk"
        tear = i * 2.0                                          # one side has torn
        bs = np.linspace(-0.62, 1.36, ROWS)
        for r in range(ROWS):
            for m in range(MER):
                a0, a1 = m * math.tau / MER, (m + 1) * math.tau / MER
                am = (a0 + a1) / 2
                if abs((am - tear + math.pi) % math.tau - math.pi) < 0.50 and 2 <= r <= 6:
                    continue
                p, q = veil(a0, bs[r]), veil(a1, bs[r])
                n = W.unit((p + q) / 2 - mid)
                if r < ROWS - 1 or m % 2 == 0:
                    w.plate((p + q) / 2, n, q - p, (8 if r % 3 else 13, 4, np.linalg.norm(q - p) * 0.90), silk)
                if r < ROWS - 1:                                # and across, slanting, so it hangs like cloth
                    e = veil(a1 if (r + m) % 2 else a0, bs[r + 1])
                    s = p if (r + m) % 2 else p
                    w.plate((s + e) / 2 + n * 5, n, e - s, (7, 4, np.linalg.norm(e - s) * 0.84), silk)
        w.part = "hem"
        for m in range(MER):                                    # the skirt, let down from the hem to the ground
            a = m * math.tau / MER
            if abs((a - tear + math.pi) % math.tau - math.pi) < 0.8:
                continue
            p = veil(a, bs[0])
            o = W.unit(p - d * (p @ d))
            long = 1.0 if m % 3 == 0 else 0.45 + 0.2 * math.sin(m * 2.0)
            e = W.unit(d * T.FLOOR + o * (Rx * 0.98)) * (T.FLOOR + 10)
            w.rod([p + (e - p) * long * t + o * 12 * math.sin(math.pi * t) for t in np.linspace(0.06, 1, 8)], 12, 4, 30, silk, normal=o, taper=lambda t: 1.2 - 0.6 * t)
        crowns.append((mid, Rx, silk, x))
        for z in range(9):                                      # parcels: what was caught, hung inside the skin
            b = -0.35 + 0.17 * z
            p = mid + (veil(z * 2.1 + i, b) - mid) * 0.70
            w.part = "parcel"
            T.stem(w, [p - d * 17, p, p + d * 17], lambda t: 10 * math.sin(math.pi * (0.12 + 0.76 * t)), 5, 17, W.BLUE if z % 4 == 0 else silk, thick=5, twist=0.8)
        for z in range(3):
            b = T.ground(d, T.round_about(d, z * math.tau / 3 + i), 104, 2)
            w.sow(b, b, W.BED)
        w.sow(mid - d * up * 0.45 + x * 40, -d, W.LEDGE)
    done = set()
    for i, (c, r, silk, _x) in enumerate(crowns):               # lines from crown to crown, with a sheet slung in each
        for j in sorted(range(N), key=lambda j: np.linalg.norm(crowns[j][0] - c))[1:4]:
            if (min(i, j), max(i, j)) in done:
                continue
            done.add((min(i, j), max(i, j)))
            e, r2 = crowns[j][0], crowns[j][1]
            g = W.unit(e - c)
            L = np.linalg.norm(e - c)
            if L < r + r2 + 60 or L > 900:
                continue
            u = W.unit(c + e)
            s = np.cross(g, u)
            w.part = "line"
            P = {}
            for q in (-1, 0, 1):
                a, b = c + g * r * 0.96 + s * q * 74 + u * 30, e - g * r2 * 0.96 + s * q * 74 + u * 30
                bow = lambda t: a + (b - a) * t + W.unit(a + (b - a) * t) * (L * 0.16 * math.sin(math.pi * t) - 34 * math.sin(math.pi * t)) - s * q * 44 * math.sin(math.pi * t)
                pts = W.resample([bow(t) for t in np.linspace(0, 1, 30)], 34)
                P[q] = pts
                w.rod(pts, 7, 5, 34, silk, normal=W.unit)
            for z in range(2, min(map(len, P.values())) - 2):
                for q in (-1, 1):
                    a, b = P[0][z], P[q][z + (z % 2)]
                    w.plate((a + b) / 2 + u * 5, u, b - a, (5.5, 4, np.linalg.norm(b - a) * 0.86), silk)
    for j, d in enumerate(T.spread(150, 88, jitter=0.6)):       # what the water left: ripples of silt
        if j % 2:
            o = T.round_about(d, j * 0.05)
            w.part = "silt"
            for z in (-1, 0, 1):
                w.plate(T.ground(d, o, 34 * z, 13 + 3 * (z == 0)), d, o, (15, 6, 30), W.TEAMS[(j // 2) % 3])
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, silk=W.TEAMS[1], bough=W.TEAMS[2], trunk=W.TEAMS[2], hem=W.TEAMS[0], line=W.TEAMS[0], silt=W.TEAMS[0], parcel=W.TEAMS[0])


F = T.spread(N, 619, jitter=0.4)
D0 = F[3]
X0 = T.round_about(D0, 3.9)
Y0 = np.cross(D0, X0)
A0 = 6.0
O0 = X0 * math.cos(A0) + Y0 * math.sin(A0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tree": {"pos": (D0 * 800 + O0 * 440).tolist(), "target": (D0 * 800).tolist(), "fov": 84},
    "inside": {"pos": (D0 * 690 - O0 * 60).tolist(), "target": (D0 * 1000 + O0 * 40).tolist(), "fov": 96},
    "hem": {"pos": (D0 * 500 + O0 * 250).tolist(), "target": (D0 * 800).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Savings", "membrane": "Wrongwayround", "cytoplasm": ("Butterfly", "layers"), "sky": "Backbymorning"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Cattail", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Papyrus", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "BeardLichen", "element": "Charge", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("PeacockSpider", "Charge"), ("PeacockSpider", "Mass"), ("Harvestman", "Space"), ("Harvestman", "Time"), ("Crane", "Space"), ("WaterStrider", "Time"), ("Lacewing", "Time"))]
HIVES = []
