"""Seven firs on the one night of the year they are dressed: candles on the boughs, glass globes underneath, a star on each.

Every tree wears one long string of beads, wound from the top to the hem, and every globe is blown hollow. Parcels lie
where they were left. One or two have already been opened by somebody who could not wait.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "baubles"
SEED = 829
NAME = "The Night Before"
DESCRIPTION = "Great firs dressed for one night, with candles on their boughs, a string of beads wound round each, and glass globes hanging underneath, all of them hollow. Slip in by a window, or into a parcel somebody has opened."
ORIGIN = {
    "maker": "living firs, and people who carry a tree full of lights through the darkest night there is",
    "today": "a cell looks the same on every day of the year",
    "needs": "a wood that dresses itself on one date, and is bare again a fortnight later",
}
N = 7
TOP = 625


def globe(w, c, up, R, dom, band, k):
    """Blown glass: a net of panes with two round windows, a belt of another colour, a cap and a ring to hang it by."""
    x, y = W.tangent_pair(up)
    n = 14 if R > 44 else 8
    f = lambda a, q: c + (x * math.cos(a + k) + y * math.sin(a + k)) * R * math.sin(q) + up * R * math.cos(q)
    qs = np.linspace(0.22, math.pi - 0.18, 8 if n > 10 else 5)
    mid = (len(qs) - 1) // 2
    h = n // 2
    w.part = "globe"
    T.sheet(w, f, np.linspace(0, math.tau, n + 1), qs, lambda i, j: band if j == mid else dom,
            skip=(lambda i, j: i % h in (0, 1, 2) and mid - 1 <= j <= mid + 1) if R > 44 else None, thick=5)
    w.part = "cap"
    for i in range(3):
        o = x * math.cos(i * math.tau / 3) + y * math.sin(i * math.tau / 3)
        w.plate(c + up * R * 1.06 + o * R * 0.17, o, up, (R * 0.20, 4, R * 0.20), band)


def star(w, c, d, face, R, dom):
    """Five points, each two blades meeting in a ridge."""
    s = np.cross(d, face)
    w.part = "star"
    for i in range(5):
        a = math.pi / 2 + i * math.tau / 5
        g = s * math.cos(a) + d * math.sin(a)
        m = np.cross(face, g)
        for q in (-1, 1):
            w.plate(c + g * R * 0.64 + m * q * R * 0.125, W.unit(face + m * q * 0.35), W.unit(g - m * q * 0.24), (R * 0.20, 15, R * 0.74), dom)


def parcel(w, c, d, g, S, dom, ribbon, opened):
    """A box of paper with a ribbon crossed on it; an opened one has its lid thrown off beside it."""
    s = np.cross(d, g)
    w.part = "parcel"
    for n, a, b, lift in ((g, s, d, 0), (-g, s, d, 0), (s, g, d, 0), (-s, g, d, 0), (d, g, s, 1)):
        c0 = c + n * S
        if lift and opened:
            n2 = W.unit(d * 0.35 + g)
            c0, n, a, b = c + g * S * 2.25 - d * S * 0.05, n2, s, W.unit(np.cross(n2, s))
        for p in (-1, 1):
            for q in (-1, 1):
                w.plate(c0 + a * p * S * 0.57 + b * q * S * 0.57, n, b, (S * 0.80, 6, S * 0.80), dom)
        w.part = "ribbon"
        for t in (-0.62, 0, 0.62):
            w.plate(c0 + b * t * S + n * 3, n, b, (S * 0.26, 7, S * 0.56), ribbon)
        for t in (-0.62, 0.62):
            w.plate(c0 + a * t * S + n * 3, n, a, (S * 0.26, 7, S * 0.56), ribbon)
        w.part = "parcel"
    if not opened:
        w.part = "ribbon"
        for i in range(4):                                      # the bow
            o = g * math.cos(i * math.pi / 2 + 0.78) + s * math.sin(i * math.pi / 2 + 0.78)
            w.plate(c + d * S * 1.24 + o * S * 0.34, W.unit(d - o * 0.6), W.unit(o + d * 0.6), (S * 0.30, 5, S * 0.56), ribbon)


def build(w):
    feet = T.spread(N, 829, jitter=0.25)
    for i, d in enumerate(feet):
        x, y = W.tangent_pair(d)
        o_ = lambda a: x * math.cos(a) + y * math.sin(a)
        fir = W.TEAMS[i % 3]
        glass, gold = T.after(fir), T.after(fir, 2)
        at = lambda h: d * (T.FLOOR + h)
        reach = lambda t: 268 * (1 - t) ** 0.92 + 18             # how far a bough goes, by height
        w.part = "trunk"
        T.stem(w, [at(h) for h in np.linspace(4, TOP - 20, 20)], lambda t: 32 - 24 * t + 14 * math.exp(-14 * t), 6, 36, fir, thick=9, stagger=0.5)
        k = 0
        for j in range(10):
            t = 0.13 + 0.83 * (j / 9) ** 0.92
            n = max(5, 12 - j // 2 - (j > 6))
            L = reach(t)
            for m in range(n):
                a = (m + 0.5 * (j % 2)) * math.tau / n + i
                o = o_(a)
                s = np.cross(d, o)
                l = L * (1 + 0.07 * math.sin(3 * m + j))
                e = lambda v, l=l, o=o: at(TOP * t) + o * (10 + l * v) - d * l * (0.42 * v - 0.30 * v ** 2.6)
                wide = min(0.52 * math.tau * l / n * 0.74, 62)
                w.part = "bough"                                # a spray: broad, and coming to a point, turned up at its end
                T.sheet(w, lambda u, v: e(v) + s * (u - 0.5) * wide * math.sin(math.pi * (0.12 + 0.80 * v)) ** 0.8 - d * wide * 0.20 * abs(2 * u - 1), (0, 0.5, 1), np.linspace(0.05, 1, max(3, int(l / 40) + 2)), fir, thick=6)
                w.part = "needle"
                for v in (0.42, 0.76):
                    for q in (-1, 1):
                        if l > 90:
                            h = W.unit(s * q + o * 0.75 - d * 0.35)
                            w.plate(e(v) + s * q * wide * 0.46 * math.sin(math.pi * (0.12 + 0.80 * v)) ** 0.8 + h * 13, d, h, (17, 5, 32), fir)
                if (m + j) % 3 == 0 and j < 9:                   # candles stand on the ends
                    w.part = "candle"
                    p = e(0.95)
                    w.add(p + d * 17, W.frame(d, o), (7, 7, 24), gold)
                    w.add(p + d * 38, W.frame(d, o), (6, 6, 12), W.BLUE)
                if (m * 2 + j) % 7 == 1 and 1 <= j <= 7:
                    R = (60, 38, 46, 34)[(k + i) % 4]
                    k += 1
                    c = e(0.86) - d * (R * 1.2 + 24)
                    if np.linalg.norm(c) > T.FLOOR + R + 14:
                        w.part = "cap"
                        w.rod([e(0.86) - d * 8, c + d * (R * 1.12)], 4, 4, 22, gold, normal=o)
                        globe(w, c, d, R, glass, gold, m)
        w.part = "bead"                                         # one string, top to hem
        q = 0.0
        prev = None
        for z in range(230):
            t = 0.92 - 0.76 * z / 229
            a = i + 5.2 * math.tau * (z / 229) ** 0.80
            sag = 13 * abs(math.sin(4.5 * a))
            p = at(TOP * t - reach(t) * 0.12 - sag) + o_(a) * (reach(t) * 0.90 + 16)
            if prev is None or np.linalg.norm(p - prev) > 22:
                w.add(p, W.frame(d, o_(a)), (13, 13, 13), gold)
                prev = p
        star(w, at(TOP + 46), d, o_(i * 1.3), 66, gold)
        for j in range(3):
            o = T.round_about(d, i * 1.1 + j * math.tau / 3)
            c = T.ground(d, o, 190 + 26 * j, (52, 40, 46)[j] + 12)
            u = W.unit(c)
            g = W.unit(np.cross(u, T.round_about(u, i + j)))
            parcel(w, c, u, g, (50, 34, 41)[j], W.TEAMS[(i + j) % 3], W.TEAMS[(i + j + 1) % 3], j == 0 and i % 2 == 0)
            b = T.ground(d, T.round_about(d, i * 1.1 + 1.05 + j * math.tau / 3), 150, 2)
            w.sow(b, b, W.BED)


D0 = T.spread(N, 829, jitter=0.25)[2]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tree": {"pos": (D0 * 800 + X0 * 560).tolist(), "target": (D0 * 770).tolist(), "fov": 88},
    "under": {"pos": (D0 * 510 + X0 * 330 + Y0 * 60).tolist(), "target": (D0 * 700).tolist(), "fov": 96},
    "star": {"pos": (D0 * 1090 - Y0 * 300).tolist(), "target": (D0 * 960).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Moths", "membrane": "Therightwayup", "cytoplasm": ("Pinewood", "layers"), "sky": "Hehastakenhisshoesoff"}
FLORA = [
    {"species": "Conifer", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Snowflake", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "ReindeerLichen", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "FrostFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Stag", "Space"), ("Owl", "Mass"), ("Hare", "Charge"), ("Wolf", "Mass"), ("Raccoon", "Time"), ("Hare", "Space"))]
HIVES = []
