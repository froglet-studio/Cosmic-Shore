"""A rhinoceros put together by somebody who had never seen one, out of a letter from somebody who had.

It has rivets. It has scales on its legs, and one small extra horn on its shoulders that nobody can explain. It was believed for three hundred years.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "rhino"
SEED = 547
NAME = "Drawn from a Letter"
DESCRIPTION = "This is a rhinoceros, according to a letter. Its armour is riveted on in plates, and it has a spare horn. It has put its head down and gone right round the core. Fly along its side from plate to plate, over the shoulders, and off the end of the great horn."
PARTS = {"nucleus": "Hippopool", "membrane": "Pawprints", "cytoplasm": ("Splinter", "even"), "sky": "Trilithons"}
ORIGIN = {
    "maker": "a rumour of a living rhinoceros",
    "today": "every creature is exactly what it is, whoever describes it",
    "needs": "a creature made of what others say of it: one that begins as a rough guess, and that takes on a plate, a horn or a stripe each time somebody new sees it",
}
Y = W.unit(np.array([0.04, 0.99, 0.13]))
Z = W.unit(np.array([0.62, 0.0, 0.78]) - Y * (np.array([0.62, 0.0, 0.78]) @ Y))
X = np.cross(Y, Z)
PLATE, RIVET, HATCH = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def way(s):
    """Rump on the right, round behind the core, to the back of the head on the left."""
    a = -1.18 + 2.30 * s
    return (X * math.sin(a) - Z * math.cos(a)) * 830 + Y * (40 + 60 * math.sin(math.pi * s) - 130 * max(0, s - 0.72) / 0.28)


def rhino(w):
    body = B.Body(way, [(0, 110), (0.08, 208), (0.30, 252), (0.55, 256), (0.76, 208), (0.90, 160), (1, 132)], [(0, 170), (0.08, 300), (0.30, 338), (0.55, 336), (0.76, 296), (0.90, 214), (1, 172)], back=Y)
    seams = (0.0, 0.17, 0.42, 0.62, 0.80, 0.92, 1.0)
    n = 64
    for i in range(n):
        s = (i + 0.5) / n
        L = body.length(40) / n
        g = W.unit(way(s + 0.005) - way(s - 0.005))
        k = max(10, int(math.pi * (body.wide(s) + body.tall(s)) / 56))
        panel = sum(s > e for e in seams) - 1
        t = (s - seams[panel]) / (seams[panel + 1] - seams[panel])
        for j in range(k):
            f = (math.tau * (j + 0.5 * (i % 2)) / k + math.pi) % math.tau - math.pi
            p, o = body.at(s, f), body.out(s, f)
            p = p + o * (6 + 34 * t)                                         # each plate flares, and laps the next
            if not 480 < np.linalg.norm(p) < 1150:
                continue
            wd = np.linalg.norm(body.at(s, f + math.pi / k) - body.at(s, f - math.pi / k))
            w.part = "armour"
            w.plate(p, W.unit(o - g * 0.10), g, (wd * 0.92, 12, L * 0.92), W.BLUE if panel % 2 and (i * 5 + j * 3) % 9 == 0 else PLATE)
            if abs(f) < 2.2 and i % 3 == 1 and j % 2 == 0:                   # rivets, or it may have been warts
                w.part = "rivet"
                w.plate(p + o * 20, o, g, (26, 24, 26), RIVET)
    for e in seams[1:-1]:                                                   # the edges of the plates, rolled
        P = [body.at(e, f, 54) for f in np.linspace(-2.3, 2.3, 60)]
        w.part = "seam"
        w.rod(W.resample(np.array([hold(p, 480, 1150) for p in P]), 34), 26, 24, 32, RIVET, normal=lambda p, c=way(e): W.unit(p - c))
    p, o = body.at(0.79, 0, 50), W.unit(Y + 0.35 * W.unit(way(0.8) - way(0.7)))
    w.part = "small horn"                                                   # the one nobody can explain
    for i in range(6):
        w.ring(hold(p + o * (12 + 27 * i), 480, 1150), o, 34 - 5 * i, 25, 14, 6, W.BLUE if i == 1 else RIVET)
    # the head, low, coming round to the front
    a = 1.18
    c0 = way(1.0)
    nose = X * 720 + Y * -250 + Z * 330
    skull = B.Body(B.path(B.bezier([c0, X * 850 - Y * 90 - Z * 90, X * 830 - Y * 170 + Z * 130, nose], 40)), [(0, 134), (0.3, 142), (0.65, 98), (0.88, 92), (1, 58)], [(0, 172), (0.3, 168), (0.65, 112), (0.88, 104), (1, 62)], back=Y)
    w.part = "face"
    skull.lay(w, 15, 40, lambda s, f, i, q: W.BLUE if i % 5 == 4 else PLATE, thick=17, fill=0.90, stagger=0.5)
    for s0, H, r0, part in ((0.86, 560, 66, "horn"), (0.58, 210, 48, "horn")):
        r = skull.at(s0, 0, 4)
        g = W.unit(skull.path(min(1, s0 + 0.03)) - skull.path(s0 - 0.03))
        back = -g
        m = int(H / 31)
        prev = None
        for i in range(m):
            t = (i + 0.5) / m
            q = r + Y * H * t + g * (70 * math.sin(math.pi * t * 0.6)) + back * 150 * t * t
            q = hold(q, 490, 1150)
            ax = W.unit(q - prev) if prev is not None else Y
            prev = q
            rr = r0 * (1 - t) ** 0.62 + 7
            w.part = part
            w.ring(q, ax, rr, 28, 24, 8 if rr > 34 else 6, W.BLUE if i % 5 == 4 else RIVET)
    for h in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.42, h * 1.15, 8), skull.out(0.42, h * 1.15)
        w.plate(p + o * 20, o, Y, (28, 13, 28), HATCH)
        for i, rr in enumerate((34, 56)):
            w.ring(p + o * (12 - 10 * i), o, rr, 22, 15, (9, 14)[i], (RIVET, W.BLUE)[i], face="axis")
        w.part = "ear"
        g = W.unit(skull.path(0.08) - skull.path(0.0))
        r = skull.at(0.10, h * 0.55, 6)
        d = W.unit(Y * 0.95 + skull.out(0.10, h * 1.2) * 0.45)
        w.rod([hold(r + d * e, 480, 1150) for e in (6, 46, 86, 122)], 54, 17, 37, lambda i, n_: W.BLUE if i == 1 else PLATE, normal=g, taper=lambda u: 0.7 + 0.6 * math.sin(math.pi * min(1, 0.2 + 0.78 * u)))
    for s, side in ((0.14, 1), (0.20, -1), (0.70, 1), (0.77, -1)):           # legs like chain mail
        hip = body.path(s) - Y * 190 + body.frame(s)[3] * side * 96
        foot = hold(np.array(hip - Y * (hip @ Y) - Y * 730), 480, 1085)
        leg = B.Body(B.path(np.array(B.bezier([hip, (hip * 2 + foot) / 3, (hip + foot * 2) / 3, foot], 30))), [(0, 122), (0.4, 88), (0.8, 74), (1, 96)])
        w.part = "leg"
        B.tufts(w, leg, 15, 40, lambda s_, f, i, q: W.BLUE if (i + q) % 7 == 0 else PLATE, along=1, out=0.16, long=1.25, thick=11, seed=int(s * 100))
        w.part = "toe"
        for j in range(3):
            b = math.atan2(-foot @ Z, -foot @ X) + math.pi + (j - 1) * 0.7
            d = X * math.cos(b) + Z * math.sin(b)
            w.plate(hold(foot + d * 96 + Y * 14, 480, 1120), W.unit(d + Y * 0.3), Y, (54, 22, 50), RIVET)
    w.sow(body.at(0.3, 0, 110), Y, W.LEDGE)


def hatching(w):
    """The ground, as it is always done: strokes laid side by side, closer together where it is meant to be dark."""
    rm = D.Room(w)
    n = 0
    for lay, (tilt, gap) in enumerate(((0.35, 0.074), (-0.85, 0.112))):
        ax = W.unit(X * math.cos(tilt) + Z * math.sin(tilt))
        cr = np.cross(Y, ax)
        for k in range(-13, 14):
            off = k * gap
            if abs(off) > 0.86:
                continue
            for a in np.arange(-1.12, 1.12, 0.052):
                wob = 0.018 * math.sin(7 * a + k)
                r = math.sqrt(max(0, 1 - (off + wob) ** 2))
                d = cr * (off + wob) - Y * math.cos(a) * r + ax * math.sin(a) * r
                edge = 0.92 + 0.16 * math.sin(k * 2.7 + lay)                 # each stroke begins and ends where the hand did
                if abs(a) > edge or d @ Y > -0.34:
                    continue
                p = d * (1128 - 52 * lay)
                if not rm.free(p, 16, 3):
                    continue
                g = W.unit(ax * math.cos(a) + Y * math.sin(a))
                w.part = "stroke"
                w.plate(p, -d, g, (26 - 7 * abs(a) / edge, 18, 54), W.BLUE if k % 5 == 0 else HATCH)
                if n % 110 == 0:
                    w.sow(p - d * 40, -d, W.CLIMB)
                n += 1


def build(w):
    rhino(w)
    hatching(w)
    B.first(w, "eye", "small horn", "horn", "seam", "rivet", "ear", "toe", "face", "armour", "leg")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1150).tolist(), "target": at(0, 20, 0).tolist(), "fov": 112},
    "horn": {"pos": at(420, 320, 1010).tolist(), "target": at(760, -40, 120).tolist(), "fov": 96},
    "armour": {"pos": at(-520, 840, -420).tolist(), "target": at(120, 120, -760).tolist(), "fov": 104},
    "strokes": {"pos": at(-420, -480, 900).tolist(), "target": at(260, -60, -160).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Artichoke", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rhino", "Mass"), ("StagBeetle", "Time"), ("Elephant", "Space"), ("Crane", "Charge"))]
HIVES = []
