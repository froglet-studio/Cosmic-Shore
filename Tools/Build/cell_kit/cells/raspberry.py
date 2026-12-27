"""A raspberry just pulled, lying open end up, with the core in the hollow it left.

The middle stays behind on the bramble. That is how you know it was ready.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "raspberry"
SEED = 2297
NAME = "One for the Basket"
DESCRIPTION = "One for the basket, one for me. If it is ready it lets go, and comes off in your fingers with a hole in it exactly the size of the end of a finger, and nobody has ever been able to leave it at that. If it is not ready it holds on, and then you have a fight and some scratches. Fly in at the open end, round the core, along the soft white lining, and out over all those little beads, each with one hair on. One for the basket. One for me."
ORIGIN = {
    "maker": "the edge of a wood, in July, behind the good jam",
    "today": "a flora in a cell keeps all of its prisms on one plant",
    "needs": "a flora whose fruit comes away in one piece when it is ready, and leaves its middle behind",
}
U = W.unit(np.array([0.03, 0.99, -0.05]))
G = W.unit(np.array([-0.7, 0.06, 0.71]) - U * (np.array([-0.7, 0.06, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 920.0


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



def berry(w, c, k, ax, bead, pale, hair, rows=8, nb=(9, 4), hollow=True, thick=12):
    """A raspberry about c, k its size, its open end looking along ax."""
    x = W.unit(np.cross(U + 0.01 * S, ax))
    y = np.cross(ax, x)
    prz = [-900, -840, -690, -440, -120, 160, 360]
    prr = [40, 190, 390, 545, 625, 640, 600]
    # walk the profile so that the rows of beads are evenly spaced along the skin
    zs = np.linspace(-900, 360, 240)
    rs = np.interp(zs, prz, prr)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(zs), np.diff(rs)))])
    part = w.part
    step = s[-1] / rows
    w.part = part + " beads"
    for j in range(rows):
        at = step * (j + 0.55)
        z, r = np.interp(at, s, zs), np.interp(at, s, rs)
        dz, dr = np.interp(at + 20, s, zs) - z, np.interp(at + 20, s, rs) - r
        n = max(3, int(round(math.tau * r / (step * 1.06))))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n + 0.13 * math.sin(2 * j)
            o = x * math.cos(a) + y * math.sin(a)
            nn = W.unit(o * dz - ax * dr)
            p = c + (o * r + ax * z) * k
            R = step * 0.50 * k
            top = p + nn * R * 0.95
            if np.linalg.norm(top) > 1118:
                continue
            T.turned(w, p - nn * R * 0.12, nn, lambda t: (R * math.cos(1.45 * t) ** 0.75, R * 1.08 * math.sin(1.5 * t)), nb[0], nb[1], bead, thick=thick)
            if hair is not None and (i + j) % 2 == 0 and np.linalg.norm(top + nn * 90 * k) < 1118:
                w.rod([top + nn * 8, top + nn * 60 * k + y * 14, top + nn * 105 * k + y * 40], 13, 12, 34, hair)
    if hollow:
        w.part = part + " lining"
        n = 48
        T.sheet(w, lambda a, t: c + ((x * math.cos(a) + y * math.sin(a)) * np.interp(-740 + 1090 * t, [-740, -690, -520, -240, 100, 350], [60, 190, 370, 490, 535, 540]) + ax * (-740 + 1090 * t)) * k,
                [math.tau * i / n for i in range(n + 1)], np.linspace(0, 1, 16), pale, thick=thick,
                skip=lambda i, j: (i * 3 + j * 5) % 17 == 0)
    w.part = part


def sprig(w, p, d, up, L, leaf_, pale):
    """Three leaflets on one stalk, green on top and white under."""
    side = W.unit(np.cross(up, d))
    n = W.unit(np.cross(d, side))
    for b, l2 in ((0, L), (1.0, 0.78 * L), (-1.0, 0.78 * L)):
        e = W.unit(d * math.cos(b) + side * math.sin(b))
        q = p + d * (0.35 * L if b == 0 else 0.12 * L)
        if np.linalg.norm(q + e * l2) < 1115:
            T.leaf(w, q, e, n if n @ up > 0 else -n, l2, 0.62 * l2, leaf_, fold=0.24, thick=11)


def build(w):
    leaf_, pale, bead = W.TEAMS
    ax = W.unit(G * 0.80 + U * 0.60)
    w.part = "berry"
    berry(w, U * 0, 1.0, ax, bead, pale, pale)
    w.part = "cane"                                             # over the top, and armed
    arch = [P(860, -620, -260), P(930, -60, -480), P(760, 480, -620), P(330, 850, -560), P(-160, 960, -430), P(-620, 840, -260), P(-900, 540, -160)]
    line = [p for p in W.resample(arch, 40) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 46 - 22 * t, 9, 40, leaf_, thick=13)
    for k in range(3, len(line) - 2, 3):
        d = W.unit(line[k + 1] - line[k])
        a = 2.39996 * k
        q = W.unit(np.cross(d, G))
        o = q * math.cos(a) + np.cross(d, q) * math.sin(a)
        r = 46 - 22 * k / len(line)
        w.rod([line[k] + o * (r + 14), line[k] + o * (r + 44) - d * 12, line[k] + o * (r + 66) - d * 34], 17, 16, 28, pale, taper=lambda t: 1.3 - 0.9 * t)
    w.part = "plug"                                             # what it left behind
    for q, (t, bare) in enumerate(((0.46, True), (0.56, False), (0.68, False), (0.79, True), (0.92, False), (0.33, False))):
        p = line[int(t * (len(line) - 1))]
        c = p - U * 175 + G * (60 + 30 * math.sin(3 * q))
        if np.linalg.norm(c) < 640:
            c = c * 660 / np.linalg.norm(c)
        w.rod([p, (p + c) / 2 + G * 26, c + U * 96], 18, 16, 32, leaf_)
        T.turned(w, c + U * 78, -U, lambda t: (np.interp(t, [0, 0.2, 0.6, 1], [40, 52, 40, 10]), 150 * t), 11, 6, pale, thick=12)
        for m in range(5):
            b = 1.2566 * m
            o = S * math.cos(b) + G * math.sin(b)
            T.leaf(w, c + U * 96 + o * 30, W.unit(o + 0.35 * U), U, 92, 40, leaf_, fold=0.1, thick=10)
        if not bare:
            berry(w, c + U * 6, 0.155, U, bead, pale, None, rows=5, nb=(5, 2), hollow=False, thick=10)
    w.part = "leaves"
    for k in range(4, len(line) - 1, 4):
        d0 = W.unit(line[k + 1] - line[k - 1])
        a = 1.9 * k
        o = W.unit(np.cross(d0, G)) * math.cos(a) + np.cross(d0, W.unit(np.cross(d0, G))) * math.sin(a)
        d = W.unit(o + 0.3 * d0 - 0.2 * U)
        p = line[k] + d * 70
        if clear(p + d * 200, 330) and np.linalg.norm(p + d * 200) > 720:
            sprig(w, p, d, U, 250, leaf_, pale)
    w.part = "basket"                                           # one for the basket
    c = P(-430, land(-430, 600), 600)
    f = lambda a, t: c + (S * math.cos(a) + G * math.sin(a)) * (104 + 36 * t) + U * (6 + 118 * t)
    T.sheet(w, f, [math.tau * i / 26 for i in range(27)], np.linspace(0, 1, 6), lambda i, j: pale if (i + j) % 2 else leaf_, thick=13)
    w.rod([c + S * 142 * math.cos(b) + U * (126 + 150 * math.sin(b)) for b in np.linspace(0, math.pi, 14)], 24, 14, 33, pale, normal=G)
    for q in range(4):
        b = 1.57 * q + 0.5
        berry(w, c + (S * math.cos(b) + G * math.sin(b)) * 62 + U * 128, 0.085, W.unit(U + 0.4 * S * math.sin(3 * q)), bead, pale, None, rows=4, nb=(5, 2), hollow=False, thick=10)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 880 or foot @ G > 320):
            tree(w, foot, 980, 48, pale, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-150, 560, 970).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(-1040, 130, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -230, 1050).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "behind": {"pos": P(-520, 330, -920).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Brambles", "cytoplasm": ("Bee", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hornet", "Charge"), ("Butterfly", "Space"), ("Gecko", "Time"))]
HIVES = []
