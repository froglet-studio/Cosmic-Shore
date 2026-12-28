"""It is a very nice room, and it has got two windows like a letter f.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theysayitisitssoul"
SEED = 2917
NAME = "There Is a Post, and Nobody Has Glued It"
DESCRIPTION = "You could live in it. It has got a floor that goes up in the middle and a ceiling that goes up in the middle, and it goes in at the sides where somebody's elbow has got to go. It is all wood, and it smells of varnish, and there is some fluff, there is always some fluff. The light comes in by two windows, and they are like an f, and one of them is the wrong way round. There is a label, that somebody has stuck on the floor, and you can only read it through the left window, and it says who made it, and it is nearly always a fib. And there is a long beam under the ceiling, that is for the low notes. And then there is the post. It is only a little stick. It goes from the floor to the ceiling, just behind one foot of the bridge, and it is not glued, and it is not nailed. It is only standing there, because everything is pushing on it. If you took all the strings off then it would fall over, and you would hear it rolling about. And if you move it by as much as a fingernail, then it is a different fiddle. In France they do not call it a post. They call it the soul. A man comes with a bent bit of wire and he puts it in by the window, and he has a look, and he gives the soul a very small push, and he says, try it now."
SUBJECT = "Inside of a violin, sound post called ame or soul, bass bar, f-holes, maker's label, Stradivari, luthier setting a soundpost"
ORIGIN = {
    "maker": "somebody whose name is nearly always a fib",
    "today": "try it now, he says",
    "needs": "a very small push",
}
SPRUCE, MAPLE, LIGHT = W.TEAMS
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


def half(x):
    """How far it is from the middle to the side. It goes in where somebody's elbow has got to go."""
    t = x / 985.0
    return 0.0 if abs(t) >= 1 else (1 - abs(t) ** 5) ** 0.5 * (455 + 65 * t - 150 * math.exp(-((t + 0.04) / 0.20) ** 2)) * 1.12


def ff(x, z):
    """Whether it is one of the windows. One of them is the wrong way round."""
    a = abs(z)
    along = (x + 20) / 215.0
    if abs(along) > 1.25:
        return False
    mid = 262 - 46 * along + 24 * math.sin(3.0 * along)
    wide = 24 if abs(along) < 0.95 else 44
    return abs(a - mid) < wide


def build(w):
    for side in (-1, 1):                                                     # a floor that goes up in the middle, and a ceiling
        for i in range(-19, 20):
            for j in range(-11, 12):
                x, z = 51.0 * i, 47.0 * (j + 0.5 * (i % 2))
                h = half(x)
                if abs(z) > h - 12:
                    continue
                y = side * (545 + 62 * (1 - (z / max(h, 1)) ** 2) * (1 - (x / 1000) ** 2))
                p = np.array([x, y, z])
                if not fits(p, 480, 1160) or side > 0 and ff(x, z):
                    continue
                n = np.array([side * 0.10 * x / 500, 1.0, side * 0.20 * z / max(h, 1)])
                grain = math.sin(z / 15.0 + 0.6 * math.sin(x / 210.0)) > 0.45 if side > 0 else math.sin(x / 40.0 + 1.3 * math.sin(z / 130.0)) > 0.66
                w.part = "ceiling" if side > 0 else "floor"
                w.plate(p, n, X, (43, 15, 47), (SPRUCE if side > 0 else MAPLE) if grain and (side > 0 or i % 6 == 0) else W.BLUE)
    for i in range(-95, 96):                                                 # the sides, but not on this side, so that you can see in
        x = 10.3 * i
        h = half(x)
        for e in (-1, 1):
            if i % 5 or h < 1:
                continue
            slope = (half(x + 5) - half(x - 5)) / 10
            for k in range(8):
                y = -472 + 135.0 * k * 0.999
                if e < 0 and abs(x) < 800 and 0 < k < 7:
                    continue
                p = np.array([x, y, e * h])
                if fits(p, 480, 1160):
                    w.part = "side"
                    w.plate(p, np.array([-slope, 0, e]), X + Z * slope * e, (124, 7 if k in (0, 7) else 13, 47 * math.hypot(1, slope) * 0.96), MAPLE if k in (0, 7) else W.BLUE)
    for x in (-930.0, 930.0):                                                # a block at each end
        for k in range(7):
            p = np.array([x, -390 + 130.0 * k, 0])
            if fits(p, 480, 1160):
                w.part = "block"
                w.plate(p, X, UP, (110, 46, 116), W.BLUE)
    for m in range(27):                                                      # a long beam, for the low notes
        x = -650 + 50.0 * m
        p = np.array([x, 522 + 40 * (1 - (x / 1000) ** 2), 118.0 + 0.02 * x])
        if fits(p, 460, 1160):
            w.part = "beam"
            w.plate(p, UP, X, (30, 46, 47), SPRUCE)
    post = np.array([478.0, 0.0, -60.0])                                     # and then there is the post
    for m in range(24):
        y = -552 + 48.0 * m
        for i in range(8):
            g = math.tau * i / 8
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "post"
            w.plate(post + UP * y + o * 32, o, UP, (24, 26, 45), LIGHT if m % 3 != 1 else W.BLUE)
    for e in (-1, 1):                                                        # the light comes in by two windows
        for k in range(11):
            along = -1.05 + 0.21 * k
            z = e * (262 - 46 * along + 24 * math.sin(3.0 * along))
            top = np.array([-20 + 215 * along, 575.0, z])
            for m in range(13):
                p = top + np.array([-0.16 * 88 * m, -88.0 * m, -e * 5 * m + 0.0])
                if (m * 5 + k * 3) % 4 == 0 or not fits(p, 470, 1165):
                    continue
                w.part = "beam of light"
                w.plate(p, Z, np.array([0.16, 1, 0]), (13, 12, 70), LIGHT if (k + m) % 2 else W.BLUE)
            for s in (-1, 1):
                w.part = "window"
                w.plate(top + Z * s * 40 + UP * 14, UP, X, (14, 26, 41), SPRUCE)
    for i in range(6):                                                       # there is a label, and it is nearly always a fib
        for j in range(4):
            w.part = "label"
            w.plate(np.array([-190 + 44.0 * i, -574.0, -290 + 46.0 * j]), UP, X, (40, 7, 40), W.BLUE)
    for j in range(4):
        for i in range(8):
            if (i * 3 + j) % 7:
                w.part = "writing"
                w.plate(np.array([-196 + 32.0 * i, -561.0, -290 + 46.0 * j]), UP, X, (9, 6, 23), LIGHT)
    for i in range(7):                                                       # there is always some fluff
        c = np.array([620 + 45 * math.sin(3 * i), -540 + 12.0 * (i % 3), -80 + 44.0 * i])
        for q in W.fibonacci(12):
            w.part = "fluff"
            w.plate(c + q * 22, W.tangent_pair(q)[0], q, (4, 4, 30), LIGHT if i % 3 == 0 else W.BLUE)
    man(w, np.array([600.0, -560.0, -190.0]), UP, np.array([-0.6, 0, 0.6]), MAPLE, 1.35, ((0.9, 0.3), (0.9, 0.1)), stride=0.5, hat=SPRUCE, part="man")
    for x, e in ((-330.0, -1), (330.0, 1)):                                  # it has got four corners
        for k in range(8):
            y = -440 + 126.0 * k
            p = np.array([x, y, half(x) - 24])
            if fits(p, 470, 1160):
                w.part = "corner"
                w.plate(p, Z, UP, (52, 40, 112), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "post", "writing", "label", "window", "beam", "ceiling", "floor", "side", "block", "corner", "fluff", "beam of light")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1175], [0, 0, 0], 122),
    "post": eye([120, -300, -820], [560, -120, 0], 104),
    "windows": eye([-420, -420, -760], [60, 560, 0], 108),
    "above": eye([-200, 1120, -260], [0, 300, 0], 108),
}
PARTS = {"nucleus": "Guitarist", "membrane": "Dollshouse", "cytoplasm": ("Firstline", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
