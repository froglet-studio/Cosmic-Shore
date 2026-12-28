"""A rookery in February: bare elms, and the wind going through a town of sticks.

Nothing hides a nest in winter. Each is a heap that has been added to for years, stolen from next door as often as not,
and the oldest are big enough to lie down in. In the evening the whole town goes up at once and turns on itself in a
wheel before it settles.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "rookery"
SEED = 797
NAME = "The Rookery"
DESCRIPTION = "Bare winter elms with a town of stick nests in their tops, and the whole town on the wing. Thread the fans of twigs, drop into an old nest as wide as a yard, and join the wheel of birds round the core."
ORIGIN = {
    "maker": "birds, over many winters, with sticks they mostly stole from each other",
    "today": "a hive is built by one kind of creature and stays its own",
    "needs": "a nest any creature can take a piece from to mend its own",
}
N = 10


def nest(w, c, up, R, dom, lining, k):
    """A bowl of sticks: courses laid round it, each stick tipped across the one below, and ends poking out of the rim."""
    x, y = W.tangent_pair(up)
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    w.part = "stick"
    for z in range(6):
        q = 1.50 + 0.25 * z                                     # from the rim to the floor
        r, h = R * math.sin(q), R * 0.78 * math.cos(q)
        n = max(4, int(round(math.tau * r / (R * 0.62))))
        for i in range(n):
            a = (i + 0.5 * (z % 2)) * math.tau / n + k
            o = o_(a)
            s = np.cross(up, o)
            tip = 0.20 * (1 if (i + z) % 2 else -1)
            nrm = W.unit(o * math.sin(q) + up * math.cos(q))
            m = np.cross(nrm, s)
            w.add(c + o * r + up * h, W.frame(s * math.cos(tip) + m * math.sin(tip), nrm), (R * 0.125, R * 0.125, R * 0.74), dom)
    for i in range(11):
        a = i * math.tau / 11 + k
        o = o_(a)
        g = W.unit(o + up * (0.35 + 0.35 * math.sin(3 * i + k)) + np.cross(up, o) * 0.8 * math.sin(2 * i))
        w.add(c + o * R * 1.12 + up * R * 0.20 + g * R * 0.30, W.frame(g, up), (R * 0.09, R * 0.09, R * 0.66), dom)
    w.part = "lining"
    for i in range(7):
        o = o_(i * math.tau / 7 + k)
        w.plate(c + o * R * 0.42 - up * R * 0.50, W.unit(up - o * 0.7), np.cross(up, o), (R * 0.30, 5, R * 0.28), lining)


def rook(w, c, g, up, S, flap, dom):
    """Wings of two panels with fingered ends, body, bill and a wedge of tail."""
    s = np.cross(up, g)
    w.part = "rook"
    w.add(c, W.frame(g, up), (S * 0.17, S * 0.15, S * 0.62), dom)
    w.add(c + g * S * 0.46, W.frame(g, up), (S * 0.06, S * 0.06, S * 0.24), dom)
    w.plate(c - g * S * 0.46, up, g, (S * 0.24, 4, S * 0.24), dom)
    for q in (-1, 1):
        h = W.unit(s * q * math.cos(flap) + up * math.sin(flap))
        e = c + h * S * 0.32
        w.plate(e, np.cross(g, h) * q, h, (S * 0.36, 4, S * 0.44), dom)
        h2 = W.unit(s * q * math.cos(flap * 0.35) + up * math.sin(flap * 0.35) - g * 0.22)
        for z in range(3):
            h3 = W.unit(h2 + g * (0.30 - 0.30 * z))
            w.plate(c + h * S * 0.55 + g * S * (0.10 - 0.11 * z) + h3 * S * 0.24, np.cross(g, h2) * q, h3, (S * 0.095, 4, S * 0.44), dom)


def build(w):
    feet = T.spread(N, 797, jitter=0.35)
    rng = np.random.default_rng(797)
    for i, d in enumerate(feet):
        x, y = W.tangent_pair(d)
        dom = W.TEAMS[i % 3]
        lean = T.round_about(d, i * 2.2)
        axis = lambda h: d * (T.FLOOR + h) + lean * 34 * math.sin(h * 0.007 + i)
        F = 235 + 30 * math.sin(i * 1.3)
        w.part = "trunk"
        T.stem(w, [axis(h) for h in np.linspace(2, F, 12)], lambda t: 40 - 12 * t + 26 * math.exp(-8 * t), 9, 36, dom, thick=10, furrow=0.16, stagger=0.5)
        goals = []
        for _ in range(92):                                     # an elm: a vase of boughs, then a fan at every end
            o = T.round_about(d, rng.random() * math.tau)
            q = rng.random()
            goals.append(W.unit(d * 900 + o * (40 + 330 * q ** 0.6)) * (1080 - 240 * q * q + 55 * rng.random()))
        wood = T.reach(rng, [axis(F - 20), axis(F + 14)], goals, 42, kill=0.85, hold=0.75, shy=0.62)
        w.part = "bough"
        T.limbs(w, wood, lambda n: 5.5 + 3.4 * n ** 0.55, dom, flat=0.95, fill=0.93)
        w.part = "twig"
        tips = T.ends(wood)
        for z, (p, g) in enumerate(tips):
            for q in range(3):
                h = W.unit(g + T.round_about(g, q * math.tau / 3 + z) * 0.55 + W.unit(p) * 0.2)
                e = p + h * 28
                if np.linalg.norm(e + h * 24) < 1160:
                    w.add(e, W.frame(h, W.unit(p)), (4.5, 4.5, 50), dom)
        forks = [n for n in range(3, len(wood.P)) if wood.kids[n] >= 2 and np.linalg.norm(wood.P[n]) > 800]
        forks.sort(key=lambda n: -np.linalg.norm(wood.P[n]))
        took = []
        for n in forks:                                         # the town: in the high forks, never two in one
            p = wood.P[n]
            big = i % 3 == 0 and len(took) == 2
            R = 112 if big else 60 + 10 * math.sin(n * 1.7)
            c = p + W.unit(p) * R * 0.62
            if np.linalg.norm(c) + R > 1150 or any(np.linalg.norm(c - q) < R + r + 14 for q, r in took):
                continue
            took.append((c, R))
            nest(w, c, W.unit(W.unit(p) + T.round_about(d, n) * 0.12), R, T.after(dom), T.after(dom, 2), n)
            if len(took) == 6:
                break
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + j * math.tau / 3), 125, 2)
            w.sow(b, b, W.BED)
        o = T.round_about(d, i * 1.9)
        w.sow(axis(F * 0.7) + o * 36, o, W.LEDGE)
    ax = W.unit(np.array([0.25, 0.90, 0.35]))                   # the wheel: they go up in a ring and come down through it
    u, v = W.tangent_pair(ax)
    for k in range(96):
        t = k / 96
        a = 3 * math.tau * t
        b = 0.62 * math.sin(math.tau * t) + 0.10 * math.sin(17 * t)
        r = lambda a_, t_: ((u * math.cos(a_) + v * math.sin(a_)) * math.cos(0.62 * math.sin(math.tau * t_)) + ax * math.sin(0.62 * math.sin(math.tau * t_))) * (760 + 130 * math.sin(2 * math.tau * t_ + 1))
        c = r(a, t) + T.round_about(ax, k * 2.4) * 26
        g = W.unit(r(a + 0.02, t + 0.02 / (3 * math.tau)) - r(a, t))
        up = W.unit(W.unit(c) - g * (W.unit(c) @ g) - np.cross(W.unit(c), g) * 0.35)
        rook(w, c, g, up, 44 + 10 * math.sin(k * 1.3), 0.65 * math.sin(k * 0.9), W.TEAMS[int(3 * t) % 3])


D0 = T.spread(N, 797, jitter=0.35)[3]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "town": {"pos": (D0 * 1010 + X0 * 520).tolist(), "target": (D0 * 960).tolist(), "fov": 84},
    "up": {"pos": (D0 * 560 + X0 * 200).tolist(), "target": (D0 * 960).tolist(), "fov": 98},
    "wheel": {"pos": (W.unit(np.array([0.55, 0.25, 0.8])) * 900).tolist(), "target": (W.unit(np.array([-0.35, 0.35, 0.9])) * 760).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Nightbus", "membrane": "Walkingtown", "cytoplasm": ("Threeatonce", "even"), "sky": "Snowfirs"}
FLORA = [
    {"species": "CottonGrass", "element": "Time", "count": 9, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "Thistledown", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Charge", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Hare", "Time"), ("Owl", "Space"), ("Wolf", "Charge"), ("Stag", "Mass"), ("Raccoon", "Time"), ("Rootvole", "Charge"))]
HIVES = []
