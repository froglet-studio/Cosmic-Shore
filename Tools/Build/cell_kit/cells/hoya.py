"""One head of wax flowers, a ball of furry stars with a shiny star on each of them, standing off the core on their stalks, and a drop of something sweet under every one.

It was all right until somebody moved it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "hoya"
SEED = 3019
NAME = "Better When Nobody Fusses"
DESCRIPTION = "She had it for nine years. She fed it and she turned it to the light and she talked to it and she put it in a bigger pot, and it did not do a thing. So she put it in the spare room and forgot it. And she went in for the ironing board one night in June, in the dark, and the whole room smelled of chocolate, and there it was. Twenty-odd stars, made of wax, each with another star sat on top of it, as neat as buttons, and a drop of syrup hanging off every one. And she stood there. And she said oh, you beauty, and she went to give it some water, and it dropped the lot. Fly in between the stars, round the core, and out again. Do not tell it that it is doing well."
ORIGIN = {
    "maker": "a spare room, a small pot, and nobody coming in",
    "today": "a flora grows best where the most is fed to it",
    "needs": "a flora that flowers only when nothing has flown near it for a good long while, and drops the lot at a fuss",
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


def star(w, c, d, k, spin, felt, wax, big=True):
    """Five furry points laid back, five hard shiny ones on top, and a button."""
    x = T.round_about(d, spin); y = np.cross(d, x)
    far = lambda p: 446 < np.linalg.norm(p) < 1106
    part = w.part
    w.part = part + " felt"
    for q in range(5):
        a = math.tau * q / 5
        o = x * math.cos(a) + y * math.sin(a); s = np.cross(d, o)
        def f(v, t, o=o, s=s):
            wd = 50 * (1 - t) + 4
            return c + (o * (30 + 196 * t) + s * wd * v - d * 14 * t) * k
        us, vs = (np.linspace(-1, 1, 5), np.linspace(0, 0.97, 7)) if big else (np.array([-1.0, 1.0]), np.linspace(0, 0.9, 3))
        T.sheet(w, f, us, vs, felt, thick=12 if big else 10, skip=lambda i, j: not far(f(0, vs[j])))
    w.part = part + " wax"
    for q in range(5):
        a = math.tau * (q + 0.5) / 5
        o = x * math.cos(a) + y * math.sin(a); s = np.cross(d, o)
        p = c + (o * 78 + d * 58) * k
        if far(p):
            if big:
                for z in (-1, 1):
                    w.plate(p + s * z * 12 * k, W.unit(d + s * z * 0.5 - o * 0.1), W.unit(o + d * 0.12), (21 * k, 14, 104 * k), wax)
            else:
                w.plate(p, d, o, (34 * k, 11, 84 * k), wax)
    if far(c + d * 66 * k):
        w.plate(c + d * 66 * k, d, x, (30 * k, 14, 30 * k), wax)
    w.part = part


def build(w):
    leaf_, felt, wax = W.TEAMS
    top = W.unit(U * 0.90 - G * 0.38 + S * 0.10)                # where it hangs from
    way = W.unit(G * 0.90 + U * 0.16 + S * 0.36)                # and a gap somebody has left
    w.part = "great"
    ds = [W.unit(d) for d in T.spread(23, 11, jitter=0.05)]
    n = 0
    for q, d in enumerate(ds):
        if d @ top > 0.90 or d @ way > 0.93:
            continue
        n += 1
        c = d * (742 + 26 * math.sin(2.7 * q))
        if not clear(c, 300):
            continue
        w.part = "stalks"
        w.rod(W.resample([d * 474, d * 600 + top * 22, c - d * 24], 60), 16, 15, 58, leaf_)
        w.part = "great"
        star(w, c, d, 1.36, 1.3 * q, wax, felt)
        w.part = "drops"
        o = W.unit(-U - d * (-U @ d)) if abs(d @ U) < 0.95 else T.round_about(d, 0)
        p = c + o * 96 - d * 66
        if np.linalg.norm(p) > 500:
            T.turned(w, p, -U, lambda v: (17 * math.sin(math.pi * (0.10 + 0.80 * v ** 0.7)), 46 * v), 6, 3, felt, thick=10)
    w.part = "collar"                                           # every stalk starts here
    for i in range(26):
        d = W.unit(top + 0.42 * math.sqrt((i + 0.5) / 26) * T.round_about(top, i * W.GOLDEN))
        w.plate(d * 486, d, top, (44, 26, 44), leaf_)
    w.part = "vine"
    pts = [top * 500, top * 760, top * 930 + S * 60, P(300, 940, -330), P(640, 720, -360), P(900, 330, -300), P(940, -120, -260), P(760, -540, -300)]
    left = [top * 930 + S * 60, P(-240, 930, -400), P(-600, 700, -440), P(-880, 330, -300), P(-930, -100, -200), P(-740, -540, -260)]
    for z, line in enumerate((pts, left)):
        run = [p for p in W.resample(line, 34) if 470 < np.linalg.norm(p) < 1085 and clear(p, 260)]
        if len(run) < 6:
            continue
        T.stem(w, run, lambda t: 27 - 10 * t, 7, 33, leaf_, thick=12)
        for i in range(9 if z == 0 else 3, len(run) - 1, 6):    # thick leaves, two and two
            t_ = W.unit(run[i + 1] - run[i - 1])
            o = W.unit(np.cross(t_, W.unit(run[i])))
            for m in (-1, 1):
                h = W.unit(o * m - 0.35 * U - 0.15 * W.unit(run[i]))
                L = 250
                while L > 110 and not 520 < np.linalg.norm(run[i] + h * (L + 40)) < 1096:
                    L -= 20
                T.leaf(w, run[i] + h * 40, h, W.unit(W.unit(-run[i]) - h * (W.unit(-run[i]) @ h)), L, L * 0.48, leaf_, fold=0.10, thick=15, rib=felt)
    w.part = "others"                                           # a few smaller heads, and some only thinking about it
    for q, (s, u, g) in enumerate(((-640, 470, 470), (650, 480, 420), (-840, -240, 330), (840, -230, 330), (-600, 560, -560), (640, 520, -560), (300, -580, 660), (-330, -590, 640))):
        c = P(s, u, g)
        if not clear(c, 300) or not 780 < np.linalg.norm(c) < 960:
            continue
        w.rod([c + U * 26, c + U * 110, W.unit(c + U * 190) * min(1080, np.linalg.norm(c + U * 190))], 13, 12, 60, leaf_)
        for i, d in enumerate(T.spread(13, 5 + q, jitter=0.1)):
            d = W.unit(d)
            if d @ U > 0.8:
                continue
            p = c + d * (104 if q % 3 else 78)
            w.rod([c + d * 22, p - d * 8], 10, 10, 66, leaf_)
            if q % 3:
                star(w, p, d, 0.30, i, wax, felt, big=False)
            else:
                w.plate(p + d * 16, d, T.round_about(d, i), (34, 26, 34), wax)      # buds
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, felt, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(170, 130, 1105).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-930, 160, 610).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(360, 900, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-220, -430, 1000).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Countdown", "membrane": "Pondwater", "cytoplasm": ("Minnow", "layers"), "sky": "Candlelight"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Space"), ("Wisp", "Space"), ("Ant", "Mass"), ("Beetle", "Time"), ("Butterfly", "Charge"), ("Wisp", "Time"))]
HIVES = []
