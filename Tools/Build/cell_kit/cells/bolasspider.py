"""A bolas spider out hunting, with the core for the sticky ball on the end of her thread.

Everybody else in the family makes a web. She cannot see why.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bolasspider"
SEED = 1085
NAME = "One Thread Is Plenty"
DESCRIPTION = "Other spiders are up half the night making a web. She makes one thread, puts a ball of glue on the end of it, hangs from a twig and waits. She smells exactly like a lady moth. When a gentleman moth comes to see about that, she swings. The core is the ball. Fly down the thread, once round, and mind the arc of it. Here he comes now."
PARTS = {"nucleus": "Spinningwheel", "membrane": "Guestsfordinner", "cytoplasm": ("Cobweb", "streams"), "sky": "Backbymorning"}
ORIGIN = {
    "maker": "a living bolas spider, and moths that ought to have known",
    "today": "a creature catches what it touches",
    "needs": "a creature with a reach: it swings a weight on a line, and the whole of the arc belongs to it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPIDER, MOTH, TWIG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


HAND = at(-60, 640, 130)


def twig(w):
    P = [hold(at(*p), 700, 1090) for p in ((-1010, 330, -60), (-620, 760, -40), (-60, 985, -20), (520, 930, -30), (940, 540, -90))]
    R = W.resample(np.array([hold(p, 700, 1090) for p in B.bezier(P, 80)]), 44)
    b = B.Body(B.path(R), 48, 48, back=Y)
    skin(w, b, 48, 38, 18, lambda s, f, i, q: ("twig", W.BLUE if (i + 2 * q) % 11 == 0 else TWIG))
    for i in range(9):                                                     # buds and small leaves
        c, z, o, s_ = b.frame(0.06 + 0.11 * i)
        f = 1.9 * i
        d = W.unit(o * math.cos(f) + s_ * math.sin(f) + z * 0.6)
        w.part = "leaf"
        for k in range(4):
            w.plate(hold(c + d * (74 + 38 * k), 480, 1138), W.unit(np.cross(d, W.unit(np.cross(d, z)))), d, ((30, 52, 44, 20)[k], 18, 36), TWIG)
    return b


def spider(w):
    """Mostly stomach. By day she passes for something that a bird has dropped."""
    c = at(250, 730, 110)
    U = W.unit(at(0.10, 1, 0.05))
    F = W.unit(at(-0.86, -0.12, 0.50) - U * (at(-0.86, -0.12, 0.50) @ U))
    S_ = np.cross(U, F)

    def look(q, d):
        band = math.sin(7 * d[1] + 2.2 * math.sin(4 * math.atan2(d[0], d[2])))
        return W.BLUE if band > 0.72 else SPIDER
    w.part = "stomach"
    ball(w, c, (S_, U, F), (262, 186, 226), 300, (50, 17, 48), look)
    for m in (-1, 1):                                                      # two humps, for no reason that anybody has found
        w.part = "hump"
        ball(w, c + S_ * m * 140 + U * 162 - F * 20, (S_, U, F), (66, 74, 66), 34, (32, 20, 32), lambda q, d: MOTH if d[1] > 0.55 else SPIDER, keep=lambda d: d[1] > -0.4)
    h = c + F * 300 - U * 40
    w.part = "front"
    ball(w, h, (S_, U, F), (122, 92, 116), 72, (38, 18, 38), MOTH)
    for m in (-1, 1):
        for j in range(2):
            w.part = "eye"
            w.ring(h + F * (122 - 16 * j) + S_ * m * (36 + 44 * j) + U * (38 + 12 * j), W.unit(F + S_ * m * 0.4 * j + U * 0.3), 22, 10, 18, 22, SPIDER, face="axis")
        for j in range(4):
            a = (0.75, 0.25, -0.35, -0.95)[j]
            out = W.unit(S_ * m * math.cos(a) + F * math.sin(a) * 1.1)
            root = h - F * 20 + out * 84
            if j == 0 and m > 0:                                           # the hand with the thread in it
                K = [root, root + F * 120 + U * 130, HAND + at(40, 150, 20), HAND]
            else:                                                          # the others hold on to the twig
                g = at(120 + 190 * (j - 1.4) * 1.1 - 90 * m * 0.2, 965 - 12 * abs(j - 1.5), 60 * m + 20)
                K = [root, root + out * 170 + U * 40, g + out * 70 + U * 20, g]
            R = W.resample(np.array([hold(p, 500, 1120) for p in B.bezier(K, 30)]), 40)
            b = B.Body(B.path(R), [(0, 30), (0.5, 26), (1, 17)], None)
            skin(w, b, max(5, len(R)), 24, 14, lambda s, f, i, q: ("leg", W.BLUE if i % 4 == 0 else SPIDER))


def thread(w):
    """One of it, and the ball in a few turns of glue."""
    a, b_ = HAND, at(-20, 440, 40)
    P = [a + (b_ - a) * t for t in np.linspace(0, 1, 6)]
    w.part = "thread"
    w.rod(W.resample(np.array(P), 38), 26, 26, 36, W.BLUE)
    for k, (ax, r) in enumerate(((W.unit(at(0.45, 0.85, 0.35)), 446), (W.unit(at(-0.5, 0.8, 0.3)), 476))):
        w.ring(at(0, 0, 0), ax, r, 52, 26, 20, W.BLUE)
    pivot = HAND                                                           # where it has just been
    for k in range(6):
        r = 1085 + 0 * k
        L = []
        for t in np.linspace(0.10 + 0.05 * k, 0.95 - 0.10 * abs(k - 2), 40):
            p = pivot + at(math.sin(t) * r, -math.cos(t) * r, 0) + Z * (-190 + 76 * k)
            if 560 < np.linalg.norm(p) < 1120:
                L.append(p)
        if len(L) > 6:
            w.part = "swing"
            w.rod(W.resample(np.array(L), 58), 30, 18, 46, W.BLUE if k % 2 else TWIG, taper=lambda t: 1.4 - 1.1 * t)


def moth(w):
    """He has dressed up."""
    c = at(-700, -190, 430)
    F = W.unit(at(0.70, 0.60, -0.10))
    U = W.unit(at(-0.35, 0.35, 0.86) - F * (at(-0.35, 0.35, 0.86) @ F))
    S_ = np.cross(U, F)
    w.part = "fur"
    ball(w, c, (S_, U, F), (58, 54, 150), 74, (30, 22, 34), lambda q, d: W.BLUE if q % 5 == 0 else MOTH)
    ball(w, c + F * 172, (S_, U, F), (48, 44, 44), 26, (26, 18, 26), MOTH)
    for m in (-1, 1):
        w.part = "eye"
        w.ring(c + F * 190 + S_ * m * 48 + U * 12, W.unit(S_ * m + F * 0.4), 18, 10, 16, 20, TWIG, face="axis")
        for (a0, a1, L, lift) in ((-0.10, 0.92, 430, 34), (-1.05, -0.18, 330, 4)):
            for row in range(10):
                r = 84 + 42 * row
                if r > L:
                    break
                n = max(2, int((a1 - a0) * r / 46))
                for i in range(n):
                    a = a0 + (a1 - a0) * (i + 0.5) / n
                    if r > L * (0.80 + 0.20 * math.sin(math.pi * (a - a0) / (a1 - a0))):
                        continue
                    d = W.unit(S_ * m * math.cos(a) + F * math.sin(a) + U * 0.28)
                    w.part = "wing"
                    w.plate(hold(c + d * r + U * lift, 470, 1138), W.unit(np.cross(d, np.cross(U, d))), d, ((a1 - a0) * r / n * 0.88, 14, 37), W.BLUE if row in (3,) else MOTH if row < 7 else TWIG)
        P = [c + F * 205 + S_ * m * 26, c + F * 300 + S_ * m * 90 + U * 30, c + F * 350 + S_ * m * 190 + U * 40]
        R = W.resample(np.array(B.bezier(P, 20)), 30)
        for i in range(1, len(R) - 1):
            g = W.unit(R[i + 1] - R[i - 1])
            for k in (-1, 1):
                w.part = "feeler"
                w.plate(R[i] + np.cross(U, g) * k * 30, U, W.unit(np.cross(U, g) * k + g * 0.4), (12, 12, 50), MOTH)


def build(w):
    twig(w)
    spider(w)
    thread(w)
    moth(w)
    B.first(w, "eye", "thread", "feeler", "hump", "leg", "front", "stomach", "fur", "wing", "twig", "leaf", "swing")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "spider": {"pos": at(-160, 620, 960).tolist(), "target": at(120, 640, 60).tolist(), "fov": 100},
    "moth": {"pos": at(-560, 40, 1010).tolist(), "target": at(-560, -120, 300).tolist(), "fov": 100},
    "swing": {"pos": at(860, -520, 560).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "OakSprig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Weaver", "Charge"), ("Lacewing", "Space"), ("Beetle", "Mass"))]
HIVES = []
