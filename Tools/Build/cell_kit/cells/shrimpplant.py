"""One shrimp plant, a curled tail of pink bracts laid over each other like armour, wrapped round the core with its feelers out.

There is one on every windowsill in the seafront hotel.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "shrimpplant"
SEED = 3319
NAME = "The Fish Is Off"
DESCRIPTION = "There is a hotel on the seafront, and it is out of season. And in the dining room, in the bay window, on a stand, there is a plant, and it is all over shrimps. They are pink. They are curled up, they have got their plates on, one over the other, right down to the tail, and there is a white thing hanging out at the end like a pair of feelers. There are about sixty of them, and they are very good ones. And there is a card on the table, and it says that the fish is off. It says it every day. It has said it since the summer. And the one old couple sit there by the window with the soup, and they look at the plant, and they look at the card, and then he looks at the waiter, and nobody says a word. Fly in at the tail, along under the plates, round the light in the middle of the curl, and out by the feelers. You could ask for it. They would only say that it was decoration."
ORIGIN = {
    "maker": "a warm bay window, and a long wait for the second course",
    "today": "a flora sets its leaves apart from each other, so that each gets the light",
    "needs": "a flora that lays its leaves one over the next, close, and curls up behind them when it is touched",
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
    leaf_, edge, pink = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    # the curl, tipped a little to us, head at the top right and tail tucked in under
    ax = W.unit(G + 0.34 * U + 0.30 * S)
    x = W.unit(S - ax * (S @ ax)); y = np.cross(ax, x)
    def way(t):
        a = math.radians(52) - 1.02 * math.tau * t * (1 - 0.06 * t)
        return (x * math.cos(a) + y * math.sin(a)) * (735 - 60 * t) + ax * (150 - 300 * t)
    size = lambda t: 235 * math.sin(math.pi * (0.27 + 0.60 * t)) ** 0.9 * (1 - 0.30 * t)
    n = 21                                                      # plates, one over the next
    for q in range(n):
        t = 0.02 + 0.86 * q / (n - 1)
        c = way(t); d = W.unit(way(t + 0.01) - way(t - 0.01))
        o = W.unit(c - d * (c @ d)); b = np.cross(d, o)
        R = size(t); L = 330 - 90 * t
        us, vs = np.linspace(-2.25, 2.25, 16), np.linspace(0, 1, 6)
        def f(u, v, c=c, d=d, o=o, b=b, R=R, L=L):
            point = L * (0.55 + 0.45 * math.cos(u * 0.62)) * v
            r = R * (0.80 + 0.36 * v ** 1.4)
            return c - d * L * 0.34 + d * point + (o * math.cos(u) + b * math.sin(u)) * r
        w.part = "great plates"
        T.sheet(w, f, us, vs, lambda i, j: edge if j == 4 else pink, thick=12, skip=lambda i, j, f=f: not ok(f(mid(us, i), mid(vs, j))))
        if q % 2 == 1:                                          # little hairy feet, under
            w.part = "great feet"
            for z in (-1, 1):
                b0 = c - o * R * 0.72 + b * z * R * 0.55
                run = [b0, b0 - o * 60 + b * z * 60 + d * 30, b0 - o * 84 + b * z * 110 + d * 96]
                run = [p for p in W.resample(run, 32) if ok(p)]
                if len(run) > 2:
                    w.rod(run, 16, 15, 31, edge)
    w.part = "great fan"                                        # the tail
    c = way(0.93); d = W.unit(way(0.94) - way(0.92)); o = W.unit(c - d * (c @ d)); b = np.cross(d, o)
    for j in range(5):
        e = W.unit(d * math.cos((j - 2) * 0.42) + b * math.sin((j - 2) * 0.42) + 0.10 * o)
        if ok(c + e * 260):
            T.leaf(w, c + e * 30, e, o, 300, 66, pink if j % 2 == 0 else edge, fold=0.1, thick=13)
    # the flower that hangs out of the front, a long white tongue, two lips, and two feelers
    c = way(-0.01); d = W.unit(way(-0.02) - way(0.02)); o = W.unit(c - d * (c @ d)); b = np.cross(d, o)
    w.part = "great head"
    T.turned(w, c - d * 60, d, lambda v: (size(0.0) * 0.86 * math.sqrt(max(0.02, 1 - v ** 2.2)), 330 * v), 15, 8, pink, thick=12, skip=lambda i, j: j == 7)
    w.part = "great beak"
    run = [p for p in W.resample([c + d * 250, c + d * 360 + o * 40, c + d * 470 + o * 110], 29) if ok(p)]
    if len(run) > 2:
        T.stem(w, run, lambda t: 44 * (1 - t) + 12, 7, 28, edge, thick=12)
    w.part = "great eyes"
    for z in (-1, 1):
        e = W.unit(b * z * 0.8 + o * 0.6 + d * 0.3)
        p = c + d * 90 + e * size(0.0) * 0.94
        if ok(p + e * 90):
            w.rod([p, p + e * 64], 26, 26, 60, edge)
            T.turned(w, p + e * 60, e, lambda v: (44 * math.sin(math.pi * (0.14 + 0.78 * v)), 84 * v), 9, 5, leaf_, thick=13)
    w.part = "great feelers"
    for z in (-1, 1):
        for m, L in ((0.35, 1300), (0.95, 900)):
            p = c + d * 200 + b * z * 40; v_ = W.unit(d + b * z * m * 0.6 + o * 0.30)
            run = [p]
            for k in range(int(L / 40)):                        # they feel their way along just inside the wall
                p = p + v_ * 40
                pull = max(0.0, np.linalg.norm(p) - 900) / 260
                v_ = W.unit(v_ - W.unit(p) * pull + (0.05 * z) * b - 0.035 * d)
                run.append(p)
            run = [p for p in run if ok(p)]
            if len(run) > 4:
                w.rod(W.resample(run, 44), 17, 15, 42, edge)
    # the plant, behind, with the rest of them on it
    for q in range(9):
        a = math.radians(-172 + 20.5 * q)
        foot = P(560 * math.cos(a), -900, 560 * math.sin(a))
        foot = foot + U * (land(foot @ S, foot @ G) - foot @ U)
        top = P(880 * math.cos(a + 0.1), 240 + 330 * abs(math.sin(2.1 * q)), 880 * math.sin(a + 0.1))
        top = top * min(1, 940 / np.linalg.norm(top))
        run = [foot * (1 - t) ** 2 + 2 * t * (1 - t) * (P(960 * math.cos(a), -260, 960 * math.sin(a)) * 0.95) + top * t * t for t in np.linspace(0, 1, 24)]
        run = [p for p in W.resample(run, 48) if 540 < np.linalg.norm(p) < 1090 and clear(p, 300)]
        if len(run) < 6:
            continue
        w.part = "stems"
        w.rod(run, 24, 22, 46, leaf_)
        w.part = "leaves"
        for i in range(2, len(run) - 2, 3):
            for z in (-1, 1):
                e = W.unit(z * T.round_about(U, a + 1.57 + 0.6 * i) + 0.35 * U)
                if np.linalg.norm(run[i] + e * 190) < 1100 and np.linalg.norm(run[i] + e * 190) > 520:
                    T.leaf(w, run[i] + e * 26, e, U, 180, 62, leaf_, fold=0.2, thick=11)
        w.part = "shrimps"
        t0 = run[-1]; ii = W.unit(P(-t0 @ S, 0, -(t0 @ G)))
        for j in range(8):                                      # small, curled, hanging
            t = j / 7
            p = t0 + ii * 150 * math.sin(1.9 * t) + U * (60 - 210 * t)
            e = W.unit(ii * math.cos(1.9 * t) * 1.9 * 150 - U * 210)
            if ok(p):
                nn = np.cross(e, np.cross(U, ii)); r = 58 - 30 * t
                w.plate(p + nn * 20, nn, e, (r * 1.7, 13, 46), pink if j % 2 else edge)
                w.plate(p - nn * 20, nn, e, (r * 1.7, 13, 46), pink if j % 2 else edge)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great eyes", "great beak", "great feelers")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(230, 300, 1050).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(930, 160, 590).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-480, 830, 560).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-380, -430, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Roundtable", "membrane": "Butterflies", "cytoplasm": ("Barb", "streams"), "sky": "Fancorals"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Space"), ("Wisp", "Mass"), ("MoonMoth", "Charge"), ("Cassida", "Mass"), ("Wisp", "Time"), ("GiraffeWeevil", "Space"))]
HIVES = []
