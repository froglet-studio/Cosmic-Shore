"""Giant hogweed, from below: every stem ends in a burst, and every spark of the burst is a burst.

A fluted pipe as thick as a house, a sheath at each joint, and at the top fifty struts thrown out from one point to hold a
flat roof of flowers. The wild carrots among them have finished: their struts have curled up and in until they closed into
a cage, and a cage is a room.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "umbels"
SEED = 613
NAME = "Hogweed"
DESCRIPTION = "Fluted stems that burst at the top into struts, and each strut into a burst of its own, holding up roofs of flowers. Some have curled shut into cages, so fly in between the ribs."
ORIGIN = {
    "maker": "living plants that grow taller than a house in one summer and are dead by the next",
    "today": "a plant's head is the same shape all its life",
    "needs": "a head that opens flat to flower and curls into a cage when its crystals are taken",
}
N = 17


def rays(n, wide):
    """n directions round +z, evenly over a cap: (angle, tilt)."""
    return [(i * 2.39996, wide * math.sqrt((i + 0.6) / n)) for i in range(n)]


def burst(w, c, g, L, n, wide, dom, tuft, k):
    """An open umbel: n struts, each with its own small umbel, all ending on one shallow dome."""
    x, y = W.tangent_pair(g)
    for i, (a, tilt) in enumerate(rays(n, wide)):
        o = x * math.cos(a + k) + y * math.sin(a + k)
        h = W.unit(g * math.cos(tilt) + o * math.sin(tilt))
        reach = L * (0.80 + 0.24 * (tilt / wide) ** 2)
        e = c + h * reach
        if np.linalg.norm(e) > 1128:
            continue
        w.part = "strut"
        w.rod([c + h * reach * t + g * 10 * math.sin(math.pi * t) for t in (0.10, 0.4, 0.7, 1)], 8.5, 8, 48, dom, normal=g, taper=lambda t: 1.3 - 0.55 * t)
        s = L * 0.185
        u, v = W.tangent_pair(h)
        w.part = "floret"
        for j in range(7):
            q = u * math.cos(j * math.tau / 6) + v * math.sin(j * math.tau / 6) if j < 6 else h * 0.01
            m = W.unit(q * 0.95 + h * 0.75)
            w.plate(e + m * s * 0.36, np.cross(m, np.cross(h, m) + 0.01 * u), m, (4.5, 4, s * 0.62), dom)
            f = e + m * s * 0.84
            w.plate(f, h, m, (s * 0.50, 6, s * 0.44), W.BLUE if (i + j + k) % 31 == 0 else tuft)


def cage(w, c, g, L, dom, tuft, k):
    """The same thing gone to seed: struts bowed out and in again, tips meeting over an empty middle."""
    x, y = W.tangent_pair(g)
    n = 15
    for i in range(n):
        a = i * math.tau / n + k
        o = x * math.cos(a) + y * math.sin(a)
        s = np.cross(g, o)
        rim = lambda t: c + o * L * 0.66 * math.sin(math.pi * min(0.93, t * 0.95)) ** 0.75 + g * L * 1.22 * t + s * L * 0.16 * math.sin(3 * t)
        w.part = "strut"
        w.rod([rim(t) for t in np.linspace(0.06, 0.93, 15)], 10, 8, L * 0.15, dom, normal=lambda p: p - (c + g * L * 0.6))
        e = rim(0.93)
        w.part = "seed"
        for j in range(5):
            m = W.unit(o * (0.55 * j - 0.7) + g * (1.0 - 0.1 * j))           # a fan off the end of its own rib
            w.plate(e + m * 30, s, m, (12, 5, 27), tuft)
    w.part = "strut"
    for z, f in ((0.34, 1.0), (0.66, 1.0)):                     # what holds the ribs apart
        r = L * 0.66 * math.sin(math.pi * z * 0.95) ** 0.75 - 9
        w.ring(c + g * L * 1.22 * z, g, r, 6, 6, 30, dom)


def build(w):
    feet = T.spread(N, 613, jitter=0.45)
    k = 0
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        tuft = T.after(dom, 1 + (i // 3) % 2)
        o = T.round_about(d, i * 2.4)
        s = np.cross(d, o)
        H = (470, 330, 405, 250)[i % 4]
        axis = lambda t: d * (T.FLOOR + 5 + H * t) + o * 40 * math.sin(1.8 * t + i) * t
        shut = i % 4 == 3
        w.part = "stem"
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 20)], lambda t: 25 - 9 * t, 8, 40, dom, thick=6, furrow=0.16)
        top, g = axis(1), W.unit(axis(1) - axis(0.93))
        if shut:
            cage(w, top, g, 270, dom, tuft, i)
        else:
            burst(w, top, W.unit(g + s * 0.16 * math.sin(i * 2.7)), 236 + 26 * math.sin(i * 1.9), 27, 1.18, dom, tuft, i)
        for j, t in enumerate((0.30, 0.56, 0.78)):              # joints: a sheath, and from two of them a side stem
            p = axis(t)
            a = T.round_about(d, j * 2.4 + i)
            w.part = "sheath"
            for z in range(5):
                h = T.round_about(d, j * 2.4 + i + (z - 2) * 0.42)
                w.plate(p + h * 32 + d * 22, W.unit(h - d * 0.25), W.unit(d + h * 0.35), (15, 5, 56 - 8 * abs(z - 2)), tuft)
            if j < 2 and H > 300:
                arm = [p + a * 170 * q + d * (120 * q * q + 24 * q) for q in np.linspace(0.12, 1, 8)]
                w.part = "stem"
                T.stem(w, arm, lambda q: 11 - 2 * q, 5, 34, dom, thick=5)
                h = W.unit(arm[-1] - arm[-2])
                if j == 0:
                    burst(w, arm[-1], h, 104, 11, 1.12, dom, tuft, k + 5)
                else:
                    cage(w, arm[-1], h, 104, dom, tuft, k)
            if j == 0:                                          # a leaf cut like a flame, low down on the other side
                h = -a
                w.part = "leaf"
                for z in range(1, 6):
                    c = p + h * 44 * z + d * (30 * math.sin(z * 0.6) - 5 * z)
                    w.plate(c - h * 20, d, h, (8, 6, 38), dom)
                    for q in (-1, 1):
                        m = W.unit(h * 0.75 + np.cross(d, h) * q)
                        for v in range(2):
                            w.plate(c + m * (22 + 34 * v), W.unit(d - h * 0.2), m, ((36 - 9 * v) * (1.15 - 0.11 * z), 4, 31), tuft)
            k += 1
        for z in range(3):
            b = T.ground(d, T.round_about(d, z * math.tau / 3 + i), 92, 2)
            w.sow(b, b, W.BED)
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, strut=W.TEAMS[0], stem=W.TEAMS[1], floret=W.TEAMS[1], seed=W.TEAMS[2], leaf=W.TEAMS[2], sheath=W.TEAMS[2])


FEET = T.spread(N, 613, jitter=0.45)
D0, D1 = FEET[4], FEET[3]
X0, Y0 = W.tangent_pair(D0)
X1, Y1 = W.tangent_pair(D1)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "below": {"pos": (D0 * 640 + X0 * 170).tolist(), "target": (D0 * 1060 - X0 * 20).tolist(), "fov": 94},
    "side": {"pos": (D0 * 850 + Y0 * 470).tolist(), "target": (D0 * 900).tolist(), "fov": 86},
    "cage": {"pos": (D1 * 850 + X1 * 330).tolist(), "target": (D1 * 840).tolist(), "fov": 84},
}
PARTS = {"nucleus": "Keepthemgoing", "membrane": "Airyinhere", "cytoplasm": ("Pappus", "even"), "sky": "Countingonit"}
FLORA = [
    {"species": "Foxglove", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "Allium", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Horsetail", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Mass"), ("Ladybird", "Time"), ("Lacewing", "Space"), ("Grasshopper", "Charge"), ("Swallow", "Time"), ("Hornet", "Charge"), ("Butterfly", "Space"))]
HIVES = [("Bee Hive", "Time")]
