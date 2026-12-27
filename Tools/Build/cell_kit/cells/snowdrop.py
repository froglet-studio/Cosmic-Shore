"""It makes its own heat, a very little, enough to melt the snow it is standing in.

It rings, if you are small enough. Everything under the snow is listening for it.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "snowdrop"
SEED = 1303
NAME = "The Snowdrop"
DESCRIPTION = "One snowdrop, hung over the last of the snow with the core for its clapper. Three white petals stand open round an inner bell, and the bell is marked in green so a bee knows where to land. Come up from the drift, in between the petals, round the core and out through the bell's notched lip. It is still winter outside."
ORIGIN = {
    "maker": "a bulb that could not wait",
    "today": "flora grow when the cell is ready for them",
    "needs": "a flora that comes up too early, warms the ground it stands in, and wakes the rest",
}
U = W.unit(np.array([0.20, 0.97, 0.12]))
G = W.unit(np.array([-0.55, 0.05, 0.83]) - U * (np.array([-0.55, 0.05, 0.83]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def out(a):
    return G * math.cos(a) + S * math.sin(a)


def bell(a, t, r=0.0):
    """The inner cup, mouth down: t 0 at the top, 1 at the notched lip."""
    k = float(np.interp(t, [0, 0.07, 0.2, 0.4, 0.62, 0.85, 1], [90, 265, 405, 468, 486, 510, 565])) + r
    return out(a) * k * (1 + 0.028 * math.cos(3 * a)) + U * (610 - 1000 * t - 100 * max(0, t - 0.8) * (1 + 2.0 * abs(math.cos(1.5 * a))))


def petal(k, u, v):
    """One of the three outer petals: a deep spoon, sprung outward from the top."""
    a = k * math.tau / 3 + 0.52
    o, x = out(a), np.cross(U, out(a))
    wide = 315 * math.sin(math.pi * min(1, 0.10 + 0.86 * v)) ** 0.72
    away = 120 + 610 * math.sin(math.pi / 2 * min(1, 1.18 * v)) ** 1.1 + 60 * v
    down = 640 - 1210 * v ** 1.25
    cup = -150 * u * u * (0.4 + 0.6 * v)
    return o * (away + cup) + U * (down - 30 * u * u) + x * u * wide


def build(w):
    green, shade, white = W.TEAMS
    n = 42
    an = [i * math.tau / n for i in range(n + 1)]
    ts = np.linspace(0, 1, 20)
    notch = lambda a: abs((3 * a / math.tau + 0.5) % 1 - 0.5) * 2    # 0 at the notch of each lobe

    def cut(i, j):
        a = (an[i] + an[i + 1]) / 2
        return j >= 16 and notch(a) < 0.30 * (j - 15) / 3.0 or (3 <= j <= 9 and i % 14 in (0, 1, 13) and abs(j - 6) < 3)

    def mark(i, j):                                             # a green horseshoe over every notch
        a = (an[i] + an[i + 1]) / 2
        d = math.hypot(notch(a) * 3.6, (j - 17.5) / 2.0)
        return green if 0.85 < d < 2.1 and j > 12 else shade if i % 7 == 3 else white
    w.part = "bell"
    T.sheet(w, bell, an, ts, mark, thick=12, skip=cut, fill=0.95)
    w.part = "petal"
    for k in range(3):
        us, vs = np.linspace(-1, 1, 14), np.linspace(0.02, 1, 25)
        T.sheet(w, lambda u, v, k=k: petal(k, u, v), us, vs, lambda i, j: shade if i in (0, 12) or (i == 6 and j < 18) else white, thick=15, fill=0.94)
    w.part = "anther"                                           # six gold tongues in the roof of it
    for k in range(6):
        a = (k + 0.5) * math.tau / 6
        f = lambda t: out(a) * (250 + 130 * t) + U * (520 - 170 * t)
        if np.linalg.norm(f(1)) > 440:
            w.rod([f(t) for t in np.linspace(0, 1, 5)], 34, 20, 52, green, taper=lambda t: 1.3 - 0.8 * t)
    w.part = "ovary"                                            # the green bead it all hangs from
    T.turned(w, U * 640, U, lambda v: (124 * math.sin(math.pi * (0.08 + 0.84 * v)) ** 0.7, 200 * v), 14, 7, green, thick=18)
    # the stalk: over the top and down behind to the bulb
    B = P(-60, -760, -690)
    ctrl = [P(0, 850, 0), P(0, 960, -110), P(-10, 930, -330), P(-20, 720, -610), P(-30, 330, -850), P(-40, -90, -900), P(-50, -470, -830), B]
    tt = np.linspace(0, 1, len(ctrl))
    fine = np.array([[np.interp(t, tt, [c[i] for c in ctrl]) for i in range(3)] for t in np.linspace(0, 1, 200)])
    ker = np.ones(25) / 25
    fine = np.stack([np.convolve(np.pad(fine[:, i], 12, mode="edge"), ker, mode="valid") for i in range(3)], 1)
    w.part = "stalk"
    T.stem(w, fine, lambda t: 30 + 40 * t, 9, 52, green, thick=16)
    w.part = "sheath"                                           # the hood that broke the ground for it
    c = fine[58]
    d = W.unit(fine[40] - fine[62])
    for z in (-1, 1):
        x = np.cross(d, S)
        f = lambda u, v, z=z: c + d * 330 * v - x * (46 + 70 * v) * (1 if x @ G < 0 else -1) + S * (z * 14 + z * u * 84 * math.sin(math.pi * (0.12 + 0.80 * v)))
        T.sheet(w, f, np.linspace(0, 1, 3), np.linspace(0, 1, 8), green, thick=12)
    # two long leaves, and its sisters still coming
    w.part = "blade"

    def strap(foot, go, L, wide, bend, k):
        x = np.cross(U, go)
        f = lambda u, v: foot + U * L * (v - 0.35 * bend * v * v) + go * L * bend * v ** 2.2 + x * u * wide * math.sin(math.pi * (0.16 + 0.80 * v)) ** 0.6 + go * 0.22 * wide * u * u
        g = lambda u, v: (lambda p: p * min(1, 1140 / np.linalg.norm(p)))(f(u, v))
        T.sheet(w, g, np.linspace(-1, 1, 5), np.linspace(0, 1, max(6, int(L / 62))), green, thick=14)
    strap(B + S * 150, W.unit(S * 0.9 - G * 0.3), 1000, 84, 0.42, 0)
    strap(B - S * 160 + G * 20, W.unit(-S * 0.95 - G * 0.1), 880, 84, 0.50, 1)
    bulbs = [(B, 170)]
    for k, (s, g, h, ripe) in enumerate(((520, -520, 640, 1), (-560, -470, 560, 1), (640, 130, 420, 0), (-690, 60, 480, 1), (470, 560, 330, 0), (-420, 610, 390, 1), (60, 760, 250, 0), (330, -790, 420, 0))):
        foot = P(s, -760, g)
        o = W.unit(P(s, 0, g))
        bulbs.append((foot, 78))
        at = lambda t: foot + U * h * t + o * 26 * math.sin(3 * t)
        w.part = "sister"
        w.rod([at(t) for t in np.linspace(0, 1, max(5, int(h / 46)))], 22, 22, 46, green, taper=lambda t: 1.3 - 0.5 * t)
        e = at(1)
        if ripe:                                                # nodding, half open
            hang = e + o * 62 + U * 6
            w.rod([e, e + o * 34 + U * 22, hang], 16, 16, 34, green)
            T.turned(w, hang - U * 50, U, lambda v: (28 * math.sin(math.pi * (0.1 + 0.8 * v)), 52 * v), 7, 3, green, thick=9)
            for q in range(3):
                for r in range(-1, 2):
                    b = q * math.tau / 3 + r * 0.42
                    oo = out(b)
                    d = W.unit(-U + oo * 0.55)
                    w.plate(hang - U * 56 + oo * 26 + d * 74, W.unit(oo + U * 0.55), d, (40, 12, 146 - 24 * abs(r)), white if r else shade)
        else:                                                   # a spear, still shut
            T.turned(w, e, U, lambda v: (34 * math.sin(math.pi * (0.16 + 0.82 * v)) ** 0.8, 170 * v), 8, 5, white, thick=10)
        for z in (-1, 1):
            strap(foot + np.cross(U, o) * z * 40, W.unit(np.cross(U, o) * z + o * 0.3), h * 0.85, 34, 0.35, k)
    # the snow: a drift, melted back round every stem, with the dark ground under it
    w.part = "snow"
    fan = [i * math.tau / 60 for i in range(61)]
    rs = np.linspace(60, 860, 15)
    top = lambda a, r: -752 + 40 * math.sin(3 * a + r / 170) + 24 * math.sin(7 * a - r / 90)

    def melted(i, j):
        a, r = (fan[i] + fan[i + 1]) / 2, (rs[j] + rs[j + 1]) / 2
        if j < 3 and i % 3:
            return True
        p = out(a) * r
        return any(np.linalg.norm(p - (b - U * (b @ U))) < 1.25 * q + 36 for b, q in bulbs)
    T.sheet(w, lambda a, r: out(a) * r + U * top(a, r), fan, rs, lambda i, j: shade if (i // 5 + j // 4) % 3 else white, thick=16, skip=melted)
    w.part = "bulb"
    for b, q in bulbs:
        if np.linalg.norm(b) + 0.9 * q < 1140:
            T.turned(w, b - U * q * 0.75, U, lambda v: (q * 0.62 * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.7, q * 0.9 * v), 12, 5, shade, thick=16)
        for e in range(9):
            o = T.round_about(U, e * math.tau / 9)
            f = lambda t: b - U * (q * 0.75 + 110 * t) + o * (q * 0.35 + 90 * t + 16 * math.sin(8 * t + e))
            if np.linalg.norm(f(1)) < 1160:
                w.rod([f(t) for t in np.linspace(0, 1, 4)], 11, 11, 42, shade)
    w.part = "flake"
    for i, d in enumerate(T.spread(26, 88, jitter=0.6)):        # a few big ones, coming down late
        c = d * (800 + 230 * math.sin(i * 1.9) ** 2)
        if c @ U < -420 or any(np.linalg.norm(c - np.array(s["pos"])) < 240 for s in SHOTS.values()):
            continue
        y, z = W.tangent_pair(W.unit(d + U * 0.6 * math.sin(i)))
        for q in range(6):
            o = y * math.cos(q * math.tau / 6) + z * math.sin(q * math.tau / 6)
            nn = np.cross(y, z)
            w.plate(c + o * 34, nn, o, (9, 7, 56), white)
            for e in (-1, 1):
                h = W.unit(o + np.cross(nn, o) * e * 0.9)
                w.plate(c + o * 40 + h * 16, nn, h, (7, 6, 24), shade)
    for i in range(24):
        a, r = i * W.GOLDEN, 250 + 560 * math.sqrt((i + 0.5) / 24)
        w.sow(out(a) * r + U * (top(a, r) + 14), U, W.BED)
    for d in T.spread(14, 89, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": (out(1.50) * 1130 + U * -60).tolist(), "target": (U * -10).tolist(), "fov": 110},
    "under": {"pos": (out(0.52 + math.pi / 3) * 760 + U * -620).tolist(), "target": (U * 60).tolist(), "fov": 104},
    "between": {"pos": (out(1.75) * 900 + U * -380).tolist(), "target": (out(2.2) * 200 + U * 130).tolist(), "fov": 104},
    "drift": {"pos": (out(-0.4) * 1010 + U * -430).tolist(), "target": (out(0.7) * 330 + U * -420).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Icebloom", "membrane": "Skimountain", "cytoplasm": ("Snowflake", "layers"), "sky": "Moonring"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Space"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Hummingbird", "Charge"), ("Beetle", "Space"))]
HIVES = []
