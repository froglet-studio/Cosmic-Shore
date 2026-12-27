"""One waiting-room anthurium, a heart as big as the cell with the core sitting in the middle of it, shiny enough to see the window in, and its spike standing up out of the top.

Go on. Have a feel.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "anthurium"
SEED = 3001
NAME = "Is It Real"
DESCRIPTION = "It is in reception, next to the magazines. It is bright red and it is shaped like a heart and it is so shiny that you can see the window in it, and everybody who sits down looks at it, and then looks at the lady behind the desk, and then leans over and gives it a little pinch. And they never know. They go in to see the dentist still not knowing. It has been pinched by eleven hundred people. It has never said a word, but it did once put out a new leaf, on a Tuesday, very slowly, right in front of a man with a brochure, and he moved to another chair. Fly down the spike, round the core in its dish, and out over the point. It is real. The one in the corridor is not."
ORIGIN = {
    "maker": "a warm room, a long wait, and somebody with a spray bottle",
    "today": "a flora looks alive because it moves",
    "needs": "a flora that keeps perfectly still while it is watched and is a little bigger every time you come back",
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
    """How far out the edge is, `a` measured from the notch at the top."""
    a = abs((a + math.pi) % math.tau - math.pi)
    return float(np.interp(a, [0, 0.16, 0.42, 0.80, 1.25, 1.75, 2.25, 2.70, 3.0, math.pi], [560, 720, 880, 945, 905, 800, 745, 800, 905, 960]))


def spathe(w, c, k, d, up, red, vein, big=True):
    """The heart, a dish in the middle and flat beyond it, its notch toward `up`."""
    s = np.cross(up, d)
    ok = (lambda p: 444 < np.linalg.norm(p) < 1106 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1106)
    def at(a, t):
        r = t * outline(a)
        z = -505 * math.cos(math.pi / 2 * min(1.0, r / 505)) + (0.30 * (r - 505) - 0.00075 * (r - 505) ** 2 if r > 505 else 0)
        return c + ((up * math.cos(a) + s * math.sin(a)) * r + d * (z + 16 * math.sin(5 * a) * t ** 3)) * k
    part = w.part
    w.part = part + " heart"
    def pane(a, t):                                             # you can see the window in it
        r = t * outline(a)
        x, y = r * math.sin(a), r * math.cos(a)
        return 470 < x + 0.25 * y < 760 and 60 < y - 0.12 * x < 420 and abs(x + 0.25 * y - 615) > 24 and abs(y - 0.12 * x - 240) > 24
    for n, ts in (((24, np.linspace(0.12, 0.44, 5)), (44, np.linspace(0.44, 0.66, 4)), (76, np.linspace(0.66, 1.0, 7))) if big else ((14, np.linspace(0.15, 1.0, 5)),)):
        A = np.linspace(0, math.tau, n + 1)
        def tone(i, j):
            a, t = (A[i] + A[i + 1]) / 2, (ts[j] + ts[j + 1]) / 2
            if not big:
                return vein if i in (0, 7) else red
            if pane(a, t):
                return vein
            q = abs((a + math.pi) % math.tau - math.pi)
            return vein if min(abs(q - g) for g in (0.62, 1.30, 2.10, 3.14)) < math.pi / n * 1.05 or (n == 76 and j == 4) else red
        T.sheet(w, at, A, ts, tone, thick=15 if big else 11, skip=lambda i, j: not ok(at((A[i] + A[i + 1]) / 2, (ts[j] + ts[j + 1]) / 2)))
    w.part = part
    return at


def spike(w, c, d, L, wide, dom, bead, big=True):
    """The other half of it, all over little knobs."""
    n = int(L / 34) + 1
    pts = [c + d * L * i / n for i in range(n + 1)]
    r = lambda t: wide * (1 - 0.45 * t) * (1 if t < 0.93 else 0.7)
    T.stem(w, pts, r, 10 if big else 5, 33, dom, thick=12)
    if big:
        x = T.round_about(d, 0.0); y = np.cross(d, x)
        for i in range(int(L * wide / 360)):
            t = (i + 0.5) / int(L * wide / 360)
            a = i * W.GOLDEN
            o = x * math.cos(a) + y * math.sin(a)
            p = c + d * L * t + o * (r(t) + 22)
            if np.linalg.norm(p) < 1100:
                w.plate(p, o, d, (24, 20, 24), bead)


def build(w):
    leaf_, vein, red = W.TEAMS
    d = W.unit(G * 0.90 + U * 0.34 + S * 0.12)
    up = W.unit(U - d * (U @ d))
    w.part = "great"
    at = spathe(w, U * 0, 1.0, d, up, red, vein)
    w.part = "spike"
    e = W.unit(up * 0.86 + d * 0.52)
    spike(w, e * 484, W.unit(e + 0.12 * up), 560, 104, vein, leaf_)
    w.part = "stalk"
    b = P(-140, land(-140, -470), -470)
    pts = W.resample([up * 520 - d * 80, up * 420 - d * 420, up * 60 - d * 680, P(-120, -480, -640), b], 33)
    pts = [p for p in pts if 540 < np.linalg.norm(p) < 1100]
    T.stem(w, pts, lambda t: 46 + 14 * t, 9, 32, leaf_, thick=12)
    w.part = "leaves"                                           # the same shape again, in green, with nothing to prove
    for q, (s, u, g, k) in enumerate(((-760, -330, 330, 0.30), (780, -300, 300, 0.27), (-820, 300, -330, 0.30), (830, 330, -300, 0.32), (-330, 640, -640, 0.26), (380, 620, -640, 0.24), (560, -600, 480, 0.20), (-540, -620, 500, 0.20), (-900, 60, 60, 0.22), (900, 40, 40, 0.22))):
        c = P(s, u, g)
        if not clear(c, 310) or not 640 < np.linalg.norm(c) < 960:
            continue
        d2 = W.unit(-c * 0.3 / 900 + 0.5 * U + G * 0.6)
        u2 = W.unit(W.unit(c - U * (c @ U)) * -1 + 0.2 * U); u2 = W.unit(u2 - d2 * (u2 @ d2))
        spathe(w, c, k, d2, u2, leaf_, leaf_, big=False)
        foot = P(0.72 * s, land(0.72 * s, 0.72 * g), 0.72 * g)
        run = [p for p in W.resample([c + u2 * 540 * k - d2 * 60, (c + foot) / 2 - d2 * 60, foot], 60) if np.linalg.norm(p) > 560]
        if len(run) > 2:
            w.rod(run, 17, 15, 58, leaf_)
    w.part = "others"                                           # in pots, all the way down the corridor
    for q, (s, g) in enumerate(((-420, 620), (440, 610), (-840, 90), (870, 60), (-660, -520), (680, -500), (30, -900), (20, 760))):
        b = P(s, land(s, g), g)
        if not clear(b + U * 200, 300):
            continue
        x = T.round_about(U, q); y = np.cross(U, x)
        for m in range(4):
            o = x * math.cos(math.pi / 2 * m) + y * math.sin(math.pi / 2 * m)
            w.plate(b + U * 48 + o * 62, o, U, (108, 12, 92), vein)
        for m in range(3):
            o = T.round_about(U, math.tau * m / 3 + q)
            top = b + U * (250 + 60 * m) + o * 90
            if np.linalg.norm(top) < 620:
                continue
            w.rod([b + U * 100, b + U * 190 + o * 24, top], 13, 12, 58, leaf_)
            d3 = W.unit(o + 0.6 * U)
            u3 = W.unit(U - d3 * (U @ d3))
            spathe(w, top + d3 * 60, 0.105, d3, u3, red if m < 2 else leaf_, vein if m < 2 else leaf_, big=False)
            if m < 2:
                spike(w, top + d3 * 30 + u3 * 30, W.unit(u3 + 0.6 * d3), 84, 11, vein, vein, big=False)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, vein, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(150, 260, 1080).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "side": {"pos": P(900, 200, 660).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-460, 860, 640).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-380, -390, 980).tolist(), "target": P(0, 90, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Swanboat", "membrane": "Butterflies", "cytoplasm": ("Petal", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Beetle", "Charge"), ("Wisp", "Space"), ("Ant", "Time"), ("Beetle", "Time"), ("Wisp", "Charge"))]
HIVES = []
