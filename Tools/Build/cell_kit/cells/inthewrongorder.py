"""Light through a prism and what is missing from it: a beam split into a fan with thin dark lines across it, each one the mark of something that was burning in the sun.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "inthewrongorder"
SEED = 2651
NAME = "The Rainbow Has Been Taken to Bits"
DESCRIPTION = "It went in white. It came out in all its bits, laid side by side, the way you would lay out a watch. Everybody had seen that. Then somebody looked closer, with a better piece of glass, and there were lines in it, thin black ones, hundreds, where there was no light at all. They are always in the same places. Something in the sun has kept those bits for itself. You can tell who, by which. There was one lot that nobody knew. So they called it after the sun, and it was in there twenty-seven years before they found any here."
ORIGIN = {
    "maker": "a man who made spectacles, and wanted to know if his glass was any good",
    "today": "eleven in the morning, with the shutters closed and one slit in them",
    "needs": "the sun, a corner of glass, and to look closer than the last person",
}
MIDDLE, SHORT, LONG = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
DARK = (0.05, 0.115, 0.23, 0.29, 0.395, 0.52, 0.56, 0.68, 0.79, 0.845, 0.93)      # the places where there is no light at all


def shade(t):
    return LONG if t < 0.30 else W.BLUE if 0.30 <= t < 0.36 else MIDDLE if t < 0.66 else W.BLUE if t < 0.70 else SHORT


def fan(w):
    """The light, laid out side by side: a fan from the glass to the wall, with the thin places cut right through it."""
    n = 78
    for i in range(n):
        t = (i + 0.5) / n
        if min(abs(t - d) for d in DARK) < 0.0085:
            continue
        a = math.radians(47 - 94 * t)
        d = np.array([math.cos(a), math.sin(a), 0])
        s = np.array([-math.sin(a), math.cos(a), 0])
        for k in range(8):
            r = 492 + 70 * k
            for e in (-1, 0, 1):
                w.part = "fan"
                z = e * (60 + 0.13 * (r - 480))
                w.plate(d * r + np.array([0, 0, z]), [0, 0, 1] if e == 0 else [0, 0, 1], d, (math.radians(94) * r / n * 0.90, 12, 63), shade(t)) if e == 0 or k > 5 else None
        for z in np.arange(-315, 316, 70):                                   # and on the wall it is tall
            w.part = "wall"
            p = d * 1052 + np.array([0, 0, z])
            w.plate(p, d, [0, 0, 1], (math.radians(94) * 1052 / n * 0.90, 18, 63), shade(t))


def glass(w):
    """The corner of glass, with the core in it: three long edges and hardly any sides."""
    c = [np.array([700 * math.cos(math.radians(a)), 700 * math.sin(math.radians(a))]) for a in (90, 210, 330)]
    for z in (-430, 430):
        for k in range(3):
            p, q = c[k], c[(k + 1) % 3]
            w.part = "glass"
            w.rod([np.array([*(p + (q - p) * t), z]) for t in np.linspace(0.03, 0.97, 16)], 36, 36, 66, W.BLUE, normal=[0, 0, 1])
    for p in c:
        w.part = "glass"
        w.rod([np.array([*p, z]) for z in np.linspace(-400, 400, 13)], 44, 44, 60, W.BLUE, normal=[p[0], p[1], 0])


def sun(w):
    """The way in: the sun, the shutter with one slit in it, and one white line."""
    for i in range(11):
        x = -480 - 48 * i
        w.part = "beam"
        for z in (-26, 26):
            w.plate([x, -0.24 * (x + 480) * -1 - 60, z], [0, 1, 0], [-1, -0.24, 0], (42, 34, 43), W.BLUE if i % 2 else MIDDLE)
    for y in range(-5, 6):
        for z in range(-6, 7):
            p = np.array([-860.0, 70.0 * y - 150, 74.0 * z])
            if abs(z) < 1 and abs(y) < 3 or np.linalg.norm(p) > 1080:
                continue
            w.part = "shutter"
            w.plate(p, [1, 0.35 * (-1) ** y, 0], [0, 0, 1], (62, 13, 68), SHORT if (y + z) % 5 else W.BLUE)


def names(w):
    """Who it was, under each dark line: a small ball of whatever was burning, standing in its own gap behind the wall."""
    for m, t in enumerate(DARK):
        a = math.radians(47 - 94 * t)
        d = np.array([math.cos(a), math.sin(a), 0])
        for z in (-390, 390):
            c = d * 1000 + np.array([0, 0, z])
            if np.linalg.norm(c) < 1110:
                ball(w, c, 20 + 5 * (m % 4), (LONG, MIDDLE, SHORT)[m % 3], "names", 9, 13)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    sun(w)
    glass(w)
    fan(w)
    names(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "beam", "glass", "fan", "wall", "names", "shutter")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-140, 330, -1090], [130, -20, 0], 110),
    "wall": eye([180, 160, -860], [920, 0, 60], 108),
    "slit": eye([-1010, 330, -420], [80, -60, 0], 104),
    "above": eye([200, 1060, -360], [160, 0, 0], 108),
}
PARTS = {"nucleus": "Itonlygoesuptohere", "membrane": "Moonvillage", "cytoplasm": ("Schoolroom", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "Mistletoe", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Asterionella", "element": "Space", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 5), ("Moth", "Space", 4), ("Gecko", "Time", 3), ("Hedgehog", "Mass", 3))]
HIVES = []
