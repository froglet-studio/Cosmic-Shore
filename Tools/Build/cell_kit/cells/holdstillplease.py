"""You have been given something with a very small amount of the opposite of everything in it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "holdstillplease"
SEED = 2695
NAME = "Twenty Minutes, and Do Not Scratch Your Nose"
DESCRIPTION = "They have given you sugar with a tiny lamp in it, and the sugar has gone where the work is being done. Every so often in there a speck of the opposite of matter meets a speck of you, and both of them are gone, and two flashes fly out in exactly opposite ways. Round your head there is a ring of little windows. When two of them light at the same moment somebody rules a line between the two, and does it again a million times, and where the lines cross most, that is where you were thinking about lunch."
SUBJECT = "A PET scan, positrons from radioactive sugar meeting electrons in a brain and giving two flashes in a ring of detectors."
ORIGIN = {
    "maker": "a ring of little windows, and a speck of the opposite of matter",
    "today": "minute eleven, and your nose itches",
    "needs": "for you to lie still and think about something",
}
WINDOW, YOU, FLASH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([0.30, 0.16, -0.94])                                          # along the bed
A = W.unit(np.cross(UP, AXIS))
B = np.cross(AXIS, A)


def on(r, f, z=0.0):
    return (A * math.cos(f) + B * math.sin(f)) * r + AXIS * z


def ring(w):
    """The ring of windows, five deep, each one a square of glass with a box of wires behind it."""
    for k in range(-2, 3):
        z = 78 * k
        for i in range(72):
            f = math.tau * i / 72
            o = on(1, f)
            w.part = "window"
            w.plate(on(870, f, z), -o, AXIS, (62, 7, 62), W.BLUE if (i + k) % 9 == 0 else WINDOW)
            if (i + k) % 2:
                w.part = "wires"
                w.plate(on(925, f, z), np.cross(o, AXIS), o, (13, 34, 62), WINDOW)
    for s in (-1, 1):                                                        # the smooth white front of it
        for m, r in enumerate((900, 962, 1024)):
            n = int(math.tau * r / 66)
            for i in range(n):
                f = math.tau * (i + 0.5 * (m % 2)) / n
                w.part = "front"
                w.plate(on(r, f, s * (232 - 24 * m)), AXIS, on(1, f), (54, 8, 56), W.BLUE if m == 1 and i % 4 else WINDOW)


def lines(w):
    """Two flashes that go opposite ways are one line. A great many of them, and where they cross is where you were thinking."""
    rng = np.random.default_rng(12)
    spots = [np.array([360.0, 420.0]), np.array([-450.0, 300.0]), np.array([60.0, -520.0])]
    for i in range(240):
        c = spots[(0, 0, 0, 1, 1, 2)[i % 6]] + rng.normal(0, 26, 2)
        f = rng.uniform(0, math.pi)
        d = np.array([math.cos(f), math.sin(f)])
        z = rng.normal(0, 62)
        b = float(c @ d)
        q = b * b - float(c @ c) + 842 ** 2
        ends = [-b - math.sqrt(q), -b + math.sqrt(q)]
        for e in (0, 1):
            pts = []
            for t in np.linspace(0, ends[e], 60)[2:]:
                x = c + d * t
                p = A * x[0] + B * x[1] + AXIS * z
                if not fits(p, 470):
                    break
                pts.append(p)
            if len(pts) > 4 and i < 170:
                w.part = "line"
                w.rod(pts, 9, 9, 62, FLASH if i % 5 else W.BLUE, fill=0.62)
        for t in ends:                                                       # and the two windows that saw it
            x = c + d * t
            o = W.unit(A * x[0] + B * x[1])
            w.part = "lit"
            w.plate(o * 838 + AXIS * z, -o, AXIS, (34, 14, 34), FLASH)
    for c, s in zip(spots, (88, 66, 56)):
        ball(w, A * c[0] + B * c[1], s, FLASH, "where you were thinking", 24, 20, 6)


def you(w):
    """You, on your back on a narrow bed with your feet sticking out, seen from the end your feet are at."""
    down = -B
    for j in range(16):                                                      # the bed
        z = 300 + 52 * j
        for i in range(-3, 4):
            c = AXIS * z + down * 560 + A * 60 * i
            if fits(c):
                w.part = "bed"
                w.plate(c, B, AXIS, (52, 19, 45), YOU if abs(i) < 3 else W.BLUE)
    for s in (-1, 1):
        for j in range(11):                                                  # two legs under a blanket
            c = AXIS * (320 + 54 * j) + down * (470 - 5 * math.sin(j)) + A * s * 78
            for i in range(7):
                f = math.pi * i / 6
                o = A * math.cos(f) + B * math.sin(f)
                if fits(c + o * 62):
                    w.part = "blanket"
                    w.plate(c + o * 62, o, AXIS, (29, 18, 46), YOU if (j + i) % 4 else W.BLUE)
        foot = AXIS * 930 + down * 440 + A * s * 84
        for j in range(5):                                                   # and two socks, one with a hole in
            for i in range(7):
                f = math.pi * (i / 6)
                o = A * math.cos(f) + AXIS * math.sin(f) * 0.6
                x = foot + B * 38 * j + o * (46 - 3 * j)
                if fits(x) and not (s == 1 and j == 4 and i in (3, 4)):
                    w.part = "sock"
                    w.plate(x, o, B, (22, 14, 32), YOU if j % 2 else FLASH)
        if s == 1:
            ball(w, foot + B * 190, 25, W.BLUE, "toe", 9, 13)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    you(w)
    lines(w)
    ring(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "toe", "sock", "where you were thinking", "lit", "line", "window", "blanket", "bed", "front", "wires")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([220, 420, -1050], [0, -40, 0], 112),
    "through": eye([-140, 60, 1080], [0, 0, 0], 110),
    "feet": eye([700, 60, -900], [120, -240, -420], 102),
    "side": eye([-1000, 460, -330], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Itwassoupwhenhesetoff", "membrane": "Hourglasses", "cytoplasm": ("Pencil", "rays"), "sky": "Clockface"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Sloth", "Mass", 2), ("Firefly", "Charge", 5), ("Moth", "Time", 4), ("Koala", "Space", 2))]
HIVES = []
