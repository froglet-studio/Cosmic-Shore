"""A crown under a hawthorn, where a king is supposed to have dropped it in a hurry.

A magpie has been bringing it things ever since.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "lostcrown"
SEED = 1579
NAME = "Finders Keepers"
DESCRIPTION = "A king lost it under a hawthorn, running, and the core put it on. It is a little big. Fly in between two of the golden arches, round under the last of the velvet and up past the orb, then thread the lilies along the rim and see what the jewels are made of. The magpie says that all of this is hers, and there are more of her than there are of you."
ORIGIN = {
    "maker": "a goldsmith, for somebody with a much larger head",
    "today": "the mark of owning a cell is its colour, and it comes off",
    "needs": "a dead flora of soft metal, that never rots, and is worn by whatever is under it",
}
U = W.unit(np.array([0.26, 0.95, 0.17]))
G = W.unit(np.array([0.7, -0.28, 0.66]) - U * (np.array([0.7, -0.28, 0.66]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 720.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


BAND = 628.0


def arch(t):
    """Half an arch, from the band (0) up and over to where they all meet (1)."""
    a = t * math.pi / 2
    return BAND * math.cos(a) ** 0.62 * (1 + 0.16 * math.sin(math.pi * t)), -170 + 820 * math.sin(a) ** 0.9 - 90 * max(0, t - 0.72) ** 1.3 * 3


def build(w):
    green, velvet, gold = W.TEAMS
    ray = lambda a: P(math.cos(a), 0, math.sin(a))
    at = lambda a, r, v: ray(a) * r + U * v
    # the band, two walls deep, with a bead along each edge
    w.part = "band"
    T.sheet(w, lambda v, a: at(a, BAND + 8 * math.cos(16 * a), v), np.linspace(-372, -170, 5), np.linspace(0, math.tau, 49), gold, thick=20)
    for v in (-384, -158):
        for k in range(60):
            a = math.tau * k / 60
            w.plate(at(a, BAND + 14, v), ray(a), np.cross(U, ray(a)), (28, 30, 58), gold)
    w.part = "fur"                                              # what the moths left, which the moss has taken over
    for k in range(120):
        a = math.tau * k / 120
        for q in range(3):
            o = W.unit(ray(a) * math.cos(0.9 * (q - 1)) + U * math.sin(0.9 * (q - 1)))
            w.plate(at(a, BAND + 6, -442) + o * 44, o, W.unit(np.cross(U, ray(a)) - U * 0.3), (40, 30, 31), velvet if (k * 3 + q * 5) % 14 == 0 else green)
    w.part = "jewels"
    for k in range(16):
        a = math.tau * k / 16
        o, x = ray(a), np.cross(U, ray(a))
        c = at(a, BAND + 24, -271)
        if k in (5, 11):                                        # two have gone, and left their claws
            for q in range(6):
                h = T.round_about(o, math.tau * q / 6)
                w.plate(c + h * 60, o, h, (13, 30, 20), gold)
            continue
        dom = velvet if k % 2 else green
        n = 6 if k % 2 else 4
        T.turned(w, c, o, lambda t: ((66, 50, 6)[min(2, int(t * 2.99))], (0, 34, 46)[min(2, int(t * 2.99))]), n, 2, dom, thick=17)
        for q in range(12):
            h = T.round_about(o, math.tau * q / 12)
            w.plate(c + h * 84, o, np.cross(o, h), (11, 16, 18), gold)
    # the rim: a lily, then a cross, then a lily
    w.part = "lilies"
    for k in range(16):
        a = math.tau * (k + 0.5) / 16
        o, x = ray(a), np.cross(U, ray(a))
        b = at(a, BAND + 8, -150)
        up = W.unit(U + o * 0.16)
        if k % 2:
            for y, wd in ((34, 76), (92, 112), (150, 92), (206, 56), (254, 26)):
                w.plate(b + up * y, o, up, (wd, 20, 54), gold)
            for z in (-1, 1):
                path = [b + up * (40 + 130 * math.sin(1.5 * t)) + x * z * (74 + 60 * t) - up * 90 * t ** 3 for t in np.linspace(0, 1, 6)]
                w.rod(path, 34, 20, 36, gold, normal=lambda p: o)
            w.plate(b + up * 62 + o * 26, o, x, (16, 12, 74), velvet)
        else:
            c = b + up * 104
            for q in range(4):
                h = up * math.cos(q * math.pi / 2) + x * math.sin(q * math.pi / 2)
                w.plate(c + h * 58, o, h, (44, 20, 62), gold)
                w.plate(c + h * 100, o, h, (86, 20, 22), gold)
            w.plate(c + o * 14, o, W.unit(up + x), (46, 24, 46), velvet)
            w.plate(b + up * 14, o, up, (54, 20, 50), gold)
    # four arches, with a row of pearls on each
    w.part = "arches"
    for k in range(8):
        a = math.tau * k / 8
        x = np.cross(U, ray(a))
        path = W.resample([at(a, *arch(t)) for t in np.linspace(0.02, 0.97, 60)], 62)
        t_ = lambda i: W.unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        for i, p in enumerate(path):
            n = W.unit(np.cross(t_(i), x))
            n = n if n @ p > 0 else -n
            w.plate(p, n, t_(i), (92 - 26 * i / len(path), 20, 57), gold)
            if i % 3 == 1:
                w.plate(p + n * 32, n, W.unit(t_(i) + x), (40, 34, 40), green if i % 2 else velvet)
    w.part = "velvet"                                           # the cap that was inside: three panels of it left
    for k in (4, 5, 6):
        a0 = math.tau * k / 8
        T.sheet(w, lambda t, q: at(a0 + (0.10 + 0.80 * q) * math.pi / 4, arch(t)[0] - 34 + 26 * math.sin(math.pi * q), arch(t)[1] - 24), np.linspace(0.05, 0.86 if k != 4 else 0.5, 11), np.linspace(0, 1, 6), velvet, thick=15,
                skip=lambda i, j: (i + 2 * j + k) % 11 == 0)
    w.part = "orb"
    T.turned(w, U * 700, U, lambda t: (128 * math.sin(math.pi * (0.05 + 0.90 * t)), -128 * math.cos(math.pi * (0.05 + 0.90 * t))), 16, 9, lambda i, j: velvet if j == 4 or (i % 8 == 0 and j > 4) else gold, thick=17)
    for q in range(4):
        h = U * math.cos(q * math.pi / 2) + S * math.sin(q * math.pi / 2)
        w.plate(U * 916 + h * 50, G, h, (36, 24, 62), gold)
        w.plate(U * 916 + h * 90, G, h, (74, 24, 20), gold)
    w.plate(U * 916, G, U, (34, 30, 34), velvet)
    # the thicket
    down = -W.unit(np.array(U))
    w.part = "ground"
    floor(w, green)
    w.part = "ferns"
    for m in range(26):
        a, r = m * W.GOLDEN * 1.7, 700 + 260 * ((m * 0.618) % 1)
        p = P(r * math.cos(a), land(r * math.cos(a), r * math.sin(a)) + 8, r * math.sin(a))
        if clear(p + U * 80, 330):
            fern(w, p, W.unit(U - p / 4000), m, 170 + 50 * math.sin(m), green)
    w.part = "hawthorn"
    for k, (a, r, H) in enumerate(((3.7, 930, 1000), (4.6, 950, 960), (5.6, 930, 900))):
        s, g = r * math.cos(a), r * math.sin(a)
        tree(w, P(s, land(s, g), g), H, 48, velvet, green, k, n=24)
    w.part = "bramble"                                          # one shoot, in at the band and out over an arch
    for q, a0 in enumerate((0.9, 2.6, 5.0)):
        path = [at(a0 + 1.0 * t, BAND + 90 + 60 * math.sin(6 * t + q), -650 + 900 * t) for t in np.linspace(0, 1, 26)]
        path = [p for p in path if np.linalg.norm(p) < 1120]
        w.rod(path, 15, 14, 46, green)
        for k, p in enumerate(path[1:]):
            o = W.unit(p)
            h = W.unit(T.round_about(o, 2.4 * k) + 0.4 * o)
            T.leaf(w, p + h * 14, h, o, 74, 50, green, fold=0.3, thick=11)
            if k % 5 == 2:
                for y in range(5):
                    d = W.unit(T.round_about(o, math.tau * y / 5) + o * 0.5)
                    w.plate(p + o * 50 + d * 34, W.unit(o - d * 0.4), d, (25, 11, 28), velvet)
    w.part = "magpies"
    c = at(math.tau * 7 / 8, *arch(0.62))
    bird(w, c + W.unit(c) * 96, W.unit(np.cross(U, c) + U * 0.2), U, 200, velvet, green, -0.5)
    bird(w, P(-760, 330, 560), W.unit(S - U * 0.15 - G * 0.5), U, 230, velvet, green, 0.5)
    for d in T.spread(14, 227, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 330, 1030).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
    "rim": {"pos": P(-930, -60, 560).tolist(), "target": P(0, -40, 0).tolist(), "fov": 106},
    "above": {"pos": P(700, 830, 60).tolist(), "target": P(-60, 60, 0).tolist(), "fov": 108},
    "low": {"pos": P(560, -440, 830).tolist(), "target": P(0, 60, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Lionrock", "membrane": "Kingofthepond", "cytoplasm": ("Allfools", "layers"), "sky": "Fourways"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Beetle", "Mass"), ("Beetle", "Charge"), ("Wisp", "Space"), ("Hummingbird", "Mass"))]
HIVES = []
