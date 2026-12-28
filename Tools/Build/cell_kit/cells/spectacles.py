"""A pair of spectacles that somebody lost in a wood, and the core is wearing them.

With two boughs for eyebrows and a row of toadstools underneath, it is very nearly somebody.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "spectacles"
SEED = 1871
NAME = "Somebody You Nearly Know"
DESCRIPTION = "They came off when he looked up at a bird. He went home by feel, and the wood has had them since, and has been trying them on. Fly in through the glass that has gone, round the core, which is the nose, and out under an ear. From in front you will be sure that you have met before. It thinks so too, and cannot place you either."
ORIGIN = {
    "maker": "an optician, for a man who said that he could see perfectly well",
    "today": "nothing in a cell looks back",
    "needs": "a dead flora that a wood arranges into a face, and that turns to follow the nearest pilot",
}
U = W.unit(np.array([0.05, 0.99, -0.03]))
G = W.unit(np.array([0.7, -0.01, 0.71]) - U * (np.array([0.7, -0.01, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 860.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


CX, CU, CG, RL = 432.0, 70.0, 545.0, 318.0


def build(w):
    leaf_, glass, shell = W.TEAMS
    tilt = W.unit(G + U * 0.06)
    e2 = W.unit(U - tilt * (U @ tilt))
    def lens(z, a, r=1.0):                                      # nearly round, a little squared off
        k = 1 + 0.05 * math.cos(4 * a)
        out = 1 - 0.0 * z
        return P(z * CX, CU, CG) + (S * z * math.cos(a) * out + e2 * math.sin(a) * 0.94) * RL * r * k - G * 46 * (0.5 + 0.5 * math.cos(a)) * 1.0
    w.part = "rims"
    for z in (-1, 1):
        n = 46
        path = [lens(z, math.tau * k / n) for k in range(n + 1)]
        T.stem(w, path, lambda t: 37, 9, 44, shell, thick=14)
    w.part = "bridge"
    T.stem(w, W.resample([P(z, u, g) for z, u, g in ((-118, 150, 560), (-70, 226, 574), (0, 254, 580), (70, 226, 574), (118, 150, 560))], 34), lambda t: 33, 9, 34, shell, thick=14)
    for z in (-1, 1):                                           # the pads that sit on the nose
        w.rod([P(z * 122, 30, 540), P(z * 108, -6, 500), P(z * 122, -30, 462)], 13, 13, 34, glass)
        T.turned(w, P(z * 128, -40, 452), W.unit(P(z * 0.8, 0, 0.5)), lambda t: (44 * math.cos(1.4 * t), 14 * math.sin(1.4 * t)), 10, 3, glass, thick=13)
    w.part = "arms"
    for z in (-1, 1):
        for u in (118, 150, 182):                               # a hinge of three knuckles
            w.ring(P(z * 792, u, 470), U, 30, 28, 20, 9, glass)
        path = W.resample([P(z * 770, 150, 510), P(z * 806, 152, 420), P(z * 822, 158, 100), P(z * 812, 164, -260), P(z * 796, 150, -500), P(z * 780, 60, -640), P(z * 760, -80, -720), P(z * 740, -210, -740)], 46)
        T.stem(w, path, lambda t: 29 + 12 * max(0, t - 0.6) / 0.4, 9, 46, shell, thick=13)
    w.part = "glass"                                            # one whole, one cracked and mostly out
    for r in (0.24, 0.44, 0.64, 0.82):
        k_ = int(math.tau * r * RL / 46)
        for k in range(k_):
            a0, a1 = math.tau * k / k_, math.tau * (k + 0.86) / k_
            p, q = lens(1, a0, r), lens(1, a1, r)
            w.plate((p + q) / 2 + G * 26 * (1 - r * r), W.unit(tilt + (p - lens(1, 0, 0)) / 900), q - p, (10, 13, np.linalg.norm(q - p) * 0.95), glass)
    for i in range(5):                                          # the sky in it, as there always is
        for j in range(3):
            c = lens(1, 2.25, 0.56) + S * 44 * (j - 1) + e2 * 40 * (i - 2) + S * 13 * (i - 2) + G * 34
            w.plate(c, tilt, e2, (38, 12, 36), glass)
    hub = lens(-1, 2.6, 0.42)
    for k in range(9):
        a = math.tau * k / 9 + 0.3
        end = lens(-1, a, 0.86)
        kink = (hub + end) / 2 + T.round_about(tilt, a + 1.6) * 22
        w.rod(W.resample([hub, kink, end], 34), 12, 12, 32, glass)
        if k in (1, 2, 5, 6):                                   # splinters still in the rim
            b = lens(-1, a + math.tau / 9, 0.86)
            for t in (0.25, 0.5, 0.75):
                m = end + (b - end) * t
                w.plate(m + (hub - m) * 0.14, tilt, hub - m, (46, 11, 70), glass)
    # what makes it a face
    w.part = "brows"
    for z in (-1, 1):
        lift = 40 if z > 0 else 0                               # one of them a little raised
        path = [P(z * (150 + 600 * t), 480 + lift + 116 * math.sin(math.pi * (0.25 + 0.62 * t)) - 120 * t * t, 610 - 170 * t * t) for t in np.linspace(0, 1, 17)]
        T.stem(w, path, lambda t: 25 - 13 * t, 7, 42, glass, thick=12)
        for i, p in enumerate(path[:-1]):
            d = W.unit(path[i + 1] - p)
            for q in range(3):
                h = W.unit(d * 0.55 + e2 * (0.9 if q != 1 else -0.7) + G * 0.35 * (q - 1))
                T.leaf(w, p + h * 26, h, G, 104 - 3 * i, 60, leaf_, fold=0.3, thick=13)
    w.part = "mouth"                                            # a row of toadstools, pleased about something
    for k in range(13):
        t = -1 + 2 * k / 12
        c = P(400 * t, -470 - 170 * (1 - t * t), 690 - 130 * t * t)
        r = 50 - 14 * abs(t)
        T.turned(w, c, W.unit(U + G * 0.5), lambda v: (r * 1.25 * math.cos(1.45 * v), r * math.sin(1.45 * v)), 13, 4, lambda i, j: leaf_ if (i * 3 + j * 5) % 7 == 0 else glass, thick=13)
        T.stem(w, [c - U * v for v in np.linspace(6, 150, 5)], lambda v: r * 0.36, 7, 34, leaf_, thick=12)
    # two old trees that do for ears
    w.part = "ears"
    for z in (-1, 1):
        foot = P(z * 660, land(z * 660, -640), -640)
        path = [foot, foot + U * 330 + S * z * 26, foot + U * 620 + S * z * 30, foot + U * 880 - S * z * 20, foot + U * 1080 - S * z * 70]
        path = [p for p in W.resample(path, 58) if np.linalg.norm(p) < 1120]
        T.stem(w, path, lambda t: 88 - 34 * t, 11, 58, glass, thick=13, furrow=0.10)
        for r, dom in ((172, glass), (112, leaf_)):             # bracket fungus, in the shape of an ear
            for k in range(17):
                a = -1.9 + 3.8 * k / 16
                o = S * z * math.cos(a) + U * math.sin(a) * 1.25
                w.plate(P(z * 750, 130, -560) + o * r, W.unit(G + o * 0.5), np.cross(G, o), (62, 17, 3.8 * r / 17 * 1.05), dom)
        for q in range(16):                                     # and hair of a kind
            p = path[int((0.62 + 0.36 * q / 15) * (len(path) - 1))]
            o = T.round_about(U, 2.4 * q)
            b = [p + (o * 0.9 + U * 0.6) * 200 * t - U * 90 * t * t for t in np.linspace(0.1, 1, 5)]
            if any(np.linalg.norm(y) > 1135 for y in b):
                continue
            w.rod(b, 14, 13, 44, glass)
            for y in b[1:]:
                for s in (-1, 1):
                    h = W.unit(np.cross(U, o) * s + o * 0.6)
                    T.leaf(w, y + h * 12, h, U, 92, 62, leaf_, fold=0.3, thick=12)
    w.part = "ground"
    floor(w, leaf_, 540, 0.4)
    w.part = "ferns"
    for k in range(26):
        a_ = 2.4 * k + 0.5
        r = 780 + 60 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (g > 300 and abs(s) < 520):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-60, 90, 1130).tolist(), "target": P(0, 20, 0).tolist(), "fov": 116},
    "side": {"pos": P(-1010, 250, 350).tolist(), "target": P(0, 40, 60).tolist(), "fov": 112},
    "behind": {"pos": P(330, 300, -1010).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "above": {"pos": P(520, 840, 540).tolist(), "target": P(0, 20, 60).tolist(), "fov": 110},
}
PARTS = {"nucleus": "Mermaidrock", "membrane": "Lostproperty", "cytoplasm": ("Elementary", "layers"), "sky": "Fairyring"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Charge"), ("Gecko", "Time"))]
HIVES = []
