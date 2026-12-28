"""The voice, from above: two pale bands stretched across a windpipe, let go of and pulled shut again by the breath that is on its way out.

This is what a doctor sees with a mirror on a stick. The bands meet at the front and never part there; all the opening is done at the back.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import limb

KEY = "thingon"
SEED = 1483
NAME = "Is This Thing On"
DESCRIPTION = "Go on, say something. Two bands no longer than your thumbnail have just slapped together and come apart two hundred times, and somebody in the next room knows it is you. Nobody else has got these. Every breath that comes up from below pushes them open, and the breath going past pulls them shut again, and each time they let go they let out one ring of air. Go down through the gap while it is a gap. The hum is what you are flying in. The words get put on later, further up."
ORIGIN = {
    "maker": "a breath on its way out, and somebody with something to say",
    "today": "the bands are held open, caught between two claps",
    "needs": "a gate that opens and shuts by the wind it lets through",
}
LID, THROAT, BAND = W.TEAMS
UP = W.unit([0.05, 1.0, 0.10])
Z = W.unit(np.array([0.12, 0.0, 1.0]) - UP * float(np.array([0.12, 0.0, 1.0]) @ UP))
X = np.cross(UP, Z)


def at(x, y, z):
    return X * x + UP * y + Z * z


def gap(z):
    """Half the opening: shut at the front, widest beside the core, held apart at the back."""
    t = (z + 900) / 1800
    return 26 + 452 * math.sin(math.pi * min(1.0, t * 1.02) ** 0.86) ** 0.75 + 90 * max(0.0, 0.3 - t)


def half(z):
    return math.sqrt(max(0.0, 1060 ** 2 - z * z))


def fold(w, s, y0, back, deep, part, dom, stripes):
    """One fold: a rounded edge at the opening, with a skin going out to the wall above it and another below."""
    zs = np.arange(-870, 880, 50.0)
    for i, z in enumerate(zs):
        g = gap(z) + back * min(1.0, gap(z) / 260)
        wide = half(z) - g - 24
        if wide < 60:
            continue
        ride = 22 * math.sin(z / 105 + s)                                    # the ripple that runs along a band in use
        nose = [(g + deep * 0.5 * (1 - math.sin(a)), y0 + ride + deep * math.cos(a) * 0.5, a) for a in np.linspace(0.35, math.pi - 0.35, 4)]
        for k, (x, y, a) in enumerate(nose):
            w.part = part
            n = W.unit(-X * s * math.sin(a) + UP * math.cos(a))
            w.plate(at(s * x, y, z), n, Z, (deep * 0.36, 13, 45), W.BLUE if stripes and k in (1, 2) else dom)
        m = int(wide / 56)
        for j in range(1, m):                                                # the skins, above and below
            f = j / m
            x = g + deep * 0.3 + (wide - deep * 0.3) * f
            for up in (1, -1):
                y = y0 + up * deep * 0.5 + ride * (1 - f) ** 2 + (150 * f ** 1.6 if up > 0 else -270 * f ** 1.2)
                p = at(s * x, y, z)
                if np.linalg.norm(p) > 1130:
                    continue
                n = W.unit(UP * up - X * s * 0.30 * f)
                w.part = part
                w.plate(p, n, Z, (49, 11, 45), W.BLUE if stripes and up > 0 and j % 3 == 0 else dom)


def lid(w):
    """The leaf that shuts over all this when you swallow, standing open at the front."""
    for i in range(17):
        v = i / 16
        width = 330 * math.sin(math.pi * min(1.0, 0.16 + 0.80 * v)) ** 0.6
        c = at(0, 330 + 640 * v - 90 * v * v, 800 - 300 * v + 170 * v * v)
        n = max(2, int(2 * width / 56))
        for j in range(n + 1):
            x = -width + 2 * width * j / n
            p = c + X * x - Z * (x * x / 900)
            if np.linalg.norm(p) > 1130:
                continue
            w.part = "lid"
            m = W.unit(-Z + UP * (0.35 - 0.5 * v) - X * x / 520)
            w.plate(p, m, X, (50, 15, 40), W.BLUE if j in (0, n) or i == 16 else LID)
    for s in (-1, 1):                                                        # the two knuckles that pull the bands, and the cord of skin from each to the leaf
        for k in range(5):
            w.part = "knuckle"
            w.ring(at(s * (300 + 8 * k), 210 + 46 * k, -760 + 14 * k), UP, 118 - 20 * k, 26, 34, 14, LID if k % 2 == 0 else W.BLUE)
        P = [at(s * (330 + 250 * math.sin(math.pi * t)), 430 + 150 * t + 60 * math.sin(math.pi * t), -720 + 1330 * t) for t in np.linspace(0, 1, 30)]
        limb(w, P, (52, 60, 46), 7, 44, 12, "cord", LID, band=5)


def pipe(w):
    """Below, the windpipe: stiff hoops, open at the back, with thin skin hung between them."""
    for k in range(6):
        y, R = -330 - 118 * k, [700, 720, 730, 720, 650, 520][k]
        for lay, (dy, tall, thick) in enumerate(((0, 60, 34), (58, 38, 9))):
            n = int(math.tau * R / 74)
            for j in range(n):
                a = math.tau * j / n
                if abs(a - math.pi) < (0.42 if lay == 0 else 0.0):
                    continue
                o = X * math.sin(a) + Z * math.cos(a)
                p = o * R + UP * (y - dy)
                if not 440 < np.linalg.norm(p) < 1130:
                    continue
                w.part = "hoop"
                w.plate(p, o, UP, (tall, thick, 64), W.BLUE if lay == 0 else THROAT)


def hum(w):
    """One ring of air for every time they let go: small and quick below the lid, wider and slower as they leave."""
    for k in range(3):
        w.part = "hum"
        c = at(0, 500 + 120 * k, -430 - 70 * k)
        R = 128 + 26 * k
        for q in range(3):
            w.ring(c + UP * 22 * (q - 1), UP, R + (26 if q == 1 else 0), 13, 13, 18 + 4 * k, BAND if q == 1 else W.BLUE)


def build(w):
    for s in (-1, 1):
        fold(w, s, 0, 0, 92, "band", BAND, True)                             # the real ones
        fold(w, s, 235, 150, 118, "false", THROAT, False)                    # and the pair above them that are only for show
    lid(w)
    pipe(w)
    hum(w)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, UP, 420)
    for k, p in enumerate(e.places(44, 34, 110, low=460)):                   # breath
        w.part = "breath"
        d = W.unit(UP + rng.normal(size=3) * 0.25)
        w.rod([p, p + d * 50], 9, 9, 40, (LID, W.BLUE)[k % 2])
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "band", "hum", "lid", "knuckle", "cord", "hoop", "false")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(UP * 1130 + Z * 90, -Z * 40, 112, up=Z),
    "along": eye(at(60, 210, -1080), at(0, 60, 0), 104),
    "lid": eye(at(-260, 640, -620), at(60, 380, 500), 100),
    "below": eye(at(120, -980, -160), at(0, 0, 60), 112, up=Z),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Hospital", "cytoplasm": ("Ring", "streams"), "sky": "Gullet"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Time", 6), ("Cicada", "Charge", 4), ("Kitten", "Mass", 2), ("Gull", "Space", 4))]
HIVES = []
