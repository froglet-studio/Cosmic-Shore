"""Spinning tops on a round floor, each leaning as it goes, with the line it has drawn curling away behind its point.

A top that spins fast stands up straight and draws a small tight curl. As it tires it leans, and its curl opens out. So the oldest line on
the floor tells you how long each has been going, and one has already fallen over.
"""
import math

import numpy as np

import land
import world as W

KEY = "tops"
SEED = 719
NAME = "Still Spinning"
DESCRIPTION = "Eight tops are spinning on a round floor and one has just lost. Slip into a hollow one between its stripes, come out by the other side, and trace the curls they leave."
ORIGIN = {
    "maker": "bodies that stay upright only for as long as they keep turning",
    "today": "creatures here turn to steer and never to stand (ECOSYSTEM 41.3)",
    "needs": "a balance that is made of motion",
}
SITES = [W.unit(W.frame([0.2, 0.45, 0.87], [1, 0, 0]) @ d) for d in W.fibonacci(8)]
LEAN = [0.10, 0.34, 0.20, 0.46, 0.28, 1.36, 0.14, 0.40]
SIZE = [1.36, 1.15, 1.28, 1.18, 1.32, 1.2, 1.25, 1.12]
#        the outline of each kind: (height, half width), from the point up
KINDS = [
    [(0, 5), (34, 13), (60, 40), (112, 108), (150, 138), (182, 138), (210, 104), (226, 46), (240, 17), (330, 14)],
    [(0, 5), (60, 30), (130, 78), (196, 124), (232, 136), (252, 112), (262, 60), (270, 18), (352, 12)],
    [(0, 5), (44, 12), (78, 14), (92, 76), (110, 146), (132, 150), (152, 146), (168, 74), (182, 16), (344, 13)],
]


def stand(k):
    """(where its point touches, the way it leans, across)"""
    d = SITES[k]
    a, b = W.tangent_pair(d)
    e = 2.3 * k + 0.5
    o = a * math.cos(e) + b * math.sin(e)
    t = LEAN[k]
    ax = d * math.cos(t) + o * math.sin(t)
    foot = d * (466 if t < 1 else 634)
    return foot, W.unit(ax), o


def top(w, k):
    foot, ax, o = stand(k)
    P = np.array(KINDS[k % 3], float) * SIZE[k]
    team, trim, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    if LEAN[k] > 1:
        foot = foot - ax * 180
    u = W.tangent_pair(ax)[0]
    v = np.cross(ax, u)
    for j, ((h0, r0), (h1, r1)) in enumerate(zip(P[:-1], P[1:])):
        slant = math.hypot(h1 - h0, r1 - r0)
        r = (r0 + r1) / 2
        cut = max(1, round(slant / 62))
        for q in range(cut):
            f0, f1 = q / cut, (q + 1) / cut
            ra, rb, ha, hb = r0 + (r1 - r0) * f0, r0 + (r1 - r0) * f1, h0 + (h1 - h0) * f0, h0 + (h1 - h0) * f1
            rm = (ra + rb) / 2
            m = 5 if rm < 20 else max(8, 2 * round(math.tau * rm / 38 / 2))
            stem = h0 > P[-3][0] - 1
            w.part = "stem" if stem else "body"
            for i in range(m):
                e = math.tau * (i + 0.5) / m + 0.55 * j          # each hoop a little further round, as a turning thing looks
                out = u * math.cos(e) + v * math.sin(e)
                run = ax * (hb - ha) + out * (rb - ra)
                if not stem and 60 < rm < 120 and i % (m // 2) == 0:
                    continue                                     # two ways in at each slope
                col = trim if stem else third if j == 4 else team if j % 2 else W.BLUE if i % 2 else team
                w.plate(foot + ax * (ha + hb) / 2 + out * rm, np.cross(run, np.cross(out, run)), run, (2 * min(ra, rb) * math.tan(math.pi / m) * 0.95 + 1, 8, slant / cut * 0.93), col)
    w.part = "spin"                                              # the air it has set turning
    for j in range(3):
        R, h = P[:, 1].max() * (1.22 + 0.17 * j), P[P[:, 1].argmax(), 0] + 34 * (j - 1)
        m = round(math.tau * R / 40)
        for i in range(m):
            e = math.tau * i / m
            if (i + 4 * j) % (m // 3) < 0.40 * (m // 3):
                continue
            out = u * math.cos(e) + v * math.sin(e)
            if LEAN[k] < 1:
                w.plate(foot + ax * (h + 14 * e / math.tau) + out * R, out, np.cross(ax, out), (7, 5, math.tau * R / m * 0.9), trim)
    w.sow(foot + ax * (P[-1][0] + 12), ax, W.BASKET)


def curls(w):
    """What the points have drawn: loops that open as the top grows tired, on a floor of long boards."""
    w.part = "curl"
    marks = []
    for k in range(8):
        d = SITES[k]
        a, b = W.tangent_pair(d)
        t = min(LEAN[k], 0.6)
        big, turns = 20 + 120 * t, 3.4 - 2.6 * t
        pts = []
        for f in np.linspace(0, 1, 90):
            e = math.tau * turns * f
            walk = 300 * f
            swing = a * math.cos(2.3 * k + 2.2) + b * math.sin(2.3 * k + 2.2)
            over = np.cross(d, swing)
            p = d * 455 + swing * (walk + big * math.sin(e)) + over * big * (1 - math.cos(e))
            pts.append(W.unit(p) * 463)
        marks += pts
        w.rod(np.array(pts), 13, 8, 32, W.TEAMS[k % 3], normal=lambda c: c)
        for i in (30, 60):
            w.sow(pts[i] + 0 * d, W.unit(pts[i]), (W.BED, W.CLIMB)[i // 30 - 1])
    w.part = "floor"
    H = W.frame([0.8, 0.3, 0.5], [0, 1, 0])
    rows = 25
    for j in range(rows):
        b = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 447 * math.sin(b) / 74))
        for i in range(m):
            e = math.tau * (i + 0.41 * (j % 3)) / m
            c = H @ np.array([math.sin(b) * math.cos(e), math.sin(b) * math.sin(e), math.cos(b)])
            w.plate(c * 447, c, np.cross(H[:, 2], c), (50, 6, math.tau * 447 * math.sin(b) / m * 0.95), W.TEAMS[1] if (5 * i + 3 * j) % 11 == 0 else W.BLUE)
            if (3 * i + 5 * j) % 29 == 0:
                w.sow(c * 453, c, (W.WATER, W.LEDGE)[j % 2])


def build(w):
    for k in range(8):
        top(w, k)
    curls(w)
    land.first(w, "body", "stem", "curl")


def by(k, a, b, z, tz, fov=86):
    foot, ax, o = stand(k)
    d = SITES[k]
    side = np.cross(d, o)
    return {"pos": (foot + d * z + o * a + side * b).tolist(), "target": (foot + d * tz + ax * 20).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "beside": by(0, 330, 260, 210, 150, 82),
    "leaning": by(3, -250, 330, 150, 140, 86),
    "fallen": by(5, 120, 420, 180, -20, 86),
    "above": by(4, -170, -220, 520, 40, 88),
}
PARTS = {"nucleus": "Seesaw", "membrane": "Stillgoinground", "cytoplasm": ("Schoolroom", "streams"), "sky": "Jugglers"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 5), ("Beetle", "Mass", 5), ("Swallow", "Space", 5), ("Firefly", "Charge", 5), ("Hare", "Mass", 4), ("Hummingbird", "Charge", 4))]
HIVES = []
