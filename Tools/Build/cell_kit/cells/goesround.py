"""A ball bearing: two grooved rings, a cage, and eleven balls that carry everything between them; the core stands where the axle goes.

Nothing in it slides. The inner ring turns, the balls walk round it, and the cage keeps them from touching, since touching is what wears.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "goesround"
SEED = 1699
NAME = "Not a Squeak"
DESCRIPTION = "Nobody has ever thanked it. It has been round four thousand million times, inside a fan, inside a wall, inside a hospital, and it has never been oiled, and nobody has ever said, listen, that is quiet. Eleven balls walk round in a groove, and each is as round as anything that people have ever made, and a cage goes with them to make sure that they do not meet. The core is where the axle goes. Go round with them, between one ball and the next, and over the top of the cage. Then go back and say thank you."
ORIGIN = {
    "maker": "a grinder in a factory that works to the width of a virus",
    "today": "it is Tuesday, and it is going round",
    "needs": "a thing that lets one part turn inside another without either of them minding",
}
RACE, BALL, CAGE = W.TEAMS
AX = W.unit([0.34, 0.22, 0.91])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])
N, PR, BR = 11, 768.0, 150.0


def at(a, r, h):
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


def races(w):
    """The two rings, each with a groove in it that the balls fit; the outer is sawn through on the near side."""
    for which, sign in ((0, -1), (1, 1)):
        for i in range(-3, 4):                                               # across the groove
            if i == 3:
                continue
            b = i * 0.34
            r = PR + sign * (BR + 22) * math.cos(b)
            h = (BR + 22) * math.sin(b) * 1.12
            m = int(math.tau * r / 80)
            for j in range(m):
                a = math.tau * (j + 0.5 * (i % 2)) / m
                if which and -0.75 < (a + math.pi) % math.tau - math.pi - 0.9 < 0.55:
                    continue
                o = at(a, 1.0, 0.0)
                n = W.unit(-o * sign * math.cos(b) - AX * math.sin(b))
                w.part = "race"
                w.plate(at(a, r, h), n, np.cross(AX, o), (54, 10, 74), W.BLUE if i == 0 else RACE)
        for s in (-1,):                                # flat shoulders and the turned faces; left off in front
            r = PR + sign * (BR + 6 - 60) + sign * 74
            m = int(math.tau * r / 84)
            for j in range(m):
                a = math.tau * j / m
                if which and -0.75 < (a + math.pi) % math.tau - math.pi - 0.9 < 0.55:
                    continue
                p = at(a, r, s * 222)
                if 440 < np.linalg.norm(p) < 1130:
                    w.part = "face"
                    w.plate(p, AX, np.cross(AX, at(a, 1.0, 0)), (92, 12, 79), RACE if j % 4 else W.BLUE)


def balls(w):
    for k in range(N):
        a = math.tau * k / N + 0.12
        c = at(a, PR, 0.0)
        ax = W.unit(AX + at(a, 0.35, 0))
        u, v = W.tangent_pair(ax)
        for i in range(8):                                                   # bands of latitude, so that you can see it turning
            t = math.pi * (i + 0.5) / 8
            r = BR * math.sin(t)
            m = max(5, int(math.tau * r / 50))
            for j in range(m):
                f = math.tau * (j + 0.5 * (i % 2)) / m + k
                o = u * math.cos(f) + v * math.sin(f)
                d = ax * math.cos(t) + o * math.sin(t)
                w.part = "ball"
                w.plate(c + d * (BR - 8), d, np.cross(ax, o), (53, 13, math.tau * r / m * 0.92), W.BLUE if i in (3, 4) and j % 2 == 0 else BALL)


def cage(w):
    """Two wavy ribbons, one each side, that bulge round every ball and are riveted together between them."""
    for s in (-1, 1):
        m = N * 12
        for j in range(m):
            a = math.tau * (j + 0.5) / m
            ph = (a - 0.12) / (math.tau / N) % 1.0
            x = min(ph, 1 - ph) * 2                                          # 0 at a ball, 1 between two
            h = 34 + 150 * math.sqrt(max(0.0, 1 - (x / 0.80) ** 2)) if x < 0.8 else 34
            p = at(a, PR, s * h)
            q = at(a + 0.004, PR, 0) - at(a, PR, 0)
            ph2 = (a + 0.004 - 0.12) / (math.tau / N) % 1.0
            x2 = min(ph2, 1 - ph2) * 2
            h2 = 34 + 150 * math.sqrt(max(0.0, 1 - (x2 / 0.80) ** 2)) if x2 < 0.8 else 34
            g = W.unit(q + AX * s * (h2 - h))
            o = at(a, 1.0, 0)
            nn = W.unit(np.cross(g, o))
            w.part = "cage"
            w.plate(p + AX * s * 26, nn, g, (46, 20, 46), CAGE)
        for k in range(N):
            a = math.tau * (k + 0.5) / N + 0.12
            w.part = "rivet"
            w.ring(at(a, PR, s * 78), AX, 24, 15, 26, 7, W.BLUE)


def oil(w):
    """One thin film, thrown off as beads, and long curved streaks that say which way it is turning."""
    rng = np.random.default_rng(SEED)
    for k in range(22):
        a0, r, h = rng.uniform(0, math.tau), rng.uniform(560, 1000), rng.choice([-1, 1]) * rng.uniform(330, 520)
        if math.hypot(r, h) > 1080:
            continue
        P = [at(a0 + 0.55 * t, r + 30 * t, h + 24 * math.sin(3 * t)) for t in np.linspace(0, 1, 16)]
        w.part = "streak"
        w.rod(P, 15, 9, 54, CAGE if k % 3 == 0 else W.BLUE, normal=AX)


def build(w):
    balls(w)
    cage(w)
    races(w)
    oil(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ball", "cage", "race", "rivet", "face", "streak")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(0.8, 760, 830), at(0.8, 130, 0), 108),
    "cut": eye(at(0.8, 1150, 180), at(0.8, 300, 0), 104),
    "round": eye(at(2.6, 820, 560), at(1.7, 680, 0), 104),
    "back": eye(-AX * 1060 - S * 420, UP * 0, 110),
}
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Marblerun", "cytoplasm": ("Bolt", "layers"), "sky": "Highwheelers"}
FLORA = [
    {"species": "SpiralAloe", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Honesty", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Whale", "Mass", 1), ("Moloch", "Charge", 2), ("Penguin", "Time", 3), ("Ray", "Space", 3))]
HIVES = []
