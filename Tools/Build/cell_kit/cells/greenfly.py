"""A greenfly on a rose stem, with the core inside her for a daughter.

There are no fathers here until the autumn. She makes her daughters by herself, a few a day, alive and facing backwards, and each of them is born with
a daughter of her own already started inside. An ant looks after her. It strokes her back until she lets go a drop of sugar, and it bites ladybirds.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "greenfly"
SEED = 1189
NAME = "Three Generations"
DESCRIPTION = "A greenfly on a rose stem, minding her own business. The core is her daughter, who has not been born yet, and who has a daughter of her own started already, which is how there come to be so many by Thursday. The large person on her back is an ant. It is not eating her. It has come about the milk. Go in by a window in her side, once round the baby, out by the back and down the stem past all the others."
ORIGIN = {
    "maker": "an animal that is born with its own child already begun",
    "today": "a colony buds when it has eaten enough, one generation at a time (FAUNA REPRODUCTION)",
    "needs": "herders: a creature that guards a grazer and takes a crystal from it now and then, and both do better for it",
}
FLY, ANT, STEM = W.TEAMS
A = W.unit([0.86, 0.14, 0.49])                                               # the way she faces, up the stem
UP = W.unit(np.array([-0.05, 1.0, 0.1]) - A * (np.array([-0.05, 1.0, 0.1]) @ A))
S = np.cross(UP, A)


def tube(w, L, r0, r1, dom, part, every=5, step=46, alt=W.BLUE, sides=None, lean=0.0):
    """A hollow stem along a line, in courses, each a little proud of the last."""
    L = W.resample(np.array(L), step)
    n = len(L) - 1
    for i in range(n):
        t = i / max(1, n - 1)
        g = W.unit(L[i + 1] - L[i])
        x, y = W.tangent_pair(g)
        r = r0 + (r1 - r0) * t
        k = sides or max(5, int(math.tau * r / 44))
        w.part = part
        for j in range(k):
            f = math.tau * (j + 0.5 * (i % 2)) / k
            o = x * math.cos(f) + y * math.sin(f)
            w.plate((L[i] + L[i + 1]) / 2 + o * r, W.unit(o - g * lean), g, (math.tau * r / k * 0.89, max(6, min(12, r * 0.2)), np.linalg.norm(L[i + 1] - L[i]) * 0.93), alt if every and i % every == every - 1 else dom)
    return L


def girth(s):
    """A pear, broad behind."""
    return 556 * max(0.0, 1 - (abs(s + 130) / (490 if s < -130 else 860)) ** (2.4 if s < -130 else 2.05)) ** 0.5


def round_her(f):
    return UP * math.cos(f) + S * math.sin(f)


def mother(w):
    k = 0
    for s in np.arange(610, -600, -47.0):
        r = girth(s)
        if r < 60 or math.hypot(s, r) < 448:
            continue
        slope = -(girth(s + 8) - girth(s - 8)) / 16
        n = int(math.tau * r / 53)
        for j in range(n):
            f = math.tau * (j + 0.5 * (k % 2)) / n
            g = (f + math.pi) % math.tau - math.pi
            if -260 < s < 210 and 0.75 < abs(g) < 1.75 and math.sin(s / 75) > -0.35:         # windows in both her sides
                continue
            o = round_her(f)
            w.part = "skin" if k % 3 != 2 else "seam"
            w.plate(A * s + o * (r + 7 * math.sin(3 * f)), W.unit(o + A * slope), np.cross(A, o), (45 * min(1.5, math.hypot(1, slope)) * 0.9, 7, math.tau * r / n * 0.90), FLY if k % 3 != 2 else W.BLUE)
        k += 1
    for i, (s, r) in enumerate(((655, 196), (698, 184), (741, 158), (780, 116), (806, 62))):
        w.part = "head"
        w.ring(A * s, A, r, 39, 12, max(7, int(math.tau * r / 50)), FLY if i != 2 else W.BLUE, face="out")
    for m in (-1, 1):
        c = A * 715 + S * m * 214 + UP * 46                                  # eyes like raspberries
        for d in W.fibonacci(26):
            if d @ S * m > -0.35:
                w.part = "eye"
                w.plate(c + d * 52, d, W.tangent_pair(d)[0], (22, 13, 22), ANT)
        P, p, d = [], A * 770 + S * m * 74 + UP * 96, W.unit(A * 0.35 + UP * 0.75 + S * m * 0.75)
        for i in range(36):                                                  # and feelers laid back over her shoulders
            P.append(p)
            d = W.unit(d - A * 0.085 + S * m * 0.012 - W.unit(p) * max(0, (np.linalg.norm(p) - 1000) / 380))
            p = p + d * 24
        tube(w, P, 27, 9, FLY, "feeler", 4, 27, sides=5)
        q = A * -330 + S * m * 215 + UP * 455                                # two chimneys on her back
        e = W.unit(UP * 0.75 + S * m * 0.55 - A * 0.55)
        tube(w, [q, q + e * 110, q + e * 235], 47, 38, FLY, "chimney", 3, 30)
        w.ring(q + e * 246, e, 52, 18, 14, 9, W.BLUE, face="axis")
    w.part = "tail"
    w.rod([A * -590 + UP * 20, A * -660 + UP * 36, A * -735 + UP * 62], 74, 26, 36, FLY, normal=UP, taper=lambda t: 1.1 - 0.6 * t)
    setting.drop(w, A * -830 + UP * 34, -A - UP * 0.5, 74, STEM)


def studs(w):
    """Rows of wax studs down her back and sides, two by two, the way real ones wear them."""
    for i, s in enumerate(np.arange(470, -520, -94.0)):
        r = girth(s)
        if r < 200:
            continue
        for f in (0.30, 0.62, 2.02, 2.36):
            for m in (-1, 1):
                o = round_her(m * f)
                p = A * s + o * (r + 34)
                if np.linalg.norm(p) < 470:
                    continue
                w.part = "stud"
                w.ring(p, o, 25, 20, 9, 6, STEM, face="out")
                w.plate(p + o * 20, o, A, (26, 9, 26), W.BLUE)


def her_legs(w):
    for q, (s, reach) in enumerate(((430, 0.55), (120, 0.05), (-250, -0.62))):
        for m in (-1, 1):
            hip = A * s + S * m * girth(s) * 0.74 - UP * girth(s) * 0.62
            knee = A * (s + 210 * reach) + S * m * (690 if q else 600) - UP * 330
            foot = on_stem(s + 330 * reach, m)
            tube(w, [hip, knee], 40, 27, FLY, "thigh", 0, 40)
            w.part = "knee"
            w.ring(knee, W.unit(foot - hip), 40, 30, 10, 8, W.BLUE, face="out")
            tube(w, [knee, (knee + foot) / 2 + S * m * 46, foot], 25, 15, FLY, "shin", 4, 34, sides=5)
            w.part = "toe"
            for z in (-1, 1):
                w.rod([foot, foot + A * z * 26 - UP * 8, foot + A * z * 46 - UP * 30], 15, 12, 25, ANT, normal=S)
    w.part = "beak"                                                          # into the stem, and it stays there for days
    P = [A * 700 - UP * 178, A * 640 - UP * 420, A * 560 - UP * 640, A * 530 - UP * 850]
    tube(w, P, 34, 13, STEM, "beak", 3, 34, sides=5)


def stem_line(s):
    return A * s - UP * (902 - 0.00022 * s * s) + S * 36 * math.sin(s / 330)


def on_stem(s, m):
    return stem_line(s) + UP * 62 + S * m * 88


def daughter(w):
    """Folded up against the core: eyes shut, six legs drawn in, feelers down her front, facing the way out."""
    for m in (-1, 1):
        c = -A * 330 + S * m * 292 + UP * 120
        for d in W.fibonacci(18):
            if d @ W.unit(c) > -0.1:
                w.part = "small eye"
                w.plate(c * 1.06 + d * 34, d, W.tangent_pair(d)[0], (19, 9, 19), ANT)
        for q in range(3):
            f0 = 1.05 + 0.36 * q
            P = [((-A * math.cos(0.75 + 1.15 * t) + (UP * math.cos(f0 + 0.75 * math.sin(3 * t)) + S * m * math.sin(f0 + 0.75 * math.sin(3 * t))) * math.sin(0.75 + 1.15 * t))) * 462 for t in np.linspace(0, 1, 22)]
            w.part = "small leg"
            w.rod(np.array(P), 25, 17, 33, STEM if q % 2 else W.BLUE, normal=W.unit, taper=lambda t: 1.15 - 0.55 * t, fill=0.92)


def ant(w, c, ahead, up, size, big=False):
    """The herdsman: three beads on a string, elbowed feelers, and six legs with somewhere to be."""
    ahead = W.unit(ahead)
    up = W.unit(up - ahead * (up @ ahead))
    s = np.cross(up, ahead)
    bead = lambda q, rx, r, n, dom, tip=0.0: [
        w.plate(q + ahead * d[2] * rx + (s * d[0] + up * d[1]) * r, W.unit(ahead * d[2] / rx + (s * d[0] + up * d[1]) / r), W.unit(np.cross(d[0] * s + d[1] * up + 1e-6 * ahead, ahead)),
                (math.sqrt(12.6 * r * rx / n) * 0.80, max(10, size * 0.042), math.sqrt(12.6 * r * rx / n) * 0.80), dom if i % 6 else W.BLUE) for i, d in enumerate(W.fibonacci(n))]
    w.part = "ant"
    bead(c + ahead * size * 0.43, size * 0.15, size * 0.135, 52 if big else 20, ANT)
    bead(c + ahead * size * 0.13 + up * size * 0.02, size * 0.15, size * 0.095, 40 if big else 16, ANT)
    bead(c - ahead * size * 0.10, size * 0.05, size * 0.055, 14 if big else 6, ANT)
    bead(c - ahead * size * 0.36 + up * size * 0.02, size * 0.21, size * 0.165, 80 if big else 26, ANT)
    fat = size * 0.041
    for m in (-1, 1):
        b = c + ahead * size * 0.54 + s * m * size * 0.07 + up * size * 0.07
        e = b + ahead * size * 0.13 + s * m * size * 0.16 + up * size * 0.15
        w.part = "ant feeler"
        w.rod(np.array([b, e]), fat, fat * 0.8, fat * 1.9, ANT, normal=up)
        w.rod(np.array([e, e + ahead * size * 0.14 - up * size * 0.07, e + ahead * size * 0.25 - up * size * 0.25]), fat, fat * 0.8, fat * 1.9, ANT, normal=s)
        w.part = "jaw"
        w.rod(np.array([c + ahead * size * 0.57 + s * m * size * 0.05 - up * size * 0.05, c + ahead * size * 0.66 + s * m * size * 0.07 - up * size * 0.08, c + ahead * size * 0.71 - up * size * 0.09]), fat * 1.3, fat, fat * 1.6, STEM, normal=up)
        for q in range(3):
            r = c + ahead * size * (0.21 - 0.09 * q) + s * m * size * 0.07 - up * size * 0.03
            k = r + s * m * size * 0.27 + ahead * size * (0.17 - 0.19 * q) + up * size * 0.15
            f = r + s * m * size * 0.42 + ahead * size * (0.30 - 0.33 * q) - up * size * 0.28
            w.part = "ant leg"
            w.rod(np.array([r, k]), fat * 1.25, fat, fat * 2, ANT, normal=up)
            w.rod(np.array([k, (k + f) / 2 + s * m * size * 0.03, f]), fat, fat * 0.8, fat * 2, ANT if q % 2 else W.BLUE, normal=up)


def young(w, c, ahead, up, size):
    """One of the others, doing exactly the same thing smaller."""
    ahead = W.unit(ahead)
    up = W.unit(up - ahead * (up @ ahead))
    s = np.cross(up, ahead)
    w.part = "sister"
    for h, r in ((0.42, 0.13), (0.22, 0.24), (-0.02, 0.32), (-0.27, 0.31), (-0.48, 0.18)):
        w.ring(c + ahead * size * h, ahead, size * r, size * 0.21, size * 0.045, max(6, int(26 * r)), FLY if h != -0.02 else W.BLUE, face="out")
    for m in (-1, 1):
        w.plate(c - ahead * size * 0.36 + up * size * 0.40 + s * m * size * 0.15, s, W.unit(up - ahead * 0.5), (size * 0.05, size * 0.05, size * 0.20), FLY)
        w.plate(c + ahead * size * 0.44 + s * m * size * 0.17 + up * size * 0.05, s, up, (size * 0.09, size * 0.06, size * 0.09), ANT)
        for q in range(3):
            a = c + ahead * size * (0.24 - 0.24 * q) + s * m * size * 0.36 - up * size * 0.22
            w.plate(a, ahead, W.unit(-up + s * m * 0.35), (size * 0.05, size * 0.04, size * 0.34), FLY)


def rose(w):
    """The stem she is on, with its thorns, and the other shoots of the bush, every one with its row of tenants."""
    L = tube(w, [stem_line(s) for s in np.linspace(-700, 730, 60)], 82, 74, STEM, "stem", 6)
    w.part = "thorn"
    for i, s in enumerate((-560, -90, 330)):
        d = W.unit(-UP * 0.7 + S * (0.7 if i % 2 else -0.7))
        p = stem_line(s) + d * 84
        w.rod([p, p + d * 45 - A * 20, p + d * 78 - A * 60], 46, 24, 32, STEM, normal=S, taper=lambda t: 1.25 - 1.0 * t)
    k = 0
    for s in (-640, 640):
        young(w, stem_line(s) + UP * (82 + 44) + S * 20, A if s < 0 else -A, UP, 150)
    e = setting.Empty(w, S, 0.0)
    e.lens = S * 1060 + A * 330 + UP * 160
    way = lambda p: A * 0.55 + UP * 0.9 + np.cross(A, W.unit(p)) * 0.8 - W.unit(p) * max(-0.5, min(1.0, (np.linalg.norm(p) - 890) / 160))
    for q, L in enumerate(e.lines(9, way, 1150, 135, 360, 520)):
        L = tube(w, L, 44, 26, STEM, "shoot", 6, 42)
        for i in range(3, len(L) - 3, 5):
            g = W.unit(L[i + 1] - L[i - 1])
            x, y = W.tangent_pair(g)
            o = x * math.cos(1.1 * i + q) + y * math.sin(1.1 * i + q)
            if (i // 5 + q) % 4 == 3:
                ant(w, L[i] + o * (40 + 52), g, o, 175)
            else:
                young(w, L[i] + o * (40 + 36), g, o, 118 + 14 * (i % 3))
            k += 1


def sugar(w):
    """What the ants came for, in the air."""
    e = setting.Empty(w)
    for k, p in enumerate(e.places(24, 95, 250)):
        setting.drop(w, p, -UP + 0.2 * S, 34 + 12 * ((k * 0.618) % 1), STEM if k % 3 else FLY)


def build(w):
    daughter(w)
    mother(w)
    studs(w)
    her_legs(w)
    ant(w, UP * 800 - A * 60, -A - UP * 0.10, UP, 640, big=True)
    rose(w)
    sugar(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 760), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "ant", "ant leg", "ant feeler", "sister", "chimney", "feeler", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(S * 1060 + A * 330 + UP * 160, UP * 20, 110),
    "face": eye(A * 1080 + S * 330 + UP * 330, A * 380 + UP * 60, 100),
    "milking": eye(-A * 760 + UP * 760 + S * 380, UP * 560 - A * 60, 96),
    "inside": eye(S * 700 + UP * 20 - A * 40, S * 200 - A * 220, 100),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Flowerbed", "cytoplasm": ("Valentine", "layers"), "sky": "Frost"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Space"), ("Ladybird", "Time"), ("Lacewing", "Charge"), ("Hopper", "Mass"))]
HIVES = []
