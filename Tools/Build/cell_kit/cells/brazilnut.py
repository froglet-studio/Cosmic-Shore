"""A Brazil nut's pod with its side gnawed open, twenty wedges packed in it like the slices of an orange, and the core in the middle.

There is one animal in the forest with the teeth for it. The trees are very polite to that animal.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "brazilnut"
SEED = 2753
NAME = "Ask for the Agouti"
DESCRIPTION = "It comes down from the top of the tallest tree there is, and it goes into the ground like a cannon ball, and it does not break. The monkey has tried it on a rock. The parrot has tried bad language. Then a person about the size of a cat comes out of the bushes, sits up, turns it round twice, and goes through the side of it like toast. There are twenty nuts inside, packed so well that nobody has ever got them all back in. It will eat some and bury the rest, and it will forget where, and that is the forest. Fly in at the gnawed door, between the nuts, round the core, and out by the little lid that has never been any use."
ORIGIN = {
    "maker": "a tree taller than the rest of the wood, and one small animal with excellent teeth",
    "today": "any creature in a cell can eat any plant it can reach",
    "needs": "a flora pod that only one kind of fauna can open, and new trees wherever that creature forgets one",
}
U = W.unit(np.array([0.04, 0.99, 0.02]))
G = W.unit(np.array([0.7, 0.04, 0.71]) - U * (np.array([0.7, 0.04, 0.71]) @ U))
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


AXI = W.unit(U * 0.94 - G * 0.22 + S * 0.26)                    # stalk to foot
A1 = W.unit(np.cross(AXI, S)); A1 = A1 if A1 @ G > 0 else -A1
A2 = np.cross(AXI, A1)
DOOR = W.unit(G * 0.96 + U * 0.16 - S * 0.12)


def wedge(w, c, out, lng, L, r, hull, pale, big=True):
    """One nut: three-sided, a curved back outwards and two flat faces meeting at an edge."""
    sd = np.cross(out, lng)
    def f(u, t):
        b = math.pi * (0.07 + 0.86 * t)
        m = math.sin(b) ** 0.62
        a = u + math.pi / 2
        tri = 1.0 / max(math.cos(((a - math.pi / 6) % (math.tau / 3)) - math.pi / 3), 0.5)
        rr = r * m * (0.52 + 0.48 * tri) * 0.80
        return c + lng * L * (0.5 - t) + (sd * math.cos(a) - out * math.sin(a)) * rr + out * 26 * m
    nu, nt = (10, 8) if big else (4, 4)
    UU = np.linspace(0, math.tau, nu)
    T.sheet(w, f, UU, np.linspace(0, 1, nt), hull, thick=12 if big else 11, skip=lambda i, j: np.linalg.norm(f(UU[i], (j + 0.5) / (nt - 1))) < 444 or not clear(f(UU[i], (j + 0.5) / (nt - 1)), 170))
    if big:                                                     # a pale scar down the inside edge
        pts = [c + lng * L * (0.5 - t) + out * (r * 0.95 + 24) * math.sin(math.pi * t) ** 0.6 for t in np.linspace(0.16, 0.84, 7)]
        pts = [p for p in W.resample(pts, 36) if clear(p, 180) and 450 < np.linalg.norm(p) < 1108]
        if len(pts) > 1:
            w.rod(pts, 18, 12, 35, pale)


def build(w):
    leaf_, shell, nut = W.TEAMS
    pale = leaf_
    ok = lambda p: 440 < np.linalg.norm(p) < 1112
    d = lambda a, b: AXI * math.cos(b) + (A1 * math.cos(a) + A2 * math.sin(a)) * math.sin(b)
    w.part = "pod"
    AA = np.linspace(0, math.tau, 38)
    BB = np.linspace(0.27, math.pi - 0.06, 21)
    def gone(e):                                                # toothmarks all round the door
        a = math.atan2(e @ np.cross(DOOR, U), e @ U)
        return math.acos(np.clip(e @ DOOR, -1, 1)) < 0.86 + 0.05 * math.sin(11 * a)
    out = lambda a, b: d(a, b) * (905 + 16 * math.sin(5 * a + 3 * b))
    T.sheet(w, out, AA, BB, shell, thick=9, skip=lambda i, j: gone(W.unit(out((AA[i] + AA[i + 1]) / 2, (BB[j] + BB[j + 1]) / 2))) or not clear(out(AA[i], BB[j]), 170))
    w.part = "pod lining"
    CC = np.linspace(0, math.tau, 31)
    DD = np.linspace(0.32, math.pi - 0.10, 17)
    inn = lambda a, b: d(a, b) * 822
    T.sheet(w, inn, CC, DD, shell, thick=8, skip=lambda i, j: gone(W.unit(inn((CC[i] + CC[i + 1]) / 2, (DD[j] + DD[j + 1]) / 2))))
    w.part = "gnawed edge"                                      # as thick as a wall
    x = W.unit(np.cross(DOOR, U)); y = np.cross(x, DOOR)
    for q in range(46):
        a = math.tau * q / 46
        th = 0.86 + 0.05 * math.sin(11 * a) - 0.015
        e = DOOR * math.cos(th) + (y * math.cos(a) + x * math.sin(a)) * math.sin(th)
        tn = W.unit(np.cross(e, DOOR))
        p = e * 864
        if clear(p, 170):
            w.plate(p, W.unit(np.cross(tn, e)), e, (46, 14, 74), pale)
    w.part = "nuts"
    n = 0
    for r, (m, b, L) in enumerate(((5, 0.72, 300), (9, 1.57, 350), (5, 2.42, 300))):
        for q in range(m):
            a = math.tau * (q + 0.5 * (r % 2)) / m + 0.2
            o = d(a, b)
            if math.acos(np.clip(o @ DOOR, -1, 1)) < 0.52:      # these have been eaten
                continue
            lng = W.unit(AXI - o * (AXI @ o) + 0.16 * math.sin(3 * q) * np.cross(o, AXI))
            wedge(w, o * 652, -o, lng, L, 122, nut, pale)
            n += 1
    w.part = "lid"
    T.turned(w, AXI * 930, AXI, lambda t: (190 * (1 - t) ** 0.5 + 6, 60 * t), 14, 4, shell, thick=13)
    w.part = "agouti"                                           # it is all in the teeth
    c = P(-500, land(-500, 640) + 118, 640)
    if clear(c, 260):
        h = W.unit(P(0.55, 0.25, -0.80)); sd = W.unit(np.cross(U, h)); v = np.cross(h, sd)
        T.turned(w, c - h * 118 - U * 40, W.unit(h + 0.45 * U), lambda t: (74 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.7, 230 * t), 9, 8, nut, thick=11)
        e = c + h * 120 + U * 84
        T.turned(w, e - h * 24, W.unit(h - 0.2 * U), lambda t: (46 * (1 - 0.62 * t) * min(1, 0.45 + 3 * t), 118 * t), 8, 5, nut, thick=11)
        for z in (-1, 1):
            w.plate(e + v * 52 + sd * z * 32 - h * 6, h, U, (30, 11, 34), pale)
            w.rod([c + h * 70 + sd * z * 34 - U * 10, c + h * 130 + sd * z * 24 + U * 6], 15, 15, 58, nut)
            w.rod([c - h * 96 + sd * z * 50 - U * 60, c - h * 60 + sd * z * 54 - U * 104], 22, 18, 52, nut)
        wedge(w, c + h * 168 + U * 22, -h, U, 76, 32, nut, pale, big=False)
    w.part = "forgotten"                                        # and that is the forest
    for q in range(16):
        a = 2.39996 * q + 0.4
        r = 330 + 460 * math.sqrt((q + 0.5) / 16)
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g), g)
        if not clear(b + U * 60, 250):
            continue
        if q % 3 == 0:
            wedge(w, b + U * 40, U, W.unit(S * math.cos(q) + G * math.sin(q)), 110, 42, nut, pale, big=False)
        else:
            L = 90 + 90 * ((q * 0.618) % 1)
            w.rod([b, b + U * L * 0.5, b + U * L], 12, 12, L * 0.48, leaf_)
            for m in range(4):
                o = W.unit(S * math.cos(1.57 * m + q) + G * math.sin(1.57 * m + q) + 0.35 * U)
                T.leaf(w, b + U * L + o * 16, o, U, 86, 34, leaf_, fold=0.1, thick=11)
    w.part = "still up there"
    for q, (s, u, g) in enumerate(((-660, 700, -300), (690, 660, -330), (-300, 860, -440), (330, 830, -480), (-900, 380, -200))):
        c = P(s, u, g)
        if clear(c, 300) and 720 < np.linalg.norm(c) < 1020:
            T.turned(w, c + U * 74, U, lambda t: (80 * math.sin(math.pi * (0.06 + 0.88 * t)), -150 * t), 10, 7, shell, thick=12)
            pts = [p for p in W.resample([c + U * 82, c + U * 150, c + U * 210 - G * 40], 28) if np.linalg.norm(p) < 1110]
            if len(pts) > 1:
                w.rod(pts, 15, 14, 27, leaf_)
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
    "whole": {"pos": P(-40, 270, 1110).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "side": {"pos": P(1090, 190, 340).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 900, 520).tolist(), "target": P(0, 10, 0).tolist(), "fov": 120},
    "low": {"pos": P(480, -320, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Slices", "cytoplasm": ("Acorn", "layers"), "sky": "Nutgatherers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("TreeFrog", "Mass"))]
HIVES = []
