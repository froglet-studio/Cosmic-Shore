"""It turns its back to you, unless you know what to say.

The logs were cut on the wrong night. A house built of trees that had not finished walking will get up again.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "walkinghut"
SEED = 1297
NAME = "The Hut That Walks"
DESCRIPTION = "Deep in the woods there is a hut that will not stay where it is put. It stands on two hen's legs and it is in the middle of a step. The core burns inside it like a stove. Go in by the round window, over the rafters and out by the door before it sits down. She is out, in the mortar, and she sweeps up after herself."
ORIGIN = {
    "maker": "an old woman who does not like callers",
    "today": "a dead flora stays where it fell",
    "needs": "a dead flora that can be a body, so a fallen wood can get up and leave",
}
U = W.unit(np.array([0.13, 0.98, 0.15]))
G = W.unit(np.array([-0.75, 0.0, 0.66]) - U * (np.array([-0.75, 0.0, 0.66]) @ U))
S = np.cross(U, G)
A, B, LO, EAVE, TOP = 520.0, 500.0, -470.0, 440.0, 975.0
SLOPE = (TOP - EAVE + 60) / A


def P(s, v, g):
    return S * s + U * v + G * g


roof = lambda s: TOP - SLOPE * abs(s)


def leg(w, path, hide, claw, k):
    """A hen's leg: a feathered thigh, a scaled shank, three toes forward and one behind."""
    T.stem(w, path[:4], lambda t: 165 - 80 * t, 11, 50, hide, thick=20, fill=0.95)
    T.stem(w, path[3:], lambda t: 82 - 18 * t + 16 * (t > 0.88), 9, 34, lambda i, j: claw, thick=15, furrow=0.10)
    f, up = path[-1], W.unit(path[-2] - path[-1])
    fw = W.unit(G - up * (G @ up))
    sd = np.cross(up, fw)
    for b, L in ((0.0, 250), (0.62, 220), (-0.62, 220), (math.pi, 150)):
        d = W.unit(fw * math.cos(b) + sd * math.sin(b))
        pts = [f + d * L * t + up * (34 * math.sin(math.pi * min(1, 1.1 * t)) - 6) for t in np.linspace(0.12, 1, 6)]
        w.rod(pts, 62, 46, L / 6, claw, normal=lambda p: up, taper=lambda t: 1.15 - 0.45 * t)
        e = pts[-1]
        h = W.unit(d - up * 0.75)
        w.plate(e + h * 28, np.cross(np.cross(d, up), h), h, (18, 20, 56), hide)


def build(w):
    moss, carved, log = W.TEAMS
    # log walls, laid crossing at the corners so the ends stick out
    step = 76
    rows = int((EAVE - LO) / step)
    door = lambda s, v: abs(s) < 120 and v < 60
    for q in range(rows + 1):
        v = LO + 38 + step * q
        for z in (-1, 1):
            w.part = "log"
            run = np.arange(-A - 84, A + 85, 56)
            for s0, s1 in zip(run[:-1], run[1:]):
                s = (s0 + s1) / 2
                if z > 0 and (door(s, v) or math.hypot(s - 300, v - 150) < 118):
                    continue
                if z < 0 and math.hypot(s, v - 30) < 235:
                    continue
                end = abs(s) > A + 50
                w.plate(P(s, v, z * B), G, S, (66, 26, 54), carved if end else log)
            run = np.arange(-B - 84, B + 85, 56)
            for g0, g1 in zip(run[:-1], run[1:]):
                g = (g0 + g1) / 2
                if abs(g) < 130 and 40 < v + 38 < 330:
                    continue
                end = abs(g) > B + 50
                if v + step / 2 < roof(A) - 20:
                    w.plate(P(z * A, v + step / 2, g), S, G, (66, 26, 54), carved if end else log)
    for z in (-1, 1):                                           # gables
        w.part = "gable"
        v = LO + 38 + step * (rows + 1)
        while v < TOP - 110:
            half = (TOP - 60 - v) / SLOPE
            n = max(1, int(2 * half / 56))
            for i in range(n):
                s = (i + 0.5 - n / 2) * 56
                if math.hypot(s, v - 640) > 96:
                    w.plate(P(s, v, z * B), G, S, (66, 26, 54), log)
            v += step
    w.part = "roof"                                             # shaggy with moss, in courses
    for z in (-1, 1):
        T.sheet(w, lambda g, s, z=z: P(z * s, roof(s) + 10 * math.sin(g / 70 + s / 60), g), np.linspace(-B - 100, B + 100, 23), np.linspace(10, A + 170, 13), lambda i, j: moss, thick=26, fill=0.92)
        for g in (-B - 118, B + 118):                           # bargeboards that cross at the top into horses' heads
            line = [P(z * s, roof(s) + 6, g) for s in np.linspace(A + 175, -56, 22)]
            w.part = "barge"
            w.rod(W.resample(line, 56), 52, 26, 56, carved, normal=lambda p: G)
            c = line[-1]
            d = W.unit(line[-1] - line[-2])
            w.part = "horsehead"
            w.plate(c + d * 40, G, d, (54, 24, 78), carved)
            h = W.unit(-S * z * 0.75 - U * 0.65)
            w.plate(c + d * 74 + h * 44, G, h, (40, 24, 82), carved)
    w.part = "tuft"
    for k in range(64):
        z = 1 if k % 2 else -1
        s = 60 + (A + 80) * ((k * 0.618) % 1)
        g = -560 + 1120 * ((k * 0.377) % 1)
        n = W.unit(U + S * z * SLOPE)
        p = P(z * s, roof(s), g) + n * 24
        for e in range(5):
            o = W.unit(T.round_about(n, e * math.tau / 5 + k) * 0.7 + n)
            T.leaf(w, p + o * 5, o, W.unit(n - o * (n @ o)), 78, 26, moss, fold=0.3, thick=9)
        if k % 3 == 0:
            w.sow(p, n, W.BED)
    # frames, shutters and the door, ajar
    w.part = "frame"
    for z in (-1, 1):
        w.rod([P(z * 138, v, B + 46) for v in np.linspace(LO, 70, 9)], 34, 26, 66, carved, normal=lambda p: G)
    w.rod([P(s, 88, B + 46) for s in np.linspace(-170, 170, 7)], 40, 28, 56, carved, normal=lambda p: G)
    w.ring(P(300, 150, B + 44), G, 128, 34, 26, 20, carved, face="axis")
    w.ring(P(0, 30, -B - 44), G, 250, 38, 26, 32, carved, face="axis")
    for z in (-1, 1):
        w.ring(P(0, 640, z * (B + 42)), G, 104, 28, 22, 16, carved, face="axis")
        w.part = "shutter"
        for g in (-1, 1):
            d = W.unit(G * g * 0.6 + S * z * 0.8)
            T.sheet(w, lambda a, v: P(z * (A + 44), 0, g * 142) + d * a + U * v, np.linspace(6, 126, 4), np.linspace(52, 320, 6), moss, thick=13)
        w.part = "frame"
        for v in (30, 342):
            w.rod([P(z * (A + 40), v, g) for g in np.linspace(-170, 170, 7)], 30, 24, 56, carved, normal=lambda p: S)
    w.part = "door"
    d = W.unit(G * 0.86 - S * 0.5)
    T.sheet(w, lambda a, v: P(-120, 0, B + 66) + d * a + U * v, np.linspace(8, 226, 5), np.linspace(LO + 6, 54, 9), moss, thick=14)
    w.part = "step"
    for k in range(3):
        w.plate(P(0, LO - 14 - 34 * k, B + 70 + 56 * k), U, S, (54, 24, 260), log)
    w.part = "floor"
    T.sheet(w, lambda s, g: P(s, LO - 26, g), np.linspace(-A - 10, A + 10, 15), np.linspace(-B - 10, B + 10, 13), log, thick=12)
    w.part = "pipe"                                             # a crooked chimney, and what comes out of it
    path = [P(230, 640, -250), P(235, 760, -250), P(270, 850, -255), P(262, 930, -250)]
    T.stem(w, path, lambda t: 54, 9, 44, carved, thick=13)
    w.part = "smoke"
    f = lambda t: P(262 - 330 * t, 960 + 90 * math.sin(2.2 * t), -250 - 420 * t) + (S * math.cos(11 * t) + U * math.sin(11 * t)) * (16 + 60 * t)
    pts = [p for p in (f(t) for t in np.linspace(0, 1, 70)) if np.linalg.norm(p) < 1140]
    w.rod(W.resample(pts, 34), 34, 13, 34, moss, taper=lambda t: 1.3 - 0.6 * t)
    # the legs: one planted, one lifted
    w.part = "leg"
    leg(w, [P(-250, -520, -60), P(-262, -640, -30), P(-262, -740, 30), P(-255, -800, 20), P(-250, -900, -50), P(-250, -1030, -110)], carved, log, 0)
    leg(w, [P(250, -520, 40), P(268, -630, 130), P(275, -700, 250), P(272, -716, 330), P(265, -800, 400), P(262, -900, 440)], carved, log, 1)
    w.part = "feather"
    for z, base, go in ((-1, P(-255, -590, -45), -U), (1, P(260, -590, 85), W.unit(-U + G * 0.8))):
        for k in range(44):
            o = T.round_about(go, k * W.GOLDEN)
            h = W.unit(go + o * 0.55)
            w.plate(base + go * (170 * (k / 44) - 70) + o * (196 - 70 * k / 44) + h * 34, W.unit(o - h * (o @ h)), h, (44, 11, 96), moss)
    # and the old woman's mortar, with the pestle and the broom, empty for the moment
    w.part = "mortar"
    c = P(-830, 420, 330)
    ax = W.unit(U + S * 0.25 + G * 0.15)
    T.turned(w, c, ax, lambda v: (float(np.interp(v, [0, 0.10, 0.2, 0.3, 0.9, 1], [92, 92, 52, 88, 138, 150])), -130 + 260 * v), 14, 9, lambda i, j: carved if j in (0, 8) else log, thick=15)
    d = W.unit(ax * 0.8 + S * 0.6)
    w.rod([c + ax * 20 + d * t for t in np.linspace(0, 260, 7)], 34, 34, 43, carved, taper=lambda t: 0.8 + 0.9 * abs(t - 0.5))
    d = W.unit(-U * 0.45 - G * 0.9)
    b = c + S * -40 - G * 170
    w.rod([b + d * t for t in np.linspace(-170, 90, 7)], 16, 16, 43, log)
    for k in range(18):
        o = T.round_about(d, k * W.GOLDEN)
        h = W.unit(d + o * 0.30)
        w.plate(b + d * 96 + o * 12 + h * 62, o, h, (12, 9, 118), moss)
    for i in range(20):
        w.sow(P(-A + 70 + 900 * ((i * 0.618) % 1), LO + 2, 460 * math.sin(i * 1.7)), U, W.WATER)
    for d in T.spread(16, 86, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(640, -430, 900).tolist(), "target": P(0, -130, 0).tolist(), "fov": 110},
    "legs": {"pos": P(-90, -860, 880).tolist(), "target": P(0, -620, 60).tolist(), "fov": 100},
    "rafters": {"pos": P(-300, 560, -420).tolist(), "target": P(150, 500, 400).tolist(), "fov": 104},
    "mortar": {"pos": P(-660, 500, 900).tolist(), "target": P(-560, 290, 150).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Boots", "membrane": "Castlekeep", "cytoplasm": ("Broomcupboard", "layers"), "sky": "Foothills"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "LanternCap", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlowThreads", "element": "Space", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Wisp", "Time"), ("Beetle", "Mass"), ("Gecko", "Space"), ("TreeFrog", "Mass"), ("LeafInsect", "Time"))]
HIVES = []
