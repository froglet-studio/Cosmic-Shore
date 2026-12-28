"""Amber on its first day: a wounded pine bleeding gold, and everything that was too slow.

The resin runs down the bark in ropes, hangs in drops, and falls. A gnat puts one foot in it. In forty million years this
will be a stone with a gnat in it; today it is a wood full of lanterns, each with someone inside.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "amber"
SEED = 659
NAME = "Amber"
DESCRIPTION = "A pine wood bleeding resin, hung with drops as big as houses, and in every drop something that was too slow. Slip through a drop's skin and round the wings of what it caught."
ORIGIN = {
    "maker": "wounded trees, and then nobody at all for forty million years",
    "today": "a creature that dies falls apart",
    "needs": "a drop that closes over a slow creature and keeps it whole, to be broken out by a pilot",
}
N = 8


def limb(w, pts, thick, dom):
    w.rod(pts, thick, thick, max(12, thick * 2.6), dom, fill=0.92, taper=lambda t: 1.15 - 0.4 * t)


def catch(w, c, up, S, kind, dom, k):
    """A fly, a spider, an ant or a beetle, held mid stride. `up` its back."""
    f = T.round_about(up, k * 1.9)
    s = np.cross(up, f)
    body = {"fly": ((0.42, 0.13), (0.12, 0.19), (-0.32, 0.17)), "ant": ((0.50, 0.14), (0.12, 0.10), (-0.38, 0.20)),
            "spider": ((0.16, 0.15), (-0.30, 0.25)), "beetle": ((0.46, 0.11), (0.22, 0.17), (-0.20, 0.25))}[kind]
    w.part = "body"
    for z, r in body:
        L = r * (2.7 if z < 0 else 2.0)
        T.stem(w, [c + f * S * (z + L * (t - 0.5)) for t in np.linspace(0, 1, 5)], lambda t, r=r: S * r * math.sin(math.pi * (0.12 + 0.76 * t)) ** 0.7, 6, S * L / 4.2, dom, thick=5, stagger=0.5, fill=0.92)
    w.part = "leg"
    n = 4 if kind == "spider" else 3
    for q in (-1, 1):
        for j in range(n):
            a = (j - (n - 1) / 2) * 0.62
            g = W.unit(s * q * math.cos(a) - f * math.sin(a) * 1.1)
            p = c + f * S * (0.10 - 0.09 * (j - 1)) + s * q * S * 0.13
            limb(w, [p, p + g * S * 0.34 + up * S * 0.20, p + g * S * 0.66 - up * S * 0.10, p + g * S * 0.80 - up * S * 0.24], 5.5, dom)
    if kind in ("fly", "beetle"):
        w.part = "wing"
        for q in (-1, 1):
            g = W.unit(s * q * 0.80 - f * 0.62 + up * 0.35)
            for v in range(3):
                h = W.unit(g + f * 0.30 * (v - 1))
                for u in range(2):
                    w.plate(c + f * S * 0.08 + up * S * 0.17 + s * q * S * 0.08 + h * S * (0.38 + 0.38 * u), W.unit(up - s * q * 0.4), h, (S * (0.10 + 0.05 * u), 3, S * 0.36), W.BLUE if u and v == 1 else dom)
    if kind == "ant":
        w.part = "leg"
        for q in (-1, 1):
            p = c + f * S * 0.62 + s * q * S * 0.07
            limb(w, [p, p + f * S * 0.16 + s * q * S * 0.18 + up * S * 0.12, p + f * S * 0.44 + s * q * S * 0.22], 4.5, dom)


def drop(w, c, d, R, dom, k, neck=0.0):
    """The skin of a drop hanging down d-ward: hoops and lines, widest low, drawn to a neck above. Open enough to enter."""
    H = R * (2.15 + neck)
    x, y = W.tangent_pair(d)
    prof = lambda t: R * (math.sin(math.pi * min(1, t * 1.18 + 0.015)) ** 0.72 if t < 0.42 else (0.075 + 0.925 * max(0.0, math.cos((t - 0.42) / 0.58 * math.pi / 2)) ** 1.35))
    at = lambda t, a: c + d * H * (t - 0.42) + (x * math.cos(a) + y * math.sin(a)) * prof(t)
    n = 12
    rows = 10
    w.part = "drop"
    for i in range(n):                                          # flow lines, twisted a little, two in five left out low down
        tw = lambda t, i=i: i * math.tau / n + k + 0.5 * t
        for r in range(rows):
            t0, t1 = r / rows, (r + 1) / rows
            if i % 6 in (2, 3) and 2 <= r <= 5:
                continue                                        # the way in
            p, q = at(t0, tw(t0)), at(t1, tw(t1))
            m = (p + q) / 2
            o = W.unit(m - c - d * ((m - c) @ d) + 1e-3 * x)
            w.plate(m, o, q - p, (max(5, min(11, prof((t0 + t1) / 2) * 0.12)), 5, np.linalg.norm(q - p) * 0.94), dom)
    for t in (0.10, 0.27, 0.52, 0.68):
        m = 16
        for i in range(m):
            p, q = at(t, i * math.tau / m), at(t, (i + 1) * math.tau / m)
            w.plate((p + q) / 2 * 1.0 + (W.unit((p + q) / 2 - (c + d * H * (t - 0.42)))) * 7, (p + q) / 2 - (c + d * H * (t - 0.42)), q - p, (6, 4, np.linalg.norm(q - p) * 0.88), dom)
    w.part = "shine"                                            # one long highlight, the same side on all of them
    for z in range(3):
        w.plate(at(0.22 + 0.10 * z, k + 0.2) + (at(0.3, k + 0.2) - at(0.3, k + 0.2 + math.pi)) * 0.035, at(0.3, k + 0.2) - at(0.3, k + 0.2 + math.pi), d, (12 - 2 * z, 4, R * 0.24), W.BLUE)
    return at(1.0, 0)


KINDS = ("fly", "spider", "ant", "beetle")


def build(w):
    feet = T.spread(N, 659, jitter=0.35)
    k = 0
    for i, d in enumerate(feet):
        bark = W.TEAMS[i % 3]
        gold = T.after(bark, 1)
        x, y = W.tangent_pair(d)
        o = T.round_about(d, i * 1.7)
        axis = lambda h: d * (T.FLOOR + h) + o * 30 * math.sin(h * 0.005 + i)
        rad = lambda h: 52 - 0.022 * h + 34 * math.exp(-h / 60)
        w.part = "drops"
        for j in range(4):                                      # drops let down from the boughs
            h = (300, 440, 585, 640)[j]
            a = j * 2.2 + i * 1.3
            g = x * math.cos(a) + y * math.sin(a)
            L = (225, 200, 180, 235)[j]
            R = (98, 84, 68, 78)[j] + 7 * math.sin(k * 2.7)
            p, e = axis(h) + g * 44, axis(h + 46) + g * L
            c = e - d * (R * 1.62)
            up = W.unit(e)
            catch(w, c + up * R * 0.12, W.unit(up + g * 0.5 * math.sin(k)), R * 0.98, KINDS[k % 4], T.after(gold, 1 + k % 2), k)
            top = drop(w, c, up, R, gold, k)
            w.part = "bough"
            T.stem(w, [p + (e - p) * t + d * 30 * math.sin(math.pi * t) for t in np.linspace(0, 1.12, 9)], lambda t: 15 - 7 * t, 5, 30, bark, thick=6, stagger=0.5)
            w.part = "needle"
            for z in range(3):                                  # tufts at the end of the bough
                b = e + g * (22 + 10 * z) + up * 14 * z
                for v in range(9):
                    n = W.unit(T.round_about(g, v * 2.4 + z) * 0.9 + g * 0.5)
                    if np.linalg.norm(b + n * 62) < 1165:
                        w.plate(b + n * 34, np.cross(n, d), n, (4.5, 4, 52), bark)
            k += 1
        w.part = "bark"
        T.stem(w, [axis(h) for h in np.linspace(4, 700, 28)], lambda t: rad(700 * t), 9, 40, bark, thick=10, stagger=0.5, furrow=0.14)
        for j in range(5):                                      # runs of resin down the trunk, each from a wound, beaded
            a = j * 2.6 + i
            top, low = 655 - 62 * j, 60 + 70 * ((j * 2) % 5)
            w.part = "run"
            hs = np.arange(top, low, -26.0)
            for z, h in enumerate(hs):
                b = a + 0.10 * math.sin(h * 0.02 + j)
                g = x * math.cos(b) + y * math.sin(b)
                q = 8 + 5 * math.sin(z * 0.9 + j) ** 2 + 8 * (z == len(hs) - 1)
                w.plate(axis(h) + g * (rad(h) + 7 + q * 0.5), g, d, (q * 1.9, q, 25), gold)
        w.part = "pool"
        for z in range(26):                                     # and a puddle at the foot, where the slowest ones are
            a, r = z * 2.39996, 92 + 15 * math.sqrt(z) * (1 + 0.2 * math.sin(3 * z * 2.39996))
            g = T.round_about(d, a)
            w.plate(T.ground(d, g, r, 11), d, g, (27, 6, 23), gold)
        g = T.round_about(d, i * 1.1 + 2)
        catch(w, T.ground(d, g, 142, 46), d, 84, "ant" if i % 2 else "beetle", T.after(gold, 1 + i % 2), i)
        for z in range(3):
            b = T.ground(d, T.round_about(d, z * math.tau / 3 + i * 1.1 + 3), 206, 2)
            w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, bark=W.TEAMS[1], drop=W.TEAMS[2], run=W.TEAMS[2], pool=W.TEAMS[2], bough=W.TEAMS[0], needle=W.TEAMS[0], body=W.TEAMS[0], leg=W.TEAMS[0], wing=W.TEAMS[0])


D0 = T.spread(N, 659, jitter=0.35)[4]
X0, Y0 = W.tangent_pair(D0)
A0 = 1 * 2.2 + 4 * 1.3
G0 = X0 * math.cos(A0) + Y0 * math.sin(A0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "drop": {"pos": (D0 * 760 + G0 * 430 + np.cross(D0, G0) * 130).tolist(), "target": (D0 * 765 + G0 * 190).tolist(), "fov": 82},
    "wood": {"pos": (D0 * 700 + np.cross(D0, G0) * 480).tolist(), "target": (D0 * 790).tolist(), "fov": 94},
    "pool": {"pos": (D0 * 540 + G0 * 330).tolist(), "target": (D0 * 520).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Hareandtortoise", "membrane": "Windingthemoon", "cytoplasm": ("Pinewood", "clumps"), "sky": "Notyetthought"}
FLORA = [
    {"species": "Horsetail", "element": "Time", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "TreeFern", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Haircap", "element": "Space", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "Morel", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Ant", "Mass"), ("Beetle", "Charge"), ("Lacewing", "Space"), ("Gecko", "Time"), ("Mantid", "Charge"), ("Dragonfly", "Space"))]
HIVES = [("Bee Hive", "Time")]
