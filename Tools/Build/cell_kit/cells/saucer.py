"""A flying saucer landed in a clearing with the core for its dome, and a parking ticket on the front of it.

They came a very long way and they only stopped to ask.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "saucer"
SEED = 1993
NAME = "Back in Five Minutes"
DESCRIPTION = "It came down between the trees one night with all of its lights on, and somebody got out and went to ask the way. There is a note in the window. There is also a ticket. Fly up the ramp, round the core, out between the ribs of the dome, and once round the rim along the lights. The footprints go as far as the old oak, and then there are twice as many of them."
ORIGIN = {
    "maker": "somebody from a good way off, going somewhere else",
    "today": "a cell hangs in the middle of nothing and nobody comes to it but pilots",
    "needs": "a dead flora that has landed, whose lights go round faster the more of a team is near it",
}
U = W.unit(np.array([0.1, 0.99, -0.06]))
G = W.unit(np.array([0.7, -0.03, 0.71]) - U * (np.array([0.7, -0.03, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 880.0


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



def build(w):
    leaf_, lamp, hull = W.TEAMS
    N_ = W.unit(U + S * 0.10 + G * 0.14)                        # it is parked on a slope
    X_ = W.unit(S - N_ * (S @ N_))
    Y_ = np.cross(N_, X_)
    Y_ = Y_ if Y_ @ G > 0 else -Y_
    out = lambda a: X_ * math.cos(a) + Y_ * math.sin(a)
    prof = [(452, 176), (520, 148), (600, 112), (690, 78), (780, 44), (850, 14), (872, -14), (846, -44), (770, -84), (680, -128), (596, -176), (520, -226), (452, -274), (380, -314)]
    n = 72
    A = [math.tau * i / n for i in range(n + 1)]
    f = lambda a, j: out(a) * prof[int(j)][0] + N_ * prof[int(j)][1]
    HA = math.atan2(1, 0.12)                                    # where the ramp comes down, towards you
    wrap = lambda a: (a - HA + math.pi) % math.tau - math.pi
    hatch = lambda i, j: abs(wrap((A[i] + A[i + 1]) / 2)) < 0.24 and 7 <= j <= 11
    w.part = "hull"
    port = lambda i, j: j == 2 and i % 6 in (2, 3)
    T.sheet(w, f, A, list(range(len(prof))), lambda i, j: lamp if j in (5, 6) else hull, skip=lambda i, j: hatch(i, j) or port(i, j), thick=15)
    w.part = "portholes"
    for k in range(12):
        a = math.tau * (6 * k + 3) / 72
        c = out(a) * 645 + N_ * 95
        nn = W.unit(N_ * 0.93 + out(a) * 0.37)
        w.ring(c + nn * 17, nn, 40, 17, 18, 11, lamp)
    w.part = "lights"                                           # round the rim, and round again underneath
    for r, u, k_, s_ in ((896, 0, 30, 24), (640, -176, 18, 32)):
        for k in range(k_):
            a = math.tau * (k + 0.5) / k_
            if r < 700 and abs(wrap(a)) < 0.42:
                continue
            nn = W.unit(out(a) - N_ * (0 if r > 700 else 1.1))
            T.turned(w, out(a) * r + N_ * u, nn, lambda t: (s_ * math.cos(1.45 * t), s_ * math.sin(1.45 * t)), 8, 3, lamp if k % 2 else leaf_, thick=13)
    w.part = "dome"                                             # ribs, a collar, and a knob with an aerial on it
    w.ring(N_ * 178, N_, 462, 34, 30, 60, lamp)
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        w.rod([(out(a) * math.cos(b) + N_ * math.sin(b)) * 486 for b in np.linspace(0.42, 1.42, 13)], 30, 18, 38, lamp)
    w.ring(N_ * 396, N_, 292, 24, 20, 40, lamp)
    T.turned(w, N_ * 478, N_, lambda t: (92 * math.cos(1.3 * t), 60 * math.sin(1.3 * t)), 14, 4, hull, thick=14)
    w.rod([N_ * (546 + 40 * k) for k in range(12)], 18, 18, 38, hull)
    T.turned(w, N_ * 1000, N_, lambda t: (44 * math.sin(math.pi * (0.06 + 0.88 * t)), 84 * t), 12, 5, lamp, thick=13)
    for z, u in ((52, 700), (40, 800), (28, 900)):
        w.ring(N_ * u, N_, z, 14, 14, 14, lamp)
    w.part = "legs"
    for a in (HA + 1.25, HA - 1.25, HA + math.pi):
        for q in (-0.10, 0.10):
            p = out(a + q) * 640 - N_ * 160
            o = out(a) * 790
            foot = P(o @ S, land(o @ S, o @ G) + 26, o @ G)
            w.rod(W.resample([p, (p + foot) / 2 + out(a) * 26, foot], 42), 30, 30, 40, hull)
        for r in (34, 68):
            w.ring(foot, U, r, 32, 18, int(r / 4), hull)
        w.rod([out(a) * 560 - N_ * 215 + (foot + U * 90 - out(a) * 560 + N_ * 215) * t for t in np.linspace(0, 1, 9)], 18, 18, 36, lamp)
    w.part = "ramp"
    top = out(HA) * 560 - N_ * 214
    e = out(HA) * 905
    low = P(e @ S, land(e @ S, e @ G) + 18, e @ G)
    d = low - top
    x = W.unit(np.cross(d, U))
    for i in range(15):
        t = (i + 0.5) / 15
        for q in range(4):
            p = top + d * t + x * 50 * (q - 1.5)
            if np.linalg.norm(p) < 1150:
                w.plate(p, np.cross(x, d), x, (np.linalg.norm(d) / 15 * 0.86, 14, 48), hull)
    for z in (-1, 1):
        w.rod([p for p in (top + d * t + x * z * 114 + W.unit(np.cross(x, d)) * np.sign(np.cross(x, d) @ U) * 20 for t in np.linspace(0, 1, 16)) if np.linalg.norm(p) < 1150], 18, 28, 40, lamp)
    w.part = "ticket"                                           # tucked under one of the ribs, in its little bag
    b, a = 0.62, HA - 0.42
    o = out(a) * math.cos(b) + N_ * math.sin(b)
    tx = W.unit(np.cross(N_, o) + 0.12 * N_)
    ty = W.unit(np.cross(o, tx))
    for i in range(4):
        for j in range(3):
            w.plate(o * 522 + tx * 42 * (i - 1.5) + ty * 42 * (j - 1), o, tx, (40, 13, 40), leaf_)
    for j in range(3):
        w.plate(o * 542 + ty * 32 * (j - 1), o, tx, (10, 12, 116 - 30 * j), lamp)
    w.part = "prints"                                           # three toes each, out to the oak, and more coming back
    for k in range(17):
        t = k / 16
        a = HA - 0.25 - 1.7 * t
        for z in (-1, 1):
            o = P(math.cos(a), 0, math.sin(a)) * (930 + 30 * math.sin(3 * t)) + W.unit(P(math.cos(a), 0, math.sin(a))) * 34 * z
            c = P(o @ S, land(o @ S, o @ G) + 16, o @ G)
            fd = W.unit(P(math.sin(a), 0, -math.cos(a)))
            if np.linalg.norm(c) < 1140 and (k + (z > 0)) % 2:
                for q in (-0.5, 0, 0.5):
                    dd = W.unit(fd * math.cos(q) + np.cross(U, fd) * math.sin(q))
                    w.plate(c + dd * 30, U, dd, (12, 11, 36), lamp)
    w.part = "stumps"                                           # two that it caught on the way down
    for a, h in ((HA + 2.2, 330), (HA + 2.6, 240)):
        o = P(math.cos(a), 0, math.sin(a)) * 960
        foot = P(o @ S, land(o @ S, o @ G), o @ G)
        T.stem(w, [foot + U * v for v in np.linspace(0, h, 7)], lambda t: 62 - 12 * t, 12, 44, lamp, thick=14, furrow=0.1)
        for k in range(8):
            v = T.round_about(U, math.tau * k / 8)
            w.plate(foot + U * (h + 30 + 22 * math.sin(3 * k)) + v * 42, v, U, (26, 13, 70 + 40 * math.sin(3 * k)), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 840 or foot @ G > 330):
            tree(w, foot, 980, 48, lamp, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 840 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 330, 1040).tolist(), "target": P(0, -10, 0).tolist(), "fov": 116},
    "side": {"pos": P(-1080, 230, 250).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "under": {"pos": P(-620, -430, 830).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "above": {"pos": P(300, 960, -480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Biplanes", "membrane": "Ranuptheclock", "cytoplasm": ("Tracks", "layers"), "sky": "Edge"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Wisp", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Dragonfly", "Mass"))]
HIVES = []
