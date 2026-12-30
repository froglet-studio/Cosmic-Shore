"""One tear, dried on a slip of glass: salt that has grown into ferns, with the core for the last of the wet.

A tear is mostly water and the water leaves first. The salt starts in a few places at once and grows arms, and the arms grow arms, always square to
one another, until each crystal runs into the next and has to stop. Every fern here was grown that way, by the rule, and none was drawn.
"""
import heapq
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "tear"
SEED = 1227
NAME = "Something in My Eye"
DESCRIPTION = "One tear, dried, and looked at a good deal closer than anybody meant you to. The water has gone and the salt has stayed, and grown ferns, every arm square to the last, until each one ran into its neighbour and there was no more room. The core is the part that is still wet. Nobody can tell from this what it was about. Go in by the gap at the front, along a trunk, off up a branch, and mind the eyelashes."
ORIGIN = {
    "maker": "salt, coming out of the last of the water by a rule",
    "today": "flora grow by a law of their own and stop where another stands (FLORA GROWTH)",
    "needs": "a drying cell: a structure that grows inward from the wall as the world's water goes, and melts back when it returns",
}
OUTER, LASH, INNER = W.TEAMS
FRONT = W.unit([0.22, 0.30, 1.0])
GAP = 0.60                                                                   # how much of the outer shell has not dried yet


def ferns(w, seeds, R, dom, part, step, pace, near, seed, hole=0.0, size=1.0):
    """Every crystal grows at once. Four arms from each seed; arms grow arms square to themselves, slower at every remove."""
    rng = np.random.default_rng(seed)
    cell = near * 1.55
    taken = {}
    heap, n = [], 0

    def close(p, who, root):
        k = tuple((p // cell).astype(int))
        for x in range(-1, 2):
            for y in range(-1, 2):
                for z in range(-1, 2):
                    for q, o, c in taken.get((k[0] + x, k[1] + y, k[2] + z), ()):
                        if o not in who and np.linalg.norm(p - q) < (near if c == root else near * 1.55):
                            return True
        return False

    def take(p, who, root):
        taken.setdefault(tuple((p // cell).astype(int)), []).append((p, who, root))

    ids = 0
    for root, (d, a) in enumerate(seeds):
        d = W.unit(d)
        x, y = W.tangent_pair(d)
        for q in range(4):
            g = x * math.cos(a + q * math.pi / 2) + y * math.sin(a + q * math.pi / 2)
            ids += 1
            heapq.heappush(heap, (0.0, n, d * R, g, 0, ids, (ids,), 0, root))
            n += 1
    out = []
    while heap:
        t, _, p, g, lvl, me, kin, i, root = heapq.heappop(heap)
        s = step * (1.0, 0.9, 0.8)[lvl]
        q = W.unit(p + g * s) * R
        g2 = W.unit((q - p) - W.unit(q) * ((q - p) @ W.unit(q)))
        if hole and math.acos(max(-1, min(1, W.unit(q) @ FRONT))) < hole:
            continue
        if i > 0 and close(q, kin, root) or i > 90:
            continue
        take(q, me, root)
        out.append((p, q, lvl, i))
        n += 1
        heapq.heappush(heap, (t + s / pace[lvl], n, q, g2, lvl, me, kin, i + 1, root))
        if lvl < 2 and i % 2 == (0 if lvl else 1):
            side = np.cross(W.unit(q), g2)
            for m in (-1, 1):
                ids += 1
                n += 1
                heapq.heappush(heap, (t + s / pace[lvl] + rng.uniform(0, 12), n, q, side * m, lvl + 1, ids, (ids, me), 0, root))
    for p, q, lvl, i in out:
        c, g = (p + q) / 2, W.unit(q - p)
        o = W.unit(c)
        long = np.linalg.norm(q - p)
        w.part = (part + " trunk", part + " branch", part + " twig")[lvl]
        wide, tall = ((44, 70), (25, 42), (16, 24))[lvl]
        if lvl and i == 0:                                                   # leave the trunk its width
            c, long = c + g * long * 0.16, long * 0.68
        w.plate(c + o * tall * 0.3 * size, o, g, (wide * size, tall * size, long * 0.955), W.BLUE if lvl == 0 else dom)
    for d, a in seeds:                                                       # where each one started: a stepped pyramid, hollow at the top
        d = W.unit(d)
        x, y = W.tangent_pair(d)
        g, h = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        for k in range(4):
            r = (62 - 12 * k) * size
            w.part = part + " heart"
            for s, u in ((g, h), (h, -g), (-g, -h), (-h, g)):
                w.plate(d * (R + (46 + 17 * k) * size) + s * r, d, u, (13 * size, 15 * size, 2 * r * 0.92 - 6), W.BLUE if k == 3 else dom)


def tide(w):
    """The edge of what is still wet: rings where the drop stood a while and then drew in."""
    x, y = W.tangent_pair(FRONT)
    for k, (a, dom, wide) in enumerate(((GAP - 0.035, W.BLUE, 24), (GAP - 0.085, OUTER, 13), (GAP - 0.118, W.BLUE, 9))):
        n = int(math.tau * 915 * math.sin(a) / 46)
        L = []
        for j in range(n):
            f = math.tau * j / n
            b = a + 0.018 * math.sin(3 * f + k) + 0.012 * math.sin(7 * f)
            L.append((FRONT * math.cos(b) + (x * math.cos(f) + y * math.sin(f)) * math.sin(b)) * (915 + 8 * k))
        w.part = "tide"
        w.rod(np.array(L + [L[0]]), wide, 24 - 5 * k, 46, dom, normal=W.unit)


def lash(w, mid, along, bow, long, r):
    """An eyelash: a hollow hair with a root like a bulb, tapering to nothing, roofed with scales."""
    mid, along = np.asarray(mid, float), W.unit(along)
    bow = W.unit(np.asarray(bow, float) - along * (np.asarray(bow, float) @ along))
    L = W.resample(np.array([mid + along * s * long + bow * (0.42 * long * s * s) for s in np.linspace(-0.5, 0.5, 60)]), 44)
    n = len(L) - 1
    for i in range(n):
        t = i / n
        g = W.unit(L[i + 1] - L[i])
        x, y = W.tangent_pair(g)
        q = r * (1.55 - 5.5 * t if t < 0.10 else 1.0 - 0.72 * ((t - 0.10) / 0.90) ** 1.6)
        k = max(6, int(math.tau * q / 44))
        for j in range(k):
            f = math.tau * (j + 0.5 * (i % 2)) / k
            o = x * math.cos(f) + y * math.sin(f)
            c = (L[i] + L[i + 1]) / 2 + o * q
            if 430 < np.linalg.norm(c) < 1150:
                w.part = "lash"
                w.plate(c, W.unit(o - g * 0.22), g, (math.tau * q / k * 0.86, 15, 41), W.BLUE if i % 7 == 6 else LASH)


def grains(w):
    """Salt that never joined in: small hollow cubes, and crosses."""
    e = setting.Empty(w, FRONT, 300)
    for k, p in enumerate(e.places(26, 84, 210)):
        n = W.unit(np.array([math.sin(3 * k), math.cos(2 * k), math.sin(5 * k + 1)]))
        x, y = W.tangent_pair(n)
        s = 27 + 13 * ((k * 0.618) % 1)
        w.part = "grain"
        if k % 2:
            for z in (n, -n, x, -x, y, -y):
                u = y if abs(z @ x) > 0.5 else x
                w.plate(p + z * s, z, u, (s * 1.35, 9, s * 1.35), (OUTER, INNER, W.BLUE)[(k // 2) % 3])
        else:
            for q in range(4):
                g = x * math.cos(q * math.pi / 2) + y * math.sin(q * math.pi / 2)
                w.plate(p + g * s * 1.1, n, g, (17, 17, s * 1.6), INNER if k % 4 else OUTER)


def build(w):
    c = 1 / math.sqrt(3)
    x, y = W.tangent_pair(FRONT)
    turn = np.array([x, y, FRONT]).T
    lash(w, FRONT * 700 + x * 330 - y * 250, x * 0.45 + y, x * 0.8 + FRONT * 0.7, 1100, 76)
    lash(w, -FRONT * 640 + x * 60 - y * 330, x - 0.25 * y + 0.12 * FRONT, -y - FRONT * 0.4, 1150, 72)
    lash(w, -x * 700 + y * 230 - FRONT * 120, y * 0.5 + FRONT, -x + 0.3 * y, 1080, 72)
    lash(w, -FRONT * 330 + x * 640 + y * 420, y - 0.7 * x + 0.3 * FRONT, x + y, 920, 66)
    lash(w, FRONT * 200 - x * 640 - y * 520, FRONT * 0.8 + x * 0.6 - y * 0.2, -y - x, 920, 66)
    out = [(turn @ np.array(v), 0.3 + 0.7 * i) for i, v in enumerate(((1, 0.15, 0.1), (-1, 0.1, 0.2), (0.1, 1, 0.1), (-0.1, -1, 0.15), (0.1, 0.05, -1)))]
    ferns(w, out, 905, OUTER, "fern", 58, (1.0, 0.50, 0.26), 66, 3, hole=GAP)
    inn = [(turn @ np.array(v, float), 0.2 + 0.9 * i) for i, v in enumerate(((0.12, 0.1, 1), (0.9, 0.2, -0.6), (-0.8, 0.5, -0.55), (0.05, -0.95, -0.5)))]
    ferns(w, inn, 560, INNER, "frond", 62, (1.0, 0.55, 0.20), 86, 5, size=0.80)
    tide(w)
    grains(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 740), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lash", "fern trunk", "frond trunk", "fern branch", "frond branch", "tide", "fern twig")
    room.open_starts(w)


def eye(p, q, fov=92, up=None):
    up = W.tangent_pair(FRONT)[1] if up is None else up
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_x, _y = W.tangent_pair(FRONT)
SHOTS = {
    "whole": eye(FRONT * 1140, FRONT * 0, 112),
    "between": eye(_x * 735 + FRONT * 60, -FRONT * 560 + _x * 560, 104, _x),
    "outside": eye(-FRONT * 780 + _x * 780, -FRONT * 500 + _y * 160, 100),
    "gap": eye(FRONT * 690 + _y * 430 + _x * 120, -FRONT * 120 - _x * 260, 104),
}
PARTS = {"nucleus": "Cementmixer", "membrane": "Ammonites", "cytoplasm": ("Salt", "layers"), "sky": "Umbrellas"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "FrostFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Willow", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crocodile", "Mass"), ("Midge", "Space"), ("Turtle", "Time"), ("Kitten", "Charge"))]
HIVES = []
