"""A butterfly's tongue, rolled up over the flower it has just drunk from, with its tip still in the last of the nectar.

The tongue is made as two gutters, which the butterfly zips together with rows of tiny hooks on the day it comes out. What is left between
them is one long pipe, two and a third times round the core. Where the hooks have let go you can drop in from above.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "longdrink"
SEED = 773
NAME = "The Long Drink"
DESCRIPTION = "A butterfly's tongue, rolled up over the flower it has just drunk from. It is one pipe made of two halves zipped together. Drop in where the zip has come undone and race it all the way in, or dive down the throats of the flowers underneath."
ORIGIN = {
    "maker": "a flower that keeps its nectar deep, and the one animal that grew a tongue to match",
    "today": "grazers and flowers here are any grazer and any flower; no two have ever changed each other",
    "needs": "a flower whose throat grows deeper every time it is drained, and a grazer whose reach follows it",
}
TONGUE, FLOWER, SWEET = W.TEAMS
F = W.frame([0.16, 0.62, 0.77], [0.94, -0.33, 0.07])
TURNS = 2.33
R0, PITCH = 486.0, 186.0
RAD = 61.0


def go(p):
    return F @ np.asarray(p, float)


def spiral():
    pts = []
    for a in np.linspace(0, math.tau * TURNS, 700):
        r = R0 + PITCH * a / math.tau
        pts.append([r * math.cos(a), r * math.sin(a), 26 * math.sin(1.7 * a)])
    a0 = math.tau * TURNS
    for q in np.linspace(0.02, 1, 90):                          # then it lifts out of its own plane, up to the head
        a = a0 + 0.62 * q
        r = R0 + PITCH * TURNS + 10 * q
        pts.append([r * math.cos(a), r * math.sin(a), 26 * math.sin(1.7 * a0) * (1 - q) + 330 * q * q])
    return W.resample(np.array(pts), 35)


LINE = spiral()


def frame_at(i):
    P = LINE
    t = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
    up = np.array([0, 0, 1.0])
    up = W.unit(up - t * (up @ t))
    return t, up, np.cross(t, up)


def tongue(w):
    n = len(LINE)
    m = 11
    for i in range(n):
        t, up, s = frame_at(i)
        r = RAD * (0.80 + 0.20 * min(1, i / 12))
        undone = i > 8 and i % 41 in range(30, 38)
        w.part = "tongue"
        for j in range(1, m):
            a = math.tau * j / m
            if undone and j in (1, 2, m - 2, m - 1):
                continue
            v = up * math.cos(a) + s * math.sin(a)
            proud = 5 if i % 2 else 0                           # hoops, one proud and one not, so that it can bend
            w.plate(go(LINE[i] + v * (r + proud)), go(v), go(t), (math.tau * r / m * 0.93, 7, 31), TONGUE)
        if undone:
            if i % 41 in (30, 37):
                w.part = "gate"
                for j in range(12):
                    a = math.tau * j / 12
                    v = up * math.cos(a) + s * math.sin(a)
                    w.plate(go(LINE[i] + v * (r + 17)), go(v), go(np.cross(t, v)), (19, 15, math.tau * (r + 11) / 12 * 0.93), SWEET)
        else:
            w.part = "zip"                                       # hooks from the left and from the right, by turns
            for q in (-1, 1):
                w.plate(go(LINE[i] + up * (r + 4) + s * q * 8 + t * q * 9), go(up), go(s + t * 0.25), (13, 11, 31), W.BLUE)
        if i % 5 == 2:
            w.part = "peg"
            for q in (-1, 1):
                v = W.unit(s * q - up * 0.25)
                w.plate(go(LINE[i] + v * (r + 21)), go(t), go(v), (11, 11, 20), W.BLUE)
        if i % 31 == 12:
            w.sow(go(LINE[i] - up * (r + 12)), go(-up), W.CLIMB)
        if i % 41 == 20:
            w.sow(go(LINE[i] + W.unit(s * (1 if (LINE[i] @ s) > 0 else -1)) * (r + 12)), go(W.unit(s * (1 if (LINE[i] @ s) > 0 else -1))), W.LEDGE)


def head(w):
    """Two great eyes, a furred brow between them, and two long feelers with clubs at the end, held back over the coil."""
    t, up, s = frame_at(len(LINE) - 1)
    c = LINE[-1] + t * 92
    inward = -W.unit(np.array([c[0], c[1], 0]))
    side = W.unit(np.cross(t, up))
    for q in (-1, 1):
        e = c + side * q * 96 + t * 24 + up * 14
        look = W.unit(side * q * 0.8 - t * 0.5 + up * 0.3)
        w.part = "eye"
        x, y = W.tangent_pair(look)
        R = 92
        for row in range(7):
            th = 0.12 + 0.265 * row
            m = max(5, round(math.tau * R * math.sin(th) / 33))
            for j in range(m):
                a = math.tau * (j + 0.5 * (row % 2)) / m
                v = x * math.cos(a) + y * math.sin(a)
                g = look * math.cos(th) + v * math.sin(th)
                w.plate(go(e + g * R), go(g), go(v * math.cos(th) - look * math.sin(th)), (math.tau * R * math.sin(th) / m * 0.86, 9, 22), W.BLUE if row == 6 else SWEET)
        w.part = "feeler"
        pts = [e + up * (70 + 60 * u) + side * q * (20 + 60 * math.sin(math.pi * u)) + inward * (30 + 900 * u) + np.array([0, 0, 190 * math.sin(math.pi * u * 0.9)]) for u in np.linspace(0, 1, 42)]
        pts = [p for p in pts if 430 < np.linalg.norm(p) < 1150]
        w.rod([go(p) for p in pts], 13, 13, 24, W.BLUE)
        if len(pts) > 6:
            d = W.unit(pts[-1] - pts[-3])
            for k in range(6):
                f = (17, 25, 31, 33, 28, 17)[k]
                w.plate(go(pts[-1] + d * (14 + 17 * k)), go(up), go(d), (f, f, 15), SWEET)
    w.part = "fur"
    for i, g in enumerate(W.fibonacci(90)):
        if g @ W.unit(t * 0.75 + up * 0.5) < 0.05:
            continue
        w.plate(go(c + t * 20 + g * 58), go(np.cross(g, t + 0.1)), go(g + t * 0.4), (12, 8, 46), TONGUE if i % 3 else W.BLUE)


def floret(w, d, k):
    """One flower of the head: a throat you can fly down, five ribs in it, and five split petals at the mouth."""
    x, y = W.tangent_pair(d)
    top = 838 + 34 * math.sin(2.4 * k)
    prof = lambda u: 46 + 14 * u + 52 * u ** 5
    n = 11
    for i in range(n):
        u = (i + 0.5) / n
        h = 436 + (top - 436) * u
        r = prof(u)
        m = 10
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m + 0.3 * k
            v = x * math.cos(a) + y * math.sin(a)
            slope = (prof(u + 0.05) - prof(u - 0.05)) / (0.1 * (top - 436))
            w.part = "throat"
            w.plate(go(d * h + v * r), go(v - d * slope), go(d + v * slope), (math.tau * r / m * 0.90, 7, (top - 436) / n * 0.92), FLOWER)
    for j in range(5):
        a = math.tau * (j + 0.5) / 5 + 0.3 * k
        v = x * math.cos(a) + y * math.sin(a)
        s = np.cross(d, v)
        for i in range(5):
            u = (i + 0.5) / 5
            p = d * (top + 74 * math.sin(1.9 * u)) + v * (118 + 116 * u)
            t = W.unit(v * 116 + d * 74 * 1.9 * math.cos(1.9 * u))
            nrm = np.cross(s, t)
            wide = 62 * math.sin(math.pi * (0.24 + 0.72 * u)) ** 0.8
            w.part = "petal"
            for q in (-1, 1):
                w.plate(go(p + s * q * (wide * 0.27 + 5)), go(nrm + s * q * 0.18), go(t + s * q * 0.12), (wide * 0.50, 17, 25), SWEET)
            w.part = "line"                                      # a line down each petal, to show the way in
            w.plate(go(p), go(nrm), go(t), (9, 22, 23), W.BLUE)
        if j == k % 5:
            w.sow(go(d * (top + 74) + v * 200), go(d), W.BED)
        if j == (k + 2) % 5 and k % 2:
            w.sow(go(d * (top + 74) + v * 200), go(d), W.WATER)
    w.part = "stamen"
    for j in range(3):
        a = math.tau * j / 3 + k
        v = x * math.cos(a) + y * math.sin(a)
        w.rod([go(d * (top - 60 + 190 * u) + v * (54 + 26 * u + 14 * math.sin(3 * u))) for u in np.linspace(0, 1, 7)], 8, 8, 28, W.BLUE)
        w.plate(go(d * (top + 140) + v * 88), go(v), go(d), (19, 19, 34), SWEET)


def drops(w):
    """Nectar that never got as far as the tip."""
    rng = np.random.default_rng(SEED)
    made = []
    for _ in range(3000):
        if len(made) == 26:
            break
        c = W.unit(rng.normal(size=3)) * rng.uniform(560, 1080)
        if c[2] < 120 or c[2] > 760 or any(np.linalg.norm(c - m) < 190 for m in made) or np.linalg.norm(LINE - c, axis=1).min() < 150:
            continue
        made.append(c)
        r = float(rng.uniform(20, 38))
        d = W.unit(c)
        x, y = W.tangent_pair(d)
        w.part = "drop"
        for row in range(4):
            th = 0.45 + 0.75 * row
            m = max(4, round(math.tau * r * math.sin(th) / 27))
            for j in range(m):
                a = math.tau * (j + 0.5 * (row % 2)) / m
                v = x * math.cos(a) + y * math.sin(a)
                g = d * math.cos(th) + v * math.sin(th)
                w.plate(go(c + g * r), go(g), go(v * math.cos(th) - d * math.sin(th)), (math.tau * r * math.sin(th) / m * 0.84, 10, r * 0.62), SWEET)


def florets():
    out = []
    for g in W.fibonacci(46):
        if g[2] < -0.42:
            out.append(g)
    return out


def build(w):
    tongue(w)
    head(w)
    for k, d in enumerate(florets()):
        floret(w, d, k)
    drops(w)
    land.first(w, "gate", "zip", "eye", "line")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


_i = 41 * 2 + 26
_t, _u, _s = frame_at(_i)
_h = LINE[-1]
_d = florets()[3]
SHOTS = {
    "whole": eye((120, -900, 860), (0, 0, -40), 100, (0, 1, 0.4)),
    "pipe": eye(LINE[_i], LINE[_i + 7], 100, _u),
    "zip": eye(LINE[_i] + _u * 190 - _t * 120, LINE[_i + 8], 92, _u),
    "head": eye(_h * 0.72 + np.array([0, 0, 420]) + np.cross(W.unit(_h), [0, 0, 1]) * 120, _h * 1.02 + np.array([0, 0, 30]) - np.cross(W.unit(_h), [0, 0, 1]) * 90, 84),
    "flowers": eye(_d * 1130 + W.tangent_pair(_d)[0] * 260, _d * 700 - W.tangent_pair(_d)[0] * 130, 96, W.tangent_pair(_d)[1]),
}
PARTS = {"nucleus": "Butterflybush", "membrane": "Snails", "cytoplasm": ("Meadow", "streams"), "sky": "Wildflowers"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.3},
    {"species": "Hibiscus", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.25},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Hummingbird", "Mass"), ("Moth", "Space"), ("Wasp", "Time"))]
HIVES = []
