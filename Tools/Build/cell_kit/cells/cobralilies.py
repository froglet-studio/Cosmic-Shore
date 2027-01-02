"""Cobra lilies: hoods full of false windows, and a forked tongue to walk in on.

Each leaf is a pipe that twists half a turn as it climbs, swells into a hood, and turns its mouth to the ground. The dome
over it is let through with clear panes, so that whatever has come in flies up toward the light, and tires, and does not
find the door again. A pilot will.
"""
import math

import numpy as np

import land
import world as W
import wood as T

KEY = "cobralilies"
SEED = 677
NAME = "Cobra Lilies"
DESCRIPTION = "Hooded pipes that twist as they climb, with a forked tongue hanging at the mouth and light let in through the dome to fool whatever flies in. Go up by the mouth and find the way out."
ORIGIN = {
    "maker": "living plants in poor cold bogs, which eat what the light misleads",
    "today": "a plant with a danger prism waits to be touched",
    "needs": "a pipe that is easy to enter and dim to leave, and that feeds on whoever stays",
}
N = 11


def lily(w, d, o, H, R, dom, tongue, k):
    """A pipe from the ground, hood bent over toward o. Radius grows with height."""
    s = np.cross(d, o)
    foot = T.ground(d, o, 0, 8)
    way = lambda t: foot + d * H * t + o * (-0.10 * H * math.sin(math.pi * t))
    n = 12
    rad = lambda t: R * (0.26 + 0.52 * t ** 1.3)
    w.part = "pipe"                                             # staves turn half round on the way up; pale veins between them
    T.stem(w, [way(t) for t in np.linspace(0, 1, 26)], rad, n, 40, lambda j, i: W.BLUE if i % 5 == 0 else dom, thick=6, twist=math.pi, furrow=0.10)
    c = way(1.0) + d * R * 0.46 + o * R * 0.34                   # the hood: a dome, open below in front
    door = W.unit(o * 0.80 - d * 0.62)
    w.part = "hood"
    rows = 9
    for r in range(rows):
        b0, b1 = (r / rows) * math.pi * 0.86, ((r + 1) / rows) * math.pi * 0.86
        bm = (b0 + b1) / 2
        m = max(5, int(22 * math.sin(bm)))
        for i in range(m):
            a = (i + 0.5 * (r % 2)) * math.tau / m + k
            g = o * math.cos(a) + s * math.sin(a)
            v = d * math.cos(bm) + g * math.sin(bm)
            if v @ door > 0.74 or (v @ -d > 0.55 and v @ o < 0.5):
                continue                                        # the mouth, and where the pipe comes in
            if r < 6 and (i * 7 + r * 5) % 5 in (0, 2):
                continue                                        # a pane
            w.plate(c + v * R, v, np.cross(v, np.cross(g, v)) if r % 2 else np.cross(d, g), ((b1 - b0) * R * 0.90, 6, math.tau * R * math.sin(bm) / m * 0.90) if not r % 2 else (math.tau * R * math.sin(bm) / m * 0.90, 6, (b1 - b0) * R * 0.90), dom)
    x, y = W.tangent_pair(door)                                 # a rolled lip round the mouth
    w.part = "lip"
    for i in range(15):                                         # fifteen long tiles, to stay under the count a voyage lays whole
        a = i * math.tau / 15
        g = x * math.cos(a) + y * math.sin(a)
        w.plate(c + door * R * 0.75 + g * R * 0.64, g, np.cross(door, g), (15, 12, R * 0.64 * math.tau / 15 * 0.92), tongue)
    w.part = "tongue"                                           # and the forked tongue, a ramp up from the ground's side
    root = c + door * R * 0.80 + (W.unit(o - d * 0.1)) * R * 0.50
    for q in (-1, 1):
        f = lambda t: root + W.unit(o * 0.45 - d) * R * 1.75 * t + s * q * R * (0.10 + 0.78 * t ** 1.4) + o * R * 0.40 * math.sin(math.pi * t) + d * R * 0.42 * t ** 3
        pts = [f(t) for t in np.linspace(0, 1, 8)]
        for z in range(7):
            p, e = pts[z], pts[z + 1]
            t = (z + 0.5) / 7
            wide = R * (0.20 + 0.42 * math.sin(math.pi * t ** 0.8) ** 0.8) * 0.72
            nrm = np.cross(e - p, s)
            for v in (-1, 1):
                w.plate((p + e) / 2 + s * v * wide * 0.27, W.unit(nrm) + s * v * 0.3, e - p, (wide * 0.50, 5, np.linalg.norm(e - p) * 0.93), W.BLUE if z == 3 and v == q else tongue)
    return c


def build(w):
    feet = T.spread(N, 677, jitter=0.35)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        tongue = T.after(dom, 1 + (i // 3) % 2)
        for j in range(5):                                      # a clump, all facing out, the tallest in the middle
            a = j * math.tau / 4 + i * 0.9
            o = T.round_about(d, a)
            if j == 4:
                e, H, R = d, 470 + 40 * math.sin(i * 2.1), 104
            else:
                e = W.unit(d * 470 + o * (128 + 8 * math.sin(j * 2 + i)))
                H, R = (270, 150, 330, 205)[(j + i) % 4], (74, 56, 80, 64)[(j + i) % 4]
            f = W.unit(o - e * (o @ e))
            lily(w, e, f, H, R, dom, tongue, i + j)
        w.part = "flower"                                       # a nodding bell on a bare stalk, away over the hoods
        o = T.round_about(d, i * 0.9 + 0.8)
        pts = [T.ground(d, o, 62, 8) + d * 640 * t + o * 110 * t * t for t in np.linspace(0, 1, 16)] 
        pts += [pts[-1] + o * 34 + d * 4, pts[-1] + o * 56 - d * 24]
        w.rod(pts, 10, 10, 34, dom, normal=o)
        c = pts[-1]
        for z in range(10):
            g = T.round_about(d, z * math.tau / 5 + (z > 4) * 0.6)
            L = 70 if z < 5 else 44
            r = 22 if z < 5 else 11
            for v in range(2):
                w.plate(c - d * (16 + L * (0.25 + 0.5 * v)) + g * (r + 9 * v), W.unit(g + d * 0.25), W.unit(-d + g * 0.3), (22 - 5 * v, 4, L * 0.48), tongue if z < 5 else W.BLUE)
        for z in range(4):
            b = T.ground(d, T.round_about(d, z * math.pi / 2 + i * 0.9 + 0.78), 214, 2)
            w.sow(b, b, W.BED)
    for j, c in enumerate(T.spread(90, 678, jitter=0.5)):       # sphagnum hummocks
        if max(float(c @ f) for f in feet) > math.cos(0.46):
            continue
        dom = W.TEAMS[j % 3]
        w.part = "moss"
        for z in range(19):
            r = 13 * math.sqrt(z + 0.4)
            g = T.round_about(c, z * 2.39996)
            w.plate(T.ground(c, g, r, 32 - 0.40 * r), W.unit(c + g * r * 0.016), g, (14, 9, 14), dom)
    land.first(w, "lip")


D0 = T.spread(N, 677, jitter=0.35)[4]
O0 = T.round_about(D0, math.tau + 4 * 0.9)
S0 = np.cross(D0, O0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "clump": {"pos": (D0 * 800 + O0 * 500 + S0 * 120).tolist(), "target": (D0 * 770).tolist(), "fov": 84},
    "mouth": {"pos": (D0 * 790 + O0 * 330).tolist(), "target": (D0 * 960).tolist(), "fov": 88},
    "inside": {"pos": (D0 * 780 - O0 * 40).tolist(), "target": (D0 * 1000 + O0 * 60).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Youmissedabit", "membrane": "Doublewindsor", "cytoplasm": ("Snakegrass", "streams"), "sky": "Knowsthistune"}
FLORA = [
    {"species": "Sundew", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "CottonGrass", "element": "Time", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Gentian", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Mass", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("TreeFrog", "Mass"), ("Hornet", "Time"), ("WhipSpider", "Charge"), ("Butterfly", "Space"), ("Rootvole", "Time"))]
HIVES = [("Bee Hive", "Time")]
