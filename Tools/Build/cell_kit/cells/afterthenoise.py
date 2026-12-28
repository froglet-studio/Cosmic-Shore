"""It is not the whip that makes the noise, it is the end of the whip going past itself.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "afterthenoise"
SEED = 2755
NAME = "He Has Heard It Before and He Is Not Impressed"
DESCRIPTION = "You move your hand about as fast as you would to post a letter. A bend sets off down it. The further it goes, the thinner the whip is, and there is less and less to carry the same amount of hurry, so it goes faster, and faster again. By the last inch it is going faster than its own noise. The air has not been told and cannot get out of the way. So there it is, a bang, and nothing hit anything. It was the first thing that anybody made that ever went as fast as that. The lion is sitting on his tub. He thinks that you should take up something quieter."
SUBJECT = "The crack of a whip, a loop running down a tapering whip till the tip goes faster than sound, and a lion."
ORIGIN = {
    "maker": "somebody in a red coat, who has gone in for tea",
    "today": "the noise has got as far as the third row",
    "needs": "a lion who does not mind",
}
LION, COAT, WHIP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def thong(t):
    """Where the whip is: up from the hand, round, and over in a loop at the end of it."""
    f = -2.15 - 5.5 * t
    r = 790 - 90 * math.sin(math.pi * t)
    y = -470 + 900 * t + 120 * math.sin(math.tau * t)
    if t > 0.90:
        s = (t - 0.90) / 0.10
        c = thong(0.90)
        d = W.unit(thong(0.90) - thong(0.895))
        up = W.unit(np.cross(np.cross(d, UP), d))
        g = math.pi * 1.25 * s
        return c + d * 150 * math.sin(g) + up * 105 * (1 - math.cos(g))
    return np.array([math.cos(f) * r, y, math.sin(f) * r])


def whip(w):
    """Three strands, plaited, and thinner all the way along."""
    n = 330
    for s in range(3):
        last = None
        for k in range(n):
            t = k / n
            c = thong(t)
            u = W.unit(thong(min(1, t + 0.002)) - thong(max(0, t - 0.002)))
            a, b = W.tangent_pair(u)
            fat = 38 * (1 - t) ** 0.8 + 6
            g = k * 0.22 + s * math.tau / 3
            p = c + a * fat * math.sin(g) + b * fat * 0.62 * math.sin(2 * g)
            if last is not None and fits(p, 455, 1150):
                q = p - last
                w.part = "whip"
                w.plate((p + last) / 2, W.unit((p + last) / 2 - c + 0.001 * a), q, (fat * 0.80, max(8, fat * 0.42), np.linalg.norm(q) - 1.5), WHIP if s else (W.BLUE if k % 4 else WHIP))
            last = p


def crack(w):
    """The noise, going out: rings, each wider than the one before it."""
    tip = thong(1.0)
    d = W.unit(thong(1.0) - thong(0.985))
    a, b = W.tangent_pair(d)
    for m in range(6):
        r = 60 + 74.0 * m
        c = tip - d * (46 * m - 20)
        n = int(math.tau * r / 44)
        for i in range(n):
            g = math.tau * i / n
            o = a * math.cos(g) + b * math.sin(g)
            p = c + o * r
            if fits(p, 470, 1150) and np.linalg.norm(p - thong(0.9)) > 60:
                w.part = "crack"
                w.plate(p, W.unit(o + 0.62 * d), np.cross(d, o), (38 - 3 * m, 9, math.tau * r / n - 7), W.BLUE if m % 2 else WHIP)
    for q in W.fibonacci(26):
        for k in range(2):
            w.part = "bang"
            p = tip + q * (40 + 40 * k)
            if fits(p, 455, 1150):
                w.plate(p, W.tangent_pair(q)[0], q, (15 - 5 * k, 9, 34), WHIP)


def hand(w):
    """The glove, and the sleeve with the gold buttons, and the handle."""
    h = thong(0.0)
    d = W.unit(thong(0.01) - h)
    a, b = W.tangent_pair(d)
    for k in range(8):
        for i in range(8):
            g = math.tau * i / 8
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "handle"
            w.plate(h - d * (20 + 36 * k) + o * 30, o, d, (22, 12, 33), W.BLUE if k % 3 else WHIP)
    c = h - d * 140
    out = W.unit(np.array([-0.35, -1.0, -0.35]))
    for k in range(4):
        w.part = "glove"
        T.ball(w, c + d * (46 - 34 * k) + b * 26 + out * 30, 29, d, lambda o: W.BLUE, 20, 11)
    for k in range(7):
        r = 78 + 7 * k
        m = c + out * (96 + 45 * k)
        s, t = W.tangent_pair(out)
        for i in range(14):
            g = math.tau * i / 14
            o = s * math.cos(g) + t * math.sin(g)
            if fits(m + o * r, 470, 1160):
                w.part = "sleeve"
                w.plate(m + o * r, o, out, (math.tau * r / 14 - 4, 14, 42), W.BLUE if k == 0 else WHIP if k == 2 and i % 3 == 0 else COAT)


def lion(w):
    """The lion, on his tub. He is not looking."""
    base = np.array([260.0, -900.0, -480.0])
    for m in range(6):
        r = 262 - 13 * m
        for i in range(26):
            g = math.tau * i / 26
            o = np.array([math.cos(g), 0, math.sin(g)])
            if fits(base + o * r + UP * 45 * m, far=1165):
                w.part = "tub"
                w.plate(base + o * r + UP * 45 * m, W.unit(o + 0.3 * UP), UP, (math.tau * r / 26 - 4, 14, 43), WHIP if m == 5 else COAT if (i // 2) % 2 else W.BLUE)
    for m in range(4):
        r = 28 + 52 * m
        n = max(6, int(math.tau * r / 52))
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "tub"
            w.plate(base + o * r + UP * 254, UP, o, (math.tau * r / n - 4, 13, 48), W.BLUE)
    c = base + UP * 268
    f = W.unit([0.45, 0.0, -1.0])                                            # which way he is facing
    s = np.cross(UP, f)
    w.part = "lion"
    T.limb(w, [c - f * 70 + UP * 58, c + f * 10 + UP * 170, c + f * 28 + UP * 235], 78, LION, 31)
    for e in (-1, 1):
        w.part = "lion"
        T.limb(w, [c + f * 40 + s * 46 * e + UP * 180, c + f * 88 + s * 50 * e + UP * 20], 25, LION, 27)
        w.part = "paw"
        T.ball(w, c + f * 104 + s * 50 * e + UP * 22, 30, UP, lambda o: LION, 19, 11)
        w.part = "lion"
        T.ball(w, c - f * 30 + s * 84 * e + UP * 52, 55, UP, lambda o: LION, 27, 11)
    h = c + f * 66 + UP * 345
    look = W.unit(f + 0.22 * UP + 0.1 * s)
    p, q = s, np.cross(look, s)
    q = q if q[1] > 0 else -q
    w.part = "head"
    T.ball(w, h, 82, look, lambda o: LION, 29, 12)
    w.part = "head"
    T.ball(w, h + look * 74 - q * 26, 42, look, lambda o: W.BLUE, 21, 11)
    w.part = "nose"
    w.plate(h + look * 122 - q * 8, look, p, (24, 13, 42), COAT)
    for e in (-1, 1):
        w.part = "nose"
        w.plate(h + look * 88 + p * 32 * e + q * 24, look, p, (9, 14, 36), COAT)   # eyes shut
        w.part = "ear"
        w.plate(h + p * 66 * e + q * 82 + look * 20, look, q, (42, 14, 42), LION)
    for m in range(3):                                                       # his mane
        r = 104 + 34 * m
        n = 22 + 5 * m
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = p * math.cos(g) + q * math.sin(g)
            w.part = "mane"
            w.plate(h - look * (4 + 26 * m) + o * r, W.unit(look + 0.45 * o), o, (math.tau * r / n - 6, 14, 66), COAT if m % 2 == 0 else W.BLUE)
    last = None
    for k in range(17):
        t = k / 16
        z = c - f * 140 + s * (60 + 230 * t) + UP * (30 - 150 * t + 190 * t * t) - f * 40 * math.sin(3 * t)
        if last is not None and fits(z, 470, 1150):
            w.part = "tail"
            w.plate((z + last) / 2, UP, z - last, (20, 18, np.linalg.norm(z - last) - 2), LION)
        last = z
    if fits(last, 470, 1120):
        w.part = "tail"
        T.ball(w, last, 34, UP, lambda o: COAT, 21, 11)


def ring_(w):
    """The edge of the ring, all round, with sawdust in it."""
    for m, (r, y) in enumerate(((560, -962), (640, -930))):
        n = int(math.tau * r / 66)
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "ring"
            w.plate(o * r + UP * y, UP if m else -o, np.cross(UP, o), (76, 15, math.tau * r / n - 5), COAT if (i // 3) % 2 else W.BLUE)


def build(w):
    lion(w)
    hand(w)
    whip(w)
    crack(w)
    ring_(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nose", "ear", "head", "mane", "paw", "lion", "tail", "tub", "glove", "handle", "sleeve", "whip", "bang", "crack", "ring")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 200, -1160], [0, -60, 0], 114),
    "lion": eye([520, -260, -1120], [280, -480, -440], 84),
    "crack": eye([-560, 720, -780], [0, 380, 0], 104),
    "hand": eye([-900, -200, -760], [-300, -400, -300], 100),
}
PARTS = {"nucleus": "Youarefeelingsleepy", "membrane": "Rigging", "cytoplasm": ("Fireworks", "layers"), "sky": "Phonographs"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
