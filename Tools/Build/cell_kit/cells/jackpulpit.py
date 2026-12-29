"""A jack-in-the-pulpit, a striped tube with its own roof folded over, and the core standing up in it to speak.

He has been about to begin for three weeks.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "jackpulpit"
SEED = 2557
NAME = "The Sermon Is Short"
DESCRIPTION = "He has a striped pulpit, and a striped roof over it in case of rain, and he stands up in there very straight with his hands on the edge and looks at everybody. The ferns have come. The snails have come, and they came last week to be sure of a place. It is quiet. He looks as if he is going to say something. He has looked like that since the ninth of April. It is widely thought to be the best one he has ever given. Fly in under the roof, down inside the stripes, round the core, and out over the turned back edge."
ORIGIN = {
    "maker": "a wet wood in spring, and a congregation",
    "today": "the core of a cell is hidden in the middle of a flora",
    "needs": "a flora with a striped roof on a hinge, which lifts to let a pilot in and shuts for the rain",
}
U = W.unit(np.array([0.03, 0.99, -0.05]))
G = W.unit(np.array([0.71, 0.05, 0.7]) - U * (np.array([0.71, 0.05, 0.7]) @ U))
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


RISE = W.unit(U * 0.985 - G * 0.17)
FX = S
FG = W.unit(np.cross(FX, RISE))
FG = FG if FG @ G > 0 else -FG


def pulpit(w, c, k, ax, sx, fg, pale, stripe, na=60, nt=22, nr=26, thick=11, jack=False):
    """A tube about c with a rolled lip, going up at the back into a roof that comes over the front to a point."""
    ok = lambda p: 430 < np.linalg.norm(p) < 1120
    part = w.part
    def tube(a, t):                                             # a = 0 at the back
        r = np.interp(t, [0, 0.10, 0.35, 0.65, 0.86, 0.95, 1], [120, 330, 500, 560, 610, 690, 770])
        z = np.interp(t, [0, 0.10, 0.35, 0.65, 0.86, 0.95, 1], [-790, -700, -430, -40, 170, 215, 190])
        back = 0.5 + 0.5 * math.cos(a)
        lip = max(0, t - 0.86) / 0.14
        r = r - lip * back ** 2 * 150
        z = z + lip * back ** 2 * 130 - 46 * (1 - back) * t
        slit = max(0.0, 1 - (math.pi - abs(a)) / 0.95)           # the two edges do not quite meet, and there he is
        z -= 520 * slit ** 0.8 * max(0, (t - 0.30) / 0.70) ** 1.2
        r -= 130 * slit * lip
        return c + (sx * math.sin(a) * r - fg * math.cos(a) * r * 0.97 + ax * z) * k
    A = np.linspace(-math.pi, math.pi, na + 1)
    band = lambda i, n: stripe if (i * 20 // n) % 2 else pale
    w.part = part + " tube"
    T.sheet(w, tube, A, np.linspace(0, 1, nt), lambda i, j: band(i, na), thick=thick,
            skip=lambda i, j: not ok(tube((A[i] + A[i + 1]) / 2, (j + 0.5) / (nt - 1))) or not clear(tube(A[i], (j + 0.5) / (nt - 1)), 150))
    w.part = part + " roof"
    ts = [0, 0.16, 0.34, 0.52, 0.70, 0.86, 1]
    ry = [200, 470, 740, 900, 890, 740, 520]                     # up
    rg = [-560, -590, -470, -170, 230, 560, 760]                 # and over
    wd = [430, 520, 590, 600, 480, 250, 14]
    K = lambda t, v: float(np.interp(t, FINE, SM(v)))
    def roof(v, t):
        w_, y_, g_ = K(t, wd), K(t, ry), K(t, rg)
        curl = 120 * abs(v) ** 2.4
        t2 = max(0, min(1, t + 0.01))
        n = np.array([0, K(t2, rg) - K(t2 - 0.02, rg), -(K(t2, ry) - K(t2 - 0.02, ry))])
        n = n / max(1e-6, np.linalg.norm(n))                    # towards the inside
        inward = ax * (-n[1] if n[1] > 0 else -n[1]) + fg * (-n[2])
        p = sx * v * w_ + ax * (y_ - curl * 0.8) + fg * (g_ + (curl * 0.9 if t < 0.35 else 0))
        q = np.linalg.norm(p)
        return c + p * min(1, 1085 / q) * k
    nv = max(7, na // 3)
    T.sheet(w, roof, np.linspace(-1, 1, nv + 1), np.linspace(0, 1, nr), lambda i, j: stripe if (i * 9 // nv) % 2 else pale, thick=thick,
            skip=lambda i, j: not ok(roof(-1 + 2 * (i + 0.5) / nv, (j + 0.5) / (nr - 1))) or not clear(roof(-1 + 2 * (i + 0.5) / nv, (j + 0.5) / (nr - 1)), 150))
    if jack:
        T.turned(w, c - ax * 260 * k, ax, lambda t: (150 * k * math.sin(math.pi * (0.18 + 0.68 * t)) + 4, 720 * k * t), 9, 7, stripe, thick=11)
    w.part = part


FINE = np.linspace(0, 1, 61)
def SM(v):
    return np.convolve(np.pad(np.interp(FINE, [0, 0.16, 0.34, 0.52, 0.70, 0.86, 1], v), 5, mode="edge"), np.ones(11) / 11, "valid")


def build(w):
    leaf_, stripe, pale = W.TEAMS
    w.part = "great"
    pulpit(w, U * 0, 1.0, RISE, FX, FG, pale, stripe)
    w.part = "stand"                                            # where Jack's feet are
    for q in range(26):
        a = W.GOLDEN * q
        z = -470 - 7 * q
        r = 200 - 3 * q
        p = RISE * z + (FX * math.cos(a) + FG * math.sin(a)) * r
        if np.linalg.norm(p) > 455:
            T.turned(w, p - RISE * 20, RISE, lambda t: (24 * math.sin(math.pi * (0.10 + 0.80 * t)) + 3, 42 * t), 7, 4, leaf_, thick=11)
    w.part = "stalk"
    b = P(20, land(20, 110), 110)
    w.rod([p for p in W.resample([-RISE * 800, (-RISE * 800 + b) / 2, b], 34) if np.linalg.norm(p) < 1112], 96, 90, 33, leaf_)
    w.part = "leaves"                                           # two, in threes, held up behind like a fan each
    for q, (s, g, H, lean) in enumerate(((-620, -520, 1120, -0.10), (640, -500, 1060, 0.10))):
        b = P(s, land(s, g), g)
        top = b + U * H * 0.86 + S * lean * 400
        top = top * min(1, 930 / np.linalg.norm(top))
        w.rod([p for p in W.resample([b, (b + top) / 2 + S * 26 * np.sign(s), top], 38) if np.linalg.norm(p) > 640], 30, 27, 37, leaf_)
        for m, (da, L) in enumerate(((0.0, 380), (1.75, 340), (-1.75, 340))):
            d = W.unit(U * math.cos(da) * 0.7 + S * math.sin(da) + G * 0.45)
            sd = W.unit(np.cross(d, G + 0.3 * U))
            def lf(v, t, d=d, sd=sd, top=top, L=L):
                wd = L * 0.34 * math.sin(math.pi * (0.06 + 0.91 * t)) ** 0.75
                p = top + d * (14 + L * t) + sd * wd * v + np.cross(sd, d) * (26 * v * v) - U * 110 * t * t
                return p * min(1, 1095 / np.linalg.norm(p))
            T.sheet(w, lf, np.linspace(-1, 1, 9), np.linspace(0, 1, 13), leaf_, thick=11,
                    skip=lambda i, j, f=lf: not 700 < np.linalg.norm(f(-1 + (i + 0.5) / 4, (j + 0.5) / 12)) < 1118 or not clear(f(0, (j + 0.5) / 12), 220))
            w.rod([p for p in W.resample([lf(0, t) + G * 22 for t in np.linspace(0.05, 0.9, 12)], 38) if 720 < np.linalg.norm(p) < 1112 and clear(p, 220)], 14, 12, 37, stripe)
    w.part = "congregation"                                     # they came early
    for q, (s, g, k) in enumerate(((-520, 430, 0.17), (540, 400, 0.16), (-300, 660, 0.13), (330, 680, 0.13), (-780, 90, 0.18), (790, 60, 0.17), (20, 760, 0.11))):
        c = P(s, land(s, g) + 800 * k, g)
        if not clear(c, 280):
            continue
        d = W.unit(-c + (c @ U) * U)
        sx = W.unit(np.cross(U, d))
        pulpit(w, c, k, W.unit(U - 0.1 * d), sx, d, pale, stripe, na=20, nt=9, nr=11, thick=11, jack=True)
    w.part = "snails"
    for q, (s, g) in enumerate(((-160, 560), (190, 590), (-420, 610), (640, 250), (-650, 280), (60, 640))):
        c = P(s, land(s, g) + 36, g)
        if not clear(c, 230):
            continue
        d = W.unit(P(-s, 0, -g))
        n = np.cross(U, d)
        pts = [c + (d * math.cos(a) + U * math.sin(a)) * (40 - 4.6 * a) + U * 22 for a in np.linspace(0, 7.4, 26)]
        w.rod([p for p in W.resample(pts, 15)], 26, 13, 14, stripe)
        w.rod([c - d * 70 - U * 14, c - U * 12, c + d * 60 - U * 10, c + d * 84 + U * 20], 26, 15, 34, pale)
        for e in (-1, 1):
            w.rod([c + d * 88 + U * 30 + n * e * 8, c + d * 100 + U * 66 + n * e * 18], 10, 10, 36, pale)
    w.part = "ferns"
    for q in range(8):
        a = -0.3 - 0.36 * q
        s, g = 800 * math.cos(a), 800 * math.sin(a)
        b = P(s, land(s, g), g)
        if clear(b, 330):
            for m in range(4):
                o = P(math.cos(1.57 * m + q), 0, math.sin(1.57 * m + q))
                T.leaf(w, b + U * 14, W.unit(U + 0.8 * o), W.unit(o - 0.6 * U), 210, 52, leaf_, fold=0.12, thick=11)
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
    "whole": {"pos": P(-190, 210, 1100).tolist(), "target": P(0, 80, 0).tolist(), "fov": 122},
    "low": {"pos": P(330, -380, 1010).tolist(), "target": P(0, 130, 0).tolist(), "fov": 120},
    "side": {"pos": P(1100, 160, 330).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 960, 380).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flutter", "membrane": "Newspaperoffice", "cytoplasm": ("Tadpole", "layers"), "sky": "Murk"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("TreeFrog", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
