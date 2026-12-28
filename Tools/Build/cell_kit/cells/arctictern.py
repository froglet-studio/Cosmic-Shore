"""Arctic terns on their way from one end of the world to the other, and the core is the world.

They go because it is always summer where they are, and it is a long way to go for that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "arctictern"
SEED = 1128
NAME = "It Has Two Summers"
DESCRIPTION = "It weighs as much as an apple. When the days get short at the top of the world it goes to the bottom, where they are getting long, and when they get short there it comes back. It sees more daylight than anything else alive, and by the time it is thirty it could have been to the moon three times. The core is what it goes round. Join on behind the last one at the bottom ice, keep with them all the way up, and turn round."
PARTS = {"nucleus": "Whalewatch", "membrane": "Couldyouturnitdown", "cytoplasm": ("Quayside", "streams"), "sky": "Donotlookround"}
ORIGIN = {
    "maker": "living terns on the long way south",
    "today": "a creature lives in one place and puts up with the winter",
    "needs": "a creature that follows the summer from pole to pole of its cell and back again",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TERN, ICE, BILL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def path(t):
    """From the bottom ice to the top ice in two turns and a half."""
    lat = -1.12 + 2.24 * t
    a = -0.6 + 2.5 * math.tau * t
    r = 800 + 90 * math.sin(t * 9.0)
    return X * r * math.cos(lat) * math.cos(a) + Z * r * math.cos(lat) * math.sin(a) + Y * r * math.sin(lat)


def tern(w, c, g, up, k, beat, near=False, fish=False):
    """One bird. k is half its span, beat lifts the wings."""
    g = W.unit(g); up = W.unit(up - g * (up @ g)); s_ = np.cross(up, g)
    tag = "big " if near else ""
    if near:
        for i in range(15):
            t = i / 14
            r = k * 0.115 * math.sin(math.pi * (0.10 + 0.80 * t) ** 0.8) + 6
            for q in range(8):
                f = q / 8 * math.tau
                o = s_ * math.sin(f) + up * math.cos(f)
                w.part = "big body"
                w.plate(hold(c + g * k * (0.42 - 0.86 * t) + o * r, 480, 1138), o, g, (r * 0.72, 16, k * 0.055), W.BLUE if i < 4 and abs(f - math.pi) > 1.2 else TERN)
    else:
        for i in range(4):
            w.part = "body"
            w.plate(hold(c + g * k * (0.36 - 0.24 * i), 480, 1134), up, g, (k * (0.16, 0.24, 0.22, 0.12)[i], k * 0.16, k * 0.22), W.BLUE if i == 0 else TERN)
    n = 13 if near else 6
    for m in (-1, 1):
        for i in range(n):
            u = (i + 0.5) / n
            fwd = 0.16 * math.sin(min(1, u / 0.42) * math.pi / 2) - 0.42 * max(0, u - 0.42) ** 1.3 * 1.9
            lift = beat * (u ** 1.3) * 0.7
            d = W.unit(s_ * m + up * beat * 0.6 * u)
            ch = 0.30 * (1 - u) ** 0.55 + 0.03
            rows = 3 if near else 1
            for j in range(rows):
                v = (j + 0.5) / rows
                w.part = tag + "wing"
                w.plate(hold(c + s_ * m * k * (0.08 + 0.92 * u) * (1 - 0.12 * abs(beat)) + up * k * lift + g * k * (0.06 + fwd - ch * v), 480, 1138), W.unit(up - d * (up @ d) + s_ * 0.001), d, (k * ch / rows * 0.86, 15 if near else 11, k * 0.92 / n * 0.9), W.BLUE if (near and j == 2 and u > 0.3) or (not near and i == n - 1) else TERN)
        for j in range(5 if near else 2):                                  # a fork behind
            t = (j + 0.5) / (5 if near else 2)
            w.part = tag + "tail"
            w.plate(hold(c - g * k * (0.42 + 0.44 * t) + s_ * m * k * (0.05 + 0.12 * t), 480, 1138), up, W.unit(-g + s_ * m * 0.27), (k * 0.055 * (1.4 - t), 14, k * 0.44 / (5 if near else 2) * 0.9), TERN)
    e = c + g * k * 0.50
    w.part = tag + "bill"
    w.rod([hold(e + g * k * 0.05 * j - up * k * 0.006 * j * j, 480, 1138) for j in range(4 if near else 2)], k * 0.085, k * 0.08, k * 0.047, BILL, normal=up, taper=lambda t: 1.3 - 0.8 * t)
    if near:
        for m in (-1, 1):
            w.part = "big foot"
            w.plate(hold(c - g * k * 0.26 + s_ * m * k * 0.05 - up * k * 0.14, 480, 1138), up, g, (24, 20, 44), BILL)
    if fish:
        for j in range(6):
            w.part = "fish"
            w.plate(hold(e + g * k * 0.17 + s_ * (j - 2.5) * k * 0.055 - up * k * 0.03, 480, 1138), up, s_, (k * 0.075 * math.sin(math.pi * (0.2 + 0.7 * j / 5)) + 5, 20, k * 0.05), BILL)


def flock(w):
    n = 30
    for i in range(n):
        t = (i + 0.4) / n
        c = path(t); g = path(t + 0.004) - path(t - 0.004)
        out = W.unit(c)
        c = c * (1 + 0.045 * math.sin(i * 2.4))
        tern(w, hold(c, 620, 1030), g, out + np.cross(out, W.unit(g)) * 0.35, 158 + 26 * math.sin(i * 1.7), 0.75 * math.sin(i * 1.1))
    for i in range(0, 250):                                                # the way
        if i % 5 in (3, 4):
            continue
        t = (i + 0.5) / 250
        p = path(t); g = W.unit(path(t + 0.002) - path(t - 0.002))
        w.part = "way"
        w.plate(hold(p * 0.80, 500, 900), W.unit(p), g, (34, 46, 44), BILL if i % 5 else W.BLUE)


def heroes(w):
    tern(w, hold(at(640, 520, 420), 600, 940), at(0.42, 0.90, 0.10), at(0.10, -0.12, 1), 470, 0.10, near=True, fish=True)
    tern(w, hold(at(-690, -420, 420), 600, 940), at(-0.50, -0.86, 0.10), at(-0.10, 0.12, 1), 430, -0.12, near=True)


def ice(w):
    """Both ends."""
    for sgn in (-1, 1):
        for i in range(74):
            r = math.sqrt((i + 0.5) / 74) * 500
            a = i * W.GOLDEN
            y = 985 - 0.00052 * r * r + 40 * math.sin(i * 1.9)
            p = X * math.cos(a) * r + Z * math.sin(a) * r + Y * sgn * y
            tall = 16 + 26 * abs(math.sin(i * 2.7)) * (1 - r / 640)
            w.part = "ice"
            w.plate(hold(p, 700, 1095), Y * sgn, W.unit(X * math.cos(a * 1.7) + Z * math.sin(a * 1.7)), (88, tall * 0.38, 74), W.BLUE if i % 5 == 0 else ICE)


def build(w):
    heroes(w)
    flock(w)
    ice(w)
    B.first(w, "big bill", "fish", "big foot", "big body", "big tail", "big wing", "bill", "body", "wing", "tail", "ice", "way")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bird": {"pos": at(500, 460, 1040).tolist(), "target": at(620, 500, 380).tolist(), "fov": 92},
    "flock": {"pos": at(-1000, 320, -480).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
    "bottom": {"pos": at(420, -420, -960).tolist(), "target": at(0, -300, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FrostFlower", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Skua", "Charge"), ("Minnow", "Time"), ("Puffin", "Space"))]
HIVES = []
