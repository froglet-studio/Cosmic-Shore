"""A nut weevil on a hazelnut, which is the core, with its nose in up to here.

The nose is longer than the rest of it. It has been turning since breakfast, a quarter one way and a quarter back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "nutweevil"
SEED = 677
NAME = "Nearly Through"
DESCRIPTION = "A weevil has both arms round a hazelnut and is drilling a hole in it with its nose, which is longer than it is. The nut is the core. Fly down the nose from between its eyes, out along the bent feelers, and through the ragged green husk underneath. There is room in there for one egg."
PARTS = {"nucleus": "Nutcracker", "membrane": "Beetles", "cytoplasm": ("Wheredidiputit", "streams"), "sky": "Itisforthewinter"}
ORIGIN = {
    "maker": "a living weevil and a hazel tree that had counted its nuts",
    "today": "nothing can get at a crystal while its shell is shut",
    "needs": "a drill: a creature that sits on one hard thing, works at the same spot until it is through, and leaves a hole that anybody may use afterward",
}
Y = W.unit(np.array([0.06, 0.98, 0.16]))
Z = W.unit(np.array([0.05, 0.0, -0.99]) - Y * (np.array([0.05, 0.0, -0.99]) @ Y))
X = np.cross(Y, Z)
HUSK, WEEVIL, FUZZ = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def weevil(w):
    ax = (X, Y, Z)
    # the back of it, behind and over the nut: two wing cases, ribbed
    o = at(0, 250, -330)
    w.part = "case"
    for q, d in enumerate(W.fibonacci(760)):
        p = o + X * d[0] * 530 + Y * d[1] * 640 + Z * d[2] * 470
        if d[2] > 0.18 or not 480 < np.linalg.norm(p) < 1135:
            continue
        out = W.unit(X * d[0] / 530 + Y * d[1] / 640 + Z * d[2] / 470)
        rib = int((math.atan2(d[0], -d[2]) + 4) * 5.2) % 3 == 0
        w.part = "rib" if rib else "case"
        w.plate(p, out, W.unit(Y - out * (Y @ out) + X * 1e-3), (52, 26 if rib else 17, 60), W.BLUE if rib else FUZZ)
    # shoulders, a round head, and eyes at the very bottom of the forehead
    w.part = "shoulder"
    ball(w, at(0, 780, -10), ax, (290, 190, 250), 230, (46, 19, 46), lambda q, d: W.BLUE if abs(d[0]) < 0.10 else FUZZ, lambda d: d[2] > -0.6)
    h = at(0, 720, 300)
    w.part = "head"
    ball(w, h, ax, (158, 148, 150), 120, (38, 17, 38), FUZZ)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + X * m * 140 + Z * 80 + Y * 14, ax, (88, 94, 88), 66, (33, 15, 33), HUSK)
        w.part = "pupil"
        n = W.unit(X * m * 0.55 + Z * 0.8)
        w.plate(h + X * m * 140 + Z * 80 + Y * 14 + n * 108, n, Y, (54, 16, 62), W.BLUE)
        w.part = "lid"
        n = W.unit(X * m * 0.7 + Z * 0.7)
        w.ring(h + X * m * 128 + Z * 46 + Y * 14, W.unit(X * m * 0.7 + Z * 0.7), 116, 22, 20, 17, W.BLUE, face="axis")
    # the nose
    N = [h + Z * 120 - Y * 20, at(0, 620, 690), at(0, 330, 850), at(0, -40, 830), at(0, -240, 640), at(0, -290, 480)]
    nose = B.Body(B.path(B.bezier(N, 60), 50), [(0, 66), (0.15, 46), (0.8, 36), (1, 30)], [(0, 66), (0.15, 46), (0.8, 36), (1, 30)], back=X)
    skin(w, nose, 34, 29, 16, lambda s, f, i, q: ("nose", W.BLUE if i % 6 == 5 else WEEVIL))
    w.part = "chip"                                                        # and what comes out of the hole
    end = nose.path(1.0)
    w.ring(end, W.unit(end), 70, 24, 20, 11, FUZZ, face="axis")
    for k in range(46):
        a = k * W.GOLDEN
        r = 90 + 7.5 * k
        p = end + (X * math.cos(a) + Y * math.sin(a) * 0.6) * r * 0.55 + Z * (50 + 3.0 * k) - Y * 0.055 * k * k * 2.2
        if 480 < np.linalg.norm(p) < 1120:
            w.plate(p, X * math.sin(k) + Y + Z * math.cos(k), X, (24, 13, 32), FUZZ)
    for m in (-1, 1):                                                      # feelers, bent at the elbow, half way down the nose
        c = nose.path(0.42)
        P = W.resample(np.array([hold(q, 480, 1125) for q in B.bezier([c + X * m * 48, c + X * m * 220 + Y * 130 - Z * 20, c + X * m * 400 + Y * 210 - Z * 90], 20)]), 40)
        w.part = "feeler"
        w.rod(P, 23, 21, 38, WEEVIL, normal=Z)
        e = P[-1]
        Q = W.resample(np.array([hold(q, 480, 1115) for q in B.bezier([e, e + X * m * 90 - Y * 180 + Z * 10, e + X * m * 60 - Y * 420 + Z * 0], 20)]), 46)
        for i, q in enumerate(Q[1:]):  # small beads, then the club
            w.part = "bead"
            g = W.unit(Q[min(i + 2, len(Q) - 1)] - Q[i])
            r = 21 if i < len(Q) - 4 else 40
            ball(w, q, (np.cross(g, Z), Z, g), (r, r, 21), 9 if r < 30 else 16, (19, 12, 19), FUZZ if r > 30 else WEEVIL)
        # six legs, holding on
        for j, P in enumerate((((230, 760, 60), (600, 860, 330), (640, 330, 560), (400, 70, 520)),
                               ((420, 420, -150), (960, 460, 60), (840, -60, 420), (520, -230, 370)),
                               ((400, 0, -430), (960, -40, -330), (880, -520, 60), (520, -560, 170)))):
            P = [hold(at(m * x, y, z), 500, 1115) for x, y, z in P]
            leg = B.Body(B.path(P, 40), [(0, 38), (0.3, 52), (0.42, 27), (0.8, 25), (1, 20)], [(0, 38), (0.3, 56), (0.42, 27), (0.8, 25), (1, 20)], back=Y)
            skin(w, leg, 21, 33, 15, lambda s, f, i, q: ("joint", FUZZ) if i in (7, 8) else ("leg", W.BLUE if i > 15 and i % 2 else WEEVIL))
            g = W.unit(leg.path(1) - leg.path(0.94))
            w.part = "hook"
            for t in (-1, 1):
                w.rod([hold(leg.path(1) + g * e + Y * t * e * 0.6, 478, 1130) for e in (22, 58)], 17, 15, 34, FUZZ, normal=Z)


def husk(w):
    """Two ragged leaves that never quite meet, and the twig."""
    for k in range(9):
        f = 2 * math.pi * k / 9 + 0.2
        d = X * math.sin(f) + Z * math.cos(f)
        t = np.cross(Y, d)
        far = 700 + 90 * math.sin(k * 2.4)
        P = B.bezier([-Y * 600 + d * 90, -Y * 610 + d * 420, -Y * 330 + d * 640, -Y * 150 + d * far, -Y * 120 + d * (far + 190)], 40)
        path = B.path(P, 40)
        rows = 19
        for i in range(rows):
            s = (i + 0.5) / rows
            p = path(s)
            g = W.unit(path(min(1, s + 0.02)) - path(max(0, s - 0.02)))
            n = W.unit(np.cross(t, g))
            wd = 205 * math.sin(math.pi * min(1, 0.16 + 0.84 * s)) ** 0.8
            wd *= 1 - (0.42 if s > 0.62 and i % 3 == 0 else 0)
            c = max(1, int(2 * wd / 46))
            for q in range(c):
                u = (q + 0.5) / c * 2 - 1
                x = p + t * u * wd + n * (24 * u * u + 10 * math.sin(i + 3 * u))
                if 486 < np.linalg.norm(x) < 1130:
                    w.part = "vein" if abs(u) < 0.5 / c + 0.01 or (q + i) % 5 == 0 else "husk"
                    w.plate(x, W.unit(n - t * u * 0.35), g, (2 * wd / c * 0.89, 15, 50), W.BLUE if w.part == "vein" else HUSK)
    twig = B.Body(B.path([at(0, -640, 0), at(30, -830, -40), at(180, -960, -120), at(520, -900, -260)], 30), [(0, 88), (0.4, 52), (1, 40)], [(0, 88), (0.4, 52), (1, 40)], back=Z)
    skin(w, twig, 17, 42, 18, lambda s, f, i, q: ("twig", FUZZ if i % 5 == 0 else HUSK))


def build(w):
    weevil(w)
    husk(w)
    B.first(w, "eye", "pupil", "lid", "nose", "feeler", "bead", "hook", "joint", "leg", "head", "shoulder", "chip", "twig", "vein", "husk", "rib", "case")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(640, 420, 860).tolist(), "target": at(0, 130, 60).tolist(), "fov": 110},
    "front": {"pos": at(0, 420, 1080).tolist(), "target": at(0, 160, 200).tolist(), "fov": 104},
    "eyes": {"pos": at(330, 860, 830).tolist(), "target": at(0, 700, 300).tolist(), "fov": 88},
    "husk": {"pos": at(-560, -640, 780).tolist(), "target": at(0, -420, 100).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Haircap", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Earthstar", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weevil", "Mass"), ("Weevil", "Space"), ("Squirrel", "Time"), ("Ladybird", "Charge"))]
HIVES = []
