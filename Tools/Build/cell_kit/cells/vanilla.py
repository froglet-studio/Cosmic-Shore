"""A vanilla orchid, five long narrow petals and a rolled trumpet with a frilled lip, and the core down the trumpet.

It opens in the morning and it is over by lunch. Somebody has to come round with a stick.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "vanilla"
SEED = 2789
NAME = "Nothing Plain About It"
DESCRIPTION = "People say its name when they mean ordinary. It is an orchid. It climbs forty feet up another tree and it opens one flower, for one morning, once, and there was only ever one small bee in the world that knew what to do about it, and that bee does not travel. So everybody else has to go round before lunch, to every flower, with a splinter of wood, and do it by hand. It was a boy of twelve who worked out how. Then you wait nine months. Then you wait again. Fly in along the narrow petals, down the frilled trumpet, round the core, and out past the beans."
ORIGIN = {
    "maker": "a climbing orchid, one bee that stayed at home, and a boy with a splinter of wood",
    "today": "a flora in a cell seeds itself whether or not anyone calls",
    "needs": "a flora that sets fruit only if a pilot flies into its flower in the few minutes that it is open, and gives the whole cell its scent if they do",
}
U = W.unit(np.array([0.04, 0.99, -0.05]))
G = W.unit(np.array([-0.7, 0.06, -0.71]) - U * (np.array([-0.7, 0.06, -0.71]) @ U))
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


FA = W.unit(G * 0.93 + U * 0.26 + S * 0.24)
FY = W.unit(U - FA * (U @ FA))
FX = np.cross(FY, FA)


def orchid(w, c, k, fa, fx, fy, pale, lip, green, big=True, shut=0.0):
    ok = (lambda p: 440 < np.linalg.norm(p) < 1112) if big else (lambda p: 560 < np.linalg.norm(p) < 1112)
    part = w.part
    w.part = part + " petals"
    for q in range(5):
        a = math.tau * q / 5 + math.pi / 2
        o = fx * math.cos(a) + fy * math.sin(a)
        s = np.cross(fa, o)
        def f(v, t, o=o, s=s, q=q):                             # long and narrow, thrown back, with a twist at the end
            r = 480 + 600 * t
            tw = 0.7 * t * t * (1 if q % 2 else -1)
            wd = 118 * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.7
            x = s * math.cos(tw) + fa * math.sin(tw)
            z = fa * (-170 + 250 * math.sin(math.pi * 0.80 * t) - 210 * t ** 2)
            p = c + (o * r * (1 - 0.65 * shut) + z * (1 - shut) + fa * 700 * shut * t + x * wd * v + fa * -26 * v * v) * k
            return p
        nv, nt = (7, 15) if big else (3, 6)
        T.sheet(w, f, np.linspace(-1, 1, nv), np.linspace(0, 1, nt), pale, thick=13 if big else 11,
                skip=lambda i, j, f=f: not ok(f(-1 + 2 * (i + 0.5) / (nv - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 170))
        if big:
            w.part = part + " midribs"
            pts = [f(0, t) + fa * 34 for t in np.linspace(0.08, 0.92, 14)]
            pts = [p for p in W.resample(pts, 36) if ok(p) and clear(p, 180)]
            if len(pts) > 1:
                w.rod(pts, 15, 13, 35, green)
            w.part = part + " petals"
    if shut:
        w.part = part
        return
    w.part = part + " trumpet"                                  # one petal, rolled round on itself, and crimped at the edge
    na, nt = (33, 17) if big else (9, 5)
    AA = np.linspace(0, math.tau, na)
    def tr(a, t):
        r = 480 - 30 * math.sin(math.pi * min(1, t * 1.5)) + 330 * max(0, t - 0.52) ** 1.35 * 1.15
        if t < 0.22:
            r = 470 * math.sin(math.pi / 2 * (0.30 + 0.70 * t / 0.22))
        fr = max(0, t - 0.62) / 0.38
        r *= 1 + 0.11 * fr * math.sin(9 * a)
        z = -520 + 960 * t + 55 * fr * math.cos(9 * a) - 190 * fr ** 2 * (0.5 - 0.5 * math.cos(a - math.pi / 2))
        return c + ((fx * math.cos(a) + fy * math.sin(a)) * r + fa * z) * k
    TT = np.linspace(0, 1, nt)
    T.sheet(w, tr, AA, TT, lip, thick=12 if big else 11,
            skip=lambda i, j: not ok(tr((AA[i] + AA[i + 1]) / 2, (TT[j] + TT[j + 1]) / 2)) or not clear(tr(AA[i], (TT[j] + TT[j + 1]) / 2), 170))
    if big:
        w.part = part + " beard"                                # a runway of little hairs, for the bee that is not coming
        for r in range(9):
            for i in range(5):
                a = -math.pi / 2 + (i - 2) * 0.16
                p = tr(a, 0.60 + 0.040 * r)
                n = W.unit(c + fa * ((p - c) @ fa) - p)
                if ok(p + n * 90) and clear(p, 190):
                    w.rod([p + n * 22, p + n * 52, p + n * 84], 13, 12, 31, pale)
        w.part = part + " frill"
        pts = [tr(a, 1.0) + fa * 30 for a in np.linspace(0, math.tau, 90)]
        pts = [p for p in W.resample(pts, 44) if ok(p) and clear(p, 180)]
        w.rod(pts, 20, 15, 43, pale)
    w.part = part


def bean(w, c, o, L, dom, k=1.0):
    pts = [c + o * L * t - U * L * (0.15 * t + 0.85 * t * t) + S * 14 * math.sin(5 * t) for t in np.linspace(0, 1, 9)]
    pts = [p for p in W.resample(pts, 30) if 560 < np.linalg.norm(p) < 1108 and clear(p, 210)]
    if len(pts) > 2:
        w.rod(pts, 24 * k, 20 * k, 29, dom, taper=lambda t: 0.75 + 0.35 * math.sin(math.pi * t))


def build(w):
    leaf_, lip, pale = W.TEAMS
    w.part = "great"
    orchid(w, U * 0, 1.0, FA, FX, FY, pale, lip, leaf_)
    w.part = "stalk"
    b = -FA * 560
    pts = [b, b - FA * 130 - U * 30, P(-300, 240, -900), P(-420, 420, -860)]
    w.rod([p for p in W.resample(pts, 32) if 520 < np.linalg.norm(p) < 1100], 60, 54, 31, leaf_)
    w.part = "host"                                             # it is climbing somebody else
    line = [p for p in W.resample([P(-460, land(-460, -640), -640), P(-480, -80, -780), P(-440, 420, -800), P(-300, 850, -580)], 34) if 600 < np.linalg.norm(p) < 1098]
    T.stem(w, line, lambda t: 92 - 30 * t, 9, 33, lip, thick=13)
    w.part = "vine"
    pts = []
    for i in range(70):
        t = i / 69
        p = line[min(len(line) - 1, int(t * (len(line) - 1)))]
        a = 13 * t
        pts.append(p + (S * math.cos(a) + G * math.sin(a)) * (150 - 30 * t))
    vine = [p for p in W.resample(pts, 34) if 600 < np.linalg.norm(p) < 1100 and clear(p, 170)]
    w.rod(vine, 28, 26, 33, leaf_)
    for q in range(15):
        c = vine[int((0.04 + 0.065 * q) * (len(vine) - 1))]
        o = W.unit(W.unit(c - line[int((0.04 + 0.065 * q) * (len(line) - 1))]) + 0.4 * U)
        if clear(c + o * 160, 230) and np.linalg.norm(c + o * 190) < 1108:
            T.leaf(w, c + o * 30, o, U, 180, 60, leaf_, fold=0.1, thick=12)
    w.part = "over"                                             # and along, and it has hung its beans out
    pts = [P(-300, 850, -580), P(-60, 1000, -330), P(360, 940, -330), P(760, 640, -330), P(960, 260, -300)]
    arch = [p for p in W.resample(pts, 36) if 640 < np.linalg.norm(p) < 1100]
    w.rod(arch, 30, 28, 35, leaf_)
    w.part = "beans"
    for q in range(7):
        c = arch[int((0.10 + 0.13 * q) * (len(arch) - 1))] - U * 24
        for m in range(5):
            a = math.tau * m / 5 + q
            bean(w, c, W.unit(S * math.cos(a) + G * math.sin(a)) * 0.42, 210 + 40 * ((m * 0.618 + q * 0.3) % 1), lip)
    w.part = "tomorrow"                                         # tomorrow's, and the day after's
    for q, (s, u, g, sh) in enumerate(((-740, 440, -400, 0.0), (820, 90, -420, 0.9), (640, 480, -540, 0.0), (-880, 60, -260, 0.9), (-700, -200, -560, 0.0))):
        c = P(s, u, g)
        if not clear(c, 300) or not 720 < np.linalg.norm(c) < 960:
            continue
        fa = W.unit(P(0, 100, 950) - c * 0.7)
        fy = W.unit(U - fa * (U @ fa))
        orchid(w, c, 0.16, fa, np.cross(fy, fa), fy, pale, lip, leaf_, big=False, shut=sh)
    w.part = "drying"                                           # then you wait again
    for q in range(4):
        s, g = -360 + 250 * q, 620 - 60 * (q % 2)
        c = P(s, land(s, g) + 60, g)
        if not clear(c, 250):
            continue
        h = W.unit(S * 0.94 + G * 0.34 * (-1) ** q)
        x = np.cross(h, U)
        for m in range(7):
            o = x * (m % 4 - 1.5 + 0.5 * (m // 4)) * 28 + U * 26 * (m // 4)
            w.rod([c + o - h * 86, c + o, c + o + h * 86], 19, 17, 82, lip)
        w.rod([c + x * z * 62 + U * (44 if abs(z) < 0.9 else 12) for z in (-1, -0.5, 0, 0.5, 1)], 24, 11, 32, pale)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, pale, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-90, 240, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(1090, 160, 340).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-470, 860, 620).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(470, -330, 980).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flowerpot", "membrane": "Rainforest", "cytoplasm": ("Bakery", "layers"), "sky": "Glasshouse"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
