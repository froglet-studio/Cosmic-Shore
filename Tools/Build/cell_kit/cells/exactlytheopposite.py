"""It is saying exactly the opposite, as fast as it can.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "exactlytheopposite"
SEED = 2699
NAME = "It Is Saying Exactly the Opposite as Fast as It Can"
DESCRIPTION = "The engine says one long word and never stops for breath. In the cup of the headphone there is a tiny ear that hears it and a tiny voice that says the same thing back upside down, up where it is down and down where it is up, and it has to be done before the word gets to you. When the two meet there is a flat place. That is not silence. It is two noises holding each other still, and you are sitting in the middle of it with a small packet of nuts. The baby in row nine is too sudden for it."
SUBJECT = "Noise cancelling headphones, a sound wave met by its opposite so that both are gone."
ORIGIN = {
    "maker": "a tiny ear and a tiny voice, very close together",
    "today": "over the sea, with six hours to go",
    "needs": "to say it back before it gets there",
}
ENGINE, AGAINST, CUP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def headphones(w):
    """They are on, and the core is what is between them."""
    for s in (-1, 1):
        c = np.array([s * 545.0, -30.0, 0.0])
        out = np.array([s, 0.0, 0.0])
        for m, (r, x) in enumerate(((66, 128), (120, 122), (172, 106), (218, 80), (250, 42))):      # the hard back of the cup
            n = int(math.tau * r / 50)
            for i in range(n):
                f = math.tau * (i + 0.5 * (m % 2)) / n
                o = np.array([0, math.sin(f) * 1.12, math.cos(f)])
                w.part = "cup"
                w.plate(c + out * x + o * r, W.unit(out + o * r / 230), np.cross(out, o), (45, 11, math.tau * r / n * 0.84), W.BLUE if m == 1 else CUP)
        for i in range(34):                                                  # the soft part, a fat ring of it
            f = math.tau * i / 34
            o = np.array([0, math.sin(f) * 1.12, math.cos(f)])
            for j in range(7):
                g = math.tau * j / 7
                d = o * math.cos(g) + out * math.sin(g)
                x = c + o * 236 + d * 40 - out * 6
                if fits(x, 440):
                    w.part = "soft"
                    w.plate(x, d, np.cross(out, o), (31, 10, 42), CUP if (i + j) % 5 else W.BLUE)
    pts = []                                                                 # the band over the top
    for a in np.linspace(0.30, math.pi - 0.30, 120):
        pts.append(np.array([math.cos(a) * 760, 60 + math.sin(a) * 700, 0.0]))
    for z, wide in ((-62, 40), (0, 62), (62, 40)):
        w.part = "band"
        w.rod([p + np.array([0, 0, z]) for p in pts if fits(p)], wide, 13, 58, W.BLUE if z else CUP, normal=W.unit)


def word(x, r):
    """The engine's one long word."""
    return math.sin(x / 41.0) + 0.45 * math.sin(x / 19.0 + 0.6)


def noise(w):
    """It comes in from each side in rings, up where the voice in the cup is down."""
    for s in (-1, 1):
        for k in range(16):
            f = math.tau * k / 16 + 0.31
            o = np.array([0, math.sin(f), math.cos(f)])
            for turn, dom, part in ((1, ENGINE, "what the engine says"), (-1, AGAINST, "the opposite")):
                for r in (110, 205):
                    if r == 110 and k % 2:
                        continue
                    pts = []
                    for x in np.arange(716, 1120, 8.0):
                        fade = 1.0 if turn > 0 else min(1, max(0, (1010 - x) / 90))
                        p = np.array([s * x, -30.0, 0.0]) + o * (r + (x - 716) * 0.46 + turn * 25 * word(x, r)) + np.cross(o, [s, 0, 0]) * (15 if turn > 0 else -15)
                        if fade > 0.05 and fits(p):
                            pts.append(p)
                    if len(pts) > 6:
                        w.part = part
                        w.rod(pts, 17, 16, 34, dom)
    for k in range(6):                                                       # where the two have met there is a flat place
        for s in (-1, 1):
            f = math.tau * k / 6
            pts = [np.array([s * x, -30 + math.sin(f) * (330 + 10 * k), math.cos(f) * (330 + 10 * k)]) for x in np.arange(120, 560, 9.0)]
            w.part = "flat place"
            w.rod([p for p in pts if fits(p, 474)], 12, 9, 48, W.BLUE)


def engine(w):
    """One of the engines, out on the wing, saying it."""
    c = np.array([-330.0, -760.0, -560.0])
    d = W.unit([0.42, 0.10, -0.90])
    p, q = W.tangent_pair(d)
    for j in range(7):
        r = 150 + 34 * math.sin(math.pi * (j + 1) / 8)
        for i in range(22):
            f = math.tau * (i + 0.5 * (j % 2)) / 22
            o = p * math.cos(f) + q * math.sin(f)
            x = c + d * (52 * j - 190) + o * r
            if fits(x, far=1150):
                w.part = "engine"
                w.plate(x, o, d, (math.tau * r / 22 * 0.82, 12, 44), W.BLUE if j == 6 else ENGINE)
    for i in range(20):                                                      # its fan
        f = math.tau * i / 20
        o = p * math.cos(f) + q * math.sin(f)
        for r in (62, 112):
            x = c + d * 128 + o * r
            if fits(x, far=1150):
                w.part = "fan"
                w.plate(x, W.unit(d + np.cross(d, o) * 0.8), o, (17 + 0.06 * r, 11, 44), ENGINE)
    ball(w, c + d * 140, 34, W.BLUE, "fan middle", 10, 14)
    side = W.unit(np.cross(UP, d))
    for i in range(7):                                                       # the wing it hangs on
        for j in range(3):
            x = c + UP * 226 - side * (62 * i - 150) - d * (66 * j - 10)
            if fits(x):
                w.part = "wing"
                w.plate(x, UP, side, (56, 13, 53), ENGINE if j else W.BLUE)


def nuts(w):
    """A small packet of nuts, open, and most of them gone."""
    c = np.array([470.0, -740.0, -420.0])
    n = W.unit([0.1, 0.5, -0.86])
    p = W.unit(np.cross(UP, n))
    q = np.cross(n, p)
    for i in range(-3, 4):
        for j in range(-3, 4):
            for e in (-1, 1):
                x = c + p * 42 * i + q * 44 * j + n * e * (38 - 3.4 * (i * i + 0.5 * j * j))
                if fits(x, far=1150) and not (e > 0 and j == 3 and abs(i) < 3):
                    w.part = "packet"
                    w.plate(x, n * e, q, (36, 11, 38), CUP if abs(j) < 2 else W.BLUE)
    for i in range(7):
        x = c + p * (62 * i - 190) + q * (230 + 34 * math.sin(i * 2.1)) + n * 30 * math.cos(i)
        if fits(x, 470, 1130):
            ball(w, x, 21, CUP, "nut", 9, 13)
            ball(w, x + p * 25 + q * 9, 18, CUP, "nut", 8, 12)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    headphones(w)
    engine(w)
    nuts(w)
    noise(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nut", "fan middle", "fan", "cup", "soft", "band", "engine", "packet", "the opposite", "what the engine says", "wing", "flat place")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 160, -1140], [0, -20, 0], 114),
    "cup": eye([-1080, 260, -300], [-300, -20, 0], 100),
    "engine": eye([180, -330, -1060], [-160, -480, -300], 104),
    "above": eye([240, 1080, -240], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "Divingboat", "cytoplasm": ("Wager", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "LeafSpray", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Honesty", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Albatross", "Space", 3), ("Squirrel", "Mass", 3), ("Hopper", "Time", 4), ("Bocydium", "Charge", 3))]
HIVES = []
