"""Cannonball trees: the flowers and the fruit come straight out of the trunk, on a tangle of ropes that is only for them.

The balls are as heavy as they look. They hang for a year, and then they fall and burst. The flower is the strange part: it
has one set of stamens to feed a bee and another, on a hood that folds over its back, to send away with it.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "cannonballs"
SEED = 937
NAME = "Cannonball Trees"
DESCRIPTION = "Trunks wrapped in their own ropes, and on the ropes hang iron balls the size of houses, with hooded flowers between them. Weave up through the tangle. Some of the balls have fallen and burst, and those you can fly into."
ORIGIN = {
    "maker": "a living tree that flowers from its bark",
    "today": "fruit hangs where the leaves are",
    "needs": "a plant that sets its heavy fruit on the trunk, low down, and drops it as something that rolls",
}
N = 8


def ball(w, c, g, R, dom, k, burst, sky=None):
    n = 14 if R > 55 else 12
    m = n // 2
    prof = lambda v: (R * math.sin(math.pi * (0.05 + 0.90 * v)), -R * math.cos(math.pi * (0.05 + 0.90 * v)))
    x, y = W.tangent_pair(g)
    mid = math.atan2(sky @ y, sky @ x) if burst else 0.0         # it bursts on the side away from the ground
    off = lambda a: abs((math.tau * (a + 0.5) / n + k - mid + math.pi) % math.tau - math.pi)
    gone = (lambda a, b: off(a) < 1.15 + 0.3 * math.sin(b * 2.1 + k) and b > 0) if burst else None
    w.part = "ball"
    T.turned(w, c, g, prof, n, m, dom, skip=gone, thick=8, k=k)


def flower(w, c, g, S, dom, pale, k):
    """Six thick petals, and the hood that starts below them and folds back over the middle."""
    x, y = W.tangent_pair(g)
    w.part = "petal"
    for i in range(6):
        a = i * math.tau / 6 + k
        o = x * math.cos(a) + y * math.sin(a)
        for z in range(2):
            h = W.unit(o * (1.0 - 0.45 * z) + g * (0.35 + 0.75 * z))
            p = c + o * S * (0.36 + 0.42 * z) + g * S * (0.08 + 0.26 * z)
            w.plate(p, np.cross(h, np.cross(g, o)), h, (S * (0.36 + 0.08 * z), 6, S * 0.42), dom)
    w.part = "hood"
    o = x * math.cos(k + 0.5) + y * math.sin(k + 0.5)
    s = np.cross(g, o)
    for i in range(5):
        a = -0.5 + 0.62 * i
        p = c + g * S * 0.46 + (o * math.cos(a) + g * math.sin(a)) * S * 0.52
        t = -o * math.sin(a) + g * math.cos(a)
        w.plate(p, o * math.cos(a) + g * math.sin(a), t, (S * 0.44, 7, S * 0.27), pale)
        if i > 2:
            for z in (-1, 0, 1):
                w.plate(p - (o * math.cos(a) + g * math.sin(a)) * S * 0.16 + s * z * S * 0.14, s, o * math.cos(a) + g * math.sin(a), (6, 6, S * 0.2), dom)


def build(w):
    feet = T.spread(N, 937, jitter=0.3)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        iron = T.after(dom, 1 + (i // 3) % 2)
        bloom = T.after(dom, 2 - (i // 3) % 2)
        H = (640, 560, 610)[i % 3]
        lean = T.round_about(d, i * 1.7)
        at = lambda t: d * (T.FLOOR + 5 + H * t) + lean * 40 * math.sin(2.2 * t)
        rad = lambda t: 46 - 20 * t + 26 * math.exp(-9 * t)
        w.part = "trunk"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 20)], rad, 9, 34, dom, thick=9, stagger=0.5, flute=lambda t, a: 1 + 0.28 * math.exp(-7 * t) * math.cos(4 * a))
        for j in range(11):                                     # the ropes: out of the bark, down, and up at the end
            t = 0.27 + 0.047 * j
            o = T.round_about(d, j * W.GOLDEN + i)
            s = np.cross(d, o)
            p = at(t) + o * (rad(t) + 4)
            L = 215 + 45 * math.sin(j * 2.3 + i)
            sw = 0.8 * math.sin(j * 1.7)
            e = lambda q: p + o * L * (0.80 * q - 0.18 * q * q) + s * L * sw * 0.55 * q * q + d * L * (0.18 * q - 0.75 * q * q + 0.62 * q ** 3)
            w.part = "rope"
            w.rod([e(q) for q in np.linspace(0, 1, 10)], 13, 13, 26, dom, taper=lambda q: 1.25 - 0.65 * q)
            if j % 3 != 2:
                R = (60, 47, 0, 68, 42, 0, 52, 72, 0, 44, 55)[j]
                b = e(0.60)
                ball(w, b - d * (R + 13), d, R, iron, j, j == 7 and i % 2 == 0, o)
            for z, q in enumerate((0.36, 0.80, 1.0)):
                if z == 0 and j % 3 != 2:
                    continue
                if z == 0:
                    q = 0.55
                g = W.unit(o + s * (0.9 if z % 2 else -0.9) + d * 0.5) if q < 1 else W.unit(e(1.0) - e(0.9))
                flower(w, e(q) + g * 14, g, 36, bloom, dom, j + z)
        for z in range(3):                                      # the crown is only leaves, in rosettes
            for j in range(5):
                o = T.round_about(d, j * math.tau / 5 + z * 0.6 + i)
                p = at(0.86 + 0.07 * z)
                L = 190 - 46 * z
                q = lambda t: p + o * (rad(0.9) + L * t) + d * L * (0.55 * t - 0.12 * t * t)
                w.part = "limb"
                w.rod([q(t) for t in np.linspace(0, 1, 6)], 11, 11, 34, dom, taper=lambda t: 1.2 - 0.5 * t)
                w.part = "leaf"
                for m in range(7):
                    c = q(1.0)
                    g = W.unit(T.round_about(W.unit(o + d * 0.6), m * math.tau / 7) + W.unit(o + d * 0.6) * 0.45)
                    w.plate(c + g * 42, np.cross(g, np.cross(d, g)) + d * 0.1, g, (25, 4, 62), iron if z == 1 else dom)
        for j in range(2):                                      # what has fallen
            o = T.round_about(d, i * 1.7 + 1.0 + j * 2.6)
            R = 96 if j == 0 else 48
            g = W.unit(o + d * 0.4)
            ball(w, T.ground(d, o, 225 + 10 * j, R + 6), T.round_about(d, i + j), R, T.after(iron) if j else iron, i, j == 0, d)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i * 1.7 + 0.2 + j * math.tau / 3), 140, 2)
            w.sow(b, b, W.BED)
        w.sow(at(0.80) + lean * (rad(0.8) + 8), lean, W.LEDGE)


F = T.spread(N, 937, jitter=0.3)
D0, D1 = F[2], F[4]
X0, Y0 = W.tangent_pair(D0)
O1 = T.round_about(D1, 4 * 1.7 + 1.0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tangle": {"pos": (D0 * 760 + X0 * 420).tolist(), "target": (D0 * 730).tolist(), "fov": 86},
    "up": {"pos": (D0 * 540 + Y0 * 290 + X0 * 60).tolist(), "target": (D0 * 880).tolist(), "fov": 98},
    "burst": {"pos": (D1 * 880 + O1 * 420).tolist(), "target": (D1 * 490 + O1 * 215).tolist(), "fov": 84},
}
PARTS = {"nucleus": "Allthetens", "membrane": "Mindthecandles", "cytoplasm": ("Perry", "layers"), "sky": "Everybodysball"}
FLORA = [
    {"species": "Heliconia", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "FallFern", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "Rosette", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 8, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Elephant", "Mass"), ("Flittermouse", "Time"), ("Beetle", "Charge"), ("SugarGlider", "Space"), ("Toucan", "Time"), ("Ant", "Mass"))]
HIVES = [("Bee Hive", "Charge")]
