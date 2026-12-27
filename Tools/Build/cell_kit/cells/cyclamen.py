"""A cyclamen, head down and petals thrown back, with the core in the ring of them.

When it has finished it winds its stalk up like a spring and pulls its seeds down to the ground.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "cyclamen"
SEED = 2351
NAME = "Wound Up"
DESCRIPTION = "It looks as if it is going very fast. It is not going anywhere. It puts its nose down and its ears back and stays like that for a month, under the trees, in a wind that nobody else can feel. Then, when the flower is over, it takes hold of the stalk and winds it, round and round, tight as a watch, and pulls the seeds down to the ground, where the ants are waiting. Fly up between two petals, round the core, over the top, and down through the middle of a spring."
ORIGIN = {
    "maker": "an old wood on a hill, with ants in it",
    "today": "the stem of a flora in a cell only ever gets longer",
    "needs": "a flora that coils its own stem when it has finished, and draws its fruit down to the ground",
}
U = W.unit(np.array([0.05, 0.99, -0.03]))
G = W.unit(np.array([0.71, -0.05, 0.7]) - U * (np.array([0.71, -0.05, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 940.0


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



def nod(w, c, k, up, x, pet, mouth, leaf_, nu=13, nt=26, thick=11):
    """A cyclamen flower about c, k its size, its stalk leaving along up."""
    y = np.cross(up, x)
    part = w.part
    tt = [0, 0.10, 0.20, 0.32, 0.55, 0.80, 1]
    rr, zz, ww = [440, 540, 650, 700, 740, 780, 730], [-330, -460, -455, -310, 130, 590, 820], [225, 245, 255, 255, 265, 215, 50]
    for q in range(5):
        a = math.tau * q / 5
        def f(u, t):
            tw = a + 1.05 * t ** 1.5                               # every one has the same twist
            o, s = x * math.cos(tw) + y * math.sin(tw), -x * math.sin(tw) + y * math.cos(tw)
            wd = np.interp(t, tt, ww)
            n = 130 * u * t                             # like the blade of a fan
            return c + (o * (np.interp(t, tt, rr) - 0.10 * wd * u * u + n) + up * np.interp(t, tt, zz) + s * u * wd) * k
        w.part = part + " petals"
        T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), lambda i, j: mouth if j < 0.22 * nt + (2 if i % 3 == 1 else 0) * (nt > 12) else pet, thick=thick,
                skip=lambda i, j: not 424 < np.linalg.norm(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) < 1122)
    w.part = part


def spring(w, b, H, R, turns, dom, pod, face):
    """A wound stalk standing at b, with the seed case at the bottom of it."""
    n = int(turns * 26)
    pts = [b + U * (30 + H * t) + (S * math.cos(math.tau * turns * t + face) + G * math.sin(math.tau * turns * t + face)) * R * (1 - 0.35 * t) for t in np.linspace(0, 1, n)]
    pts = [p for p in W.resample(pts, 38) if 600 < np.linalg.norm(p) < 1112]
    if len(pts) > 5:
        w.rod(pts, 34, 28, 37, dom)
    T.turned(w, b + U * 4, U, lambda t: (0.56 * R * math.sin(math.pi * (0.08 + 0.84 * t)), 1.05 * R * t), 14, 7, pod, thick=12)


def build(w):
    leaf_, mouth, pet = W.TEAMS
    w.part = "flower"
    x = S * math.cos(1.20) + G * math.sin(1.20)                 # a gap to the front
    nod(w, U * 0, 1.0, U, x, pet, mouth, leaf_)
    w.part = "cap"
    for q in range(5):
        a = math.tau * (q + 0.5) / 5
        d = S * math.cos(a) + G * math.sin(a)
        f = lambda u, t: U * (620 - 190 * t * t) + d * (40 + 330 * t) + np.cross(U, d) * u * 92 * math.sin(math.pi * (0.24 + 0.72 * t))
        T.sheet(w, f, [-1, 0, 1], np.linspace(0, 1, 9), leaf_, thick=12)
    w.part = "stalk"                                            # up, over, and all the way down
    line = [p for p in W.resample([U * 640, U * 860, P(-20, 1000, -90), P(-40, 1020, -330), P(-40, 820, -680), P(-20, 330, -960), P(0, -330, -960), P(0, land(0, -760), -760)], 40) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 34 + 14 * t, 9, 40, mouth, thick=13)
    w.part = "springs"
    for q, (s, g, H, R, n) in enumerate(((-430, 610, 470, 122, 4.2), (520, 560, 560, 126, 4.8), (790, -300, 640, 112, 5.4), (-800, -200, 580, 108, 5.0), (40, 700, 210, 96, 2.4))):
        spring(w, P(s, land(s, g), g), H, R, n, mouth, pet, 1.3 * q)
    w.part = "small"
    for q, (s, u, g, k) in enumerate(((-680, 430, -430, 0.19), (660, 520, -470, 0.18), (330, 700, -660, 0.15), (-380, 760, -600, 0.16))):
        c = P(s, u, g)
        yaw = 1.2 * q
        up = W.unit(U + 0.2 * S * math.sin(3 * q) - 0.15 * G)
        x2 = W.unit(np.cross(up, S * math.sin(yaw) + G * math.cos(yaw)))
        nod(w, c, k, up, x2, pet, mouth, leaf_, nu=5, nt=10, thick=11)
        e = c + up * 500 * k
        pts = [p for p in W.resample([e, e + up * 130 * (5 * k), e + U * 90 - G * 120, P(s, (u + land(s, g)) / 2, g - 170), P(s, land(s, g), g - 40)], 36) if 440 < np.linalg.norm(p) < 1112]
        w.rod(pts, 22, 20, 35, mouth)
    w.part = "leaves"                                           # hearts, with a map drawn on each
    for q in range(17):
        a = 2.39996 * q + 0.6
        r = 300 + 480 * math.sqrt((q + 0.5) / 17)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 60 + 40 * math.sin(2 * q), g)
        if not 660 < np.linalg.norm(c) < 1050 or not clear(c, 290) or min(math.hypot(s - p, g - z) for p, z in ((-430, 610), (520, 560), (790, -300), (-800, -200), (40, 700))) < 230:
            continue
        d = W.unit(P(math.cos(a), 0.16, math.sin(a)))
        sd = W.unit(np.cross(U, d))
        n = np.cross(d, sd)
        n = n if n @ U > 0 else -n
        def f(b, t):
            r2 = 168 * (1 - 0.42 * math.exp(-((abs(b) - math.pi) / 0.45) ** 2) + 0.16 * math.exp(-(b / 0.4) ** 2)) * t
            return c + (d * math.cos(b) + sd * math.sin(b)) * r2 + n * 24 * t * t
        T.sheet(w, f, np.linspace(-math.pi, math.pi, 19), [0.12, 0.42, 0.68, 0.86, 1.04], lambda i, j: mouth if j == 2 else leaf_, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 920 or foot @ G > 300):
            tree(w, foot, 980, 48, mouth, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 920 or p @ G > 300):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(160, 130, 1110).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "below": {"pos": P(-330, -500, 920).tolist(), "target": P(0, 40, 0).tolist(), "fov": 118},
    "side": {"pos": P(1070, 60, 130).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(-130, 1080, 330).tolist(), "target": P(0, 40, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Circuscannon", "membrane": "Flowerbed", "cytoplasm": ("Helix", "layers"), "sky": "Tulips"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
