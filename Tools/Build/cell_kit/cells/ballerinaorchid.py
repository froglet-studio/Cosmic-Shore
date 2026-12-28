"""One ballerina orchid, up on her points with her arms out and her skirts flying, and the core underneath them.

She has been on one leg since August.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "ballerinaorchid"
SEED = 3083
NAME = "On One Leg Since August"
DESCRIPTION = "She came up in some sand, in the far south-west corner of Australia, in the wet, a hundred miles from the nearest theatre. She has her arms out. She has her chin up. She has a skirt on that took all winter, and she is right up on the very end of one toe, and there is no music. There has never been any music. There was a kangaroo, once, and it left in the interval. She does not mind. You do not do it for the kangaroo. You hold it, and you hold it, and you smile, and it only hurts when you stop, so she has not. Fly in under the skirts, round the light, up through the waist, and out along one arm to the fingertips. And then clap. Would it kill you."
ORIGIN = {
    "maker": "a sand plain, a wet winter, and no audience",
    "today": "a flora stands on whatever its root is stuck to",
    "needs": "a flora that stands on one point and turns, slowly, so its skirt lifts, and stops dead whenever it is looked at",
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


def dancer(w, c, k, up, f_, frock, skin, big=True):
    """A skirt, a bodice, a small head held up, two long arms, and one leg."""
    s = np.cross(up, f_)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    at = lambda x, y, z=0: c + (s * x + up * y + f_ * z) * k
    part = w.part
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    tiers = ((170, 900, 470, 430, 20), (170, 690, 515, 575, 16)) if big else ((150, 900, 500, 420, 1),)
    for q, (r0, r1, y0, y1, folds) in enumerate(tiers):         # the skirts, the top one shorter
        w.part = part + (" skirt" if q == 0 else " overskirt")
        na, nv = ((84, 15) if q == 0 else (60, 11)) if big else (11, 3)
        A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.04, 1, nv + 1)
        def f(a, v, q=q, r0=r0, r1=r1, y0=y0, y1=y1, folds=folds):
            r = r0 + (r1 - r0) * v
            r *= 1 - 0.46 * max(0.0, math.cos(a)) ** 2 * v         # shorter in front, so that you can see what she is standing on
            drop = 150 * (1 - math.cos(a)) / 2 * v * v
            y = y0 + (y1 - y0) * v ** 1.5 - drop + (36 * v * math.cos(folds * a) if big else 0)
            return at(math.sin(a) * r, y, math.cos(a) * r)
        T.sheet(w, f, A, V, (lambda i, j, nv=nv: skin if j == nv - 1 or (j == nv - 3 and i % 3 == 0) else frock) if big else frock, thick=13 if big else 11,
                skip=lambda i, j, f=f: not ok(f(mid(A, i), mid(V, j))))
    w.part = part + " bodice"
    if big:
        T.turned(w, at(0, 500), up, lambda v: (168 - 82 * math.sin(math.pi * 0.62 * v) + 76 * v * v * (v > 0.35), 330 * v), 15, 11, frock, thick=13)
        w.part = part + " head"
        T.turned(w, at(0, 846), up, lambda v: (122 * math.sin(math.pi * (0.10 + 0.82 * v)) ** 0.7, 222 * v), 13, 7, skin, thick=12)
    else:
        w.rod([at(0, 540), at(0, 860)], 150 * k, 130 * k, 320 * k, frock)
        w.plate(at(0, 960), up, s, (170 * k, 170 * k, 170 * k), skin)
    w.part = part + " arms"                                     # out, and up, and the wrists just so
    for z in (-1, 1):
        run = [at(z * x, y, g) for x, y, g in (((150, 770, 0), (320, 800, 40), (450, 880, 60), (470, 950, 60), (400, 1000, 50), (300, 1035, 30)) if z > 0 else ((150, 770, 0), (330, 790, 60), (520, 770, 90), (690, 710, 80), (830, 660, 40), (900, 630, 0)))]
        run = [p for p in W.resample(run, 34 if big else 260 * k) if ok(p)]
        if big:
            T.stem(w, run, lambda t: 58 - 32 * t, 8, 33, skin, thick=12)
        elif len(run) > 1:
            w.rod(run, 13, 12, 250 * k, skin)
    w.part = part + " leg"
    if big:
        leg = [p for p in W.resample([at(30, -440, 0), at(40, -760, 0), at(20, -1090, 0)], 32) if 450 < np.linalg.norm(p) < 1112]
        T.stem(w, leg, lambda t: 62 - 42 * t, 9, 31, skin, thick=13)
        run = [at(*p) for p in ((-150, -440, -60), (-420, -560, -80), (-700, -600, -60), (-880, -560, -20))]
        run = [p for p in W.resample(run, 33) if ok(p)]          # and the other one, straight out behind
        T.stem(w, run, lambda t: 54 - 36 * t, 8, 32, skin, thick=13)
    else:
        w.rod([at(0, 420), at(20, -900)], 13, 12, 300 * k, skin)
    w.part = part


def build(w):
    leaf_, skin, frock = W.TEAMS
    up = W.unit(U * 0.985 - S * 0.13 + G * 0.03)
    f_ = W.unit(G - up * (G @ up))
    w.part = "great"
    dancer(w, U * 0, 1.0, up, f_, frock, skin)
    w.part = "the others"                                       # the back row
    for q, (s, u, g, k) in enumerate(((-620, 260, 560, 0.20), (650, 300, 520, 0.20), (-860, 40, -60, 0.23), (880, 60, -120, 0.23), (-560, 120, -720, 0.24), (560, 140, -740, 0.24), (20, 330, -880, 0.24), (-760, -340, 420, 0.17), (770, -330, 400, 0.17))):
        c = P(s, u, g)
        if not clear(c, 300) or not 680 < np.linalg.norm(c) < 960:
            continue
        u2 = W.unit(U + (0.14 if q % 2 else -0.14) * S)
        f2 = W.unit(G - u2 * (G @ u2) - 0.25 * P(s, 0, g) / 900)
        f2 = W.unit(f2 - u2 * (f2 @ u2))
        dancer(w, c, k, u2, f2, frock, skin, big=False)
        foot = P(s, max(land(s, g), u - 640), g)
        run = [p for p in W.resample([c - u2 * 920 * k, foot], 60) if 540 < np.linalg.norm(p) < 1110]
        if len(run) > 2:
            w.rod(run, 13, 12, 58, leaf_)
    w.part = "leaves"                                           # one each, flat on the sand, hairy
    for i in range(34):
        a = i * W.GOLDEN
        r = 560 + 440 * ((i * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 24, g)
        o = T.round_about(U, 2.1 * i)
        if np.linalg.norm(p) < 1100 and clear(p, 330):
            T.leaf(w, p, W.unit(o + U * 0.35), U, 190 + 60 * (i % 3), 54, leaf_, fold=0.15, thick=12)

    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, skin, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(60, 440, 1020).tolist(), "target": P(0, 330, 0).tolist(), "fov": 112},
    "side": {"pos": P(-360, 400, 960).tolist(), "target": P(0, 230, 0).tolist(), "fov": 120},
    "above": {"pos": P(-330, 800, 720).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -300, 1000).tolist(), "target": P(0, 200, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Hecandoverbs", "membrane": "Lastonehome", "cytoplasm": ("Hoverby", "streams"), "sky": "Pleats"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Wisp", "Space"), ("Ant", "Time"), ("Beetle", "Mass"), ("Wisp", "Charge"))]
HIVES = []
