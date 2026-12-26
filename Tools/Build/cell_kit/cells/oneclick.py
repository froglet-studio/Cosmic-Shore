"""A turnstile with somebody half through: three great arms on a slanting hub round the core, the ratchet behind with its pawl, a floor of worn tiles and tickets, and the rails on both sides.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "oneclick"
SEED = 2221
NAME = "Bag First, Then You"
DESCRIPTION = "It only goes one way. The core is the hub, and it has three arms, and there is always one of them across you, about where you keep your lunch. Push. No, push. It thinks about it, and there is a tooth behind there that climbs up another tooth, slowly, and you can hear it wonder whether you have paid. Clunk. And now you are in, and there is another arm where that one was, and you could not go back if you had left the baby. Fly between the arms the way that they are turning. The wheel with the hooked teeth is behind, and the little catch that rides on it, up, up, and drop. It has counted everybody. It got four million, one hundred and six, and a dog that went underneath. Bag first, then you."
ORIGIN = {
    "maker": "a farmer who wanted people in the field and the sheep out of it",
    "today": "the train is standing there with its doors open",
    "needs": "three arms on a slope, a wheel of hooked teeth, and one catch that will not let it back",
}
RAIL, ARM, TOOTH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([0.62, 0.58, 0.53])                                               # the hub, on its slant, towards the one who pushes
U, V = W.tangent_pair(A)


def rd(f):
    return U * math.cos(f) + V * math.sin(f)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def arms(w):
    """Three arms leaning out from the hub like the legs of a stool, each a fat eight-sided tube with a pale grip."""
    for k in range(3):
        f = math.tau * k / 3 + 0.35
        g = W.unit(rd(f) * 0.86 + A * 0.52)
        a, b = W.tangent_pair(g)
        for i in range(10):
            c = g * (490 + 67 * i)
            grip = 4 <= i <= 7
            r = 74 if grip else 58
            for j in range(8):
                h = math.tau * j / 8
                d = a * math.cos(h) + b * math.sin(h)
                p = c + d * r
                if ok(p):
                    w.part = "arm"
                    w.plate(p, d, g, (r * 0.74, 16, 62), W.BLUE if i in (3, 8) else ARM)
        for j in range(5):
            h = math.tau * j / 5
            p = g * 1146 + (a * math.cos(h) + b * math.sin(h)) * 26
            if ok(p):
                w.part = "arm"
                w.plate(p, g, a * math.cos(h) + b * math.sin(h), (34, 16, 44), W.BLUE)
        for i in range(9):                                                   # the brace, from one arm round to the next
            h = f + math.tau / 3 * (i + 0.5) / 9
            p = W.unit(rd(h) * 0.86 + A * 0.42) * (560 - 50 * math.sin(math.pi * (i + 0.5) / 9))
            if ok(p):
                w.part = "collar"
                w.plate(p, p, np.cross(A, rd(h)), (96, 18, 96), W.BLUE if i % 3 == 1 else ARM)


def ratchet(w):
    """The wheel of hooked teeth behind, in two layers, and the catch riding on it with its spring."""
    c = -A * 520
    n = 24
    for k in range(n):
        f = math.tau * k / n
        for r in (170, 250, 330, 410, 490):
            if r == 330 and k % 4 == 0:
                continue
            p = c + rd(f) * r
            if ok(p):
                w.part = "wheel"
                w.plate(p, A, rd(f), (min(math.tau * r / n * 0.9, 118), 22, 72), W.BLUE if r == 490 else TOOTH)
        for i in range(4):                                                   # a tooth: a long slope up and a sheer drop
            h = f + math.tau / n * (i + 0.5) / 4
            tall = 30 + 27 * i
            p = c + rd(h) * (532 + tall / 2)
            if ok(p):
                w.part = "tooth"
                w.plate(p, np.cross(A, rd(h)), rd(h), (92, 30, tall), TOOTH)
    f = 0.9
    root = c + rd(f + 0.55) * 860
    tip = c + rd(f) * 640
    g = W.unit(tip - root)
    m = int(np.linalg.norm(tip - root) / 62)
    for i in range(m):
        t = (i + 0.5) / m
        p = root + (tip - root) * t
        for e in (-1, 1):
            q = p + np.cross(A, g) * e * (44 - 26 * t)
            if ok(q):
                w.part = "catch"
                w.plate(q, A, g, (60 - 34 * t, 60, 57), W.BLUE if i == m - 1 else ARM)
    coil = []
    e = root - g * 10
    for t in np.linspace(0, 1, 70):
        q = e + (rd(f + 0.95) * 960 + c - e) * t
        coil.append(q + (A * math.cos(t * 44) + g * math.sin(t * 44)) * 44)
    w.part = "spring"
    w.rod([p for p in coil if ok(p, 470, 1130)], 18, 18, 40, TOOTH)


def station(w):
    """The rails at both sides, the worn tiles, and the tickets that people let go of."""
    H = W.unit(np.cross(UP, A))                                              # across the way through
    F = np.cross(H, UP)
    for s in (-1, 1):
        for y in (-560, -330, -100, 130):
            pts = []
            for t in np.linspace(-1, 1, 30):
                pts.append(H * s * (760 + 120 * t * t) + F * 760 * t + UP * y)
            w.part = "rail"
            w.rod([p for p in pts if ok(p, 470, 1130)], 46, 34, 66, RAIL)
        for i in range(-3, 4):
            for k in range(11):
                t = i / 3.4
                p = H * s * (760 + 120 * t * t + 0) + F * 760 * t + UP * (-600 + 76 * k)
                if ok(p):
                    w.part = "post"
                    w.plate(p, H, UP, (40, 20, 70), W.BLUE if k == 10 else RAIL)
    rng = np.random.default_rng(SEED)
    for i in range(-10, 11):
        for j in range(-10, 11):
            p = H * i * 92 + F * j * 92 - UP * (680 + 0.00014 * (j * 92) ** 2)
            worn = abs(i) < 2
            if ok(p, 640):
                w.part = "tile"
                w.plate(p - UP * (12 if worn else 0), UP, F, (85, 13, 85), W.BLUE if (i + j) % 2 else RAIL)
    for k in range(46):
        p = H * rng.uniform(-520, 520) + F * rng.uniform(-760, 760) - UP * rng.uniform(520, 640)
        if ok(p, 560):
            w.part = "ticket"
            w.plate(p, UP + rng.normal(size=3) * 0.8, W.unit(rng.normal(size=3)), (34, 9, 62), TOOTH)


def build(w):
    arms(w)
    ratchet(w)
    station(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "arm", "catch", "tooth", "wheel", "spring", "collar", "rail", "post", "tile", "ticket")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(A * 1080 + UP * -300, [0, 0, 0], 114),
    "push": eye(W.unit(A * [1, 0, 1]) * 1080 + UP * -180, [0, 40, 0], 110),
    "ratchet": eye(-A * 1060 + U * 330, [0, 0, 0], 112),
    "side": eye(W.unit(np.cross(A, UP)) * 660 + A * 760, -A * 100 + UP * 40, 106),
}
PARTS = {"nucleus": "Shattered", "membrane": "CityLights", "cytoplasm": ("Dust", "layers"), "sky": "Window"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Raccoon", "Charge", 3), ("Hedgehog", "Mass", 2), ("Starling", "Space", 4), ("Hare", "Time", 3))]
HIVES = []
