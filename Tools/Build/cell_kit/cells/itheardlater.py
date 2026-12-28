"""Going faster than sound: the waves it makes cannot get out of the way, so they pile up into a cone behind it, with the quiet in front and the bang along the edge.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itheardlater"
SEED = 2634
NAME = "You Will Hear About This in a Minute"
DESCRIPTION = "It is very quiet in front. Nobody there knows yet. Everything it has said on the way is behind it, in circles, each one still spreading out as if there were plenty of time, and where the circles touch each other they have all arrived at once. That edge goes along the ground at the same speed as the shopping. It will be here in a minute. Then you will hear all of it."
ORIGIN = {
    "maker": "somebody in a hurry, at eleven in the morning",
    "today": "washing day",
    "needs": "to be going faster than your own news",
}
WAVE, TOWN, EDGE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
LEAN = math.radians(33)                                                      # it is going nearly twice as fast as it sounds
TIP = 456 / math.sin(LEAN)                                                   # the point of the cone, out in front of its nose
GROUND = -700.0


def cone(w):
    """The edge, where everything it has said arrives at once. It is cut open towards you."""
    for j in range(17):
        s = 60 + 92 * j
        r = s * math.sin(LEAN)
        x = TIP - s * math.cos(LEAN)
        n = max(6, int(math.tau * r / 74))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            o = np.array([0, math.cos(a), math.sin(a)])
            p = np.array([x, 0, 0]) + o * r
            if not 462 < np.linalg.norm(p) < 1135 or p[1] < GROUND + 30:
                continue
            if o[2] < -0.42 and j > 5:
                continue
            nrm = np.array([math.sin(LEAN), 0, 0]) + o * math.cos(LEAN)
            w.part = "edge"
            w.plate(p + nrm * 8, nrm, [-math.cos(LEAN), *(o * math.sin(LEAN))[1:]], (math.tau * r / n * 0.93, 15, 80), EDGE if (i + 2 * j) % 11 else W.BLUE)


def news(w):
    """Everything it has said on the way: rounds of sound, each one still spreading, seen in half so that they can be counted."""
    for m, back in enumerate((330, 560, 800, 1050)):
        c = np.array([-back + 20.0, 0, 0])
        r = (TIP + back - 20) * math.sin(LEAN) - 34
        n = int(math.tau * r / 60)
        for slab in (0, 1):
            for i in range(n):
                a = math.tau * (i + 0.5 * slab) / n
                o = np.array([math.cos(a), math.sin(a), 0]) if slab == 0 else np.array([math.cos(a), 0, math.sin(a)])
                p = c + o * r
                if not 462 < np.linalg.norm(p) < 1140 or p[1] < GROUND + 40 or (slab and p[2] < -200):
                    continue
                w.part = "news"
                w.plate(p, o, np.cross(o, [0, 0, 1] if slab == 0 else UP), (92 if slab == 0 else 58, 13, 54), WAVE if (i + m) % 8 else W.BLUE)


def town(w):
    """The ground, and the street it is about to happen to: small houses in rows, the ones behind the edge with their windows out."""
    for i in range(-8, 9):
        for k in range(-7, 8):
            p = np.array([118.0 * i, GROUND - 30, 118.0 * k])
            if 700 < np.linalg.norm(p) < 1120:
                w.part = "ground"
                w.plate(p, UP, [0, 0, 1], (109, 15, 109), TOWN if (i * 3 + k) % 5 else W.BLUE)
    for i in range(-6, 8):
        for k in (-4, -2, 0, 2, 4):
            c = np.array([112.0 * i + 30 * (k % 4), GROUND + 6, 150.0 * k + 40])
            if not 735 < np.linalg.norm(c) < 1040:
                continue
            h = 62 + 22 * ((i * 7 + k * 5) % 3)
            w.part = "houses"
            for e in (-1, 1):
                w.plate(c + UP * h / 2 + np.array([31.0 * e, 0, 0]), [1, 0, 0], UP, (66, 11, h), W.BLUE)
                w.plate(c + UP * (h + 21) + np.array([0, 0, 24.0 * e]), [0, 0.75, 0.66 * e], [1, 0, 0], (68, 10, 82), TOWN)
            far = (TIP - c[0]) * math.tan(LEAN)
            heard = far > math.hypot(c[1], c[2])
            for e in (-1, 1):
                w.part = "windows"
                w.plate(c + UP * h * 0.55 + np.array([16.0 * e, 0, -30.0]), [0, 0, 1], UP, (20, 12, 26), EDGE if heard else TOWN)


def quiet(w):
    """The air in front, that has not been told: small flat pieces in perfectly straight rows."""
    for i in range(5):
        for j in range(-5, 6):
            for k in range(-4, 5):
                p = np.array([650.0 + 105 * i, 118.0 * j, 140.0 * k])
                r = np.linalg.norm(p)
                if r > 1130 or p[1] < GROUND + 190 or math.hypot(p[1], p[2]) < (TIP - p[0]) * math.tan(LEAN) + 90:
                    continue
                w.part = "quiet"
                w.plate(p, [1, 0, 0], UP, (13, 9, 46), WAVE if (i + j + k) % 3 else W.BLUE)


def build(w):
    cone(w)
    news(w)
    town(w)
    quiet(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "windows", "houses", "edge", "news", "quiet", "ground")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([170, 330, -1120], [-40, -90, 0], 108),
    "nose": eye([980, 560, -230], [60, -60, 0], 104),
    "street": eye([-420, -520, -860], [120, -330, 0], 106),
    "inside": eye([-1080, 200, -260], [120, -60, 60], 106),
}
PARTS = {"nucleus": "Circuscannon", "membrane": "Constellation", "cytoplasm": ("Dart", "streams"), "sky": "Inthecurl"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Space", 5), ("Hare", "Time", 3), ("Raccoon", "Mass", 2), ("Moth", "Charge", 3))]
HIVES = []
