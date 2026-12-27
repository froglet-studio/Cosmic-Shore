"""A bee orchid, three pink wings and a brown furry lip that is made to look like a bee, with the core for its body.

The real bee is due any minute, and it is going to be very embarrassed.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "beeorchid"
SEED = 2689
NAME = "She Has Never Written Back"
DESCRIPTION = "It has gone to a lot of trouble. There is the brown fur, and the yellow collar, and the shiny place on the back where the wings would be folded, and it has even got the smell right. The bee flies in with his hat in his hand and says all the things that he has been practising. After a while he flies off again, a bit puzzled, with two lumps of yellow stuck on his forehead, and goes and says it all to another one. Further north there are no such bees at all and it has to manage by itself. It still puts on the fur. Fly in under the hood, over the collar, round the core, and down the furry side."
ORIGIN = {
    "maker": "a chalk bank, and one bee that is easily taken in",
    "today": "a creature in a cell knows a flora when it sees one",
    "needs": "a flora that looks like one creature, so that others of that creature come to it and carry its seed away",
}
U = W.unit(np.array([0.03, 0.99, 0.05]))
G = W.unit(np.array([0.7, -0.05, -0.71]) - U * (np.array([0.7, -0.05, -0.71]) @ U))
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


FA = W.unit(G * 0.93 + U * 0.36)
FY = W.unit(U - FA * (U @ FA))
FX = np.cross(FY, FA)


def bee(w, c, fa, fy, k, pink, fur, mark, big=True):
    fx = np.cross(fy, fa)
    fl = 440 if big else 560
    ok = lambda p: fl < np.linalg.norm(p) < 1114
    part = w.part
    w.part = part + " wings"                                    # one up, and one out to either side
    for q, (a, L, half, back) in enumerate(((0.0, 1095, 350, 40), (1.42, 1095, 390, 60), (-1.42, 1095, 390, 60))):
        d = fx * math.sin(a) + fy * math.cos(a)
        e = np.cross(fa, d)
        def f(v, t, d=d, e=e, L=L, half=half, back=back):
            wd = half * math.sin(math.pi * (0.16 + 0.80 * t ** 0.9)) ** 0.75
            return c + (d * (420 + (L - 420) * t) + e * wd * v + fa * (back + 130 * t - 60 * t * t + 90 * v * v)) * k
        nu, nt = (15, 17) if big else (6, 6)
        T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), pink, thick=13 if big else 11,
                skip=lambda i, j, f=f, nu=nu, nt=nt: not ok(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 160))
        if big:
            for v in (-0.5, 0, 0.5):                            # one green line, and one on each side of it
                pts = [f(v * (1 - 0.4 * t), t) + fa * 26 for t in np.linspace(0.06, 0.92, 20)]
                pts = [p for p in W.resample(pts, 40) if ok(p) and clear(p, 180)]
                if len(pts) > 2:
                    w.rod(pts, 14, 12, 39, mark)
    w.part = part + " fur"                                      # the body, a barrel that goes round the core and is open in front
    na, nb = (32, 17) if big else (11, 6)
    def lip(a, t, s=1.0):                                       # a from one shoulder, under, to the other; t from the collar down
        b = 1.02 + 1.75 * t
        r = (570 + 110 * math.sin(math.pi * t) + 26 * math.cos(3 * a)) * s
        x = fx * math.sin(a) - fa * math.cos(a) * 0.92
        return c + (fy * math.cos(b) * r * 1.22 + x * math.sin(b) * r) * k
    A = np.linspace(-2.45, 2.45, na)
    def dom(i, j):
        t = (j + 0.5) / (nb - 1)
        a = (A[i] + A[i + 1]) / 2
        return mark if 0.10 < t < 0.24 or (0.42 < t < 0.52 and abs(a) > 1.1) else fur
    T.sheet(w, lip, A, np.linspace(0, 1, nb), dom, thick=13 if big else 11,
            skip=lambda i, j: not ok(lip((A[i] + A[i + 1]) / 2, (j + 0.5) / (nb - 1))) or not clear(lip(A[i], (j + 0.5) / (nb - 1)), 170))
    if big:
        for i in range(230):                                    # combed down
            t = 0.02 + 0.95 * ((i * 0.618) % 1)
            a = -2.42 + 4.84 * ((i * 0.7548) % 1)
            p = lip(a, t)
            n = W.unit(p - c)
            q = p + n * 24
            g = W.unit(n - 0.7 * fy)
            if ok(q + g * 56) and clear(q, 190):
                w.rod([q, q + g * 30, q + g * 56], 12, 11, 28, mark if 0.10 < t < 0.24 else fur, taper=lambda t: 1 - 0.5 * t)
        w.part = part + " lumps"                                # shoulders, one each side
        for e in (-1, 1):
            b = lip(e * 1.55, 0.20)
            n = W.unit(b - c)
            T.turned(w, b + n * 24, W.unit(n + 0.35 * fy), lambda t: (104 * math.cos(0.5 * math.pi * t) ** 0.7 + 4, 200 * t), 13, 7, fur, thick=12)
        w.part = part + " hood"                                 # green, with a beak, and two yellow lumps on wires
        def hood(v, t):
            a = 1.15 * v * (1 - 0.72 * t)
            b = 0.98 - 1.02 * t
            r = 640 + 120 * t
            return c + (fy * math.cos(b) * r + (fx * math.sin(a) - fa * math.cos(a)) * math.sin(b) * r + fa * 330 * t ** 1.5) * k
        T.sheet(w, hood, np.linspace(-1, 1, 12), np.linspace(0, 1, 11), mark, thick=13,
                skip=lambda i, j: not ok(hood(-1 + 2 * (i + 0.5) / 11, (j + 0.5) / 10)) or not clear(hood(0, (j + 0.5) / 10), 170))
        for e in (-1, 1):
            tip = hood(0.3 * e, 0.9)
            pts = [tip, tip + fa * 110 + fx * e * 40, tip + fa * 190 - fy * 90 + fx * e * 60, tip + fa * 200 - fy * 210 + fx * e * 56]
            pts = [p for p in W.resample(pts, 26) if ok(p)]
            if len(pts) > 2:
                w.rod(pts, 12, 12, 25, mark)
                T.turned(w, pts[-1] - fy * 10, -fy, lambda t: (30 * math.sin(math.pi * (0.10 + 0.82 * t)) + 3, 80 * t), 8, 5, pink, thick=11)
    w.part = part


def build(w):
    leaf_, fur, pink = W.TEAMS
    w.part = "great"
    bee(w, U * 0, FA, FY, 1.0, pink, fur, leaf_)
    w.part = "stalk"
    b = P(-40, land(-40, -640), -640)
    pts = [b, P(-20, -260, -830), P(0, 260, -830), P(20, 640, -640), P(40, 880, -420)]
    line = [p for p in W.resample(pts, 36) if 620 < np.linalg.norm(p) < 1108]
    w.rod(line, 48, 44, 35, leaf_, taper=lambda t: 1 - 0.4 * t)
    n = min(line, key=lambda p: np.linalg.norm(p + FA * 560))
    w.rod(list(W.resample([-FA * 560, (n - FA * 560) / 2, n], 32)), 40, 36, 31, leaf_)
    w.part = "leaves"
    for q in range(7):
        a = math.tau * q / 7 + 0.3
        o = W.unit(P(math.cos(a), 0.45, math.sin(a)))
        c = b + U * 20 + o * 20
        if clear(c + o * 260, 260):
            T.leaf(w, c, o, W.unit(U - 0.4 * o), 360, 110, leaf_, fold=0.24, thick=11)
    w.part = "bank"                                             # the rest of them, all got up to go out
    for q, (s, g, h) in enumerate(((-600, 420, 210), (640, 380, 230), (-810, -80, 260), (830, -140, 240), (-330, 700, 150), (380, 700, 150), (-590, -560, 280), (560, -580, 270))):
        b2 = P(s, land(s, g), g)
        c = b2 + U * h
        if not clear(c, 300) or not 720 < np.linalg.norm(c) < 985:
            continue
        fa = W.unit(P(-0.25 * s, 260, 1125) - c)
        fy = W.unit(U - fa * (U @ fa))
        bee(w, c, fa, fy, 0.135, pink, fur, leaf_, big=False)
        w.rod(list(W.resample([b2 + U * 6, b2 + U * h * 0.6 - fa * 60, c + U * 60 - fa * 110], 27)), 15, 14, 26, leaf_)
        for m in range(2):
            T.turned(w, b2 + U * (h + 90 + 56 * m) - fa * (90 - 10 * m), U, lambda t: (24 * math.sin(math.pi * (0.1 + 0.8 * t)) + 3, 46 * t), 7, 4, pink, thick=11)
    w.part = "him"                                              # with his hat in his hand
    c = P(-430, 560, 640)
    c = c * (960 / np.linalg.norm(c))
    if clear(c, 290):
        d = W.unit(-c)
        x = W.unit(np.cross(d, U)); y = np.cross(x, d)
        T.turned(w, c - d * 92, d, lambda t: (np.interp(t, [0, 0.25, 0.5, 0.56, 0.8, 1], [10, 50, 50, 40, 46, 22]), 184 * t), 11, 9, lambda i, j: fur if j % 2 else leaf_, thick=11)
        for e in (-1, 1):
            T.leaf(w, c + y * 52 + x * e * 16, W.unit(x * e * 0.9 - d * 0.35 + y * 0.35), y, 170, 60, pink, fold=0.05, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-130, 250, 1110).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "side": {"pos": P(1060, 200, 440).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(400, 860, 660).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-460, -330, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Honeybear", "membrane": "Rainforest", "cytoplasm": ("Orchard", "layers"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Charge"), ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Beetle", "Time"))]
HIVES = []
