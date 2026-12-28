"""A fortune ball, the kind that you shake: dark blue water in a black ball, a window underneath, and the core as the many-sided answer that floats up to it.

Every face has something on it. Only one can press flat against the glass, and there is always a bubble in the way.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "askagain"
SEED = 1741
NAME = "Ask It Something Else"
DESCRIPTION = "Will it rain on Saturday. Does he like me. Is there a point. You are supposed to ask it out loud, and shake it, and turn it over and wait, and then something with a great many sides comes up out of the dark and leans one of them against the window. It has twenty answers, and ten are yes. The core is the thing with the answers on it. Go round it in the ink, read what you like, and come out by the window past the bubble. If you did not care for what it said, nobody was counting. Shake it again."
ORIGIN = {
    "maker": "a man in Cincinnati whose mother told fortunes",
    "today": "it is thinking about it",
    "needs": "a core that is asked things and comes up to the window with an answer",
}
SHELL, ANSWER, INK = W.TEAMS
WIN = W.unit([0.22, 0.10, 0.97])                                             # the window
UP = np.array([0.0, 1.0, 0.0])
S = W.unit(np.cross(UP, WIN))
T = np.cross(WIN, S)
PHI = (1 + 5 ** 0.5) / 2


def shell(w):
    """The black ball, in tiles, with a round window that has a thick stepped frame, and the seam where the halves meet."""
    R = 1040.0
    n = int(4 * math.pi * R * R / 118 ** 2)
    for k, d in enumerate(W.fibonacci(n)):
        c = float(d @ WIN)
        if c > 0.60:
            continue
        u = W.unit(np.cross(WIN, d) + 1e-6)
        w.part = "shell"
        w.plate(d * R, d, u, (106, 9, 106), W.BLUE if abs(float(d @ T) + 0.15) < 0.05 else SHELL)
    for q, (r, h) in enumerate(((770, 752), (716, 772), (662, 742), (640, 690), (640, 640))):
        m = int(math.tau * r / 70)
        for j in range(m):
            a = math.tau * (j + 0.5 * (q % 2)) / m
            o = S * math.cos(a) + T * math.sin(a)
            p = WIN * h + o * r
            if np.linalg.norm(p) < 1130:
                w.part = "frame"
                w.plate(p, WIN if q < 3 else -o, np.cross(WIN, o), (50, 20, math.tau * r / m * 0.93), W.BLUE if q == 1 else SHELL)


def answers(w):
    """Twenty faces standing off the core, each a triangle of bars with its own mark on it, the one at the window nearly flat to it."""
    V = []
    for a in (-1, 1):
        for b in (-PHI, PHI):
            V += [(0, a, b), (a, b, 0), (b, 0, a)]
    V = [W.unit(np.array(v, float)) for v in V]
    F = [(i, j, k) for i in range(12) for j in range(i) for k in range(j)
         if all(np.linalg.norm(V[x] - V[y]) < 1.06 for x, y in ((i, j), (j, k), (i, k)))]
    c0 = W.unit(sum(V[i] for i in F[0]))
    ax = np.cross(c0, WIN)
    s, c = float(np.linalg.norm(ax)), float(c0 @ WIN)
    ax = ax / s
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    M = np.eye(3) + s * K + (1 - c) * K @ K
    V = [M @ v for v in V]
    R = 660.0
    for q, f in enumerate(F):
        P = [V[i] * R for i in f]
        mid = sum(P) / 3
        n = W.unit(mid)
        for i in range(3):                                                   # the edge of the face, drawn in a little
            a, b = mid + (P[i] - mid) * 0.90, mid + (P[(i + 1) % 3] - mid) * 0.90
            L = [a + (b - a) * t for t in np.linspace(0.02, 0.98, 10)]
            inn = W.unit(mid - (a + b) / 2)
            for x, y in zip(L[:-1], L[1:]):
                w.part = "face"
                w.plate((x + y) / 2, n, y - x, (30, 20, float(np.linalg.norm(y - x)) * 0.95), ANSWER)
        e = W.unit(P[0] - mid)
        g = np.cross(n, e)
        for r in range(4):                                                   # what it says: lines of short words
            wide = (60, 120, 170, 210)[r]
            y = 128 - 62 * r
            m = max(1, int(wide / 46))
            for j in range(m):
                if (q * 5 + r * 3 + j) % 5 == 0 and m > 1:
                    continue
                w.part = "word"
                w.plate(mid + e * y + g * (j - (m - 1) / 2) * 50 - n * 4, n, g, (22, 14, 40), W.BLUE)


def ink(w):
    """Dark water, still going round from the shaking: long curved streaks in shells between the core and the wall."""
    rng = np.random.default_rng(SEED)
    axis = W.unit([0.30, 0.92, -0.20])
    u, v = W.tangent_pair(axis)
    for k in range(64):
        lat = rng.uniform(-1.05, 1.05)
        r = rng.uniform(790, 935)
        a0, ln = k * 2.39996, rng.uniform(0.5, 1.25)
        P = []
        for t in np.linspace(0, 1, 30):
            la = lat + 0.16 * math.sin(3 * t + k)
            a = a0 + ln * t
            P.append((axis * math.sin(la) + (u * math.cos(a) + v * math.sin(a)) * math.cos(la)) * (r + 20 * math.sin(5 * t)))
        L = W.resample(np.array(P), 66)
        for i in range(len(L) - 1):
            p = (L[i] + L[i + 1]) / 2
            if float(W.unit(p) @ WIN) > 0.70:
                continue
            taper = math.sin(math.pi * (i + 1) / (len(L) + 1)) ** 0.6
            w.part = "ink"
            w.plate(p, W.unit(p), L[i + 1] - L[i], (54 * taper + 8, 17, 62), W.BLUE if k % 6 == 0 else INK)


def bubble(w):
    """The bubble at the window that you have to tilt it to get rid of, and its children."""
    for k, (x, y, z, r) in enumerate(((330, 330, 770, 118), (150, 430, 760, 52), (480, 170, 740, 44), (60, 350, 800, 30))):
        c = S * x + T * y + WIN * z
        for ax in (WIN, S, T):
            w.part = "bubble"
            w.ring(c, ax, r, 11, 18, max(8, int(r / 6)), INK if ax is WIN else W.BLUE)


def build(w):
    bubble(w)
    answers(w)
    shell(w)
    ink(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bubble", "word", "face", "frame", "shell", "ink")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(WIN * 1165, UP * 0, 112),
    "inside": eye(S * 800 + WIN * 380 + UP * 120, -S * 200 - WIN * 60, 108),
    "answer": eye(WIN * 900 - S * 380 - T * 160, WIN * 520, 100),
    "behind": eye(-WIN * 780 + S * 420 + UP * 160, WIN * 200, 110),
}
PARTS = {"nucleus": "Satonawall", "membrane": "Roundandup", "cytoplasm": ("Toasting", "streams"), "sky": "Callboxes"}
FLORA = [
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tripos", "Charge", 3), ("Ray", "Space", 3), ("Cobra", "Mass", 1), ("Glasscud", "Time", 4))]
HIVES = []
