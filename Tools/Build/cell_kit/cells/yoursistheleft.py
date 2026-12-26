"""If yours is the left one then mine is the right one, however far away I am.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "yoursistheleft"
SEED = 2692
NAME = "If Yours Is the Left One Then Mine Is the Right One"
DESCRIPTION = "One flash goes into a crystal and two come out, and they go off to opposite ends of everything, each with one glove in a box. Nobody has looked. And it is stranger than that, because until somebody looks it is not that they do not know which glove it is, it is that the glove does not know either. Then one box is opened, and it is a left one, and the other, at that same moment, however far, is a right. Einstein did not like it at all. It has been tried many times and it does it every time."
SUBJECT = "Quantum entanglement, two particles sent far apart like a pair of gloves, measuring one settles the other."
ORIGIN = {
    "maker": "one flash, that had to be shared out",
    "today": "both the boxes shut, until just now",
    "needs": "for nobody to have looked",
}
LEFT, RIGHT, LIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def tube(w, pts, radii, n, dom, part, pale=0, thick=12):
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        d = b - a
        p = W.unit(np.cross(d, [0.0, 0.0, 1.0]))
        q = np.cross(W.unit(d), p)
        r = (radii[k] + radii[k + 1]) / 2
        for i in range(n):
            f = math.tau * (i + 0.5 * (k % 2)) / n
            o = p * math.cos(f) + q * math.sin(f)
            if fits((a + b) / 2 + o * r, far=1150):
                w.part = part
                w.plate((a + b) / 2 + o * r, o, d, (math.tau * r / n * 0.82, thick, np.linalg.norm(d) * 0.82), W.BLUE if pale and k % pale == 0 else dom)


def glove(w, s, dom):
    """A knitted glove, standing up out of its box with its fingers spread. The other one is the same glove in a mirror."""
    c = np.array([s * 760.0, -130.0, -130.0])

    def at(x, y, z=0.0):
        return c + np.array([-s * x, y, z])
    rows = 8
    for j in range(rows):                                                    # the hand of it, flat and soft
        y = -170 + 43 * j
        wide = 142 + 30 * math.sin(math.pi * j / (rows + 1))
        for i in range(18):
            f = math.tau * (i + 0.5 * (j % 2)) / 18
            o = np.array([math.cos(f) * wide, 0, math.sin(f) * 62])
            n = W.unit([math.cos(f) / wide, 0, math.sin(f) / 62])
            w.part = "hand"
            w.plate(at(o[0], y, o[2]), [-s * n[0], 0, n[2]], UP, (38, 13, 36), W.BLUE if j in (2, 3) and i % 2 else dom)
    for i, (x, lean, long) in enumerate(((128, 0.24, 280), (44, 0.07, 350), (-42, -0.08, 330), (-124, -0.25, 240))):      # four fingers
        pts = [at(x + math.sin(lean) * long * t * 1.0, 176 + math.cos(lean) * long * t, -18 * t * t) for t in np.linspace(0, 1, 7)]
        tube(w, pts, [34, 34, 33, 33, 32, 29, 16], 10, dom, "finger", 5)
    pts = [at(146 + 160 * math.sin(1.35 * t), -110 + 210 * t, -46 * t) for t in np.linspace(0, 1, 6)]               # and the thumb, which is how you tell
    tube(w, pts, [48, 46, 44, 41, 36, 20], 10, dom, "thumb", 4)
    for j in range(5):                                                       # the cuff, in ribs
        for i in range(20):
            f = math.tau * i / 20
            w.part = "cuff"
            w.plate(at(math.cos(f) * (128 + 5 * (i % 2)), -205 - 32 * j, math.sin(f) * (60 + 5 * (i % 2))), [-s * math.cos(f), 0, math.sin(f)], UP, (22, 15, 28), dom if j % 2 else W.BLUE)


def box(w, s, dom):
    """The box it came in, with the lid just off."""
    c = np.array([s * 740.0, -500.0, -130.0])
    for j in range(5):
        for k in range(-3, 4):
            for face in range(4):
                a = face * math.pi / 2
                n = np.array([math.cos(a), 0, math.sin(a)])
                t = np.array([-math.sin(a), 0, math.cos(a)])
                x = c + n * 206 + t * 58 * k + UP * (56 * j - 190)
                if fits(x, far=1150):
                    w.part = "box"
                    w.plate(x, n, t, (49, 11, 51), W.BLUE if j == 4 else dom if (k + j) % 2 else LIGHT)
    lid = c + np.array([s * -40.0, 10.0, -300.0])
    n = W.unit([s * 0.2, 0.5, -0.8])
    p, q = W.tangent_pair(n)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if fits(lid + p * 58 * i + q * 58 * j, far=1150):
                w.part = "lid"
                w.plate(lid + p * 58 * i + q * 58 * j, n, p, (50, 11, 50), W.BLUE if max(abs(i), abs(j)) == 3 else dom)


def flash(w):
    """The one flash coming in from above, and the two that go out, each turning as the other does, only the other way round."""
    for k in range(6):
        pts = []
        for t in np.linspace(0, 1, 60):
            r = 1080 - 590 * t
            f = math.tau * (k / 6 + 1.2 * t)
            pts.append(UP * r + np.array([math.cos(f), 0, math.sin(f)]) * (62 - 26 * t))
        w.part = "one flash"
        w.rod(pts, 17, 12, 44, LIGHT)
    for s in (-1, 1):
        for path in range(3):                                                # three ways it might have gone, and it went by all of them
            tilt = (0.0, 0.85, -0.85)[path]
            for k in range(4):
                pts = []
                for t in np.linspace(0, 1, 90):
                    a = 1.28 - 1.62 * t
                    mid = np.array([s * math.cos(a), math.sin(a), 0.0])
                    mid = W.unit(mid + np.array([0, 0, tilt * math.sin(math.pi * t)])) * (520 + 110 * math.sin(math.pi * t))
                    f = s * (math.tau * k / 4 + 14 * t)
                    p, q = W.tangent_pair(W.unit(mid))
                    pts.append(mid + (p * math.cos(f) + q * math.sin(f)) * (15 + 30 * math.sin(math.pi * t)))
                pts = [x for x in pts if fits(x)]
                w.part = "two flashes"
                w.rod(pts, 12, 10, 38, LIGHT if k else W.BLUE)


def build(w):
    for s, dom in ((-1, LEFT), (1, RIGHT)):
        glove(w, s, dom)
        box(w, s, dom)
    flash(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "thumb", "finger", "hand", "cuff", "one flash", "two flashes", "lid", "box")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1150], [0, -40, 0], 112),
    "left": eye([-220, 130, -1000], [-620, -80, -60], 96),
    "above": eye([200, 1010, -520], [0, 0, 0], 110),
    "back": eye([-300, 200, 1080], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Beads", "cytoplasm": ("Star", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Honesty", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Fuchsia", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Waxwing", "Space", 3), ("Cassida", "Mass", 3), ("Firefly", "Charge", 4))]
HIVES = []
