"""Corrugated cardboard, gone into: wavy sheets glued between flat ones, bent once round the core, torn open at the front, with a strip of tape half off.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "biggerbox"
SEED = 2069
NAME = "It Came in a Much Bigger Box"
DESCRIPTION = "Inside the box there was another box. Inside that there was a lot of brown paper, and a thing full of air, and a note about returns, and right in the middle was the core, and it is a spoon. But look at the side of it, where it has been torn. It is flat, then it is waves, then it is flat again, and it hardly weighs anything, and you can stand on it. Fly along inside the waves. Each of them is a tunnel, and they all go the whole way through and come out at the other side, and it is mostly air that is holding everything up. The tape has come half off, and it has brought some of the box with it. The cat has already moved into the big one. The cat does not want the spoon."
ORIGIN = {
    "maker": "somebody in a warehouse who had only the one size left",
    "today": "it has been signed for by a neighbour",
    "needs": "a hundred long tunnels, side by side, that weigh nothing",
}
FLAT, WAVE, TAPE = W.TEAMS
AX = W.unit([0.86, 0.22, 0.46])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
if T[1] < 0:
    T = -T
if S[2] < 0:
    S = -S
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def there(a, r, h):
    """Torn away at the front: more of it gone the further out, along a ragged edge."""
    a = (a - 1.20 + math.pi) % math.tau - math.pi
    edge = 0.34 + 0.55 * (r - 500) / 500 + 0.13 * math.sin(h / 95.0) + 0.07 * math.sin(h / 37.0 + r)
    return abs(a) > edge


def sheets(w):
    """Three flat rounds and two wavy ones between, the waves running along the axis so that every one is a tunnel."""
    for k, r in enumerate((520.0, 745.0, 970.0)):
        n = int(round(math.tau * r / 84))
        for j in range(n):
            a = math.tau * (j + 0.5) / n
            for i in range(-7, 8):
                h = i * 86.0
                p = at(a, r, h)
                if ok(p) and there(a, r, h) and (k < 2 or abs(i) < 7):
                    w.part = "flat"
                    w.plate(p, at(a, 1.0), AX, (math.tau * r / n * 0.94, 4, 81), W.BLUE if k == 1 and i % 5 == 0 or k == 2 and (i in (2, 3) and j % 9 < 4) else FLAT)
    for r0, waves in ((632.0, 13), (857.0, 18)):
        m = waves * 8
        pts = [(math.tau * j / m, r0 + 84 * math.sin(math.tau * j / 8)) for j in range(m + 1)]
        for j in range(m):
            (a0, q0), (a1, q1) = pts[j], pts[j + 1]
            a = (a0 + a1) / 2
            for i in range(-6, 7):
                h = i * 96.0 + 20
                c0, c1 = at(a0, q0, h), at(a1, q1, h)
                p, d = (c0 + c1) / 2, c1 - c0
                if ok(p) and there(a, r0, h):
                    w.part = "wave"
                    w.plate(p, np.cross(AX, d), AX, (np.linalg.norm(d) * 0.93, 4, 91), W.BLUE if j % 8 in (1, 2) else WAVE)


def tape(w):
    """The tape: a wide strip along the outside, peeling off at one end and curling back with bits of box on it."""
    a0 = 1.20 - 1.32
    for i in range(24):
        h, r = -520 + 58 * i, 1010.0
        lift = max(0.0, h - 60)
        if lift > 0:                                                         # it curls back over itself
            f = min(math.pi * 1.35, lift / 190)
            h, r = 60 + 190 * math.sin(f), 1000 + 105 * (1 - math.cos(f))
            n = at(a0, 1.0) * math.cos(f) - AX * math.sin(f)
            g = AX * math.cos(f) + at(a0, 0.55) * math.sin(f)
            if lift / 190 > math.pi * 1.35:
                break
        else:
            n, g = at(a0, 1.0), AX
        for j in range(-1, 2):
            p = at(a0 + j * 0.082, r, h)
            if ok(p, 446, 1160):
                w.part = "tape"
                w.plate(p, n, g, (78, 20, 55), W.BLUE if j == 0 and i % 3 == 0 else TAPE)


def inside(w):
    """What was round the spoon: pillows of air and torn strips coming out at the front."""
    rng = np.random.default_rng(SEED)
    for k, (a, r, h) in enumerate(((1.15, 700, 250), (1.35, 880, -60), (0.95, 720, -330), (1.7, 760, 470), (1.55, 640, -560))):
        c = at(a, r, h)
        m = W.unit(at(a, 1.0) + rng.normal(size=3) * 0.4)
        u, v = W.tangent_pair(m)
        for i in range(-2, 3):
            for j in range(-2, 3):
                for s in (-1, 1):
                    if abs(i) == 2 and abs(j) == 2:
                        continue
                    fat = 62 * (1 - (i / 2.7) ** 2) * (1 - (j / 2.7) ** 2)
                    p = c + u * i * 50 + v * j * 50 + m * s * fat
                    if ok(p):
                        w.part = "pillow"
                        w.plate(p, m * s + u * 0.45 * i * 0.6 + v * 0.45 * j * 0.6, u, (47, 17, 47), TAPE if (i + j) % 4 else W.BLUE)
    for k in range(18):
        a, h = 1.20 + rng.uniform(-0.7, 0.7), rng.uniform(-560, 560)
        q = at(a, 560, h)
        d = W.unit(at(a, 1.0) + rng.normal(size=3) * 0.6)
        side = W.unit(np.cross(d, rng.normal(size=3)))
        for i in range(9):
            q = q + d * 46
            d = W.unit(d + np.cross(side, d) * 0.42 * math.sin(i * 0.9 + k) - UP * 0.05)
            if ok(q):
                w.part = "strip"
                w.plate(q, np.cross(side, d), d, (30, 9, 43), WAVE)


def build(w):
    inside(w)
    tape(w)
    sheets(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tape", "pillow", "wave", "strip", "flat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(1.05, 640, 930), at(1.2, 60, 0), 112),
    "tunnel": eye(at(2.9, 640, 900), at(2.6, 640, -200), 104),
    "front": eye(at(1.15, 1120, 60), [0, 0, 0], 110),
    "tape": eye(at(0.35, 1090, 420), at(-0.3, 760, -60), 100),
}
PARTS = {"nucleus": "Knot", "membrane": "PaperChains", "cytoplasm": ("Ash", "even"), "sky": "Hewastoldawallaby"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Kitten", "Charge", 3), ("Silverfish", "Time", 5), ("Isopod", "Mass", 3), ("Moth", "Space", 4))]
HIVES = []
