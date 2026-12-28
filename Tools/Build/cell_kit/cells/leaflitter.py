"""The forest floor at the size of a beetle: fallen leaves the length of a street, eaten down to their veins.

Fungi and grazers take the soft of a leaf first and the veins last, so a leaf on the ground becomes lace. The veins are
grown as a leaf grows them (each reaches for blade no other vein feeds), then tied across, which is what makes a net
and not a tree. Four kinds fell here: beech, oak, maple and ginkgo, whose veins only ever fork and never tie.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "leaflitter"
SEED = 71
NAME = "Leaf Skeletons"
DESCRIPTION = "Fallen leaves as big as fields, eaten down to a lace of veins. Skim along a midrib, then drop through a torn hole to the leaf below."
ORIGIN = {
    "maker": "plants that dropped their leaves, and grazers that ate the soft between the veins and left the veins",
    "today": "a withered limb leaves its prisms as food, and grazers eat plain mass before shielded (ECOSYSTEM.md 26.2)",
    "needs": "a grown plant that drops a whole leaf as one drifting body, whose thin prisms are eaten first and whose veins last",
}


def polar_leaf(lobes, middle, base):
    """An outline from lobes (angle from the tip, reach, half width) round a point `middle` up the leaf."""
    a = np.linspace(-math.pi + 0.05, math.pi - 0.05, 240)
    r = np.full(len(a), base)
    for at, L, wide in lobes:
        for s in ((1, -1) if at else (1,)):
            r = np.maximum(r, L * np.maximum(0, 1 - np.abs(a - s * at) / wide) ** 0.85)
    return np.column_stack([np.sin(a) * r, middle + np.cos(a) * r])


def sided(half):
    y = np.linspace(0.02, 1, 120)
    x = half(y)
    return np.vstack([np.column_stack([x, y]), np.column_stack([-x, y])[::-1]])


KINDS = {
    "beech": sided(lambda y: 0.27 * np.sin(math.pi * y ** 0.86) ** 0.85 + 0.008 * np.cos(math.tau * 11 * y)),
    "oak": sided(lambda y: (0.07 + 0.25 * y ** 0.8) * np.sin(math.pi * y ** 1.25) ** 0.5 * (1 + 0.36 * np.cos(math.tau * 4.2 * y + 0.6))),
    "maple": polar_leaf([(0, 0.70, 0.55), (0.92, 0.66, 0.50), (1.85, 0.46, 0.45)], 0.30, 0.17),
    "ginkgo": np.vstack([[0, 0.05], [[math.sin(a) * r, 0.05 + math.cos(a) * r] for a in np.linspace(-1.12, 1.12, 120)
                                     for r in [0.88 * (1 - 0.42 * math.exp(-(a / 0.09) ** 2)) + 0.012 * math.sin(26 * a)]]]),
}


def inside(poly, p):
    x, y = p[:, 0][:, None], p[:, 1][:, None]
    a, b = poly, np.roll(poly, -1, 0)
    cross = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12) + a[:, 0])
    return cross.sum(1) % 2 == 1


def veins(rng, kind, L):
    """(Wood in the leaf's own plane, ties between veins, outline), in units of the cell."""
    poly = KINDS[kind] * L
    lo, hi = poly.min(0), poly.max(0)
    g = rng.uniform(lo, hi, (4200, 2))
    g = g[inside(poly, g)]
    holes = [g[rng.integers(0, len(g))] for _ in range(2)]
    for h in holes:                                            # where something bigger than a mite has been
        if abs(h[0]) > 40:
            g = g[np.hypot(*(g - h).T) > 52]
    g = g[:900]
    goals = np.column_stack([g, np.zeros(len(g))])
    step = 23.0
    if kind == "ginkgo":
        start = [np.array([0, 0.05 * L + step * k, 0]) for k in range(2)]
        wood = T.reach(rng, start, goals, step, kill=1.0, hold=0.9, shy=0.62)
        return wood, [], poly
    top = 0.95 * L if kind != "maple" else 0.92 * L
    start = [np.array([0, 0.03 * L + step * k, 0]) for k in range(int(top * 0.94 / step))]
    wood = T.reach(rng, start, goals, step, kill=1.0, hold=0.45, shy=0.70)
    P = wood.P
    D = np.linalg.norm(P[:, None] - P[None], axis=2)
    ties, count = [], np.zeros(len(P), int)
    for i in np.argsort(wood.load, kind="stable"):
        for j in np.argsort(D[i])[1:9]:
            if not step * 0.8 < D[i, j] < step * 1.9 or count[i] >= 1 or count[j] >= 2:
                continue
            if wood.parent[i] == j or wood.parent[j] == i or wood.parent[i] == wood.parent[j]:
                continue
            m = (P[i] + P[j]) / 2
            if any(np.linalg.norm(m - (P[a] + P[b]) / 2) < step * 0.55 for a, b in ties):
                continue
            ties.append((i, j))
            count[i] += 1
            count[j] += 1
            break
    return wood, ties, poly


def leaf(w, kind, centre, along, normal, L, dom, curl, rng):
    along = W.unit(along - normal * np.dot(along, normal))
    side = np.cross(along, normal)
    wood, ties, poly = veins(rng, kind, L)
    f1, f2 = rng.uniform(0, 6, 2)

    def lay(p):
        x, y = p[0], p[1] - L / 2
        z = curl * (y / L * 2) ** 2 * L * 0.16 + abs(curl) * (x / L * 2) ** 2 * L * 0.20 + 9 * math.sin(x / 46 + f1) + 9 * math.sin(y / 58 + f2)
        return centre + along * y + side * x + normal * z
    face = normal
    P = np.array([lay(p) for p in wood.P])
    flat = T.Wood(P, wood.parent, wood.load, wood.kids)
    w.part = "vein"
    T.limbs(w, flat, lambda q: 4.2 + 1.75 * q ** 0.55, dom, face=lambda c: face, flat=0.6, fill=0.92)
    w.part = "stalk"
    w.rod([lay((26 * s * s, 0.03 * L - L * 0.30 * s)) + normal * 34 * s * s for s in np.linspace(0, 1, 9)], 13, 10, 24, dom, normal=normal, taper=lambda t: 0.9 + 0.5 * t ** 4)
    w.part = "tie"
    for i, j in ties:
        w.add((P[i] + P[j]) / 2, W.frame(P[j] - P[i], face), (4.0, 2.6, np.linalg.norm(P[j] - P[i]) * 0.72), dom)
    w.part = "blade"                                            # what the grazers have not reached yet, in one patch
    keep = P[rng.integers(len(P) // 3, len(P))]
    for n in range(1, len(P)):
        if np.linalg.norm(P[n] - keep) > L * 0.26:
            continue
        v = W.unit(P[n] - P[wood.parent[n]])
        s = np.cross(face, v)
        for m in (-1, 1):
            w.plate((P[n] + P[wood.parent[n]]) / 2 + s * m * 10.5, face + s * m * 0.12, v, (12, 1.8, 19), W.BLUE if (n + m) % 4 == 0 else dom)
    w.part = "edge"
    if kind != "ginkgo":
        q = W.resample([lay(p) for p in poly], 21)
        gone = rng.uniform(0, 6)
        for k in range(len(q) - 1):
            if math.sin(k * 0.21 + gone) > -0.72:
                w.add((q[k] + q[k + 1]) / 2, W.frame(q[k + 1] - q[k], face), (6.0, 3.0, 18.5), W.BLUE)
    for n in range(3, len(P), max(1, len(P) // 5)):
        w.sow(P[n] + normal * 7, normal, W.CLIMB)
    return P


def rest(w):
    """What else falls: winged maple seeds, acorn cups, twigs, on the shore of the core."""
    for k, d in enumerate(T.spread(46, 5, jitter=0.9)):
        dom = W.TEAMS[k % 3]
        a = k * 2.4
        o = T.round_about(d, a)
        s = np.cross(d, o)
        at = d * (T.FLOOR + 16)
        w.part = "litter"
        if k % 3 == 0:                                         # a pair of winged seeds
            for m in (-1, 1):
                g = W.unit(o * m + s * 0.55 + d * 0.25)
                h = np.cross(d, g)
                w.plate(at + g * 12, d, g, (15, 11, 17), W.BLUE)
                for j in range(5):
                    w.plate(at + g * (29 + 16 * j) + h * m * (4 + 1.2 * j * j), W.unit(d + h * 0.3), g + h * m * (0.05 + 0.14 * j), (15 + 7 * j - 1.4 * j * j, 2.5, 14.5), dom)
        elif k % 3 == 1:                                       # an acorn's cup, open to the sky
            for row, (r, z) in enumerate(((15, 4), (25, 15), (29, 29))):
                n = 8 + 3 * row
                for j in range(n):
                    q = T.round_about(d, (j + 0.5 * row) * math.tau / n + a)
                    w.plate(at + d * (z - 8) + q * r, W.unit(q - d * (1.0 - 0.45 * row)), np.cross(d, q), (12, 4, math.tau * r / n * 0.84), dom if row < 2 else W.BLUE)
            w.sow(at + d * 2, d, W.BASKET)
        else:                                                  # a twig with its buds
            p = lambda t: T.ground(d, W.unit(o + s * 0.25 * math.sin(4 * t + k)), 170 * (t - 0.5), 14 + 8 * math.sin(5 * t + k))
            w.rod([p(t) for t in np.linspace(0, 1, 10)], 9, 9, 22, dom, taper=lambda t: 1.2 - 0.6 * t)
            for j in range(4):
                q = p(0.2 + 0.2 * j)
                g = W.unit(o + s * (1 if j % 2 else -1) * 1.1 + d * 0.5)
                w.rod([q + g * (6 + 34 * t) for t in (0, 0.5, 1)], 5.5, 5.5, 18, dom)
                w.plate(q + g * 49, d, g, (8, 8, 11), W.BLUE)
        b = T.ground(d, s, 66, 2)
        w.sow(b, b, W.BED)


PLACE = T.spread(26, 9, jitter=0.35)


def build(w):
    names = ("maple", "beech", "oak", "ginkgo")
    for k, d in enumerate(PLACE):
        kind = names[k % 4]
        L = {"maple": 470, "beech": 520, "oak": 520, "ginkgo": 400}[kind]
        r = (840, 640, 980, 740)[(k * 3) % 4]
        o = T.round_about(d, k * 2.4)
        tilt = 0.30 + 0.25 * math.sin(k * 1.7)
        n = W.unit(d * math.cos(tilt) + o * math.sin(tilt))
        leaf(w, kind, d * r, T.round_about(d, k * 2.4 + 1.2 + 0.8 * math.sin(k)), n, L, W.TEAMS[k % 3], -0.9 if k % 5 else 0.8, w.rng)
    rest(w)


A = PLACE[4]
UA, VA = W.tangent_pair(A)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1130, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "lace": {"pos": (A * 1080 + UA * 120).tolist(), "target": (A * 780).tolist(), "fov": 74},
    "rib": {"pos": (A * 900 + UA * 330).tolist(), "target": (A * 760 - UA * 120).tolist(), "fov": 80},
    "floor": {"pos": (W.unit(PLACE[7] + UA * .3) * 560).tolist(), "target": (W.unit(PLACE[7] + VA * .8) * 560).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Abitofftheside", "membrane": "Beetlemarch", "cytoplasm": ("Sprig", "clumps"), "sky": "Fairyring"}
FLORA = [
    {"species": "Morel", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.8},
    {"species": "LanternCap", "element": "Time", "count": 18, "cap": 26, "sites": W.BED, "scale": 1.6},
    {"species": "GhostBells", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Earthstar", "element": "Mass", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 0.5},
    {"species": "MapLichen", "element": "Time", "count": 18, "cap": 26, "sites": W.CLIMB, "scale": 1.5},
    {"species": "StarMoss", "element": "Space", "count": 20, "cap": 28, "sites": W.CLIMB, "scale": 1.7},
    {"species": "DevilsFingers", "element": "Charge", "count": 6, "cap": 10, "sites": W.BED, "scale": 1.1},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Mass"), ("Beetle", "Space"), ("Beetle", "Time"), ("PeacockSpider", "Charge"), ("Rootvole", "Time"), ("Silkmoth", "Time"))]
HIVES = []
