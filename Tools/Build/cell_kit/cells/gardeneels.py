"""A field of garden eels, every one with its tail in its burrow and its face to the current. The current is one smooth field over
the whole core, so the eels lean like grass and you can read which way it runs.

A great ray is crossing overhead. Under it the field has gone in: a bare patch the shape of its shadow, with a few heads looking
out, and round the rim eels half way down.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "gardeneels"
SEED = 91
NAME = "Garden Eels"
DESCRIPTION = "Hundreds of eels sway out of the sand with their faces to the current. Slalom them flat out, then follow the shadow of the great ray, where every one of them has ducked."
PARTS = {"nucleus": "Tractor", "membrane": "Windmill", "cytoplasm": ("Jelly", "swell"), "sky": "Borrowedcow"}
ORIGIN = {
    "maker": "a living colony that feeds on what the current brings past the core",
    "today": "a plant stands still when a vessel passes",
    "needs": "a rooted lifeform that draws back into the ground when a vessel comes near and rises again behind it",
}
RAY = W.unit(np.array([0.42, 0.72, 0.55]))
_flow = D.wander(17, 1.1, lean=W.unit(np.array([0.2, -0.3, 0.93])))
AHEAD = _flow(RAY)
SIDE = np.cross(RAY, AHEAD)


def shade(d):
    """How far inside the ray's shadow a direction is: 1 under its middle, 0 at the edge, below 0 outside."""
    if d @ RAY < 0.2:
        return -1.0
    x, y = d @ AHEAD, d @ SIDE
    return 1 - (abs(y) / 0.62 + abs(x) / 0.44)


def kind(d):
    """Three species, each holding its own ground."""
    return int(np.argmax([d @ a for a in KINDS]))


KINDS = [W.unit(np.array(a, float)) for a in ((1, 0.1, 0.2), (-0.4, 0.95, -0.1), (-0.4, -0.35, 0.85), (-0.5, -0.6, -0.8), (0.5, 0.4, -0.95), (0.3, -1, -0.1))]


def eel(w, d, long, thick, team, rng):
    up, run = d, -_flow(d)                                   # it faces up the current
    s = np.cross(up, run) * rng.uniform(-0.35, 0.35)
    base = d * 440
    hook = 46 + thick
    P = [base, base + up * long * 0.45 - run * long * 0.10, base + up * long * 0.85 - run * long * 0.34 + s * long * 0.4,
         base + up * (long + hook * 0.7) - run * long * 0.20 + s * long * 0.5, base + up * (long + hook) + run * hook * 0.6 + s * long * 0.45,
         base + up * (long + hook * 0.55) + run * hook * 1.7 + s * long * 0.4]
    C = B.bezier(P, 60)
    path = lambda q: C[min(59, int(q * 59))] + (C[min(59, int(q * 59) + 1)] - C[min(59, int(q * 59))]) * ((q * 59) % 1)
    body = B.Body(path, [(0, thick * 0.7), (0.5, thick), (0.88, thick * 1.08), (1, thick * 0.72)], back=up + run * 0.01)
    w.part = "eel"
    rows = max(5, int(body.length(50) / 34))
    body.lay(w, rows, thick * 1.15, lambda q, f, i, k: W.BLUE if i % 5 == 3 else team, thick=6, stagger=0.5)
    e, g = C[-1], W.unit(C[-1] - C[-4])
    b = W.unit(np.cross(g, up))
    n = np.cross(b, g)
    n = n if n @ up > 0 else -n
    w.part = "face"
    w.add(e + g * thick * 0.62 + n * thick * 0.35, W.frame(g + n * 0.12, n), (thick * 1.15, thick * 0.6, thick * 1.5), team)
    w.add(e + g * thick * 0.5 - n * thick * 0.62, W.frame(g - n * 0.5, n), (thick * 0.95, thick * 0.35, thick * 1.2), team)
    for m in (-1, 1):
        w.add(e + g * thick * 0.35 + b * m * thick * 0.82 + n * thick * 0.42, W.frame(b, g), (thick * 0.62, thick * 0.62, thick * 0.4), W.BLUE)


def field(w):
    rng = np.random.default_rng(SEED)
    spots = D.scatter(rng, 112, 0.27)
    done = []
    for k, d in enumerate(spots):
        t = W.TEAMS[kind(d) % 3]
        thick = (18, 22, 20)[kind(d) % 3] * rng.uniform(0.92, 1.1)
        in_ = shade(d)
        long = (330 + 150 * math.sin(3 * d[0] + 2 * d[1] + 1) + rng.uniform(-50, 50)) * min(1, max(0.12, 0.12 - 2.6 * in_))
        u, v = W.tangent_pair(d)
        w.part = "burrow"                                    # a collar of sand round every hole
        w.ring(d * 432, d, thick + 17, 17, 11, 9, W.BLUE if k % 4 == 0 else t, face="axis")
        if in_ < 0.78 or k % 2:
            eel(w, d, max(16, long), thick, t, rng)
        done.append(d)
    return np.array(done)


def sand(w, holes):
    """Ripples lie across the current and break round every burrow."""
    w.part = "ripple"
    across = lambda d: np.cross(d, _flow(d))
    lines = D.streams(across, 0.082, step=0.034, longest=26, shortest=3, seed=6, stop=lambda d: (holes @ d).max() > math.cos(0.088))
    for k, line in enumerate(lines):
        t = W.TEAMS[(kind(line[len(line) // 2]) + 1) % 3]
        lean = _flow(line[len(line) // 2])
        w.rod(line * 431, 25, 8, 30, t, normal=lambda p, lean=lean: W.unit(p) + lean * 0.45, taper=lambda s: 0.4 + 0.7 * math.sin(math.pi * min(1, max(0, s))))
        if k % 3 == 0:
            q = W.unit(line[-1] + (line[-1] - line[-2]) * 1.0)
            w.sow(q * 424, q, (W.BED, W.CLIMB)[k // 3 % 2])


def ray(w):
    """A diamond as wide as the core, gliding up the current, with the last beat still running out along its wings."""
    N = 15
    skin = {}
    for i in range(-N, N + 1):
        y = i / N
        a = abs(y)
        half = 0.40 * (1 - a) ** 0.72 + 0.014
        lead = 0.30 * (1 - a) ** 0.9 - 0.06 * a
        rows = max(1, int(half * 2 * 990 / 47))
        for j in range(rows):
            x = lead - (j + 0.5) / rows * half * 1.75
            r = 965 + 105 * math.sin(2.5 * a - 0.35) * a - 30 * (x / 0.4) ** 2
            c = W.unit(RAY + AHEAD * x + SIDE * 0.78 * y) * r
            skin[i, j] = c
            z = W.unit(AHEAD - c / r * (AHEAD @ c / r))
            s = np.cross(c / r, z)
            tilt = (105 * (math.sin(2.5 * a - 0.35) + 2.5 * a * math.cos(2.5 * a - 0.35))) / 770 * (1 if y > 0 else -1)
            nn = W.unit(c / r - s * tilt)
            w.part = "wing"
            spot = (i * 5 + j * 3) % 13 == 0 and a > 0.15
            w.plate(c, nn, z, (44, 9, 41), W.BLUE if spot or j == 0 else W.TEAMS[0])
            if a < 0.34 and 0 < j < rows - 1:
                bulk = 44 * math.cos(a / 0.34 * 1.5)
                if bulk > 14:
                    w.part = "back"
                    w.plate(c + c / r * bulk, W.unit(c / r + s * y * 1.6), z, (42, 9, 40), W.TEAMS[0])
                    w.part = "belly"
                    w.plate(c - c / r * bulk * 0.8, c / r, z, (38, 7, 34), W.TEAMS[2] if j % 4 else W.BLUE)
    for m in (-1, 1):
        w.part = "back"
        e = W.unit(RAY + AHEAD * 0.20 + SIDE * 0.075 * m) * 1036
        w.ring(e, RAY + SIDE * m * 0.6, 15, 13, 11, 7, W.TEAMS[1], face="out")
    P = [W.unit(RAY - AHEAD * (0.36 + 0.55 * t) + SIDE * 0.10 * math.sin(5 * t) * t) * (975 + 45 * math.sin(3 * t)) for t in np.linspace(0, 1, 40)]
    w.part = "tail"
    w.rod(P, 21, 17, 34, lambda k, n: W.BLUE if k % 4 == 3 else W.TEAMS[0], normal=RAY, taper=lambda t: 1.15 - 0.85 * t)
    w.sow(W.unit(RAY - AHEAD * 0.05) * 1052, RAY, W.LEDGE)


def drift(w):
    """What the eels are eating: short curls of plankton in files along the current."""
    rng = np.random.default_rng(SEED + 1)
    rm = D.Room(w)
    w.part = "plankton"
    for k, line in enumerate(D.streams(_flow, 0.30, step=0.05, longest=40, shortest=8, seed=3)):
        r = 900 + 190 * math.sin(2.4 * k)
        t = W.TEAMS[k % 3]
        for i in range(1, len(line) - 1, 2):
            p = line[i] * (r + 60 * math.sin(0.5 * i + k))
            g = W.unit(line[i + 1] - line[i - 1])
            if not rm.free(p, 34, 14):
                continue
            u, v = np.cross(g, line[i]), line[i]
            for q in range(3):
                a = i * 0.8 + q * 1.1
                w.add(p + (u * math.cos(a) + v * math.sin(a)) * 13 + g * (q - 1) * 13, W.frame(-u * math.sin(a) + v * math.cos(a) + g * 0.8, g), (8, 6, 17), W.BLUE if q == 1 and i % 4 == 1 else t)


def build(w):
    holes = field(w)
    sand(w, holes)
    ray(w)
    drift(w)
    B.plots(w, W.LEDGE, 8, parts=("wing",))
    B.plots(w, W.BASKET, 9, air=(620, 800))
    B.plots(w, W.WATER, 9, air=(820, 1090))
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    D.paint(w, eel=W.TEAMS[2], wing=W.TEAMS[1], back=W.TEAMS[1], belly=W.TEAMS[1], face=W.TEAMS[1], tail=W.TEAMS[1], plankton=W.TEAMS[1], ripple=W.TEAMS[0], burrow=W.TEAMS[0])
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (W.unit(RAY * 0.25 + SIDE * 0.9 - AHEAD * 0.2) * 1230).tolist(), "target": (RAY * 180).tolist(), "fov": 84},
    "field": {"pos": (W.unit(-RAY + SIDE * 0.7) * 640).tolist(), "target": (W.unit(-RAY * 0.5 + SIDE * 0.9 + AHEAD * 0.5) * 600).tolist(), "fov": 90},
    "ray": {"pos": (W.unit(RAY * 0.7 + AHEAD * 0.95 + SIDE * 0.35) * 760).tolist(), "target": (RAY * 880).tolist(), "fov": 88},
    "rim": {"pos": (W.unit(RAY + SIDE * 1.0 - AHEAD * 0.3) * 860).tolist(), "target": (W.unit(RAY + SIDE * 0.2) * 540).tolist(), "fov": 84},
}
FLORA = [
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "TubeWorm", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.6},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ray", "Time"), ("Ray", "Space"), ("Tadpole", "Charge"), ("Eel", "Mass"), ("Eel", "Charge"), ("Wisp", "Time"), ("Turtle", "Mass"))]
HIVES = []
