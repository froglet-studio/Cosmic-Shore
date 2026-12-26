"""Twelve hunters in a line, each one bigger than the last, and nothing left of them but jaws and backbone.

The jaws stand open across one winding lane, so the lane is a chase through gates that widen from a squeeze to a hall.
Each backbone arches over the lane from its own jaws towards the next. The teeth still sting.
"""
import math

import numpy as np

import setting
import world as W

KEY = "jaws"
SEED = 31
NAME = "Jaws"
DESCRIPTION = "Twelve pairs of jaws hang open in a line, each bigger than the last. Thread them all without touching a tooth, because every tooth still stings."
PARTS = {"nucleus": "DesertRose", "membrane": "Fangs", "cytoplasm": ("Splinter", "clumps"),
         "sky": "Elder"}
ORIGIN = {
    "maker": "twelve hunters that swam in line, each after the smaller one ahead, and lost their crystals there",
    "today": "a giant's body stands where its last crystal was taken, and its danger prisms stay dangerous (ECOSYSTEM 26.11)",
    "needs": "a body with hard and soft mass: when it falls the soft part withers and the jaws, teeth and backbone stay",
}
N = 12


def lane(t):
    a = t * math.tau * 0.97 + 2.2
    return (690 + 150 * t) * W.unit(np.array([math.cos(a), 0.46 * math.sin(t * math.tau * 1.9) + 0.10, math.sin(a)]))


def stand(i):
    """Where jaw i hangs along the lane: the gaps grow with the jaws."""
    return 0.02 + 0.93 * ((i + 0.2) / N) ** 0.90


def reach(i):
    return 92 + 158 * (i / (N - 1)) ** 1.15


def axes(t):
    c = lane(t)
    z = W.unit(lane(t + 0.004) - lane(t - 0.004))
    up = W.unit(c - z * float(c @ z))
    return c, np.cross(z, up), up, z


def owners():
    """Each jaw goes to the team with the least so far, biggest first, so the three sides match."""
    have, out = dict.fromkeys(W.TEAMS, 0.0), {}
    for i in reversed(range(N)):
        t = min(W.TEAMS, key=lambda q: have[q])
        out[i] = t
        have[t] += reach(i) ** 2.0
    return out


def jaw(w, i, dom):
    c, x, up, z = axes(stand(i))
    r = reach(i)

    def at(a, k, back=0.0):
        """a round the gape, k in jaw radii: an arch above and one below, hinged at the sides and swept back there."""
        s = math.sin(a)
        return c + x * r * k * math.cos(a) + up * r * k * s * (1.06 if s > 0 else 0.94) + z * r * (0.34 * abs(math.cos(a)) ** 1.6 + back)
    for top in (0, 1):
        a = np.linspace(0.13, math.pi - 0.13, 70) + math.pi * top
        w.part = "gum"
        w.rod([at(q, 1.12) for q in a], r * 0.13, r * 0.10, max(13, r * 0.105), dom, normal=z)
        w.part = "jaw"
        w.rod([at(q, 1.25, 0.03) for q in a], r * 0.07, r * 0.07, max(13, r * 0.12), W.BLUE, normal=z)
        w.part = "tooth"
        m = 6 if r > 150 else 4                                # a tooth narrows in steps
        steps = [((q + 0.05) / m, (q + 0.93) / m, 1.04 - 0.86 * q / (m - 1)) for q in range(m)]
        n = 13
        for row in (0, 1):                                     # the front row stands, one more lies ready behind it
            for j in range(n - (row > 0)):
                b = 0.24 + (math.pi - 0.48) * (j + 0.5 + 0.5 * (row > 0)) / n + math.pi * top
                size = 1 - 0.45 * abs(math.cos(b)) ** 1.5
                L = r * 0.44 * size * (1, 0.62)[row]
                root, tip = at(b, 1.01, 0.17 * row), at(b, 1.01 - L / r, 0.17 * row + (0.10, 0.30)[row])
                go = W.unit(tip - root)
                L = np.linalg.norm(tip - root)
                for f0, f1, wide in steps:
                    w.plate(root + go * L * (f0 + f1) / 2, z, go, (r * 0.20 * wide * size, max(4, r * 0.03), L * (f1 - f0)),
                            dom if row == 0 else W.BLUE, W.DANGER if row == 0 else W.PLAIN)
    w.part = "hinge"
    for m in (-1, 1):                                          # the knuckle each side, and the strut that held the jaw up
        k = c + x * m * r * 1.22 + z * r * 0.36
        w.add(k, W.frame(z, up), (r * 0.13, r * 0.13, r * 0.16), W.BLUE)
        head = c + up * r * 1.36 + z * r * 0.62
        w.rod([k + z * r * 0.16 + (head - k) * q + x * m * r * 0.24 * math.sin(math.pi * q) for q in np.linspace(0.06, 0.92, 12)], r * 0.085, r * 0.07, r * 0.16, dom, normal=z)
    w.sow(c + up * (r * 1.40 + 4), up, W.LEDGE)
    for m in (-1, 1):
        o = W.unit(x * m * 0.8 - up * 0.6)
        w.sow(c + o * (r * 1.42 + 3) + z * r * 0.25, o, W.BED)
    w.sow(c - up * (r * 1.36 + 4), -up, W.WATER)


def spine(w, i, dom):
    """Drum bones from the top of the skull, over the lane, thinning to nothing before the next jaws."""
    t0 = stand(i)
    t1 = stand(i + 1) if i < N - 1 else 0.985
    r = reach(i)
    w.part = "spine"
    pts = []
    for q in np.linspace(0, 1, 40):
        c, x, up, _z = axes(t0 + (t1 - t0) * (0.10 + 0.80 * q))
        r1 = r + ((reach(i + 1) if i < N - 1 else r) - r) * q
        pts.append(c + up * (r1 * (1.34 + 0.10 * math.sin(math.pi * q))) + x * r * 0.34 * math.sin(q * 4.4))
    pts = np.array(pts)
    if np.linalg.norm(pts, axis=1).max() > 1130:
        pts *= np.minimum(1, 1130 / np.linalg.norm(pts, axis=1))[:, None]
    gap = max(15, r * 0.135)
    P = W.resample(pts, gap)
    Z = W.unit(np.gradient(P, axis=0))
    m = len(P)
    for k in range(1, m):
        f = 1.05 - 0.75 * k / m
        up = W.unit(P[k] - Z[k] * float(P[k] @ Z[k]))
        x = np.cross(up, Z[k])
        g = r * 0.115 * f + 3
        w.add(P[k], W.frame(Z[k], up), (g, g, gap * 0.70), W.BLUE if k % 3 else dom)
        if k % 2:
            for o, L in ((up, 0.24), (W.unit(x - up * 0.5), 0.34), (W.unit(-x - up * 0.5), 0.34)):
                w.rod([P[k] + o * (g * 0.75 + 2), P[k] + o * (g * 0.75 + r * L * f) + Z[k] * r * 0.10 * f], g * 0.42, g * 0.30, 24, dom, normal=Z[k], taper=lambda q: 1.2 - 0.7 * q)
        if k % 5 == 3:
            w.sow(P[k] + up * (g + r * 0.26 * f + 6), up, W.LEDGE)


def lost(w):
    """Teeth that fell on the shore of the core, points up."""
    w.part = "lost"
    for k, d in enumerate(W.fibonacci(66)):
        u, v = W.tangent_pair(d)
        a = k * 1.9
        go = W.unit(d + (u * math.cos(a) + v * math.sin(a)) * 0.45)
        side = W.unit(np.cross(go, u * math.sin(a) + v * math.cos(a)))
        L = 34 + 22 * ((k * 5) % 7) / 6
        if k % 3 == 0:
            w.sow(d * 422, d, W.BASKET)
            continue
        for f0, f1, wide in ((0.02, 0.32, 1.0), (0.34, 0.64, 0.64), (0.66, 1.0, 0.30)):
            w.plate(d * 422 + go * L * (f0 + f1) / 2, side, go, (L * 0.52 * wide, 5, L * (f1 - f0)), W.TEAMS[k % 3] if k % 2 else W.BLUE)


def fry(w):
    """Everything small enough to have been chased by all twelve, still going the same way."""
    a = math.radians(34)
    e = setting.Empty(w, np.array([math.sin(a), 0.36, math.cos(a)]), 560)
    ahead = np.array([0.0, -1.0, 0.0])                                      # the way the lane winds
    way = lambda p: np.cross(ahead, p) + ahead * 330 * math.sin(p[0] / 230 + p[2] / 310)
    for k, L in enumerate(e.lines(20, way, 760, 100, 290)):
        setting.shoal(w, L, 62 + 22 * (k % 3), W.TEAMS[0] if k % 4 else W.BLUE, W.TEAMS[1] if k % 2 else W.TEAMS[2], seed=k)



def build(w):
    own = owners()
    for i in range(N):
        jaw(w, i, own[i])
    for i in range(N):
        spine(w, i, own[i])
    fry(w)
    lost(w)


def ride(t, ahead, lift=0.0, side=0.0, fov=82):
    c, x, up, _z = axes(t)
    return {"pos": (c + up * lift + x * side).tolist(), "target": lane(t + ahead).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 0.96, "centreOrigin": True, "fov": 48},
    "gates": ride(0.50, 0.13, 0, 0, 84),
    "small": ride(0.05, 0.14, 20, -30, 80),
    "side": ride(0.74, 0.07, 160, 520, 66),
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RockTripe", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.3},
    {"species": "Anemone", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "StarMoss", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.8},
    {"species": "Rosette", "element": "Time", "count": 10, "cap": 14, "sites": W.BASKET, "scale": 1.3},
    {"species": "GiantKelp", "element": "Space", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 2.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Shark", "Charge"), ("Shark", "Time"), ("Brittlestar", "Mass"), ("Clawfish", "Space"), ("Copepod", "Time"), ("Glasscud", "Mass"))]
HIVES = []
