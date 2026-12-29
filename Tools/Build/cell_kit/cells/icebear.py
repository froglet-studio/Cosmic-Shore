"""A white bear lying on the ice at the edge of it, looking down at the core underneath.

She has been there since yesterday. She can wait.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "icebear"
SEED = 991
NAME = "It Has to Come Up Sometime"
DESCRIPTION = "A white bear has found the gap in the ice where something comes up to breathe, and has lain down beside it with her nose over the edge. She will not move again until it does. The core is under the ice, and knows. Fly in beneath the ice, round the core, and up through the gap past her nose."
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Skimountain", "cytoplasm": ("Icefloe", "even"), "sky": "Halfwayisfar"}
ORIGIN = {
    "maker": "a living bear and a sheet of sea ice",
    "today": "a hunter goes to where its food is",
    "needs": "patience: a hunter that lies still beside an opening for as long as it takes, and strikes only at what comes through",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ICE, FUR, DARK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


TOP = 470.0


def ice(w):
    """A sheet of plates that have broken and frozen together, with a round hole over the core."""
    for ring in range(9):
        r = 330 + 88 * ring
        n = int(math.tau * r / 104)
        for q in range(n):
            a = math.tau * (q + 0.5 * (ring % 2)) / n
            y = TOP + 26 * math.sin(ring * 2.1 + q * 1.3)
            p = at(r * math.cos(a), y, r * math.sin(a))
            if not 540 < np.linalg.norm(p) < 1130 or r * math.sin(a) > 210 + 50 * math.sin(q * 5.1):
                continue                                                   # broken off along the front
            tilt = W.unit(Y + X * 0.10 * math.sin(q * 2.3) + Z * 0.10 * math.cos(q * 1.7 + ring))
            w.part = "rim" if ring == 0 else "ice"
            w.plate(p, tilt, at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.84, 11 if ring else 40, 74), W.BLUE if ring == 0 or (q * 3 + ring) % 7 == 0 else ICE)
    for i in range(26):                                                    # what hangs down underneath
        a = i * 2.39996
        r = 560 + 420 * ((i * 0.618) % 1.0)
        L = 190 + 210 * ((i * 0.37) % 1.0)
        if r * math.sin(a) > 60:
            continue
        P = [at(r * math.cos(a), TOP - 50 - L * t, r * math.sin(a)) for t in np.linspace(0, 1, 7)]
        w.part = "keel"
        for j, p in enumerate(P):
            if 520 < np.linalg.norm(p) < 1130:
                s = 84 * (1 - 0.13 * j)
                w.plate(p, W.unit(at(math.cos(a + 0.5 * j), 0, math.sin(a + 0.5 * j))), Y, (s, s * 0.42, L / 7 * 0.92), ICE if (i + j) % 4 else W.BLUE)


def paw(w, c, g, k):
    """Broad, with fur between the toes."""
    g = W.unit(g)
    s_ = W.unit(np.cross(Y, g))
    o = np.cross(g, s_)
    w.part = "paw"
    ball(w, c, (s_, o, g), (94 * k, 48 * k, 100 * k), 46, (42, 20, 42), FUR)
    for i in range(5):
        x = (i - 2) * 41 * k
        w.part = "claw"
        w.rod([c + s_ * x + g * L * k - o * 0.0016 * L * L * k for L in (100, 132, 162)], 22 * k, 21 * k, 30 * k, DARK, normal=o, taper=lambda t: 1.2 - 0.7 * t)


def bear(w):
    P = (at(-940, 560, 60), at(-800, 800, 60), at(-420, 850, 60), at(-60, 840, 70), at(190, 800, 90))
    b = tube(w, P, [(0, 90), (0.25, 184), (0.6, 168), (0.85, 140), (1, 100)], [(0, 80), (0.25, 176), (0.6, 156), (0.85, 130), (1, 96)], 23, 50,
             lambda s, f, i, q: ("body", W.BLUE if (3 * i + q) % 11 == 0 else FUR), lo=560, hi=1125, thick=16)
    h = at(310, 790, 170)
    g = W.unit(at(-0.30, -0.80, 0.45))
    o = W.unit(at(0.85, 0.42, 0.30) - g * (at(0.85, 0.42, 0.30) @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (118, 104, 136), 130, (43, 20, 43), lambda q, d: W.BLUE if q % 17 == 0 else FUR)
    S = [h + g * L - o * 22 for L in (96, 190, 262)]
    tube(w, S, [(0, 82), (0.6, 62), (1, 50)], [(0, 74), (0.6, 56), (1, 46)], 6, 34, lambda s, f, i, q: ("snout", W.BLUE), back=o, lo=480, hi=1125)
    w.part = "nose"
    ball(w, S[2] + g * 22 + o * 12, (s_, o, g), (42, 34, 26), 24, (26, 18, 26), DARK)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + g * 92 + s_ * m * 66 + o * 62, (s_, o, g), (25, 25, 25), 14, (22, 16, 22), DARK)
        w.part = "ear"
        e = W.unit(s_ * m * 0.85 - g * 0.45 + o * 0.42)
        for i in range(-1, 2):
            for j in range(2):
                w.plate(h + e * (128 + 34 * j) + np.cross(e, o) * i * (34 - 6 * j), o, e, (32, 18, 31), FUR if j or i else DARK)
    for r, f, g_, k in ((at(90, 740, 210), at(-130, 590, 330), at(0.95, -0.25, 0.25), 1.1), (at(210, 780, -80), at(480, 590, -90), at(0.25, -0.12, 0.9), 1.1)):
        w.part = "leg"
        tube(w, (r, (r + f) / 2 + Y * 40, f), [(0, 82), (1, 66)], [(0, 82), (1, 60)], 7, 44, lambda s, q_, i, q: ("leg", FUR), lo=560, hi=1125)
        paw(w, f + W.unit(g_) * 90, g_, k)
    for f, k in ((at(-640, 590, 250), 1.0), (at(-560, 590, -240), 1.0)):
        r = b.at(0.28, 0.0, -120)
        tube(w, (r, r * 0.4 + f * 0.6 + Y * 50, f), [(0, 100), (1, 66)], [(0, 100), (1, 60)], 7, 44, lambda s, q_, i, q: ("leg", FUR), lo=560, hi=1125)
        paw(w, f + X * 80 - Y * 5, at(1, -0.05, 0.1), k)


def bubbles(w):
    """Somebody is holding their breath."""
    for i in range(34):
        a = i * 2.39996
        t = i / 33
        p = at((70 + 150 * (1 - t)) * math.cos(a), 452 + 130 * t, (70 + 150 * (1 - t)) * math.sin(a))
        r = 13 + 13 * ((i * 0.618) % 1.0)
        if np.linalg.norm(p) > 452:
            w.part = "bubble"
            w.ring(p, W.unit(at(math.cos(a), 0.3, 1.4)), r * 1.6, max(12, r), 11, 6, DARK, face="axis")


def fishes(w):
    """The ones it was after."""
    for i in range(24):
        a = 0.25 + i * 0.25
        r = 720 + 90 * math.sin(i * 2.4)
        p = at(r * math.cos(a), -330 + 120 * math.sin(i * 1.7) - 30 * math.sin(a), r * math.sin(a))
        g = at(-math.sin(a), 0.1 * math.sin(i), math.cos(a))
        o = W.unit(Y - g * (Y @ g))
        s_ = np.cross(o, g)
        w.part = "fish"
        for L, h_ in ((70, 44), (24, 78), (-22, 62), (-62, 30), (-96, 68)):
            w.plate(p + g * L, s_, g, (h_, 34, 40), DARK if L != 16 else W.BLUE)


def build(w):
    bear(w)
    ice(w)
    bubbles(w)
    fishes(w)
    B.first(w, "nose", "eye", "ear", "claw", "snout", "head", "paw", "leg", "body", "bubble", "fish", "rim", "keel", "ice")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-20, 160, 1160).tolist(), "target": at(0, 110, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 620, 900).tolist(), "target": at(180, 660, 100).tolist(), "fov": 92},
    "under": {"pos": at(-560, -480, 760).tolist(), "target": at(80, 220, 0).tolist(), "fov": 108},
    "above": {"pos": at(720, 900, 260).tolist(), "target": at(0, 480, 60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "GiantKelp", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bear", "Mass"), ("Krill", "Time"), ("Copepod", "Charge"), ("Tern", "Space"))]
HIVES = []
