"""A comet / re-entry: a capsule coming back through the air with its blunt end first, the air in front of it squashed into a glowing cap, bits of the shield burning off in long strings, three people inside, and the parachutes not yet.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thelastfewfeet"
SEED = 2656
NAME = "It Is All Right, It Is Meant to Do That"
DESCRIPTION = "They have come a quarter of a million miles and it is only the last sixty that are any trouble. You do not come in nose first. You come in with your back to it, like getting into a cold sea. The air cannot get out of the way and it piles up, and it is hotter than the outside of the sun, about as far off as the end of your bed. The shield is supposed to burn. That is the whole idea of it. For four minutes nobody can hear them. There are three of them, and one of them is holding a rock."
ORIGIN = {
    "maker": "four hundred thousand people, and a man who said that blunt was better",
    "today": "minute two of four, with nobody able to hear",
    "needs": "cork, glue, honeycomb, and to be exactly the right way up",
}
SHIP, AIR, FIRE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
FIRST = W.unit([-0.66, -0.66, -0.34])                                        # the end that goes in first, which is the flat one
A, B = W.tangent_pair(FIRST)


def at(x, r, f):
    return FIRST * x + (A * math.cos(f) + B * math.sin(f)) * r


def capsule(w):
    """The ship: a wide shallow dish in front, a cone behind it, and a piece of the side left off so that you can see who is in."""
    for j in range(8):
        r = 48 + 84 * j
        x = 610 - 0.00034 * r * r
        n = max(5, int(math.tau * r / 84))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = at(0, 1, f)
            w.part = "shield"
            w.plate(at(x, r, f), FIRST + o * 0.0007 * r, o, (math.tau * r / n * 0.92, 26, 76), SHIP if (i + j) % 5 else W.BLUE)
    for j in range(13):
        t = j / 12
        x, r = 440 - 1130 * t, 640 - 395 * t
        n = int(math.tau * r / 88)
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = at(0, 1, f)
            if o @ W.unit([0.25, 0.42, -0.87]) > 0.62 and 1 < j < 9:
                continue
            p = at(x, r, f)
            if 462 < np.linalg.norm(p) < 1120:
                w.part = "ship"
                w.plate(p, o - FIRST * 0.35, FIRST + o * 0.35, (math.tau * r / n * 0.92, 15, 90), W.BLUE if j % 4 == 0 else SHIP)
    for k in range(3):                                                       # the three of them, on their backs, and what one of them is holding
        c = W.unit(W.unit([0.25, 0.42, -0.87]) + A * 0.42 * (k - 1)) * 540
        for q in W.fibonacci(14):
            w.part = "crew"
            w.plate(c + q * 46, q, W.tangent_pair(q)[0], (38, 13, 38), AIR if q[2] < -0.5 else W.BLUE)
        w.plate(c - FIRST * 90, W.unit(c), FIRST, (82, 40, 76), AIR)
        if k == 1:
            w.plate(c + W.unit(c) * 78 - FIRST * 66, A, FIRST, (40, 34, 46), FIRE)


def cap(w):
    """The air, that could not get out of the way: a hot cap standing just off the shield, and bits of the shield going back in long strings."""
    for j in range(11):
        r = 40 + 88 * j
        x = 800 - 0.00052 * r * r
        n = max(5, int(math.tau * r / 92))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = at(0, 1, f)
            p = at(x, r, f)
            if np.linalg.norm(p) < 1120:
                w.part = "cap"
                w.plate(p, FIRST + o * 0.00104 * r, o, (math.tau * r / n * (0.86 if j < 6 else 0.55), 13, 78), FIRE if (i + 2 * j) % 6 else W.BLUE)
    for i in range(30):
        f = i * W.GOLDEN
        r0 = 770 + 60 * math.sin(i * 2.1)
        last = 5 + (i * 5) % 9
        for k in range(last):
            x = 330 - 105 * k
            p = at(x, r0 - 14 * k + 20 * math.sin(k * 1.2 + i), f + 0.03 * k)
            if np.linalg.norm(p) < 1125 and (p[2] > -700 or abs(p[0]) > 420):
                w.part = "strings"
                s = 1 - k / (last + 2)
                w.plate(p, at(0, 1, f), -FIRST + at(0, 0.14, f + 1) * math.sin(k + i), (30 * s + 6, 22 * s + 6, 84), FIRE if (k + i) % 4 else AIR)


def world(w):
    """Where they are going: the edge of the world, with a thin skin of air on it, a long way round."""
    c = np.array([-420.0, -2350, 300])
    for i in range(-9, 13):
        for k in range(-6, 9):
            d = W.unit([0.066 * i + 0.09, 1, 0.066 * k - 0.05])
            p = c + d * 1560
            if 830 < np.linalg.norm(p) < 1095:
                w.part = "world"
                w.plate(p, d, [0, 0, 1], (96, 17, 96), AIR if (i * 5 + k * 3) % 7 < 5 else W.BLUE)


def build(w):
    capsule(w)
    cap(w)
    world(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crew", "shield", "cap", "strings", "ship", "world")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([330, 460, -900], [-20, 10, -80], 106),
    "side": eye([-330, 330, -1070], [-60, -60, 0], 110),
    "in front": eye([-980, -330, -520], [-100, -60, 0], 106),
    "behind": eye([760, 780, 160], [-120, -120, -40], 106),
}
PARTS = {"nucleus": "Turbine", "membrane": "Constellation", "cytoplasm": ("Spaceflight", "streams"), "sky": "Lowpass"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Space", 4), ("Firefly", "Charge", 5), ("Penguin", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
