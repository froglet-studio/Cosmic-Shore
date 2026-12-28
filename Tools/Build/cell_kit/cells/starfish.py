"""A starfish that has got its arms round the core and is pulling, very gently, and will not get tired first.

It has about two thousand feet. It has no brain at all, so there is nobody to talk it out of this.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "starfish"
SEED = 463
NAME = "It Can Wait"
DESCRIPTION = "A starfish has all five arms round the core and hundreds of small feet on it, and is waiting for it to open. Fly between the arms and the core along the rows of feet, out over the knobbled back, and down among the mussels that are next."
PARTS = {"nucleus": "Lobstercatch", "membrane": "Krakenattack", "cytoplasm": ("Bubbles", "streams"), "sky": "Pleats"}
ORIGIN = {
    "maker": "a living starfish, two hours into its lunch",
    "today": "a creature that cannot eat a thing at once gives up on it",
    "needs": "a patient hunter: it climbs on to something shut, holds it, and is still there when it opens",
}
Y = W.unit(np.array([0.10, 0.98, 0.15]))
Z = W.unit(np.array([-0.93, 0.0, 0.36]) - Y * (np.array([-0.93, 0.0, 0.36]) @ Y))      # the open side
X = np.cross(Y, Z)
BACK, FOOT, SHELL = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def arm(k, t, u=0.0):
    """Arm `k`, `t` from the middle of the disc (behind the core) to the tip, `u` across it from -1 to 1."""
    a = 2 * math.pi * k / 5 + 0.16 + 0.22 * math.sin(2.4 * t + 1.7 * k) * t
    th = 0.10 + 2.02 * t
    r = 610 + 330 * math.sin(math.pi * min(1, t * 0.62)) ** 1.3 - 120 * max(0, t - 0.72)
    half = (250 * (1 - t) ** 0.62 + 34) * min(1, 0.30 + 2.2 * t)
    e = X * math.sin(a) + Y * math.cos(a)
    x = X * math.cos(a) - Y * math.sin(a)
    c = (-Z * math.cos(th) + e * math.sin(th)) * r
    return c + x * u * half - W.unit(c) * 0.24 * half * u * u


def star(w):
    rows = 30
    for k in range(5):
        for i in range(rows):
            t = 0.05 + 0.95 * (i + 0.5) / rows
            wide = np.linalg.norm(arm(k, t, 1) - arm(k, t, -1))
            m = max(2, int(round(wide / 47)))
            for q in range(m):
                u = ((q + 0.5) / m * 2 - 1) * 0.96
                p = arm(k, t, u)
                g = W.unit(arm(k, min(1, t + 0.01), u) - arm(k, t - 0.01, u))
                x = W.unit(arm(k, t, u + 0.05) - arm(k, t, u - 0.05))
                o = W.unit(np.cross(g, x))
                o = o if o @ p > 0 else -o
                p = p + o * 74 * (1 - t * 0.6) * math.sqrt(max(0.05, 1 - u * u))
                L = np.linalg.norm(arm(k, min(1, t + 0.5 / rows), u) - arm(k, t - 0.5 / rows, u))
                w.part = "back"
                w.plate(p, W.unit(o + x * u * 0.6), g, (wide / m * 0.90, 16, L * 0.90), BACK)
                if (i + q) % 2 == 0:                                        # knobs, in a net
                    w.part = "knob"
                    w.rod([p + o * e for e in (14, 32, 50)], 24, 24, 18, W.BLUE, normal=g, taper=lambda v: 1.2 - 0.6 * v)
        for h in (-1, 1):                                                   # the edge, one line of blunt plates from tip to disc
            w.part = "edge"
            line = [arm(k, t, h * 1.03) for t in np.linspace(0.16, 1, 60)]
            w.rod(W.resample(np.array(line), 38), 30, 40, 37, FOOT, normal=W.unit)
        for i in range(62):                                                 # the feet
            t = 0.08 + 0.90 * i / 61
            for j, u in enumerate((-0.42, -0.16, 0.16, 0.42)):
                if j in (0, 3) and i % 2:
                    continue
                p = arm(k, t, u)
                o = W.unit(p)
                wob = X * math.sin(i * 1.9 + j) + Y * math.cos(i * 2.3 + k)
                reach = min(np.linalg.norm(p) - 492, 210 if t < 0.8 else 110)
                if reach < 40:
                    continue
                w.part = "foot"
                P = [p - o * e + wob * 0.0011 * e * (reach - e) for e in np.linspace(12, reach, 5)]
                w.rod(P, 14, 13, reach / 4 * 0.93, FOOT, normal=wob, taper=lambda v: 1.15 - 0.4 * v)
                w.part = "sucker"
                w.plate(P[-1] - o * 5, -o, wob, (23, 11, 23), W.BLUE)
        w.part = "eye"
        p = arm(k, 1.0)
        g = W.unit(arm(k, 1.0) - arm(k, 0.97))
        for i, r in enumerate((20, 26, 14)):
            w.ring(p + g * (20 + 20 * i), g, r, 20, 16, (6, 8, 5)[i], SHELL)
        w.sow(arm(k, 0.5) * 1.13, W.unit(arm(k, 0.5)), W.CLIMB)


def mussels(w):
    """The ones that are next: shut tight, packed together, all with the narrow end down."""
    rm = D.Room(w)
    n = 0
    for i, d in enumerate(W.fibonacci(330)):
        if d @ Y > -0.42 + 0.10 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        u, v = W.tangent_pair(d)
        a = i * 2.4
        up = W.unit(-d + (u * math.cos(a) + v * math.sin(a)) * 0.42)
        side = W.unit(np.cross(up, u * math.sin(a) + v * math.cos(a)))
        big = 0.85 + 0.25 * math.sin(i * 1.7)
        c = d * 1128
        if not rm.free(c + up * 90 * big, 62, 4):
            continue
        out = np.cross(up, side)
        w.part = "mussel"
        for h in (-1, 1):
            for j in range(5):
                t = (j + 0.5) / 5
                wd = 96 * big * math.sin(math.pi * (0.14 + 0.74 * t)) ** 0.8
                p = c + up * 178 * big * t + out * h * 24 * big * math.sin(math.pi * (0.12 + 0.8 * t))
                w.plate(p, W.unit(out * h + up * 0.5 * (t - 0.5)), up, (wd, 13, 178 * big / 5 * 0.92), W.BLUE if j == 3 else SHELL)
        if n % 9 == 0:
            w.sow(c + up * 215 * big, up, W.CLIMB)
        rm.see()
        n += 1


def build(w):
    star(w)
    mussels(w)
    B.first(w, "eye", "sucker", "foot", "edge", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1150).tolist(), "target": at(0, 10, 0).tolist(), "fov": 108},
    "feet": {"pos": at(480, 330, 830).tolist(), "target": at(-120, -60, -60).tolist(), "fov": 96},
    "back": {"pos": at(520, 420, -960).tolist(), "target": at(0, 0, -200).tolist(), "fov": 108},
    "mussels": {"pos": at(-160, -480, 960).tolist(), "target": at(80, -760, 60).tolist(), "fov": 100},
}
FLORA = [
    {"species": "BrainCoral", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Starfish", "Space"), ("Scallop", "Charge"), ("Brittlestar", "Time"), ("Diadem", "Mass"))]
HIVES = []
