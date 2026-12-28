"""The back wheel of a bicycle in the middle of changing gear: a stack of cogs round the core and a chain half way from one to the next.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onahill"
SEED = 1951
NAME = "You Should Have Changed Down Before the Hill"
DESCRIPTION = "Somebody has said that already, from the top, where they are having a biscuit. The core is the hub. There are seven cogs on it, small ones and larger ones, and the chain wants to be on the one next door. It has been told. It is half on and half off, and climbing up the teeth sideways, and there is a noise coming out of it like a drawer full of forks. Go along the chain, over one roller and under the next, down through the two little wheels that keep it tight, and back round. Keep pedalling. Whatever you do, do not stop pedalling. Do not stand up. They are putting the biscuits away now."
ORIGIN = {
    "maker": "a hundred and fourteen links that do not agree",
    "today": "it is one in six, and it gets steeper after the bend",
    "needs": "a road made of links that has come off one track and has not got to the next",
}
COG, FRAME, CHAIN = W.TEAMS
AX = W.unit([0.62, 0.20, 0.76])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])
PITCH = 74.0
COGS = [(470 + 0.0 + 47 * k, 300 - 96 * k) for k in range(7)]


def at(a, r, h=0.0):
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


def ok(p, lo=446, hi=1130):
    return lo < np.linalg.norm(p) < hi


def cogs(w):
    """Seven cogs, each with a rim, arms cut out of it, and teeth."""
    for k, (R, h) in enumerate(COGS):
        m = int(math.tau * R / PITCH)
        for j in range(m):
            a = math.tau * (j + 0.5) / m
            p = at(a, R - 8, h)
            if ok(p):
                w.part = "cog"
                w.plate(p, AX, at(a + math.pi / 2, 1.0), (44, 13, math.tau * R / m * 0.94), W.BLUE if k % 2 else COG)
            p = at(a, R + 36, h)
            if ok(p):
                w.part = "tooth"
                w.plate(p, AX, at(a, 1.0), (34, 13, 44), COG)
            if j % 6 < 2 and R > 545:
                for i in range(int((R - 470) / 52)):
                    q = at(a, R - 60 - 52 * i, h)
                    if ok(q):
                        w.part = "cog"
                        w.plate(q, AX, at(a, 1.0), (58, 10, 50), COG)


def links(w, P, first=0):
    """The chain along P (its rollers are at the points): two side plates to a link, wide pair then narrow pair, and a roller at each pin."""
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        g = W.unit(b - a)
        side = W.unit(AX - g * float(AX @ g))
        n = np.cross(g, side)
        wide = (i + first) % 2 == 0
        for s in (-1, 1):
            c = (a + b) / 2 + side * s * (48 if wide else 34)
            if ok(c):
                w.part = "chain"
                w.plate(c, side, g, (58, 11, np.linalg.norm(b - a) * (1.12 if wide else 0.86)), CHAIN if wide else W.BLUE)
        for e in range(3):
            f = math.tau * e / 3
            c = a + (g * math.cos(f) + n * math.sin(f)) * 11
            if ok(c):
                w.part = "roller"
                w.plate(c, g * math.cos(f) + n * math.sin(f), side, (24, 9, 58), CHAIN)


def walk(path):
    """Points one link apart along a path given as a fine line."""
    path = np.asarray(path, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    n = int(s[-1] / PITCH)
    return np.array([[np.interp(k * PITCH, s, path[:, q]) for q in range(3)] for k in range(n + 1)])


JA, JB = (-1.32, 830.0), (-1.72, 1000.0)


def chain(w):
    """In from the left along the top, round the cogs from the fourth to the fifth, climbing, then down through the two small wheels and away."""
    R0, h0 = COGS[3]
    R1, h1 = COGS[4]
    path = []
    top = at(math.pi / 2, R0 + 34, h0)
    for t in np.linspace(1, 0, 60)[:-1]:
        path.append(top + S * -1000 * t + AX * (-40 * t))
    for t in np.linspace(0, 1, 200):
        a = math.pi / 2 - math.radians(196) * t
        k = min(1.0, max(0.0, (t - 0.34) / 0.3))
        k = k * k * (3 - 2 * k)
        lift = 30 * math.sin(math.pi * min(1.0, max(0.0, (t - 0.3) / 0.38)))   # riding up on top of the teeth
        path.append(at(a, R0 + (R1 - R0) * k + 34 + lift, h0 + (h1 - h0) * k))
    ca, cb = at(JA[0], JA[1], h1), at(JB[0], JB[1], h1)
    a0 = path[-1]
    for t in np.linspace(0, 1, 60)[1:]:                                      # an S round the two small wheels
        a = a0
        b = ca + S * 125 + T * 40
        path.append(a * (1 - t) + b * t)
    for f in np.linspace(0.30, -2.5, 40):
        path.append(ca + (S * math.cos(f) + T * math.sin(f)) * 118)
    for f in np.linspace(0.62, 3.6, 40)[::1]:
        path.append(cb + (S * math.cos(math.pi - f - 0.6) + T * math.sin(math.pi - f - 0.6)) * 0.0 + (S * math.cos(1.0 + f) + T * math.sin(1.0 + f)) * 104)
    last = path[-1]
    for t in np.linspace(0, 1, 40)[1:]:
        path.append(last + S * -720 * t + T * 130 * t)
    links(w, walk(path))


def cage(w):
    """The arm that holds the two small wheels: toothed wheels, a plate each side with a slot, a pivot with a spring, and a cable."""
    h = COGS[4][1]
    cs = [at(JA[0], JA[1], h), at(JB[0], JB[1], h)]
    for q, c in enumerate(cs):
        for j in range(11):
            f = math.tau * j / 11
            d = S * math.cos(f) + T * math.sin(f)
            for r, long in ((36, 40), (74, 30)):
                if ok(c + d * r):
                    w.part = "jockey"
                    w.plate(c + d * r, AX, d, (math.tau * r / 11 * (0.9 if r < 50 else 0.55), 24, long), FRAME if r < 50 else W.BLUE)
    d = W.unit(cs[1] - cs[0])
    v = np.cross(AX, d)
    span = np.linalg.norm(cs[1] - cs[0])
    for s in (-1, 1):
        for i in range(9):
            x = -120 + (span + 240) * i / 8
            for j in (-1, 1):
                p = cs[0] + d * x + v * j * 34 + AX * s * 74
                if ok(p):
                    w.part = "cage"
                    w.plate(p, AX, d, (58, 12, (span + 240) / 8 * 0.93), FRAME)
    for i in range(9):                                                       # the body, back up to the frame
        t = i / 8
        c = cs[0] * (1 - t) + at(-0.62, 900, h - 230) * t + AX * -(120 + 60 * math.sin(math.pi * t))
        for j in range(-1, 2):
            p = c + v * j * 62
            if ok(p):
                w.part = "body"
                w.plate(p, AX, W.unit(at(-0.62, 900) - cs[0]), (58, 26, 64), W.BLUE if j == 0 else FRAME)


def wheel(w):
    """Spokes behind it, crossing, and two tubes of the frame meeting at the hub."""
    h0 = COGS[6][1] - 150
    for k in range(28):
        a = math.tau * k / 28
        b = a + (0.62 if k % 2 else -0.62)
        p0, p1 = at(a, 300, h0), at(b, 1040, h0 + (26 if k % 2 else -26))
        n = 13
        g = W.unit(p1 - p0)
        for i in range(n):
            p = p0 + (p1 - p0) * (i + 0.5) / n
            if ok(p):
                w.part = "spoke"
                w.plate(p, AX, g, (11, 9, np.linalg.norm(p1 - p0) / n * 0.96), W.BLUE if k % 4 < 2 else FRAME)
    for a in (2.62, 3.32):
        for i in range(9):
            r = 480 + 74 * i
            for e in range(7):
                f = math.tau * e / 7
                d = at(a + math.pi / 2, 1.0) * math.cos(f) + AX * math.sin(f)
                p = at(a, r, 520) + d * 46
                if ok(p) and r < 960:
                    w.part = "tube"
                    w.plate(p, d, at(a, 1.0), (math.tau * 46 / 7 * 0.92, 11, 70), W.BLUE if i in (2, 3) else FRAME)


def build(w):
    chain(w)
    cage(w)
    cogs(w)
    wheel(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "roller", "chain", "jockey", "cage", "tooth", "cog", "body", "tube", "spoke")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(AX * 640 + S * 890 + UP * 60, UP * -40, 116),
    "climb": eye(at(0.45, 1000, 420), at(0.2, 560, -40), 100),
    "small": eye(at(-1.0, 960, 620), at(-1.4, 700, -80), 104),
    "behind": eye(AX * -1080 + UP * 220, UP * -40, 112),
}
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Clocktower", "cytoplasm": ("Horology", "streams"), "sky": "Launchpads"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Swift", "Space", 5), ("Grasshopper", "Charge", 4), ("Camel", "Mass", 1))]
HIVES = []
