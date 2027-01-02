"""An ackee, open three ways, with a cream cushion in each and a great black shining seed on each cushion, and the core between them.

Nobody opens an ackee. You wait until it yawns.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "ackee"
SEED = 2711
NAME = "Wait Until It Yawns"
DESCRIPTION = "Do not help it. That is the whole of the rule and everybody\'s grandmother knows it. If you open it yourself it will make you very ill indeed, and serve you right. If you leave it alone on the tree then one fine morning it opens by itself, slowly, in three, like somebody waking up in a warm room, and after that it is breakfast. The three black things are not eyes. They do seem to go round with you, but they are not eyes. Fly in between two of the red halves, over the cushions, round the core, and do not look back."
ORIGIN = {
    "maker": "a yard with a tall tree in it, and a grandmother who can wait",
    "today": "a pilot can open anything in a cell as soon as they get there",
    "needs": "a flora fruit that hurts whoever forces it and feeds whoever comes back when it has opened by itself",
}
U = W.unit(np.array([-0.03, 0.99, 0.04]))
G = W.unit(np.array([-0.7, 0.03, -0.71]) - U * (np.array([-0.7, 0.03, -0.71]) @ U))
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


FA = W.unit(G * 0.95 + U * 0.30)                                # the way that it yawns
FY = W.unit(U - FA * (U @ FA))
FX = np.cross(FY, FA)


def pod(w, c, fa, fy, k, red, cream, black, yawn, big=True):
    fx = np.cross(fy, fa)
    fl = 440 if big else 560
    ok = lambda p: fl < np.linalg.norm(p) < 1116
    part = w.part
    for q in range(3):
        a = math.tau * q / 3 + math.pi / 6 + (0 if big else 0.4)
        o = fx * math.cos(a) + fy * math.sin(a)
        s = np.cross(fa, o)
        def valve(v, t, sc=1.0):                                # a deep boat, joined at the back and thrown open at the front
            b = 2.95 - (2.95 - 0.92 * (1 - yawn) - 0.62) * t
            wide = 0.98 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.7
            r = (640 + 330 * yawn * t ** 1.3) * sc
            ang = wide * v
            keel = 1 - 0.30 * abs(v) ** 2.2 * (0.4 + 0.6 * t)
            return c + (fa * math.cos(b) * r * 0.92 + (o * math.cos(ang) * keel + s * math.sin(ang) * 0.94) * math.sin(b) * r + fa * 90 * t * abs(v)) * k
        nv, nt = (17, 19) if big else (6, 6)
        sk = lambda f, m, n: (lambda i, j: not ok(f(-1 + 2 * (i + 0.5) / (m - 1), (j + 0.5) / (n - 1))) or not clear(f(0, (j + 0.5) / (n - 1)), 170))
        w.part = part + " husk"
        T.sheet(w, valve, np.linspace(-1, 1, nv), np.linspace(0, 1, nt), red, thick=14 if big else 11, skip=sk(valve, nv, nt))
        if big:
            inner = lambda v, t: valve(0.93 * v, 0.05 + 0.90 * t, 0.915)
            w.part = part + " lining"
            T.sheet(w, inner, np.linspace(-1, 1, 13), np.linspace(0, 1, 14), cream, thick=11, skip=sk(inner, 13, 14))
        # a cushion like a small brain, and what sits on it
        m = valve(0, 0.60, 0.80 if big else 0.7)
        ax = W.unit(fa * 0.95 + o * 0.42)
        R = (185 if big else 210) * k
        x = W.unit(s); y = np.cross(ax, x)
        def cush(u, t):
            b = 0.02 + 2.6 * t
            rr = R * (1 + 0.10 * math.sin(4 * u + 3 * b) + 0.07 * math.cos(3 * u - 5 * b))
            return m + (x * math.cos(u) * 1.08 + y * math.sin(u) * 1.2) * math.sin(b) * rr + ax * math.cos(b) * rr * 0.72
        nu, nb = (19, 11) if big else (8, 5)
        UU = np.linspace(0, math.tau, nu)
        w.part = part + " cushion"
        T.sheet(w, cush, UU, np.linspace(0, 1, nb), cream, thick=12 if big else 11, skip=lambda i, j: not ok(cush(UU[i], (j + 0.5) / (nb - 1))) or not clear(cush(UU[i], (j + 0.5) / (nb - 1)), 180))
        w.part = part + " seed"
        top = m + ax * R * 0.50
        T.turned(w, top, ax, lambda t: (R * 1.12 * math.sin(math.pi * (0.16 + 0.80 * t)) + 2, R * 1.75 * t), 17 if big else 7, 9 if big else 4, black, thick=13 if big else 11)
    w.part = part


def build(w):
    leaf_, black, red = W.TEAMS
    cream = leaf_
    w.part = "great"
    pod(w, U * 0, FA, FY, 1.0, red, cream, black, 1.0)
    w.part = "stalk"
    top = P(60, 960, -440)
    w.rod([p for p in W.resample([-FA * 640, -FA * 740 + U * 200, P(20, 640, -640), top], 34) if np.linalg.norm(p) < 1110], 46, 42, 33, black)
    w.part = "branch"
    pts = [P(-880, 470, -340), P(-500, 830, -430), P(60, 960, -440), P(560, 800, -430), P(900, 430, -300)]
    line = [p for p in W.resample(pts, 38) if 640 < np.linalg.norm(p) < 1095]
    T.stem(w, line, lambda t: 44 - 26 * abs(t - 0.5), 6, 37, black, thick=13)
    for q in range(14):
        c = line[int((0.03 + 0.07 * q) * (len(line) - 1))]
        o = W.unit(U * (0.5 if q % 2 else -0.4) + S * math.cos(2.2 * q) + G * math.sin(2.2 * q))
        if clear(c + o * 190, 250):
            T.leaf(w, c + o * 48, o, W.unit(U + 0.2 * G), 260, 100, leaf_, fold=0.15, thick=11)
    w.part = "others"                                           # some of them are not awake yet
    for q, (s, u, g, k, yn) in enumerate(((-700, 330, -330, 0.17, 1.0), (720, 300, -350, 0.17, 0.0), (-430, 640, -560, 0.16, 0.0), (430, 610, -590, 0.17, 1.0), (-850, -10, -190, 0.15, 0.3), (860, -30, -170, 0.15, 1.0))):
        c = P(s, u, g)
        if not 720 < np.linalg.norm(c) < 960 or not clear(c, 300):
            continue
        fa = W.unit(P(-0.3 * s, 0, 1000) - c * 0.6)
        fy = W.unit(U - fa * (U @ fa))
        pod(w, c, fa, fy, k, red, cream, black, yn, big=False)
        n = min(line, key=lambda p: np.linalg.norm(p - c))
        w.rod([p for p in W.resample([c - fa * 620 * k, (c + n) / 2 + U * 40, n], 30) if np.linalg.norm(p) < 1108], 14, 13, 29, black)
    w.part = "plate"                                            # breakfast, on the ground, for whoever waited
    for q in range(16):
        a = 2.39996 * q
        r = 420 + 340 * math.sqrt((q + 0.5) / 16)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 40, g)
        if clear(c, 240):
            ax = W.unit(U + 0.5 * S * math.sin(q))
            T.turned(w, c - ax * 24, ax, lambda t: (34 * math.sin(math.pi * (0.10 + 0.86 * t)) + 2, 58 * t), 8, 5, black if q % 3 else red, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, black, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-120, 260, 1110).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(1040, 260, 420).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 900, 640).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "low": {"pos": P(-470, -330, 980).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Slices", "cytoplasm": ("Cordial", "layers"), "sky": "Itsaideverytenminutes"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
