"""A teasel, an egg of hooks in a cage of long bracts, broken open on one side with the core inside.

Everything about it says keep off, except the goldfinches, who cannot read.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "teasel"
SEED = 2441
NAME = "Do Not Pat"
DESCRIPTION = "It has hooks on its head and prickles up its stalk and thorns under every leaf, and just in case anybody has missed the point it has put eleven long spikes all round the outside. It has a drink of water in each of its elbows, and it has let some flies drown in that. It does not want company. It is covered in butterflies. Nobody has ever been able to explain it to them. Fly in between the spikes, through the side the goldfinches have opened, round the core, and up out of the top."
ORIGIN = {
    "maker": "rough ground behind a factory, and wool that needed combing",
    "today": "a flora defends itself with one danger prism",
    "needs": "a flora that is all hooks on the outside and lets through only the creatures that feed on it",
}
U = W.unit(np.array([-0.03, 0.99, 0.05]))
G = W.unit(np.array([0.7, -0.06, 0.71]) - U * (np.array([0.7, -0.06, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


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


FACE = W.unit(G * 0.94 + U * 0.24 - S * 0.10)


def egg(t):
    """Half-width and height of the head, from its foot up."""
    return np.interp(t, [0, 0.06, 0.2, 0.42, 0.62, 0.82, 0.94, 1], [150, 330, 520, 610, 590, 440, 270, 120]), -560 + 1400 * t


def build(w):
    leaf_, flower, hook = W.TEAMS
    ways = lambda a: S * math.cos(a) + G * math.sin(a)
    hole = lambda p: W.unit(p) @ FACE > 0.76 + 0.05 * math.sin(5 * p @ U / 100.0)
    w.part = "skin"
    def f(a, t):
        r, z = egg(t)
        return ways(a) * r + U * z
    T.sheet(w, f, [math.tau * i / 40 for i in range(41)], np.linspace(0, 0.96, 22), flower, thick=12,
            skip=lambda i, j: hole(f(math.tau * (i + 0.5) / 40, 0.96 * (j + 0.5) / 21)))
    w.part = "hooks"
    n = 560
    for i in range(n):
        t = 0.05 + 0.93 * (i + 0.5) / n
        a = W.GOLDEN * i
        p = f(a, t)
        if hole(p) or not clear(p, 200):
            continue
        nrm = W.unit(np.cross(f(a + 0.02, t) - p, f(a, min(1, t + 0.02)) - f(a, t - 0.02)))
        nrm = nrm if nrm @ (p - U * 100) > 0 else -nrm
        blue = 0.40 < t < 0.52                                  # a belt of flowers, which goes up and down it over the summer
        L = 96 + 60 * max(0, t - 0.8) * 5
        b = p + nrm * 24
        w.rod([b, b + nrm * L * 0.5 + U * L * 0.12, b + nrm * L * 0.88 + U * L * 0.42], 24 if not blue else 18, 15, L * 0.48, hook, taper=lambda q: 1 - 0.6 * q)
        if blue or 0.70 < t < 0.75:
            e = b + nrm * (L + 14) + U * 10
            x = W.unit(np.cross(U, nrm))
            for q in range(4):
                c = math.tau * q / 4 + 0.78
                o = x * math.cos(c) + np.cross(nrm, x) * math.sin(c)
                w.plate(e + o * 22, nrm, o, (26, 14, 34), leaf_)
    w.part = "topknot"                                          # a tuft of long ones
    for q in range(26):
        a = W.GOLDEN * q
        r = 30 + 95 * math.sqrt(q / 26)
        b = ways(a) * r + U * (820 + 10 * (q % 3))
        w.rod([b, b + U * 90 + ways(a) * 14, b + U * 180 + ways(a) * (40 + r * 0.5)], 18, 14, 46, hook, taper=lambda q: 1 - 0.6 * q)
    w.part = "cage"                                             # eleven, and they do not match
    for q in range(11):
        a = math.tau * (q + 0.5) / 11 + 1.70
        o, sd = ways(a), ways(a + math.pi / 2)
        L = (1.0, 0.72, 0.9, 0.66, 0.96, 0.8)[q % 6]
        k = list(zip(*[np.convolve(np.pad(np.interp(np.linspace(0, 6, 61), range(7), v), 6, mode='edge'), np.ones(13) / 13, 'valid')[::10] for v in ((150, 430, 740, 880, 890, 800, 640), (-600, -690, -560, -240, 120, 460, 760))]))
        at = np.linspace(0, 1, 7) / L
        m = np.linspace(0, 1, 34)
        path = [o * np.interp(t, at, [r for r, z in k]) + U * np.interp(t, at, [z for r, z in k]) + sd * 60 * math.sin(2.4 * t + q) * t for t in m]
        path = [p for p in W.resample(path, 40) if 440 < np.linalg.norm(p) < 1112]
        w.rod(path, 46, 18, 39, hook, normal=o, taper=lambda t: 1 - 0.72 * t)
        for i, p in enumerate(path):                            # and prickles on those as well
            if i % 2 == 1 and i < len(path) - 3 and clear(p, 160):
                e = 1 if i % 4 == 1 else -1
                w.rod([p + sd * e * 34, p + sd * e * 62 + U * 14], 13, 12, 32, flower)
    w.part = "stalk"
    line = [p for p in W.resample([-U * 580, -U * 700, P(10, land(0, 0) - 10, -10)], 36) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 66, 10, 36, leaf_, thick=12)
    w.part = "cup"                                              # leaves joined round the stalk, with rain in
    for q in range(4):
        a = math.tau * q / 4 + 0.5
        d = P(math.cos(a), 0.0, math.sin(a))
        sd = np.cross(U, d)
        def lf(v, t, d=d, sd=sd):
            r = 80 + 640 * t
            wd = np.interp(t, [0, 0.12, 0.4, 0.8, 1], [130, 120, 104, 66, 8])
            s, g = (d * r) @ S, (d * r) @ G
            return P(s, max(-770 + 150 * math.sin(math.pi * 0.9 * t), land(s, g) + 24), g) + sd * wd * v + U * (52 * v * v * (1 - 0.4 * t) + 10 * math.sin(9 * math.pi * t) * abs(v))
        T.sheet(w, lf, np.linspace(-1, 1, 8), np.linspace(0, 1, 15), leaf_, thick=11,
                skip=lambda i, j, f=lf: not 440 < np.linalg.norm(f(-1 + 2 * (i + 0.5) / 7, (j + 0.5) / 14)) < 1112 or not clear(f(0, (j + 0.5) / 14), 260))
        for i in range(8):                                      # thorns under the middle of it
            p = lf(0, 0.12 + 0.1 * i) + U * 22
            if clear(p, 260) and np.linalg.norm(p) < 1080:
                w.rod([p, p + U * 34 - d * 12], 13, 12, 34, hook)
    w.part = "others"
    for q, (s, g, u, k) in enumerate(((-760, -400, 380, 0.24), (740, -460, 330, 0.25), (100, -860, 520, 0.22), (-430, -760, 560, 0.20), (850, -330, 20, 0.19), (-900, 60, 20, 0.19))):
        c = P(s, u, g)
        if np.linalg.norm(c) > 920:
            c = c * 920 / np.linalg.norm(c)
        fk = lambda a, t: c + (ways(a) * egg(t)[0] + U * (egg(t)[1] - 100)) * k
        T.sheet(w, fk, [math.tau * i / 12 for i in range(13)], np.linspace(0, 1, 9), lambda i, j: leaf_ if j == 3 else flower, thick=11)
        for i in range(54):
            t, a = 0.06 + 0.92 * (i + 0.5) / 54, W.GOLDEN * i
            p = fk(a, t)
            nrm = W.unit(p - c)
            w.rod([p + nrm * 15, p + nrm * 40 + U * 14], 13, 11, 30, hook)
        for i in range(7):
            a = math.tau * i / 7 + q
            pts = [c + (ways(a) * r + U * z) * k for r, z in ((150, -720), (560, -760), (900, -420), (900, 200), (760, 700 - 200 * (i % 2)))]
            w.rod([p for p in W.resample(pts, 34) if np.linalg.norm(p) < 1112], 18, 12, 33, hook)
        b = P(s * 0.96, land(s * 0.96, g * 0.96), g * 0.96)
        w.rod([p for p in W.resample([c - U * 700 * k, (c - U * 700 * k + b) / 2 + S * 16, b], 38) if 440 < np.linalg.norm(p) < 1112], 30, 28, 37, leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-140, 260, 1110).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "above": {"pos": P(430, 940, 500).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "side": {"pos": P(1110, 120, 260).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "below": {"pos": P(520, -380, 940).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flutter", "membrane": "Doorwasopen", "cytoplasm": ("Pappus", "layers"), "sky": "Afterglow"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Beetle", "Time"))]
HIVES = []
