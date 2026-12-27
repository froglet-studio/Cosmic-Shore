"""Banksias, the year after the fire: cones like old men, with forty mouths, all open.

A banksia keeps its seeds shut up in wood for as long as it takes. Only fire opens the lips. What stands after is a black
wood of cones, each hollow and gaping all over, and candles already lit on the new growth.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "banksias"
SEED = 821
NAME = "Banksias"
DESCRIPTION = "Woody cones as tall as towers, covered in mouths that only a fire can open. Go in at one pair of lips and out at another. Between them stand the new flowers, candles of wire hooks in perfect rows."
ORIGIN = {
    "maker": "living trees that lock their seeds up and wait for a fire to turn the key",
    "today": "a fire takes things away and that is all it does",
    "needs": "a door that a blast opens instead of breaking",
}
N = 9


def cone(w, c, up, R, H, dom, lips, k):
    """A barrel of small scales, hollow, with mouths: two lips each, wide open, a gap in the wall behind."""
    x, y = W.tangent_pair(up)
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    prof = lambda v: R * (0.42 + 0.58 * math.sin(math.pi * (0.10 + 0.84 * v)) ** 0.55)
    f = lambda a, v: c + up * H * (v - 0.5) + o_(a) * prof(v)
    mouths = []
    for i in range(16):
        v = 0.12 + 0.76 * (i + 0.5) / 16
        a = (i * W.GOLDEN * 1.0 + k) % math.tau
        mouths.append((a, v, (0.34, 0.25, 0.42)[i % 3] * R * 1.3))
    us, vs = np.linspace(0, math.tau, 21), np.linspace(0, 1, 14)

    def gone(i, j):
        p = f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)
        for a, v, S in mouths:
            q = p - f(a, v)
            o = o_(a)
            if abs(q @ up) < S * 0.42 and abs(q @ np.cross(up, o)) < S * 0.80:
                return True
        return False
    w.part = "scale"
    T.sheet(w, f, us, vs, dom, skip=gone, thick=11, fill=0.90)
    w.part = "lip"
    for a, v, S in mouths:
        o = o_(a)
        s = np.cross(up, o)
        m = f(a, v)
        for q in (-1, 1):                                       # two valves, hinged at the corners, blown apart
            g = lambda u, t: m + s * S * 0.92 * math.sin(u) + up * q * S * (0.40 * math.cos(u) + 0.38 * t * math.cos(u) ** 0.8) + o * S * (0.06 + 0.52 * t * math.cos(u) ** 0.6)
            T.sheet(w, g, np.linspace(-1.35, 1.35, 6), (0, 1.0), lips, thick=9)
    w.part = "cap"
    for z in range(6):
        w.plate(c + up * H * 0.5 + o_(z * math.tau / 6) * R * 0.30, W.unit(up + o_(z * math.tau / 6) * 0.4), o_(z * math.tau / 6), (R * 0.32, 8, R * 0.30), dom)


def candle(w, c, up, R, H, dom, hook, k):
    """The flower: wire hooks in straight ranks up a spike, the lowest open and the top still folded."""
    x, y = W.tangent_pair(up)
    w.part = "candle"
    T.stem(w, [c + up * H * t for t in np.linspace(0, 1, 9)], lambda t: R * 0.42 * (1 - 0.35 * t * t), 6, 34, dom, thick=6)
    w.part = "hook"
    for z in range(10):
        t = (z + 0.5) / 10
        for i in range(9):
            a = (i + 0.5 * (z % 2)) * math.tau / 9 + k
            o = x * math.cos(a) + y * math.sin(a)
            p = c + up * H * t + o * R * 0.42 * (1 - 0.35 * t * t)
            open_ = 1 - t ** 3
            g = W.unit(o + up * (0.25 + 1.4 * t ** 3))
            w.add(p + g * R * 0.30, W.frame(g, up), (7.5, 7, R * 0.56), hook)
            if open_ > 0.4:
                h = W.unit(up * 0.9 - o * 0.25)
                w.add(p + g * R * 0.60 + h * R * 0.13, W.frame(h, o), (7.5, 7, R * 0.26), hook)


def saw(w, p, g, up, L, dom, k):
    """The leaf: a strap cut like a saw on both edges."""
    s = np.cross(up, g)
    e = lambda t: p + g * L * t + up * L * (0.30 * t - 0.42 * t * t)
    w.part = "leaf"
    w.rod([e(t) for t in np.linspace(0, 1, 6)], 9, 6, L / 5, dom, normal=up)
    for j in range(5):
        t = 0.16 + 0.17 * j
        for q in (-1, 1):
            h = W.unit(s * q + g * 0.55)
            w.plate(e(t) + h * L * 0.105, up, h, (L * 0.125 * (1.15 - 0.4 * t), 4, L * 0.16), dom)


def build(w):
    feet = T.spread(N, 821, jitter=0.35)
    rng = np.random.default_rng(821)
    for i, d in enumerate(feet):
        x, y = W.tangent_pair(d)
        wood_, fruit = W.TEAMS[i % 3], T.after(W.TEAMS[i % 3])
        lip = T.after(fruit)
        lean = T.round_about(d, i * 2.0)
        side = np.cross(d, lean)
        H = 215 + 45 * math.sin(i * 1.9)
        axis = lambda t: d * (T.FLOOR + 4 + H * t) + lean * 50 * math.sin(2.8 * t) + side * 24 * math.sin(6 * t)
        w.part = "trunk"
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 11)], lambda t: 34 - 7 * t + 18 * math.exp(-9 * t), 8, 32, wood_, thick=10, furrow=0.2, stagger=0.5)
        top = axis(1.0)
        for j in range(3):                                      # three arms, each bent under what it carries
            a = j * math.tau / 3 + i
            o = x * math.cos(a) + y * math.sin(a)
            big = j == 0
            e = lambda t: top + o * (150 if not big else 60) * math.sin(1.5 * t) + d * (120 if not big else 74) * t ** 1.4
            w.part = "bough"
            T.stem(w, [e(t) for t in np.linspace(0.04, 1, 8)], lambda t: 21 - 6 * t, 6, 30, wood_, thick=8, stagger=0.5)
            up = W.unit(d + o * (0.10 if big else 0.55))
            p = e(1.0)
            if big or (j == 1 and i % 2):
                R, L = (92, 320) if big else (62, 200)
                cone(w, p + up * (L * 0.5 + 6), up, R, L, fruit, lip, i + j)
            else:
                candle(w, p, up, 62, 210, fruit, lip, i + j)
            for z in range(6):
                b = z * math.tau / 6 + j
                g0 = W.tangent_pair(up)
                h = W.unit(g0[0] * math.cos(b) + g0[1] * math.sin(b) + up * 0.05)
                saw(w, p - up * 8 + h * 18, h, up, (185 if big else 145) + 20 * math.sin(z * 2), wood_, z)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i * 1.1 + j * math.tau / 3), 135, 2)
            w.sow(b, b, W.BED)
        for j in range(2):                                      # old cones the tree has dropped
            o = T.round_about(d, i * 1.1 + 1.0 + j * math.pi)
            c = T.ground(d, o, 235, 58)
            if max(float(W.unit(c) @ e) for q, e in enumerate(feet) if q != i) < 0.93 and (i + j) % 2:
                cone(w, c, W.unit(np.cross(W.unit(c), o) + o * 0.4), 52, 170, fruit, lip, i * 3 + j)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, scale=W.TEAMS[1], trunk=W.TEAMS[1], bough=W.TEAMS[0], lip=W.TEAMS[2], candle=W.TEAMS[2], hook=W.TEAMS[2], leaf=W.TEAMS[0], cap=W.TEAMS[0])


D0 = T.spread(N, 821, jitter=0.35)[2]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "cone": {"pos": (D0 * 930 + X0 * 420 + Y0 * 90).tolist(), "target": (D0 * 880).tolist(), "fov": 80},
    "mouth": {"pos": (D0 * 1010 + X0 * 290 - Y0 * 160).tolist(), "target": (D0 * 880).tolist(), "fov": 92},
    "wood": {"pos": (D0 * 640 - Y0 * 480).tolist(), "target": (D0 * 820).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Catherinewheel", "membrane": "Firemountain", "cytoplasm": ("Cinders", "streams"), "sky": "Eggtimers"}
FLORA = [
    {"species": "Protea", "element": "Charge", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
    {"species": "Ocotillo", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Marram", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Quill", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("SugarGlider", "Charge"), ("SugarGlider", "Mass"), ("Hummingbird", "Space"), ("FrilledLizard", "Charge"), ("FrilledLizard", "Time"), ("Beetle", "Mass"), ("Porcupine", "Space"))]
HIVES = [("Bee Hive", "Charge")]
