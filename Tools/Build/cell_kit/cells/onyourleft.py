"""A bicycle bell from underneath, just rung: a dome with the core where its post is, a train of small gears, and two loose hammers flung out against the rim.

The thumb pushes a lever a little way. The gears turn that into four fast turns, and the hammers fly out by themselves.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onyourleft"
SEED = 1709
NAME = "Excuse Me, Sorry, Thank You"
DESCRIPTION = "There is no good way to ring a bicycle bell at somebody. If you do it when you are far off they do not hear, and if you do it close they jump in a hedge. So you ring it and then you say sorry, and then you say thank you, and you have now said more than you did all morning. This is the inside. The thumb comes in at one side and moves a finger's width, and two hammers that are not fixed to anything go out and hit the dome eleven times. Go in under the rim and round with the wheels. Mind the hammers. Sorry. Thank you."
ORIGIN = {
    "maker": "a tin stamper, and somebody going to work",
    "today": "it has just been rung, and somebody has jumped",
    "needs": "a small push that comes out as a great deal of noise",
}
DOME, WHEEL, HAMMER = W.TEAMS
AX = W.unit([-0.16, 0.93, -0.34])                                            # up through the dome, tipped so that you see in under it
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


def dome(w):
    """Rows of plates from the rim to the crown, a rolled lip, one thin bright band, and the nut on top."""
    R, rows = 1010.0, 13
    for i in range(rows):
        b = math.radians(-9 + 90 * i / rows)
        r, h = R * math.cos(b), R * math.sin(b) * 0.96
        m = max(6, int(math.tau * r / 96))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            o = at(a, 1.0)
            n = W.unit(o * math.cos(b) + AX * math.sin(b))
            w.part = "dome"
            w.plate(at(a, r, h), n, np.cross(AX, o), (108, 6, math.tau * r / m * 0.94), W.BLUE if i in (0, 3, 6, 9) else DOME)
    for q, (r, h) in enumerate(((1024, -196), (1000, -222))):
        m = 78
        for j in range(m):
            a = math.tau * (j + 0.5 * q) / m
            w.part = "lip"
            w.plate(at(a, r, h), at(a, 1.0), np.cross(AX, at(a, 1.0)), (30, 24, math.tau * r / m * 0.94), W.BLUE if q else DOME)


def wheel(w, c, r, teeth, dom, spokes, lift=0.0):
    """A gear in section: a rim, square teeth, spokes with gaps you can fly through, and a hub."""
    n = teeth
    for j in range(n):
        a = math.tau * j / n + lift
        o = at(a, 1.0)
        w.part = "gear"
        w.plate(c + o * r, o, np.cross(AX, o), (54, 34, math.tau * r / n * 0.92), dom)
        w.plate(c + o * (r + 36), np.cross(AX, o), o, (46, math.tau * r / n * 0.42, 38), dom)
    for k in range(spokes):
        a = math.tau * k / spokes + lift
        o = at(a, 1.0)
        m = max(1, int((r - 60) / 56))
        for i in range(m):
            w.part = "spoke"
            w.plate(c + o * (74 + (r - 104) * (i + 0.5) / m), AX, o, (34, 24, (r - 104) / m * 0.92), W.BLUE if i % 2 else dom)
    w.part = "hub"
    w.ring(c, AX, 44, 20, 70, 8, W.BLUE)


def train(w):
    """Four wheels round the core, each driving the next, and the toothed lever that starts it all."""
    wheel(w, at(0.55, 690, -60), 208, 24, WHEEL, 5, 0.1)
    wheel(w, at(1.62, 720, 40), 170, 20, WHEEL, 4, 0.2)
    wheel(w, at(2.52, 700, -50), 186, 22, WHEEL, 5, 0.0)
    wheel(w, at(3.45, 715, 40), 158, 18, WHEEL, 4, 0.1)
    for i in range(12):                                                      # the lever: an arc of teeth, then a thumb plate out under the rim
        a = -0.42 + 0.062 * i
        o = at(a, 1.0)
        w.part = "lever"
        w.plate(at(a, 905, -90), AX, np.cross(AX, o), (74, 34, 52), WHEEL if i % 3 else W.BLUE)
        w.plate(at(a, 850, -90), np.cross(AX, o), o, (40, 22, 36), WHEEL)
    for i in range(5):
        o = at(-0.50, 1.0)
        w.part = "lever"
        w.plate(at(-0.50 - 0.02 * i, 880 + 44 * i, -160 - 60 * i), W.unit(AX + o * 0.8), np.cross(AX, o), (62, 24, 150 + 10 * i), WHEEL if i % 2 else W.BLUE)


def hammers(w):
    """Two dumb-bells on slack pins, thrown out by the turning arm, each with the last three places it was in."""
    for s in range(2):
        a0 = math.pi * s + 4.35
        for i in range(9):                                                   # the arm that carries them
            r = 470 + 38 * i
            if r > 760:
                break
            w.part = "arm"
            w.plate(at(a0, r, 170), AX, at(a0, 1.0), (92 - 5 * i, 34, 35), W.BLUE if i % 2 else HAMMER)
        for g in range(4):
            a = a0 + 0.10 - 0.27 * g
            c = at(a, 846 - 26 * g, 170)
            size = 112 if g == 0 else 104 - 10 * g
            for k in range(3 if g == 0 else 1):
                w.part = "hammer" if g == 0 else "ghost"
                w.ring(c + AX * (k - 1) * 40 * (g == 0), AX, size, 56 if g == 0 else 16, 40 if g == 0 else 22, 14, HAMMER if g == 0 or g % 2 else W.BLUE)
            if g == 0:
                w.ring(c, AX, 50, 20, 128, 9, W.BLUE)


def ringing(w):
    """The noise, going away: thin broken hoops outside the rim, each fainter than the one before."""
    for k in range(4):
        r, h = 1050, -270 - 74 * k
        r = math.sqrt(max(0.0, 1112 ** 2 - h * h)) - 30 * k
        m = 60
        for j in range(m):
            if (j * 7 + k * 5) % 10 < 3 + 1.5 * k:
                continue
            a = math.tau * j / m
            w.part = "noise"
            w.plate(at(a, r, h + 16 * math.sin(6 * a)), at(a, 1.0), np.cross(AX, at(a, 1.0)), (26 - 3 * k, 14, 84), HAMMER if k < 2 else W.BLUE)


def build(w):
    hammers(w)
    train(w)
    dome(w)
    ringing(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hammer", "gear", "lever", "arm", "hub", "spoke", "lip", "dome", "ghost", "noise")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(-AX * 1010 + UP * 300 + np.array([0, 0, 420]), AX * 160, 112),
    "gears": eye(at(1.1, 330, -640), at(1.3, 660, 0), 104),
    "hammer": eye(at(4.9, 560, -430), at(4.40, 830, 160), 104),
    "outside": eye(np.array([120, 520, 1020]), [0, 160, 0], 110),
}
PARTS = {"nucleus": "Anyminutenow", "membrane": "Bigcoaster", "cytoplasm": ("Horology", "disc"), "sky": "Robots"}
FLORA = [
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Hops", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Zebra", "Mass", 2), ("Cicada", "Charge", 4), ("Hare", "Time", 2), ("Starling", "Space", 5))]
HIVES = []
