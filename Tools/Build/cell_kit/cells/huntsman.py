"""A huntsman spider standing over the core on eight banded legs, her young riding on her back and her egg sac beneath her.

She spins no web to live in: she waits on bark. Each leg is a hollow arch, open at the joints, so there are eight arcades
under her and eight tunnels through her.
"""
import math

import numpy as np

import bodies as B
import detail as D
import setting
import world as W

KEY = "huntsman"
SEED = 74
NAME = "Huntsman"
DESCRIPTION = "She stands over the core with her young on her back and waits. Weave the eight legs, look up at eight eyes, and slip into a leg at the knee if you dare."
PARTS = {"nucleus": "Windings", "membrane": "Roots", "cytoplasm": ("Dust", "clumps"),
         "sky": "Starfield"}
ORIGIN = {
    "maker": "a living spider that hunts on foot, standing guard over her eggs",
    "today": "spiders spin and sit in their webs (Weaver, the Orb Webs cell); none hunts from ambush on foot",
    "needs": "a hunter that stands quite still until something passes under it, and young that ride on its back until they grow",
}
TOP = W.unit(np.array([0.31, 0.90, 0.31]))
_A, _S = W.tangent_pair(TOP)                                     # _A: where she faces


def ride(s):
    a = 0.50 - 1.36 * s
    return B.over(TOP, _A if a > 0 else -_A, abs(a), 800 + 30 * math.sin(math.pi * s))


SHE = B.Body(ride, [(0, 70), (0.06, 128), (0.20, 172), (0.34, 128), (0.40, 42), (0.44, 44), (0.52, 128), (0.68, 190), (0.86, 140), (1, 20)],
             [(0, 56), (0.06, 90), (0.20, 116), (0.34, 84), (0.40, 34), (0.44, 36), (0.52, 112), (0.68, 166), (0.86, 122), (1, 16)])


def body(w):
    w.part = "carapace"

    def shield(s, f, i, k):
        g = abs(f)
        spoke = abs(((g * 2.6 + 9 * abs(s - 0.21)) % 1) - 0.5) < 0.12     # the grooves that run out from the middle of the back
        if g > 1.75:
            return W.TEAMS[2]
        return W.BLUE if spoke or i in (0, 21) else W.TEAMS[0 if s < 0.21 else 1]
    SHE.lay(w, 22, 36, shield, 7, first=0.0, last=0.385, stagger=0.5)
    w.part = "waist"
    SHE.lay(w, 3, 34, W.BLUE, 6, first=0.392, last=0.45)
    w.part = "abdomen"

    def mark(s, f, i, k):
        """Three broad chevrons down the middle; plain sides; a hooped belly."""
        g = abs(f)
        v = ((s - 0.45) / 0.55 * 3.0 + g * 0.55) % 1
        if g < 1.25:
            return W.TEAMS[0] if v < 0.55 else W.TEAMS[2]
        return W.TEAMS[1] if g < 2.3 else W.TEAMS[2] if i % 6 else W.BLUE
    SHE.lay(w, 31, 38, mark, 6, first=0.455, last=0.985)
    w.part = "spinneret"
    c, z, o, x = SHE.frame(0.99)
    for m in (-1, 0, 1):
        p = c + x * 21 * m
        w.rod([p, p + z * 42 + x * 15 * m, p + z * 82 + x * 34 * m - o * 14], 17, 15, 21, W.TEAMS[m + 1], normal=o, taper=lambda t: 1 - 0.4 * t)
    w.part = "drag"                                              # the one thread she always trails
    e = c + z * 80
    P = B.bezier([e, e + z * 240 - o * 40, e + z * 420 - o * 330 + x * 180, W.unit(-TOP - _A * 0.5) * 520], 60)
    w.rod(P, 6, 6, 25, lambda k, n: W.BLUE if k % 4 else W.TEAMS[(k // 12) % 3], normal=x)


def face(w):
    c, z, o, x = SHE.frame(0.012)
    fore = -z
    w.part = "eye"
    for y, up, r in ((23, 34, 21), (62, 40, 17), (28, -4, 25), (70, 2, 19)):
        for m in (-1, 1):
            p = c + x * m * y + o * up + fore * (8 - 0.16 * y)
            d = W.unit(fore + x * m * y * 0.008 + o * up * 0.006)
            w.ring(p, d, r + 7, 8, 9, 10, W.TEAMS[1 if up > 10 else 2], face="axis")
            w.add(p + d * 9, W.frame(d, o), (r * 1.15, r * 1.15, r * 0.9), W.BLUE)
    w.part = "fang"
    for m in (-1, 1):
        a = c + x * m * 34 - o * 34 + fore * 4
        for k in range(5):
            r = 27 - 1.5 * k
            q = a - o * 25 * k + fore * (22 * math.sin(0.5 * k))
            for j in range(6):
                v = x * math.cos(j * math.tau / 6) + fore * math.sin(j * math.tau / 6)
                w.plate(q + v * r, v, o, (r * 0.90, 6, 22), W.BLUE if k == 4 else W.TEAMS[(k // 2) % 3])
        q = a - o * 128 + fore * 34
        w.rod([q, q - o * 44 - x * m * 6, q - o * 82 - x * m * 36 - fore * 20], 17, 17, 23, W.TEAMS[2], kind=lambda k, n: W.DANGER, normal=x, taper=lambda t: 1 - 0.55 * t)
    w.part = "palp"
    for m in (-1, 1):
        q = c + x * m * 86 - o * 14
        P = B.bezier([q, q + fore * 80 + x * m * 58 + o * 40, q + fore * 172 + x * m * 34, q + fore * 196 + x * m * 6 - o * 96], 16)
        tube(w, P, lambda t: 15 + 8 * (t > 0.8), 5, lambda k, n, q: W.BLUE if k % 4 == 3 else W.TEAMS[(k // 4 + (m > 0)) % 3])


def tube(w, P, r, sides, dom, skip=None, step=30, thick=6):
    P = W.resample(np.asarray(P), step)
    n = len(P) - 1
    e = None
    for k in range(n):
        g = W.unit(P[k + 1] - P[k])
        e = W.tangent_pair(g)[0] if e is None else W.unit(e - g * np.dot(e, g))
        h = np.cross(g, e)
        rr, L = r((k + 0.5) / n), np.linalg.norm(P[k + 1] - P[k])
        for q in range(sides):
            if skip and skip(k, n, q):
                continue
            a = (q + 0.5) * math.tau / sides
            v = e * math.cos(a) + h * math.sin(a)
            w.plate((P[k] + P[k + 1]) / 2 + v * rr, v, g, (2 * rr * math.tan(math.pi / sides) * 0.86, thick, L * 0.87), dom(k, n, q))


FEET = []


def legs(w):
    """Hip, thigh, knee, shin and foot, banded pale at every joint. The two front pairs reach furthest."""
    for i in range(4):
        for m in (-1, 1):
            s = 0.11 + 0.066 * i
            c, z, o, x = SHE.frame(s)
            hip = SHE.at(s, m * 1.72, 4)
            aim = (0.92, 0.34, -0.36, -1.02)[i]
            go = W.unit(x * m * math.cos(aim) - z * math.sin(aim))
            far = (2.36, 2.20, 2.02, 2.30)[i]
            top = W.unit(hip)
            knee = B.over(top, go, 0.52, 1095)
            shin = B.over(top, go, 0.52 + (far - 0.52) * 0.45, 985)
            ankle = B.over(top, go, far * 0.88, 610)
            foot = B.over(top, go, far, 446)
            FEET.append(W.unit(foot))
            w.part = "thigh"
            R = lambda t: 30 + 16 * math.sin(math.pi * min(1, t * 1.2)) ** 0.7
            tube(w, B.bezier([hip, hip * 1.10 + go * 70, knee - go * 90, knee], 24), R, 7,
                 lambda k, n, q, i=i, m=m: W.BLUE if k in (0, 1, n - 1) else W.TEAMS[(k // 4 + i) % 3])
            w.part = "shin"
            tube(w, B.bezier([knee + (shin - knee) * 0.10, (knee + shin) / 2 + W.unit(knee) * 55, shin * 1.03, (shin + ankle) / 2, ankle], 40), lambda t: 38 - 17 * t, 7,
                 lambda k, n, q, i=i, m=m: W.BLUE if k % 7 in (0, 6) else W.TEAMS[(k // 7 + i + 1) % 3])
            w.part = "foot"
            tube(w, B.bezier([ankle, (ankle + foot) / 2 + W.unit(ankle) * 14, foot * 1.05], 12), lambda t: 19 - 6 * t, 5, lambda k, n, q: W.TEAMS[(k // 3 + i) % 3], step=26)
            d = W.unit(foot)
            for h in (-1, 1):
                v = W.unit(go - d * np.dot(go, d) + np.cross(d, go) * 0.7 * h)
                w.rod([foot * 1.04, d * 462 + v * 26, d * 441 + v * 48], 10, 10, 20, W.BLUE, normal=d)
            w.part = "knee"
            u = W.unit(knee)
            for v in W.fibonacci(30):
                if np.dot(v, u) > -0.35:
                    w.plate(knee + v * 47 + (shin - knee) * 0.04, v, W.tangent_pair(v)[0], (19, 7, 19), W.TEAMS[(i + 2) % 3] if np.dot(v, u) < 0.72 else W.BLUE)
            w.part = "bristle"                                   # long hairs, standing straight out
            Q = B.bezier([knee, (knee + shin) / 2 + W.unit(knee) * 40, shin, (shin + ankle) / 2, ankle], 26)
            for k in range(1, 24):
                g = W.unit(Q[k + 1] - Q[k - 1])
                e = W.unit(np.cross(g, W.unit(Q[k])))
                for h in (-1, 1):
                    p = Q[k] + e * h * (62 - 1.0 * k)
                    w.plate(p, g, e * h + g * 0.55, (5, 5, 42 - 0.7 * k), W.TEAMS[(k // 5 + i) % 3])
            if i % 2:
                w.sow(knee + W.unit(knee) * 56, W.unit(knee), W.LEDGE)


def young(w):
    """Spiderlings in rows on her back, each eight legs and a dot."""
    w.part = "young"
    for i in range(6):
        s = 0.53 + 0.062 * i
        n = 3 if i % 2 else 4
        for j in range(n):
            f = (j - (n - 1) / 2) * 0.52
            p, o = SHE.at(s, f, 13), SHE.out(s, f)
            z = W.unit(SHE.frame(s)[1] + 0.8 * math.sin(i * 5 + j * 3) * np.cross(o, SHE.frame(s)[1]))
            x = np.cross(o, z)
            t = W.TEAMS[(i // 3 + 1) % 3]
            w.plate(p + z * 10, o, z, (13, 11, 17), t)
            w.plate(p - z * 8, o, z, (9, 8, 11), W.BLUE)
            for h in (-1, 1):
                for q in range(4):
                    a = (q - 1.5) * 0.62
                    w.plate(p - z * 6 + (x * h * math.cos(a) + z * math.sin(a)) * 19 + o * 2, o, x * h * math.cos(a) + z * math.sin(a), (3.4, 3.4, 20), t)


def sac(w):
    """The egg sac: a flat pillow of silk, torn at one edge, with the eggs showing."""
    d = W.unit(TOP - _A * 0.30)
    x, y = W.tangent_pair(d)
    c = d * 540
    w.part = "sac"
    for sg in (-1, 1):
        for r in range(1, 8):
            n = max(6, int(r * 5.2))
            for k in range(n):
                a = (k + 0.5 * (r % 2)) * math.tau / n
                if sg > 0 and abs(a - 2.2) < 0.7 and r > 2:
                    continue
                v = x * math.cos(a) + y * math.sin(a)
                R = r * 21.0
                w.plate(c + v * R + d * sg * 56 * math.sqrt(max(0, 1 - (R / 158) ** 2)), d * sg + v * R / 190, v, (math.tau * R / n * 0.86, 5, 18), W.BLUE if r == 7 else W.TEAMS[(k * 3 // n + (sg > 0)) % 3])
    w.part = "egg"
    for k in range(46):
        a, r = k * W.GOLDEN, 17 * math.sqrt(k + 0.5)
        w.add(c + (x * math.cos(a) + y * math.sin(a)) * r + d * 10 * (k % 2), W.frame(d, x), (13, 13, 13), W.TEAMS[k % 3])
    w.sow(c + d * 80, d, W.WATER)


def bark(w):
    """Paper bark: broad curls peeling off the core, each lifted along one edge, with lenticels between."""
    w.part = "peel"
    rng = np.random.default_rng(SEED)
    spots = [d for d in D.scatter(rng, 62, 0.31) if min(np.linalg.norm(d - f) for f in FEET) > 0.13]
    for i, d in enumerate(spots):
        go = W.unit(np.cross(d, W.unit(TOP + 0.4 * _S)))        # every curl peels the same way round
        up = np.cross(go, d)
        big = (1.0, 1.45, 0.75)[i % 3]
        for a in range(6):
            t = a / 5
            for b in range(4):
                h = (b - 1.5) * 31 * big
                bend = 1.9 * t * t
                p = d * 440 + up * h + go * (112 * big * (t - 0.4) * (1 - 0.25 * t * t)) + d * 62 * big * t ** 2.4
                p = p - d * (np.dot(p, p) ** 0.5 - max(np.linalg.norm(p), 438)) if np.linalg.norm(p) < 438 else p
                w.plate(p, d * math.cos(bend) - go * math.sin(bend), go * math.cos(bend) + d * math.sin(bend), (28 * big, 5, 20 * big), W.BLUE if a == 5 else W.TEAMS[(i + (a > 2)) % 3])
        w.sow(d * 440 + go * 74 * big, d, (W.CLIMB, W.BED, W.BASKET)[i % 3])
    room = D.Room(w)
    w.part = "lenticel"
    for k, d in enumerate(W.fibonacci(420)):
        if room.free(d * 438, 15, 0):
            w.plate(d * 437, d, np.cross(d, W.unit(TOP + 0.4 * _S)), (8, 6, 25), W.BLUE if k % 4 == 0 else W.TEAMS[int(3 * (0.5 + 0.49 * math.sin(5 * d[0] + 4 * d[2])))])


def around(w):
    """What she is waiting for: moths, round the light, with no idea."""
    e = setting.Empty(w, np.array(SHOTS["whole"]["pos"]), 380)
    for k, p in enumerate(e.places(34, 125, 270)):
        up = W.unit(p)
        a, b = W.tangent_pair(up)
        g = W.unit(a * math.cos(1.3 * k) + b * math.sin(1.3 * k) + 0.4 * up * math.sin(k))
        setting.moth(w, p, g, up, 135 + 40 * ((k * 0.618) % 1), W.TEAMS[1 if k % 3 else 0], W.TEAMS[2], 0.7 * math.sin(2.1 * k))


def build(w):
    FEET.clear()
    body(w)
    face(w)
    legs(w)
    young(w)
    sac(w)
    bark(w)
    B.first(w, "eye", "fang")
    B.plots(w, W.WATER, 6, air=(560, 820))
    B.plots(w, W.LEDGE, 6, ('thigh', 'abdomen'), apart=95)
    a, b, c = W.TEAMS
    D.paint(w, shin=c, thigh=b, carapace=b, abdomen=a, peel=a, foot=b, palp=c, sac=a, young=c, knee=a, bristle=c)
    around(w)


SHOTS = {
    "whole": {"pos": (_A * 1650 + _S * 1050 + TOP * 900).tolist(), "target": (TOP * 40).tolist(), "fov": 62},
    "face": {"pos": (_A * 1190 + TOP * 560 + _S * 70).tolist(), "target": SHE.at(0.05, 0).tolist(), "fov": 74},
    "under": {"pos": (_S * 640 - _A * 180 + TOP * 330).tolist(), "target": (TOP * 660 + _A * 330).tolist(), "fov": 90},
    "back": {"pos": (-_A * 900 + TOP * 1080 + _S * 260).tolist(), "target": SHE.at(0.55, 0).tolist(), "fov": 72},
}
FLORA = [
    {"species": "ShelfStair", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Ivy", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "PixieCup", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "MossCampion", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "BeardLichen", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weaver", "Time"), ("Weaver", "Charge"), ("PeacockSpider", "Time"), ("PeacockSpider", "Space"), ("Wisp", "Mass"), ("Dragonfly", "Time"))]
HIVES = []
