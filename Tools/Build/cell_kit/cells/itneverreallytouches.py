"""The tip of a very fine needle feeling its way over atoms: a scanning microscope whose point ends in one atom, going up and down over rows of round hills, and a ring of atoms somebody has pushed into a corral with ripples in it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itneverreallytouches"
SEED = 2647
NAME = "You Have Never Really Touched Anything"
DESCRIPTION = "It is a needle, and at the end of the needle there is a point, and at the end of the point there is one. It goes along. It does not touch. It gets near enough for something to jump across, and if more jumps it goes up a bit, and if less jumps it comes down, and somebody writes down how high. That is all, line after line, like mowing. In the morning there was a picture, and it was hills. So then they used it to push them about, and made a pond."
ORIGIN = {
    "maker": "a needle, a piece of rubber, and somebody who hung it all on springs",
    "today": "line two hundred and six of five hundred and twelve",
    "needs": "a very steady table, and the lorries to stay off the road",
}
HILLS, NEEDLE, RING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
FLOOR = -560.0
POND = 560.0


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def ripple(r):
    """The pond inside the ring: it has waves in it, although nobody has put a finger in."""
    return 62 * math.cos(r / POND * math.pi * 3.0) * (1 - 0.35 * r / POND) if r < POND else 0


def hills(w):
    """The ground, which is rows of round hills, each of them one."""
    s = 122.0
    for i in range(-10, 11):
        for k in range(-10, 11):
            x, z = s * (i + 0.5 * (k % 2)), s * 0.866 * k
            r = math.hypot(x, z)
            y = FLOOR + ripple(r) - 0.00016 * r * r
            if abs(r - POND) < 74 or r > 960 or math.hypot(r, y) > 1125:
                continue
            for q in W.fibonacci(14):
                if q[1] < 0.02:
                    continue
                w.part = "hills"
                w.plate(np.array([x, y, z]) + q * [52, 46, 52], q, W.tangent_pair(q)[0], (46, 12, 46), W.BLUE if q[1] > 0.86 else HILLS)
    for i in range(24):                                                      # and the ones that somebody pushed, one at a time, into a ring
        a = math.tau * i / 24
        ball(w, [POND * math.cos(a), FLOOR + 52, POND * math.sin(a)], 58, RING, "ring", 16, 17, 7)


def needle(w):
    """The needle, all the way down to the point, and all the way down the point to one."""
    s = 104.0
    for j in range(8):
        y = 505 + 88 * j
        m = j
        for i in range(-m, m + 1):
            for k in range(-m, m + 1):
                x, z = s * (i + 0.5 * (k % 2)) + (s * 0.25 if j % 2 else 0), s * 0.866 * k + (s * 0.29 if j % 2 else 0)
                r = math.hypot(x, z)
                if r > 26 + 60 * j or r < 60 * j - 92 or r * r + y * y > 1105 ** 2:
                    continue
                ball(w, [x, y, z], 50, NEEDLE if j else RING, "needle", 11, 14, 5 if j else 0)


def jumping(w):
    """What jumps across: nothing you could call a thing, more of a chance of one."""
    for i in range(40):
        a, u = i * W.GOLDEN, (i + 0.5) / 40
        y = 430 - 900 * u
        r = 470 + 34 * math.sin(u * 14)
        r = math.sqrt(max(0, 462 ** 2 - y * y)) + 26 + 18 * math.sin(i * 1.9)
        w.part = "jumping"
        w.plate([r * math.cos(a), y, r * math.sin(a)], [math.cos(a), 0, math.sin(a)], UP, (13, 13, 58), RING if i % 3 else W.BLUE)


def lines(w):
    """The picture, one line after another, standing up behind: the same hills, drawn by somebody who has only felt them."""
    for m in range(9):
        z = 330 + 62 * m
        y0 = -190 + 74 * m
        pts = []
        for x in np.arange(-690, 691, 46):
            h = 34 * abs(math.sin(x / 122 * math.pi + (m % 2) * 1.57)) + (120 * math.exp(-((x - 330) / 70) ** 2) if m in (3, 4) else 0) + (120 * math.exp(-((x + 330) / 70) ** 2) if m in (3, 4) else 0)
            pts.append(np.array([x, y0 + h, z + 130]))
        for p, q in zip(pts, pts[1:]):
            c = (p + q) / 2
            if 480 < np.linalg.norm(c) < 1110:
                w.part = "lines"
                w.plate(c, [0, 0.4, -1], q - p, (17, 11, np.linalg.norm(q - p) * 0.95), HILLS if m % 3 else W.BLUE)


def build(w):
    needle(w)
    hills(w)
    jumping(w)
    lines(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "needle", "ring", "hills", "jumping", "lines")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 260, -1080], [0, -40, 0], 110),
    "pond": eye([620, 120, -780], [-40, -520, 60], 104),
    "needle": eye([-540, 420, -700], [60, 640, 20], 100),
    "above": eye([760, 560, -300], [0, -300, 0], 106),
}
PARTS = {"nucleus": "Nearlythere", "membrane": "Neurons", "cytoplasm": ("Solution", "layers"), "sky": "Controlroom"}
FLORA = [
    {"species": "Coccolith", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.6},
    {"species": "Banksia", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Gecko", "Time", 3), ("Firefly", "Charge", 5), ("Moth", "Space", 3))]
HIVES = []
