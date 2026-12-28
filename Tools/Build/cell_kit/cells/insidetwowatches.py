"""Two things hit each other in the middle, and everybody round the outside is writing down what flew past.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "insidetwowatches"
SEED = 2776
NAME = "The Best Way to See Inside Two Watches"
DESCRIPTION = "It is a ring under some fields, and it takes an hour and a half to cycle round it. They send some very small things one way and some more of them the other way, as fast as anything can go, and in one place they let them meet. It is like finding out how a watch works by throwing two of them at each other. You don't see the bang. You see the bits going out through one layer after another, and the bent ones, and the ones that stop. Then you work back. The odd thing is that sometimes what comes out is much heavier than what went in, and it was not in either of them. It is there for no time at all. They had been waiting for it for forty-eight years, and somebody cried."
SUBJECT = "A particle collider, two beams of protons meeting head on, tracks curling in a detector's layers, the Higgs boson, calorimeter."
ORIGIN = {
    "maker": "ten thousand people, and one very long tunnel",
    "today": "somebody has opened a bottle",
    "needs": "another ten years, and a bigger ring",
}
TRACK, INNER, TOWER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AX = W.unit([0.80, 0.10, -0.62])
A = W.unit(np.cross(AX, UP))
B = np.cross(A, AX)
CUT = math.atan2(float(B @ W.unit([-0.35, 0.50, -1.0])), float(A @ W.unit([-0.35, 0.50, -1.0])))


def at(x, f, r):
    return AX * x + (A * math.cos(f) + B * math.sin(f)) * r


def out(f):
    return A * math.cos(f) + B * math.sin(f)


def off(f):
    return abs((f - CUT + math.pi) % math.tau - math.pi)


HITS = [(0.55, 0.10, 330), (1.35, -0.55, 250), (2.35, 0.45, 390), (3.25, -0.20, 300), (3.95, 0.75, 210), (4.75, 0.05, 420), (5.45, -0.70, 260), (0.05, 0.62, 220), (1.9, 0.0, 280), (2.8, -0.75, 330), (4.3, -0.4, 260), (5.9, 0.35, 300), (0.9, 0.75, 250), (3.6, 0.3, 240)]


def barrel(w):
    """One layer after another, with the front left off."""
    for j in range(-9, 10):                                                  # silver, close in
        for k in range(32):
            f = math.tau * (k + 0.5 * (j % 2)) / 32
            if off(f) < 0.95 or (j + k) % 2:
                continue
            p = at(48.0 * j, f, 545)
            if fits(p, 470, 1150):
                w.part = "inner"
                w.plate(p, out(f), AX, (76, 11, 40), INNER if j % 3 else W.BLUE)
    for j in range(-7, 8):                                                   # and the ones that measure how hard it hit
        for k in range(36):
            f = math.tau * k / 36
            if off(f) < 1.05:
                continue
            x = 78.0 * j
            hit = max(h * math.exp(-(((f - g + math.pi) % math.tau - math.pi) / 0.20) ** 2 - ((x / 640 - s) / 0.15) ** 2) for g, s, h in HITS)
            n = 1 + int(hit / 46)
            for m in range(n):
                p = at(x, f, 650 + 46 * m)
                if fits(p, 470, 1160):
                    w.part = "tower"
                    w.plate(p, AX, out(f), (62 - 2 * m, 30, 42), TOWER if m else W.BLUE)
    for ring_, r in enumerate((880, 985)):                                   # and right on the outside, eight flat walls
        for side in range(8):
            f = math.tau * (side + 0.5) / 8
            if off(f) < 1.25:
                continue
            o, s = out(f), np.cross(AX, out(f))
            for j in range(-6, 7):
                for k in range(-4, 5):
                    y = 78.0 * k
                    if abs(y) > r * 0.39:
                        continue
                    p = AX * 80 * j + o * r + s * y
                    if fits(p, 480, 1165) and (j + side) % 5:
                        w.part = "outer"
                        w.plate(p, o, AX, (74, 9, 76), W.BLUE if ring_ else INNER if abs(k) < 1 else W.BLUE)


def tracks(w):
    """What flew past. The slow ones are bent the most, and two of them went out through everything."""
    rng = np.random.default_rng(2012)
    for i in range(74):
        f0, x1 = rng.uniform(0, math.tau), rng.uniform(-1.3, 1.3)
        bend = rng.choice([-1, 1]) * rng.uniform(0.1, 1.9) ** 1.4
        far = 640 if i > 3 else 1130
        if i <= 3:
            f0, x1, bend = CUT + (-0.75, 0.6, 2.4, -2.2)[i], (0.25, -0.3, 0.4, -0.5)[i], 0.10
        last = None
        for k in range(60):
            r = 440 + 24 * k
            t = (r - 440) / 640
            p = at(x1 * r * 0.72, f0 + bend * t, r)
            if r > far or not fits(p, 452, 1160):
                if r > far:
                    break
                last = None
                continue
            if last is not None:
                w.part = "far track" if i <= 3 else "track"
                w.plate((p + last) / 2, W.unit(p), p - last, (26 if i <= 3 else 19, 18 if i <= 3 else 13, np.linalg.norm(p - last) + 1), TOWER if i <= 3 else TRACK if i % 5 else W.BLUE)
            last = p


def beams(w):
    """The two lots, coming to meet each other in bunches, with the magnets round them."""
    for e in (-1, 1):
        for k in range(17):
            x = 470 + 40 * k
            for s in range(3):
                g = math.tau * s / 3 + 0.5 * k * e
                p = at(x * e, g, 19)
                w.part = "beam"
                w.plate(p, out(g), AX, (24, 15, 32), TRACK if k % 4 < 3 else W.BLUE)
        for m in range(4):
            for k in range(16):
                f = math.tau * k / 16
                r = 92 + (17 if k % 4 == 0 else 0)
                p = at((760 + 98 * m) * e, f, r)
                if fits(p, 470, 1165):
                    w.part = "magnet"
                    w.plate(p, out(f), AX, (36, 30, 74), INNER if k % 4 == 0 else W.BLUE)


def build(w):
    tracks(w)
    beams(w)
    barrel(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "far track", "track", "beam", "magnet", "inner", "tower", "outer")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 420, -1090], [0, -20, 0], 114),
    "tracks": eye([-520, 360, -860], [120, -60, 0], 100),
    "end": eye([-300, 160, 1080], [0, 0, 0], 110),
    "above": eye([-200, 1080, -300], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Youarefeelingsleepy", "membrane": "Clockwork", "cytoplasm": ("Waiting", "layers"), "sky": "Tenpaces"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
