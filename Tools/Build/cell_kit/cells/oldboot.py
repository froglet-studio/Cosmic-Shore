"""Left at the edge of a wood by somebody who had the other one on, or who had stopped needing either.

Leather is a kind of soil if you wait. The hawthorn was dropped in it by a thrush, and there have been tenants since.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "oldboot"
SEED = 1283
NAME = "The Old Boot"
DESCRIPTION = "One boot, lost at the edge of the wood, with a hawthorn growing out of the top. The core sits where the ankle was. Go in by the hole in the toe, along under the laces, up past the windows that somebody has cut in the leather, and out among the thorns. The rent is very reasonable."
ORIGIN = {
    "maker": "a cobbler, a careless walker, a thrush and a very large family",
    "today": "flora root in ground that was made for them",
    "needs": "a flora that will root in anything hollow, and hold it together once the stitching goes",
}
U = W.unit(np.array([0.17, 0.97, -0.10]))
G = W.unit(np.array([0.80, -0.02, 0.60]) - U * (np.array([0.80, -0.02, 0.60]) @ U))
S = np.cross(U, G)
SOLE = -560.0


def P(s, v, g):
    return S * s + U * v + G * g


def shaft(a, v, r=0.0):
    """The leg of it, `a` from the front: narrow at the ankle, slouched, wider at the top."""
    t = (v - SOLE) / 1330
    k = 492 - 34 * math.exp(-((t - 0.42) / 0.16) ** 2) + 105 * max(0, t - 0.45) ** 1.2 + 13 * math.sin(17 * t + 1.6 * math.cos(a)) * (t > 0.25) + r
    return P(0.96 * k * math.sin(a), v + 26 * math.cos(a) * t, k * math.cos(a) - 34 * t)


def foot(a, g, r=0.0):
    """The front of it, sideways over the top from sole to sole: `a` 0 to pi."""
    t = (g - 330) / 620
    wide = 455 * (1 - max(0, t) ** 3.4) ** 0.5 * (1 + 0.05 * math.sin(math.pi * min(1, max(0, t)))) + r
    high = 690 * (1 - t) ** 0.8 * 0.55 + 300 * (1 - max(0, t) ** 4) ** 0.5 + r + 10 * math.sin(24 * t)
    c, s = math.cos(a), math.sin(a)
    return P(wide * math.copysign(abs(c) ** 0.8, c), SOLE + high * abs(s) ** 0.75, g)


def build(w):
    leafy, trim, hide = W.TEAMS
    n = 40
    an = [-math.pi + math.tau * i / n for i in range(n + 1)]
    vs = np.linspace(SOLE + 8, 770, 24)
    win = [(1.45, 420, 0.20, 80), (-1.55, 330, 0.20, 80), (2.55, 560, 0.18, 75), (-2.45, 110, 0.20, 80), (1.75, 60, 0.20, 80), (math.pi, -330, 0.30, 170)]
    near = lambda a, b: abs((a - b + math.pi) % math.tau - math.pi)

    def cut(i, j):
        a, v = (an[i] + an[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
        if abs(a) < 0.24 and v > 20:                            # the front, unlaced
            return True
        if abs(a) < 0.90 and v < 60 - 260 * (abs(a) / 0.9) ** 3:  # where the foot joins
            return True
        return any(near(a, b) < wa and abs(v - c) < hv for b, c, wa, hv in win)
    w.part = "leg"
    T.sheet(w, shaft, an, vs, lambda i, j: trim if j == 22 or (abs((an[i] + an[i + 1]) / 2) < 0.42 and vs[j] > 40) else hide, thick=7, skip=cut, fill=0.95)
    w.part = "foot"
    fs = np.linspace(0.02, math.pi - 0.02, 25)
    gs = np.concatenate([np.linspace(335, 800, 9), [845, 885, 918, 940]])

    def worn(i, j):                                             # the hole in the toe
        g = (gs[j] + gs[j + 1]) / 2
        return j >= 7 and abs((fs[i] + fs[i + 1]) / 2 - 1.25) < 0.42 - 0.02 * j + 0.10 * math.sin(i * 2.0)
    T.sheet(w, foot, fs, gs, lambda i, j: trim if j == 6 else hide, thick=7, skip=worn, fill=0.95)
    w.part = "welt"                                             # the sole, stitched on, and the heel in lifts
    out = []
    for q in range(76):
        t = q / 76
        if t < 0.5:
            g = -500 + 1460 * (t * 2)
        else:
            g = 960 - 1460 * (t * 2 - 1)
        half = 500 * max(0.0, 1 - max(0, (-g - 60) / 460) ** 2.6) ** 0.5 if g < 330 else 500 * max(0.0, 1 - max(0, (g - 330) / 640) ** 3.2) ** 0.5
        out.append(P(half if t < 0.5 else -half, SOLE - 18, g))
    w.rod(W.resample(out + out[:1], 60), 34, 64, 60, trim, normal=lambda p: U)
    half = lambda g: 470 * max(0.0, 1 - max(0, (-g - 60) / 440) ** 2.6) ** 0.5 if g < 330 else 470 * max(0.0, 1 - max(0, (g - 330) / 610) ** 3.2) ** 0.5
    T.sheet(w, lambda s, g: P(s * half(g), SOLE - 22, g), np.linspace(-0.97, 0.97, 15), np.linspace(-478, 925, 25), hide, thick=8)
    for lift in range(4):
        T.sheet(w, lambda s, g: P(s * half(g) * (0.99 - 0.02 * lift), SOLE - 70 - 32 * lift, g), np.linspace(-1, 1, 11), np.linspace(-470, -60, 7), trim if lift % 2 else hide, thick=12)
    # eyelets, and laces that have come half undone
    pair = lambda k, z, r=26: shaft(z * 0.30, 90 + 92 * k, r)
    w.part = "eyelet"
    for k in range(8):
        for z in (-1, 1):
            c = pair(k, z, 14)
            w.ring(c, W.unit(c - U * (c @ U)), 21, 11, 16, 10, leafy, face="axis")
    w.part = "lace"
    for k in range(7):
        for z in (-1, 1):
            a, b = pair(k, z, 40 + 14 * z), pair(k + 1, -z, 40 + 14 * z)
            sag = 0 if k < 4 else 40 * (k - 3)
            w.rod([a + (b - a) * t + G * (sag + 26) * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)], 19, 22, 40, leafy, normal=lambda p: G)
    for z in (-1, 1):
        a = pair(7, z, 52)
        end = lambda t: a + G * (170 * math.sin(math.pi * 0.62 * t)) + S * z * 230 * t + U * (70 * math.sin(math.pi * t) - 470 * t * t)
        w.rod(W.resample([end(t) for t in np.linspace(0, 1, 40)], 40), 19, 22, 40, leafy, normal=lambda p: G)
    # windows cut in the leather, lit, with shutters and a sill; a front door in the heel
    w.part = "window"
    for m, (b, c, wa, hv) in enumerate(win):
        o = W.unit(G * math.cos(b) + S * math.sin(b))
        x = np.cross(U, o)
        q = shaft(b, c, 12)
        hw = 480 * wa + 8
        for z in (-1, 1):
            w.plate(q + x * z * hw, o, U, (20, 34, 2 * hv + 20), trim)
            w.plate(q + U * z * (hv + 12), o, x, (22, 40, 2 * hw + 24), trim)
            d = W.unit(x * z * 0.7 + o * 0.7)
            w.plate(q + x * z * (hw + 14) + d * hw * 0.42 + o * 12, np.cross(U, d), U, (hw * 0.8, 24, 2 * hv - 6), leafy)
        if m < 5:
            w.plate(q, o, U, (10, 12, 2 * hv - 6), trim)
    q = shaft(math.pi, -330, 12)
    for k in range(4):                                          # steps down from the door
        w.plate(P(0, SOLE + 40 - 34 * k, -530 - 44 * k), U, S, (42, 22, 250 - 10 * k), leafy)
    w.part = "chimney"
    c0 = shaft(-2.0, 640, 30)
    o = W.unit(c0 - U * (c0 @ U))
    path = [c0, c0 + o * 74, c0 + o * 84 + U * 60, c0 + o * 84 + U * 200]
    T.stem(w, path, lambda t: 38, 8, 42, trim, thick=9)
    # the hawthorn: up out of the top, and roots down the inside of the leather
    w.part = "bough"
    rng = np.random.default_rng(SEED)
    crown = []
    for d in T.spread(230, 9, jitter=0.4):
        p = U * 800 + d * 400
        p = p - G * 40
        if np.linalg.norm(p) < 1120 and p @ U > 690:
            crown.append(p)
    start = [P(70 * math.sin(2.5 * t), 455 + 270 * t, -60 + 60 * t) for t in np.linspace(0, 1, 6)]
    tree = T.reach(rng, start, crown, 50, hold=0.3)
    T.limbs(w, tree, lambda l: 9 + 6.2 * l ** 0.5, hide)
    w.part = "leaf"
    for i, (p, d) in enumerate(T.ends(tree)):
        for q in range(7):
            o = T.round_about(d, q * W.GOLDEN + i)
            g = W.unit(o + d * 0.5)
            if q == 6 and i % 2 == 0:
                for e in range(5):                              # may blossom
                    b = W.unit(T.round_about(d, e * math.tau / 5) + d * 0.5)
                    w.plate(p + d * 26 + b * 15, W.unit(d - b * (d @ b)), b, (19, 6, 24), trim)
            else:
                T.leaf(w, p - d * 12 * (q % 3) + g * 8, g, W.unit(d - g * (d @ g)), 56, 40, leafy, fold=0.3, thick=12)
    w.part = "root"
    for k in range(9):
        a = 0.5 + k * 0.66
        f = lambda t: shaft(a + 0.25 * math.sin(3 * t + k), 520 - 900 * t, -34)
        pts = [p for p in (f(t) for t in np.linspace(0, 1, 26)) if np.linalg.norm(p) > 432]
        if len(pts) > 3:
            w.rod(W.resample(pts, 44), 24, 15, 44, hide, normal=lambda p: W.unit(p - U * (p @ U)), taper=lambda t: 1.3 - 0.8 * t)
    w.part = "moss"                                             # on the instep and the toe, where the rain sits
    for k in range(34):
        g = 370 + 480 * ((k * 0.618) % 1)
        a = math.pi / 2 + 0.75 * math.sin(k * 2.1)
        p, q = foot(a, g, 14), foot(a, g + 8, 14)
        u = W.unit(p - P(0, SOLE + 150, g))
        for e in range(5):
            o = W.unit(T.round_about(u, e * math.tau / 5 + k) + u * 0.8)
            T.leaf(w, p + o * 6, o, W.unit(u - o * (u @ o)), 46, 26, leafy, fold=0.3, thick=7)
        if k % 2:
            w.sow(p + u * 6, u, W.BED)
    for d in T.spread(18, 83, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.BED)


SHOTS = {
    "whole": {"pos": P(980, 240, 420).tolist(), "target": P(0, 90, 60).tolist(), "fov": 108},
    "laces": {"pos": P(330, 350, 1000).tolist(), "target": P(0, 150, 300).tolist(), "fov": 96},
    "toe": {"pos": P(300, -260, 1090).tolist(), "target": P(-30, -330, 500).tolist(), "fov": 100},
    "door": {"pos": P(-420, -230, -980).tolist(), "target": P(-60, 0, -330).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Boots", "membrane": "Ivy", "cytoplasm": ("Barrowload", "layers"), "sky": "Whoareyou"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "FallFern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Hummingbird", "Charge"), ("Wisp", "Space"), ("Ant", "Mass"), ("TreeFrog", "Mass"), ("Butterfly", "Charge"))]
HIVES = []
