"""Sweet peas and garden peas gone up the same netting, with the pods just splitting.

A pod is a boat with two hulls and a keel. The peas sit along one seam, each on its own short thread, largest in the middle,
and when the pod dries it wrings itself into a twist and throws them. Every leaf ends in a spring that has caught hold of
something. The flowers are a keel, two wings and a sail.
"""
import math

import numpy as np

import land
import detail
import world as W
import wood as T

KEY = "peapods"
SEED = 739
NAME = "Pea Pods"
DESCRIPTION = "Split pods like open boats with the peas still in a row inside, hanging among sails of flower on climbing stems. Run the length of a pod between the hull and the peas, then ride a spring to the next."
ORIGIN = {
    "maker": "living vines that climb by touch and sow by throwing",
    "today": "a crystal waits where it is until somebody comes",
    "needs": "a pod that wrings itself shut and flings its crystals across the cell when it is knocked",
}
N = 11


def pod(w, a, g, up, L, dom, pea, k, gape, wring=0.0):
    """a the stalk end, g its length, up the seam that opens. Two hulls hinged along the keel; peas along one of them."""
    s = np.cross(g, up)
    R = L * 0.155
    girth = lambda t: R * math.sin(math.pi * min(1, max(0, 0.03 + 0.95 * t))) ** 0.55 * (1 + 0.07 * math.cos(math.tau * 7 * t))
    bend = lambda t: a + g * L * t - up * L * 0.10 * math.sin(math.pi * t)

    def turn(v, t):
        q = wring * (t - 0.5)
        return v[0] * (s * math.cos(q) + up * math.sin(q)) + v[1] * (up * math.cos(q) - s * math.sin(q))
    for q in (-1, 1):
        th = q * gape

        def f(u, t, q=q, th=th):                                # u 0 at the keel, 1 at the seam
            b = -math.pi / 2 + q * math.pi * u * 0.97
            x, y = math.cos(b) * 0.80, math.sin(b) + 1.0
            x, y = x * math.cos(th) - -y * math.sin(th) * 1.0, y * math.cos(th) - x * math.sin(th)
            r = girth(t)
            return bend(t) + turn((x * r, (y - 1.0) * r), t)
        w.part = "hull"
        T.sheet(w, f, np.linspace(0.02, 1, 5), np.linspace(0, 1, 12), dom, thick=6)
        if q > 0:
            w.part = "pea"
            for i in range(6):
                t = 0.17 + 0.132 * i
                r = girth(t) * 0.60
                c = bend(t) + turn((0.05 * girth(t) + (0.5 * girth(t) if gape > 0.5 else 0), -0.12 * girth(t)), t)
                for z in range(3):
                    b0, b1 = math.pi * z / 3, math.pi * (z + 1) / 3
                    bm = (b0 + b1) / 2
                    m = 7 if z == 1 else 4
                    for v in range(m):
                        o = T.round_about(g, v * math.tau / m + 0.4 * z)
                        n = g * math.cos(bm) + o * math.sin(bm)
                        w.plate(c + n * r, n, np.cross(o, g), (r * 0.98, 6, r * math.sin(bm) * math.tau / m * 0.88), W.BLUE if (i + z + v + k) % 17 == 0 else pea)
                w.part = "pea"
    w.part = "cap"                                              # the calyx, and a thread at the tip
    for v in range(5):
        o = T.round_about(g, v * math.tau / 5)
        w.plate(a - g * 6 + o * 13, o, W.unit(o - g * 0.8), (13, 5, 32), pea)
    e = bend(1)
    w.rod([e, e + g * 24, e + g * 42 + up * 14], 6, 6, 20, dom, normal=up)


def spring(w, a, g, L, r, dom, turns=7):
    x, y = W.tangent_pair(g)
    w.part = "spring"
    w.rod([a + g * L * t + (x * math.cos(turns * math.tau * t) + y * math.sin(turns * math.tau * t)) * r * min(1, 5 * t) * (1 - 0.45 * t) for t in np.linspace(0, 1, 16 * turns // 2)], 6, 5, 15, dom, normal=g)


def blossom(w, c, g, up, S, dom, wing):
    """A sail folded up behind, two wings, and the keel between."""
    s = np.cross(up, g)
    w.part = "sail"
    f = lambda u, v: c + up * S * (0.06 + 1.02 * v) + s * u * S * 0.86 * math.sin(math.pi * (0.16 + 0.66 * v)) + g * S * (0.10 - 0.40 * v * v + 0.30 * abs(u) ** 1.5 - 0.22)
    T.sheet(w, f, (-1, -0.5, 0, 0.5, 1), (0, 0.36, 0.70, 1), dom, thick=5)
    w.part = "wing"
    for q in (-1, 1):
        f = lambda u, v, q=q: c + g * S * (0.10 + 0.80 * v) + s * q * S * (0.16 + 0.12 * math.sin(math.pi * v)) + up * S * ((u - 0.5) * 0.62 * math.sin(math.pi * (0.2 + 0.66 * v)) - 0.10 * v)
        T.sheet(w, f, (0, 0.5, 1), (0, 0.5, 1), wing, thick=5)
    w.part = "keel"
    for z in range(3):
        w.plate(c + g * S * (0.16 + 0.24 * z) - up * S * (0.16 - 0.09 * z * z * 0.5), s, W.unit(g + up * 0.4 * (z - 0.6)), (S * 0.20, 9, S * 0.25), W.BLUE)


def build(w):
    feet = T.spread(N, 739, jitter=0.4)
    k = 0
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        o = T.round_about(d, i * 1.8)
        s = np.cross(d, o)
        H = 690
        axis = lambda t: d * (T.FLOOR + 6 + H * t) + o * 62 * math.sin(5.2 * t + i) + s * 46 * math.sin(3.7 * t + 2 * i)
        w.part = "stem"
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 40)], lambda t: 15 - 7 * t, 5, 32, dom, thick=6, stagger=0.5)
        for j in range(8):
            t = 0.14 + 0.115 * j
            p = axis(t)
            a = j * math.pi + i + 0.35 * math.sin(j * 2.1)
            g = o * math.cos(a) + s * math.sin(a)
            w.part = "stipule"                                  # the pair of leaves that clasps the joint
            for q in (-1, 1):
                h = W.unit(np.cross(d, g) * q + g * 0.5 + d * 0.3)
                T.sheet(w, lambda u, v, h=h: p + h * (12 + 78 * v) + W.unit(np.cross(d, h)) * (u - 0.5) * 62 * math.sin(math.pi * (0.18 + 0.72 * v)) + d * (18 * v + 26 * (u - 0.5) ** 2), (0, 0.5, 1), (0, 0.5, 1), dom, thick=4)
            side = W.unit(np.cross(d, g))
            if j % 2 == 0:                                      # a pod on its stalk
                L = 252 + 40 * math.sin(k * 1.7)
                e = p + g * 92 + d * 34
                gg = W.unit(g * 0.86 - d * 0.36 + side * 0.35 * math.sin(k * 2.0))
                uu = W.unit(d - gg * (d @ gg))
                if np.linalg.norm(e) + 60 < 1130 and np.linalg.norm(e + gg * L) > 480:
                    w.part = "stalk"
                    w.rod([p + (e - p) * t + d * 16 * math.sin(math.pi * t) for t in np.linspace(0.1, 1, 6)], 9, 9, 24, dom, normal=side)
                    pod(w, e, gg, uu, L, W.TEAMS[0], W.TEAMS[2], k, (0.16, 0.62, 0.95)[k % 3], wring=(0.0, 0.5, 2.0)[k % 3])
            else:                                               # a leaf: two pairs of leaflets, then the spring
                w.part = "stalk"
                q_ = lambda t: p + g * 210 * t + d * (70 * t - 40 * t * t)
                w.rod([q_(t) for t in np.linspace(0.06, 1, 9)], 7, 7, 26, dom, normal=d)
                w.part = "leaflet"
                for z in (0.42, 0.80):
                    for q in (-1, 1):
                        h = W.unit(side * q + g * 0.45 + d * 0.15)
                        c = q_(z)
                        x = W.unit(np.cross(d, h))
                        T.sheet(w, lambda u, v, h=h, c=c, x=x: c + h * (8 + 92 * v) + x * (u - 0.5) * 66 * math.sin(math.pi * (0.14 + 0.78 * v)) + d * 22 * (abs(u - 0.5) - v * v * 0.6), (0, 0.5, 1), (0, 0.34, 0.68, 1), dom, thick=4)
                spring(w, q_(1.0), W.unit(g + d * 0.5), 150, 15, dom)
                if j in (3, 7) or (i + j) % 4 == 0:
                    e = p - g * 96 + d * 60
                    w.part = "stalk"
                    w.rod([p, p - g * 40 + d * 44, e], 7, 7, 26, dom, normal=side)
                    if np.linalg.norm(e) < 1060:
                        blossom(w, e, W.unit(-g + d * 0.1), W.unit(d + g * 0.1), 76, T.after(dom, 1 + (k % 2)), T.after(dom, 2 - (k % 2)))
            k += 1
        for j in range(3):
            b = T.ground(d, T.round_about(d, j * math.tau / 3 + i), 96, 2)
            w.sow(b, b, W.BED)
    for j, d in enumerate(T.spread(40, 740, jitter=0.5)):        # what has been thrown
        if max(float(d @ f) for f in feet) > math.cos(0.17):
            continue
        dom, r = W.TEAMS[j % 3], 21 + 5 * (j % 3)
        c = d * (T.FLOOR + r + 6)
        w.part = "pea"
        for z in range(3):
            bm = math.pi * (z + 0.5) / 3
            m = 7 if z == 1 else 4
            for v in range(m):
                o = T.round_about(d, v * math.tau / m + z)
                n = d * math.cos(bm) + o * math.sin(bm)
                w.plate(c + n * r, n, np.cross(o, d), (r * 0.98, 6, r * math.sin(bm) * math.tau / m * 0.88), dom)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, leaflet=W.TEAMS[0], stipule=W.TEAMS[0], pea=W.TEAMS[2], stem=W.TEAMS[1], stalk=W.TEAMS[1], spring=W.TEAMS[1], sail=W.TEAMS[1], wing=W.TEAMS[1])
    land.first(w, "cap")


SHOTS = {"whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48}}


def _shots():
    rec = []
    real = globals()["pod"]
    globals()["pod"] = lambda w, a, g, up, L, dom, pea, k, gape, wring=0.0: rec.append((a, g, up, L, gape))
    try:
        build(W.World(1))
    finally:
        globals()["pod"] = real
    a, g, up, L, _ = [r for r in rec if 0.9 < r[4] and 640 < np.linalg.norm(r[0]) < 900][1]
    m = a + g * L * 0.5
    s = np.cross(g, up)
    SHOTS["pod"] = {"pos": (m + up * 210 + s * 130 - g * 60).tolist(), "target": m.tolist(), "fov": 80}
    SHOTS["run"] = {"pos": (a - g * 60 + up * 60).tolist(), "target": (a + g * L).tolist(), "fov": 92}
    SHOTS["wood"] = {"pos": (m + s * 440 + up * 60).tolist(), "target": m.tolist(), "fov": 92}


_shots()
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Beanstalk", "cytoplasm": ("Helix", "beads"), "sky": "Veil"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
    {"species": "Allium", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Poppy", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Lupin", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Bee", "Time"), ("Ladybird", "Space"), ("Rootvole", "Mass"), ("Hare", "Time"), ("Hummingbird", "Space"))]
HIVES = [("Bee Hive", "Time")]
