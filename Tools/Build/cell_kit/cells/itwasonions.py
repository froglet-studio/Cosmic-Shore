"""A lid, with a gutter and a tap and a windscreen wiper, and somebody has just thought of something sad.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonions"
SEED = 2736
NAME = "It Is Only Onions"
DESCRIPTION = "It has three coats. The bottom one is slime, to make it stick. Then there is water, with salt in, and on the top there is a very thin skin of oil, so that it does not dry. Every four seconds the lid comes down and does all three again, from the outside corner to the inside, where there is a drain, and the drain goes down your nose, which is why that runs as well. There is one kind for grit and one for onions. And there is another kind, which has got something in it to make you feel better, and nobody else has that one."
SUBJECT = "An eye crying, eyelid, lashes, tear gland and tear film, tears draining into the nose, and an onion being cut."
ORIGIN = {
    "maker": "a tap that turns itself on",
    "today": "soup, probably",
    "needs": "somebody to come in and say what is the matter",
}
WATER, LID, ONION = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def sph(a, e, r):
    """a: round to the right of straight ahead. e: up."""
    return np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)]) * r


def edge(a, top):
    """Where the lid stops: an almond, with a corner at each side."""
    x = max(0.0, 1 - (a / 1.12) ** 2)
    return 0.40 * x ** 0.8 if top else -0.55 * x ** 0.8


def ball(w):
    for i, q in enumerate(W.fibonacci(430)):
        a, e = math.atan2(q[0], -q[2]), math.asin(q[1])
        if q[2] < -0.80:                                                     # the window at the front
            continue
        w.part = "white"
        vein = math.sin(9 * a + 5 * math.sin(4 * e)) > 0.93 and q[2] < 0.3
        w.plate(q * 452, q, W.tangent_pair(q)[0], (60, 12, 60), LID if vein else W.BLUE)


def lids(w):
    """The two lids, and on the edge of each a row of lashes."""
    for top in (True, False):
        for m in range(9 if top else 5):
            for i in range(-13, 14):
                a = 1.30 * i / 13.5
                e0 = edge(a, top)
                e = e0 + (0.055 + 0.108 * m) * (1 if top else -1)
                if abs(e) > 1.45:
                    continue
                r = 556 + 26 * math.sin(min(1, m / 3) * math.pi / 2)
                p = sph(a, e, r)
                q = W.unit(p)
                w.part = "lid"
                fold = m in (0, 5)
                w.plate(p, q, W.unit(np.cross(q, W.unit(np.cross(UP, q)))), (62 * max(0.35, math.cos(e)), 22 if fold else 12, 56), W.BLUE if fold else LID)
        for i in range(-12, 13):
            a = 1.08 * i / 12.5
            e = edge(a, top)
            s = 1 if top else -1
            for k in range(6 if top else 3):
                t = k / 5
                p = sph(a * (1 + 0.10 * k), e + s * (0.018 + 0.030 * k * k * 0.42) - s * 0.05 * math.sin(math.pi * t), 612 + 44 * k * (1 if top else 0.8))
                g = sph(a * (1 + 0.10 * (k + 0.2)), e + s * (0.018 + 0.030 * (k + 0.2) ** 2 * 0.42) - s * 0.05 * math.sin(math.pi * (t + 0.04)), 612 + 44 * (k + 0.2) * (1 if top else 0.8))
                w.part = "lash"
                w.plate(p, W.tangent_pair(W.unit(g - p))[0], W.unit(g - p), (15 - 1.8 * k, 15 - 1.8 * k, 44), W.BLUE)


def tap(w):
    """The tap, up over the outside corner, and the drain at the inside one, which goes down your nose."""
    c = np.array([560.0, 640.0, -120.0])
    for i in range(24):
        q = W.fibonacci(24)[i]
        for o in W.fibonacci(12):
            w.part = "tap"
            w.plate(c + q * 122 + o * 30, o, W.tangent_pair(o)[0], (24, 12, 24), WATER)
    for k in range(5):
        a0 = np.array([470.0 - 60 * k, 540.0, -190.0 - 40 * k])
        a1 = sph(0.86 - 0.20 * k, 0.86, 640)
        for i in range(4):
            p = a0 + (a1 - a0) * (i + 0.5) / 4
            if fits(p, 600):
                w.part = "pipe"
                w.plate(p, W.tangent_pair(W.unit(a1 - a0))[0], W.unit(a1 - a0), (14, 14, np.linalg.norm(a1 - a0) / 4 - 5), WATER)
    T.limb(w, [np.array([-600.0, 20, -270]), np.array([-690.0, -60, -300]), np.array([-700.0, -260, -330]), np.array([-640.0, -480, -400]), np.array([-560.0, -640, -470])], 46, W.BLUE, 34)
    for i in range(6):                                                       # a handkerchief
        for j in range(6):
            p = np.array([-690.0 + 52 * i, -735 + 18 * math.sin(1.1 * i + 0.7 * j), -640.0 + 52 * j])
            if fits(p, far=1130):
                w.part = "hanky"
                w.plate(p, W.unit([0.3 * math.cos(1.1 * i), 1, 0.2 * math.cos(0.7 * j)]), [0, 0, 1], (48, 10, 48), WATER if i in (0, 5) or j in (0, 5) else W.BLUE)


def drop(w, c, r, dom=None):
    c = np.asarray(c, float)
    for q in W.fibonacci(int(r * r / 85)):
        long = 1 + 0.9 * max(0, q[1]) ** 3
        thin = 1 - 0.35 * max(0, q[1]) ** 2
        p = c + np.array([q[0] * thin, q[1] * long, q[2] * thin]) * r
        if fits(p, 440, 1140):
            w.part = "tear"
            w.plate(p, W.unit([q[0], q[1] * 0.7, q[2]]), W.tangent_pair(q)[0], (29, 10, 29), WATER)


def onion(w):
    """One half of the onion, on a board, and the knife."""
    c = np.array([90.0, -800.0, -500.0])
    n = W.unit([0.0, 0.72, -0.70])
    u = np.array([1.0, 0, 0])
    v = np.cross(n, u)
    for m in range(8):
        r = 18 + 25 * m
        k = max(6, int(math.tau * r / 30))
        for i in range(k):
            f = math.tau * i / k
            o = u * math.cos(f) + v * math.sin(f)
            w.part = "onion"
            w.plate(c + o * r * (1 + 0.16 * max(0, -math.sin(f)) ** 4), o, np.cross(n, o), (30, 12, math.tau * r / k - 4), ONION if m % 2 else W.BLUE)
    for q in W.fibonacci(120):
        if q @ n < -0.12:
            p = c + q * 205 - n * 14
            if fits(p, far=1140):
                w.part = "onion"
                w.plate(p, q, W.tangent_pair(q)[0], (38, 13, 38), ONION)
    for i in range(8):
        w.part = "knife"
        w.plate(np.array([370.0 + 5 * i, -640.0 + 0 * i, -760.0 + 44 * i]), [1, 0, 0], [0, 0, 1], (74 - (30 if i == 0 else 0), 9, 41) if i < 6 else (36, 26, 41), W.BLUE if i < 6 else LID)
    for k in range(4):                                                       # and what comes up off it
        for i in range(13):
            t = i / 12
            p = np.array([-60.0 + 100 * k + 50 * math.sin(5 * t + k), -590 + 430 * t, -640.0 - 30 * math.sin(4 * t + 2 * k)])
            if fits(p, 610):
                w.part = "sting"
                w.plate(p, [0, 0, -1], W.unit([0.6 * math.cos(5 * t + k), 1, 0]), (15, 12, 33), ONION)


def build(w):
    onion(w)
    drop(w, [470, -330, -560], 74)
    drop(w, [400, -80, -640], 52)
    drop(w, [560, -640, -430], 96)
    tap(w)
    ball(w)
    lids(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "knife", "onion", "sting", "tear", "hanky", "tap", "pipe", "lash", "lid", "white")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1140], [0, 0, 0], 110),
    "lash": eye([640, 200, -860], [80, 60, -300], 104),
    "onion": eye([-160, -430, -1050], [120, -780, -480], 92),
    "drain": eye([-960, 60, -640], [-300, -160, -200], 104),
}
PARTS = {"nucleus": "Iris", "membrane": "Snails", "cytoplasm": ("Rain", "layers"), "sky": "Doyoumind"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
