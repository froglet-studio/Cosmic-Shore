"""A black heron making its own shade: wings thrown forward into an umbrella with the core underneath.

The whole cell is the inside of that umbrella. Quills run from the crown to a rim of loose feathers, the neck comes over the top and
down one side, and the bill waits a hand above the water, where the small fish have come in out of the glare.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "blackheron"
SEED = 241
NAME = "The Shade"
DESCRIPTION = "A heron holds its wings over the core like an umbrella, and small fish gather in the dark beneath. Fly up inside along the quills, slip out between the feathers of the rim, and come back round its two thin legs."
PARTS = {"nucleus": "Twostepsback", "membrane": "Iusuallycutitup", "cytoplasm": ("Tadpole", "layers"), "sky": "Couldifitried"}
ORIGIN = {
    "maker": "a living heron standing in living shallows at noon",
    "today": "every part of a cell is as bright as every other",
    "needs": "shade: a dark place that a creature makes with its own body, which others come into for safety and should not",
}
Y = W.unit(np.array([0.16, 0.98, -0.10]))
Z = W.unit(np.array([0.30, 0.0, 0.95]) - Y * (np.array([0.30, 0.0, 0.95]) @ Y))      # the way it faces
X = np.cross(Y, Z)
WING, LINING, BRIGHT = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=470.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def dome(q, a, r):
    """q down from the crown, a round from the front."""
    return (Y * math.cos(q) + (Z * math.cos(a) + X * math.sin(a)) * math.sin(q)) * r


def umbrella(w):
    N = 44
    for k in range(N):                                   # the long quills, each a feather with its two vanes
        a = (k + 0.5) / N * math.tau
        end = 1.62 + 0.10 * math.sin(3 * a) + (0.09 if k % 2 else -0.05) - 0.12 * math.cos(a)
        r = 905 + (24 if k % 2 else 0)
        f = lambda t: dome(0.40 + (end - 0.40) * t, a + 0.10 * math.sin(2.2 * t), r + 60 * t ** 3)
        steps = 21
        P = [f(t) for t in np.linspace(0, 1, steps)]
        w.part = "quill"
        w.rod([p * 0.985 for p in P], 15, 15, 56, W.BLUE, normal=W.unit, taper=lambda t: 1.3 - 0.8 * t)
        for i in range(1, steps):
            t = i / (steps - 1)
            z = W.unit(P[i] - P[i - 1])
            o = W.unit(P[i])
            s = np.cross(z, o)
            q = 0.40 + (end - 0.40) * t
            half = min(68.0, math.sin(q) * 905 * math.pi / N * (1.02 if t < 0.72 else 1.02 - 1.5 * (t - 0.72)))
            w.part = "vane"
            for m in (-1, 1):
                g = W.unit(s * m + z * 0.32)
                w.plate(P[i] + g * half * 0.56 + o * half * 0.10, W.unit(o + s * m * 0.25), g, (np.linalg.norm(P[i] - P[i - 1]) * 0.93, 7, half * 1.12),
                        LINING if t > 0.86 else WING)
    for tier, (n, q0, q1, r) in enumerate(((30, 0.26, 0.92, 975), (24, 0.12, 0.62, 1020), (16, 0.0, 0.36, 1060))):
        w.part = "covert"                                # the shorter feathers over the top, tier on tier
        for k in range(n):
            a = (k + 0.5 * (tier % 2)) / n * math.tau
            P = [dome(q0 + 0.06 + (q1 - q0) * t, a, r - 40 * t * t) for t in np.linspace(0, 1, 9)]
            w.rod(P, min(96.0, math.sin(q1) * r * math.tau / n * 0.86), 12, 62, LINING if k % 2 and tier == 1 else WING, normal=W.unit, taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * (0.10 + 0.72 * t)))


def bird(w):
    def over(e, side, r):
        d = Y * math.sin(e) + Z * math.cos(e)
        return W.unit(d + X * side) * r
    w.part = "neck"                                      # over the top inside the dome, down the front on one side
    P = B.path([over(2.5, 0.0, 800), over(1.9, 0.30, 830), over(1.35, 0.55, 800), over(0.86, 0.62, 760), over(0.50, 0.50, 720)], 60)
    neck = B.Body(P, [(0, 104), (0.4, 62), (0.8, 54), (1, 66)])
    B.tufts(w, neck, 24, 34, lambda s, f, i, k: LINING if abs(f) > 2.3 else WING, along=1, out=0.14, thick=11, seed=1)
    hc = P(1.0)
    look = W.unit(over(-0.16, 0.36, 690) - hc)
    o = W.unit(hc - look * (hc @ look))
    head = B.Body(lambda s: hc + look * (-60 + 250 * s), [(0, 62), (0.35, 116), (0.75, 92), (1, 46)], [(0, 54), (0.35, 98), (0.75, 78), (1, 38)], back=o)
    w.part = "head"
    head.lay(w, 8, 34, WING, thick=12, stagger=0.5, fill=0.9)
    side = np.cross(look, o)
    tip = head.path(1.0)
    w.part = "bill"
    for m in (-1, 1):
        w.rod([hold(tip + look * 520 * t + o * m * (20 - 16 * t)) for t in np.linspace(0, 1, 11)], 62, 30, 42, BRIGHT, normal=o, taper=lambda t: 1.15 - 0.85 * t)
        w.part = "eye"
        p, n = head.at(0.52, m * 1.25, 8), head.out(0.52, m * 1.25)
        w.ring(p + n * 14, n, 15, 28, 16, 7, W.BLUE, face="axis")
        w.ring(p + n * 5, n, 48, 32, 18, 13, BRIGHT, face="axis")
        w.part = "bill"
    w.part = "crest"
    for k in range(7):
        g = W.unit(o * 0.7 - look * 0.8 + side * (k - 3) * 0.16)
        w.rod([hold(head.at(0.25, 0, 0) + g * 230 * t - look * 60 * t * t, 470, 880) for t in np.linspace(0, 1, 5)], 17, 9, 44, LINING, normal=side, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):                                    # legs, behind the core, with bright feet
        hip, knee, foot = at(m * 130, 420, -790), at(m * 230, -160, -900), at(m * 210, -960, -480)
        w.part = "leg"
        B.Body(B.path([hip, (hip + knee) / 2 - Z * 30, knee], 20), [(0, 80), (0.4, 52), (1, 42)]).lay(w, 11, 30, WING, thick=11, stagger=0.5)
        B.Body(B.path([knee, (knee + foot) / 2 - Z * 40, foot], 20), 38).lay(w, 16, 27, lambda s, f, i, k: BRIGHT if s > 0.86 else BRIGHT if i % 4 == 0 else WING, thick=11, stagger=0.5)
        w.part = "toe"
        for a in (-0.55, 0.0, 0.55, math.pi):
            g = W.unit(Z * math.cos(a) + X * math.sin(a))
            w.rod([hold(foot + g * (250 if a != math.pi else 150) * t - Y * 40, hi=1120) for t in np.linspace(0, 1, 6)], 38, 26, 40, BRIGHT, normal=Y, taper=lambda t: 1.2 - 0.6 * t)


def shallows(w):
    """The water: broken rings spreading from the two legs over the wall below, and what lives in it."""
    rng = np.random.default_rng(SEED)
    w.part = "ripple"
    feet = [W.unit(at(m * 210, -960, -480)) for m in (-1, 1)]
    for j, r in enumerate(range(170, 1150, 86)):
        for f in feet:
            u, v = W.tangent_pair(f)
            n = max(12, int(math.tau * r / 82))
            for k in range(n):
                a = (k + 0.5 * (j % 2)) / n * math.tau
                q = r / 1120
                d = f * math.cos(q) + (u * math.cos(a) + v * math.sin(a)) * math.sin(q)
                if d @ Y > -0.42 or math.acos(min(1, d @ feet[0])) * 1120 < r - 1 or math.acos(min(1, d @ feet[1])) * 1120 < r - 1 or math.sin(3 * a + j) > 0.72:
                    continue
                e = W.unit(np.cross(f, d))
                w.plate(d * 1122, d, e, (24, 14, 64), W.BLUE if j % 2 else BRIGHT)
    w.part = "minnow"
    for s in range(3):                                   # three small shoals turning in the shade
        c0 = 0.8 + 2.1 * s
        for k in range(60):
            t = k / 60
            a = c0 + 1.8 * t + 0.16 * math.sin(k * 2.4)
            q = 1.95 + 0.34 * math.sin(2.6 * t + s) + 0.15 * math.cos(k * 2.4)
            r = 690 + 130 * math.sin(k * 1.7) + 90 * t
            p = dome(q, a, r)
            if W.unit(p) @ W.unit(Z * 1120 - Y * 330 - X * 120) > 0.72:
                continue                                 # keep the way in to the bill and the core clear
            g = W.unit(dome(q + 0.01, a + 0.03, r) - p)
            o = W.unit(np.cross(g, W.unit(p)))
            w.plate(p, o, g, (24, 20, 54), BRIGHT)
            w.plate(p - g * 36, o, W.unit(W.unit(p) - g * (g @ W.unit(p))), (13, 6, 34), BRIGHT)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 500, 0.10):                  # reeds, out past the rim
        if n >= 40 or not -0.62 < d @ Y < -0.22 or d @ Z > 0.35:
            continue
        L = rng.uniform(360, 640)
        P = [hold(d * 1130 + Y * L * t + W.unit(d - Y * (d @ Y)) * 20 * t, hi=1150) for t in np.linspace(0, 1, 9)]
        if not all(rm.free(q, 26, 6) for q in P[1::2]):
            continue
        w.part = "reed"
        w.rod(P, 24, 11, 62, LINING, normal=W.unit, taper=lambda t: 1.2 - 0.7 * t)
        if n % 5 == 0:
            w.sow(P[2] - d * 40, -d, W.LEDGE)
        n += 1
        if n % 6 == 0:
            rm.see()


def build(w):
    umbrella(w)
    bird(w)
    shallows(w)
    B.first(w, "eye", "bill", "crest", "toe")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.WATER, 9, air=(560, 1050))
    B.plots(w, W.LEDGE, 6, air=(640, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1120 - Y * 330 - X * 120).tolist(), "target": (Y * 130).tolist(), "fov": 108},
    "side": {"pos": (X * 700 - Y * 330 + Z * 200).tolist(), "target": (Y * 110 - Z * 60).tolist(), "fov": 106},
    "head": {"pos": (X * 700 + Z * 420 - Y * 260).tolist(), "target": (Y * 400 + Z * 480).tolist(), "fov": 100},
    "under": {"pos": (-X * 420 - Y * 760 + Z * 260).tolist(), "target": (Y * 500).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Papyrus", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cattail", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Space"), ("Koi", "Charge"), ("WaterStrider", "Time"), ("Dragonfly", "Mass"))]
HIVES = []
