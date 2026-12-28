"""Everybody down here has been given a parasol, or they will have been by Thursday.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "giventhemparasols"
SEED = 2778
NAME = "He Said That He Would Not Need a Hat"
DESCRIPTION = "It was only for an hour, and there was a breeze. Under the top of his shoulder there is a town where everybody lives in one room, and everybody has got one thing in it that must not be got at, with everything written down in it. Something came in through the roof and began to break the writing. So the one with all the arms has started making parasols. It doesn't keep them. It hands them along, and everybody puts theirs up over the thing that must not be got at, on the sunny side. It takes about three days. That is what a tan is, it is a great many very small umbrellas. The ones at the front did not get theirs in time, and they have gone red, and they have asked to be let go of."
SUBJECT = "Sunburn, a melanocyte handing melanin to skin cells which hold it like parasols over the nucleus, tanning, ultraviolet light, epidermis."
ORIGIN = {
    "maker": "somebody underneath with a great many arms",
    "today": "it is sore, and he will not say so",
    "needs": "a hat, and to be told that you did say",
}
SHADE, SORE, SUN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def place(f, y):
    """The town is on the inside of a bowl, and up is toward you."""
    return None


def town(w):
    """Everybody in one room each, with the one thing in it, and a parasol over that."""
    pts = []
    for i, d in enumerate(W.fibonacci(150)):
        if d[1] > 0.02 or (d[2] < -0.42 and d[1] > -0.62):
            continue
        pts.append(d)
    for i, d in enumerate(pts):
        c = d * 960
        n = -d
        a, b = W.tangent_pair(n)
        a = W.unit(UP - n * (UP @ n)) if abs(n[1]) < 0.97 else a
        b = np.cross(n, a)
        sore = d[2] < -0.12 and d[0] > -0.10
        r = 104 if not sore else 116
        for k in range(6):                                                   # the room: six walls and a floor
            g = math.tau * (k + 0.5) / 6
            o = a * math.cos(g) + b * math.sin(g)
            u = np.cross(n, o)
            for m in range(2):
                w.part = "room"
                w.plate(c + o * r * 0.90 + n * (10 + 50 * m), W.unit(o + (0.25 * n if sore and m else 0 * n)), n, (r * 1.02, 13, 47), SORE if sore else W.BLUE)
            w.part = "floor"
            w.plate(c + o * r * 0.46 - n * 20, n, o, (r * 0.52, 12, r * 0.72), SORE if sore and k % 2 else W.BLUE)
        heart = c + n * 44
        for q in W.fibonacci(24):                                            # the thing that must not be got at
            w.part = "heart"
            w.plate(heart + q * 40, q, W.tangent_pair(q)[0], (25, 12, 25), SUN if i % 2 or not sore else W.BLUE)
        if sore and i % 3:
            continue
        up = W.unit(n + 0.9 * UP) if not sore else W.unit(n + 0.3 * UP)
        s, t = W.tangent_pair(up)
        top = heart + up * 104
        for k in range(3):
            w.part = "stick"
            w.plate(heart + up * (50 + 22 * k), s, up, (9, 9, 20), W.BLUE)
        for k in range(8):                                                   # up it goes
            g = math.tau * k / 8
            o = s * math.cos(g) + t * math.sin(g)
            for m in range(2):
                rr = 26 + 42 * m
                w.part = "shade"
                w.plate(top + o * rr - up * (5 + 15 * m * m + 6 * m), W.unit(up + (0.25 + 0.42 * m) * o), o, (0.72 * rr + 7, 11, 42), SHADE if k % 2 or m == 0 else W.BLUE)


def maker(w):
    """The one with all the arms, making them as fast as it can."""
    c = np.array([-560.0, -330.0, -640.0]) * 0.86
    n = -W.unit(c)
    for q in W.fibonacci(90):
        w.part = "maker"
        w.plate(c + q * 104, q, W.tangent_pair(q)[0], (36, 13, 36), SHADE if q @ W.unit([0.1, 0.3, -1.0]) < 0.72 else W.BLUE)
    f = W.unit([0.1, 0.3, -1.0])
    s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + f * 108 + s * 34 * e + UP * 16, f, UP, (26, 12, 34), W.BLUE)
        w.plate(c + f * 120 + s * 30 * e + UP * 13, f, UP, (13, 10, 18), SORE)
    for i in range(8):
        g = math.tau * i / 8 + 0.2
        o = W.unit(s * math.cos(g) + UP * math.sin(g) + 0.25 * f * math.sin(2 * g))
        pts = [c + o * 96, c + o * 190 + UP * 34, c + o * 262 + UP * (74 + 20 * (i % 3)) - f * 24]
        if not all(fits(p, 470, 1140) for p in pts):
            continue
        w.part = "arm"
        T.limb(w, pts, 23, SHADE, 26, lambda t: 1 - 0.5 * t)
        top = pts[-1] + UP * 74
        for k in range(2):
            w.part = "stick"
            w.plate(pts[-1] + UP * (22 + 24 * k), s, UP, (9, 9, 22), W.BLUE)
        for k in range(8):
            q = math.tau * k / 8
            u = s * math.cos(q) + np.cross(UP, s) * math.sin(q)
            if fits(top + u * 34, 450, 1160):
                w.part = "shade"
                w.plate(top + u * 34, W.unit(UP + 0.5 * u), u, (27, 11, 58), SHADE if k % 2 else W.BLUE)


def rays(w):
    """What comes in through the roof."""
    for i in range(15):
        x = -840 + 120 * i
        z = -240 + 250 * math.sin(2.1 * i)
        top = np.array([x * 0.72 - 150, 1000 - 0.35 * abs(x), z])
        last = None
        n = 34
        for k in range(n + 1):
            t = k / n
            p = top + np.array([330 * t, -820 * t, 0]) + np.array([1.0, 0.4, 0]) * 25 * (1 if k % 4 in (1, 2) else -1)
            if last is not None and fits(p, 470, 1160) and fits(last, 470, 1160):
                w.part = "ray"
                w.plate((p + last) / 2, [0, 0, 1], p - last, (18, 14, np.linalg.norm(p - last) - 2), SUN)
            last = p


def roof(w):
    """The dead ones on the top, flat as slates, and coming off at the front."""
    rng = np.random.default_rng(8)
    for i, d in enumerate(W.fibonacci(420)):
        if d[1] < 0.80:
            continue
        q = W.unit(d + 0.22 * rng.normal(size=3))
        w.part = "roof"
        w.plate(d * (1100 + 20 * (i % 3)), q, W.tangent_pair(q)[0], (92, 11, 92), SORE if d[2] < -0.1 and i % 2 else W.BLUE)


def build(w):
    maker(w)
    town(w)
    rays(w)
    roof(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "maker", "arm", "shade", "stick", "heart", "ray", "room", "floor", "roof")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([40, 330, -1120], [0, -160, 0], 114),
    "maker": eye([-300, 40, -1080], [-470, -240, -480], 84),
    "town": eye([200, 360, -500], [-120, -620, 420], 104),
    "sore": eye([-420, 260, -720], [560, -460, -300], 98),
}
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Lace", "cytoplasm": ("Snowflake", "layers"), "sky": "Parasol"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
