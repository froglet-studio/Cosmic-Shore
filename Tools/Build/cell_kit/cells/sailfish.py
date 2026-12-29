"""A sailfish bent over the core with its sail up, and the sardines on the other side of it.

The sail has nothing to do with the wind. It is for looking large, and for turning.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sailfish"
SEED = 1054
NAME = "It Is Not for the Wind"
DESCRIPTION = "The fastest fish there is has stopped, and put its sail up, and gone right over the core like an arch. That is how it herds. The sail makes a wall, and the sardines stay on their side of it. Fly along the back between the spines of the sail, then down the bill to where the sardines are changing their minds."
PARTS = {"nucleus": "Itisnotintherules", "membrane": "Shipanddolphins", "cytoplasm": ("Regattaday", "swell"), "sky": "Sundown"}
ORIGIN = {
    "maker": "a living sailfish and the sardines that it is pushing about",
    "today": "a creature can chase its food, and never fence it in",
    "needs": "a wall that a creature can put up and take down: it opens a sail to turn a shoal, and folds it flat again to go fast",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, SAIL, SILVER = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b


LINE = polar([(214, 760, -60), (190, 690, -30), (160, 660, 0), (128, 660, 20), (96, 660, 40), (64, 660, 60), (34, 670, 90), (8, 700, 130), (-10, 730, 170)])


def fish(w):
    W_ = [(0, 20), (0.12, 44), (0.35, 82), (0.65, 104), (0.86, 94), (1, 52)]
    T_ = [(0, 26), (0.12, 58), (0.35, 116), (0.65, 146), (0.86, 124), (1, 60)]

    def look(s, f, i, q):
        if abs(f) > 2.3:
            return "belly", W.BLUE
        return "skin", SILVER if i % 6 == 0 and abs(f) > 0.5 else SKIN
    b = body(w, LINE, W_, T_, 56, 42, look)
    # the sail, standing out from the middle of its back
    n = 46
    for i in range(n):
        s = 0.86 - 0.62 * (i + 0.5) / n
        t = i / (n - 1)
        c, z, o, s_ = b.frame(s)
        tall = 330 * (min(1.0, t / 0.14) ** 0.6) * (1 - 0.72 * max(0, t - 0.35) / 0.65)
        tall += 22 * math.cos(i * math.pi)
        k = max(2, int(tall / 46))
        a = b.tall(s) + 20
        lean = -0.20
        for q in range(k):
            d = W.unit(o + z * lean)
            p = c + o * a + d * (q + 0.5) * tall / k
            if np.linalg.norm(p) > 1132:
                continue
            step = b.length() * 0.62 / n * np.linalg.norm(p) / np.linalg.norm(c)
            w.part = "ray" if i % 3 == 0 else "sail"
            w.plate(p, s_, d, (step * (0.86 if i % 3 else 0.62), 26 if i % 3 == 0 else 13, tall / k * 0.90), W.BLUE if i % 3 == 0 else SILVER if (i * 5 + q * 3) % 11 == 0 else SAIL)
    # the tail, a new moon
    c, z, o, s_ = b.frame(0.0)
    for m in (-1, 1):
        w.part = "fluke"
        for r in range(2):
            w.rod([hold(c - z * (24 + 0.55 * L - 0.00025 * L * L + 40 * r) + o * m * L, 500, 1130) for L in range(20, 330 - 70 * r, 42)], 44, 26, 39, SAIL, normal=s_, taper=lambda t: 1.35 - 0.95 * t)
    # head, bill, eye
    c, z, o, s_ = b.frame(1.0)
    g = W.unit(z + W.unit(-c) * 0.10)
    w.part = "head"
    ball(w, c + g * 30, (s_, o, g), (58, 66, 104), 70, (34, 18, 34), SKIN, keep=lambda d: d[2] > -0.3)
    w.part = "bill"
    for x, y, L1 in ((-1, 8, 470), (1, 8, 470), (0, -34, 270)):
        w.rod([hold(c + g * L + o * y + s_ * x * (18 - 0.028 * L), 480, 1130) for L in range(130, L1, 42)], 34, 30, 39, SAIL if y > 0 else W.BLUE, normal=s_ if x else o, taper=lambda t: 1.25 - 0.8 * t)
    c, z, o, s_ = b.frame(0.965)
    for m in (-1, 1):
        w.part = "eye"
        e = c + s_ * m * (b.wide(0.965) + 14) + o * 8
        w.ring(e, s_ * m, 34, 20, 28, 12, SILVER, face="axis")
        w.plate(e + s_ * m * 6, s_ * m, z, (32, 26, 32), W.BLUE)
    c, z, o, s_ = b.frame(0.80)
    for m in (-1, 1):                                                      # side fins, and two long threads below
        w.part = "fin"
        for r in range(3):
            d = W.unit(-z * 0.8 + s_ * m * 0.75 - o * (0.30 + 0.16 * r))
            w.rod([hold(c + s_ * m * 104 - o * 30 - z * 26 * r + d * L, 480, 1130) for L in range(20, 270 - 40 * r, 42)], 34, 22, 39, SAIL, normal=o, taper=lambda t: 1.2 - 0.7 * t)


def sardines(w):
    """Below the core and to the front, all turning at once."""
    rng = np.random.default_rng(7)
    n = 0
    while n < 74:
        a = math.radians(rng.uniform(-150, -42))
        r = rng.uniform(560, 1040)
        p = at(r * math.cos(a), r * math.sin(a), rng.uniform(-420, 420))
        L = np.linalg.norm(p)
        if not 540 < L < 1080:
            continue
        up = W.unit(p)
        sw = W.unit(np.cross(Z + X * 0.25, up))
        g = W.unit(sw + up * 0.25 * math.sin(4 * a) + rng.normal(0, 0.10, 3))
        s_ = W.unit(np.cross(g, up))
        o = np.cross(s_, g)
        w.part = "sardine"
        w.plate(p, s_, g, (40, 26, 78), SILVER)
        w.plate(p + g * 56, s_, g, (28, 22, 26), W.BLUE)
        for m in (-1, 1):
            w.plate(p - g * 58 + o * m * 14, s_, W.unit(-g + o * m * 0.8), (14, 12, 38), SILVER)
        n += 1


def build(w):
    fish(w)
    sardines(w)
    B.first(w, "eye", "bill", "head", "skin", "belly", "ray", "sail", "fluke", "fin", "sardine")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 40, 0).tolist(), "fov": 120},
    "sail": {"pos": at(-520, 760, 780).tolist(), "target": at(60, 700, 0).tolist(), "fov": 108},
    "face": {"pos": at(940, -420, 660).tolist(), "target": at(560, 60, 80).tolist(), "fov": 104},
    "sardines": {"pos": at(-700, -300, 860).tolist(), "target": at(120, -420, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Marlin", "Time"), ("Minnow", "Charge"), ("Gull", "Mass"), ("Flyingfish", "Space"))]
HIVES = []
