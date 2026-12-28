"""It went in at the wrist, folded up small, and now it is holding the door open.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "holdingthedooropen"
SEED = 2768
NAME = "Somebody Is Holding the Door Open"
DESCRIPTION = "The road to the heart had got narrow. It had been doing it for forty years, a bit of butter at a time, and he never noticed, till he went up the stairs with the shopping. So they went in at his wrist with a wire, and they watched it on a television. It had a very small cage on the end, squashed flat, with a balloon inside it. They blew up the balloon, and the cage opened out in diamonds and stayed. Then they let the balloon down and took it away. He was awake. He said that his chest felt as if somebody had got off it. The cage will be there for ever, with its elbows out."
SUBJECT = "A stent, a wire mesh tube opened by a balloon inside a blocked coronary artery to let the blood through, a heart attack, angioplasty."
ORIGIN = {
    "maker": "forty years of butter",
    "today": "he is sitting up and asking what is for tea",
    "needs": "somebody with a steady hand and a television",
}
CAGE, BLOOD, BUTTER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AX = W.unit([1.0, 0.30, -0.22])
A = W.unit(np.cross(AX, UP))
B = np.cross(A, AX)


def ring(x, f, r):
    return AX * x + (A * math.cos(f) + B * math.sin(f)) * r


def wide(x):
    """How wide the cage is here: open in the middle, and still folded up at the far end."""
    t = max(0.0, min(1.0, (x + 780) / 330.0))
    return 150 + 362 * (t * t * (3 - 2 * t))


def cage(w):
    """The cage, in diamonds, with its elbows out."""
    n, step = 18, 104.0
    for j in range(-9, 8):
        x0, x1 = step * j, step * (j + 1)
        for i in range(n):
            for e in (-1, 1):
                f0 = math.tau * (i + 0.5 * (j % 2)) / n
                f1 = f0 + e * math.pi / n
                a, b = ring(x0, f0, wide(x0)), ring(x1, f1, wide(x1))
                for k in range(3):
                    t = (k + 0.5) / 3
                    x, f = x0 + (x1 - x0) * t, f0 + (f1 - f0) * t
                    p = ring(x, f, wide(x))
                    if fits(p, 436, 1160):
                        w.part = "cage"
                        w.plate(p, ring(0, f, 1), b - a, (17, 19, np.linalg.norm(b - a) / 3 - 3), CAGE)
                if fits(a, 436, 1160) and e > 0:
                    w.part = "elbow"
                    w.plate(a + ring(0, f0, 15), ring(0, f0, 1), AX, (26, 13, 32), W.BLUE)


def road(w):
    """The road, cut open along the front, and the butter, which has been pushed back into the wall."""
    cut = math.atan2(float(B @ W.unit([0, 0.25, -1.0])), float(A @ W.unit([0, 0.25, -1.0])))
    for j in range(-17, 18):
        x = 62.0 * j
        for layer, r in ((0, 700), (1, 792)):
            n = int(math.tau * r / 66)
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                off = abs((f - cut + math.pi) % math.tau - math.pi)
                if off < (1.05 if layer == 0 else 1.22):
                    continue
                p = ring(x, f, r)
                if fits(p, 470, 1150):
                    w.part = "road" if layer == 0 else "outer road"
                    w.plate(p, ring(0, f, 1), AX, (math.tau * r / n - 5, 13, 57), BLOOD if layer == 0 and (i + j) % 4 else W.BLUE)
    rng = np.random.default_rng(40)
    put = []
    for _ in range(5000):
        x = rng.normal(40, 330)
        f = rng.uniform(0, math.tau)
        off = abs((f - cut + math.pi) % math.tau - math.pi)
        r = rng.uniform(34, 62)
        p = ring(x, f, 690 - r - 14)
        if off < 1.02 or not fits(p, 480, 1130) or any(np.linalg.norm(p - q) < 0.86 * (r + z) for q, z in put) or wide(x) + 22 > 690 - 2 * r - 14:
            continue
        put.append((p, r))
        for q in W.fibonacci(int(7 + r / 5)):
            if q @ ring(0, f, 1) < 0.45:
                k = int(7 + r / 5)
                w.part = "butter"
                w.plate(p + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(k), 12, r * 3.0 / math.sqrt(k)), BUTTER)


def cells(w):
    """And here they come, a bit out of breath: round, with a dent in both sides."""
    rng = np.random.default_rng(7)
    put = []
    for _ in range(7000):
        x = rng.uniform(-1050, 1050)
        side = rng.random() < 0.55
        f = rng.uniform(0, math.tau)
        r = rng.uniform(0, 420) if abs(x) > 620 else 470 + 0 * x
        p = ring(x, f, r)
        if abs(x) <= 620 or not fits(p, 530, 1090) or any(np.linalg.norm(p - q) < 142 for q in put):
            continue
        if x < 0 and r < 235:
            continue
        put.append(p)
        n = W.unit(rng.normal(size=3) + 0.6 * UP)
        a, b = W.tangent_pair(n)
        for m, (rr, h, k) in enumerate(((58, 0, 14), (42, 17, 11), (42, -17, 11), (16, 8, 5), (16, -8, 5))):
            for i in range(k):
                g = math.tau * i / k
                o = a * math.cos(g) + b * math.sin(g)
                w.part = "cell"
                w.plate(p + o * rr + n * h, W.unit(o + n * 0.0) if m == 0 else W.unit(n * np.sign(h) + 0.35 * o * (1 if m < 3 else -1)), np.cross(n, o), (24 if m else 27, 10, math.tau * rr / k - 2), BLOOD if m else W.BLUE)


def balloon(w):
    """The balloon, let down again, going back the way that it came, on its wire."""
    for k in range(9):
        x = -770 - 34 * k
        r = 62 * math.sin(math.pi * (0.12 + 0.80 * k / 8)) + 12
        for i in range(12):
            f = math.tau * i / 12
            q = r * (1 + 0.34 * math.cos(3 * f))
            p = ring(x, f, q)
            if fits(p, 440, 1165):
                w.part = "balloon"
                w.plate(p, ring(0, f, 1), AX, (math.tau * r / 12 - 1, 11, 30), BUTTER if i % 4 else W.BLUE)


def build(w):
    cage(w)
    balloon(w)
    cells(w)
    road(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "elbow", "cage", "balloon", "cell", "butter", "road", "outer road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 300, -1140], [0, 0, 0], 114),
    "cage": eye([-760, 260, -820], [-300, -40, 0], 100),
    "cells": eye([1040, 460, -240], [300, 60, -40], 100),
    "back": eye([-420, 900, 520], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Couldyougetthat", "membrane": "Hospital", "cytoplasm": ("Snowflake", "layers"), "sky": "Notbythehair"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
