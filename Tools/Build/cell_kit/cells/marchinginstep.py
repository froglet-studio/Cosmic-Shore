"""A laser: a long glass rod between two mirrors with a bright coil of flash lamp wound round it, atoms in rows each lifted up a step and then dropping, and waves of light that all march in step to and fro between the mirrors, until they come out through the end that is only half silvered.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "marchinginstep"
SEED = 2627
NAME = "All Together Now"
DESCRIPTION = "Ordinary light is a crowd going home. This is a parade. One goes past, and the one that it passes drops what it was holding, and what it drops falls in step with the first. Then there are two. Up to the mirror and back. Then there are four."
ORIGIN = {
    "maker": "a pink stone, a photographer's lamp and two mirrors, in a drawer in California",
    "today": "the first flash that ever came out of one",
    "needs": "a great many atoms that have all been lifted one step up",
}
LAMP, MIRROR, WAVE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
AX = W.unit([0.93, 0.20, -0.31])
A, B = W.tangent_pair(AX)
if A @ UP < 0:
    A = -A
B = np.cross(AX, A)


def at(x, r, f):
    return AX * x + (A * math.cos(f) + B * math.sin(f)) * r


def lamp(w):
    """The flash lamp: a glass tube wound round and round the rod, burning."""
    turns = 6.5
    for off, wide, dom, name in ((0, 58, LAMP, "lamp"), (40, 13, W.BLUE, "glow"), (-40, 13, W.BLUE, "glow")):
        pts = [at(-560 + 1120 * t, 705 + (0 if off == 0 else 26), math.tau * turns * t + 0.4 + (off / 40) * 0.055) for t in np.linspace(0, 1, 420)]
        w.part = name
        run = []
        for p in pts + [None]:
            if p is not None and p @ W.unit([0, 0.10, -1.0]) < 520:          # open towards the main view
                run.append(p)
            else:
                if len(run) > 3:
                    w.rod(run, wide, 26 if off == 0 else 11, 52, dom)
                run = []
    for e in (-1, 1):                                                        # and the wires to it
        s = at(560 * e, 705, math.tau * turns * (0.5 + 0.5 * e) + 0.4)
        w.part = "glow"
        w.rod([s, s * 1.10 + AX * e * 40, s * 1.18 + AX * e * 110 - UP * 60], 20, 16, 40, W.BLUE)


def mirrors(w):
    for e in (-1, 1):
        rings = [(0, 1), (74, 6), (148, 13), (222, 19), (296, 25), (370, 31)]
        for j, (r, n) in enumerate(rings):
            if e == 1 and j < 1:
                continue                                                     # the hole in the silver, where it gets out
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                p = at(e * (930 - r * r / 1900), r, f)
                if np.linalg.norm(p) < 1130 and not (e == 1 and j == 1 and i % 2):
                    w.part = "mirrors"
                    w.plate(p, AX, at(0, 1, f) if r else A, (68 if r else 60, 18, 70 if r else 60), W.BLUE if e == 1 and (i + j) % 2 else MIRROR)
        w.part = "mirrors"
        w.rod([at(e * 852, 418, f) for f in np.linspace(0, math.tau, 46)], 30, 36, 60, MIRROR, normal=AX)
        for f in (0.6, math.pi - 0.6, math.pi + 0.6, math.tau - 0.6):        # the stand it is held in
            w.rod([at(e * 850, 440, f), at(e * 780, 600, f), at(e * 640, 720, f)], 24, 24, 60, MIRROR)


def waves(w):
    """The parade: sheets of light, all in step, going to and fro past the core, brightest near the end where they get out."""
    lines = [(r, f) for r, n in ((478, 14), (560, 17)) for f in [math.tau * i / n for i in range(n)]]
    for k, (r, f) in enumerate(lines):
        pts = []
        for x in np.arange(-830, 850, 17.0):
            y = 30 * math.sin(x / 40.0)
            pts.append(at(x, r * (1 - 0.10 * (x / 850) ** 2) + y, f))
        run = []
        for i in range(0, len(pts) - 2, 2):
            p, q = pts[i], pts[i + 2]
            m = pts[i + 1]
            x = -830 + 17.0 * (i + 1)
            if not 440 < np.linalg.norm(m) < 1130:
                continue
            strong = 0.5 + 0.5 * math.sin(x / 40.0)
            if strong < 0.18 or (r > 500 and x < -100 and k % 2):            # one more joins for every one that passes: more of them this way
                continue
            w.part = "waves"
            w.plate(m, at(0, 1, f), q - p, (15 + 24 * strong, 11, np.linalg.norm(q - p) * 0.92), WAVE)
    for i in range(7):                                                       # and out through the end, as thin as a thread and all in one line
        f = math.tau * i / 6
        r = 0 if i == 6 else 30
        w.part = "beam"
        w.rod([at(x, r, f) for x in (952, 1010, 1070, 1125)], 21, 17, 60, WAVE)


def atoms(w):
    """The atoms of the stone, in rows between the coil and the light: up a step, or just dropped."""
    for i in range(58):
        x = -520 + 1040 * ((i * 0.618) % 1)
        f = math.tau * ((i * 0.7549) % 1)
        c = at(x, 632, f)
        if c @ W.unit([0, 0.10, -1.0]) > 540:
            continue
        up = i % 3 != 0
        for q in W.fibonacci(9):
            w.part = "atoms"
            w.plate(c + q * 17, q, W.tangent_pair(q)[0], (18, 9, 18), MIRROR if up else W.BLUE)
        w.rod([c + at(0, 1, f) * 28 + AX * 30 * math.cos(t) + np.cross(AX, at(0, 1, f)) * 30 * math.sin(t) for t in np.linspace(0, math.tau, 9)], 7, 7, 26, W.BLUE)


def build(w):
    lamp(w)
    mirrors(w)
    waves(w)
    atoms(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "beam", "waves", "mirrors", "lamp", "glow", "atoms")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-130, 860, -760], [0, 0, 0], 104),
    "along": eye(at(-760, 560, 0.5), at(700, 420, 0.4), 104),
    "out": eye(AX * 1040 + np.array([-150, 330, -380]), AX * 880, 98),
    "open side": eye([60, 120, -1150], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Marchingband", "membrane": "Pendulums", "cytoplasm": ("Spark", "hourglass"), "sky": "Controlroom"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 5), ("Penguin", "Mass", 4), ("Starling", "Time", 4), ("Moth", "Space", 3))]
HIVES = []
