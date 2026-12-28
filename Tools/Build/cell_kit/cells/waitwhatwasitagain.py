"""A memory: a small sheet of nerve cells where a handful, scattered about, all light at the same moment, joined by lines that were made last summer.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "waitwhatwasitagain"
SEED = 2679
NAME = "They All Said It at Once and That Was You Remembering"
DESCRIPTION = "It is not kept anywhere. You could go through the whole of it with a comb and you would not find a beach. But there is one here, and one over there, and eleven others, and they have nothing to do with each other all day, one of them does something about spoons. Then there is a smell of sun cream. And one goes, and the next goes, and all thirteen go at the same time, only those thirteen, out of all that dark, and there you are, you are six, and your bucket has got a hole in it. Every time they do it they get a bit better at it, and a bit wronger."
ORIGIN = {
    "maker": "one summer, and a bucket",
    "today": "somebody has opened some sun cream",
    "needs": "thirteen of them, and no others, all at once",
}
QUIET, SEASIDE, LIT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def spots():
    """Where they all live: in a thick bent sheet round the back and the sides."""
    out = []
    for i, d in enumerate(W.fibonacci(96)):
        if d @ W.unit([-0.10, 0.12, -0.99]) > 0.42:
            continue
        out.append(d * (610 + 400 * ((i * 0.7549) % 1)))
    return out


def cell(w, c, s, dom, part, arms, seed):
    """One of them: a small body, and arms that fork, reaching about."""
    ball(w, c, s, dom, part, 12 if s < 40 else 18, 13)
    dirs = W.fibonacci(arms * 3)
    for k in range(arms):
        d = dirs[(k * 3 + seed) % len(dirs)]
        a, b = W.tangent_pair(d)
        p = c + d * (s + 8)
        long = s * 2.6
        pts = [p + d * long * t + a * 16 * math.sin(3 * t + seed) for t in np.linspace(0, 1, 4)]
        pts = [q for q in pts if 455 < np.linalg.norm(q) < 1125]
        if len(pts) < 2:
            continue
        w.part = part + " arms"
        w.rod(pts, 12 if s < 40 else 17, 11, 34, dom)
        for e in (-1, 1):
            tip = [pts[-1] + (d + a * 0.8 * e) * long * 0.45 * t for t in np.linspace(0.12, 1, 3)]
            tip = [q for q in tip if 455 < np.linalg.norm(q) < 1125]
            if len(tip) > 1:
                w.rod(tip, 9, 9, 30, dom)


def everyone(w):
    pts = spots()
    chosen = [3, 9, 14, 19, 24, 28, 33, 37, 42, 47, 51, 56, 60]
    chosen = [k for k in chosen if k < len(pts)]
    for a in range(len(chosen)):                                             # the lines that were made last summer
        for b in (a + 1, a + 4):
            p, q = pts[chosen[a]], pts[chosen[b % len(chosen)]]
            n = max(3, int(np.linalg.norm(q - p) / 46))
            run = []
            for t in np.linspace(0, 1, n):
                c = p + (q - p) * t
                r = np.linalg.norm(p) + (np.linalg.norm(q) - np.linalg.norm(p)) * t
                c = c / max(1.0, np.linalg.norm(c)) * max(520, r - 60 * math.sin(math.pi * t))
                if min(np.linalg.norm(c - p), np.linalg.norm(c - q)) > 66:
                    run.append(c)
            if len(run) > 1:
                w.part = "last summer"
                w.rod(run, 15, 11, 30, LIT)
    for i, c in enumerate(pts):
        if i in chosen:
            cell(w, c, 50, LIT, "the thirteen", 5, i)
        else:
            cell(w, c, 27, QUIET if i % 3 else W.BLUE, "everybody else", 4, i)


def bucket(w):
    """The bucket, and there is the hole in it, and the spade, and one wave."""
    c = np.array([-250.0, -500, -700])
    for j in range(5):
        r = 92 + 11 * j
        for i in range(12):
            f = math.tau * (i + 0.5 * (j % 2)) / 12
            if j == 1 and i in (8, 9):
                continue
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "bucket"
            w.plate(c + o * r + UP * (46 * j - 70), o - UP * 0.2, UP + o * 0.2, (math.tau * r / 12 * 0.9, 13, 42), SEASIDE if j != 3 else W.BLUE)
    w.part = "handle"
    w.rod([c + UP * (150 + 118 * math.sin(t)) + np.array([math.cos(t) * 140, 0, 0]) for t in np.linspace(0.1, math.pi - 0.1, 12)], 13, 13, 30, W.BLUE)
    for k in range(6):                                                       # what was in it
        w.part = "drips"
        w.plate(c + np.array([-30 - 26 * k, -62 - 5 * k * k, -118 - 8 * k]), UP, [1, 0, 0], (20, 14, 27), W.BLUE)
    s = np.array([190.0, -560, -690])
    w.part = "spade"
    w.rod([s + np.array([74.0 * t, 260 * t, 20 * t]) for t in np.linspace(0.12, 1, 7)], 22, 18, 36, SEASIDE)
    w.plate(s - np.array([14.0, 46, 4]), [0, 0.1, -1], [0.27, 1, 0], (92, 14, 120), SEASIDE)
    w.plate(s + np.array([80.0, 284, 22]), [0, 0, -1], [1, -0.27, 0], (24, 18, 84), W.BLUE)
    for i in range(-7, 8):                                                   # the sand, and the edge of the sea
        for k in range(-3, 7):
            p = np.array([100.0 * i, -740 + 12 * math.sin(i * 1.1 + k), -560 + 100.0 * k])
            r = np.linalg.norm(p)
            if 470 < r < 1110:
                w.part = "sand"
                w.plate(p, UP + np.array([math.sin(i + k), 0, math.cos(i * 2.0)]) * 0.06, [0, 0, 1], (90, 14, 90), W.BLUE if (i * 5 + k * 3) % 7 else SEASIDE)


def build(w):
    bucket(w)
    everyone(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the thirteen", "spade", "bucket", "handle", "drips", "last summer", "the thirteen arms", "everybody else", "everybody else arms", "sand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-120, 150, -1140], [0, -20, 0], 116),
    "bucket": eye([-420, -260, -1060], [-40, -520, -520], 96),
    "inside it": eye([300, 420, -640], [-60, 60, 420], 108),
    "behind": eye([420, 330, 1000], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Nineofthem", "membrane": "Headoffice", "cytoplasm": ("Solution", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Tern", "Space", 4), ("Firefly", "Charge", 4), ("Gecko", "Time", 3))]
HIVES = []
