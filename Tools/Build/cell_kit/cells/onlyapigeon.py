"""It has got forty thousand letters, and they are all in its tail.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlyapigeon"
SEED = 2919
NAME = "There Are Forty Thousand Letters in Its Tail"
DESCRIPTION = "There were soldiers all the way round, and nobody could get in, and nobody could get out, and there was nothing to eat but the elephants. They could get letters out. They put them in a balloon and let go. But you can not steer a balloon, so nothing could come back in, and nobody knew if their mum was all right. And then they thought, the pigeons live here. So they put the pigeons in the balloon as well. And there was a man who could make a photograph so small that you could not see that it was one. So people wrote their letters, and they stuck them all up on a wall, as big as a door, and he took a picture of the wall, and it came out as big as a stamp. And they rolled up the stamps, and they put them in a bit of goose feather, and they tied it on her tail. She does not know. She thinks that she is only going home. There was snow, and there were hawks, they had sent for hawks specially. Three hundred of them set off, and only about sixty got in. And when one did they rang a bell. They put it in a magic lantern, and it came up as big as the wall again, and there was a row of ladies who wrote it all down, and somebody ran round with them. Dear Henri, it says. We are all quite well. The cat has had kittens."
SUBJECT = "Pigeon post of the Siege of Paris 1870 to 1871, Rene Dagron microfilm, balloon mail, collodion pellicle, carrier pigeon"
ORIGIN = {
    "maker": "a man who could make a photograph so small that you could not see that it was one",
    "today": "she thinks that she is only going home",
    "needs": "somebody to ring the bell",
}
GREY, FILM, PINK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def body(q):
    return q * np.array([690.0, 545.0, 520.0]) * (1 - 0.10 * q[0])


def feather(w, a, d, n, long, wide, dom, part, tip=None):
    """One feather, from the end that is in."""
    k = max(2, round(long / 62))
    for m in range(k):
        t = (m + 0.5) / k
        p = a + d * long * t
        if fits(p, 460, 1168):
            w.part = part
            w.plate(p, n, d, (wide * (1 - 0.45 * t ** 3), 10, long / k * 0.92), tip if tip is not None and m == k - 1 else dom)


def build(w):
    for i, q in enumerate(W.fibonacci(880)):                                 # she is quite warm
        p = body(q)
        n = q / np.array([690.0, 545.0, 520.0])
        if q[2] < -0.55 and (q[0] / 0.72) ** 2 + ((q[1] + 0.02) / 0.66) ** 2 < 1:
            continue
        if fits(p, 470, 1160):
            neck = q[0] < -0.62 and q[1] > 0.05
            w.part = "body"
            w.plate(p, n, np.cross(n, UP) if abs(q[1]) < 0.97 else X, (54, 14, 54), PINK if neck and i % 2 else GREY if q[1] > 0.64 and i % 3 == 0 or q[0] > 0.90 else W.BLUE)
    h = np.array([-800.0, 545.0, -60.0])                                     # a head, that is looking where it is going
    for m in range(7):
        t = m / 6
        c = np.array([-560 - 215 * t, 330 + 150 * t, -30 - 25.0 * t])
        r = 190 - 78 * t
        d = W.unit(np.array([-0.8, 0.6, 0]))
        a, b = W.tangent_pair(d)
        n = round(math.tau * r / 50)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = a * math.cos(g) + b * math.sin(g)
            p = c + o * r
            if fits(p, 560, 1168):
                w.part = "neck"
                w.plate(p, o, d, (math.tau * r / n * 0.9, 12, 42), PINK if m in (1, 2, 4) else W.BLUE)
    for q in W.fibonacci(90):
        p = h + q * 116
        if fits(p, 440, 1168):
            w.part = "head"
            w.plate(p, q, W.tangent_pair(q)[0], (42, 12, 42), GREY if q[1] > 0.1 else W.BLUE)
    for e in (-1, 1):
        c = h + W.unit(np.array([-0.35, 0.18, e])) * 126
        n = W.unit(c - h)
        a, b = W.tangent_pair(n)
        for i in range(10):
            g = math.tau * i / 10
            w.part = "eye"
            w.plate(c + (a * math.cos(g) + b * math.sin(g)) * 31, n, -a * math.sin(g) + b * math.cos(g), (13, 13, 17), PINK)
        w.plate(c + n * 5, n, a, (28, 13, 28), W.BLUE)
    for m in range(4):
        w.part = "beak"
        w.plate(h + np.array([-132 - 25.0 * m, -22 - 7.0 * m, 0]), UP, X, (42 - 8 * m, 28 - 5 * m, 23), PINK if m else W.BLUE)
    for e in (-1, 1):                                                        # the wings are up
        root = np.array([-130.0, 420.0, 330.0 * e + (0 if e > 0 else 0)])
        out = W.unit(np.array([0.05, 0.62, 0.78 * e]))
        for k in range(15):
            t = k / 14
            a = root + X * (40 + 40 * t) * 0 + out * (30 + 300 * t) + X * (-120 * math.sin(math.pi * t * 0.8))
            d = W.unit(np.array([1.0 - 0.75 * t, 0.10 + 0.75 * t, 0.45 * e * t]))
            n = W.unit(np.cross(d, out) * e)
            long = 330 + 130 * math.sin(math.pi * t)
            feather(w, a, d, n, long, 44, GREY if k % 5 == 0 else W.BLUE, "wing", GREY)
            feather(w, a - n * 24, d, n, long * 0.45, 44, GREY if k % 2 else W.BLUE, "small feathers")
    for k in range(-5, 6):                                                   # and this is the tail
        d = W.unit(np.array([1.0, -0.10, 0.17 * k]))
        a = np.array([660.0, 60.0 - 2.0 * k * k, 17.0 * k])
        feather(w, a, d, W.unit(UP + X * 0.1), 440, 56, GREY if k % 2 else W.BLUE, "tail", GREY)
    q0 = np.array([700.0, -30.0, -110.0])                                    # a bit of goose feather, tied on
    for m in range(6):
        for i in range(7):
            g = math.tau * i / 7
            o = np.array([0, math.cos(g), math.sin(g)])
            w.part = "quill"
            w.plate(q0 + X * 38 * m + o * 33, o, X, (26, 9, 35), PINK if m in (1, 4) else W.BLUE)
    def roll(t):
        """Where the film goes. It comes out of the feather, and round under her, and there is a great deal of it."""
        g = 0.25 - 5.0 * t
        r = 800 + 60 * math.sin(3 * t)
        return np.array([r * math.cos(g) * 1.0 + 60, -60 - 640 * math.sin(math.pi * min(1, t * 1.25) / 2) + 80 * math.sin(6 * t), r * math.sin(g) * 0.72])
    n = 74
    for m in range(n):
        t = (m + 0.5) / n
        p, q = roll(t), roll(t + 0.004)
        d = W.unit(q - p)
        out = W.unit(np.array([p[0], 0, p[2]]))
        face = W.unit(out * 0.9 + UP * -0.35)
        up = np.cross(face, d)
        up = up if up[1] > 0 else -up
        if not fits(p, 520, 1100):
            continue
        for e in (-1, 1):
            w.part = "film"
            w.plate(p + up * 74 * e, face, d, (13, 11, 46), FILM)
        for k in range(4):                                                   # you can't read it. You have got to have a magic lantern
            if (m * 3 + k * 5) % 7:
                w.plate(p + up * (-42 + 28 * k), face, d, (13, 7, 33 if (m + k) % 3 else 19), FILM if m % 6 == 0 else W.BLUE)
    for e in (-1, 1):                                                        # her feet are tucked up
        a = np.array([190.0, -545.0, 90.0 * e])
        for k in (-1, 0, 1):
            for m in range(3):
                w.part = "foot"
                w.plate(a + np.array([70 + 34.0 * m, -26 + 4 * m, 30.0 * k * (m + 1) / 3]), UP, X + Z * 0.3 * k, (15, 14, 32), PINK)
        w.plate(a + np.array([30.0, -20, 0]), UP, X, (22, 22, 40), PINK)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "beak", "quill", "film", "head", "foot", "neck", "body", "tail", "wing", "small feathers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1175], [0, 0, 0], 122),
    "head": eye([-1060, 420, -500], [-640, 420, 0], 100),
    "tail": eye([840, -260, -800], [700, -60, 0], 100),
    "under": eye([-200, -900, -760], [0, -200, 0], 108),
}
PARTS = {"nucleus": "Pillarbox", "membrane": "Bookstacks", "cytoplasm": ("Scriptorium", "streams"), "sky": "Hewasageneral"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
