"""Horse chestnuts the week they fall: green husks bristling on their stalks, splitting in three round one shining seed.

Three boughs wind round the sky and everything hangs down from them, the husks at every stage: shut, cracked, gaping,
wide open. Below lie the ones that landed. A seed has one pale patch, where it was joined to its mother, and no two have it
the same way up.
"""
import math

import numpy as np

import land
import detail
import world as W
import wood as T

KEY = "conkers"
SEED = 557
NAME = "Conkers"
DESCRIPTION = "Spiny husks as big as houses hang from the boughs, split in three round shining seeds. Slip between the husk and the seed, and out under hands of seven leaves."
ORIGIN = {
    "maker": "living trees, letting go of a year's work all in one week",
    "today": "a crystal is taken from outside; nothing has to be opened",
    "needs": "a husk that splits when it is ripe or when it is rammed, and a crystal seed that rolls away",
}
AXIS = W.unit(np.array([0.4, 0.82, -0.40]))
UA, VA = W.tangent_pair(AXIS)


def sky_line(n, t):
    """Bough n of three: a long rising line round the sky."""
    a = n * math.tau / 3 + t * 4.2
    b = -1.0 + 2.0 * t
    return W.unit((UA * math.cos(a) + VA * math.sin(a)) * math.cos(b) + AXIS * math.sin(b)) * (1030 + 34 * math.sin(7 * t + n))


def seed(w, c, R, up, dom, k):
    w.part = "seed"
    n = 11
    path = [c + up * R * t for t in np.linspace(-0.985, 0.985, 9)]
    T.stem(w, path, lambda t: R * math.sin(math.acos(np.clip(1.97 * t - 0.985, -1, 1))) ** 0.9 + 2, n, R * 0.31, dom, thick=6, stagger=0.5, long=0.93, fill=0.90)
    o = T.round_about(up, k * 2.3)                              # the pale patch
    w.part = "patch"
    x, y = W.tangent_pair(o)
    w.plate(c + o * (R + 7), o, x, (R * 0.55, 5, R * 0.55), W.BLUE)
    for j in range(6):
        g = x * math.cos(j * math.tau / 6) + y * math.sin(j * math.tau / 6)
        w.plate(c + W.unit(o + g * 0.52) * (R + 6), W.unit(o + g * 0.52), np.cross(o, g), (R * 0.27, 5, R * 0.36), W.BLUE)


def husk(w, c, up, R, gape, dom, k, inner=None):
    """Three valves hinged at the stalk, each a third of a globe, with spines outside. `gape` 0 shut to 1 wide."""
    for v in range(3):
        a0 = v * math.tau / 3 + k
        o0 = T.round_about(up, a0)
        hinge = c + up * R
        ax = np.cross(up, o0)
        th = gape * 1.05

        def turn(p):                                            # swing the valve out round its hinge
            q = p - hinge
            return hinge + q * math.cos(th) + np.cross(ax, q) * -math.sin(th) + ax * np.dot(ax, q) * (1 - math.cos(th))

        rows, m = 6, 5
        for i in range(rows):
            b0, b1 = 0.10 + i * 0.49, 0.10 + (i + 1) * 0.49
            wide = 1.0 if i < rows - 1 else 0.55
            for j in range(m):
                a = a0 + ((j + 0.5) / m - 0.5) * math.tau / 3 * 0.94 * wide
                o = T.round_about(up, a)
                p, q = turn(c + (up * math.cos(b0) + o * math.sin(b0)) * R), turn(c + (up * math.cos(b1) + o * math.sin(b1)) * R)
                mid = turn(c + (up * math.cos((b0 + b1) / 2) + o * math.sin((b0 + b1) / 2)) * (R + 40))
                n = W.unit(mid - (p + q) / 2)
                w.part = "husk"
                w.add((p + q) / 2, W.frame(q - p, n), (max(8, R * math.sin((b0 + b1) / 2) * math.tau / 3 * wide / m * 0.86), 8, np.linalg.norm(q - p) * 0.92), dom)
                if (i + j) % 2 == 0 and 0 < i < rows - 1:
                    w.part = "prickle"
                    w.plate((p + q) / 2 + n * 17, W.unit(q - p), n, (8, 7, 24), dom)


def hand(w, c, g, up, S, dom, k):
    """Seven leaflets, the middle one longest, all broad near the tip."""
    s = np.cross(up, g)
    w.part = "leaf"
    for i in range(7):
        a = (i - 3) * 0.60
        h = W.unit(g * math.cos(a) + s * math.sin(a) - up * 0.18)
        L = S * (1 - 0.09 * abs(i - 3) ** 1.35)
        x = np.cross(up, h)
        for q in (-1, 1):
            w.plate(c + h * L * 0.36 + x * q * L * 0.066, W.unit(up + x * q * 0.35), h, (L * 0.115, 4, L * 0.46), dom)
            w.plate(c + h * L * 0.80 + x * q * L * 0.088, W.unit(up + x * q * 0.35), h - x * q * 0.13, (L * 0.165, 4, L * 0.38), W.BLUE if i == 3 and k % 7 == 0 else dom)


def build(w):
    n = 0
    teams = W.TEAMS
    for b in range(3):
        line = W.resample([sky_line(b, t) for t in np.linspace(0, 1, 300)], 14)
        wood = teams[b % 3]
        w.part = "bough"
        T.stem(w, line, lambda t: 27 - 15 * t, 6, 42, wood, thick=7, stagger=0.5, twist=3.0)
        m = 17
        for i in range(m):
            j = int((i + 0.6) / m * (len(line) - 2))
            p, d = line[j], W.unit(line[j])
            go = W.unit(line[j + 1] - line[j])
            s = np.cross(d, go) * (1 if i % 2 else -1)
            green = teams[(b + 1) % 3]
            for z in range(2):                                  # leaves in pairs, turned a quarter each time
                g = W.unit(s * (1 if z else -1) + go * 0.4 * math.sin(i) - d * 0.15)
                q = p + g * 96 - d * 26
                w.part = "stalk"
                w.rod([p + g * 26, p + g * 62 - d * 8, q], 7, 7, 34, wood, normal=d)
                hand(w, q, W.unit(g - d * 0.35), W.unit(d + g * 0.35), 128 + 18 * math.sin(i * 2 + z), wood, i + z)
            L = 120 + 210 * ((i * 0.618 + b * 0.31) % 1)        # and what hangs
            R = 76 + 17 * math.sin(i * 2.3 + b)
            gape = (0.55, 0.0, 0.85, 0.35)[(i + b) % 4]
            a = p - d * 24
            e = a - d * L + go * 22 * math.sin(i)
            w.part = "stalk"
            w.rod([a + (e - a) * t + go * 12 * math.sin(3 * t) for t in np.linspace(0, 1, 7)], 10, 10, 32, wood, normal=go)
            c = e - d * (R + 3)
            husk(w, c, d, R, gape, green, n)
            if gape:
                seed(w, c - d * (8 + 44 * gape), R * 0.70, d, teams[(b + 2) % 3], n)
            if i % 3 == 1:
                w.sow(p - d * 34 + go * 40, -d, W.LEDGE)
            n += 1
    for k, d in enumerate(T.spread(23, 171, jitter=0.45)):      # what has landed
        o = T.round_about(d, k * 2.2)
        if k % 3 == 0:
            husk(w, d * (T.FLOOR + 104), W.unit(-d + o * 0.25), 62, 0.75, teams[k % 3], k)
        else:
            R = 40 + 9 * (k % 4)
            seed(w, d * (T.FLOOR + R + 10), R, W.unit(o + d * 0.4 * math.sin(k)), teams[(k // 3 + k) % 3], k)
        b = T.ground(d, o, 116, 2)
        w.sow(b, b, W.BED)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, husk=W.TEAMS[0], prickle=W.TEAMS[0], leaf=W.TEAMS[0], seed=W.TEAMS[2], bough=W.TEAMS[1], stalk=W.TEAMS[1])
    land.first(w, "patch")


P0 = sky_line(0, 0.46)
D0 = W.unit(P0)
G0 = W.unit(sky_line(0, 0.47) - sky_line(0, 0.45))
S0 = np.cross(D0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "bough": {"pos": (D0 * 800 - G0 * 330 + S0 * 120).tolist(), "target": (D0 * 870 + G0 * 60).tolist(), "fov": 92},
    "husk": {"pos": (D0 * 640 + S0 * 300).tolist(), "target": (D0 * 800).tolist(), "fov": 86},
    "floor": {"pos": (D0 * 600 - G0 * 120 + S0 * 160).tolist(), "target": (D0 * 440 + G0 * 220).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Shattered", "membrane": "Veins", "cytoplasm": ("Burr", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "GreatCap", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Earthstar", "element": "Charge", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 15, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Stag", "Mass"), ("Porcupine", "Charge"), ("SugarGlider", "Time"), ("Ladybird", "Time"), ("Ladybird", "Space"), ("BarnOwl", "Time"))]
HIVES = [("Bee Hive", "Time")]
