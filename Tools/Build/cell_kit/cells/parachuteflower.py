"""One parachute flower, a striped lantern of a tube with the core in its belly, a neck full of hairs that point down, and a five-legged canopy on top.

It is a trap. It is a very polite one.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "parachuteflower"
SEED = 2917
NAME = "You Can Go in the Morning"
DESCRIPTION = "It smells of something a fly would like, and there is a nice little roof, and a slide. So the fly goes down. And at the bottom it is a round room with windows in it, quite comfortable, and all the hairs in the neck are pointing the wrong way. Well. The fly walks round. The fly has a word with itself. There is a drink, on the house. And all night long the flower does not say anything, and in the morning, without any fuss, every one of the hairs goes limp and lies down, and the fly walks out of the front door with a bit of yellow on its back, and goes and does exactly the same thing next door. Fly in under the canopy, down the neck, round the core, and you may use the window."
ORIGIN = {
    "maker": "a dry thicket, a vine in a hurry, and one fly after another",
    "today": "a flora keeps what is taken from it or loses it",
    "needs": "a flora that shuts a pilot in for a short while, does no harm, and opens again with something given",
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


def lantern(w, c, k, up, x, skin, stripe, big=True):
    """The whole flower: belly, neck, funnel, five legs and the roof they hold up."""
    y = np.cross(up, x)
    ok = (lambda p: 444 < np.linalg.norm(p) < 1108 and clear(p, 190)) if big else (lambda p: np.linalg.norm(p) < 1108)
    H = np.array([-620, -560, -400, -160, 80, 300, 450, 550, 630, 705, 775], float)
    Rr = np.array([90, 260, 480, 610, 625, 520, 330, 225, 220, 330, 490], float)
    prof = lambda v: (float(np.interp(v, np.linspace(0, 1, len(H)), Rr)), float(np.interp(v, np.linspace(0, 1, len(H)), H)))
    na, nv = (40, 34) if big else (10, 9)
    def f(a, v):
        r, h = prof(v)
        return c + ((x * math.cos(a) + y * math.sin(a)) * r + up * h) * k
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    part = w.part
    w.part = part + " walls"
    door = lambda i, j: big and abs((A[i] + math.pi / na + math.pi) % math.tau - math.pi) < 0.62 and 9 < j < 18
    pane = lambda i, j: big and not door(i, j) and 10 < j < 17 and i % 8 in (4, 5)
    T.sheet(w, f, A, V, (lambda i, j: stripe if (i % 4 == 0 and j > 5) or 18 <= j <= 19 or j == 9 else skin) if big else (lambda i, j: stripe if i % 3 == 0 else skin), thick=13 if big else 11,
            skip=lambda i, j: door(i, j) or pane(i, j) or not ok(f((A[i] + A[i + 1]) / 2, (V[j] + V[j + 1]) / 2)))
    for q in range(5):
        a = math.tau * (q + 0.5) / 5
        o = x * math.cos(a) + y * math.sin(a); s = np.cross(up, o)
        w.part = part + " legs"
        leg = [c + p * k for p in (o * 495 + up * 785, o * 545 + up * 830, o * 540 + up * 865, o * 470 + up * 895)]
        if big:
            leg = [p for p in leg if ok(p)]
            if len(leg) > 1:
                w.rod(W.resample(leg, 34), 62, 24, 33, stripe)
        elif all(ok(p) for p in leg):
            w.rod([leg[0], leg[-1]], 13, 11, 60 * k + 6, stripe)
    w.part = part + " roof"
    lobes = lambda a: 1 + 0.13 * math.cos(5 * (a - math.pi / 5))
    def g(a, v):
        r = 505 * math.sin(math.pi / 2 * v) * (lobes(a) if v > 0.4 else 1)
        return c + ((x * math.cos(a) + y * math.sin(a)) * r + up * (1030 - 125 * v ** 2)) * k
    nr = 9 if big else 3
    VR = np.linspace(0.06, 1, nr + 1)
    T.sheet(w, g, A, VR, (lambda i, j: stripe if j in (nr - 1, 3) or i % 8 == 0 else skin) if big else skin, thick=13 if big else 11,
            skip=lambda i, j: not ok(g((A[i] + A[i + 1]) / 2, (VR[j] + VR[j + 1]) / 2)))
    if big:
        w.part = part + " hairs"                                # in the neck, all pointing the wrong way
        for j in range(5):
            r, h = prof(0.60 + 0.055 * j)
            for i in range(14):
                a = math.tau * (i + 0.5 * (j % 2)) / 14
                o = x * math.cos(a) + y * math.sin(a)
                p = o * (r - 24) + up * h
                e = p - o * 74 - up * 62
                if np.linalg.norm(e) > 470 and ok(p):
                    w.rod([p, e], 12, 11, 90, stripe)
        w.part = part + " fringe"                               # and round the edge of the roof
        for i in range(60):
            a = math.tau * (i + 0.5) / 60
            p = g(a, 1.0) - up * 26
            e = p - up * 74 + (x * math.cos(a) + y * math.sin(a)) * 12
            if ok(p) and ok(e):
                w.rod([p, e], 12, 11, 72, stripe)
    w.part = part


def heart(w, p, d, n, L, dom):
    """A heart of a leaf."""
    s = np.cross(d, n)
    def f(v, t):
        wd = L * 0.52 * math.sin(math.pi * (0.24 + 0.76 * t)) ** 0.9
        return p + d * (L * t - L * 0.20 * abs(v) * (1 - t) ** 2 * 2) + s * wd * v + n * 0.16 * L * v * v
    us, vs = np.linspace(-1, 1, 5), np.linspace(0, 1, 6)
    T.sheet(w, f, us, vs, dom, thick=11, skip=lambda i, j: not 470 < np.linalg.norm(f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)) < 1106 or not clear(p + d * L * 0.5, 270))


def build(w):
    leaf_, stripe, skin = W.TEAMS
    up = W.unit(U * 0.985 + S * 0.10 + G * 0.12)
    x = W.unit(G - up * (G @ up)); y = np.cross(up, x)
    w.part = "great"
    lantern(w, U * 0, 1.0, up, x, skin, stripe)
    w.part = "vine"                                             # round and round whatever it could find, with a pair of hearts at every turn
    for z in (0, 1):
        pts = []
        for i in range(70):
            a = 0.5 + math.pi * z + 0.115 * i
            pts.append(S * 830 * math.cos(a) + G * 830 * math.sin(a) + U * (-520 + 7 * i))
        run = []
        for p in list(W.resample(pts, 36)) + [None]:
            if p is not None and 700 < np.linalg.norm(p) < 1060 and clear(p, 330):
                run.append(p)
                continue
            if len(run) > 5:
                w.rod(run, 20, 18, 35, leaf_)
                for i in range(2, len(run) - 1, 6):
                    t_ = W.unit(run[i + 1] - run[i - 1])
                    o = W.unit(np.cross(t_, U))
                    for m in (-1, 1):
                        heart(w, run[i] + o * m * 22, W.unit(o * m + 0.3 * U), W.unit(U * 0.9 - o * m * 0.3), 118, leaf_)
            run = []
    w.part = "others"                                           # next door
    for q, (s, u, g) in enumerate(((-620, -80, 500), (640, -60, 480), (-860, 200, -120), (880, 180, -140), (-560, 380, -620), (560, 400, -620), (-330, -330, 700), (360, -340, 700))):
        c = P(s, u, g)
        if not clear(c, 330) or np.linalg.norm(c) < 700:
            continue
        u2 = W.unit(U + 0.25 * S * math.sin(2 * q) + 0.2 * G)
        lantern(w, c, 0.15, u2, T.round_about(u2, q), skin, stripe, big=False)
        b = c - u2 * 100
        w.rod([b, b - U * 50 - G * 30, b - U * 60 - G * 110], 12, 11, 56, leaf_)
    w.part = "flies"                                            # one coming, one going
    for q, (s, u, g) in enumerate(((-300, 860, 380), (330, 900, 330), (420, 60, 740))):
        c = P(s, u, g)
        if not clear(c, 260) or not 560 < np.linalg.norm(c) < 1040:
            continue
        d = W.unit(up * 960 - c if q < 2 else c)
        n = W.unit(U - d * (U @ d))
        T.turned(w, c - d * 34, d, lambda v: (24 * math.sin(math.pi * (0.10 + 0.84 * v)), 72 * v), 7, 4, stripe, thick=10)
        for m in (-1, 1):
            T.leaf(w, c + n * 22, W.unit(np.cross(d, n) * m - 0.5 * d + 0.3 * n), n, 84, 30, skin, fold=0.05, thick=10)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, stripe, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(90, 60, 1110).tolist(), "target": P(0, 200, 0).tolist(), "fov": 122},
    "side": {"pos": P(1010, 420, 380).tolist(), "target": P(0, 150, 0).tolist(), "fov": 120},
    "above": {"pos": P(-640, 760, 480).tolist(), "target": P(0, 200, 0).tolist(), "fov": 120},
    "low": {"pos": P(-430, -360, 970).tolist(), "target": P(0, 160, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Paperlamps", "membrane": "Butterflies", "cytoplasm": ("Hoverby", "layers"), "sky": "Settled"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Beetle", "Space"), ("Ant", "Time"), ("Butterfly", "Mass"), ("Beetle", "Charge"), ("Wisp", "Time"))]
HIVES = []
