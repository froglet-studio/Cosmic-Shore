"""A poppy field in September, when the flowers are long gone and what stands is a town of round rooms on poles.

A poppy head is a pepper pot: ribbed walls, a lid like a star or a cog, and a ring of little windows open just under the
eave. Wind rocks the stalk and the seeds jump out. Inside, thin walls run in from the ribs and stop short of the middle.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "poppyheads"
SEED = 653
NAME = "Poppy Heads"
DESCRIPTION = "Dry poppy heads as big as houses, rocking on tall stalks, each with a star for a lid and a ring of windows under the eave. Go in at a window, round the thin walls, and out with the seeds."
ORIGIN = {
    "maker": "living poppies, which spend a week on the flower and three months on the pepper pot",
    "today": "crystals lie where they fall",
    "needs": "a pod that shakes crystals out of its windows when a pilot knocks it",
}
N = 12
RAYS = 11


def head(w, c, g, R, wall, lid, k, open_):
    """The capsule: c its foot, g its axis. Barrel of ribs and panels, windows under a star lid."""
    x, y = W.tangent_pair(g)
    o_ = lambda a: x * math.cos(a + k) + y * math.sin(a + k)
    H = R * 1.95
    rad = lambda t: R * (0.30 + 0.70 * math.sin(math.pi * min(1, 0.06 + 0.72 * t)) ** 0.75)
    rows = 7
    n = RAYS * 2
    w.part = "rib"
    for i in range(RAYS):                                       # ribs stand proud all the way up
        o = o_(i * math.tau / RAYS)
        pts = [c + g * H * t + o * (rad(t) + 6) for t in np.linspace(0, 1.0, 12)]
        w.rod(pts, 8, 13, H / 7, wall, normal=o, fill=0.93)
    w.part = "wall"
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        for i in range(n):
            a = (i + 0.5) * math.tau / n
            if r == rows - 1:
                continue                                        # the windows
            if open_ and i in (3, 4, 5, 6) and 1 <= r <= 4:
                continue                                        # something has eaten its way in
            o = o_(a)
            p, q = c + g * H * t0 + o * rad(t0), c + g * H * t1 + o * rad(t1)
            w.plate((p + q) / 2, np.cross(np.cross(o, g), q - p) * -1, q - p, ((rad(t0) + rad(t1)) / 2 * math.tau / n * 0.72, 5, np.linalg.norm(q - p) * 0.93), wall)
    w.part = "lid"
    L = R * 1.16
    top = c + g * (H + 9)
    for i in range(RAYS):
        a = i * math.tau / RAYS
        o = o_(a)
        s = np.cross(g, o)
        w.plate(top + o * L * 0.60 + g * 13, g, o, (10, 9, L * 0.80), W.BLUE)                                   # the velvet ridge on each ray
        for z, (f, m) in enumerate(((0.26, 0.24), (0.50, 0.28), (0.75, 0.26), (0.97, 0.18))):
            wide = math.tau / RAYS * L * f * (0.95 if z < 3 else 0.62)
            w.plate(top + o * L * f - g * 10 * f * f, W.unit(g + o * 0.2 * f), o, (wide, 7, L * m * 0.9), lid)
    w.part = "leafwall"
    for i in range(RAYS):                                       # the thin walls inside, hung with seed
        o = o_(i * math.tau / RAYS)
        s = np.cross(g, o)
        for r in range(1, 6, 1 if R > 80 else 2):
            t = (r + 0.5) / rows
            d = rad(t) * 0.30
            w.plate(c + g * H * t + o * (rad(t) - 8 - d / 2), s, g, (d, 3.5, H / rows * 0.84), lid if (i + r) % 2 else wall)
    w.part = "collar"
    w.ring(c - g * 7, g, R * 0.31, 13, 9, 9, lid, face="out")
    return top


def seeds(w, c, g, R, k, dom):
    w.part = "seed"
    for i in range(30):                                         # on their way out, in an arc from the windows
        a = i * 2.39996 + k
        o = T.round_about(g, a)
        s = np.cross(g, o)
        r = R * (1.15 + 0.045 * i)
        p = c + o * r + s * i * 3 - g * (0.012 * (r - R) ** 2) + g * 10
        if 430 < np.linalg.norm(p) < 1150:
            w.add(p, W.frame(W.unit(o + s * 0.5), g), (9, 7, 12), W.BLUE if i % 6 == 0 else dom)


def build(w):
    feet = T.spread(N, 653, jitter=0.45)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        lid = T.after(dom, 1 + (i // 3) % 2)
        o = T.round_about(d, i * 2.2)
        s = np.cross(d, o)
        wind = W.unit(np.cross(np.array([0.3, 0.9, 0.3]), d))
        for z in range(3):                                      # one great head and two lesser from the same root
            H = (395, 215, 90)[z] + 34 * math.sin(i * 1.9 + z)
            R = (112, 72, 50)[z] + 8 * math.sin(i * 2.3 + z)
            f = o * math.cos(z * 2.2 + 0.4) + s * math.sin(z * 2.2 + 0.4)
            out = (0, 122, 108)[z]
            p0 = T.ground(d, f, 12 + 13 * z, 7)
            p1 = W.unit(d * 560 + f * out) * (T.FLOOR + H)
            stalk = [p0 * (1 - t) + p1 * t + f * out * 0.35 * math.sin(math.pi * t) * (1 - t) + wind * 38 * t * t for t in np.linspace(0, 1, 18)]
            w.part = "stalk"
            T.stem(w, stalk, lambda t: (15, 10, 8)[z] - 3 * t, 5, 32, dom, thick=5, stagger=0.5)
            g = W.unit(stalk[-1] - stalk[-3])
            top = head(w, stalk[-1] + g * 14, g, R, dom, lid, i + z * 0.6, z == 0 and i % 2 == 0)
            if z == 0 and i % 2:
                seeds(w, stalk[-1] + g * (14 + R * 1.8), g, R, i, lid)
            w.part = "hair"
            q = W.resample(stalk, 27)
            for j in range(2, len(q) - 1):                      # poppies are bristly
                h = T.round_about(W.unit(q[j] - q[j - 1]), j * 2.4)
                w.plate(q[j] + h * ((15, 10, 8)[z] + 11), d, h, (3.5, 3.5, 14), dom)
        for j in range(5):                                      # torn leaves round the foot
            h = T.round_about(d, j * math.tau / 5 + i)
            w.part = "leaf"
            for v in range(1, 5):
                c = T.ground(d, h, 26 + 27 * v, 16 + 26 * math.sin(v * 0.8))
                u = W.unit(c)
                w.plate(c, u, h, (13, 5, 25), dom)
                for q_ in (-1, 1):
                    m = W.unit(np.cross(u, h) * q_ + h * 0.6 + u * 0.2)
                    w.plate(c + m * 21, u, m, (13, 4, 27 - 3 * v), dom)
        for j in range(3):
            b = T.ground(d, T.round_about(d, j * math.tau / 3 + i + 0.5), 176, 2)
            w.sow(b, b, W.BED)


F = T.spread(N, 653, jitter=0.45)
D0, D1 = F[4], F[5]
X0, Y0 = W.tangent_pair(D0)
X1, Y1 = W.tangent_pair(D1)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "head": {"pos": (D0 * 960 + X0 * 330).tolist(), "target": (D0 * 930).tolist(), "fov": 84},
    "field": {"pos": (D1 * 660 + Y1 * 400).tolist(), "target": (D1 * 800 - Y1 * 60).tolist(), "fov": 94},
    "low": {"pos": (D0 * 500 + Y0 * 260).tolist(), "target": (D0 * 800 - Y0 * 40).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Lookingatyou", "membrane": "Lidwasloose", "cytoplasm": ("Ploughing", "streams"), "sky": "Onemorefurrow"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "Allium", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.9},
    {"species": "Thistledown", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Charge"), ("Ladybird", "Space"), ("Grasshopper", "Mass"), ("Swallow", "Mass"), ("Lacewing", "Time"), ("Butterfly", "Charge"), ("Rootvole", "Space"))]
HIVES = [("Bee Hive", "Time")]
