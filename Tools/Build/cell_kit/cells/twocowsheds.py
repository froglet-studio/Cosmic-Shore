"""A cyclotron: two hollow D shaped boxes face to face between the round poles of a great magnet, and a small thing let go in the gap going round in a wider and wider spiral, pushed each time it crosses, until it comes out at the side as a straight beam and hits something.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "twocowsheds"
SEED = 2624
NAME = "Round and Round and Out"
DESCRIPTION = "It is a swing. You give it a push each time it comes past, and it goes a bit further round, and it comes past again just when you are ready, because going faster makes the circle bigger and not the time shorter. The first one fitted in his hand and was held together with sealing wax."
ORIGIN = {
    "maker": "a man with sealing wax, a kitchen chair and an idea out of a paper that he could not read",
    "today": "the four hundredth time round",
    "needs": "a magnet that weighs more than the building, and very good timing",
}
METAL, MAGNET, BEAM = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
FLAT, HALF = 150.0, 905.0                                                    # half the height and the width across of the two hollow boxes


def tilt(p):
    p = np.asarray(p, float)
    c, s = math.cos(0.40), math.sin(0.40)
    p = np.array([p[0], p[1] * c + p[2] * s, -p[1] * s + p[2] * c])
    c, s = math.cos(0.13), math.sin(0.13)
    return np.array([p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]])


def boxes(w):
    """The two D's: hollow, open along the straight side, with the gap between them running from front to back."""
    for e in (-1, 1):
        for y in (-FLAT, FLAT):                                              # floor and lid: only the outer part, so that you see the path
            for j, r in enumerate(range(500, 900, 56)):
                if y > 0 and j not in (0, 6, 7):
                    continue
                n = int(math.pi * r / 74)
                for i in range(n):
                    a = -math.pi / 2 + math.pi * (i + 0.5) / n
                    p = np.array([e * (r * math.cos(a) + 46), y, r * math.sin(a)])
                    if np.linalg.norm(p) < 462:
                        continue
                    w.part = "boxes"
                    w.plate(tilt(p), tilt(UP), tilt([-e * math.sin(a), 0, math.cos(a)]), (52, 8, math.pi * r / n * 0.94), W.BLUE if (i + j) % 7 == 0 else METAL)
        n = 38
        for i in range(n):                                                   # the round side
            a = -math.pi / 2 + math.pi * (i + 0.5) / n
            if e > 0 and 0.62 < a < 0.80:                                    # and the hole that the beam leaves by
                continue
            for k in range(3):
                p = np.array([e * (HALF * math.cos(a) + 46), (k - 1) * 98, HALF * math.sin(a)])
                w.part = "boxes"
                w.plate(tilt(p), tilt([e * math.cos(a), 0, math.sin(a)]), tilt(UP), (math.pi * HALF / n * 0.94, 8, 90), METAL)
        for z in np.linspace(-860, 860, 24):                                 # the bright lips along the gap, where the push is given
            for y in (-FLAT, FLAT):
                p = np.array([e * 40, y * 1.08, z])
                if np.linalg.norm(p) > 455 and not (abs(z) < 330):
                    w.part = "lips"
                    w.plate(tilt(p), tilt([1, 0, 0]), tilt([0, 0, 1]), (44, 14, 66), W.BLUE)


def path(turns=5.2):
    """Out in a spiral: each time across the gap it goes a little faster, so each half turn is a little wider."""
    pts = []
    for i in range(int(turns * 2 * 40)):
        t = i / 40                                                           # half turns
        r = math.sqrt(474 ** 2 + (846 ** 2 - 474 ** 2) * (t / (turns * 2)))
        a = -math.pi / 2 + math.pi * t
        pts.append(np.array([r * math.cos(a), 12 * math.sin(t * 5), r * math.sin(a)]))
    return pts


def beam(w):
    pts = path()
    w.part = "beam"
    for i in range(0, len(pts) - 1, 2):
        grow = 0.7 + 0.6 * i / len(pts)
        w.plate(tilt(pts[i]), tilt(UP), tilt(pts[i + 1] - pts[i]), (19 * grow, 17, 2.0 * np.linalg.norm(pts[i + 1] - pts[i]) * 0.90), BEAM)
    for i in range(6, len(pts), 40):                                         # the small thing itself, once in each half turn, a comet of its own
        for k in range(4):
            q = pts[max(0, i - 3 * k)]
            w.part = "small thing"
            w.plate(tilt(q + UP * 26), tilt(UP), tilt([1, 0, 1]), (34 - 7 * k, 20, 34 - 7 * k), BEAM)
    end, go = pts[-1], W.unit(pts[-1] - pts[-2])
    a = 0.71
    out = np.array([math.cos(a) * 846 + 46, 0, math.sin(a) * 846])
    way = W.unit(np.array([-math.sin(a) * 0.85 + 0.42, 0, math.cos(a)]))
    for off in (-1, 0, 1):
        w.part = "beam out"
        w.rod([tilt(out + way * s + UP * 17 * off) for s in np.linspace(-60, 360, 9) if np.linalg.norm(out + way * s) < 1120], 15, 11, 44, BEAM)
    hit = out + way * 330
    for i in range(20):                                                      # what it hits, and what comes off
        d = W.fibonacci(20)[i]
        p = tilt(hit) + d * (30 + 60 * ((i * 0.7549) % 1))
        if 450 < np.linalg.norm(p) < 1130:
            w.part = "target"
            w.plate(p, d, W.tangent_pair(d)[0], (24, 13, 34), BEAM if i % 2 else W.BLUE)


def magnet(w):
    """The two round poles, over and under, with their coils: cut away in front over the top so that you can look in."""
    for e in (-1, 1):
        for j, r in enumerate((330, 400, 470, 540)):
            n = int(math.tau * r / 76)
            for i in range(n):
                a = math.tau * (i + 0.5 * (j % 2)) / n
                p = np.array([r * math.cos(a), e * 505, r * math.sin(a)])
                w.part = "poles"
                w.plate(tilt(p), tilt(UP), tilt([math.cos(a), 0, math.sin(a)]), (math.tau * r / n * 0.93, 14, 64), MAGNET if (i + j) % 6 else W.BLUE)
        for j in range(4):                                                   # the coil, in rounds of wire
            r = 640 + 24 * (j % 2)
            w.part = "coils"
            w.rod([tilt([r * math.cos(a), e * (440 + 52 * j), r * math.sin(a)]) for a in np.linspace(0.02, math.tau - 0.02, 66) if e < 0 or not 3.75 < a < 5.65], 32, 18, 58, W.BLUE if j == 1 else MAGNET, normal=tilt(UP))
    for i in range(40):                                                      # what goes through between them, in thin straight lines
        a, r = i * W.GOLDEN, 455 + 330 * ((i * 0.7549) % 1)
        w.part = "field"
        for y in (-330, 260):
            w.rod([tilt([r * math.cos(a), y - 40, r * math.sin(a)]), tilt([r * math.cos(a), y + 60, r * math.sin(a)])], 8, 8, 100, W.BLUE)


def build(w):
    boxes(w)
    beam(w)
    magnet(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1120), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "small thing", "beam", "beam out", "target", "boxes", "lips", "coils", "poles", "field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 330, -1110], [0, -10, 0], 104),
    "gap": eye(tilt([-560, 330, -930]), tilt([120, 0, -420]), 98),
    "out": eye(tilt([1020, 260, 60]), tilt([620, 0, 640]), 98),
    "above": eye([120, 1110, -260], [0, 0, 20], 104),
}
PARTS = {"nucleus": "Itisgreener", "membrane": "Exactchange", "cytoplasm": ("Filings", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "Mistletoe", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 5), ("Beetle", "Mass", 3), ("Hare", "Time", 4), ("Moth", "Space", 3))]
HIVES = []
