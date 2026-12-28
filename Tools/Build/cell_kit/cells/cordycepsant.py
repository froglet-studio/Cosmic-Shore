"""One ant with a fungus grown up out of the back of its neck, and the core alight in the head of the fungus.

It has got something on its mind.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "cordycepsant"
SEED = 3181
NAME = "Something on Its Mind"
DESCRIPTION = "It was a perfectly ordinary ant. It had a job, it carried things. And then on Tuesday it thought, I should like to climb up something. It had never thought that before. It thought, I should like to go up this stalk, about ten inches, on the north side, and I should like to bite this leaf, hard, just here on the vein, and not let go. And it thought, now that is funny. Whose idea was that. That was three weeks ago. It has not had another idea since, but the idea it had has come up out of the back of its neck, on a stem, and opened, and it is glowing. The other ants have gone round by the other path. Fly in at the bottom between the legs, over its back, up the long stalk, and round and round inside somebody else's bright idea."
ORIGIN = {
    "maker": "a hot wet wood, a passing spore, and an ant who thought that it was thinking",
    "today": "a flora grows from the ground, and a fauna walks about",
    "needs": "a flora that takes root in a creature, walks it to where the light is right, and then stands it still and flowers",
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
    leaf_, shell, stalk = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    w.part = "great head"                                       # the idea, a ribbed pod gone open round the core
    na, nv = 48, 26
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.02, 1, nv + 1)
    def f(a, v):
        r = 610 * math.sin(math.pi * (0.05 + 0.90 * v)) ** 0.66 * (1 + 0.05 * math.cos(8 * a))
        a_ = a - 3.5 / 48 * math.tau                            # a gap toward the way in
        return P(r * math.sin(a_), -640 + 1330 * v, r * math.cos(a_))
    T.sheet(w, f, A, V, lambda i, j: shell if i % 6 == 0 and j % 2 == 0 else stalk, thick=14,
            skip=lambda i, j: (i % 6 in (2, 3, 4) and 0.16 + 0.05 * (i // 6 % 2) < mid(V, j) < 0.84) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great pimples"                                    # where it lets go of the next idea
    for i in range(8):
        for v in np.linspace(0.16, 0.86, 10):
            a = math.tau * (i * 6 + 0.5) / na
            p = f(a, v); o = W.unit(f(a, v) - P(0, p @ U, 0))
            if ok(p + o * 60):
                w.plate(p + o * 50, W.unit(U - o * (U @ o)), o, (30, 30, 62), shell)
    w.part = "great tip"
    run = [p for p in W.resample([P(0, 700, 0), P(20, 840, -10), P(60, 990, -30), P(120, 1080, -60)], 32) if np.linalg.norm(p) < 1100]
    T.stem(w, run, lambda t: 88 - 70 * t, 10, 31, stalk, thick=13)
    # the ant, underneath, holding on
    F = W.unit(S * 0.94 + G * 0.34)                              # the way it is facing
    side = np.cross(U, F)
    at = lambda l, u, o=0: F * l + U * u + side * o
    w.part = "great stem"
    run = [p for p in W.resample([at(190, -800), at(120, -720), at(40, -655), P(0, -630, 0)], 30) if ok(p)]
    if len(run) > 2:
        T.stem(w, run, lambda t: 58 + 30 * t, 10, 29, stalk, thick=13)
    w.part = "ant"
    for (l, u, ln, r, tilt, n) in ((250, -830, 300, 152, -0.35, 18), (-90, -850, 330, 118, 0.05, 15), (-620, -800, 520, 196, 0.10, 20)):
        d = W.unit(F + U * tilt)
        T.turned(w, at(l, u), d, lambda v, ln=ln, r=r: (r * math.sin(math.pi * (0.07 + 0.86 * v)) ** 0.62, ln * v), n, max(6, int(ln / 36)), shell, thick=14)
    w.part = "ant face"
    h = W.unit(F - 0.35 * U)
    for m in (-1, 1):
        T.leaf(w, at(545, -920, 40 * m), W.unit(F * 0.8 - U * 0.5 - side * 0.28 * m), side, 150, 46, stalk, fold=0.1, thick=14)      # jaws, shut
        e = at(430, -820, 150 * m)
        w.plate(e, W.unit(side * m + 0.3 * F), F, (74, 16, 74), stalk)
        run = [at(450, -760, 60 * m), at(600, -640, 150 * m), at(780, -620, 260 * m), at(860, -560, 330 * m)]
        run = [p for p in W.resample(run, 32) if ok(p)]
        if len(run) > 2:
            w.rod(run, 17, 15, 30, shell)
    w.part = "ant legs"
    for m in (-1, 1):
        for q, l in enumerate((130, 10, -110)):
            sp = (0.75, 0.05, -0.8)[q]
            knee = at(l + 190 * sp, -640 - 40 * q, m * 380)
            foot = at(l + 420 * sp, 0, m * 640)
            foot = foot + U * (land(foot @ S, foot @ G) + 20)
            run = [p for p in W.resample([at(l, -840, m * 100), knee, foot], 33) if ok(p)]
            if len(run) > 3:
                T.stem(w, run, lambda t: 27 - 9 * t, 6, 32, shell, thick=12)
    w.part = "others"                                           # who had the same idea
    for q, (s, u, g, k) in enumerate(((-820, 260, 300, 0.20), (840, 200, 260, 0.20), (-820, 120, -420, 0.23), (820, 180, -450, 0.23), (-90, 470, -820, 0.24), (-760, -260, 420, 0.15), (780, -280, 400, 0.15))):
        c = P(s, u, g)
        if not clear(c, 320) or not 660 < np.linalg.norm(c) < 960:
            continue
        x = T.round_about(U, 1.7 * q)
        T.turned(w, c - U * 560 * k, U, lambda v: (560 * k * math.sin(math.pi * (0.08 + 0.84 * v)) ** 0.7, 1150 * k * v), 8, 5, stalk, thick=11)
        run = [p for p in W.resample([c + U * 600 * k, c + U * 1050 * k + x * 90 * k], 40) if np.linalg.norm(p) < 1100]
        if len(run) > 1:
            w.rod(run, 15, 14, 38, stalk)
        foot = P(s * 0.98, max(land(s * 0.98, g * 0.98), u - 560), g * 0.98)
        run = [p for p in W.resample([c - U * 640 * k, foot], 54) if 540 < np.linalg.norm(p) < 1110]
        if len(run) > 2:
            w.rod(run, 16, 15, 52, stalk)
            b = run[-1] + U * 40
            for l, r in ((-120, 74), (-20, 44), (74, 54)):
                if np.linalg.norm(b + x * l) < 1110:
                    w.plate(b + x * l, U, x, (r, 0.8 * r, 1.35 * r), shell)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, shell, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-120, -330, 1060).tolist(), "target": P(0, -90, 0).tolist(), "fov": 124},
    "side": {"pos": P(850, -60, 730).tolist(), "target": P(0, -60, 0).tolist(), "fov": 122},
    "above": {"pos": P(-470, 820, 610).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-520, -480, 850).tolist(), "target": P(0, -90, 0).tolist(), "fov": 122},
}
PARTS = {"nucleus": "Picnic", "membrane": "Beetlemarch", "cytoplasm": ("Understorey", "streams"), "sky": "Overgrown"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Ant", "Charge"), ("Bocydium", "Space"), ("Ant", "Time"), ("Fulgora", "Charge"), ("OrchidMantis", "Space"))]
HIVES = []
