"""Junipers so old that most of each is dead: a rope of bare silver wood with one living strip winding up it.

Where wind and drought kill a root, the strip of trunk above it dies too and is polished bare, and the tree goes on
twisting round what is left. The trunk opens into strands with sky between them, so the way up is through the middle.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "deadwood"
SEED = 293
NAME = "Twisted Junipers"
DESCRIPTION = "Ancient junipers wring themselves into ropes, half bare wood and half alive. Corkscrew up through the open strands of a trunk and burst out among its antlers."
ORIGIN = {
    "maker": "living trees that die by strips and grow on round the dead part for thousands of years",
    "today": "a plant withers whole, from the last thing it grew back to the first",
    "needs": "a plant that can lose one root and only the strand above it, keep that strand standing bare, and grow on",
}
TREES = T.spread(11, 71, jitter=0.35)


def tree(w, d, k, dom):
    rng = np.random.default_rng(300 + k)
    H = 330 + 60 * math.sin(k * 1.9)
    o, s = T.round_about(d, k * 2.2), T.round_about(d, k * 2.2 + math.pi / 2)
    axis = lambda t: d * (T.FLOOR + 6 + H * t) + o * 70 * math.sin(2.5 * t) + s * 46 * math.sin(4.2 * t + k)
    path = np.array([axis(t) for t in np.linspace(0, 1, 40)])
    p, g, x, y = T.frames(path)
    live = W.TEAMS[(W.TEAMS.index(dom) + 1) % 3]
    n = 7
    wring = 1.35 + 0.35 * math.sin(k)
    R = lambda t: 62 * (1 - 0.40 * t) + 62 * math.exp(-t * 6) + 9 * math.sin(9 * t + k)
    tips = []
    for i in range(n):
        a0 = i * math.tau / n
        q = lambda t: a0 + wring * math.tau * t * 0.72 + 0.16 * math.sin(5 * t + i)
        pts, out = [], []
        for j in range(40):
            t = j / 39
            u = x[j] * math.cos(q(t)) + y[j] * math.sin(q(t))
            pts.append(p[j] + u * R(t))
            out.append(u)
        pts = np.array(pts)
        alive = i in (0, 1)
        w.part = "living" if alive else "bare"
        path2 = W.resample(pts, 27)
        for j in range(len(path2) - 1):
            t = j / (len(path2) - 1)
            m = (path2[j] + path2[j + 1]) / 2
            c = p[int(t * 39)]
            f = 1 - 0.45 * t
            go = path2[j + 1] - path2[j]
            u = W.unit(m - c)
            v = np.cross(W.unit(go), u)
            L = np.linalg.norm(go)
            for z, wide in ((-0.5, 0.52), (0.5, 0.52)):         # a strand is two flat staves with a groove between
                w.plate(m + v * z * 25 * f, u + v * z * 0.7, go, (25 * wide * 1.75 * f, 10 * f, L * 0.91), live if alive else W.BLUE if (j + 3 * i) % 9 == 0 and z > 0 else dom)
        tips.append((pts[-1], W.unit(pts[-1] - pts[-3]), alive))
        w.part = "root"
        b = W.unit(pts[0] - p[0] - d * np.dot(pts[0] - p[0], d))
        w.rod([T.ground(d, b, 118 + 120 * t, 6 + 26 * (1 - t) ** 2) + np.cross(d, b) * 26 * math.sin(3 * t + i) for t in np.linspace(0, 1, 7)], 17, 11, 27, live if alive else dom, normal=W.unit, taper=lambda t: 1.15 - 0.85 * t)
        f0 = T.ground(d, W.unit(b + np.cross(d, b) * 0.5), 175, 2)
        w.sow(f0, f0, W.BED)
    for i, (e, go, alive) in enumerate(tips):
        far = W.unit(go * 0.5 + d * 0.55 + W.unit(e - p[-1]) * 0.95)
        if alive:                                               # the living strip carries all the green there is
            w.part = "bough"
            goals = [e + far * 105 + (lambda r: r * 92 * rng.uniform(0.4, 1) ** 0.4)(W.unit(rng.normal(size=3))) for _ in range(44)]
            wood = T.reach(rng, [e, e + far * 18], goals, 19, hold=0.35)
            T.limbs(w, wood, lambda l: 3.2 + 1.7 * l ** 0.5, live)
            w.part = "scale leaf"
            for tip, gg in T.ends(wood):
                for m in range(5):
                    h = W.unit(gg * 0.8 + T.round_about(gg, m * 2.51))
                    w.plate(tip + h * 13, np.cross(h, np.cross(gg, h)), h, (7.5, 4, 20), live if m else W.BLUE)
            w.sow(e + far * 60 + d * 50, d, W.LEDGE)
        else:                                                   # the bare strands end in antlers
            w.part = "antler"
            for b in range(3):
                h = W.unit(far + T.round_about(far, b * 2.1 + i) * 0.62)
                L = 130 - 26 * b
                curve = lambda t: e + h * L * t + d * 34 * t * t + T.round_about(far, b * 2.1 + i + 1.2) * 24 * math.sin(3 * t)
                w.rod([curve(t) for t in np.linspace(0.04, 1, 9)], 9.5 - b, 8 - b, 21, W.BLUE if b == 2 else dom, taper=lambda t: 1.2 - 0.95 * t)
                for t in (0.42, 0.70):
                    c = curve(t)
                    z = W.unit(h + T.round_about(h, 3 * t + b + i) * 0.9)
                    w.rod([c + z * 40 * v for v in (0.1, 0.55, 1.0)], 5.5, 5, 19, dom, taper=lambda v: 1.1 - 0.6 * v)
    for t in (0.35, 0.7):
        j = int(t * 39)
        w.sow(p[j] + x[j] * (R(t) + 22), x[j], W.CLIMB)


def build(w):
    for k, d in enumerate(TREES):
        tree(w, d, k, W.TEAMS[k % 3])
    w.part = "stone"                                            # split slabs, the only ground these trees get
    for k, d in enumerate(TREES):
        j = np.argsort(-(TREES @ d))[1:3]
        c = W.unit(d + TREES[j].sum(0))
        for i in range(9):
            o = T.round_about(c, i * 2.4 + k)
            b = T.ground(c, o, 24 + 13 * i, 14)
            lean = W.unit(b) + T.round_about(c, k * 1.3) * 0.55
            w.plate(b, lean, np.cross(lean, o), (46 - 2 * i, 9, 58), W.TEAMS[(k + i // 3) % 3] if i % 4 else W.BLUE)
        w.sow(c * (T.FLOOR + 26), c, W.BED)
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, bare=W.TEAMS[2], antler=W.TEAMS[2], living=W.TEAMS[0], bough=W.TEAMS[0], stone=W.TEAMS[1], root=W.TEAMS[1], **{"scale leaf": W.TEAMS[0]})


D0 = TREES[2]
O0 = T.round_about(D0, 2 * 2.2)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1000, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "rope": {"pos": (D0 * 640 + O0 * 360).tolist(), "target": (D0 * 640 + O0 * 20).tolist(), "fov": 80},
    "inside": {"pos": (D0 * 470 + O0 * 12).tolist(), "target": (D0 * 700 + O0 * 66).tolist(), "fov": 98},
    "antlers": {"pos": (D0 * 960 + O0 * 260).tolist(), "target": (D0 * 760 + O0 * 40).tolist(), "fov": 82},
}
PARTS = {"nucleus": "Skullgarden", "membrane": "Wagontrain", "cytoplasm": ("Needles", "streams"), "sky": "Rightoverleft"}
FLORA = [
    {"species": "Gentian", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "Edelweiss", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "Llareta", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "RockTripe", "element": "Time", "count": 12, "cap": 16, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Saxifrage", "element": "Charge", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BarnOwl", "Time"), ("BarnOwl", "Space"), ("Stag", "Mass"), ("Tern", "Time"), ("Swift", "Charge"), ("Plowsnout", "Time"))]
HIVES = [("Bee Hive", "Space")]
