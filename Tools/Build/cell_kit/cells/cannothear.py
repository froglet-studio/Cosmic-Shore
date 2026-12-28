"""The inside of a hairdryer: a fan behind the core, a glowing wire folded in front of it on a cross of mica, and somebody's hair going everywhere.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "cannothear"
SEED = 1831
NAME = "I Said, It Is Your Turn to Cook"
DESCRIPTION = "Somebody is in the doorway. Their mouth is moving. It looks important, and it has been going on for a while. You could turn this off and find out, but it is only half dry on the one side. The core is in the barrel of the hairdryer. Behind it a fan is pulling in the whole bathroom, and a certain amount of fluff, and in front of it there is a wire folded up and down and up and down until it is as long as the street, and it is so hot that you can see it. Go through with the wind and come out in the hair. Nod. They have nodded back. You have agreed to something."
ORIGIN = {
    "maker": "somebody who is going out in ten minutes",
    "today": "it is twenty minutes since they said ten",
    "needs": "a road with the wind behind you the whole way",
}
SHELL, HAIR, WIRE = W.TEAMS
AX = W.unit([0.86, 0.10, 0.50])
S = np.array([0.0, 1.0, 0.0])
S = W.unit(S - AX * float(S @ AX))
T = np.cross(AX, S)
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def cut(a, h):
    """The side towards the first view is off."""
    return abs((a + math.pi) % math.tau - math.pi) < 1.0


def barrel(w):
    for i in range(17):
        h = -760 + 84 * i
        r = 660 + 60 * math.cos((h + 300) / 300) if h < 120 else 690 - 0.22 * (h - 120)
        m = int(math.tau * r / 88)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(a, r, h)
            if ok(p) and not cut(a, h):
                w.part = "barrel"
                w.plate(p, at(a, 1.0), AX, (math.tau * r / m * 0.93, 6, 78), W.BLUE if i % 4 == 3 or i == 0 else SHELL)
    for i, r in enumerate((120, 210, 300, 390, 480, 570)):                    # the grille at the back, with fluff in it
        m = int(math.tau * r / 74)
        for j in range(m):
            a = math.tau * j / m
            p = at(a, r, -850 + 0.0002 * r * r)
            if ok(p):
                w.part = "grille"
                w.plate(p, at(a, 1.0), np.cross(AX, at(a, 1.0)), (34, 14, math.tau * r / m * 0.94), W.BLUE)


def fan(w):
    """Nine twisted blades on a hub, close behind the core."""
    for j in range(12):
        for i in range(3):
            a = math.tau * j / 12
            p = at(a, 130, -500 - 62 * i)
            if ok(p):
                w.part = "hub"
                w.plate(p, at(a, 1.0), AX, (63, 12, 58), W.BLUE if i == 1 else SHELL)
    for k in range(9):
        for i in range(6):
            r = 185 + 72 * i
            for e in range(-1, 2):
                a = math.tau * k / 9 + 0.00045 * r + e * 62 / r * 0.62
                pitch = 0.95 - 0.0009 * r
                o, g = at(a, 1.0), np.cross(AX, at(a, 1.0))
                d = g * math.cos(pitch) + AX * math.sin(pitch)
                p = at(math.tau * k / 9 + 0.00045 * r, r, -585) + d * e * 62
                if ok(p):
                    w.part = "blade"
                    w.plate(p, np.cross(d, o), o, (59, 7, 68), W.BLUE if e == 1 else SHELL)


def element(w):
    """The mica cross, and the wire: a coil that runs out and back along every arm, in and out of the notches."""
    for k in range(6):
        a = math.tau * k / 6 + 0.26
        o, g = at(a, 1.0), np.cross(AX, at(a, 1.0))
        for i in range(6):
            for j in range(4):
                p = at(a, 150 + 82 * j, 470 + 84 * i)
                if ok(p, 460):
                    w.part = "mica"
                    w.plate(p, g, AX, (78, 7, 79), W.BLUE)
    P = []
    for lap in range(6):                                                     # rings of wire, folded up and down as they go round
        for q in range(180):
            f = q / 180
            a = math.tau * f + 0.26
            fold = abs(((f * 36) % 2.0) - 1.0)
            P.append(at(a, 470 - 70 * (lap % 2) + 34 * math.sin(math.tau * f * 18), 480 + 90 * lap + 66 * fold))
    P = np.array(P)
    for q in range(len(P) - 1):
        if (q + 1) % 180 == 0:
            continue
        p, d = (P[q] + P[q + 1]) / 2, P[q + 1] - P[q]
        if ok(p):
            w.part = "wire"
            g = W.unit(d)
            w.plate(p, W.unit(np.cross(g, W.unit(p))), g, (20, 20, np.linalg.norm(d) * 0.90), WIRE if q % 15 else W.BLUE)


def hair(w):
    """Long locks blown back past the outside, all from one side, each a ribbon that flaps harder the further it gets."""
    rng = np.random.default_rng(SEED)
    for k in range(38):
        a0 = -1.9 + 3.8 * (k + 0.5) / 38
        ph, lag = rng.uniform(0, math.tau), rng.uniform(0.8, 1.2)
        last = None
        for i in range(40):
            t = i / 39
            h = 1040 - 1650 * t
            r = 330 + 640 * math.sin(math.pi / 2 * min(1, t * 1.7)) + 58 * t * math.sin(9 * t * lag + ph)
            a = a0 + 0.42 * math.sin(4.2 * t + 0.35 * k) * t + 0.10 * math.sin(11 * t + ph)
            q = at(a + math.pi, r, h)
            if last is not None:
                p, d = (q + last) / 2, q - last
                if ok(p):
                    g = W.unit(d)
                    o = at(a + math.pi, 1.0)
                    w.part = "hair"
                    w.plate(p, W.unit(o - g * float(o @ g)), g, (74 - 34 * t, 10, np.linalg.norm(d) * 0.93), W.BLUE if k % 5 == 2 else HAIR)
            last = q


def build(w):
    element(w)
    fan(w)
    barrel(w)
    hair(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wire", "blade", "hub", "mica", "barrel", "grille", "hair")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(T * 1130 + UP * 120, UP * 0, 116),
    "wire": eye(T * 700 + AX * 860 + UP * 160, AX * 420, 104),
    "fan": eye(T * 760 - AX * 520 + UP * 60, AX * -520, 104),
    "front": eye(AX * 1130, UP * 0, 112),
}
PARTS = {"nucleus": "Twostepsback", "membrane": "Hundredstrokes", "cytoplasm": ("Filament", "funnel"), "sky": "Madamorderedthefish"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lion", "Mass", 1), ("Moth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 2))]
HIVES = []
