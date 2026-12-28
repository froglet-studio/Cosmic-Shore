"""A monkshood at the edge of a wood, with the core under the hood where a face would be.

It is very beautiful and it is poison from top to bottom, and it would rather you knew.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "monkshood"
SEED = 2311
NAME = "Do Not Lick"
DESCRIPTION = "There is always one at the edge of the wood with its hood up, not saying anything. It is being polite. Every bit of it is poison, the root and the leaf and the honey too, and it has dressed as plainly as it can so that nobody will be tempted, and then it had to go and be that colour. Fly in under the hood, round the core, up to the two little hooks at the top where only the bumblebees go, and out past the cheeks. Look all you like. Do not lick anything."
ORIGIN = {
    "maker": "a cold stream, a long way up, and a grudge that nobody remembers",
    "today": "a danger prism in a cell hurts anybody that touches it",
    "needs": "a flora that is safe to fly past and through, and harmful only to a creature that eats it",
}
U = W.unit(np.array([0.05, 0.99, 0.04]))
G = W.unit(np.array([-0.71, 0.06, 0.7]) - U * (np.array([-0.71, 0.06, 0.7]) @ U))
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



def hood(w, c, k, x, y, z, skin_, cheek, gold, nu=36, nt=26, thick=12, small=False):
    """One monkshood flower about c, k its size, looking along z with y up."""
    part = w.part
    ok = lambda p: 425 < np.linalg.norm(p) < 1122
    gg = [-700, -600, -360, -60, 260, 480, 700]
    hh = [170, 520, 850, 960, 880, 700, 520]
    ww = [120, 380, 590, 650, 600, 470, 330]
    def cowl(u, t):
        ph = 1.86 * u
        front = 690 - 520 * abs(u) ** 1.7 + 50 * math.cos(2 * math.pi * u)
        g = -700 + (front + 700) * t
        h, wd = np.interp(g, gg, hh), np.interp(g, gg, ww)
        return c + (x * wd * math.sin(ph) + y * (h * math.cos(ph) if abs(ph) < math.pi / 2 else 430 * math.cos(ph)) + z * g) * k
    w.part = part + " cowl"
    T.sheet(w, cowl, np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nt), skin_, thick=thick, skip=lambda i, j: not ok(cowl(-1 + 2 * (i + 0.5) / nu, j / (nt - 1))))
    w.part = part + " hem"                                      # the edge of the hood, turned back
    if not small:
        pts = [cowl(u, 1.0) + z * 40 + (cowl(u, 1.0) - cowl(u, 0.96)) * 0.2 for u in np.linspace(-0.98, 0.98, 90)]
        w.rod(list(W.resample([p for p in pts if ok(p)], 38)), 30, 20, 36, cheek)
    w.part = part + " cheeks"
    for m in (-1, 1):
        def ch(a, r):
            q = r ** 0.9
            return c + (x * m * (600 + 90 * q * math.cos(a) - 130 * q * q) + y * (-230 + 330 * q * math.sin(a)) + z * (190 + 330 * q * math.cos(a))) * k
        T.sheet(w, ch, [math.tau * i / (nu // 2) for i in range(nu // 2 + 1)], np.linspace(0.10, 1, max(4, nt // 3)), cheek, thick=thick, skip=lambda i, j: False)
        w.part = part + " bib"
        lo = lambda u, t: c + (x * (m * (120 + 130 * t) + u * 92 * math.sin(math.pi * (0.22 + 0.74 * t))) + y * (-455 - 420 * t + 40 * u * u) + z * (150 + 330 * t - 120 * t * t)) * k
        T.sheet(w, lo, np.linspace(-1, 1, 5 if not small else 3), np.linspace(0, 1, max(5, nt // 2)), skin_, thick=thick)
        w.part = part + " cheeks"
    if not small:
        w.part = part + " hooks"                                # where the honey is
        for m in (-1, 1):
            pts = [P(m * 150, 470, -80), P(m * 150, 600, -40), P(m * 145, 730, 10), P(m * 140, 800, 90), P(m * 140, 780, 180), P(m * 145, 700, 200)]
            w.rod(list(W.resample(pts, 34)), 36, 32, 33, gold)
        w.part = part + " stamens"
        for q in range(26):
            a = W.GOLDEN * q
            r = 190 * math.sqrt((q + 0.5) / 26)
            b = P(r * math.cos(a), -470 - 20 * math.sin(q), 60 + r * math.sin(a))
            e = b + W.unit(P(0.5 * math.cos(a), -0.45, 1)) * (150 + 60 * math.sin(3 * q))
            if np.linalg.norm(b) > 440 and np.linalg.norm(e) > 440:
                w.rod([b, (b + e) / 2 - U * 12, e], 14, 13, 34, gold)
                w.plate(e + G * 18, G, U, (30, 24, 30), cheek)
    w.part = part


def build(w):
    leaf_, cheek, skin_ = W.TEAMS
    w.part = "hood"
    hood(w, U * 0, 1.0, S, U, G, skin_, cheek, leaf_)
    w.part = "spire"
    line = [p for p in W.resample([P(0, land(0, -820), -820), P(0, -330, -900), P(0, 60, -930), P(10, 420, -900), P(20, 700, -790), P(20, 900, -600), P(10, 990, -440)], 40) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 56 - 32 * t, 10, 40, leaf_, thick=13)
    w.rod([-G * 712, -G * 780 + U * 10, -G * 870 + U * 50], 40, 36, 38, leaf_)
    w.part = "order"                                            # the rest of the order, in single file
    for q in range(10):
        t = 0.42 + 0.56 * q / 9
        p = line[int(t * (len(line) - 1))]
        k = 0.20 - 0.013 * q
        a = 2.39996 * q + 0.5
        z = W.unit(S * math.cos(a) + G * (0.35 + 0.6 * abs(math.sin(a))))
        x = W.unit(np.cross(U, z))
        c = p + z * (720 * k + 40)
        if np.linalg.norm(c) > 1060 or (np.linalg.norm(c) < 1000 and abs(c @ S) < 90 and c @ U < 900):
            c = p + S * (240 if q % 2 else -240) * (1 - 0.05 * q) + G * 40
            z = W.unit(S * (1 if q % 2 else -1) + 0.5 * G)
            x = W.unit(np.cross(U, z))
        if 800 < np.linalg.norm(c) < 1070:
            hood(w, c, k, x, U, z, skin_, cheek, leaf_, nu=9, nt=8, thick=10, small=True)
    w.part = "leaves"                                           # cut like hands
    for q in range(16):
        a = 2.39996 * q + 0.8
        r = 430 + 400 * ((q * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 70 + 90 * ((q * 0.37) % 1), g)
        if not 650 < np.linalg.norm(c) < 1020 or not clear(c, 300):
            continue
        e = W.unit(P(math.cos(a), 0.25, math.sin(a)))
        side = W.unit(np.cross(U, e))
        n = np.cross(e, side)
        n = n if n @ U > 0 else -n
        for b, L in ((0, 210), (0.75, 180), (-0.75, 180), (1.5, 130), (-1.5, 130)):
            d = W.unit(e * math.cos(b) + side * math.sin(b))
            if np.linalg.norm(c + d * (L + 24)) < 1110:
                T.leaf(w, c + d * 24, d, n, L, 62, leaf_, fold=0.2, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 880 or foot @ G > 320):
            tree(w, foot, 980, 48, cheek, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 880 or p @ G > 320):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, -60, 1110).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(1050, 120, 330).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "cheek": {"pos": P(-620, 230, 910).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "below": {"pos": P(330, -560, 860).tolist(), "target": P(0, 60, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Brambles", "cytoplasm": ("Decrees", "layers"), "sky": "Bears"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Mass"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
