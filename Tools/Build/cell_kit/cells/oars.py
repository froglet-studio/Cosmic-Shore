"""A slipper animalcule, crossing a drop of pond water as fast as it can go.

It is one cell and has no parts to speak of, and yet it has a front, a mouth, a throat, two pumps to bail itself out with, and ten thousand oars. Nobody
calls the stroke. Each oar goes a moment after the one in front of it, because the water has just been pushed at it, and so the stroke runs down the whole
body in waves, like wind on barley. It swims in a corkscrew because its mouth is on one side.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "oars"
SEED = 1063
NAME = "Ten Thousand Oars"
DESCRIPTION = "One small swimmer in a drop of pond water, with the core inside it. It is covered in oars, and the stroke runs down them in waves. A groove winds in from the front to its mouth. Follow lunch down it, go in, and look for the two star shaped pumps that keep it from bursting."
ORIGIN = {
    "maker": "a drop of pond water, any day of the last billion years",
    "today": "each creature moves its own limbs and nobody keeps time",
    "needs": "a lifeform of many small oars that fall into step through the water between them",
}
OAR, SKIN, FOOD = W.TEAMS
AX = W.unit(np.array([0.93, 0.0, 0.36]))                                  # it swims this way: its front is at minus one
SX = np.array([0.0, 1.0, 0.0])
SY = np.cross(AX, SX)
HALF = 1075.0


def girth(s):
    """Blunt before, fullest behind the middle, and drawn to a point."""
    k = 0.10
    t = (s - k) / (1 - k) if s > k else (s - k) / (1 + k)
    return 598 * max(1 - abs(t) ** (2.0 if s > k else 2.7), 0.0) ** (0.62 if s > k else 0.50)


def ring(q):
    return SX * math.cos(q) + SY * math.sin(q)


def skin(s, q, lift=0.0):
    e = 0.004
    ds = (girth(s + e) - girth(s - e)) / (2 * e * HALF)
    n = W.unit(ring(q) - AX * ds)
    return AX * s * HALF + ring(q) * girth(s) + n * lift, n


def groove(s):
    """Where the groove lies at s, and how wide it is: from the front, a third of the way round, to the mouth."""
    return math.pi + 0.5 + 1.75 * (s + 0.9), 104 - 26 * max(s + 0.3, 0)


def ingroove(s, q, more=0.0):
    if not -0.965 < s < 0.13:
        return False
    g, wide = groove(s)
    return abs((q - g + math.pi) % math.tau - math.pi) * girth(s) < wide + more


def hatch(s, q):
    """One long window, so that what it is about can be seen."""
    a = (q - 5.35 + math.pi) % math.tau - math.pi
    return (abs(a) / 0.62) ** 4 + (abs(s - 0.17) / 0.52) ** 4 < 1


def build(w):
    rng = w.rng
    stations, s = [], -0.985
    while s < 0.985:
        stations.append(s)
        d = (girth(s + 0.004) - girth(s - 0.004)) / (0.008 * HALF)
        s += 56 / HALF / math.sqrt(1 + min(d * d, 9))
    for m, s in enumerate(stations):                                      # the skin, quilted, a pale seam along it here and there
        r = girth(s)
        n = max(int(math.tau * r / 57), 5)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            if ingroove(s, q, 20) or hatch(s, q):
                continue
            p, nrm = skin(s, q)
            along = W.unit(AX - nrm * (AX @ nrm))
            w.part = "skin"
            w.plate(p, nrm, along, (51, 9, 51), W.BLUE if m % 7 == 3 else SKIN)
    w.part = "oar"                                                        # and the oars, each a moment behind the last
    for m, s in enumerate(np.linspace(-0.955, 0.965, 33)):
        n = max(int(math.tau * girth(s) / 92), 5)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            if ingroove(s, q, 44) or hatch(s, q):
                continue
            beat = math.sin(13.0 * s + 2 * q)
            p, nrm = skin(s, q, 12)
            back = W.unit(AX - nrm * (AX @ nrm))
            side = np.cross(nrm, back)
            long = 122 + 18 * beat
            P = [p + (nrm * t * (1 - 0.30 * max(beat, 0) * t) + (back * (0.12 + 0.72 * beat) + side * 0.25) * t * t) * long for t in np.linspace(0, 1, 5)]
            w.rod(np.array(P), 17, 17, 33, W.BLUE if beat > 0.90 else OAR, normal=side, fill=0.95, taper=lambda t: 1.3 - 0.75 * t)
    w.part = "tuft"                                                       # with a few long ones behind to feel with
    for i in range(9):
        o = ring(math.tau * i / 9)
        w.rod(np.array([AX * (HALF - 12) + o * 24, AX * (HALF + 26) + o * 58, AX * (HALF + 40) + o * 130]), 15, 15, 34, OAR, fill=0.95)
    lips = {-1: [], 1: []}
    w.part = "groove"                                                     # the way to the mouth: sunk, smooth, lit along both lips
    S = np.linspace(-0.95, 0.13, 27)
    for k, s in enumerate(S):
        g, wide = groove(s)
        r = girth(s)
        depth = 92 * min(1, (s + 0.96) * 5)
        for e in (-1, 1):
            lips[e].append(skin(s, g + e * (wide + 14) / r, 10)[0])
        for j in range(5):
            v = (j - 2) / 2.5
            p, nrm = skin(s, g + v * wide / r, -depth * (1 - 0.75 * v * v))
            if np.linalg.norm(p) < 440:
                p = W.unit(p) * 440
            p1, _ = skin(min(s + 0.02, 0.15), groove(min(s + 0.02, 0.15))[0] + v * wide / r, -depth * (1 - 0.75 * v * v))
            across = np.cross(nrm, W.unit(p1 - p))
            w.plate(p, W.unit(nrm - across * v * 0.8), W.unit(p1 - p), (wide / 2.6, 12, 50), W.BLUE if j == 2 and k % 2 else OAR)
    w.part = "lip"
    for e in (-1, 1):
        w.rod(np.array(lips[e]), 26, 34, 44, W.BLUE, fill=0.96)
    # the mouth, and a throat that turns back along the body
    g0 = groove(0.13)[0]
    inn = [skin(0.13, g0, -10)[0], skin(0.20, g0 + 0.16, -44)[0], skin(0.32, g0 + 0.36, -92)[0], skin(0.45, g0 + 0.55, -150)[0], skin(0.57, g0 + 0.70, -190)[0]]
    T = W.resample(np.array(inn), 40)
    w.part = "throat"
    for m, c in enumerate(T):
        ax = W.unit(T[min(m + 1, len(T) - 1)] - T[max(m - 1, 0)])
        x, y = W.tangent_pair(ax)
        r = 98 - 34 * m / len(T)
        n = max(int(math.tau * r / 42), 6)
        for i in range(n):
            q = math.tau * (i + 0.5 * (m % 2)) / n
            o = x * math.cos(q) + y * math.sin(q)
            p = c + o * r
            if np.linalg.norm(p) < 432:
                continue
            w.plate(p, o, ax, (38, 12, 37), W.BLUE if m % 3 == 0 else OAR)
    w.part = "food"                                                       # lunch: short rods, coming down the groove, and in the throat
    for k in range(34):
        s = -0.97 + 1.10 * k / 34
        p, nrm = skin(s, groove(s)[0] + 0.05 * math.sin(3 * k), -14)
        a = W.unit(skin(min(s + 0.03, 0.2), groove(s + 0.03)[0])[0] - skin(s, groove(s)[0])[0] + 34 * rng.normal(size=3))
        w.rod(np.array([p - a * 24, p + a * 24]), 34, 34, 24, FOOD, fill=0.96)
    for k in range(190):                                                  # and more of it ahead, being drawn in out of the open water
        t = k / 190
        q = groove(-0.95)[0] + 3.6 * t + math.pi * (k % 2)
        c = -AX * (980 - 130 * t) + ring(q) * (120 + 760 * t ** 0.8)
        c = c * min(1, 1130 / np.linalg.norm(c)) + rng.normal(size=3) * 30
        a = W.unit(ring(q + 1.4) + 0.5 * AX + 0.4 * rng.normal(size=3))
        w.rod(np.array([c - a * 30, c + a * 30]), 29, 29, 30, FOOD, fill=0.96)
    w.part = "larder"                                                     # what it has eaten, in round bags, going slowly round inside
    bags = []
    for k in range(40):
        s = (-0.80, -0.68, 0.50, 0.63, 0.74, 0.56, -0.60, 0.68)[k % 8] + 0.02 * rng.normal()
        q = 2.4 * k + 0.6
        r = 60 + 22 * rng.random()
        c = AX * s * HALF + ring(q) * max(girth(s) - r - 96, 0) * (0.75 + 0.2 * rng.random())
        if np.linalg.norm(c) < 440 + r or min((np.linalg.norm(c - t) for t in T), default=999) < r + 96 or any(np.linalg.norm(c - b) < r + rb + 18 for b, rb in bags):
            continue
        bags.append((c, r))
        for i, d in enumerate(W.fibonacci(int(4 * math.pi * r * r / 34 ** 2 * 0.82))):
            w.plate(c + d * r, d, W.tangent_pair(d)[0], (31, 17, 31), W.BLUE if i % 8 == 0 else FOOD)
    w.part = "pump"                                                       # the two pumps, one filling and one just emptied
    for s, q, r, long in ((-0.50, 2.75, 70, 200), (0.56, 2.55, 84, 260)):
        c, n = skin(s, q, -46)
        x, y = W.tangent_pair(n)
        for m in range(3):
            k = int(math.tau * r * (1 - 0.32 * m) / 36)
            for i in range(k):
                a = math.tau * (i + 0.5 * m) / k
                o = x * math.cos(a) + y * math.sin(a)
                w.plate(c + o * r * (1 - 0.32 * m) - n * 17 * m, W.unit(o * (1 - 0.4 * m) - n * 0.5 * m + n * 0.01), np.cross(n, o), (30, 13, 34), W.BLUE)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            P = []
            for t in np.linspace(0, 1, 7):
                v = (x * math.cos(a) + y * math.sin(a)) * (r + 16 + long * t)
                b = c + v
                sb = float(b @ AX) / HALF
                o = b - AX * (b @ AX)
                P.append(AX * (b @ AX) + W.unit(o) * max(girth(max(min(sb, 0.97), -0.97)) - 50, 20))
            w.rod(np.array(P), 34, 30, 36, OAR, fill=0.95, taper=lambda t: 0.45 + 1.1 * math.sin(math.pi * min(t * 1.5 + 0.12, 1)) ** 1.0 * (1 - 0.5 * t))
    w.part = "frame"                                                      # the edge of the window
    P = []
    for t in np.linspace(0, math.tau, 80):
        c, z = math.cos(t), math.sin(t)
        k = (abs(c) ** 4 + abs(z) ** 4) ** -0.25
        P.append(skin(0.17 + 0.52 * k * c, 5.35 + 0.62 * k * z, 6)[0])
    w.rod(np.array(P), 30, 34, 50, W.BLUE, fill=0.96)
    k = 0
    for t in range(500):
        s = -0.75 + 1.5 * ((t * 0.618) % 1)
        q = math.tau * ((t * 0.381) % 1)
        if ingroove(s, q, 90) or hatch(s, q) or hatch(s, q + 0.12) or hatch(s, q - 0.12):
            continue
        p, n = skin(s, q, -22)
        if np.linalg.norm(p) < 500:
            continue
        w.sow(p, -n, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "lip", "frame", "groove", "throat", "pump")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


_g = groove(-0.35)[0]
_h = ring(5.35)
SHOTS = {
    "whole": eye(_h * 1040 - AX * 180 + SX * 240, AX * 40, 112),
    "groove": eye(ring(_g + 0.3) * 1010 - AX * 420, skin(-0.25, _g)[0] * 0.7, 106),
    "front": eye(-AX * 700 + ring(_g - 1.0) * 860, AX * 40, 106),
    "inside": eye(AX * 250 + ring(5.0) * 700, AX * 610 + ring(2.4) * 200, 100),
}
PARTS = {"nucleus": "Wishingwell", "membrane": "Pondwater", "cytoplasm": ("Angling", "layers"), "sky": "Reedtip"}
FLORA = [
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Mass", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "Quill", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
    {"species": "Navicula", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Paramecium", "Charge"), ("Rotifer", "Mass"), ("Daphne", "Space"), ("Vorticella", "Time"))]
HIVES = []
