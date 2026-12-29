"""Cork oaks in the week of the harvest: men with axes have taken the trees' coats off from the knee to the fork.

Cork comes away in one piece if you are patient, a pipe split down one side, and the tree stands there bare and red and
grows another in nine years. The pipes are left leaning where they came off, and stacked on the ground to dry.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "corkoaks"
SEED = 773
NAME = "Cork Oaks"
DESCRIPTION = "Old cork oaks on harvest day, stripped bare to the fork, with their bark standing about in great split pipes. Fly the pipes end to end and slip out by the seam, under crowns that lean on nothing."
ORIGIN = {
    "maker": "living trees, and people patient enough to come back every nine years",
    "today": "a wall that is taken down is gone",
    "needs": "a skin that lifts off whole and can be stood somewhere else, while the thing it covered grows a new one",
}
N = 9


def pipe(w, a, b, up, R, dom, seam=0.9, lumps=0):
    """A coat of cork off the trunk: a tube split down one side, rough outside; `up` the way the seam looks."""
    g = W.unit(b - a)
    x = W.unit(up - g * (up @ g))
    y = np.cross(g, x)
    L = np.linalg.norm(b - a)
    f = lambda q, v: a + (b - a) * v + (x * math.cos(q) + y * math.sin(q)) * R * (1 + 0.05 * math.sin(3 * q + lumps) + 0.05 * math.sin(9 * v + 2 * q))
    m = max(4, int(L / 38))
    w.part = "pipe"
    T.sheet(w, f, np.linspace(seam / 2, math.tau - seam / 2, 13), np.linspace(0, 1, m + 1), dom, thick=13)
    w.part = "ridge"                                            # the cracks of the bark, standing proud
    for i in range(6):
        q = seam / 2 + (math.tau - seam) * (i + 0.5) / 6
        n = x * math.cos(q) + y * math.sin(q)
        for j in range(m // 2):
            v = (2 * j + 1 + (i % 2) * 0.5) / m
            if v < 0.95:
                w.plate(f(q, v) + n * 12, n, g, (R * 0.16, 7, 52), dom)


def build(w):
    feet = T.spread(N, 773, jitter=0.35)
    rng = np.random.default_rng(773)
    for i, d in enumerate(feet):
        x, y = W.tangent_pair(d)
        lean = T.round_about(d, i * 2.1)
        side = np.cross(d, lean)
        coat = W.TEAMS[i % 3]
        bare, green = T.after(coat), T.after(coat, 2)
        axis = lambda h: d * (T.FLOOR + h) + lean * 60 * math.sin(h * 0.006) + side * 24 * math.sin(h * 0.013 + i)
        F = 300 + 40 * math.sin(i * 1.7)
        w.part = "bare"
        T.stem(w, [axis(h) for h in np.linspace(2, F - 34, 12)], lambda t: 47 - 8 * t + 30 * math.exp(-8 * t), 11, 36, bare, thick=8, long=0.95, flute=lambda t, a: 1 + 0.20 * math.exp(-5 * t) * math.cos(4 * a + i))
        w.part = "cork"                                         # the cut, and the old coat above it
        T.stem(w, [axis(h) for h in np.linspace(F - 30, F + 90, 6)], lambda t: 60 - 6 * t, 10, 30, coat, thick=17, furrow=0.16, stagger=0.5)
        fork = axis(F + 70)
        crown = []
        for j in range(5):
            a = j * math.tau / 5 + i
            o = x * math.cos(a) + y * math.sin(a)
            for z in range(9):
                g = o + T.round_about(d, rng.random() * math.tau) * 0.42 * rng.random() ** 0.5
                crown.append(W.unit(d * 900 + g * (120 + 250 * rng.random() ** 0.7)) * (950 + 165 * rng.random()))
        wood = T.reach(rng, [fork, fork + d * 30], crown, 44, kill=0.9, hold=0.5, shy=0.7)
        w.part = "bough"
        T.limbs(w, wood, lambda n: 9 + 7.2 * n ** 0.5, coat, flat=0.9)
        w.part = "leaf"
        for z, (p, g) in enumerate(T.ends(wood)):
            u = W.unit(p)
            for q in range(9):                                  # a tuft: a small dome of leaves, not loose ones
                ring = 0 if q == 0 else 1
                h = W.unit(T.round_about(u, q * math.tau / 8 + z) + g * 0.25)
                c = p + (h * 34 * ring + u * (22 - 13 * ring))
                if np.linalg.norm(c) < 1140:
                    w.plate(c, W.unit(u + h * 0.75 * ring), np.cross(u, h), (30, 5, 25), green)
        for j in range(3):                                      # three coats: one leaning on its tree, two let lie
            a = i * 0.8 + j * math.tau / 3
            o = T.round_about(d, a)
            if j == 0:
                p = T.ground(d, o, 215, 36)
                q = axis(F - 20) + o * 122
                pipe(w, p, p + (q - p) * 0.92, o, 60, coat, lumps=i)
            else:
                c = T.ground(d, o, 225, 86)
                u = W.unit(c)
                s = W.unit(np.cross(u, o) + o * 0.7 * math.sin(i * 2 + j))
                L = 128 + 24 * math.sin(i + j)
                pipe(w, c - s * L, c + s * L, W.unit(u + np.cross(u, s) * (0.9 if j == 1 else -0.7)), 58, coat, lumps=i + j)
            b = T.ground(d, T.round_about(d, a + 1.05), 135, 2)
            w.sow(b, b, W.BED)
        o = T.round_about(d, i * 0.8 + 3.6)
        w.sow(axis(F + 60) + o * 62, o, W.LEDGE)
    gaps = [g for g in W.fibonacci(60) if max(float(g @ d) for d in feet) < 0.74]
    for i, d in enumerate(gaps[:5]):                            # and the stack, drying: half pipes one on another
        s = T.round_about(d, i * 1.3)
        o = np.cross(d, s)
        dom = W.TEAMS[(i + 1) % 3]
        w.part = "stack"
        for z in range(7):
            q = 1 if z % 2 else 0
            e, g = (s, o) if q else (o, s)
            for m in (-1, 1):
                c = d * (T.FLOOR + 38 + 27 * z) + g * m * 42
                T.sheet(w, lambda a, v: c + e * (v - 0.5) * 170 + g * 36 * math.sin(a) + d * 17 * math.cos(a), np.linspace(-1.3, 1.3, 4), np.linspace(0, 1, 5), dom, thick=8)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, pipe=W.TEAMS[2], cork=W.TEAMS[2], stack=W.TEAMS[2], ridge=W.TEAMS[2], bare=W.TEAMS[0], bough=W.TEAMS[1], leaf=W.TEAMS[0])


D0 = T.spread(N, 773, jitter=0.35)[4]
A0 = 4 * 0.8
O0 = T.round_about(D0, A0)
O1 = T.round_about(D0, A0 + math.tau / 3)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tree": {"pos": (D0 * 690 + T.round_about(D0, A0 + 0.9) * 470).tolist(), "target": (D0 * 690).tolist(), "fov": 88},
    "pipe": {"pos": (T.ground(D0, O1, 225, 86) + W.unit(np.cross(D0, O1)) * 235 + D0 * 20).tolist(), "target": (T.ground(D0, O1, 225, 80)).tolist(), "fov": 88},
    "crown": {"pos": (D0 * 640 - O0 * 200).tolist(), "target": (D0 * 990 + O0 * 40).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Popped", "cytoplasm": ("Workbench", "even"), "sky": "Sunflowers"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Mass", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Time"), ("Hare", "Charge"), ("Armadillo", "Mass"), ("Stag", "Space"), ("Owl", "Charge"), ("Swallow", "Time"), ("Ladybird", "Mass"))]
HIVES = [("Bee Hive", "Mass")]
