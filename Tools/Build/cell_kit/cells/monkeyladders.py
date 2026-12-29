"""Monkey ladders: lianas as wide as a road and thinner than a plank, pressed into steps from the ground to the sky.

One plant can cross ten trees. The stem flattens, one edge grows faster than the other, and it buckles into waves so even
that they look made. Others twist into rope, two or three strands together. Where a tree has died they still hang in the
shape of it, and the monkeys use them, and so do the ants.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "monkeyladders"
SEED = 719
NAME = "Monkey Ladders"
DESCRIPTION = "Flat woody vines buckled into endless steps, slung from tree to tree in great loops, with cables of twisted vine beside them. Ride one ladder right through the forest and change at a crossing."
ORIGIN = {
    "maker": "living vines, whose one side cannot keep up with the other",
    "today": "a line in the sky is laid by a pilot and is gone when it is hit",
    "needs": "a vine that grows along the trail a pilot leaves, and keeps it",
}
N = 12


def ladder(w, pts, wide, amp, dom, edge, k):
    """A ribbon buckled in waves across its flat side; both rims are ropes that wave the other way less."""
    pts = W.resample(pts, 13.5)
    p, g, x, y = T.frames(pts)
    up = np.array([W.unit(q) for q in p])
    n = len(p)
    side = np.array([W.unit(np.cross(g[i], up[i])) if np.linalg.norm(np.cross(g[i], up[i])) > 0.2 else x[i] for i in range(n)])
    for i in range(1, n):
        if side[i] @ side[i - 1] < 0:
            side[i] = -side[i]
        side[i] = W.unit(side[i] * 0.25 + side[i - 1] * 0.75)
    face = np.cross(side, g)
    c = np.array([p[i] + face[i] * amp * math.sin(i * math.tau / 6 + k) for i in range(n)])
    for i in range(n - 1):
        h = c[i + 1] - c[i]
        m = (c[i] + c[i + 1]) / 2
        w.part = "step"
        w.plate(m, np.cross(side[i], h), side[i], (np.linalg.norm(h) * 0.90, 6, wide * 0.80), dom)
        if i % 2 == 0 and i < n - 2:
            for q in (-1, 1):
                w.part = "rim"
                a, b = p[i] + side[i] * q * wide * 0.5 + face[i] * amp * 0.4 * math.sin(i * math.tau / 6 + k), p[i + 2] + side[i + 2] * q * wide * 0.5 + face[i + 2] * amp * 0.4 * math.sin((i + 2) * math.tau / 6 + k)
                w.plate((a + b) / 2, face[i], b - a, (11, 13, np.linalg.norm(b - a) * 0.92), edge)


def cable(w, pts, r, strands, dom, k):
    """Two or three vines laid up into rope."""
    p, g, x, y = T.frames(W.resample(pts, 27))
    w.part = "cable"
    for z in range(strands):
        q = [p[i] + (x[i] * math.cos(i * 0.62 + z * math.tau / strands + k) + y[i] * math.sin(i * 0.62 + z * math.tau / strands + k)) * r for i in range(len(p))]
        w.rod(q, r * 1.25, r * 1.1, 27, dom, normal=W.unit)


def build(w):
    feet = T.spread(N, 719, jitter=0.4)
    axes = []
    for i, d in enumerate(feet):
        bark = W.TEAMS[i % 3]
        o = T.round_about(d, i * 2.0)
        axis = lambda t, d=d, o=o, i=i: d * (T.FLOOR + 5 + 690 * t) + o * 40 * math.sin(2.2 * t + i)
        axes.append(axis)
        w.part = "trunk"
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 24)], lambda t: 33 - 14 * t, 7, 44, bark, thick=9, stagger=0.5, flute=lambda t, a, i=i: 1 + 1.3 * math.exp(-13 * t) * max(0, math.cos(4 * a + i)) ** 2)
        rng = np.random.default_rng(1300 + i)
        x, y = W.tangent_pair(d)
        goals = []
        for v in range(30):
            a, q = v * 2.39996, 190 * math.sqrt((v + 0.5) / 30)
            e = d * (1118 - 0.16 * q) + (x * math.cos(a) + y * math.sin(a)) * q
            goals.append(W.unit(e) * min(1120, np.linalg.norm(e)))
        tree = T.reach(rng, [axis(0.97), axis(1)], goals, 40, kill=1.1, hold=0.35)
        w.part = "bough"
        T.limbs(w, tree, lambda q: 7.5 + 3.3 * q ** 0.52, bark)
        w.part = "leaf"
        for v, (e, g) in enumerate(T.ends(tree)):
            for u in range(4):
                b = W.unit(T.round_about(d, u * math.pi / 2 + v) + d * 0.2 * math.sin(v))
                w.plate(e + b * 23, W.unit(d - b * 0.3), b, (21, 4, 34), bark)
        for j in range(3):
            b = T.ground(d, T.round_about(d, j * math.tau / 3 + i), 118, 2)
            w.sow(b, b, W.BED)
        w.sow(axis(0.6) + o * 36, o, W.LEDGE)
    done = set()
    k = 0
    for i, d in enumerate(feet):                                # slung between trees: down from one, a loop, up the next
        for j in sorted(range(N), key=lambda j: -float(feet[j] @ d))[1:4]:
            if (min(i, j), max(i, j)) in done:
                continue
            done.add((min(i, j), max(i, j)))
            e = feet[j]
            s = W.unit(np.cross(d, e))
            ta, tb = 0.94 - 0.16 * (k % 3), 0.66 + 0.13 * (k % 3)
            a, b = axes[i](ta) + s * 52, axes[j](tb) + s * 52
            ang = math.acos(np.clip(W.unit(a) @ W.unit(b), -1, 1))
            ra, rb = np.linalg.norm(a), np.linalg.norm(b)
            sag = min(330, 90 + 330 * ang)

            def way(t, a=a, b=b, ang=ang, ra=ra, rb=rb, sag=sag, s=s, k=k):
                u = W.unit(W.unit(a) * math.sin((1 - t) * ang) + W.unit(b) * math.sin(t * ang) + 1e-6 * s)
                r = ra + (rb - ra) * t - sag * math.sin(math.pi * t) ** 0.85
                return (u + s * 0.13 * math.sin(math.tau * t + k)) * max(470, r)
            pts = [way(t) for t in np.linspace(0.02, 0.98, 60)]
            dom = W.TEAMS[(k * 2 + 1) % 3]
            if k % 4 != 3:
                ladder(w, pts, 64 + 9 * math.sin(k * 1.9), 10.5, dom, dom, k)
            else:
                cable(w, pts, 13, 3, dom, k)
            m = np.array(way(0.5))
            w.sow(m - W.unit(m) * 26, -W.unit(m), W.LEDGE)
            k += 1
    for j, c in enumerate(T.spread(22, 720, jitter=0.5)):       # and hanging alone, in the shape of trees that have gone
        near = max(float(c @ f) for f in feet)
        if near > math.cos(0.26):
            continue
        dom = W.TEAMS[j % 3]
        o = T.round_about(c, j * 2.4)
        s = np.cross(c, o)
        top, low = 1105, 520 + 90 * (j % 3)
        r = 74 + 16 * math.sin(j)
        coil = [c * (top + (low - top) * t) + (o * math.cos(9.5 * t + j) + s * math.sin(9.5 * t + j)) * r * (0.35 + 0.65 * math.sin(math.pi * t) ** 0.5) for t in np.linspace(0, 1, 90)]
        if j % 3 == 0:
            cable(w, coil, 11, 2, dom, j)
        else:
            ladder(w, coil, 46, 8, dom, dom, j)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, trunk=W.TEAMS[1], bough=W.TEAMS[1], step=W.TEAMS[0], rim=W.TEAMS[0], cable=W.TEAMS[2], leaf=W.TEAMS[2])


F = T.spread(N, 719, jitter=0.4)
D0 = F[4]
E0 = F[sorted(range(N), key=lambda j: -float(F[j] @ D0))[1]]
M0 = W.unit(D0 + E0)
S0 = W.unit(np.cross(D0, E0))
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "loop": {"pos": (M0 * 740 + S0 * 460).tolist(), "target": (M0 * 740).tolist(), "fov": 90},
    "ride": {"pos": (M0 * 820 - W.unit(E0 - D0) * 190 + S0 * 70).tolist(), "target": (E0 * 840 + S0 * 30).tolist(), "fov": 94},
    "wood": {"pos": (D0 * 620 - S0 * 380).tolist(), "target": (D0 * 850 + S0 * 60).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Bottomrow", "membrane": "Walkingthedog", "cytoplasm": ("Snakegrass", "streams"), "sky": "Redwoods"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "RootCurtain", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Frond", "element": "Charge", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "AirPlant", "element": "Space", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Time"), ("Toucan", "Mass"), ("Draco", "Space"), ("Ant", "Time"), ("Raccoon", "Charge"), ("Gecko", "Space"), ("Butterfly", "Mass"))]
HIVES = [("Bee Hive", "Time")]
