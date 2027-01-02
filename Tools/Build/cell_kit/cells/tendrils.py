"""Climbing vines that have found each other: every pair of stems is joined by springs, and every spring turns both ways.

A tendril reaches out straight until its tip touches something and holds. Then it coils, and because both ends are now
held it cannot turn one way only: half of it winds left, half winds right, and in the middle is one straight place where
it changes its mind. The coils are wide enough to fly down, and the straight place is the way out.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "tendrils"
SEED = 457
NAME = "Tendrils"
DESCRIPTION = "Vines joined by giant springs, each wound left at one end and right at the other. Corkscrew down the middle of a coil and slip out where it changes its mind."
ORIGIN = {
    "maker": "living vines that reach blind, and coil when they are held at both ends",
    "today": "no plant in the game takes hold of another",
    "needs": "a tendril that grabs the nearest stem and winds tighter as it ages, pulling two plants together",
}
STEMS = T.spread(15, 107, jitter=0.3)
DOMS = T.share([1 + 0.002 * k for k in range(15)])


def line(k):
    """A stem winding up on nothing: a slow helix, as a bean goes up a pole that is not there."""
    d = STEMS[k]
    H = 660 - 40 * (k % 3)
    return lambda t: d * (T.FLOOR + 4 + H * t) + T.round_about(d, t * 7.5 + k) * (30 + 14 * t) * min(1, 5 * t)


def spring(w, a, b, R, turns, wide, dom, k):
    """A coil from a to b that reverses in the middle; its hands and its straight place are `R` thin."""
    g = W.unit(b - a)
    x, y = W.tangent_pair(g)
    L = np.linalg.norm(b - a)
    away = W.unit((a + b) / 2)
    pts = []
    for t in np.linspace(0, 1, 420):
        h = abs(2 * t - 1)                                      # 1 at the hands, 0 at the change
        ph = turns * math.tau * (1 - h) / 2
        ph = math.tau * turns / 2 - ph                          # winds down to the middle, then back
        r = R * min(1, (1 - h) * 4.5) ** 0.8 * min(1, h * 5 + 0.10)
        c = a + (b - a) * t + away * 0.10 * L * math.sin(math.pi * t)
        pts.append(c + (x * math.cos(ph + k) + y * math.sin(ph + k)) * r)
    mid = lambda p: a + g * np.dot(p - a, g) + away * 0.10 * L * math.sin(math.pi * np.clip(np.dot(p - a, g) / L, 0, 1))
    w.part = "coil"
    w.rod(pts, wide, wide * 0.62, 33, lambda i, n: W.BLUE if i % 17 == 8 else dom, normal=lambda p: W.unit(p - mid(p) + g * 1e-3), fill=0.93, taper=lambda t: 0.80 + 0.5 * abs(2 * t - 1))


def heart(w, c, g, up, S, dom, k):
    """A vine's leaf: three broad lobes on a stalk."""
    s = np.cross(up, g)
    w.part = "leaf"
    for i, (a, l) in enumerate(((0, 1.0), (1.15, 0.72), (-1.15, 0.72))):
        h = g * math.cos(a) + s * math.sin(a)
        f = np.cross(up, h)
        for q in (-1, 1):
            for j in range(3):
                x = S * 0.33 * l * (0.9, 1.0, 0.55)[j]
                w.plate(c + h * S * l * (0.20 + 0.29 * j) + f * q * x * 0.52, W.unit(up + f * q * 0.28), h + f * q * (0.16, -0.05, -0.42)[j], (x * 0.96, 4, S * l * 0.29), W.BLUE if (i + j + k) % 11 == 0 and q > 0 else dom)


def build(w):
    L = [line(k) for k in range(len(STEMS))]
    for k, d in enumerate(STEMS):
        dom = DOMS[k]
        w.part = "stem"
        path = [L[k](t) for t in np.linspace(0, 1, 70)]
        w.rod(path, 21, 21, 31, T.after(dom), normal=lambda p: W.unit(p - d * np.dot(p, d) + d * 1e-3), fill=0.95, taper=lambda t: 1.25 - 0.75 * t)
        for i in range(11):                                     # a leaf at every joint, held away from the last
            t = 0.10 + 0.86 * i / 11
            o = T.round_about(d, t * 7.5 + k + (0.5 if i % 2 else -0.6))
            p = L[k](t)
            S = 88 - 42 * t
            g = W.unit(o + d * 0.25)
            w.part = "stalk"
            w.rod([p + g * 14, p + g * 34 + d * 6, p + g * 52], 6, 6, 20, dom, normal=d)
            heart(w, p + g * 54, W.unit(g - d * 0.35), W.unit(d + g * 0.35), S, dom, k + i)
            if i % 3 == 1:
                w.sow(p + g * 54 + d * 14, d, W.LEDGE)
        for i in range(4):                                      # feelers that have found nothing yet, tips curled
            t = 0.55 + 0.42 * i / 3
            o = T.round_about(d, t * 7.5 + k + 2.6 + i)
            q = np.cross(d, o)
            p = L[k](t)
            pts = [p + o * (12 + 84 * s) + d * 40 * s * s for s in np.linspace(0, 1, 6)]
            c = pts[-1] + d * 24
            pts += [c + (o * math.sin(a) - d * math.cos(a)) * 24 * (1 - a / 11) + q * a * 3 for a in np.linspace(0.4, 8.5, 18)]
            w.part = "feeler"
            w.rod(pts, 6.5, 5, 19, dom, normal=q, taper=lambda s: 1.25 - 0.75 * s)
        for i in range(4):
            b = T.ground(d, T.round_about(d, i * math.tau / 4 + k), 96, 2)
            w.sow(b, b, W.BED)
    done = set()
    count = 0
    for k in range(len(STEMS)):                                 # each stem takes hold of its nearest neighbours
        for j in np.argsort(-(STEMS @ STEMS[k]))[1:4]:
            j = int(j)
            if (min(j, k), max(j, k)) in done:
                continue
            done.add((min(j, k), max(j, k)))
            t0, t1 = 0.22 + 0.62 * ((count * 0.618) % 1), 0.22 + 0.62 * ((count * 0.618 + 0.30) % 1)
            a, b = L[k](t0), L[j](t1)
            if np.linalg.norm((a + b) / 2) < 520:
                a, b = L[k](0.62), L[j](0.7)
            g = W.unit(b - a)
            D = np.linalg.norm(b - a)
            R = 62 if count % 3 else 46
            spring(w, a + g * 16, b - g * 16, R, 2 * max(2, round(D / 118)), 15, W.TEAMS[count % 3], k)
            count += 1


def pair(k):
    j = int(np.argsort(-(STEMS @ STEMS[k]))[1])
    return W.unit(STEMS[k] + STEMS[j]), W.unit(STEMS[j] - STEMS[k])


D0, G0 = pair(0)
S0 = np.cross(D0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "spring": {"pos": (D0 * 800 + S0 * 330).tolist(), "target": (D0 * 740).tolist(), "fov": 90},
    "stem": {"pos": (STEMS[0] * 700 - G0 * 240 + S0 * 60).tolist(), "target": (STEMS[0] * 760).tolist(), "fov": 88},
    "over": {"pos": (D0 * 1130 - G0 * 200).tolist(), "target": (D0 * 660 + G0 * 40).tolist(), "fov": 88},
}
PARTS = {"nucleus": "Sloth", "membrane": "Nothingtowear", "cytoplasm": ("Helix", "even"), "sky": "Somebodywillbethere"}
FLORA = [
    {"species": "JugVine", "element": "Time", "count": 10, "cap": 15, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Protea", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Foxglove", "element": "Charge", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Charge"), ("Gecko", "Time"), ("LeafInsect", "Mass"), ("TreeFrog", "Space"), ("Hornet", "Charge"), ("Butterfly", "Time"))]
HIVES = [("Bee Hive", "Time")]
