"""Chemical garden: a jar of water glass with coloured crystals dropped in the bottom, and hollow stalks climbing up out of every one of them, splitting and budding, like a garden that is not alive.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "fourteenstorks"
SEED = 2667
NAME = "It Is Growing the Wrong Way Up and Nobody Has Told It"
DESCRIPTION = "You drop in a crystal. It sits there. Then it puts on a coat, and it swells up inside the coat, and the coat splits at the top and a bit gets out, and that puts on a coat. By teatime it is a foot high. It has got branches. It has got a sort of a bud. There is a blue one and a green one, and one that has got its elbow against the glass. It is not alive. It has never been alive. It leans to the light, or you would swear it did. Do not knock the table."
ORIGIN = {
    "maker": "seven crystals and a jar, and somebody told not to touch it",
    "today": "teatime",
    "needs": "to split at the top and let a bit out, and put a coat on that",
}
BLUES, REDS, YELLOWS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def stalk(w, at, high, lean, dom, seed, deep=0, fat=34):
    """One stalk: hollow, lumpy, going up by fits and starts, with an elbow in it, and another one out of the elbow."""
    p = np.array(at, float)
    way = W.unit(UP + np.array(lean, float))
    pts = [p]
    n = max(4, int(high / 52))
    for j in range(n):
        t = j / n
        way = W.unit(way * 0.80 + UP * 0.22 + np.array([math.sin(seed * 2.1 + j * 0.9), 0, math.cos(seed * 1.3 + j * 0.7)]) * 0.20)
        q = p + way * 52
        r = np.linalg.norm(q)
        if r < 505:
            q = q * (505 / r)
        flat = math.hypot(q[0], q[2])
        if flat > 850:
            q = q * [850 / flat, 1, 850 / flat]
        if np.linalg.norm(q) > 1085:
            break
        pts.append(q)
        p = q
    for j in range(len(pts) - 1):
        a, b = pts[j], pts[j + 1]
        d = W.unit(b - a)
        s1, s2 = W.tangent_pair(d)
        r = fat * (1 - 0.45 * j / len(pts)) * (1 + 0.22 * math.sin(j * 1.9 + seed))
        for i in range(6):
            f = math.tau * (i + 0.5 * (j % 2)) / 6
            o = s1 * math.cos(f) + s2 * math.sin(f)
            w.part = "stalks" if not deep else "twigs"
            w.plate((a + b) / 2 + o * r, o, d, (math.tau * r / 6 * 0.86, 12, 47), dom if (i + j) % 7 else W.BLUE)
        if deep < 2 and j in (3, 6, 9, 13) and j < len(pts) - 2:
            g = seed * 1.7 + j * 2.4
            stalk(w, b, high * (0.40 if deep else 0.46), [1.5 * math.cos(g), -0.1, 1.5 * math.sin(g)], dom, seed + j * 0.37, deep + 1, fat * 0.62)
    end = pts[-1]
    if np.linalg.norm(end) < 1075:
        ball(w, end + UP * 8, fat * (1.05 if not deep else 0.9), dom, "buds", 12 if not deep else 8, 12)


def jar(w):
    """The jar, which has a lid somewhere."""
    for y in (-716, 690, 742):
        n = 56
        r = 925 if y < 700 else 840
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            if np.linalg.norm(o * r + UP * y) < 1172:
                w.part = "rim"
                w.plate(o * min(r, math.sqrt(1150 ** 2 - y * y) - 20) + UP * y, o, [-math.sin(f), 0, math.cos(f)], (28, 18, math.tau * r / n * 0.86), W.BLUE)


def bottom(w):
    """The sand at the bottom, and the crystals that were dropped in it."""
    for i in range(330):
        f = i * W.GOLDEN
        r = 880 * math.sqrt((i + 0.5) / 330)
        w.part = "sand"
        w.plate([r * math.cos(f), -716 + 14 * math.sin(r / 70 + f * 3), r * math.sin(f)], UP + np.array([math.sin(i), 0, math.cos(i * 1.3)]) * 0.14, [math.cos(f), 0, math.sin(f)], (62, 20, 62), W.BLUE if i % 9 else (BLUES, REDS, YELLOWS)[i % 3])


def build(w):
    spots = [(-560, -430, 1500, 0), (520, -500, 1350, 1), (-160, 660, 1560, 2), (690, 180, 1480, 0), (-740, 130, 1300, 1), (60, -720, 560, 2), (330, 610, 1200, 1), (-420, 520, 1000, 0), (420, -120, 700, 2), (-300, -640, 760, 2), (760, -250, 900, 2)]
    for k, (x, z, high, c) in enumerate(spots):
        dom = (BLUES, REDS, YELLOWS)[c]
        for i in range(5):
            d = W.unit([math.cos(i * 1.3 + k), 0.8, math.sin(i * 1.3 + k)])
            w.part = "crystals"
            w.plate(np.array([x, -668.0, z]) + d * 34, d + [0.4, 0, 0.1], UP, (52, 40, 62), dom)
        stalk(w, [x, -640, z], high, [0, 0, 0], dom, k + 1.0)
    jar(w)
    bottom(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crystals", "buds", "stalks", "twigs", "rim", "sand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-240, 200, -1130], [0, -10, 0], 114),
    "stalks": eye([700, 60, -900], [120, 60, 0], 100),
    "above": eye([-330, 1000, -520], [0, -60, 0], 106),
    "low": eye([260, -560, -1010], [0, 60, 0], 108),
}
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Deeptime", "cytoplasm": ("Playroom", "layers"), "sky": "Pantry"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 4), ("Gecko", "Charge", 3), ("Moth", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
