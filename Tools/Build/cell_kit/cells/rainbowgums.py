"""Rainbow gums: trees that take their coats off in ribbons, and are a different colour under each.

A gum sheds its bark in strips the length of the trunk. What shows is bright and young, and ages through other colours, and
since no two strips came away on the same day the trunk is painted top to bottom in flames. The strips hang on by one end,
curl, swing out over the drop, and catch in the next tree.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "rainbowgums"
SEED = 761
NAME = "Rainbow Gums"
DESCRIPTION = "Gum trees painted in long flames of colour, shedding their bark in ribbons as wide as a road. The ribbons curl off the trunks and swing from tree to tree. Fly under the loops, or ride one from end to end."
ORIGIN = {
    "maker": "living trees that shed a coat every year, never all of it on the same day",
    "today": "a prism keeps the team it was laid with until somebody takes it",
    "needs": "bark that changes sides as it ages, so that a trunk is a record of who passed and when",
}
N = 11
TOP = 640


def ribbon(w, f, side, n, wide, dom, under):
    """A strip of bark down the curve f(t), its faces cupped, its last turn curled."""
    pts = [np.asarray(f(t), float) for t in np.linspace(0, 1, n + 1)]
    ts = np.linspace(0, 1, n + 1)

    def surf(u, j):
        a, b = pts[max(0, j - 1)], pts[min(n, j + 1)]
        g = W.unit(b - a)
        s = W.unit(side - g * (side @ g))
        return pts[j] + s * (u - 0.5) * wide * (1 - 0.45 * ts[j] ** 3) + np.cross(g, s) * wide * 0.18 * (2 * u - 1) ** 2
    T.sheet(w, surf, (0, 0.5, 1), range(n + 1), lambda i, j: under if i else dom, thick=5)


def build(w):
    feet = T.spread(N, 761, jitter=0.3)
    tree = []
    for i, d in enumerate(feet):
        x, y = W.tangent_pair(d)
        lean = T.round_about(d, i * 1.9)
        axis = lambda h, d=d, lean=lean, i=i: d * (T.FLOOR + h) + lean * 40 * math.sin(h * 0.0045 + i)
        rad = lambda h: 58 - 0.040 * h + 34 * math.exp(-h / 70)
        own = W.TEAMS[i % 3]
        tree.append((d, x, y, axis, rad, own))
        rng = np.random.default_rng(761 + i)
        when = rng.random((14, 9))
        off = rng.integers(0, 6, 14)

        def coat(k, s, own=own, when=when, off=off):            # each strip came away on a day of its own
            q = when[s, min(8, (k + off[s]) // 6)]
            return own if q < 0.52 else T.after(own) if q < 0.80 else T.after(own, 2)
        w.part = "trunk"
        T.stem(w, [axis(h) for h in np.linspace(2, TOP, 26)], lambda t: rad(TOP * t), 14, 40, coat, thick=8, long=0.96,
               flute=lambda t, a, i=i: 1 + 0.42 * math.exp(-9 * t) * math.cos(5 * a + i))
    for i, (d, x, y, axis, rad, own) in enumerate(tree):
        o_ = lambda a: x * math.cos(a) + y * math.sin(a)
        for j in range(4):                                      # strips still hanging by their tops
            h = 590 - 95 * j
            a = i + j * 2.1
            o = o_(a)
            L = (330, 250, 290, 200)[j]
            out = (120, 90, 140, 80)[(i + j) % 4]
            s = np.cross(d, o)

            def f(t):
                if t < 0.72:
                    q = t / 0.72
                    return axis(h - L * q) + o * (rad(h - L * q) + 8 + out * q ** 1.5) + s * 24 * math.sin(3 * q + j)
                q = (t - 0.72) / 0.28 * 4.3                     # the curl at the end
                r = 44 - 5.5 * q
                m = axis(h - L) + o * (rad(h - L) + 8 + out) + s * 24 * math.sin(3 + j)
                return m + o * 44 - o * r * math.cos(q) - d * r * math.sin(q)
            w.part = "ribbon"
            dom = T.after(own, 1 + j % 2)
            ribbon(w, f, s, 17, 46, dom, dom)
        near = sorted((e for e in range(N) if e != i), key=lambda e: -float(d @ tree[e][0]))[:2]
        for z, e in enumerate(near):                            # and long ones caught in the neighbours
            if z and e > i:
                continue
            d2, _x, _y, ax2, rad2, _o = tree[e]
            g = W.unit(d2 - d)
            p, q = axis(600 - 130 * z), ax2(430 - 120 * z)
            p, q = p + g * (rad(560) + 6), q - g * (rad2(400) + 6)
            f = lambda t: (p + (q - p) * t) * 1.0 - W.unit(p + q) * (150 + 40 * z) * 4 * t * (1 - t) * (1 - 0.25 * math.sin(6 * t)) + W.unit(p + q) * 0
            g2 = lambda t: W.unit(f(t)) * max(T.FLOOR + 34, np.linalg.norm(f(t)))
            w.part = "swag"
            dom = T.after(own, 1 + z)
            ribbon(w, g2, np.cross(W.unit(p + q), W.unit(q - p)), 26, 50, dom, dom)
        for j in range(4):                                      # the crown: boughs, and sickle leaves hung edge to the sun
            a = j * math.pi / 2 + i * 0.7
            g = o_(a)
            p = axis(TOP - 12)
            f = lambda t: W.unit(p + g * 260 * t) * min(1120, np.linalg.norm(p) + 95 * math.sin(1.5 * t))
            w.part = "bough"
            T.stem(w, [f(t) for t in np.linspace(0.05, 1, 10)], lambda t: 19 - 13 * t, 5, 34, own, thick=7, stagger=0.5)
            for z in range(9):
                t = 0.42 + 0.58 * (z // 3) / 2
                c = np.array(f(t))
                u = W.unit(c)
                s = np.cross(u, g) * (z % 3 - 1)
                k = W.unit(-u + s * 0.55 + g * (0.35 if z % 2 else -0.1))
                n = W.unit(np.cross(k, u) + g * 0.2)
                L = 78 + 16 * math.sin(z * 2.3 + j)
                w.part = "leaf"
                T.sheet(w, lambda v, b: c + s * 14 + k * L * b + n * 0 + np.cross(n, k) * ((v - 0.5) * 24 * math.sin(math.pi * (0.14 + 0.80 * b)) + 20 * b * b), (0, 1), np.linspace(0.04, 1, 4), T.after(own, 1 + j % 2), thick=4)
        for j in range(3):                                      # old bark on the ground, rolled up like letters
            a = i * 0.9 + j * math.tau / 3
            o = T.round_about(d, a)
            c = T.ground(d, o, 185, 56)
            u = W.unit(c)
            s = W.unit(np.cross(u, o) + o * 0.5 * math.sin(i + j))
            v = np.cross(u, s)
            w.part = "scroll"
            T.sheet(w, lambda q, b: c + s * (b - 0.5) * 130 + (u * math.cos(q) + v * math.sin(q)) * (33 - 2.6 * q), np.linspace(0.5, 7.6, 11), (0, 0.5, 1), T.after(own, j), thick=4)
            b = T.ground(d, T.round_about(d, a + 1.05), 128, 2)
            w.sow(b, b, W.BED)
        w.sow(axis(300) + o_(i + 4.4) * (rad(300) + 8), o_(i + 4.4), W.LEDGE)


D0 = T.spread(N, 761, jitter=0.3)[2]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "trunk": {"pos": (D0 * 720 + X0 * 330 + Y0 * 80).tolist(), "target": (D0 * 730).tolist(), "fov": 84},
    "up": {"pos": (D0 * 520 + Y0 * 210 - X0 * 60).tolist(), "target": (D0 * 940).tolist(), "fov": 96},
    "wood": {"pos": (D0 * 800 - X0 * 520).tolist(), "target": (D0 * 700 + Y0 * 60).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Behindtheears", "membrane": "Weatherworks", "cytoplasm": ("Onceuponatime", "pillars"), "sky": "Redwoods"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "BirdOfParadise", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Cycad", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "FallFern", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SugarGlider", "Time"), ("SugarGlider", "Space"), ("Gecko", "Charge"), ("Hummingbird", "Time"), ("Butterfly", "Charge"), ("LeafInsect", "Mass"), ("Armadillo", "Mass"))]
HIVES = [("Bee Hive", "Charge")]
