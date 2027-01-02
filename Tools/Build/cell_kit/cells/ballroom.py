"""A ballroom for a round world: ten chandeliers let down from the sky on chains, all lit, over a floor inlaid with a rose under each.

A chandelier is rings hung from rings. Every ring carries arms that swoop out and up to a candle, and chains of cut glass are slung from
each ring to the next, so the whole thing is a cage you can rise through from below.
"""
import math

import numpy as np

import land
import world as W

KEY = "ballroom"
SEED = 637
NAME = "The Ballroom"
DESCRIPTION = "Ten chandeliers hang lit over a polished floor, each let down from the sky on its own chain. Come up through the middle of one, circle its candles, and waltz off over the inlaid roses."
ORIGIN = {
    "maker": "lights that live in company, each hung from the one above so that all of them can be seen",
    "today": "glowing creatures light themselves and not a place (ECOSYSTEM 41.3)",
    "needs": "a colony that hangs from the wall and shines for others",
}
SPOTS = [W.unit(W.frame([0.1, 0.5, 0.85], [1, 0.2, 0]) @ d) for d in W.fibonacci(10)]
#        height over the lowest ring, radius, arms
TIERS = [(0, 150, 12), (105, 104, 9), (195, 62, 6)]


def chandelier(w, k, d):
    a, b = W.tangent_pair(d)
    team, trim, glass = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    low = (640, 720, 680)[k % 3]
    way = lambda e: a * math.cos(e) + b * math.sin(e)
    for j, (h, R, m) in enumerate(TIERS):
        w.part = "hoop"
        n = max(8, round(math.tau * R / 42))
        for i in range(n):
            o = way(math.tau * i / n)
            w.plate(d * (low + h) + o * R, o, np.cross(d, o), (20, 8, 2 * R * math.tan(math.pi / n) * 0.90), team)
        for i in range(m):
            o = way(math.tau * (i + 0.5) / m)
            w.part = "arm"                                       # out, down, and up to the candle
            pts = [d * (low + h - 30 * math.sin(math.pi * 0.9 * t) + 26 * t ** 3) + o * (R + 9 + 66 * t) for t in np.linspace(0, 1, 9)]
            w.rod(np.array(pts), 9, 7, 26, team, normal=lambda c, o=o: np.cross(d, o))
            tip = d * (low + h + 18) + o * (R + 75)
            w.part = "candle"
            w.plate(tip + d * 2, d, o, (26, 5, 26), trim)
            w.plate(tip + d * 27, o, d, (11, 11, 40), W.BLUE)
            w.part = "flame"
            w.plate(tip + d * 63, o, d, (12, 12, 22), W.TEAMS[2])
            w.plate(tip + d * 81, o, d, (6, 6, 11), W.TEAMS[2])
            if j < 2:                                            # glass slung in a curve up to the next ring
                h2, R2, _m = TIERS[j + 1]
                w.part = "glass"
                q0, q1 = d * (low + h + 16) + o * (R - 9), d * (low + h2 - 14) + o * (R2 + 2)
                pts = [q0 + (q1 - q0) * t - (d + 0.6 * o) * 26 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]
                w.rod(np.array(pts), 9, 9, 17, glass, normal=lambda c, o=o: o, fill=0.70)
        w.part = "glass"
        if j == 0:                                               # a skirt of long drops under the lowest ring
            for i in range(24):
                o = way(math.tau * (i + 0.5) / 24)
                tall = 34 + 26 * abs(math.cos(2 * math.tau * (i + 0.5) / 24 * 1.5))
                w.plate(d * (low - 16 - tall / 2) + o * R, o, d, (12, 8, tall), glass if i % 2 else W.BLUE)
    w.part = "chain"                                             # to the sky, link through link
    top = low + TIERS[-1][0]
    for i in range(6):
        o = way(math.tau * i / 6)
        w.rod([d * (top + 14) + o * 58, d * (top + 88) + o * 12], 7, 7, 40, team)
    z, i = top + 104, 0
    while z < 1150:
        o = (a, b)[i % 2]
        for s in (-1, 1):
            w.plate(d * z + o * 11 * s, o, d, (9, 7, 26), trim)
        z += 31
        i += 1
    w.sow(d * (low - 10), -d, W.WATER)
    for i in (1, 6):
        o = way(math.tau * i / 12)
        w.sow(d * (low + 22) + o * 150, d, W.BASKET)


def floor(w):
    """Under each light an inlaid rose: petals of a colour in rings, cut off where the next rose begins."""
    w.part = "floor"
    for k, c in enumerate(SPOTS):
        a, b = W.tangent_pair(c)
        for j in range(12):
            g = 0.045 + 0.085 * j
            m = max(6, 12 * max(1, round(math.tau * 455 * math.sin(g) / 48 / 12))) if j else 6
            for i in range(m):
                e = math.tau * (i + 0.5) / m
                o = a * math.cos(e) + b * math.sin(e)
                d = c * math.cos(g) + o * math.sin(g)
                others = max(d @ s for q, s in enumerate(SPOTS) if q != k)
                if d @ c < others + 0.035:
                    continue
                edge = d @ c < others + 0.12
                petal = math.cos(6 * e) > 0.95 - 0.27 * j
                w.plate(d * 457, d, np.cross(d, o), (34, 5, math.tau * 455 * math.sin(g) / m * 0.93), W.TEAMS[(k + 2) % 3] if edge else W.TEAMS[k % 3] if petal and j < 8 else W.BLUE)
                if (5 * i + 3 * j + k) % 37 == 0:
                    w.sow(d * 461, d, (W.BED, W.LEDGE, W.CLIMB)[(i + j) % 3])


def dancers(w):
    """Couples going round under the lights, tall as houses: a skirt spun wide, a waist, a raised arm, and a partner in another colour."""
    w.part = "dancer"
    for k, c in enumerate(SPOTS):
        a, b = W.tangent_pair(c)
        for q in range(2):
            e = math.tau * (q / 2 + 0.13 * k)
            d = W.unit(c + 0.40 * (a * math.cos(e) + b * math.sin(e)))
            u, v = W.tangent_pair(d)
            team, other = W.TEAMS[(k + q + 1) % 3], W.TEAMS[(k + q + 2) % 3]
            at = lambda x, z: d * (462 + z) + u * x
            for j, (r, z) in enumerate(((58, 16), (46, 44), (32, 72), (18, 98))):
                m = (12, 10, 8, 6)[j]
                for i in range(m):
                    o = u * math.cos(math.tau * i / m + 0.25 * j) + v * math.sin(math.tau * i / m + 0.25 * j)
                    w.plate(at(0, z) + o * r, W.unit(o + 0.45 * d), d - 0.45 * o, (2 * r * math.tan(math.pi / m) * 0.90, 5, 28), W.BLUE if j == 1 else team)
            w.plate(at(0, 130), u, d, (22, 16, 30), team)
            w.plate(at(0, 162), u, d, (20, 20, 22), W.BLUE)
            for z, wide, tall in ((36, 20, 66), (102, 32, 56), (149, 40, 30)):
                w.plate(at(92, z), u, d, (wide, 20, tall), other)
            w.plate(at(92, 180), u, d, (20, 20, 22), W.BLUE)
            w.plate(at(46, 146) + v * 22, d, u, (8, 8, 62), other)
            w.rod([at(8, 146) - v * 18, at(46, 176) - v * 34, at(84, 158) - v * 18], 8, 8, 40, team)


def build(w):
    for k, d in enumerate(SPOTS):
        chandelier(w, k, d)
    dancers(w)
    floor(w)
    land.first(w, "candle", "flame", "hoop", "arm")


def by(k, x, y, z, tz, fov=86):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * z + a * x + b * y).tolist(), "target": (d * tz).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "beside": by(3, 380, 160, 700, 760, 82),
    "through": by(4, 20, 10, 560, 1000, 100),
    "floor": by(1, 330, -240, 640, 480, 88),
    "above": by(6, 200, 120, 1080, 700, 84),
}
PARTS = {"nucleus": "Linked", "membrane": "Lampions", "cytoplasm": ("Lamplight", "disc"), "sky": "Armsfolded"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.6},
    {"species": "Calla", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Swallow", "Time", 5), ("Crane", "Space", 4), ("Beetle", "Mass", 4), ("Hummingbird", "Charge", 4), ("Hare", "Mass", 4))]
HIVES = []
