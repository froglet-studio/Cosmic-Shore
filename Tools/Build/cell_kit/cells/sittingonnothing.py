"""He is sitting on nothing, and he is quite calm about it, and nobody has told him what he weighs.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sittingonnothing"
SEED = 2782
NAME = "He Did Not Seem to Mind"
DESCRIPTION = "They had a very big magnet and it was a Friday. Everybody knows that a frog is not a magnet. But everything is, a tiny bit, the wrong way round. If you bring a strong enough one close to anything at all then it leans away, a frog and a hazelnut and a drop of water just the same. So they turned it up till the lights went dim in the town, and they put him in the top, and let go. He hung there. He paddled a bit. He was a frog in the middle of the air, and there was not one string. They put him back in his tank afterwards, with the other frogs, and he has never been able to make them believe it. They were given a prize for being silly, and then one of them got the other sort."
SUBJECT = "A frog levitating above a strong magnet, diamagnetism, solenoid coils, field lines, the Ig Nobel prize."
ORIGIN = {
    "maker": "somebody with a very big magnet, on a Friday",
    "today": "he has been up there for ten minutes",
    "needs": "to be let down gently",
}
FROG, COIL, LINE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AT = np.array([10.0, 700.0, -150.0])


def magnet(w):
    """The magnet: coils inside coils, with the front cut out so that you can see down it."""
    for ring_, (r, y0, n) in enumerate(((560, -640, 13), (690, -700, 15), (820, -640, 13))):
        for m in range(n):
            y = y0 + 58 * m
            k = int(math.tau * r / 54)
            for i in range(k):
                f = math.tau * i / k
                o = np.array([math.cos(f), 0, math.sin(f)])
                gap = 0.62 - 0.10 * ring_
                if o[2] < -gap or not fits(o * r + UP * y, 470, 1160):
                    continue
                edge = o[2] < -gap + 0.10
                w.part = "coil"
                w.plate(o * r + UP * y, o, np.cross(UP, o), (44, 6, math.tau * r / k - 2), W.BLUE if edge or ring_ == 1 or m % 3 == 2 else COIL)
    for y, r0, r1 in ((-770, 300, 860), (170, 600, 860)):                    # a flange at each end, with bolts
        for m in range(int((r1 - r0) / 62)):
            r = r0 + 62 * m + 30
            k = int(math.tau * r / 66)
            for i in range(k):
                f = math.tau * i / k
                o = np.array([math.cos(f), 0, math.sin(f)])
                p = o * r + UP * y
                if (y > 0 and o[2] < -0.5) or not fits(p, 470, 1165):
                    continue
                w.part = "flange"
                w.plate(p, UP, o, (math.tau * r / k - 4, 15, 58), W.BLUE)
                if m == 3 and i % 3 == 0:
                    w.plate(p + UP * 18 * (1 if y > 0 else -1), UP, o, (24, 17, 24), COIL)


def lines(w):
    """The way that it goes: up the middle, over like a fountain, and back in at the bottom."""
    for s in range(14):
        f = math.tau * s / 14
        o = np.array([math.cos(f), 0, math.sin(f)])
        if o[2] < -0.70:
            continue
        for size in (0.0, 1.0):
            last = None
            for k in range(54):
                g = -0.35 + 1.75 * k / 53
                rr = 985 + 115 * size
                r = rr * math.sin(g) ** 2 * 1.0 if g > 0 else 0
                p = o * (330 - 90 * size + 0.80 * rr * max(0.0, math.sin(max(0.0, g)) ** 1.5)) + UP * (430 + 260 * size + 620 * (math.cos(g) - 1) * (1.0 + 0.45 * size) + 160 * math.sin(max(0, g) * 1.8))
                if last is not None and fits(p, 470, 1160) and fits(last, 470, 1160) and k % 6 != 5:
                    w.part = "line"
                    w.plate((p + last) / 2, W.unit(p), p - last, (17, 17, np.linalg.norm(p - last)), LINE if k % 6 else W.BLUE)
                last = p


def frog(w):
    f = W.unit([-0.42, 0.12, -1.0])
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    h = lambda a, b, c=0.0: AT + 1.32 * (f * a + u * b + s * c)
    for q in W.fibonacci(170):
        t = q[0]
        o = 1.32 * (f * t * 168 + u * q[1] * (84 - 14 * t) + s * q[2] * (124 - 20 * t))
        w.part = "frog"
        w.plate(AT + o, W.unit(f * t / 168 + u * q[1] / 80 + s * q[2] / 120), W.tangent_pair(q)[0] @ np.array([f, u, s]), (45, 24, 45), W.BLUE if q[1] < -0.38 else FROG)
    for e in (-1, 1):
        c = h(104, 84, 66 * e)
        for q in W.fibonacci(26):
            w.part = "eye"
            w.plate(c + q * 50, q, W.tangent_pair(q)[0], (30, 13, 30), FROG if q @ u < 0.1 else W.BLUE)
        look = W.unit(f * 0.8 + s * e * 0.8 + u * 0.3)
        w.part = "pupil"
        w.plate(c + look * 63, look, s, (17, 11, 52), COIL)
        w.plate(h(178, 20, 9 * e), f, u, (9, 9, 9), COIL)
        w.part = "leg"
        T.limb(w, [h(66, -34, 96 * e), h(96, -96, 160 * e), h(166, -120, 188 * e)], 27, FROG, 26)
        T.limb(w, [h(-116, -10, 88 * e), h(-60, -30, 214 * e), h(-176, -96, 236 * e), h(-286, -150, 180 * e)], 40, FROG, 30, lambda t: 1 - 0.55 * t)
        for k in range(4):
            g = (k - 1.5) * 0.42
            d = W.unit(f * math.cos(g) + s * (math.sin(g) + 0.3 * e) - u * 0.25)
            w.part = "toe"
            for m in range(2):
                w.plate(h(180, -126, 192 * e) + d * (22 + 30 * m), u, d, (12, 10, 28), FROG)
            w.plate(h(180, -126, 192 * e) + d * 78, u, d, (24, 13, 22), W.BLUE)
            d = W.unit(-f * math.cos(g) + s * math.sin(g) - u * 0.55)
            for m in range(3):
                w.plate(h(-298, -156, 178 * e) + d * (22 + 30 * m), W.unit(u - 0.4 * f), d, (14, 10, 28), FROG if m < 2 else W.BLUE)
    for i in range(15):                                                      # quite calm about it
        t = (i - 7) / 7
        w.part = "pupil"
        w.plate(h(160 - 62 * t * t, -4 + 26 * t * t, 104 * t), W.unit(f + 0.9 * t * s), W.unit(s - 0.9 * t * f), (11, 11, 17), COIL)


def others(w):
    """A drop of water, a hazelnut and a strawberry, who were tried first."""
    for (x, y, z), r, dom, top in (((-430, 700, -260), 62, W.BLUE, W.BLUE), ((500, 660, -230), 56, LINE, W.BLUE), ((330, 860, 210), 74, COIL, FROG)):
        c = np.array([float(x), float(y), float(z)])
        for q in W.fibonacci(38):
            k = 1 + 0.25 * (-q[1]) * (dom == COIL)
            w.part = "other"
            w.plate(c + q * r * np.array([k, 1.12, k]), q, W.tangent_pair(q)[0], (r * 0.52, 13, r * 0.52), top if q[1] > 0.62 else dom if q[1] > -2 else W.BLUE)


def build(w):
    frog(w)
    others(w)
    lines(w)
    magnet(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pupil", "eye", "toe", "leg", "frog", "other", "line", "coil", "flange")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 300, -1120], [0, 260, 0], 114),
    "frog": eye([-300, 780, -900], [10, 640, -120], 84),
    "down": eye([200, 1120, -300], [0, 0, 0], 108),
    "coils": eye([420, -160, -1080], [0, -200, 0], 106),
}
PARTS = {"nucleus": "Wrestlers", "membrane": "Spacestation", "cytoplasm": ("Croaking", "layers"), "sky": "Stillwater"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
