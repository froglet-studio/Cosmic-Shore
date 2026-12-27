"""A loofah on its vine with the skin half off, all net and corridors, and the core in the middle of the net.

It has never seen the sea.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "loofah"
SEED = 2543
NAME = "It Did Not Come from the Sea"
DESCRIPTION = "Ask anybody. They will tell you that divers bring it up. They can see it in their minds, the man with the knife, the bubbles, the coral. It grew on a fence. It is a cucumber that was left too long, and dried, and its skin came off, and what was holding it up all that time turned out to be this. It does not mind about the divers. It would quite like to have been there. Fly in through the net where the skin has come away, along a corridor, round the core, and out at the open end with all the seeds."
ORIGIN = {
    "maker": "a fence, a hot September, and somebody who forgot to pick it",
    "today": "when a flora in a cell dries out there is nothing left of it",
    "needs": "a flora whose veins stay standing as a net, to be flown through, after the rest has gone",
}
U = W.unit(np.array([0.05, 0.99, -0.03]))
G = W.unit(np.array([-0.71, 0.04, 0.7]) - U * (np.array([-0.71, 0.04, 0.7]) @ U))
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


LONG = W.unit(S * 0.86 + U * 0.50 + G * 0.10)
O1 = W.unit(np.cross(LONG, W.unit(U * 0.3 + G)))
O2 = np.cross(O1, LONG)


def net(w, c, k, x, o1, o2, dom, dom2, turns=1.15, ways=15, wide=20, inside=True, step=44, open_=None):
    """The veins of a long fruit about c, lying along x: two crossing families of strands and the walls inside."""
    ok = lambda p: 430 < np.linalg.norm(p) < 1112
    rs = lambda t: np.interp(t, [0, 0.05, 0.18, 0.40, 0.62, 0.82, 0.95, 1], [130, 260, 430, 590, 640, 580, 400, 240])
    def f(a, t, s=1.0):
        r = rs(t) * s * (1 + 0.035 * math.cos(10 * a))
        return c + (x * (-1030 + 2060 * t) + (o1 * math.cos(a) + o2 * math.sin(a)) * r) * k
    part = w.part
    for e in (-1, 1):
        w.part = part + (" warp" if e > 0 else " weft")
        for q in range(ways):
            a0 = math.tau * q / ways
            pts = [f(a0 + e * math.tau * turns * t * 0.55 + 0.09 * math.sin(21 * t + 2 * q), t, 1.0 if e > 0 else 0.945) for t in np.linspace(0.01, 0.99, 90)]
            pts = W.resample(pts, step)
            run = []
            for p in list(pts) + [None]:
                if p is not None and ok(p) and clear(p, 150):
                    run.append(p)
                else:
                    if len(run) > 2:
                        w.rod(run, wide, wide * 0.72, step - 1, dom)
                    run = []
    if inside:                                                  # three corridors, side by side, with holes in the walls
        w.part = part + " walls"
        for q in range(3):
            a = math.tau * q / 3 + 0.5
            o = o1 * math.cos(a) + o2 * math.sin(a)
            for m in range(5):
                h = 0.16 + 0.17 * m
                pts = []
                for t in np.linspace(0.05, 0.95, 60):
                    pts.append(c + (x * (-1030 + 2060 * t) + o * rs(t) * min(0.92, h + 0.06 * math.sin(13 * t + m))) * k)
                run = []
                for p in list(W.resample(pts, step)) + [None]:
                    if p is not None and np.linalg.norm(p) > 440 and ok(p) and clear(p, 150):
                        run.append(p)
                    else:
                        if len(run) > 2:
                            w.rod(run, 16, 13, step - 1, dom2)
                        run = []
            for i in range(22):
                t = 0.08 + 0.84 * i / 21
                e0, e1 = (0.12, 0.52) if i % 2 else (0.46, 0.90)
                b = c + x * (-1030 + 2060 * t) * k
                seg = [p for p in W.resample([b + o * rs(t) * e0 * k, b + o * rs(t) * e1 * k + x * 40 * k], 36) if ok(p) and clear(p, 150)]
                if len(seg) > 2:
                    w.rod(seg, 15, 13, 35, dom2)
    w.part = part
    return f


def build(w):
    leaf_, wall, vein = W.TEAMS
    w.part = "net"
    f = net(w, U * 0, 1.0, LONG, O1, O2, vein, wall)
    w.part = "skin"                                             # still on at one end, and coming away in strips
    for q in range(7):
        a0 = math.tau * q / 7 + 0.2
        end = 0.34 + 0.12 * math.sin(2.3 * q)
        def strip(v, t, a0=a0, end=end):
            u = 0.02 + end * t
            lift = 1.09 + 0.62 * max(0, t - 0.52) ** 1.6
            p = f(a0 + 0.36 * v, u, lift)
            return p * min(1, 1098 / np.linalg.norm(p))
        T.sheet(w, strip, np.linspace(-1, 1, 6), np.linspace(0, 1, 17), leaf_, thick=12,
                skip=lambda i, j, g=strip: not 440 < np.linalg.norm(g(-1 + 0.4 * (i + 0.5), (j + 0.5) / 16)) < 1118 or not clear(g(0, (j + 0.5) / 16), 170))
    w.part = "seeds"                                            # flat and black, and rattling
    for q in range(26):
        t = 0.60 + 0.42 * q / 26
        a = W.GOLDEN * q
        p = LONG * (-1030 + 2060 * t) + (O1 * math.cos(a) + O2 * math.sin(a)) * (330 * ((q * 0.7549) % 1) + 90)
        if 480 < np.linalg.norm(p) < 1080 and clear(p, 190):
            d = T.round_about(LONG, 2.2 * q)
            T.leaf(w, p, d, W.unit(np.cross(d, LONG)), 84, 54, wall, fold=0.0, thick=14)
    w.part = "stalk"
    e = -LONG * 1030
    e = e * min(1, 1080 / np.linalg.norm(e))
    w.part = "fence"                                            # where it really comes from
    for q in range(9):
        s = -860 + 215 * q
        g = -math.sqrt(max(0, 860 ** 2 - (0.75 * s) ** 2)) * 0.88
        b = P(s, land(s, g) - 10, g)
        t0 = P(s, 60 + 22 * math.sin(3 * q), g)
        if np.linalg.norm(t0) < 1090 and np.linalg.norm(b) < 1110:
            w.rod([p for p in W.resample([b, t0], 46) if np.linalg.norm(p) < 1112], 74, 18, 45, wall, normal=W.unit(-P(s, 0, g)))
    for h in (-420, -80):
        pts = [P(s, h, -math.sqrt(max(0, 860 ** 2 - (0.75 * s) ** 2)) * 0.88 + 40) for s in np.linspace(-830, 830, 40)]
        w.rod([p for p in W.resample(pts, 44) if 640 < np.linalg.norm(p) < 1100], 34, 18, 43, wall)
    w.part = "vine"
    for q in range(3):
        pts = [P(-900 + 1800 * t, 130 + 60 * q + 90 * math.sin(7 * t + 2 * q), -math.sqrt(max(0, 900 ** 2 - (0.75 * (-900 + 1800 * t)) ** 2)) * 0.88 + 50 * math.cos(9 * t + q)) for t in np.linspace(0, 1, 60)]
        pts = [p for p in W.resample(pts, 38) if 660 < np.linalg.norm(p) < 1100 and clear(p, 220)]
        if len(pts) < 5:
            continue
        T.stem(w, pts, lambda t: 18, 5, 38, leaf_, thick=11)
        for i in range(3 + q, len(pts) - 2, 6):
            o = W.unit(U * (1 if i % 2 else -1) + 0.5 * G + 0.3 * S * math.sin(i))
            c = pts[i] + o * 90
            if not clear(c, 300) or np.linalg.norm(c) > 1000:
                continue
            w.rod([pts[i] + o * 20, c], 13, 12, 34, leaf_)
            sd = W.unit(np.cross(o, G))
            for m, L in ((0, 150), (0.9, 118), (-0.9, 118)):      # leaves with five corners
                T.leaf(w, c + (o * math.cos(m) + sd * math.sin(m)) * 10, W.unit(o * math.cos(m) + sd * math.sin(m) + 0.2 * G), G, L, 76, leaf_, fold=0.14, thick=11)
        for i in range(8 + 3 * q, len(pts) - 2, 17):            # and one yellow flower at a time
            c = pts[i] + G * 70 + U * 60
            if clear(c, 300) and np.linalg.norm(c) < 1040:
                for m in range(5):
                    a = math.tau * m / 5
                    d = S * math.cos(a) + U * math.sin(a)
                    T.leaf(w, c + d * 14, W.unit(d + 0.3 * G), G, 88, 70, vein, fold=0.06, thick=11)
    w.part = "others"                                           # picked in time, and still in their skins
    for q, (s, u, g, L, a) in enumerate(((560, 330, -640, 330, -1.35), (-420, 480, -700, 300, -1.6), (820, 200, -330, 280, -1.5), (-860, 330, -230, 300, -1.45))):
        c = P(s, u, g)
        x = W.unit(S * math.cos(a) + U * math.sin(a))
        if np.linalg.norm(c) < 1010 and np.linalg.norm(c + x * L) < 1080:
            T.turned(w, c, x, lambda t: (np.interp(t, [0, 0.08, 0.4, 0.75, 0.95, 1], [18, 44, 66, 74, 50, 20]), L * t), 12, 12, lambda i, j: wall if i % 4 == 0 else leaf_, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 250):
            tree(w, foot, 980, 48, wall, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-130, 380, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "end": {"pos": P(700, 130, 830).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-480, 960, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "below": {"pos": P(330, -560, 900).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Rainforest", "cytoplasm": ("Slicing", "layers"), "sky": "Upwelling"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Gecko", "Time"))]
HIVES = []
