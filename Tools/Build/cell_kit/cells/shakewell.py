"""A can of spray paint, being shaken: the core is the ball that rattles, paint swings after it, and a thin straw goes up to the nozzle and out as a cloud.

The paint settles if it is left. The ball is only there to be thrown about in it, and it is the only part that anybody remembers.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "shakewell"
SEED = 1733
NAME = "Shake for One Minute"
DESCRIPTION = "Clack, clack, clack, clack. You are supposed to do it for a minute and nobody ever has. The core is the ball. It has no other job. It is thrown to the top of the can and it is thrown to the bottom of the can, and the paint goes after it in one long sheet, and gets there just as it is leaving. Come round with the paint. Then find the straw, go up it, and come out of the nozzle as a million small drops, all going the same way, towards a wall that somebody has permission to paint. They do have permission. They have a letter."
ORIGIN = {
    "maker": "a painter, on a ladder, with a letter",
    "today": "it has been shaken for eleven seconds",
    "needs": "a tin that is kept awake by something thrown about inside it",
}
TIN, PAINT, STRAW = W.TEAMS
AX = W.unit([0.36, 0.90, 0.10])
FRONT = np.array([0.0, 0.0, 1.0])
S = W.unit(np.cross(AX, FRONT))
T = np.cross(S, AX)                                                          # towards us, more or less
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def tin(w):
    """The can with its near side taken off: a wall, a rolled seam, a floor that is pushed in, and a shoulder up to the neck."""
    R = 790.0
    prof = [(R, h) for h in range(-660, 480, 88)] + [(R - 60, 540), (R - 170, 610), (R - 300, 668), (R - 420, 710)]
    for i in range(len(prof) - 1):
        (r0, h0), (r1, h1) = prof[i], prof[i + 1]
        r, h = (r0 + r1) / 2, (h0 + h1) / 2
        g = W.unit(np.array([r1 - r0, h1 - h0], float))
        ln = math.hypot(r1 - r0, h1 - h0)
        m = int(math.tau * r / 92)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            c = (a + math.pi) % math.tau - math.pi
            if abs(c) < 1.02 + 0.10 * math.sin(h / 90):
                continue
            o = at(a, 1.0)
            al = o * g[0] + AX * g[1]
            p = at(a, r, h)
            if 450 < np.linalg.norm(p) < 1130:
                w.part = "tin"
                w.plate(p, np.cross(al, np.cross(AX, o)), al, (math.tau * r / m * 0.94, 9, ln * 0.94), W.BLUE if i in (1, 6, 12, 13) or abs(abs(c) - math.pi) < 0.06 else TIN)
    for r in (120, 215, 310, 405, 500, 595, 690):                            # the floor, a dome pushed up into the can
        m = max(6, int(math.tau * r / 90))
        h = -600 - 130 * (r / 690) ** 2 + 10
        for j in range(m):
            a = math.tau * j / m + r
            p = at(a, r, h)
            if 450 < np.linalg.norm(p) < 1130:
                w.part = "floor"
                w.plate(p, W.unit(AX + at(a, 0.35)), np.cross(AX, at(a, 1.0)), (86, 10, math.tau * r / m * 0.92), TIN if r % 2 else W.BLUE)


def paint(w):
    """The paint: a sheet thrown up one side, over the ball and down the other, breaking into fingers at its edge."""
    for band in range(9):
        off = (band - 4) * 74.0
        lag = 0.10 * abs(band - 4)
        n = 66
        for i in range(n):
            t = i / (n - 1)
            b = -2.25 + (4.35 - lag * 2.2) * t                                 # how far over the ball
            r = 520 + 46 * math.sin(3 * t * math.pi + band * 0.4) + 90 * t ** 2
            tear = 0.80 + 0.17 * math.sin(band * 2.1)
            if t > tear:
                continue
            o = -S * math.cos(b) + AX * math.sin(b)
            p = o * r + T * (150 - 60 * math.sin(2 * t + 1)) + T * off
            if not 460 < np.linalg.norm(p) < 1110 or np.linalg.norm(p - AX * float(p @ AX)) > 770:
                continue
            nn = W.unit(o + T * 0.10 * (band - 4))
            tt = S * math.sin(b) + AX * math.cos(b)
            w.part = "paint"
            w.plate(p, nn, tt, (70, 19, (r * 4.35 / n) * 0.97), W.BLUE if band in (1, 7) else PAINT)
        for q in range(4):                                                   # the finger ends: drops coming off
            b = -2.25 + (4.35 - lag * 2.2) * (tear + 0.03 + 0.05 * q)
            r = 610 + 40 * q
            o = -S * math.cos(b) + AX * math.sin(b)
            p = o * r + T * 110 + T * off
            if 460 < np.linalg.norm(p) < 1090:
                w.part = "drop"
                w.plate(p, o, S * math.sin(b) + AX * math.cos(b), (44 - 8 * q, 28 - 4 * q, 52 - 8 * q), PAINT)


def straw(w):
    """The dip tube, bent at the bottom as they always are, the valve, the button, and what comes out of it."""
    P = [at(2.55, 500 + 60 * math.sin(t * 2), -560 + 1140 * t) * 1.0 for t in np.linspace(0, 1, 26)]
    P = [p if i < 20 else p * (1 - (i - 19) / 7) + AX * 700 * (i - 19) / 7 for i, p in enumerate(P)]
    L = W.resample(np.array(P), 48)
    for i in range(len(L) - 1):
        p = (L[i] + L[i + 1]) / 2
        if 470 < np.linalg.norm(p) < 1110:
            w.part = "straw"
            w.ring(p, W.unit(L[i + 1] - L[i]), 50, 17, 41, 8, W.BLUE if i % 5 == 4 else STRAW)
    for i in range(5):
        w.part = "button"
        w.ring(AX * (760 + 44 * i), AX, (120, 74, 74, 128, 118)[i], 26, 40, (16, 10, 10, 16, 14)[i], STRAW if i != 1 else W.BLUE)
    rng = np.random.default_rng(SEED)
    way = W.unit(-S * (1 if S[0] > 0 else -1) + AX * 0.05)
    n0 = AX * 915 + way * 130
    u, v = W.tangent_pair(way)
    for k in range(230):                                                     # the cloud, which is a cone of drops
        d = 60 + 640 * (k / 230) ** 0.8
        a, q = k * 2.39996, math.sqrt(rng.random())
        p = n0 + way * d + (u * math.cos(a) + v * math.sin(a)) * q * (14 + 0.42 * d) - UP * 60 * (d / 600) ** 2
        if 500 < np.linalg.norm(p) < 1135:
            s = 15 + 24 * d / 700 * rng.uniform(0.6, 1.2)
            w.part = "mist"
            w.plate(p, u, W.unit(p - n0), (s, s * 0.8, s * 1.7), W.BLUE if k % 5 == 0 else STRAW)


def build(w):
    straw(w)
    paint(w)
    tin(w)
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, UP, 240)
    for k, p in enumerate(e.places(34, 28, 80, low=520)):
        n = W.unit(rng.normal(size=3))
        if float(p @ T) > 420:                                               # nothing in front of the way in
            continue
        w.part = "speck"
        w.plate(p, n, W.tangent_pair(n)[0], (24, 20, 30), PAINT if k % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "straw", "button", "paint", "drop", "tin", "floor", "mist", "speck")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(T * 1140 + AX * 120, AX * 60, 116),
    "wave": eye(T * 700 + S * 620 + AX * 420, AX * 100, 106),
    "nozzle": eye(T * 760 + AX * 830, AX * 760, 100),
    "straw": eye(T * 420 - S * 160 + AX * 700, at(2.55, 480, -200), 104),
}
PARTS = {"nucleus": "Thismaytakesometime", "membrane": "School", "cytoplasm": ("Kitchen", "streams"), "sky": "Jugglers"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Chameleon", "Space", 2), ("Squid", "Time", 3), ("Raccoon", "Mass", 1), ("Beetle", "Charge", 4))]
HIVES = []
