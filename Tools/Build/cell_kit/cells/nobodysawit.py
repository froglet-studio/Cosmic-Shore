"""A ball going through a hoop: the core is the ball, the net is stretched tight round it and still flicking at the bottom, with the board behind, a hand left up in the air, and nobody looking.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "nobodysawit"
SEED = 2411
NAME = "And Nobody Saw It"
DESCRIPTION = "From behind the bins. Over the washing. Backwards. It went up and it hung there, and there was time to think about tea, and it came down through the hoop without touching a thing. The core is the ball and it is just at the bottom of the net, where the net goes tight and says the best word there is. Swish. Come up through the net after it, in at the bottom and out at the top, while the strings are still jumping. That is the hand, still up in the air. You are supposed to leave it there. It is good manners. Now look round slowly, as if it always goes in. There is a cat. There is a lamp post. Everybody was called in five minutes ago. It went in from behind the bins, backwards, and nobody saw it."
ORIGIN = {
    "maker": "somebody with a peach basket, a nail, and a wet afternoon",
    "today": "the last throw before going in, which is always the last throw but one",
    "needs": "a hoop, a net that says swish, and nobody there",
}
IRON, NET, BOARD = (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])
RIM, RY = 560, 330


def ok(p, lo=446, hi=1165):
    return lo < np.linalg.norm(p) < hi


def ring(f):
    return np.array([math.cos(f), 0, math.sin(f)]), np.array([-math.sin(f), 0, math.cos(f)])


def hang(t, f):
    """The net: t from 0 at the hoop to 1 at the loose end. Tight round the ball, then a neck, then a flick to one side."""
    y = RY - 20 - 1130 * t
    r = float(np.interp(y, [-820, -640, -520, -400, -250, 0, 200, 330], [330, 262, 262, 340, 440, 497, 520, 552]))
    kick = max(0, (t - 0.62) / 0.38)
    e, _ = ring(f)
    y += 210 * kick ** 1.6 * (0.55 + 0.45 * math.sin(2 * f + 1))              # the end is on its way back up
    r += 130 * kick ** 1.5 * (0.6 + 0.4 * math.sin(3 * f))
    p = e * r + UP * y
    p[0] += 90 * kick * math.sin(kick * 2)
    return p


def net(w):
    n, rows = 14, 9
    for s in (-1, 1):
        for j in range(n):
            pts = []
            for i in range(rows * 9 + 1):
                t = i / (rows * 9)
                a = math.tau * (j + s * 0.5 * i / 9) / n
                e = hang(t, a)
                pts.append(e + W.unit([e[0], 0, e[2]]) * 9 * s * math.cos(math.pi * i / 9))
            w.part = "net"
            w.rod([p for p in pts if ok(p, 462)], 25, 17, 46, W.BLUE if j % 7 == 0 else NET)


def hoop(w):
    for j in range(56):
        e, g = ring(math.tau * j / 56)
        for k in range(4):
            f = math.tau * k / 4 + math.pi / 4
            d = e * math.cos(f) + UP * math.sin(f)
            w.part = "hoop"
            w.plate(e * (RIM + 24) + UP * (RY + 24) + d * 21, d, g, (39, 12, math.tau * (RIM + 24) / 56 * 0.94), IRON)
    for j in range(14):
        e, g = ring(math.tau * j / 14)
        w.part = "hook"
        w.plate(e * (RIM + 4) + UP * (RY - 18), g, UP, (30, 12, 40), W.BLUE)


def board(w):
    """The board, with its painted square, two planks gone, on a pole that somebody has set in a bucket of cement."""
    z = -745
    for i in range(11):
        for j in range(-5, 6):
            x, y = j * 118.0, 190 + 74 * i
            p = np.array([x, y, z])
            if i in (4,) and j in (-5, -4) or i == 9 and j == 3:
                continue
            mark = abs(j) == 2 and 1 <= i <= 6 or i in (1, 6) and abs(j) <= 2
            if ok(p + [59 * np.sign(x), 37, 0], 500, 1172):
                w.part = "square" if mark else "board"
                w.plate(p, [0, 0, 1], [1, 0, 0], (69, 30 if mark else 16, 113), W.BLUE if mark else BOARD)
    for s in (-1, 1):
        w.part = "bracket"
        w.rod([[s * 96, RY + 24, q] for q in np.linspace(-725, -600, 3)], 40, 34, 56, IRON)
        w.rod([[s * 60, 40 + 0.0 * q, q] for q in (-745, -690)], 30, 30, 50, IRON)
    for i in range(14):
        y = 150 - 74 * i
        for k in range(6):
            e, g = ring(math.tau * k / 6)
            p = np.array([0, y, z - 40.0]) + e * 44
            if ok(p):
                w.part = "pole"
                w.plate(p, e, UP, (43, 12, 69), W.BLUE if i % 5 == 4 else BOARD)


def hand(w):
    """The hand that threw it, left up in the air with the wrist over, the way that you are told to."""
    a = np.array([330.0, -560, 800])
    b = np.array([240.0, 60, 900])
    c = np.array([170.0, 330, 850])
    sw = [a + (b - a) * t for t in np.linspace(0, 1, 6)] + [b + (c - b) * t for t in np.linspace(0.25, 1, 4)]
    S = W.unit([1, 0, 0.15])
    for i in range(len(sw) - 1):
        g = W.unit(sw[i + 1] - sw[i])
        r = (88, 84, 78, 70, 62, 54, 50, 50, 50)[i]
        o = np.cross(g, S)
        m = (sw[i] + sw[i + 1]) / 2
        L = np.linalg.norm(sw[i + 1] - sw[i])
        for k in range(8):
            f = math.tau * k / 8
            d = S * math.cos(f) + o * math.sin(f)
            if ok(m + d * r):
                w.part = "sleeve" if i < 3 else "hand"
                w.plate(m + d * r, d, g, (r * 0.74, 13, L * 0.92), (W.BLUE if (k + i) % 2 else BOARD) if i < 3 else IRON)
    fwd = W.unit(-c * [1, 0, 1])                                             # the wrist goes over, and the fingers hang
    for i in range(4):
        for j in range(4):
            p = c + UP * (36 - 9 * i * i * 0.5) + fwd * (12 + 34 * i) + S * (j - 1.5) * 34
            w.part = "hand"
            w.plate(p, UP + fwd * 0.25 * i, fwd, (32, 38, 33), IRON)
    for j in range(4):
        q = c + UP * 0 + fwd * 142 + S * (j - 1.5) * 37
        L = (120, 150, 142, 104)[j]
        w.part = "finger"
        w.rod([q + fwd * L * math.sin(t) * 0.7 - UP * L * (1 - math.cos(t)) for t in np.linspace(0, 1.75, 6)], 28, 28, 34, IRON)
    w.part = "finger"
    w.rod([c + S * -62 + fwd * 20 + UP * 10, c - S * 108 + fwd * 62 - UP * 10, c - S * 122 + fwd * 112 - UP * 50], 30, 30, 40, IRON)


def yard(w):
    """The flags of the yard, a chalk line, the lamp post with its light on, and the cat, who is washing."""
    for i in range(-6, 7):
        for j in range(-6, 7):
            p = np.array([i * 128.0 + 64 * (j % 2), -935 - 9 * ((i * 7 + j * 3) % 3), j * 128.0])
            chalk = abs(math.hypot(p[0], p[2] + 500) - 700) < 60
            if ok(p, 800, 1140):
                w.part = "flag"
                w.plate(p, UP, [1, 0, 0], (119, 16, 119), W.BLUE if chalk else BOARD if (i + j) % 2 else NET)
    c = np.array([-640.0, -800, -330])
    for part, q, r, k in (("cat", c + UP * 5, 82, 20), ("cat", c + [24, 122, 34], 50, 14)):
        for d in W.fibonacci(k):
            if ok(q + d * r):
                w.part = part
                w.plate(q + d * r, d, UP, (r * 0.74, 12, r * 0.74), IRON if d[2] < 0.4 else W.BLUE)
    for s in (-1, 1):
        w.part = "cat"
        w.plate(c + [24 + 30 * s, 184, 34], [0, 0, 1], UP, (30, 12, 42), IRON)
    w.rod([c + [-70 - 60 * t, -60 + 20 * math.sin(3 * t), 60 + 90 * math.sin(2.2 * t)] for t in np.linspace(0, 1.6, 8)], 24, 24, 34, IRON)


def swish(w):
    """The word itself: short lines that jump off the net."""
    for i in range(5):
        for j in range(16):
            e, g = ring(math.tau * (j + 0.5 * (i % 2)) / 16)
            y = 210 - 190 * i
            r = float(np.interp(y, [-600, -200, 0, 330], [420, 560, 600, 640]))
            p = e * r + UP * y
            if ok(p, 500) and (i + j) % 3 and p[2] > -560:
                w.part = "swish"
                w.rod([p + (e * 0.8 - UP * 0.6) * t for t in (0, 34, 68)], 11, 9, 32, W.BLUE if j % 2 else NET)


def build(w):
    hoop(w)
    net(w)
    board(w)
    hand(w)
    yard(w)
    swish(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hoop", "finger", "hand", "net", "bracket", "square", "cat", "sleeve", "board", "hook", "pole", "flag", "swish")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-560, 330, 900], [40, -60, 0], 110),
    "above": eye([120, 1090, 330], [0, 0, -120], 104),
    "under": eye([-240, -840, 430], [0, 0, 0], 104),
    "hand": eye([-330, 120, 1060], [60, 90, -100], 106),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Marblerun", "cytoplasm": ("Ash", "layers"), "sky": "Chessmen"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Charge", 5), ("Starling", "Space", 4), ("Hedgehog", "Mass", 2), ("Raccoon", "Time", 2))]
HIVES = []
