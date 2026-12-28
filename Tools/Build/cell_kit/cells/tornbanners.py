"""A banana grove after wind: leaves like sails, torn along every seam, and none the worse for it.

The trunk is no trunk, only leaf stalks rolled round one another. Each new leaf comes up its middle as a scroll. The blade
is made to tear: strips fly like pennants and the wind goes through. From the top hangs a great chain, tier upon tier of
upturned fingers and at the end a purple bell, still opening.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "tornbanners"
SEED = 727
NAME = "Torn Banners"
DESCRIPTION = "Banana leaves as long as ships, ripped into pennants by the wind, arching over from rolled trunks. Fly the slits between the strips, and spiral down the hanging tiers of fruit to the bell."
ORIGIN = {
    "maker": "living plants that learned to tear on purpose",
    "today": "a leaf that is hit is gone",
    "needs": "a blade that splits along its seams when a wake goes through it, and leaves the way open",
}
N = 12


def banner(w, c, d, o, L, wide, dom, k, rise=1.0):
    """One leaf: a long arching rib and a blade either side, cut into strips that droop more the nearer the tip."""
    s = np.cross(d, o)
    rib = lambda t: c + o * L * 0.92 * math.sin(1.35 * t) + d * L * rise * (0.62 * math.sin(2.3 * t) - 0.50 * t * t)
    w.part = "rib"
    w.rod([rib(t) for t in np.linspace(0, 1, 16)], 12, 13, 34, dom, normal=d, taper=lambda t: 1.35 - 0.95 * t)
    m = 15
    for q in (-1, 1):
        tear = 0.0
        for i in range(m):
            t0, t1 = 0.17 + 0.82 * i / m, 0.17 + 0.82 * (i + 1) / m
            tm = (t0 + t1) / 2
            half = wide * math.sin(math.pi * min(1, 0.10 + 0.86 * (tm - 0.17) / 0.82)) ** 0.55
            if (i * 5 + k + (q > 0) * 2) % 4 == 0:              # a rip: from here the strips hang at a new angle
                tear = 0.55 * math.sin(i * 1.9 + k + q)
            g = W.unit(rib(min(1, t1)) - rib(t0))
            u = W.unit(np.cross(g, s))
            u = u if u @ d > 0 else -u
            sag = 0.22 + 0.55 * tm + tear

            def f(a, v, q=q, half=half, sag=sag, g=g, u=u, t0=t0, t1=t1):
                p = rib(t0 + (t1 - t0) * a)
                return p + s * q * (8 + half * v * (1 - 0.18 * sag * v)) + g * half * 0.16 * v + u * half * (0.20 * math.sin(2.2 * v) - 0.62 * sag * v * v)
            w.part = "blade"
            T.sheet(w, f, (0.05, 0.93), (0, 0.36, 0.70, 1.0) if half > 70 else (0, 0.5, 1.0), W.BLUE if (i * 3 + k) % 47 == 0 else dom, thick=5, fill=0.95)


def build(w):
    feet = T.spread(N, 727, jitter=0.4)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        fruit = T.after(dom, 1 + (i // 3) % 2)
        bell = T.after(fruit) if T.after(fruit) != dom else T.after(fruit, 2)
        o = T.round_about(d, i * 2.1)
        s = np.cross(d, o)
        H = 330 + 50 * math.sin(i * 2.3)
        axis = lambda t: d * (T.FLOOR + 5 + H * t) + o * 24 * math.sin(2 * t + i)
        w.part = "trunk"                                        # sheaths, each overlapping the last
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 16)], lambda t: 45 - 17 * t, 9, 58, dom, thick=9, twist=0.9, stagger=0.5, furrow=0.16)
        top = axis(1)
        for j in range(8):
            a = j * 2.39996 + i
            g = o * math.cos(a) + s * math.sin(a)
            rise = 1.28 - 0.13 * j
            L = 372 + 26 * math.sin(j * 2 + i) - 10 * j
            banner(w, top + g * 14 - d * 9 * j, d, g, L, 78, dom, i * 3 + j, rise=rise)
        w.part = "scroll"                                       # the next leaf, still rolled
        T.stem(w, [top + d * z + o * 0.0006 * z * z for z in np.linspace(6, 300, 8)], lambda t: 17 - 12 * t, 6, 40, dom, thick=6, twist=2.6, furrow=0.25)
        a = 8 * 2.39996 + i + 0.4                                # the chain: out, over, and down past the trunk
        g = o * math.cos(a) + s * math.sin(a)
        way = lambda t: top + g * (150 * math.sin(min(1, 2.2 * t) * math.pi / 2)) + d * (70 * math.sin(min(1, 2.6 * t) * math.pi) - 285 * max(0, t - 0.22) ** 1.0 * 1.0)
        pts = [way(t) for t in np.linspace(0.02, 1, 30)]
        w.part = "chain"
        w.rod(pts, 17, 17, 26, dom, normal=np.cross(d, g))
        for z in range(6):
            t = 0.36 + 0.075 * z
            c = way(t)
            m = 12 - z
            for v in range(m):
                b = v * math.tau / m + z * 0.5
                h = g * math.cos(b) + np.cross(d, g) * math.sin(b)
                S = 47 - 3.5 * z
                w.part = "finger"                               # each finger in two joints, bent up
                w.plate(c + h * (12 + S * 0.40) - d * S * 0.02, np.cross(h, np.cross(d, h)), W.unit(h + d * 0.20), (12, 11, S * 0.62), fruit)
                w.plate(c + h * (12 + S * 0.86) + d * S * 0.30, h, W.unit(d + h * 0.55), (10, 10, S * 0.58), fruit)
        c = way(1.0)
        w.part = "bell"                                         # and the bell, two of its bracts lifting
        for r in range(5):
            for v in range(6):
                b = v * math.tau / 6 + r * 0.5
                h = g * math.cos(b) + np.cross(d, g) * math.sin(b)
                rad = 34 * math.sin(math.pi * (0.22 + 0.155 * r)) + 3
                if r == 0 and v < 2:
                    w.plate(c + h * 52 - d * 8, W.unit(d - h * 0.3), W.unit(h - d * 0.25), (34, 5, 56), bell)
                    continue
                w.plate(c - d * (12 + 21 * r) + h * rad, W.unit(h + d * 0.3 * (r - 2)), W.unit(-d - h * 0.22 * (r - 1)), (rad * 0.98, 6, 27), bell)
        for j in range(2):                                      # suckers: the plants that will come after it
            h = T.round_about(d, j * 2.6 + i + 1)
            b = T.ground(d, h, 82, 8)
            u = W.unit(b)
            w.part = "scroll"
            T.stem(w, [b + u * z for z in (0, 60, 120, 170 - 40 * j)], lambda t: 15 - 9 * t, 6, 40, dom, thick=6, twist=1.2)
        for j in range(3):
            b = T.ground(d, T.round_about(d, j * math.tau / 3 + i), 156, 2)
            w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, blade=W.TEAMS[0], trunk=W.TEAMS[1], rib=W.TEAMS[1], finger=W.TEAMS[2], bell=W.TEAMS[2], scroll=W.TEAMS[2], chain=W.TEAMS[2])


D0 = T.spread(N, 727, jitter=0.4)[4]
O0 = T.round_about(D0, 8.4)
S0 = np.cross(D0, O0)
_a = 8 * 2.39996 + 4.4
G0 = O0 * math.cos(_a) + S0 * math.sin(_a)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tree": {"pos": (D0 * 780 + G0 * 560).tolist(), "target": (D0 * 770).tolist(), "fov": 90},
    "fruit": {"pos": (D0 * 650 + G0 * 400 + np.cross(D0, G0) * 130).tolist(), "target": (D0 * 655 + G0 * 150).tolist(), "fov": 80},
    "under": {"pos": (D0 * 640 - G0 * 260).tolist(), "target": (D0 * 960 - G0 * 210 + np.cross(D0, G0) * 120).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Longship", "membrane": "Windmill", "cytoplasm": ("Confetti", "layers"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Heliconia", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Orchid", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Space"), ("Hummingbird", "Mass"), ("Flittermouse", "Time"), ("Flittermouse", "Space"), ("Elephant", "Time"), ("FrilledLizard", "Mass"), ("LeafInsect", "Charge"))]
HIVES = [("Bee Hive", "Time")]
