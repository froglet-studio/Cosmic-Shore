"""A neutron star cut open: a crust an inch deep and harder than anything, and under it sheets and rods and lumps of nuclear stuff squeezed into shapes like supper, down to a middle nobody can guess.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "aspoonfulofmountain"
SEED = 2678
NAME = "It Is So Heavy It Has Stopped Being Anything"
DESCRIPTION = "It was a star, and it fell in, all of it, into a ball you could walk across in a morning, if you could walk, which you could not, you would be a very thin sort of paint. A spoonful of it weighs as much as a mountain. It has a crust, and the crust has got hills on it, and the hills are as high as a grain of sugar. Underneath, it is being squeezed so hard that it has gone into noodles, honestly, that is what they call it, first dumplings, and then spaghetti, and then sheets like for a lasagne. Nobody knows what is in the middle. It goes round seven hundred times a second."
ORIGIN = {
    "maker": "a star that fell in, all of it, at once",
    "today": "going round seven hundred times a second",
    "needs": "to be squeezed until it is supper",
}
SPAGHETTI, SHEETS, DUMPLINGS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
CUT = W.unit([-0.34, 0.42, -0.84])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def out(d, deep):
    """Has this been cut away? The slice is a stair, each layer let out a little less than the one above it."""
    a, b = W.tangent_pair(CUT)
    u, v, z = d @ a, d @ b, d @ CUT
    return z > 0 and max(abs(u), abs(v)) < 0.80 - 0.13 * deep


def crust(w):
    """The crust, an inch of it, harder than anything, with hills on it as high as a grain of sugar."""
    for i, d in enumerate(W.fibonacci(560)):
        if out(d, 0):
            continue
        w.part = "crust"
        w.plate(d * 1075, d, W.tangent_pair(d)[0], (138, 17, 138), W.BLUE if i % 9 else DUMPLINGS)


def dumplings(w):
    """First dumplings."""
    for i, d in enumerate(W.fibonacci(190)):
        if out(d, 1) or d @ CUT < -0.35:
            continue
        ball(w, d * (960 + 20 * math.sin(i * 2.2)), 44, DUMPLINGS, "dumplings", 13, 13)


def spaghetti(w):
    """And then spaghetti, all lying the same way for as far as it can."""
    axis = W.unit([0.30, 0.86, 0.40])
    a, b = W.tangent_pair(axis)
    for m, r in enumerate((790, 846)):
        for k in range(19):
            h = -0.94 + 0.104 * k + 0.05 * m
            if abs(h) > 0.97:
                continue
            q = math.sqrt(1 - h * h)
            run = []
            n = max(8, int(math.tau * r * q / 54))
            for i in range(n + 1):
                f = math.tau * i / n
                d = W.unit((a * math.cos(f) + b * math.sin(f)) * q + axis * (h + 0.022 * math.sin(7 * f + k * 2)))
                if out(d, 2) or i == n or d @ CUT < -0.55:
                    if len(run) > 1:
                        w.part = "spaghetti"
                        w.rod(run, 40, 22, 50, SPAGHETTI if k % 5 else W.BLUE)
                    run = []
                else:
                    run.append(d * r)


def sheets(w):
    """And then sheets, like for a lasagne, one on another, with a wave in them."""
    for m, r in enumerate((560, 618, 676)):
        for i, d in enumerate(W.fibonacci(150 + 45 * m)):
            if out(d, 3 + 0.25 * m) or d @ CUT < -0.75:
                continue
            a, b = W.tangent_pair(d)
            wave = 13 * math.sin(9 * d[0] + 3 * d[1] + m)
            w.part = "sheets"
            w.plate(d * (r + wave), d + a * 0.14 * math.cos(9 * d[0] + 3 * d[1] + m), a, (118, 14, 118), SHEETS if (i + m) % 6 else W.BLUE)


def spoon(w):
    """The spoonful, which weighs as much as a mountain, and so there is a mountain on the other end."""
    c = CUT * 900
    a, b = W.tangent_pair(CUT)
    side = W.unit(np.cross(UP, CUT))
    up = np.cross(CUT, side)
    c = c - up * 330 + side * 230
    c = c * (880 / np.linalg.norm(c))
    for i in range(26):
        r = 92 * math.sqrt((i + 0.5) / 26)
        f = i * W.GOLDEN
        q = c + side * math.cos(f) * r * 1.3 + CUT * math.sin(f) * r + up * (0.0065 * r * r - 40)
        w.part = "spoon"
        w.plate(q, up - (side * math.cos(f) + CUT * math.sin(f)) * 0.012 * r, side, (38, 12, 36), W.BLUE)
    for k in range(9):
        q = c + side * (130 + 44 * k) + up * (20 + 14 * math.sin(k * 0.5))
        if np.linalg.norm(q) < 1130:
            w.plate(q, up, side, (26 + 2 * k, 13, 40), W.BLUE)
    ball(w, c + up * 24, 40, DUMPLINGS, "spoonful", 14, 14)


def build(w):
    spoon(w)
    dumplings(w)
    spaghetti(w)
    sheets(w)
    crust(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "spoonful", "spoon", "dumplings", "spaghetti", "sheets", "crust")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-400, 470, -960], [0, 0, 0], 114),
    "layers": eye([-60, 700, -820], [120, -60, -120], 100),
    "spoon": eye([-620, 40, -960], [-60, -100, -420], 96),
    "from below": eye([-760, -480, -760], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Countdown", "membrane": "Constellation", "cytoplasm": ("Supper", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hippo", "Mass", 3), ("Firefly", "Charge", 5), ("Hedgehog", "Time", 3), ("Moth", "Space", 3))]
HIVES = []
