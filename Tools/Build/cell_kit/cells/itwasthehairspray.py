"""There is a hole in it, and it was us, and it was the hair spray.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasthehairspray"
SEED = 2856
NAME = "We Stopped, and It Is Getting Better"
DESCRIPTION = "There is something right up at the top, over everything, and it is as thin as two pennies. It is all that there is between you and getting burnt. There were three men in a hut on the ice who measured it every year, with a thing that had a quilt round it to keep it warm, and every year there was less. They thought it was broken. They sent for another one. And that one said so too. There was a hole in it as big as a continent. It was the stuff in fridges, and in hair spray. It was very safe, you could breathe it, you could put it on a baby, and it went up and up and it took fifty years about it, and one bit of it would eat a hundred thousand bits of the sky. So this is the part that nobody ever tells you. They all sat down at a table, every single country that there is. And they signed it. And they stopped. And it is mending. It comes and goes a bit, but it will be shut by the time that you are old. We did do one."
SUBJECT = "The ozone hole over Antarctica, chlorofluorocarbons CFCs, Farman Gardiner Shanklin, Halley Bay, Dobson spectrophotometer, Montreal Protocol, ultraviolet, chlorine catalysis"
ORIGIN = {
    "maker": "a great many fridges, and three men in a hut",
    "today": "every single one of them is signing",
    "needs": "until about when you are old",
}
SKY, PAPER, SPRAY = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

HOLE = W.unit(np.array([0.10, 0.10, -1.0]))      # where it has got thin
A, B = W.tangent_pair(HOLE)


def build(w):
    n = 900
    for i, q in enumerate(W.fibonacci(n)):                                   # the top of the sky. It goes about in threes
        if q[1] < -0.52:
            continue
        g = math.acos(max(-1.0, min(1.0, q @ HOLE)))
        a = math.atan2(q @ B, q @ A)
        lip = 0.66 + 0.07 * math.sin(3 * a) + 0.04 * math.sin(7 * a + 1)
        if g < lip:
            continue
        near = g < lip + 0.16
        t, s = W.tangent_pair(q)
        b = i * 2.4
        x, y = t * math.cos(b) + s * math.sin(b), s * math.cos(b) - t * math.sin(b)
        r = 860 + 34 * math.sin(i * 1.7)
        w.part = "edge" if near else "sky"
        for m, (u, v) in enumerate(((0, 15), (-29, -14), (29, -14))):
            if near and m == i % 3:
                continue                                                     # one of these has been eaten
            w.plate(q * r + x * u + y * v, q, y, (27, 13, 27), SPRAY if near and m == (i + 1) % 3 else SKY if (m == 0 or near) else W.BLUE)
    for i in range(30):                                                      # what did it, on its way up
        a = i * W.GOLDEN
        g = 0.60 * math.sqrt((i + 0.5) / 30)
        q = HOLE * math.cos(g) + (A * math.cos(a) + B * math.sin(a)) * math.sin(g)
        r = 640 + 330 * ((i * 0.7549) % 1)
        for k in W.fibonacci(8):
            w.part = "bit"
            w.plate(q * r + k * 17, k, W.tangent_pair(k)[0], (16, 9, 16), SPRAY)
    low = -640.0                                                             # one table, and every country that there is
    for i in range(72):
        g = math.tau * i / 72
        o = np.array([math.cos(g), 0, math.sin(g)])
        for r in (590, 655):
            w.part = "table"
            w.plate(o * r + UP * (low + 104), UP, o, (math.tau * r / 72 * 0.94, 15, 61), PAPER if i % 6 == 0 else W.BLUE)
        if i % 3 == 0:
            w.part = "page"
            w.plate(o * 640 + UP * (low + 128), UP, o, (34, 11, 44), PAPER if i % 2 else SKY)
    for i in range(24):
        g = math.tau * (i + 0.5) / 24
        o = np.array([math.cos(g), 0, math.sin(g)])
        dom = (PAPER, SKY, SPRAY, PAPER)[i % 4]
        man(w, o * 780 + UP * (low - 22 - 20 * (i % 2)), UP, -o, dom, (1.05, 1.15, 0.98)[i % 3], ((0.9, -0.05), (0.7, -0.2)), hat=(None, SPRAY, None, SKY, PAPER)[i % 5], part="man")
    c = np.array([60.0, -905.0, -420.0])                                     # the hut, on the ice, underneath it
    for x in range(-2, 3):
        for m in range(3):
            for z in (-1, 1):
                w.part = "hut"
                w.plate(c + np.array([42.0 * x, 26 + 40 * m, 64.0 * z]), Z, UP, (39, 12, 37), W.BLUE if m == 1 and x % 2 else SPRAY)
        for e in (-1, 1):
            for m in range(2):
                w.part = "hut"
                w.plate(c + np.array([42.0 * x, 142 + 26 * m, e * (52 - 34 * m)]), UP * 0.76 + Z * 0.65 * e, X, (42, 12, 39), SPRAY if x % 2 else W.BLUE)
    for i in range(3):
        man(w, c + np.array([-190.0 - 78 * i, 4.0 + 20 * i, -30.0 + 40 * i]), UP, np.array([0.6, 0, -0.8]), (PAPER, SKY, PAPER)[i], 0.85, ((0.6, 0.8), (0.3, -0.5)), hat=SPRAY, part="man")
    for q in W.fibonacci(34):                                                # the thing they measured it with, in its quilt
        w.part = "quilt"
        w.plate(c + np.array([215.0, 72.0, -20.0]) + q * np.array([72, 48, 48]), q, W.tangent_pair(q)[0], (28, 13, 28), PAPER if (q[0] * 4) % 1 < 0.5 else W.BLUE)
    for i in range(300):                                                     # ice
        g = i * W.GOLDEN
        r = 660 * math.sqrt((i + 0.5) / 300)
        p = np.array([r * math.cos(g), -922.0 + 10 * math.sin(i), r * math.sin(g)])
        if fits(p, 480, 1160):
            w.part = "ice"
            w.plate(p, UP + 0.18 * np.array([math.sin(i * 1.3), 0, math.cos(i * 2.1)]), [math.cos(i), 0, math.sin(i)], (62, 12, 52), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "page", "hut", "quilt", "bit", "edge", "table", "sky", "ice")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1168], [0, -90, 0], 118),
    "table": eye([-500, -320, -960], [120, -560, -300], 100),
    "hole": eye([60, 0, 640], [40, 60, -900], 112),
    "above": eye([200, 1090, -320], [0, -160, -60], 108),
}
PARTS = {"nucleus": "Barberschair", "membrane": "Alittleoffthetop", "cytoplasm": ("Haircut", "fountain"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
