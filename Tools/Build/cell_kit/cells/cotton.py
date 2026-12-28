"""A cotton boll burst open, five great locks of it round the core.

It is a fruit. It has packed its seeds so well that nobody ever asks about the seeds.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "cotton"
SEED = 2339
NAME = "Not a Cloud"
DESCRIPTION = "It went off with a small dry crack and this came out, five handfuls of it, much more than could possibly have been in there. It is not a cloud. It is not snow, or a sheep, though people have told travellers that it was a sheep. It is what a seed wears so as to be carried off by the wind, and it has been a good deal luckier than that. Fly in between two soft ones, round the core, behind them where the case is still sharp, and out. You are wearing some."
ORIGIN = {
    "maker": "a long hot summer, and a seed that wanted to travel",
    "today": "prisms in a cell are hard, and stay where they are put",
    "needs": "a flora that gives way when a pilot goes through it, and leaves a little of itself on the wing",
}
U = W.unit(np.array([-0.05, 0.99, 0.03]))
G = W.unit(np.array([-0.71, 0.0, 0.7]) - U * (np.array([-0.71, 0.0, 0.7]) @ U))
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


AXIS = W.unit(G * 0.84 + U * 0.54)


def boll(w, c, k, ax, wool, case, leaf_, nu=38, nt=21, thick=11, fibres=True):
    """An open boll about c, k its size, looking along ax."""
    x = W.unit(np.cross(U + 0.01 * S, ax))
    y = np.cross(ax, x)
    part = w.part
    ok = lambda p: 424 < np.linalg.norm(p) < 1122
    for q in range(5):
        a = math.tau * q / 5 + math.pi / 2 + math.pi / 5
        o, s = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        def lock(b, t, q=q):                                    # a lump made of lumps
            th = math.pi * (0.03 + 0.94 * t)
            n = o * math.cos(th) * 1.0 + (s * math.cos(b) + ax * math.sin(b)) * math.sin(th)
            puff = 0.80 + 0.40 * abs(math.sin(2 * b + 1.3 * q + 1.1 * math.sin(2 * th)) * math.sin(2.6 * th + 0.7 * q)) ** 0.6 * math.sin(th) ** 0.4 + 0.07 * math.sin(7 * b + 5 * th)
            pinch = 1 - 0.30 * (0.5 - 0.5 * math.cos(th)) ** 2
            return c + (o * 740 + ax * 40 + (o * (n @ o) * 300 + s * (n @ s) * 455 * pinch + ax * (n @ ax) * 370 * pinch) * puff) * k
        w.part = part + " wool"
        T.sheet(w, lock, [math.tau * i / nu for i in range(nu + 1)], np.linspace(0, 1, nt), wool, thick=thick, skip=lambda i, j: not ok(lock(math.tau * (i + 0.5) / nu, (j + 0.5) / (nt - 1))))
        a2 = a + math.pi / 5
        o2, s2 = x * math.cos(a2) + y * math.sin(a2), -x * math.sin(a2) + y * math.cos(a2)
        def burr(u, t):
            R = np.interp(t, [0, 0.25, 0.55, 0.8, 1], [130, 420, 760, 980, 1085])
            Z = np.interp(t, [0, 0.25, 0.55, 0.8, 1], [-590, -545, -440, -270, 40])
            return c + (o2 * R + ax * (Z + 90 * u * u) + s2 * u * np.interp(t, [0, 0.25, 0.55, 0.8, 1], [85, 240, 270, 150, 14])) * k
        w.part = part + " case"
        T.sheet(w, burr, np.linspace(-1, 1, max(4, nu // 4)), np.linspace(0, 1, nt + 2), case, thick=thick + 2, skip=lambda i, j: not ok(burr(0, (j + 0.5) / (nt + 1))))
        if fibres:
            w.part = part + " wisps"
            for m in range(18):
                b, t = 2.39996 * m + q, 0.12 + 0.76 * ((m * 0.618) % 1)
                p = lock(b, t)
                n = W.unit(p - (c + (o * 740 + ax * 40) * k))
                r2 = T.round_about(n, 1.7 * m)
                pts = [p + n * 14, p + n * 60 + r2 * 16, p + n * 100 + r2 * 60, p + n * 116 + r2 * 112]
                if all(ok(e) and clear(e, 200) for e in pts):
                    w.rod(pts, 20, 18, 36, wool, taper=lambda t: 1.3 - 0.9 * t)
    w.part = part


def build(w):
    leaf_, case, wool = W.TEAMS
    w.part = "boll"
    boll(w, U * 0, 1.0, AXIS, wool, case, leaf_)
    w.part = "stalk"
    line = [p for p in W.resample([-AXIS * 610, -AXIS * 760, P(0, -560, -800), P(-20, land(-20, -700), -700)], 40) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 40 + 14 * t, 9, 40, case, thick=13)
    w.part = "row"                                              # the rest of the row
    for q, (s, g, h, k) in enumerate(((-700, -330, 900, 0.20), (690, -400, 1000, 0.19), (-330, -700, 1280, 0.18), (330, -760, 1160, 0.16), (-820, 240, 560, 0.15), (830, 160, 600, 0.15))):
        b = P(s, land(s, g), g)
        e = b + U * h + P(40 * math.sin(3 * q), 0, 30)
        if np.linalg.norm(e) > 1000:
            e = e * 1000 / np.linalg.norm(e)
        ax = W.unit(-e * 0.3 / 900 + G + 0.5 * U)
        c = e + ax * 600 * k
        boll(w, c, k, ax, wool, case, leaf_, nu=9, nt=6, thick=11, fibres=False)
        pts = [p for p in W.resample([b, (b + e) / 2 + S * 40 * math.sin(2 * q), e], 38) if 440 < np.linalg.norm(p) < 1112]
        T.stem(w, pts, lambda t: 30 - 14 * t, 7, 38, case, thick=12)
        for m in range(4):                                      # hand-shaped leaves
            p = pts[int((0.2 + 0.2 * m) * (len(pts) - 1))]
            a = 2.39996 * m + q
            d = W.unit(S * math.cos(a) + G * math.sin(a) + 0.25 * U)
            sd = W.unit(np.cross(U, d))
            n = np.cross(d, sd)
            n = n if n @ U > 0 else -n
            p = p + d * 74
            for b2, L in ((0, 190), (0.95, 150), (-0.95, 150)):
                d2 = W.unit(d * math.cos(b2) + sd * math.sin(b2))
                if np.linalg.norm(p + d2 * L) < 1112 and clear(p, 330) and np.linalg.norm(p + d2 * L) > 460:
                    T.leaf(w, p + d2 * 14, d2, n, L, 92, leaf_, fold=0.2, thick=11)
    w.part = "adrift"                                           # some has gone already
    for q in range(11):
        a = 2.39996 * q
        r = 700 + 270 * ((q * 0.618) % 1)
        c = P(r * math.cos(a), 560 - 420 * ((q * 0.37) % 1), r * math.sin(a))
        if not clear(c, 300) or not 620 < np.linalg.norm(c) < 1050:
            continue
        T.turned(w, c - U * 40, W.unit(U + 0.5 * S * math.sin(q)), lambda t: (52 * math.sin(math.pi * (0.08 + 0.84 * t)) * (1 + 0.16 * math.sin(9 * t + q)), 88 * t), 9, 5, wool, thick=11)
        for m in range(4):
            d = T.round_about(U, 1.57 * m + q)
            w.rod([c + d * 62, c + d * 100 + U * 26, c + d * 126 + U * 70], 12, 11, 34, wool)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 900 or foot @ G > 300):
            tree(w, foot, 980, 48, case, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 900 or p @ G > 300):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 480, 1000).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(690, 600, 640).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-430, -200, 1010).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "behind": {"pos": P(-640, 460, -790).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Knittingball", "membrane": "Mindbelow", "cytoplasm": ("Ploughing", "layers"), "sky": "Ifyouwouldntmind"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Gecko", "Time"), ("Hornet", "Charge"))]
HIVES = []
