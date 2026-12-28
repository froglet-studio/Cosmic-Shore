"""Six swinging cradles: five balls hung in a row from a frame, one out at one end, and the knock on its way through the rest.

Each cradle is caught at a different moment. The three in the middle never move, and yet everything goes through them.
"""
import math

import numpy as np

import land
import world as W

KEY = "cradle"
SEED = 733
NAME = "Pass It On"
DESCRIPTION = "Six cradles of hanging balls, each caught at a different part of the swing. Three balls in every row never move, though everything passes through them, and so can you."
ORIGIN = {
    "maker": "neighbours that pass a push along without ever moving house",
    "today": "a push here stops at the first thing it meets (ECOSYSTEM 41.3)",
    "needs": "bodies that hand on everything they are given",
}
B = W.frame([0.62, 0.5, 0.6], [0.7, -0.7, -0.2])
SITES = [W.unit(B @ np.array(v, float)) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
#         how far the first and the last ball are out, a sixth of a beat apart
SWING = [(-0.86, 0.0), (-0.46, 0.0), (0.0, 0.0), (0.0, 0.46), (0.0, 0.86), (0.0, 0.62)]
BALL, HANG, TOP = 60.0, 262.0, 390.0


def place(k):
    d = SITES[k]
    a, b = W.tangent_pair(d)
    e = 1.3 * k + 0.7
    x = a * math.cos(e) + b * math.sin(e)
    return d * 520, x, d, np.cross(x, d)


def ball(w, c, ax, side, team, band):
    """A hollow ball with a wide opening at each end of its row, so that the row is one tunnel."""
    third = np.cross(ax, side)
    n = 12
    for j, t in enumerate((0.78, 1.18, 1.57, 1.96, 2.36)):
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = ax * math.cos(t) + (side * math.cos(e) + third * math.sin(e)) * math.sin(t)
            r = BALL * math.sin(t)
            w.plate(c + o * BALL, o, np.cross(ax, o), (21, 8, 2 * r * math.tan(math.pi / n) * 0.93), band if j == 2 else team)


def cradle(w, k):
    c, x, up, z = place(k)
    team, trim, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    half, wide = 5 * BALL + 34, 138.0
    w.part = "frame"
    for s in (-1, 1):
        w.rod([c - x * half + up * TOP + z * s * wide, c + x * half + up * TOP + z * s * wide], 18, 18, 58, team)
        for g in (-1, 1):
            w.rod([c + x * g * (half + 4) + z * s * wide + up * (TOP - 14), c + x * g * (half + 4) + z * s * (wide + 10) - up * 48], 18, 18, 58, team)
    w.part = "base"
    for i in range(13):
        for j in (-1, 0, 1):
            p = W.unit(c + x * (i - 6) * 56 + z * j * 96)
            w.plate(p * 466, p, x, (90, 12, 52), W.BLUE if abs(i - 6) < 6 and j == 0 else team)
    first, last = SWING[k]
    for i in range(5):
        t = first if i == 0 else last if i == 4 else 0.0
        hang = c + x * (i - 2) * 2.06 * BALL + up * TOP
        down = -up * math.cos(t) + x * math.sin(t)
        m = hang + down * HANG
        along = np.cross(z, -down)
        w.part = "ball"
        ball(w, m, along, z, third if t else trim, team)
        w.part = "string"
        for s in (-1, 1):
            a, b = m - down * (BALL + 6) + z * s * 16, hang + z * s * (wide - 14)
            w.rod([a, b], 7, 7, 44, W.BLUE)
        if t:                                                    # where it has just been
            w.part = "arc"
            for q in range(1, 9):
                f = t * q / 9.5
                if abs(t - f) * HANG < BALL + 24:
                    continue
                r = -up * math.cos(f) + x * math.sin(f)
                p = hang + r * (HANG + BALL + 26)
                w.plate(p, r, np.cross(z, r), (44 * q / 9 + 6, 6, abs(t) * HANG / 9.5 * 1.05), third)
    w.part = "knock"                                             # the push, going through the ones that stand still
    for q in range(4):
        p = c + x * ((q - 1.5) * 2.06 * BALL) + up * (TOP - HANG)
        for i in range(12):
            e = math.tau * (i + 0.5) / 12
            o = up * math.cos(e) + z * math.sin(e)
            w.plate(p + o * (76 + 7 * q), x, np.cross(x, o), (9, 6, 34 + 3 * q), third)
    w.sow(c + up * (TOP + 12) + z * wide, up, W.BASKET)
    w.sow(c + up * (TOP + 12) - z * wide, up, W.LEDGE)
    for s in (-1, 1):
        p = W.unit(c + z * s * 210 + x * 70 * s)
        w.sow(p * 461, p, (W.BED, W.CLIMB)[s > 0])


def ripples(w):
    """The knock in the ground: rings spreading from under every cradle until they meet the next one's."""
    w.part = "ripple"
    for j, r in enumerate((0.42, 0.50, 0.58, 0.67, 0.76)):
        for k, d in enumerate(SITES):
            a, b = W.tangent_pair(d)
            m = round(math.tau * 452 * math.sin(r) / 46)
            for i in range(m):
                e = math.tau * i / m
                p = d * math.cos(r) + (a * math.cos(e) + b * math.sin(e)) * math.sin(r)
                if any(q != k and p @ s > d @ p + 0.012 for q, s in enumerate(SITES)):
                    continue
                w.plate(p * (452 + 5 * math.cos(j * math.pi)), p, np.cross(d, p), (30, 7, math.tau * 452 * math.sin(r) / m * 0.93), W.TEAMS[(k + 2) % 3] if j in (0, 3) else W.BLUE)
                if (i + 7 * j) % 31 == 0:
                    w.sow(p * 462, p, W.WATER)


def build(w):
    for k in range(6):
        cradle(w, k)
    ripples(w)
    land.first(w, "ball", "string", "knock", "frame")


def by(k, a, h, t, ta, th, tt, fov=84):
    c, x, up, z = place(k)
    return {"pos": (c + x * a + up * h + z * t).tolist(), "target": (c + x * ta + up * th + z * tt).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "swing": by(0, 60, 210, 520, -40, 170, 0),
    "tunnel": by(1, 400, 140, 10, 0, 128, 0, 88),
    "other": by(4, 330, 300, 400, 60, 170, 0, 86),
    "low": by(3, -330, 60, 330, 40, 150, 0, 92),
}
PARTS = {"nucleus": "Rockinghorse", "membrane": "Highbridge", "cytoplasm": ("Newarrival", "layers"), "sky": "Clockface"}
FLORA = [
    {"species": "Lupin", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 5), ("Hare", "Mass", 4), ("Hummingbird", "Charge", 4), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Crane", "Space", 3))]
HIVES = []
