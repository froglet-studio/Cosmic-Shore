"""Superconductors on a twisted track of magnets: one track with half a turn in it, going right round the core, and four pucks of cold black stone riding it with nothing touching, one on top, one on its side, one hanging upside down underneath; the threads of the field pinned through them, and the cold pouring off them like milk.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "goesroundallnight"
SEED = 2611
NAME = "Give It a Push"
DESCRIPTION = "It is not on the track. Look along the side and you can see right under it. You make it very cold, you hold it where you want it, and you let go, and that is where it stays, a hand above the magnets, or a hand below them, it does not mind which. Something has it by a thousand little threads. Now give it a push. There is nothing to rub on, so it goes, and the track has half a turn in it, so once round and it is on the underneath, and twice round and it is back. It only stops when it warms up. Somebody has to go round after it with the flask."
ORIGIN = {
    "maker": "a school hall, a flask that smokes, one person in big gloves",
    "today": "the ninth time round, and nobody has gone to get their coat",
    "needs": "something very cold, and a lot of magnets glued down the same way up",
}
COLD, MIDDLE, OUTER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
R, HALF = 810.0, 205.0
TILT = 0.10
GAP = 196.0                                                                 # daylight under a puck, seen from the side


def lean(p):
    """The whole track leans towards the main camera, so that you see over its near edge."""
    c, s = math.cos(TILT), math.sin(TILT)
    return np.array([p[0], p[1] * c + p[2] * s, -p[1] * s + p[2] * c])


def frame(a):
    """Middle of the track, the way along it, the way across it and the way off it, at angle a. Half a turn in one lap."""
    o, s = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
    t = a / 2 + 0.35
    across = o * math.cos(t) + UP * math.sin(t)
    off = UP * math.cos(t) - o * math.sin(t)
    return lean(o * R), lean(s), lean(across), lean(off)


def track(w):
    n = 116
    for i in range(n):
        a = math.tau * i / n
        c, along, across, off = frame(a)
        for k in range(5):
            u = (k - 2) / 2 * HALF * 0.84
            p = c + across * u
            step = math.tau * (R + u * abs(math.cos(a / 2 + 0.35))) / n
            w.part = "magnets"
            w.plate(p, off, along, (72, 34 if k in (0, 2, 4) else 20, step * 0.82), OUTER if k in (0, 4) else MIDDLE if k == 2 else W.BLUE)
        if i % 4 == 0:                                                       # the two rails that hold it together
            for e in (-1, 1):
                w.part = "rail"
                w.plate(c + across * e * (HALF + 14), across, along, (52, 13, math.tau * R / n * 3.6), W.BLUE)


def puck(w, a, side, big, i):
    """One cold puck, wrapped in frost, a hand off the track on this side."""
    c, along, across, off = frame(a)
    off = off * side
    c = c + off * GAP
    L, B, H = 190 * big, 138 * big, 50 * big
    for z in (-1, 1):                                                        # the two faces, in slabs
        for x in range(-3, 4):
            wide = B * math.sqrt(max(0.05, 1 - (abs(x) / 3.7) ** 3))
            for y in (-1, 0, 1):
                p = c + along * x * L / 3.4 + across * y * wide * 0.66 + off * z * H
                w.part = "puck"
                w.plate(p, off, along, (wide * 0.62, 15, L / 3.4 * 0.92), W.BLUE if z == 1 and (x + y + i) % 5 == 0 else COLD)
    for k in range(22):                                                      # and the side of it
        t = math.tau * k / 22
        e = along * math.cos(t) * L * 1.06 + across * math.sin(t) * B * 1.04
        d = -along * math.sin(t) * L + across * math.cos(t) * B
        w.part = "puck"
        w.plate(c + e, np.cross(d, off), off, (np.linalg.norm(d) * math.tau / 22 * 0.9, 14, H * 1.7), COLD)
    for k in range(26):                                                      # frost standing off it, on the far face and the ends
        t = k * W.GOLDEN
        r = math.sqrt((k + 0.5) / 26)
        b = c + along * math.cos(t) * r * L + across * math.sin(t) * r * B + off * (H + 12)
        d = W.unit(off + 0.7 * (along * math.cos(t * 2.1) + across * math.sin(t * 1.7)))
        w.part = "frost"
        w.rod([b, b + d * (40 + 34 * ((k * 0.7549) % 1))], 11, 9, 40, W.BLUE)
    for x in (-2, -1, 0, 1, 2):                                              # the threads that hold it where it is
        for y in (-1, 1):
            b = c + along * x * L * 0.40 + across * y * B * 0.55 - off * (H + 14)
            e = b - off * (GAP - H - 46)
            m = (b + e) / 2 + along * x * 12 + across * y * 22
            w.part = "threads"
            w.rod([b, m, e], 10, 8, 26, MIDDLE if (x + y) % 2 else OUTER)
    for k in range(13):                                                      # the cold, pouring off and down
        t = math.tau * k / 13
        o = along * math.cos(t) * L + across * math.sin(t) * B
        out = W.unit(o - UP * (o @ UP) + 1e-6)
        s = c + o * 1.12 + off * (H * 0.5)
        fall = 150 + 90 * ((k * 0.7549 + i * 0.3) % 1)
        pts = [s + out * (70 * q ** 0.7 + 14 * math.sin(q * 7 + k)) - UP * fall * q ** 1.5 - along * 260 * q for q in np.linspace(0, 1, 9)]
        pts = [p for p in pts if 460 < np.linalg.norm(p) < 1140]
        if len(pts) > 2:
            w.part = "cold"
            w.rod(pts, 15, 10, 36, W.BLUE if k % 4 else COLD, normal=out)


def flask(w):
    """The flask, tipped over the puck on top, with the cold coming out of it."""
    c, along, across, off = frame(TOP)
    m = c + UP * 440 + along * 60
    axis = W.unit(np.array([0.86, 0.50, 0.10]))
    a, b = W.tangent_pair(axis)
    for j in range(7):
        r = (34, 46, 72, 78, 78, 78, 70)[j]
        for k in range(12):
            t = math.tau * k / 12
            d = a * math.cos(t) + b * math.sin(t)
            p = m + axis * 44 * j + d * r
            if np.linalg.norm(p) < 1145:
                w.part = "flask"
                w.plate(p, d, axis, (math.tau * r / 12 * 0.9, 12, 40), MIDDLE if j in (1, 3, 5) else W.BLUE)
    for k in range(5):
        s = m - axis * 26
        pts = [s + np.array([math.sin(k * 1.3) * 12 - 44 * q, -210 * q ** 1.4, math.cos(k * 1.3) * 12 + 14 * math.sin(5 * q + k)]) for q in np.linspace(0, 1, 8)]
        w.part = "cold"
        w.rod(pts, 16, 11, 30, COLD if k % 2 else W.BLUE)


TOP = math.radians(48)
PUCKS = [(TOP, 1 if frame(TOP)[3] @ UP > 0 else -1, 1.0), (math.radians(306), -1, 1.12), (math.radians(222), 1, 1.0), (math.radians(108), 1, 1.0)]


def build(w):
    track(w)
    for i, (a, side, big) in enumerate(PUCKS):
        puck(w, a, side, big, i)
    flask(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1080), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "puck", "flask", "magnets", "threads", "cold", "rail", "frost")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


def beside(n, back, out):
    c, along, across, off = frame(PUCKS[n][0])
    s = PUCKS[n][1]
    p = c - along * back + off * s * 175 + across * out
    return eye(p, c + off * s * 130, 88, off * s)


SHOTS = {
    "whole": eye([-60, 235, -1120], [110, 10, 0], 100),
    "under it": beside(1, 330, 330),
    "upside down": beside(2, 330, -330),
    "flask": eye(frame(TOP)[0] + np.array([330, 260, -480]), frame(TOP)[0] + UP * 230, 96),
}
PARTS = {"nucleus": "Everythingisfreshtoday", "membrane": "Heneedstogo", "cytoplasm": ("Filings", "layers"), "sky": "Circuitboard"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Space", 4), ("Tern", "Time", 4), ("Hare", "Charge", 3), ("Beetle", "Mass", 3))]
HIVES = []
