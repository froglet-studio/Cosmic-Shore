"""A bath bomb a few seconds after it went in: the core is what is left of it, and it is coming apart in crumbs, bubbles and long turning ribbons of colour.

Acid and soda, pressed together dry. They have sat side by side for months and only needed somebody to run a bath.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "fizzesaway"
SEED = 1783
NAME = "Do Not Come In"
DESCRIPTION = "The door is locked. There is a towel along the bottom of it. The phone is in another room, in a drawer, under a jumper. It was in the bathroom cabinet for a year, too nice to use, and tonight somebody said right, and dropped it in. The core is what is left. It spins, because it is fizzing harder on one side, and it throws off ribbons as it goes, and the ribbons keep on turning after it has gone past. Go round with the colour, up through the bubbles to the top, and lie there. Nobody needs anything. Whatever it is, it can wait until you go wrinkly."
ORIGIN = {
    "maker": "an aunt, last Christmas",
    "today": "it is about half the size that it was",
    "needs": "a core that is giving itself away, and enjoys it",
}
RIBBON, GLOW, CRUMB = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
AX = W.unit([0.30, 0.90, 0.32])
U, V = W.tangent_pair(AX)


def at(a, r, h=0.0):
    return (U * math.cos(a) + V * math.sin(a)) * r + AX * h


def ok(p, lo=452, hi=1125):
    return lo < np.linalg.norm(p) < hi


def ribbons(w):
    """Six wide ribbons of dye, thrown off by the turning, in two colours that lie one inside the other and never quite mix."""
    for k in range(6):
        dom = RIBBON if k % 2 else GLOW
        P, N = [], []
        for t in np.linspace(0, 1, 110):
            a = math.tau * k / 6 - 4.6 * t ** 0.72
            r = 470 + 520 * t ** 0.95
            h = 190 * math.sin(3.2 * t + 1.1 * k) * t ** 0.7
            P.append(at(a, r, h))
            N.append(W.unit(at(a, math.cos(2.6 * t + k), math.sin(2.6 * t + k))))
        P = np.array(P)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        n = int(s[-1] / 62)
        for i in range(n):
            q = (i + 0.5) / n
            j = min(108, int(np.searchsorted(s, q * s[-1])) - 1)
            j = max(j, 0)
            g = W.unit(P[j + 1] - P[j])
            nn = W.unit(N[j] - g * float(N[j] @ g))
            b = np.cross(g, nn)
            f = (q * s[-1] - s[j]) / max(1e-6, s[j + 1] - s[j])
            c = P[j] + (P[j + 1] - P[j]) * f
            wide = 5 if 0.12 < q < 0.80 else 3
            for e in range(wide):
                x = (e - (wide - 1) / 2) * 56
                p = c + b * x - nn * 0.0022 * x * x
                if ok(p):
                    w.part = "ribbon"
                    w.plate(p, W.unit(nn + b * 0.004 * x), g, (52, 12, 58), W.BLUE if e == wide - 1 or (e == 0 and i % 2) else dom)


def crumbs(w):
    """The crust breaking off: chunks near the core that get smaller as they go out along the turn."""
    rng = np.random.default_rng(SEED)
    for k in range(230):
        t = rng.random() ** 1.7
        a, r = rng.uniform(0, math.tau), 480 + 480 * t
        h = rng.normal() * (170 + 180 * t)
        p = at(a, r, h)
        if not ok(p, 475):
            continue
        s = (46 - 30 * t) * rng.uniform(0.7, 1.3)
        n = W.unit(rng.normal(size=3))
        w.part = "crumb"
        w.plate(p, n, W.tangent_pair(n)[0], (s * 1.25, s, s * 1.4), CRUMB if k % 4 else W.BLUE)


def bubbles(w):
    """Bubbles in strings from the busy side, getting bigger as they rise, and the foam that they make at the top."""
    rng = np.random.default_rng(SEED + 1)
    for k in range(30):
        a = 0.6 + rng.normal() * 1.0
        x, z = 560 * math.cos(a) + rng.normal() * 110, 560 * math.sin(a) + rng.normal() * 110
        y = rng.uniform(-420, 50)
        for i in range(12):
            R = 11 + 3.6 * i
            y += 30 + 5.4 * R * 0.5
            p = np.array([x + 26 * math.sin(i * 1.1 + k), y, z + 26 * math.cos(i * 0.9 + k)])
            if ok(p, 475):
                w.part = "bubble"
                w.ring(p, W.unit([math.sin(k), 0.4, math.cos(k)]), R, 7, 10, max(6, int(R / 3.6)), W.BLUE if i % 3 else CRUMB)
    put = []
    for k in range(900):
        a, r = rng.uniform(0, math.tau), 760 * math.sqrt(rng.random())
        R = rng.uniform(34, 88)
        p = np.array([r * math.cos(a), 790 + 70 * math.cos(r / 260) + rng.normal() * 20, r * math.sin(a)])
        if not ok(p, 500, 1110 - R * 0.5) or any(np.linalg.norm(p - q) < 0.97 * (R + s) for q, s in put):
            continue
        put.append((p, R))
        for ax in (UP, W.unit([math.cos(k), 0.1, math.sin(k)])):
            w.part = "foam"
            w.ring(p, ax, R, 9, 14, max(8, int(R / 5)), W.BLUE if len(put) % 3 else GLOW)


def build(w):
    ribbons(w)
    crumbs(w)
    bubbles(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ribbon", "crumb", "foam", "bubble")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-560, -640, 740], [0, 120, 0], 108),
    "above": eye(-AX * 1130, UP * 0, 112, V),
    "ribbon": eye(at(0.4, 960, 260), at(1.5, 560, 0), 104),
    "under": eye([120, 560, 1010], [0, -20, 0], 112),
}
PARTS = {"nucleus": "Shattered", "membrane": "Zellige", "cytoplasm": ("Confetti", "streams"), "sky": "Drifters"}
FLORA = [
    {"species": "DesertRose", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Iris", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Whale", "Mass", 1), ("Seahorse", "Time", 3), ("Angelfish", "Space", 3), ("Glasscud", "Charge", 4))]
HIVES = []
