"""One monkey-faced orchid, a furry three-cornered cowl with a long tail at every corner, two eyes, a muzzle, and the core for a nose.

It was here first.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "monkeyorchid"
SEED = 3023
NAME = "What Are You Looking At"
DESCRIPTION = "It is a flower. It has got three petals and a stalk and everything. It lives a mile and a half up in a wet wood where there is never anybody about, and it smells of oranges, or mushrooms, depending. And it has got a face. It has got two little eyes set close together and a flat nose and a beard, and it is a monkey, there is no way round it, it is an actual monkey, and it is looking at you as if you have walked in on it. Nobody knows what it is for. There are no monkeys up there. The flies think it is a mushroom. Fly in under the brows, round the nose, and out past the whiskers, and do not stare. It does not like it any more than you do."
ORIGIN = {
    "maker": "a cloud, a wet branch, and nobody for miles",
    "today": "a flora has no front and no back",
    "needs": "a flora with a face, that turns it slowly to whatever is nearest and holds the look until that thing goes away",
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


def outline(a):
    """How far out the cowl is; `a` from the top corner, and it has three."""
    q = abs((a + math.pi / 3) % (math.tau / 3) - math.pi / 3) / (math.pi / 3)
    return 1010 - 330 * q ** 0.62


def face(w, c, k, d, up, fur, trim, big=True):
    s = np.cross(up, d)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    def at(a, t):
        r = t * outline(a)
        z = -515 * math.cos(math.pi / 2 * min(1.0, r / 515)) + (0.34 * (r - 515) - 0.0005 * (r - 515) ** 2 if r > 515 else 0)
        return c + ((up * math.cos(a) + s * math.sin(a)) * r + d * z) * k
    part = w.part
    w.part = part + " cowl"
    for n, ts in (((24, np.linspace(0.12, 0.46, 5)), (48, np.linspace(0.46, 0.68, 4)), (78, np.linspace(0.68, 1.0, 6))) if big else ((12, np.linspace(0.15, 1.0, 5)),)):
        A = np.linspace(0, math.tau, n + 1)
        def tone(i, j):
            q = abs(((A[i] + A[i + 1]) / 2 + math.pi / 3) % (math.tau / 3) - math.pi / 3)
            return trim if big and (min(abs(q - g) for g in (0.0, 0.50)) < math.pi / n * 1.05 or (i * 7 + j * 5) % 23 == 0) else fur
        T.sheet(w, at, A, ts, tone, thick=14 if big else 11, skip=lambda i, j: not ok(at((A[i] + A[i + 1]) / 2, (ts[j] + ts[j + 1]) / 2)))
    if big:
        w.part = part + " fur"
        for i in range(150):                                    # all the way round, and inside
            a, t = i * W.GOLDEN, 0.60 + 0.40 * math.sqrt(((i * 0.7549) % 1))
            p = at(a, t) + d * 18
            e = p + d * 62 + (up * math.cos(a) + s * math.sin(a)) * 34
            if ok(p) and ok(e):
                w.rod([p, e], 11, 11, 68, fur)
        w.part = part + " eyes"
        for z in (-1, 1):
            e = up * 480 + s * z * 225 + d * 215
            T.turned(w, e - d * 50, d, lambda v: (92 * math.sin(math.pi * (0.14 + 0.80 * v)) ** 0.7, 112 * v), 12, 6, trim, thick=13)
            o = e - d * 30
            ring = [o + (up * math.cos(b) + s * math.sin(b)) * 128 for b in np.linspace(0, math.tau, 33)]
            w.rod(ring, 26, 22, 24, fur)
            brow = [e + up * (118 + 30 * math.sin(math.pi * v)) + s * z * (-120 + 270 * v) + d * 60 for v in np.linspace(0, 1, 9)]
            w.rod(W.resample(brow, 34), 44, 26, 33, fur)
        w.part = part + " muzzle"                               # a lip like half a shell, ribbed, and wobbly at the edge
        def lip(a, v):
            r = 300 * math.sin(math.pi / 2 * v) ** 0.8 * (1 + 0.05 * math.sin(11 * a))
            return -up * 560 + d * 190 + (s * math.sin(a) * r * 1.15 - up * math.cos(a) * r * 0.86) + d * (150 * math.cos(math.pi / 2 * v)) * 1.1
        B, V = np.linspace(0, math.tau, 33), np.linspace(0.08, 1, 9)
        T.sheet(w, lip, B, V, lambda i, j: trim if i % 4 == 0 or j == 7 else fur, thick=13, skip=lambda i, j: not ok(lip((B[i] + B[i + 1]) / 2, (V[j] + V[j + 1]) / 2)) or (j < 5 and abs(((B[i] + math.pi) % math.tau) - math.pi) > 2.1 and False))
        grin = [-up * (585 + 46 * math.cos(1.5 * v)) + s * 235 * v + d * (360 - 70 * v * v) for v in np.linspace(-1, 1, 21)]
        w.rod(W.resample([p for p in grin if ok(p)], 34), 24, 20, 33, trim)
    w.part = part + " tails"                                    # one long one off every corner
    for q in range(3):
        a = math.tau * q / 3
        o = up * math.cos(a) + s * math.sin(a); side = np.cross(d, o)
        p = at(a, 1.0) + o * 14 * k
        pts, h = [p], W.unit(o + 0.3 * d)
        for i in range(26 if big else 7):
            z = 1 if q != 1 else -1
            h = W.unit(h + side * z * 0.13 + d * (0.10 if q else 0.05))
            if big and np.linalg.norm(p) > 960:
                h = W.unit(h - W.unit(p) * 0.9 * max(0.0, h @ W.unit(p)))
            p = p + h * (34 if big else 190 * k)
            pts.append(p)
        pts = [x for x in pts if ok(x)]
        if len(pts) > 3:
            if big:
                T.stem(w, pts, lambda t: 34 - 17 * t, 6, 33, trim, thick=12)
            else:
                w.rod(pts, 11, 11, 150 * k, trim)
    w.part = part


def build(w):
    leaf_, trim, fur = W.TEAMS
    d = W.unit(G * 0.955 + U * 0.16 + S * 0.10)
    up = W.unit(U - d * (U @ d))
    w.part = "great"
    face(w, U * 0, 1.0, d, up, fur, trim)
    w.part = "stalk"
    pts = W.resample([-d * 540, -d * 760 - U * 60, P(-100, -420, -800), P(-160, land(-160, -640), -640)], 33)
    pts = [p for p in pts if 530 < np.linalg.norm(p) < 1100]
    T.stem(w, pts, lambda t: 40 + 12 * t, 8, 32, leaf_, thick=12)
    w.part = "others"                                           # who had also been getting on with something
    for q, (s, u, g, k) in enumerate(((-760, 330, 430, 0.17), (770, 360, 400, 0.16), (-850, -190, 250, 0.18), (870, -220, 230, 0.17), (-470, 760, -330, 0.18), (520, 740, -350, 0.17), (-520, -520, 560, 0.13), (560, -520, 540, 0.13), (-700, 60, -620, 0.2), (720, 40, -620, 0.2))):
        c = P(s, u, g)
        if not clear(c, 310) or not 660 < np.linalg.norm(c) < 940:
            continue
        look = P(*(np.array([0, 100, 1100]) * (1 if q % 3 else -0.2)))
        d2 = W.unit(look - c)
        face(w, c, k, d2, W.unit(U - d2 * (U @ d2) + 0.2 * S * math.sin(q)), fur, trim, big=False)
        u2 = W.unit(U - d2 * (U @ d2)); s2 = np.cross(u2, d2)
        for z in (-1, 1):
            w.plate(c + u2 * 38 + s2 * z * 34 - d2 * 20, d2, u2, (28, 20, 28), trim)
        w.plate(c - u2 * 44 - d2 * 14, W.unit(d2 - 0.4 * u2), u2, (74, 20, 44), trim)
        foot = P(s * 0.96, max(land(s * 0.9, g * 0.9), u - 420), g * 0.96)
        run = [p for p in W.resample([c - d2 * 95, c - d2 * 130 - U * 90, foot], 56) if 560 < np.linalg.norm(p) < 1100]
        if len(run) > 2:
            w.rod(run, 14, 13, 54, leaf_)
    w.part = "moss"                                             # wet branches, with long leaves off them
    for z in range(4):
        a = 0.9 + 1.45 * z
        pts = [S * 940 * math.cos(a + 0.06 * i) + G * 940 * math.sin(a + 0.06 * i) + U * (-330 + 200 * z + 60 * math.sin(0.5 * i)) for i in range(18)]
        pts = [p for p in W.resample([W.unit(p) * 980 for p in pts], 35) if clear(p, 330) and p @ G < 420]
        if len(pts) < 6:
            continue
        T.stem(w, pts, lambda t: 40 - 12 * t, 7, 34, trim, thick=12, furrow=0.1)
        for i in range(2, len(pts), 3):
            o = W.unit(-W.unit(pts[i]) * 0.5 - U * 0.4 + T.round_about(U, 2.2 * i) * 0.5)
            if np.linalg.norm(pts[i] + o * 250) > 600:
                T.leaf(w, pts[i] + o * 46, o, W.unit(U - o * (U @ o)), 210, 46, leaf_, fold=0.16, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, trim, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(110, 130, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(830, 160, 760).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 760, 770).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -430, 990).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Bellowscamera", "membrane": "Monkeyvines", "cytoplasm": ("Swingby", "streams"), "sky": "Skeps"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Mass"), ("Beetle", "Mass"), ("Ant", "Space"), ("Butterfly", "Time"), ("Wisp", "Space"), ("Beetle", "Charge"))]
HIVES = []
