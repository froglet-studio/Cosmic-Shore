"""Cream being whisked, from inside the whisk: wire loops round the core, going round, and the cream behind them standing up in folds and full of air.

Every wire that passes drags a little air in. Fat closes round each bubble, and when enough of them touch it stops being a liquid.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "softpeaks"
SEED = 1721
NAME = "Is That Stiff Enough"
DESCRIPTION = "Turn it upside down over your head, that is how you tell. Not yet. Not yet. It has been ten minutes and it is still milk, and your arm has started to belong to somebody else. Then between one turn and the next it changes its mind. The core is inside the whisk. Eight wires go round it, and everything that they go through has a bubble shut in it that was not there before, and the folds behind them have begun to stay where they are put. Go out between two wires and climb a peak. Stop there. One more minute and it is butter."
ORIGIN = {
    "maker": "a tired arm, and somebody else's birthday",
    "today": "it has just begun to hold its shape",
    "needs": "a stuff that turns from liquid to hill if you are rude to it for long enough",
}
WIRE, CREAM, AIR = W.TEAMS
AX = W.unit([0.42, 0.86, -0.28])                                             # up the handle
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
UP = np.array([0.0, 1.0, 0.0])


def whisk(w):
    """Eight loops: down one side, under the core and up the other, gathered at the top into a handle."""
    for k in range(8):
        a = math.pi * k / 8 + 0.1
        o = S * math.cos(a) + T * math.sin(a)
        r0 = 520 + 11 * k
        P = []
        for t in np.linspace(-1, 1, 90):
            b = abs(t)
            if b < 0.60:                                                     # the round end
                f = t / 0.60 * 1.72
                P.append(o * r0 * math.sin(f) - AX * r0 * math.cos(f))
            else:                                                            # drawn in to the handle
                q = (b - 0.60) / 0.40
                r = r0 * (0.989 * (1 - q) ** 2 + 2 * 0.72 * q * (1 - q)) + 58 * q * q
                P.append(o * math.copysign(r, t) + AX * (r0 * 0.149 + 760 * q ** 0.92))
        w.part = "wire"
        w.rod(P, 30, 18, 58, W.BLUE if k % 4 == 3 else WIRE, normal=np.cross(AX, o))
    for i in range(7):
        w.part = "handle"
        c = AX * (900 + 32 * i)
        if np.linalg.norm(c) < 1105:
            w.ring(c, AX, 92, 22, 29, 12, WIRE if i % 3 else W.BLUE)


def cream(w):
    """The bowl of it: a skin that has been pulled round by the wires into spiral folds, with peaks where a wire has just left."""
    rows, cols = 17, 96
    def top(r, a):
        fold = math.sin(5 * (a + 1.9 * (r - 520) / 480))
        return -430 - 150 * math.cos((r - 480) / 210) * 0.4 + 105 * (max(0.0, fold) ** 1.5) + 150 * max(0.0, (r - 760) / 260) ** 1.3
    down = W.unit(-UP * 0.75 - AX * 0.25)
    e1 = W.unit(np.cross(down, [0.0, 0.0, 1.0]))
    e2 = np.cross(down, e1)
    def pt(r, a):
        return (e1 * math.cos(a) + e2 * math.sin(a)) * r - down * top(r, a)
    for i in range(rows):
        r = 60 + 57 * i
        m = max(6, int(math.tau * r / 72))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = pt(r, a)
            if not 470 < np.linalg.norm(p) < 1120:
                continue
            gr = W.unit(pt(r + 8, a) - pt(r - 8, a))
            ga = W.unit(pt(r, a + 0.01) - pt(r, a - 0.01))
            fold = math.sin(5 * (a + 1.9 * (r - 520) / 480))
            w.part = "cream"
            w.plate(p, W.unit(np.cross(gr, ga)), ga, (58, 9, math.tau * r / m * 0.95), W.BLUE if fold > 0.93 else CREAM)
    for k in range(11):                                                      # peaks that have flopped over at the top
        a = math.tau * k / 11 + 0.3
        r = 640 + 210 * (k * 4 % 5) / 4
        c = pt(r, a)
        tip = -down * (190 + 60 * (k % 3)) + (e1 * -math.sin(a) + e2 * math.cos(a)) * 120
        side = e1 * -math.sin(a) + e2 * math.cos(a)
        P = [c + tip * 1.25 * t - side * 60 * math.sin(math.pi * t) + down * 90 * max(0, t - 0.75) * 3 for t in np.linspace(0, 1, 9)]
        for i in range(8):
            x = (P[i] + P[i + 1]) / 2
            if np.linalg.norm(x) < 1100:
                w.part = "peak"
                w.ring(x, W.unit(P[i + 1] - P[i]), 78 * (1 - i / 8) ** 0.8 + 9, 15, 34, max(5, 14 - i), W.BLUE if i == 4 else CREAM)


def bubbles(w):
    """The air going in: crowds of small open balls behind each wire, and a few big ones that will not last."""
    rng = np.random.default_rng(SEED)
    put = []
    for d in W.fibonacci(420):
        r = rng.uniform(610, 960)
        p = d * r
        lift = float(p @ UP)
        if lift > 130 - 0.3 * (r - 600) or rng.random() < 0.45:
            continue
        R = rng.choice([30, 38, 52, 78], p=[0.35, 0.35, 0.2, 0.1])
        if any(np.linalg.norm(p - q) < R + s + 16 for q, s in put):
            continue
        put.append((p, R))
        n = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(n)
        for ax in ((n, u) if R < 45 else (n, u, v)):
            w.part = "bubble"
            w.ring(p, ax, R, 9, 14, max(7, int(R / 5)), W.BLUE if len(put) % 5 == 0 else AIR)


def drips(w):
    """Splashes on their way to the wall, the cat and the ceiling."""
    rng = np.random.default_rng(SEED + 2)
    e = setting.Empty(w, UP, 300)
    for k, p in enumerate(e.places(40, 30, 80, low=560)):
        o = W.unit(p)
        g = W.unit(o + np.cross(AX, o) * 0.9)
        w.part = "drip"
        w.plate(p, W.tangent_pair(g)[0], g, (34, 26, 54), CREAM)
        w.plate(p - g * 48, W.tangent_pair(g)[0], g, (17, 14, 34), W.BLUE)


def build(w):
    whisk(w)
    cream(w)
    bubbles(w)
    drips(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wire", "handle", "bubble", "peak", "cream", "drip")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-260, 330, 1070], [40, -10, 0], 114),
    "peaks": eye([780, -120, 760], [0, -330, 0], 106),
    "above": eye([-420, 1030, 180], [0, -100, 0], 110, (0, 0, -1)),
    "bubbles": eye([-960, 150, 420], [-100, -260, 0], 106),
}
PARTS = {"nucleus": "Boiledegg", "membrane": "Mudflat", "cytoplasm": ("Spoon", "streams"), "sky": "Bounceandagain"}
FLORA = [
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Snowdrop", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Mass", 2), ("Angelfish", "Space", 3), ("Polliwog", "Time", 4), ("Ladybird", "Charge", 4))]
HIVES = []
