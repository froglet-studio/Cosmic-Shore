"""A head of garlic with its paper torn off down one side, fat cloves in a ring, and the core where the stalk went up.

You will have a railway carriage to yourself.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "garlicbulb"
SEED = 2609
NAME = "Nobody Will Sit Next to You"
DESCRIPTION = "It comes wrapped in tissue paper, like a present, and under that there is another sheet of tissue paper, and by the time that you have it all off there is paper on every flat thing in the kitchen and some of it is on the cat. The cloves sit round in a ring with their backs to everybody and their heads together. One has been taken already. There has not been a vampire here for nine hundred years, and people put that down to the weather. Fly in through the torn paper, squeeze between two of the cloves, go round the core, and climb the neck."
ORIGIN = {
    "maker": "a string of them on a nail, and a careful grandmother",
    "today": "every creature in a cell will go up to every flora",
    "needs": "a flora with a smell, that one kind of creature will not come near, so that a pilot can hide there",
}
U = W.unit(np.array([-0.05, 0.99, 0.02]))
G = W.unit(np.array([0.66, 0.05, 0.75]) - U * (np.array([0.66, 0.05, 0.75]) @ U))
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


BX = W.unit(U * 0.965 + S * 0.20 + G * 0.17)
B1 = W.unit(np.cross(BX, G))
B2 = np.cross(BX, B1)
FRONT = math.atan2(B2 @ (G + 0.2 * S), B1 @ (G + 0.2 * S))


def prof(z):
    """How wide the head is at a height."""
    return float(np.interp(z, [-660, -600, -470, -260, -40, 180, 380, 540, 680, 820, 1060],
                           [150, 360, 620, 790, 835, 780, 620, 420, 250, 150, 104]))


def bulb(w, c, k, ax, x, y, paper, clove, roots, big=True, front=0.0, n=9):
    ok = lambda p: 430 < np.linalg.norm(p) < 1118
    part = w.part
    na, nt = (54, 27) if big else (15, 11)
    A = [math.tau * i / na for i in range(na + 1)]
    Z = np.linspace(-655, 1055, nt)
    R = lambda z: 0.25 * prof(z - 60) + 0.5 * prof(z) + 0.25 * prof(z + 60)
    f = lambda a, z, s=1.0: c + ((x * math.cos(a) + y * math.sin(a)) * R(z) * s * (1 + 0.022 * math.cos(n * a)) + ax * z) * k
    def off(a, z):                                              # where the paper has gone
        if not big:
            return False
        d = abs((a - front + math.pi) % math.tau - math.pi)
        rag = 0.10 * math.sin(z / 47) + 0.07 * math.sin(z / 19 + 2 * a)
        return d < 1.42 + rag - 0.0021 * max(0, z - 330) and -560 < z < 720 + 60 * math.sin(5 * a)
    w.part = part + " paper"
    T.sheet(w, f, A, Z, paper, thick=11, skip=lambda i, j: off((A[i] + A[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2)
            or not ok(f((A[i] + A[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2)) or not clear(f(A[i], Z[j]), 150))
    w.part = part + " veins"                                    # the paper is ruled, like a school book
    for q in range(n * 2 if big else 0):
        a = math.tau * (q + 0.5) / (n * 2)
        run = []
        for z in np.linspace(-590, 1020, 46):
            p = f(a, z, 1.0) + (x * math.cos(a) + y * math.sin(a)) * 24
            if off(a, z) or not ok(p) or not clear(p, 170):
                if len(run) > 2:
                    w.rod(W.resample(run, 38), 13, 11, 37, clove)
                run = []
            else:
                run.append(p)
        if len(run) > 2:
            w.rod(W.resample(run, 38), 13, 11, 37, clove)
    if big:
        w.part = part + " cloves"
        gone = 0
        for q in range(n):
            mid = front + math.tau * (q + 0.5) / n
            if q == gone:
                continue                                        # somebody has had this one
            def cl(u, t, mid=mid):
                b = 0.50 + 2.02 * t
                m = math.sin(math.pi * (0.03 + 0.94 * t ** 0.80)) ** 0.72
                aa = mid + (math.pi / n) * 0.86 * m * math.sin(u) / max(0.45, math.sin(b)) * 0.92
                r = 592 + 130 * m * math.cos(u) + 120 * max(0, 0.22 - t) / 0.22
                return c + (ax * math.cos(b) + (x * math.cos(aa) + y * math.sin(aa)) * math.sin(b)) * r * k
            T.sheet(w, cl, np.linspace(0, math.tau, 13), np.linspace(0, 1, 13), clove, thick=12)
        w.part = part + " stump"                                # what they all sit on
        T.turned(w, c - ax * 700 * k, ax, lambda t: (np.interp(t, [0, 0.5, 1], [210, 250, 190]) * k, 90 * k * t), 18, 4, roots, thick=13)
    w.part = part + " roots"
    m = 46 if big else 9
    for i in range(m):
        a = W.GOLDEN * i
        r = 210 * math.sqrt((i + 0.5) / m)
        o = x * math.cos(a) + y * math.sin(a)
        b = c + (o * r - ax * (720 if big else 660)) * k
        pts = [b, b - ax * 90 * k + o * 40 * k, b - ax * (170 + 60 * math.sin(3 * i)) * k + o * (120 + r) * k]
        pts = [p for p in W.resample(pts, 30) if ok(p)]
        if len(pts) > 1:
            w.rod(pts, 14, 13, 29, roots, taper=lambda t: 1 - 0.4 * t)
    w.part = part


def build(w):
    leaf_, paper, clove = W.TEAMS
    w.part = "head"
    bulb(w, U * 0, 1.0, BX, B1, B2, paper, clove, leaf_, front=FRONT)
    w.part = "one that got away"
    s, g = -470, 560
    c = P(s, land(s, g) + 78, g)
    d = W.unit(S * 0.9 - G * 0.3 + U * 0.12)
    T.turned(w, c - d * 150, d, lambda t: (78 * math.sin(math.pi * (0.04 + 0.92 * t ** 0.75)) + 3, 300 * t), 12, 11, clove, thick=12)
    w.part = "scraps"                                           # on every flat thing in the kitchen
    for q in range(38):
        a = 2.39996 * q
        r = 330 + 520 * math.sqrt((q + 0.5) / 38)
        s, g = r * math.cos(a), r * math.sin(a)
        h = 26 if q % 3 else 120 + 330 * ((q * 0.618) % 1)
        c = P(s, land(s, g) + h, g)
        if not clear(c, 260) or not 560 < np.linalg.norm(c) < 1070:
            continue
        d = W.unit(P(math.cos(3 * q), 0.3 * math.sin(2 * q), math.sin(3 * q)))
        sd = W.unit(np.cross(U, d))
        L = 90 + 50 * ((q * 0.37) % 1)
        T.sheet(w, lambda u, v, c=c, d=d, sd=sd, L=L: c + d * L * v + sd * L * 0.62 * u + U * (46 * u * u + 26 * math.sin(3 * v)),
                np.linspace(-1, 1, 4), np.linspace(-1, 1, 5), paper, thick=11, skip=lambda i, j, q=q: (i * 3 + j + q) % 7 == 0)
    w.part = "string"                                           # the rest of them, plaited, hanging from a bough
    top, bot = P(-760, 560, -470), P(-820, -260, -350)
    line = W.resample([top, (top + bot) / 2 - S * 40, bot], 36)
    for e in (-1, 1):
        pts = [p + S * e * 30 * math.sin(i * 0.9) + G * e * 30 * math.cos(i * 0.9) for i, p in enumerate(line)]
        w.rod([p for p in pts if 640 < np.linalg.norm(p) < 1112], 20, 17, 38, leaf_)
    for q in range(7):
        p = line[int((0.10 + 0.135 * q) * (len(line) - 1))]
        o = W.unit(S * math.cos(2.1 * q + 0.5) + G * math.sin(2.1 * q + 0.5))
        c = p + o * 130 - U * 60
        if 700 < np.linalg.norm(c) < 1010 and clear(c, 240):
            ax = W.unit(U * 0.6 - o * 0.7)
            x = W.unit(np.cross(ax, G + 0.1 * S))
            bulb(w, c, 0.125, ax, x, np.cross(ax, x), paper if q % 2 else clove, clove, leaf_, big=False)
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
    "whole": {"pos": P(230, 190, 1110).tolist(), "target": P(0, 70, 0).tolist(), "fov": 122},
    "above": {"pos": P(-460, 760, 760).tolist(), "target": P(0, 90, 0).tolist(), "fov": 120},
    "side": {"pos": P(1100, 120, 330).tolist(), "target": P(0, 70, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -300, 1050).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Restaurant", "cytoplasm": ("Harvest", "layers"), "sky": "Well"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Time"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
