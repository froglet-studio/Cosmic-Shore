"""A round gate in a garden wall, made so that the moon would have somewhere to come in.

A gate with corners is for people. This one is a circle, and once a month it is full.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "moongate"
SEED = 1543
NAME = "The Moon Gate"
DESCRIPTION = "A garden wall with a round gate in it, and nobody has ever hung a door. The moon comes through in the small hours, and tonight it stopped halfway. Go round the core and through from the bamboo to the maple, thread the windows on either side, run along the tiles on the back of the wall, and come down by the stepping stones."
ORIGIN = {
    "maker": "a gardener who had read too many poems, and a bricklayer who had read none",
    "today": "a wall in a cell is the edge of it, and nobody is meant to go through",
    "needs": "a dead flora that is laid in courses, and leaves a round place where the light is due",
}
U = W.unit(np.array([0.0, 1.0, 0.0]))
G = W.unit(np.array([0.42, 0.0, 0.91]) - U * (np.array([0.42, 0.0, 0.91]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


GATE = 505.0
POND = -640.0


def top(s):
    """The back of the wall, which goes along like something asleep."""
    return 690 + 62 * math.cos(s / 175.0) - 0.00030 * s * s


def build(w):
    wall, tile, gold = W.TEAMS
    rng = np.random.default_rng(SEED)
    panes = [(-845, 60, 128, 6), (845, 60, 128, 4)]             # the two windows: where, how big, how many sides
    def cut(s, v):
        if math.hypot(s, v) < GATE + 96:
            return True
        for x, y, r, n in panes:
            a = math.atan2(v - y, s - x)
            q = r + 26
            edge = q * math.cos(math.pi / n) / math.cos((a + (math.pi / 2 if n == 6 else math.pi / 4)) % (math.tau / n) - math.pi / n)
            if math.hypot(s - x, v - y) < edge:
                return True
        return False
    # the wall itself, two skins of long bricks
    w.part = "wall"
    for z in (-1, 1):
        for j in range(26):
            v = -735 + 58 * j
            for i in range(-14, 15):
                s = 82 * (i + 0.5 * (j % 2))
                if v > top(s) - 40 or math.sqrt(s * s + v * v + 3600) > 1118 or cut(s, v):
                    continue
                fallen = z > 0 and 560 < s < 700 and -470 < v < -330
                if not fallen:
                    w.plate(P(s, v, 58 * z), G, S, (52, 17, 76), wall)
    w.part = "ring"                                             # the gate's own stones, and a thin line inside them
    for k in range(44):
        a = math.tau * k / 44
        o = P(math.cos(a), math.sin(a), 0)
        w.plate(o * (GATE + 48), G, W.unit(np.cross(G, o)), (82, 166 if k % 2 else 150, 74), gold)
    for x, y, r, n in panes:
        for k in range(n):
            a0, a1 = [math.tau * (k + q) / n + (math.pi / 2 if n == 6 else math.pi / 4) for q in (0, 1)]
            p, q = [P(x + (r + 12) * math.cos(a), y + (r + 12) * math.sin(a), 0) for a in (a0, a1)]
            for t in (0.25, 0.75):
                w.plate(p + (q - p) * t, G, W.unit(q - p), (24, 150, np.linalg.norm(q - p) * 0.49), gold)
    # the tiles on its back: round ones and long ones, with a ridge along the top
    w.part = "tiles"
    for i in range(-15, 16):
        s = 62 * i
        if math.sqrt(s * s + top(s) ** 2) > 1110:
            continue
        t = W.unit(P(62, top(s + 31) - top(s - 31), 0))
        n = W.unit(np.cross(G, t))
        n = n if n @ U > 0 else -n
        c = P(s, top(s), 0)
        for z in (-1, 1):
            for q in range(3):
                h = W.unit(G * z - n * 0.52)
                w.plate(c + h * (34 + 52 * q) + n * (24 - 4 * q), W.unit(n + G * z * 0.5), h, (54 if (i + q) % 2 else 40, 17, 56), tile)
            if i % 2 == 0:
                w.ring(c + h * 176 + n * 2, h, 20, 13, 13, 6, gold)
        w.plate(c + n * 46, n, t, (44, 30, 58), tile)
    for z in (-1, 1):                                           # the two ends of the ridge curl up
        s0 = 870 * z
        w.rod([P(s0 + 26 * x * z, top(s0) + 40 + 5.2 * x * x, 0) for x in range(6)], 36, 26, 36, tile, taper=lambda t: 1.1 - 0.7 * t)
    # the garden floor: stepping stones through the gate, moss on one side, raked water on the other
    w.part = "stones"
    for k in range(-7, 8):
        g = 128 * k
        s = 70 * math.sin(k * 0.9)
        v = -min(652 + 14 * (k % 2), math.sqrt(1125 ** 2 - g * g - s * s))
        T.turned(w, P(s, v, g), W.unit(U - G * (g / 1400 if abs(g) > 600 else 0)), lambda t: (88 * (1 - t) + 6, 16), 10, 2, gold, thick=26)
    w.part = "moss"
    for m in range(430):
        a, r = m * W.GOLDEN, 1100 * math.sqrt((m + 0.5) / 430)
        s, g = r * math.cos(a), r * math.sin(a)
        if abs(g) < 110 or g > 0 and r < 900 or abs(s - 70 * math.sin(g / 128 * 0.9)) < 120:
            continue
        v = -min(690 + 22 * math.sin(s / 90) * math.cos(g / 80), math.sqrt(1135 ** 2 - r * r))
        up = W.unit(U - P(s, 0, g) / 1500)
        w.plate(P(s, v, g), up, T.round_about(U, m), (62, 26, 66), wall)
        if m % 24 == 0:
            w.sow(P(s, v + 18, g), up, W.BED)
    w.part = "ripples"
    for q, (s, g) in enumerate(((-430, 520), (420, 560), (40, 860))):
        for r in (60, 120, 180, 240, 300):
            n = int(math.tau * r / 62)
            for k in range(n):
                a = math.tau * k / n
                x, y = s + r * math.cos(a), g + r * math.sin(a)
                d = math.sqrt(x * x + y * y + (POND - 90) ** 2)
                if d < 1130 and y > 130 and abs(x - 70 * math.sin(y / 128 * 0.9)) > 116:
                    w.plate(P(x, POND - 90, y), U, P(-math.sin(a), 0, math.cos(a)), (15, 9, 50), tile)
    # the maple, leaning over from the water side
    w.part = "maple"
    root = P(-760, -720, 330)
    goals = []
    for d in T.spread(620, 151, jitter=0.4):
        p = d * (800 + 300 * rng.random())
        if p @ G > 150 and p @ U > 130 and p @ S < 420 and clear(p, 400):
            goals.append(p)
    lead = [root + P(-20 * math.sin(3 * t), 760 * t, 240 * math.sin(2.2 * t) * 0.6) for t in np.linspace(0, 1, 13)]
    T.stem(w, lead, lambda t: 62 - 20 * t, 9, 62, tile, thick=17, furrow=0.12)
    tree = T.reach(rng, [lead[-1]], goals, 56, kill=1.0, hold=0.3, turns=60, shy=0.8)
    T.limbs(w, tree, lambda q: min(70, 12 * q ** 0.42), tile, flat=0.85, fill=0.92, least=10)
    for k, (p, d) in enumerate(T.ends(tree)):
        if not clear(p, 270):
            continue
        n = W.unit(U + 0.5 * T.round_about(U, k))
        for q in range(5):                                      # a leaf is a hand
            h = W.unit(T.round_about(n, 1.05 * (q - 2) + k))
            w.plate(p + h * 40 - U * 10, n, h, (24, 12, 74 - 8 * abs(q - 2)), gold)
    for k in range(60):                                         # and some of it is on the way down
        a, r = k * W.GOLDEN, 480 + 520 * math.sqrt((k + 0.5) / 60)
        p = P(r * math.cos(a), -560 + 900 * ((k * 0.7549) % 1), abs(r * math.sin(a)) + 120)
        if 470 < np.linalg.norm(p) < 1090 and clear(p, 200):
            n = W.unit(U + T.round_about(U, k) * 0.9)
            for q in range(3):
                h = T.round_about(n, 1.0 * (q - 1) + k)
                w.plate(p + h * 20, n, h, (13, 8, 38), gold)
    # the bamboo on the far side
    w.part = "bamboo"
    for k in range(34):
        a = -math.pi * (0.06 + 0.88 * ((k * 0.7549) % 1))
        r = 640 + 380 * ((k * 0.414 + 0.2) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        if g > -190 or abs(s) < 200 and r < 900:
            continue
        lo = -min(690, math.sqrt(1125 ** 2 - r * r))
        hi = min(math.sqrt(1125 ** 2 - r * r) - 30, 640 + 90 * math.sin(k))
        lean = P(math.cos(k), 0, math.sin(k)) * 46
        f = lambda t: P(s, lo + (hi - lo) * t, g) + lean * t * t
        if min(np.linalg.norm(f(t) - np.array(q["pos"])) for t in np.linspace(0, 1, 9) for q in SHOTS.values()) < 230:
            continue
        nodes = 9
        for j in range(nodes):
            p, q = f(j / nodes), f((j + 1) / nodes)
            for x in range(4):
                o = T.round_about(W.unit(q - p), x * math.pi / 2 + k)
                w.plate((p + q) / 2 + o * 17, o, W.unit(q - p), (28, 9, np.linalg.norm(q - p) * 0.90), wall)
            if j > 3:
                for x in range(3):
                    h = W.unit(T.round_about(U, 2.4 * j + 0.7 * (x - 1) + k) - U * (0.3 + 0.25 * x))
                    T.leaf(w, q + h * 16, h, W.unit(np.cross(np.cross(U, h), h)), 104, 26, wall, fold=0.2, thick=9)
    # a lantern of stone, on the water side
    w.part = "lantern"
    c = P(660, -700, 420)
    T.turned(w, c, U, lambda t: ([92, 60, 38, 36, 40, 96, 100][min(6, int(t * 6.99))], [0, 34, 60, 170, 230, 256, 276][min(6, int(t * 6.99))]), 6, 6, tile, thick=15)
    for k in range(6):
        o = T.round_about(U, k * math.tau / 6)
        w.plate(c + o * 66 + U * 330, o, U, (20, 18, 96), tile)
    T.turned(w, c + U * 386, U, lambda t: (158 * (1 - t) ** 1.3 + 8, 84 * t + 16 * (1 - t) ** 5), 6, 4, tile, thick=18)
    w.plate(c + U * 330, G, U, (56, 56, 64), gold)
    for d in T.spread(14, 181, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(180, -40, 1110).tolist(), "target": P(0, 40, 0).tolist(), "fov": 112},
    "bamboo": {"pos": P(-150, -260, -1050).tolist(), "target": P(0, 30, 0).tolist(), "fov": 110},
    "tiles": {"pos": P(960, 480, 330).tolist(), "target": P(-120, 160, 0).tolist(), "fov": 106},
    "stones": {"pos": P(560, -420, 830).tolist(), "target": P(-60, -10, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Trojanhorse", "cytoplasm": ("Butterfly", "layers"), "sky": "Goingover"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("Butterfly", "Space"), ("Heron", "Mass"), ("Gecko", "Mass"), ("Wisp", "Charge"))]
HIVES = []
