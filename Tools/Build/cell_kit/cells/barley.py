"""A barley field from inside, with the wind in it, and the houses of the mice who live there.

Every ear is two rows of grains laid like roof tiles, and every grain runs out into a bristle longer than the ear. The wind
goes over in waves, so the whole field bows together, comes up, and bows. The mice tie blades between stems into balls, a
hand's breadth over the ground, with one door.
"""
import math

import numpy as np

import land
import detail
import world as W
import wood as T

KEY = "barley"
SEED = 673
NAME = "Barley"
DESCRIPTION = "A field of barley at the size of a mouse. Ears as long as boats bow and rise with the wind, trailing bristles you can comb through, and round woven nests are tied between the stalks."
ORIGIN = {
    "maker": "people and grass, who have been at this for ten thousand years, and mice",
    "today": "every plant sways to its own time or not at all",
    "needs": "wind that crosses a cell in waves, bowing every stalk in turn",
}
N = 74
AXIS = W.unit(np.array([0.42, 0.80, 0.43]))


def wind(d):
    """(which way, how hard 0 to 1): waves running round the core, seven crests."""
    go = W.unit(np.cross(AXIS, d))
    x, y = W.tangent_pair(AXIS)
    a = math.atan2(d @ y, d @ x) + 0.5 * (d @ AXIS)
    return go, 0.5 + 0.5 * math.sin(5 * a)


def ear(w, c, g, down, S, dom, k):
    """Grains in two overlapping rows either side of the axis, each with its bristle."""
    s = W.unit(np.cross(g, down))
    n = 9
    for j in range(n):
        t = j / (n - 1)
        fat = 0.55 + 0.45 * math.sin(math.pi * (0.12 + 0.80 * t))
        for q in (-1, 1):
            p = c + g * S * (t + (0.055 if q > 0 else 0)) + s * q * S * 0.082 * fat + down * S * 0.10 * t * t
            h = W.unit(g + s * q * 0.42)
            w.part = "grain"
            w.plate(p + h * S * 0.04, down, h, (S * 0.105 * fat, S * 0.095 * fat, S * 0.185), dom)
            if j % 2 == (q > 0) or j > 5:
                b = W.unit(g + s * q * (0.36 - 0.18 * t) + down * 0.20)
                L = S * (1.02 - 0.25 * t)
                w.part = "bristle"
                a = p + h * S * 0.14
                for z in range(2):
                    m = a + b * L * (0.26 + 0.5 * z) + down * L * 0.05 * z
                    if np.linalg.norm(m) + L * 0.27 < 1170:
                        w.plate(m, down, W.unit(b + down * 0.10 * z), (5.5 - 1.5 * z, 4, L * 0.47), dom)


def nest(w, c, up, R, dom, other, k):
    """A ball of woven blades: great circles laid over and under, all leaning, one door."""
    door = W.unit(T.round_about(up, k * 2.0) - up * 0.15)
    w.part = "nest"
    for j in range(11):
        n = W.unit(np.array([math.sin(j * 2.1 + k), math.cos(j * 1.3 + 2 * k), math.sin(j * 0.9 + 1.7)]) + 0.2 * up)
        u, v = W.tangent_pair(n)
        r = R + (6 if j % 2 else -5)
        m = 22
        for i in range(m):
            a = (i + 0.5) * math.tau / m
            o = u * math.cos(a) + v * math.sin(a)
            if o @ door > 0.80:
                continue
            wob = 5 * math.sin(i * math.pi / 2 + j)
            w.plate(c + o * (r + wob), o, np.cross(n, o), (12, 4, r * math.tau / m * 0.93), other if j % 4 == 0 else dom)
    w.part = "rim"
    w.ring(c + door * R * 0.80, door, R * 0.62, 9, 9, 18, other)


def build(w):
    feet = T.spread(N, 673, jitter=0.55)
    tops = {}
    big = [0, 9, 17, 26, 34, 43, 51, 60, 68]
    homes = [feet[j] for j in big]
    for j, d in enumerate(homes):
        dom = W.TEAMS[j % 3]
        nest(w, d * (640 + 60 * (j % 3)), d, 88, dom, T.after(dom, 1 + j % 2), j)
        w.sow(d * (540 + 60 * (j % 3)), -d, W.LEDGE)
    for i, d in enumerate(feet):
        go, hard = wind(d)
        dom = W.TEAMS[(i + i // 3) % 3]
        for z in range(2):
            f = T.round_about(d, i * 2.2 + z * 2.8)
            a = W.unit(d * 480 + f * (0 if z == 0 else 62))
            if any(float(a @ h) > math.cos(0.135) for h in homes) and z:
                continue
            H = (505, 330)[z] + 40 * math.sin(i * 1.9 + z)
            bow = (0.25 + 0.95 * hard)
            side = f * 14
            stalk = lambda t: W.unit(a) * (T.FLOOR + 7 + H * (t - 0.30 * bow * t ** 3)) + go * H * 0.52 * bow * t ** 2.4 + side * math.sin(3 * t)
            pts = [stalk(t) for t in np.linspace(0, 1, 20)]
            dead = any(np.linalg.norm(p - h * (640 + 60 * (j % 3))) < 104 for p in pts for j, h in enumerate(homes))
            w.part = "stalk"
            if dead:
                pts = [p for p in pts if all(np.linalg.norm(p - h * (640 + 60 * (j % 3))) > 104 for j, h in enumerate(homes))]
                if len(pts) < 4:
                    continue
                cut = max(range(1, len(pts)), key=lambda q: np.linalg.norm(pts[q] - pts[q - 1]))
                if np.linalg.norm(pts[cut] - pts[cut - 1]) > 90:
                    w.rod(pts[:cut], 11, 11, 34, dom, normal=go)
                    if len(pts) - cut < 3:
                        continue
                    pts = pts[cut:]
            w.rod(pts, 11, 11, 34, dom, normal=go, taper=lambda t: 1.25 - 0.55 * t)
            g = W.unit(pts[-1] - pts[-2])
            down = W.unit(-W.unit(pts[-1]) + g * (W.unit(pts[-1]) @ g))
            ear(w, pts[-1], g, down, (178, 142)[z], dom, i)
            w.part = "blade"                                    # one long leaf from a joint, folded over
            q = pts[len(pts) // 3]
            b = W.unit(T.round_about(W.unit(q), i * 1.7 + z) + go * 0.8)
            u = W.unit(q)
            for v in range(5):
                m0, m1 = v / 5, (v + 1) / 5
                e = lambda t: q + b * 165 * t + u * (105 * t - 150 * t * t)
                p0, p1 = e(m0), e(m1)
                if np.linalg.norm(p1) > 432:
                    w.plate((p0 + p1) / 2, np.cross(np.cross(b, u), p1 - p0), p1 - p0, (17 - 2.4 * v, 4, np.linalg.norm(p1 - p0) * 0.94), dom)
        if i % 2:
            b = T.ground(d, T.round_about(d, i), 74, 2)
            w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, grain=W.TEAMS[2], stalk=W.TEAMS[0], blade=W.TEAMS[0], bristle=W.TEAMS[1], nest=W.TEAMS[1], rim=W.TEAMS[1])
    land.first(w, "grain", "rim")


D0 = T.spread(N, 673, jitter=0.55)[26]
G0 = wind(D0)[0]
S0 = np.cross(D0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "nest": {"pos": (D0 * 660 + S0 * 270).tolist(), "target": (D0 * 650).tolist(), "fov": 88},
    "ears": {"pos": (D0 * 960 - G0 * 260).tolist(), "target": (D0 * 850 + G0 * 300).tolist(), "fov": 92},
    "among": {"pos": (D0 * 520 + G0 * 220).tolist(), "target": (D0 * 640 + G0 * 700 + S0 * 90).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Cheeseboard", "membrane": "Weathercocks", "cytoplasm": ("Harvest", "pillars"), "sky": "Windmills"}
FLORA = [
    {"species": "Poppy", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.8},
    {"species": "Poppy", "element": "Time", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
    {"species": "Tendril", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Time"), ("Rootvole", "Mass"), ("Hare", "Time"), ("Swallow", "Time"), ("Owl", "Space"), ("Ladybird", "Charge"), ("Grasshopper", "Time"))]
HIVES = [("Bee Hive", "Time")]
