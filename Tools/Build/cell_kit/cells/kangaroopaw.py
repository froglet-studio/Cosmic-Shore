"""One kangaroo paw held out to be shaken, five furry fingers and a thumb curled round the core, every one of them a flower split open at the end.

It is very pleased to meet you.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "kangaroopaw"
SEED = 2971
NAME = "How Do You Do"
DESCRIPTION = "It is not a paw. It is a flower. Somebody told it once that it looked like a paw, and it went very quiet, and it has had its hand out ever since. It has excellent manners. It stands by the side of the road in the red dirt in all that sun with its fingers just so, a bit furry, and it waits. The birds shake it. They have to lean right in to do it, and it pats each of them on the top of the head with a little yellow dust, a different place for every sort, so that they do not mix it up. The kangaroos have never once said anything. Fly in between the fingers, round the core, down the wrist and out. It would be rude not to."
ORIGIN = {
    "maker": "red dirt, a long straight road, and birds who lean in",
    "today": "a flora takes no notice of what brushes by it",
    "needs": "a flora that marks each pilot who passes through it, in a place of their own, and knows them when they come back",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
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


def finger(w, pts, k, skin, pale, fuzz=True, wide=(62, 98)):
    """One flower of it, a furry tube split at the end into six claws, with a row of anthers looking out."""
    pts = list(W.resample(pts, 33))
    n = len(pts)
    T.stem(w, pts, lambda t: wide[0] + (wide[1] - wide[0]) * math.sin(math.pi / 2 * t), 11 if fuzz else 6, 32, skin, thick=14 if fuzz else 11)
    d = W.unit(pts[-1] - pts[-3])
    x = T.round_about(d, 0.4 + k); y = np.cross(d, x)
    part = w.part
    if fuzz:
        w.part = part + " fur"
        for i in range(2, n - 1, 2):
            t_ = W.unit(pts[i + 1] - pts[i - 1])
            a0, b0 = T.round_about(t_, 0.0), None
            b0 = np.cross(t_, a0)
            r = wide[0] + (wide[1] - wide[0]) * math.sin(math.pi / 2 * i / n)
            for q in range(8):
                a = math.tau * (q + 0.5 * (i % 4 == 0)) / 8
                o = a0 * math.cos(a) + b0 * math.sin(a)
                p = pts[i] + o * (r + 17)
                e = p + o * 34 + t_ * 38
                if 440 < np.linalg.norm(p) and np.linalg.norm(e) < 1106:
                    w.rod([p, e], 11, 11, 50, skin)
    w.part = part + " claws"
    e0, r = pts[-1], wide[1]
    for q in range(6):
        a = math.tau * (q + 0.5) / 6
        o = x * math.cos(a) + y * math.sin(a); s = np.cross(d, o)
        L = 175 if fuzz else 60
        def f(v, t, o=o, s=s):
            g = r * 0.56 * v * (1 - t) ** 0.7
            return e0 + d * (12 + L * math.sin(1.35 * t) * 0.72) + o * (r + L * 0.75 * t ** 1.7) + s * g
        us, vs = (np.linspace(-1, 1, 4), np.linspace(0, 0.94, 6)) if fuzz else (np.array([-1.0, 1.0]), np.linspace(0, 0.9, 3))
        T.sheet(w, f, us, vs, pale, thick=12, skip=lambda i, j: not 440 < np.linalg.norm(f(0, (vs[j] + vs[j + 1]) / 2)) < 1104)
        if fuzz:
            p = e0 + o * r * 0.42 + d * 6
            e = p + d * 130 + o * 26
            if np.linalg.norm(e) < 1090 and np.linalg.norm(p) > 440:
                w.rod([p, e], 13, 12, 64, pale)
                w.plate(e + d * 16, o, d, (26, 20, 40), pale)
    w.part = part


def bez(a, b, c, d, n=30):
    return [a * (1 - t) ** 3 + 3 * b * t * (1 - t) ** 2 + 3 * c * t * t * (1 - t) + d * t ** 3 for t in np.linspace(0, 1, n)]


def round_core(pts, least):
    return [W.unit(p) * max(np.linalg.norm(p), least) for p in pts]


def build(w):
    leaf_, pale, skin = W.TEAMS
    palm = P(-60, -560, -260)
    w.part = "wrist"
    b = P(-250, land(-250, -330), -330)
    wrist = [p for p in W.resample([b, P(-200, -800, -340), P(-120, -680, -310), palm], 33) if 520 < np.linalg.norm(p) < 1100]
    T.stem(w, wrist, lambda t: 96 + 40 * t, 12, 32, leaf_, thick=15)
    w.part = "great"
    tips = [((-900, -260, 60), (-900, 260, 260), (-640, 500, 430)),     # the ends of the fingers, and the way there
            ((-560, -200, -760), (-560, 760, -560), (-330, 830, 120)),
            ((60, -120, -900), (60, 960, -640), (30, 940, 230)),
            ((620, -200, -740), (640, 760, -540), (400, 800, 180)),
            ((960, -260, 40), (940, 260, 260), (680, 440, 440)),
            ((-620, -640, 60), (-880, -430, 300), (-800, -120, 430))]  # and the thumb
    for q, (m1, m2, e) in enumerate(tips):
        o = W.unit(P(*m1))
        pts = round_core(bez(palm + o * 40, P(*m1) * 0.86, P(*m2) * 0.92, P(*e)), 585)
        pts = [p for p in W.resample(pts, 33) if np.linalg.norm(p) < 1010]
        w.part = "great"
        finger(w, pts, q, skin, pale)
    w.part = "birds"                                            # shaking hands
    for q, (s, u, g, L) in enumerate(((-420, 660, 700, 130), (610, 130, 760, 120), (260, 930, 420, 110), (-760, 60, 610, 110))):
        c = P(s, u, g)
        if clear(c, 260) and np.linalg.norm(c) < 1010:
            d = W.unit(-c + 200 * S * math.sin(3 * q) + 120 * U)
            up = W.unit(U - d * (U @ d)); s_ = np.cross(d, up)
            T.turned(w, c - d * L * 0.45, d, lambda v: (L * 0.17 * math.sin(math.pi * (0.08 + 0.86 * v)) ** 0.8, L * 0.9 * v), 8, 6, leaf_, thick=11)
            w.rod([c + d * L * 0.48, c + d * L * 0.84 - up * 12], 11, 11, L * 0.36, pale)
            for m in (-1, 1):
                T.leaf(w, c + s_ * m * L * 0.17 + up * L * 0.10, W.unit(s_ * m - d * 0.45 + up * 0.55), up, L * 0.78, L * 0.34, leaf_, fold=0.10, thick=11)
            T.leaf(w, c - d * L * 0.5, -d, up, L * 0.55, L * 0.22, leaf_, fold=0.10, thick=11)
    w.part = "others"                                           # each with its hand out
    for q, (s, g) in enumerate(((-600, 460), (570, 500), (-880, -40), (880, 0), (-640, -540), (640, -520), (60, -880))):
        b = P(s, land(s, g), g)
        h = 380 + 90 * (q % 3)
        lean = T.round_about(U, 1.9 * q)
        top = b + U * h + lean * 90
        if not clear(top, 300) or not 620 < np.linalg.norm(top) < 1010:
            continue
        w.rod(W.resample([b, b + U * h * 0.6 + lean * 20, top], 46), 20, 18, 45, leaf_)
        for m in range(5):
            o = T.round_about(U, math.tau * m / 5 * 0.72 + q)
            pts = bez(top + o * 14, top + o * 70 + U * 10, top + o * 95 + U * 80, top + o * 66 + U * 165, 8)
            if all(480 < np.linalg.norm(p) < 1070 for p in pts):
                finger(w, pts, m, skin, pale, fuzz=False, wide=(13, 22))
        for m in range(7):                                      # strap leaves
            o = T.round_about(U, math.tau * m / 7 + 0.4 * q)
            L = 240 + 50 * (m % 3)
            rib = [b + o * 24 + o * L * 0.75 * t + U * L * (1.05 * t - 0.65 * t * t) for t in np.linspace(0, 1, 6)]
            if all(np.linalg.norm(p) < 1120 and clear(p, 230) for p in rib):
                w.rod(rib, 34, 11, L * 0.2, leaf_)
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
    "whole": {"pos": P(60, 160, 1110).tolist(), "target": P(0, 70, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 260, 700).tolist(), "target": P(0, 70, 0).tolist(), "fov": 120},
    "above": {"pos": P(-560, 830, 610).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(250, -400, 1015).tolist(), "target": P(0, 100, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Greenhouse", "membrane": "Catasleep", "cytoplasm": ("Minnow", "layers"), "sky": "Hewastoldawallaby"}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Mass"), ("Butterfly", "Mass"), ("Beetle", "Time"), ("Ant", "Space"), ("Wisp", "Charge"), ("Butterfly", "Space"))]
HIVES = []
