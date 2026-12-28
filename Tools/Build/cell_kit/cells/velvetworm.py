"""A velvet worm that has caught something from a long way off.

It is soft all over, and slow, and it does not need to be otherwise.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "velvetworm"
SEED = 1124
NAME = "It Will Be Along in a Minute"
DESCRIPTION = "It cannot run and it cannot bite much. It feels its way up to you in the dark with two soft feelers, so gently that you think it is the wind, and works out how big you are, and whether you are worth it. Then it squirts two lines of glue out of its face and waves them about, and they are dry before you can turn round. The core is what it was worth. Fly out along the glue, count the feet on the way back, and there are forty."
PARTS = {"nucleus": "Torchlady", "membrane": "Antcity", "cytoplasm": ("Slowlane", "clumps"), "sky": "Abyss"}
ORIGIN = {
    "maker": "a living velvet worm under a rotten log after rain",
    "today": "a creature has to reach what it catches",
    "needs": "a creature that ties up its dinner from across the room and walks over in its own time",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WORM, LOG, GLUE = W.TEAMS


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


KEYS = [(196, 800, -60), (222, 800, 0), (250, 760, 40), (285, 730, 40), (320, 730, 20), (355, 740, 40), (388, 760, 90), (412, 800, 180), (424, 800, 290)]


def worm(w):
    line = polar(KEYS, 90)
    b = B.Body(line, [(0, 40), (0.08, 92), (0.3, 128), (0.8, 124), (0.93, 100), (1, 96)], [(0, 40), (0.08, 84), (0.3, 116), (0.8, 112), (1, 90)])
    skin(w, b, 62, 40, 13, lambda s, f, i, q: ("body", W.BLUE if i % 3 == 2 else WORM))
    for i in range(60):                                                    # velvet
        for q in range(5):
            s = (i + 0.5) / 60
            f = (q - 2) * 0.55 + 0.2 * (i % 2)
            o = b.out(s, f)
            w.part = "bump"
            w.plate(hold(b.at(s, f, 30), 478, 1138), W.unit(np.cross(o, Z) + 0.01 * X), o, (18, 18, 26), LOG)
    c0 = lambda s: b.at(s, 0.0, 0.0)
    for k in range(20):
        s = 0.07 + 0.80 * k / 19
        g = W.unit(b.at(min(1, s + 0.01), 0, 0) - b.at(s - 0.01, 0, 0))
        mid = (b.at(s, 0, 0) + b.at(s, math.pi, 0)) / 2
        out = W.unit(mid - g * (mid @ g))
        for m_ in (-1, 1):
            side = np.cross(g, out) * m_
            sw = 0.5 * math.sin(k * 0.9 + (m_ > 0) * 0.7)                  # they go in waves
            d = W.unit(side * 0.8 + out * 0.75 + g * sw)
            w.part = "foot"
            w.rod([hold(mid + W.unit(side + out * 0.5) * 96 + d * 34 * j, 480, 1134) for j in range(5)], 62, 58, 32, lambda i, *_: WORM if i % 2 == 0 else W.BLUE, taper=lambda t: 1.15 - 0.6 * t)


def face(w):
    line = polar(KEYS, 90)
    h = hold(line(1.0) + (line(1.0) - line(0.985)) * 1.5, 520, 960)
    F = W.unit(line(1.0) - line(0.97)); F = W.unit(F * 0.6 + Z * 0.7 - X * 0.3)
    V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (112, 100, 110), 96, (38, 24, 38), lambda q, d: W.BLUE if q % 9 == 0 else WORM)
    for j in range(10):
        a = j / 10 * math.tau
        w.part = "mouth"
        w.plate(hold(h + F * 112 - V * 40 + S_ * 44 * math.cos(a) + V * 34 * math.sin(a), 480, 1138), F, -S_ * math.sin(a) + V * math.cos(a), (24, 24, 28), LOG)
    for m_ in (-1, 1):
        w.part = "eye"
        ball(w, h + S_ * m_ * 88 + V * 58 + F * 40, (S_, V, F), (28, 28, 28), 14, (22, 18, 22), LOG)
        P = [h + S_ * m_ * 60 + V * 80, h + S_ * m_ * 150 + V * 220 + F * 60, h + S_ * m_ * 260 + V * 250 + F * 210]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 490, 1128) for p in B.bezier(P, 40)]), 30), 40, 36, 24, lambda i, *_: WORM if i % 2 == 0 else W.BLUE, normal=F, taper=lambda t: 1.3 - 0.6 * t)
        o = h + S_ * m_ * 124 - V * 30 + F * 60
        w.part = "nozzle"
        w.rod([hold(o + F * 26 * j, 480, 1130) for j in range(3)], 40, 40, 25, WORM, normal=V)
        pts = [o + F * 80]                                                 # waved about, and dry already
        n = 26
        for i in range(n):
            t = (i + 1) / n
            a = math.radians(74 + 150 * t)
            wob = (1 if i % 2 else -1) * (30 + 135 * t)
            r = 700 + 90 * math.sin(i * 1.3 + m_)
            pts.append(hold(at(math.cos(a) * r, math.sin(a) * r, 330 * (1 - t) + 60 * m_) + (Z * 0.8 + W.unit(at(math.cos(a), math.sin(a))) * 0.6 * m_) * wob, 500, 1110))
        w.part = "glue"
        w.rod(W.resample(np.array(pts), 40), 27, 25, 38, lambda i, *_: W.BLUE if i % 12 == 11 else GLUE, taper=lambda t: 1.3 - 0.5 * t)
        for i in range(3, len(pts), 2):
            w.part = "bead"
            ball(w, pts[i], (X, Y, Z), (34, 34, 34), 12, (24, 20, 24), GLUE)
    for k in range(26):                                                    # tied down all over
        a = math.radians(100 + 128 * ((k * 0.618) % 1)); a2 = a + math.radians(-34 + 68 * ((k * 0.7549) % 1))
        p = at(math.cos(a), math.sin(a), 0.75 * math.sin(k * 2.1)); q = at(math.cos(a2), math.sin(a2), 0.75 * math.sin(k * 1.3 + 2))
        P = np.array([hold((p * (1 - t) + q * t) * 700, 490 + 30 * (k % 4), 640) for t in np.linspace(0, 1, 16)])
        w.part = "tie"
        w.rod(W.resample(P, 40), 22, 22, 38, GLUE, taper=lambda t: 1.0)


def log(w):
    for i in range(46):
        a = math.radians(188 + 166 * (i + 0.5) / 46)
        for q in range(8):
            z = (q - 3.5) * 104
            if (i * 5 + q * 3) % 11 == 0:
                continue
            r = math.sqrt(1108 ** 2 - z * z) - 14 * (q % 2)
            o = at(math.cos(a), math.sin(a)); g = at(-math.sin(a), math.cos(a))
            w.part = "log"
            w.plate(o * r + Z * z, W.unit(o * r + Z * z), g, (92, 13, 62), W.BLUE if (q + i // 6) % 5 == 0 else LOG)


def build(w):
    face(w)
    worm(w)
    log(w)
    B.first(w, "eye", "mouth", "nozzle", "head", "feeler", "foot", "body", "bump", "bead", "glue", "tie", "log")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 840, 1040).tolist(), "target": at(340, 640, 300).tolist(), "fov": 98},
    "feet": {"pos": at(760, -420, 900).tolist(), "target": at(300, -420, 0).tolist(), "fov": 104},
    "glue": {"pos": at(-900, 560, 560).tolist(), "target": at(-200, 240, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FallFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Earthstar", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("VelvetWorm", "Mass"), ("Earwig", "Charge"), ("Silverfish", "Time"), ("Centipede", "Space"))]
HIVES = []
