"""Flat mud, laid down a grain at a time for longer than there have been eyes, and then pushed from one end.

Rock will bend if you are slow enough. Every layer was once the floor of a sea, and level. Where a river has cut across the folds, the same layers
stand in the wall on either side, each opposite its other half, and you can read the push in them like the edge of a rug against a door.
"""
import math

import numpy as np

import land
import world as W

KEY = "strata"
SEED = 1303
NAME = "Slow Enough to Bend"
DESCRIPTION = "Six mountain ranges of folded stone, cut clean through by canyons, with the same bright layers bending up and over and down again in every wall. Read them as you fly past, and slip in where the soft layer has worn away."
ORIGIN = {
    "maker": "a hide laid down a coat at a time and then crumpled",
    "today": "banded stone here lies level (Badlands, Arches)",
    "needs": "a layer that keeps its thickness while it bends",
}
H = W.frame([0.38, 0.55, 0.74], [0.8, -0.6, 0.0])
POLE = H[:, 1]
G0 = 456.0
BED = 47.0
SOFT = 4                                                         # the layer that wears away
N = land.noise(SEED, 2.0)
RANGES = 6
#         middle of each range round the axis, and half its width at the waist
SPAN = [(math.tau * k / RANGES + 0.12 * math.sin(2.3 * k), 0.30 + 0.05 * math.cos(1.7 * k)) for k in range(RANGES)]


def at(q, e):
    return POLE * math.cos(q) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.sin(q)


def fold(q, e):
    """How far the sea floor has been lifted here: tight folds at one end, long ones at the other, and one clean break."""
    s = 5.2 * q + 2.1 * q * q
    amp = 92 - 13 * math.cos(2 * q)
    drop = 58 if q > 1.78 + 0.12 * math.sin(e) else 0            # the fault
    return amp * math.sin(s + 0.28 * math.sin(e + 0.6)) + 26 * math.sin(0.5 * s + e) - drop


def crest(q, e):
    """What the weather has left."""
    u = (q - 1.57) / 1.12
    return G0 + 40 + 480 * max(0.0, 1 - u * u) ** 0.75 * (0.84 + 0.10 * math.sin(3.1 * q + 2 * e) + 0.05 * N(at(q, e)))


def bed(r, q, e):
    return int(math.floor((r - 640 - fold(q, e)) / BED))


HUE = (0, 3, 1, 3, 2, 3, 0, 1, 3, 2, 3, 1)


def colour(j):
    c = HUE[(j + 24) % 12]
    return W.BLUE if c == 3 else W.TEAMS[c]


def edge(k, z, q):
    e0, half = SPAN[k]
    return e0 + z * half * (0.86 + 0.14 * math.sin(4 * q + k)) * (0.62 + 0.38 * math.sin(q))


def walls(w):
    """Both sides of every range: each layer a line of long blocks that follows the bend."""
    for k in range(RANGES):
        for z in (1, -1):
            for j in range(-9, 10):
                if (j + 24) % 12 == SOFT:
                    continue
                Q = []
                for q in np.linspace(0.42, 2.72, 230):
                    e = edge(k, z, q)
                    r = 640 + fold(q, e) + BED * (j + 0.5)
                    Q.append((at(q, e) * r, G0 - 8 < r < crest(q, e) - 8, q, e))
                run = []
                for p, ok, q, e in Q + [(None, False, 0, 0)]:
                    if ok and (not run or np.linalg.norm(p - run[-1][0]) < 60):
                        run.append((p, q, e))
                        continue
                    if len(run) > 3:
                        P = W.resample(np.array([a for a, _q, _e in run]), 37)
                        for i in range(len(P) - 1):
                            m = (P[i] + P[i + 1]) / 2
                            d = W.unit(m)
                            side = np.cross(POLE, d)
                            n = W.unit(side * z)
                            g = W.unit(P[i + 1] - P[i])
                            n = W.unit(n - g * (n @ g))
                            hard = colour(j) is not W.BLUE and colour(j) != W.BLUE
                            w.part = "bed" if hard else "dull"
                            w.plate(m + n * (5 if hard else 0), n, g, (BED * math.sqrt(max(0.05, 1 - (g @ d) ** 2)) * 0.86, 13 if hard else 9, np.linalg.norm(P[i + 1] - P[i]) * 0.94), colour(j))
                    run = [(p, q, e)] if ok else []


def backs(w):
    """Over the top of each range, where the worn ends of the layers come up to the air in stripes."""
    for k in range(RANGES):
        for q in np.arange(0.44, 2.70, 0.049):
            a, b = edge(k, -1, q), edge(k, 1, q)
            e0 = (a + b) / 2
            r = crest(q, e0)
            wide = (b - a) * math.sin(q) * r
            m = max(1, int(wide / 44))
            for i in range(m):
                e = a + (b - a) * (i + 0.5) / m
                r = crest(q, e)
                if r < G0 + 8:
                    continue
                d = at(q, e)
                g = at(q + 0.01, e) * crest(q + 0.01, e) - at(q - 0.01, e) * crest(q - 0.01, e)
                s = np.cross(POLE, d)
                j = bed(r - 6, q, e)
                low = (j + 24) % 12 == SOFT
                n = W.unit(np.cross(g, s))
                n = n if n @ d > 0 else -n
                w.part = "back"
                w.plate(d * (r - (20 if low else 0)), n, W.unit(s), (0.049 * r * 0.93, 9, wide / m * 0.92), colour(j) if not low else W.BLUE)
                if (i + int(q * 100)) % 29 == 0:
                    w.sow(d * (r + 7), d, (W.LEDGE, W.BED, W.CLIMB)[(i + int(q * 100)) % 3])


def floor(w):
    """Canyon floors, river down the middle and the rubble of the soft layer along the foot of the walls."""
    for i, d in enumerate(W.fibonacci(2300) @ H.T):
        q = math.acos(max(-1, min(1, d @ POLE)))
        e = math.atan2(d @ H[:, 2], d @ H[:, 0])
        gap = 1e9
        for k in range(RANGES):
            mid = SPAN[k][0]
            u = (e - mid + math.pi) % math.tau - math.pi
            half = edge(k, 1, q) - mid if u > 0 else mid - edge(k, -1, q)
            gap = min(gap, (abs(u) - half) * math.sin(q) * G0)
        ends = q < 0.42 or q > 2.72
        if gap < 8 and not ends:
            continue
        river = gap > 58 and not ends and math.sin(gap * 0.13) > -0.2
        s = W.unit(np.cross(POLE, d))
        w.part = "river" if river else "floor"
        f = W.unit(np.cross(d, s))
        ring = ends and int(q * G0 / 30) % 3 == 0
        w.plate(d * (G0 - 15 + (0 if river else 4)), d, f if river else s, (24, 5, 29), W.TEAMS[0] if river and i % 3 == 0 else W.TEAMS[i % 3] if ring else W.BLUE)
        if i % (19 if river else 41) == 0:
            w.sow(d * (G0 - 6), d, W.WATER if river else W.BED)


def boulders(w):
    """What has fallen, and lies about under the walls with its stripes the wrong way up."""
    rng = np.random.default_rng(SEED + 4)
    for i in range(34):
        k = i % RANGES
        z = 1 if i % 2 else -1
        q = rng.uniform(0.7, 2.4)
        e = edge(k, z, q) + z * 0.085
        c = at(q, e) * (G0 + 16)
        n = W.unit(rng.normal(size=3))
        a, b = W.tangent_pair(n)
        w.part = "boulder"
        for j in range(3):
            w.plate(c + n * (j - 1) * 13, n, a, (32 - 5 * abs(j - 1), 11, 29 - 5 * abs(j - 1)), colour(i + 2 * j))


def birds(w):
    """Somebody has to go round and round on the warm air."""
    for i in range(9):
        q, e = 1.1 + 0.11 * i, math.tau * i / 9 + 0.5
        d = at(q, e)
        s = W.unit(np.cross(POLE, d))
        g = np.cross(d, s)
        c = d * (1040 + 40 * math.sin(3 * i))
        w.part = "kite"
        for z in (1, -1):
            for j in range(4):
                u = W.unit(s * z + d * (0.34 - 0.12 * j))
                w.plate(c + s * z * (11 + 21 * j) + d * (7 * j - 1.6 * j * j) - g * 4 * j, np.cross(u, g), u, (20 - 3.5 * j, 4, 20), W.TEAMS[i % 3] if j % 2 else W.TEAMS[(i + 1) % 3])
        w.plate(c, d, g, (8, 7, 44), W.BLUE)


def build(w):
    walls(w)
    backs(w)
    boulders(w)
    birds(w)
    floor(w)
    land.first(w, "bed", "dull", "kite", "back", "boulder", "river", "floor")


def canyon(k, q, h, on, look, fov=84):
    e = (SPAN[k][0] + SPAN[(k + 1) % RANGES][0] + (math.tau if k == RANGES - 1 else 0)) / 2
    d = at(q, e)
    return {"pos": (d * h).tolist(), "target": (at(q + on, e) * look).tolist(), "fov": fov, "up": d.tolist()}


def face(k, q, back, h, fov=82):
    e = edge(k, 1, q)
    d = at(q, e)
    s = W.unit(np.cross(POLE, d))
    return {"pos": (d * h + s * back).tolist(), "target": (d * (h - 10)).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 12, "radius": 1010, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "canyon": canyon(0, 0.95, 640, 0.7, 640),
    "high": canyon(2, 1.0, 900, 0.7, 760),
    "face": face(1, 1.5, 330, 700),
    "fault": face(3, 1.8, 300, 690),
    "end": canyon(4, 0.35, 700, 0.9, 640),
}
PARTS = {"nucleus": "Mountaintop", "membrane": "Onlysomuch", "cytoplasm": ("Bone", "streams"), "sky": "Eggtimers"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Willow", "element": "Mass", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ram", "Mass", 5), ("Swallow", "Space", 6), ("Jerboa", "Time", 5), ("Firefly", "Charge", 4))]
HIVES = []
