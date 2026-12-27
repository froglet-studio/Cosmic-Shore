"""When it is going to rain, one of them rings the bell.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "leechesknow"
SEED = 2939
NAME = "They Know Before You Do"
DESCRIPTION = "A doctor found out that leeches do not like thunder. They can tell the day before. They go up. So he got twelve bottles and he put a leech in each one, and he stood them in a ring, so that they could all see each other and not be lonely. And at the top of every bottle there was a bit of whalebone, on a string, and the string went to a hammer, and there was a bell in the middle. So if one leech rang it, that was only one leech. But if they all rang it you had to get the washing in. He wanted the government to have one on every beach. They got a barometer."
SUBJECT = "The Tempest Prognosticator of George Merryweather, 1851: twelve leeches in glass bottles round a bell, climbing before a storm and tripping whalebone hammers"
ORIGIN = {
    "maker": "a doctor in Whitby, who was fond of them",
    "today": "eleven of them have gone up, and one is thinking about it",
    "needs": "the bell to go, and then somebody to get the washing in",
}
GLASS, LEECH, BRASS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def build(w):
    for m in range(9):                                                       # the bell, and it is over the top of everything
        a = 0.14 + 0.165 * m
        r = 610 * math.sin(a) ** 0.72 * (1 if m < 8 else 1.09)
        y = 640 * math.cos(a) + 190 - 14 * m
        ring(w, UP * y, UP, r, max(8, int(math.tau * r / 60)), (22, 66 if m > 1 else 50), BRASS if m not in (6,) else W.BLUE, "bell", tilt=0.9 * math.cos(a) / max(0.35, math.sin(a)))
    for i in range(7):
        ring(w, UP * (905 + 33 * i), UP, (26, 44, 60, 60, 46, 30, 16)[i], 9, (12, 28), BRASS, "knob")
    for k in range(12):
        g = math.tau * (k + 0.5) / 12
        o, t = np.array([math.sin(g), 0, -math.cos(g)]), np.array([math.cos(g), 0, math.sin(g)])
        c = o * 850 - UP * 330
        for m in range(8):                                                   # a bottle each
            r = 122 if m < 5 else (104, 62, 48)[m - 5]
            for i in range(12):
                e = math.tau * (i + 0.5) / 12
                q = o * math.cos(e) + t * math.sin(e)
                if m in (0, 4) or i % 3 == 0 or m > 5:
                    fill(w, c + UP * (58 * m - 60) + q * r, q + UP * (0.9 if m == 5 else 0), UP - q * (0.9 if m == 5 else 0), (math.tau * r / 12 * (0.84 if m in (0, 4) or m > 5 else 0.3), 10, 53), GLASS if not (m == 3 and i == 0) else W.BLUE, "bottle")
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i * i + j * j < 7:
                    fill(w, c + o * 47 * i + t * 47 * j - UP * 58, UP, t, (43, 9, 43), GLASS, "water")
        up = 0 if k == 7 else 130 + 45 * (k * 5 % 4)                          # and somebody in it
        pts = [c - UP * 30 + UP * up + o * -30 + t * (46 * math.sin(1.25 * i + k)) + UP * (30.0 * i) for i in range(6)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            r = (22, 30, 33, 28, 18)[i]
            d = W.unit(b - a)
            x, y = W.tangent_pair(d)
            for e in range(7):
                h = math.tau * e / 7
                q = x * math.cos(h) + y * math.sin(h)
                fill(w, (a + b) / 2 + q * r, q, d, (math.tau * r / 7 * 0.88, 11, np.linalg.norm(b - a) * 0.84), LEECH, "leech")
        a, b = c + UP * 420 - o * 6, o * 650 + UP * (340 + (0 if k == 7 else 26))    # the hammer, and it goes to the bell
        T.limb(w, [a, (a + b) / 2 + UP * 40, b], 9, BRASS, 44)
        for i in range(8):
            h = math.tau * i / 8
            q = t * math.cos(h) + UP * math.sin(h)
            fill(w, b + q * 27, q, o, (18, 12, 50), LEECH, "hammer")
        for m in range(9):                                                   # a twirly bit in between, because he wanted it to be nice
            h = math.tau * (k + 1) / 12
            oo, tt = np.array([math.sin(h), 0, -math.cos(h)]), np.array([math.cos(h), 0, math.sin(h)])
            s = 0.55 * m
            q = tt * math.cos(s) + UP * math.sin(s)
            fill(w, oo * 835 - UP * 250 + q * (62 - 5.5 * m), q, np.cross(q, oo), (13, 26, 28), BRASS, "twirl")
    for m, (r, y, h) in enumerate(((985, -470, 56), (1000, -525, 40), (940, -580, 62), (880, -640, 50), (900, -690, 44))):
        ring(w, UP * y, UP, r, int(math.tau * r / 62), (24, h), (LEECH, LEECH, BRASS) if m == 2 else BRASS if m % 2 else LEECH, "stand")
    for m in range(1, 9):
        r = 90.0 * m + 180
        ring(w, UP * (-452 - (0 if m > 2 else 30)), UP, r, int(math.tau * r / 82), (74, 20), (LEECH, W.BLUE) if m % 4 == 0 else LEECH, "floor", skip=None)
    for k in range(6):                                                       # feet
        g = math.tau * k / 6
        o = np.array([math.sin(g), 0, -math.cos(g)])
        T.limb(w, [o * 820 - UP * 730, o * 730 - UP * 810, o * 780 - UP * 860], 38, BRASS, 44)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "leech", "hammer", "bottle", "water", "limb", "bell", "knob", "twirl", "stand", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, 40, 0], 118),
    "bottle": eye([-360, -130, -1090], [-190, -200, -780], 84),
    "bell": eye([520, -60, -1000], [-60, 520, 0], 104),
    "under": eye([-560, -900, -480], [60, -420, 0], 100),
}
PARTS = {"nucleus": "Jellies", "membrane": "Rainclouds", "cytoplasm": ("Drop", "even"), "sky": "Thunderhead"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Acacia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Beetle", "Charge", 3), ("Glasscud", "Time", 3), ("Swift", "Space", 3))]
HIVES = []
