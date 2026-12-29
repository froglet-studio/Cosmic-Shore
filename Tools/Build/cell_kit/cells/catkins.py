"""Hazel in February: nothing on the tree but tassels, hundreds of them, let down all at once and swinging together.

A catkin is a string of small roofs, each sheltering its own dust, wound round a thread. These are wide enough inside to
fly. One wind goes round the world and they all lean with it, so the tassels stand in waves, and every wave has a lane.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "catkins"
SEED = 563
NAME = "Catkins"
DESCRIPTION = "Hazel boughs let down tassels as long as streets, all swinging in one slow wind. Slalom between the waves, or dive into an open end and ride a tassel to the top."
ORIGIN = {
    "maker": "living hazels that flower before they have a single leaf, and trust the wind",
    "today": "the wind in a cell moves motes, and nothing that is rooted",
    "needs": "tassels that swing in the wake of a vessel and smoke pollen, so a line stays marked for the next one through",
}
STOOLS = T.spread(9, 173, jitter=0.3)
WIND = W.unit(np.array([0.75, 0.15, 0.64]))
DOMS = T.share([1 + 0.002 * k for k in range(9)])


def gust(p):
    """How far the air here has pushed: a slow wave across the world."""
    d = W.unit(p)
    along = WIND - d * np.dot(WIND, d)
    return along * (0.42 + 0.34 * math.sin(p @ WIND / 135.0))


def tassel(w, a, L, R, dom, k):
    """Roof on roof in two spirals round nothing, narrowing at both ends, the lower end open."""
    d = W.unit(a)
    push = gust(a)
    p = lambda t: a - d * L * t * (1 - 0.10 * t) + push * L * 0.62 * t ** 1.6
    pts, tan, x, y = T.frames(W.resample([p(t) for t in np.linspace(0, 1, 30)], 31))
    m = len(pts) - 1
    n = 6
    w.part = "tassel"
    for j in range(m):
        t = j / m
        r = R * (0.55 + 0.45 * math.sin(math.pi * min(1, 0.12 + t * 1.05)) ** 0.7)
        for i in range(n):
            q = (i + 0.5 * (j % 2)) * math.tau / n + 0.22 * j
            o = x[j] * math.cos(q) + y[j] * math.sin(q)
            g = W.unit(tan[j] + o * 0.55)                       # each roof stands off at its lower edge
            w.plate(pts[j] + o * (r + 5) + g * 6, W.unit(o - g * np.dot(o, g)), g, (r * math.tau / n * 0.80, 5, 34), W.BLUE if (i * 5 + j * 3 + k) % 47 == 0 else dom)
    w.part = "stalk"
    w.rod([a + d * 34, a - d * 4], 8, 8, 20, dom, normal=T.round_about(d, 1.0))


def hazel(w, d, k, dom):
    """Many stems from one stool, arching out until they meet the neighbours'; tassels from every joint."""
    wood, late = T.after(dom), T.after(dom, 2)
    n = 5
    count = 0
    for i in range(n):
        o = T.round_about(d, i * math.tau / n + k)
        q = np.cross(d, o)
        H = 600 + 40 * math.sin(i * 2.2 + k)
        out = 400 + 60 * math.sin(i * 1.7 + k)
        p = lambda t: d * (T.FLOOR + 4 + H * math.sin(t * 1.50)) + o * (22 + out * t ** 1.7) + q * 26 * math.sin(4 * t + i)
        path = [p(t) for t in np.linspace(0, 1, 24)]
        path = [v if np.linalg.norm(v) < 1108 else W.unit(v) * 1108 for v in path]
        w.part = "stem"
        w.rod(path, 21, 19, 36, wood, normal=d, fill=0.94, taper=lambda t: 1.2 - 0.75 * t)
        for j, t in enumerate((0.50, 0.68, 0.84, 0.99)):
            c = p(t)
            if np.linalg.norm(c) > 1108:
                c = W.unit(c) * 1108
            g = q * (1 if j % 2 else -1)
            b = c + g * (84 + 24 * math.sin(j * 2 + i)) + W.unit(c) * 9
            w.part = "twig"
            w.rod([c + g * 8, (c + b) / 2 + d * 6, b], 8, 8, 30, wood, normal=d)
            L = min(np.linalg.norm(b) - 505, 270 + 160 * ((count * 0.618 + k * 0.3) % 1))
            if L > 110:
                tassel(w, b - W.unit(b) * 38, L, 29 + 6 * ((count * 0.38) % 1), dom, count)
            if (i + j) % 3 == 0:                                # the other flower: a bud with a tuft of red threads
                e = c - g * 26 + W.unit(c) * 16
                u = W.unit(e)
                w.part = "bud"
                for z in range(4):
                    h = T.round_about(u, z * math.tau / 4)
                    w.plate(e + h * 9, h, u, (15, 6, 27), wood)
                for z in range(7):
                    h = W.unit(T.round_about(u, z * math.tau / 7) * 0.8 + u)
                    w.plate(e + u * 14 + h * 17, T.round_about(u, z * math.tau / 7 + 1.57), h, (4.5, 4, 29), late)
            if j == 1:
                w.sow(c + W.unit(c) * 12, W.unit(c), W.LEDGE)
            count += 1
    w.part = "stool"
    for i in range(12):
        o = T.round_about(d, i * math.tau / 12 + k)
        w.plate(T.ground(d, o, 52, 20), W.unit(o + d * 0.7), W.unit(d - o * 0.6), (24, 9, 30), wood)
    for i in range(5):
        b = T.ground(d, T.round_about(d, i * math.tau / 5 + k + 0.6), 150, 2)
        w.sow(b, b, W.BED)


def build(w):
    for k, d in enumerate(STOOLS):
        hazel(w, d, k, DOMS[k])


D0 = W.unit(STOOLS[0] + STOOLS[int(np.argsort(-(STOOLS @ STOOLS[0]))[1])])
O0 = W.unit(WIND - D0 * np.dot(WIND, D0))
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "lane": {"pos": (W.unit(D0 - O0 * 0.5) * 700).tolist(), "target": (D0 * 790).tolist(), "fov": 92},
    "up": {"pos": (STOOLS[0] * 560 + O0 * 190).tolist(), "target": (STOOLS[0] * 940 + O0 * 210).tolist(), "fov": 94},
    "over": {"pos": (W.unit(D0 + O0 * 0.3) * 1150).tolist(), "target": (D0 * 700 - O0 * 60).tolist(), "fov": 86},
}
PARTS = {"nucleus": "Signhere", "membrane": "Itpicksupeverything", "cytoplasm": ("Wheredidiputit", "streams"), "sky": "Inthecurl"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.9},
    {"species": "Gentian", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "Haircap", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "Morel", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Time"), ("Swallow", "Space"), ("Ladybird", "Mass"), ("Lacewing", "Time"), ("Lacewing", "Charge"), ("WeaverBird", "Time"), ("Hornet", "Charge"))]
HIVES = [("Bee Hive", "Time")]
