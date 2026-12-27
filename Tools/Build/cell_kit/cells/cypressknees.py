"""A swamp cypress wood at the back, and in front its knees, some hundred of them, hooded, standing in the water round the core.

Nobody knows what they are for. They have come to hear it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "cypressknees"
SEED = 3229
NAME = "They Have Come to Hear It"
DESCRIPTION = "A cypress stands in a swamp, up to its middle, and all round it, out of the water, come its knees. They are about so high. They are smooth, and they have round heads and a sort of hood, and they stand close together and all lean the same way. People have studied them for two hundred years. They are not for breathing, they tried that. They are not for holding on. There was a man who gave it forty years, and at the end he wrote down, purpose not known. Well, look at them. They are a congregation. They came early and they got in rows, with the short ones at the front, and they have been waiting very politely ever since for somebody to say something. And now here is this light. Fly low between the rows, up round the light, out through the big trees, and mind the moss. You need not say much. It is only that they have come such a long way."
ORIGIN = {
    "maker": "a cypress root that wanted to see over the water",
    "today": "a flora sends its stems up and its roots down and never mixes them",
    "needs": "a flora whose roots turn round and come up again wherever there is something to look at",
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


def build(w):
    leaf_, dark, wood_ = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    def bowl(s, g):                                             # the floor rises toward the back, like a chapel gallery
        r = math.hypot(s, g)
        return -min(900 - 330 * max(0, (r - 380) / 620) ** 1.4, math.sqrt(max(1.0, 1100 ** 2 - r * r)))
    def knee(foot, h, r, part, n, m):
        """A hooded knee, leaning a little to the light, with the hood's opening on that side."""
        to = W.unit(-foot + U * (foot @ U))
        lean = 0.20 + 0.10 * math.sin(foot @ S / 60)
        x = np.cross(U, to)
        def f(a, v):
            c = foot + U * h * v + to * h * lean * v * v
            q = r * (0.75 * (1 - v) ** 2.6 + 0.62 + 0.30 * math.exp(-((v - 0.80) / 0.13) ** 2)) * math.sqrt(max(0.0, 1 - max(0, (v - 0.80) / 0.20) ** 2))
            q *= 1 + 0.10 * math.cos(5 * a) * (1 - v)
            return c + (to * math.cos(a) + x * math.sin(a)) * max(q, 5)
        A, V = np.linspace(-math.pi, math.pi, n + 1), np.linspace(0, 0.99, m + 1)
        w.part = part
        face = lambda i, j: abs(mid(A, i)) < 0.75 and 0.68 < mid(V, j) < 0.93
        T.sheet(w, f, A, V, wood_, thick=13, skip=lambda i, j: face(i, j) or not ok(f(mid(A, i), mid(V, j))))
        w.part = part + " faces"                                # it is dark in there, and somebody is listening
        c = f(0, 0.80)
        t = W.unit(to + 0.1 * U)
        if ok(c):
            w.plate(c - t * r * 0.34, t, U, (r * 0.95, 12, h * 0.17), dark)
    rows = ((400, 8, 230, 58), (570, 10, 330, 72), (760, 12, 430, 86), (930, 13, 500, 92))
    for q, (r, n, h, k) in enumerate(rows):
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n + 0.05 * math.sin(5 * i + q)
            s, g = (r + 26 * math.sin(3 * i)) * math.cos(a), (r + 26 * math.sin(3 * i)) * math.sin(a)
            foot = P(s, bowl(s, g), g)
            if clear(foot + U * h, 430) and np.linalg.norm(foot) < 1095:
                knee(foot, h * (1 + 0.22 * math.sin(2.7 * i + q)), k, "great knees", 10 if q > 1 else 8, 8 if q > 1 else 6)
    w.part = "great trunks"                                     # the big trees behind, fluted, standing on their own skirts
    for q, a in enumerate((math.radians(z) for z in (-172, -141, -112, -84, -56, -27, 2 - 10))):
        s, g = 930 * math.cos(a), 930 * math.sin(a)
        lo = -math.sqrt(max(1.0, 1095 ** 2 - 930 ** 2))
        n = 12
        A, V = np.linspace(0, math.tau, n + 1), np.linspace(0, 1, 27)
        def f(b, v, s=s, g=g, lo=lo):
            u = lo + (520 - lo) * v
            r = (62 + 120 * (1 - v) ** 3.2) * (1 + 0.20 * (1 - v) * math.cos(6 * b))
            pull = 1 - 0.12 * max(0, abs(u) - 200) / 400
            return P(s * pull + r * math.cos(b), u, g * pull + r * math.sin(b))
        if clear(P(s, 0, g), 420):
            T.sheet(w, f, A, V, dark, thick=12, skip=lambda i, j, f=f: not ok(f(mid(A, i), mid(V, j))))
    w.part = "great boughs"
    tips = []
    for q, a in enumerate((math.radians(z) for z in (-172, -141, -112, -84, -56, -27, -8))):
        top = P(810 * math.cos(a), 520, 810 * math.sin(a))
        if not clear(top, 420):
            continue
        for m in (-1, 1, 0):
            out = W.unit(P(-math.sin(a) * m, 0.45 + 0.3 * (m == 0), math.cos(a) * m) - (0.55 if m == 0 else 0.15) * P(math.cos(a), 0, math.sin(a)))
            run = [top - U * 60 * abs(m), top + out * 170, top + out * 360 - U * 40]
            run = [p for p in W.resample(run, 40) if ok(p)]
            if len(run) > 2:
                T.stem(w, run, lambda t: 34 - 20 * t, 7, 39, dark, thick=12)
                tips += [(run[i], q + i) for i in range(1, len(run), 2)]
    w.part = "moss"                                             # hanging in long grey beards
    for i, (p, q) in enumerate(tips):
        L = 170 + 130 * abs(math.sin(1.9 * i))
        for z in (-1, 0, 1):
            b = p + T.round_about(U, i + 2.1 * z) * 24 - U * 40
            run = [b - U * t * L * (1 - 0.2 * abs(z)) + S * 14 * math.sin(5 * t + i) for t in np.linspace(0, 1, 7)]
            run = [x for x in run if ok(x)]
            if len(run) > 2:
                w.rod(W.resample(run, 46), 21, 10, 42, leaf_, normal=W.unit(-p))
    w.part = "needles"
    for i, (p, q) in enumerate(tips):
        for z in range(4):
            d = W.unit(T.round_about(U, i + 1.57 * z) + 0.5 * U)
            if ok(p + d * 150):
                T.leaf(w, p + d * 34, d, U, 170, 44, leaf_, fold=0.15, thick=10)
    w.part = "water"
    for i in range(520):
        a, r = i * W.GOLDEN, 1000 * math.sqrt((i + 0.5) / 520)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, bowl(s, g) + 14, g)
        if ok(p):
            w.plate(p, U, T.round_about(U, a), (58, 11, 58), leaf_)
    first(w, "great knees faces")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-40, -90, 1105).tolist(), "target": P(0, -170, 0).tolist(), "fov": 122},
    "side": {"pos": P(830, 250, 700).tolist(), "target": P(0, -190, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 830, 600).tolist(), "target": P(0, -180, 0).tolist(), "fov": 120},
    "low": {"pos": P(-560, -300, 890).tolist(), "target": P(0, -120, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Wishingwell", "membrane": "Crocodiles", "cytoplasm": ("Spore", "layers"), "sky": "Hehasgotone"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.5},
    {"species": "Clubmoss", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("FlyingFrog", "Mass"), ("Nightjar", "Charge"), ("Beetle", "Time"), ("Wisp", "Mass"), ("Kabuto", "Space"))]
HIVES = []
