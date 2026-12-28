"""There are eight of them, and she has got to say which.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "themilkfirst"
SEED = 2909
NAME = "She Said That She Could Tell"
DESCRIPTION = "Somebody made her a cup of tea, and she said, no thank you, I like it with the milk in first. And he said that it does not make any difference. And she said that it does. And he said, you could not possibly tell. So there were a lot of clever people in the room, and it was a wet afternoon, and somebody said, well, let us find out. So they went round the corner where she could not see. And they made eight cups. Four of them had the milk in first, and four of them had the tea in first, and they mixed them all up and they brought them in, in a row. And one of them was thinking. He thought, she could get one right by luck. She could get two. How many would she have to get, before I had to believe her. And he worked it out, on the back of something, and there are seventy ways to do it, and only one of them is right. So she had a sip, and she had another sip, and nobody said anything. And she went along the row. That one, she said. Not that one. And he wrote a very famous book, and it is how everybody does it now, for medicine, and for corn. It has got the tea in. He never put in the book how many she got. But somebody else was there. She got them all."
SUBJECT = "Lady tasting tea experiment, Ronald Fisher, Muriel Bristol, Rothamsted, design of experiments, null hypothesis, randomisation"
ORIGIN = {
    "maker": "a wet afternoon, and somebody who said that you could not possibly tell",
    "today": "that one, she said",
    "needs": "another cup",
}
TEA, CHINA, MILK = W.TEAMS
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


def ring(w, c, r, y, n, size, part, dom, lean=0.0, every=0, start=0.0):
    for i in range(n):
        g = math.tau * i / n + start
        o = np.array([math.cos(g), 0, math.sin(g)])
        p = c + o * r + UP * y
        if fits(p, 440, 1168):
            w.part = part
            w.plate(p, o * math.cos(lean) + UP * math.sin(lean), np.cross(UP, o), (size[0], size[1], math.tau * r / n * 0.92), dom if not every or i % every == 0 else W.BLUE)


def cup(w, c, k, first, sip=0.0):
    """One of the eight. first is whether the milk was in before the tea."""
    prof = ((34, 0, 0.9), (47, 17, 0.7), (58, 38, 0.45), (64, 61, 0.2))
    for j, (r, y, lean) in enumerate(prof):
        ring(w, c, r * k, y * k, 14, (22 * k, 7 * k, 0), "cup", CHINA if j == 3 else W.BLUE, -lean, 0)
    for r, y in ((52, -10), (76, -5)):
        ring(w, c, r * k, y * k, 16, (22 * k, 6 * k, 0), "saucer", CHINA if r > 60 else W.BLUE, 1.35)
    for q in range(4):
        a = -1.1 + 0.73 * q
        w.part = "cup"
        p = c + (X * (66 + 25 * math.cos(a)) + UP * (36 + 22 * math.sin(a))) * k
        w.plate(p, X * math.cos(a) + UP * math.sin(a), -X * math.sin(a) + UP * math.cos(a), (11 * k, 8 * k, 17 * k), CHINA)
    for i in range(12):
        r = 46 * math.sqrt((i + 0.5) / 12) * k
        g = i * W.GOLDEN
        w.part = "tea"
        w.plate(c + np.array([r * math.cos(g), 50 * k, r * math.sin(g)]), UP, [math.cos(g), 0, math.sin(g)], (22 * k, 6 * k, 22 * k), (MILK if first else TEA) if i % 3 else W.BLUE)


def build(w):
    z = np.zeros(3)                                                          # and this is the one that she has got, and the core is in it
    prof = []
    for k in range(9):
        t = k / 8
        prof.append((490 + 260 * math.sin(t * 1.45), -560 + 560 * t ** 1.25))
    prof = [(300 * 1.0, -640), (400, -600)] + prof
    for j, (r, y) in enumerate(prof):
        dr = prof[min(j + 1, len(prof) - 1)][0] - prof[max(j - 1, 0)][0]
        dy = prof[min(j + 1, len(prof) - 1)][1] - prof[max(j - 1, 0)][1]
        lean = -math.atan2(dr, max(1, dy))
        n = round(math.tau * r / 58)
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            if y > -330 and o[2] < -0.55 and False:
                continue
            p = o * r + UP * y
            flower = math.sin(9 * g + 0.012 * y) * math.sin(0.021 * y + 1) > 0.70
            if fits(p, 470, 1168):
                w.part = "big cup"
                w.plate(p, o * math.cos(lean) + UP * math.sin(lean), np.cross(UP, o), (63 if j > 1 else 80, 15, math.tau * r / n * 0.92), CHINA if j == len(prof) - 1 or flower else W.BLUE)
    for m in range(15):                                                      # the handle
        a = -1.25 + 2.55 * m / 14
        for e in (-1, 1):
            p = np.array([735 + 215 * math.cos(a), -250 + 195 * math.sin(a), 24.0 * e])
            if fits(p, 440, 1168):
                w.part = "handle"
                w.plate(p, X * math.cos(a) + UP * math.sin(a), -X * math.sin(a) + UP * math.cos(a), (44, 24, 38), CHINA)
    for i in range(420):                                                     # it goes round, and it does not know which went in first
        r = 520 + 215 * math.sqrt((i + 0.5) / 420)
        g = i * W.GOLDEN
        arm = math.sin(3 * g + r / 46.0)
        o = np.array([math.cos(g), 0, math.sin(g)])
        p = o * r + UP * (-66 + 9 * arm)
        if r < 722 and fits(p, 480, 1168):
            w.part = "swirl"
            w.plate(p, UP, np.cross(UP, o) + o * 0.3, (27, 11, 44), MILK if arm > 0.25 else TEA if arm > -0.55 else W.BLUE)
    for m in range(24):                                                      # the milk, going in
        t = m / 23
        p = np.array([-300.0 - 330 * (1 - t) ** 1.6, -30 + 700 * (1 - t ** 1.7), -420.0 - 40 * (1 - t)])
        for e in (-1, 1):
            q = p + X * e * (15 - 5 * t)
            if fits(q, 440, 1168):
                w.part = "milk"
                w.plate(q, Z, np.array([330 * 1.6 * (1 - t) ** 0.6 / 700, -1.7 * t ** 0.7 - 0.05, 0]), (17, 24, 33), MILK)
    j0 = np.array([-740.0, 720.0, -455.0])                                   # out of a jug
    ax = W.unit(np.array([0.93, -0.28, 0.0]))
    for k, r in enumerate((50, 78, 88, 82, 62, 58, 70)):
        e1, e2 = W.tangent_pair(ax)
        n = round(math.tau * r / 40)
        for i in range(n):
            g = math.tau * i / n
            o = e1 * math.cos(g) + e2 * math.sin(g)
            p = j0 + ax * (38 * k - 130) + o * r
            if fits(p, 440, 1172):
                w.part = "jug"
                w.plate(p, o, ax, (math.tau * r / n * 0.9, 13, 35), CHINA if k in (0, 6) else W.BLUE)
    order = (1, 0, 0, 1, 1, 0, 1, 0)
    for i in range(8):                                                       # there are eight of them, in a row
        g = 2.35 * (i - 3.5) / 7
        cup(w, np.array([math.sin(g) * 865, -590.0, -math.cos(g) * 865]), 1.42, order[i])
    for i in range(-10, 11):                                                 # and it has got squares on, like a cloth ought to
        for j in range(-10, 11):
            p = np.array([92.0 * i, -640.0, 92.0 * j])
            r = math.hypot(p[0], p[2])
            if 380 < r < 945 and fits(p, 480, 1160):
                w.part = "cloth"
                w.plate(p, UP, X, (84, 9, 84), TEA if i % 2 == 0 and j % 2 == 0 else W.BLUE)
    man(w, np.array([0.0, -632.0, -655.0]), UP, np.array([-0.3, 0, 1.0]), TEA, 1.0, ((0.9, 0.5), (0.2, 0.2)), part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "handle", "milk", "tea", "cup", "saucer", "swirl", "big cup", "jug", "cloth")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 200, -1160], [0, -140, 0], 122),
    "pour": eye([-160, 330, -1080], [-440, 160, -400], 92),
    "above": eye([200, 1100, -300], [0, -100, 0], 104),
    "row": eye([420, -520, -1010], [-60, -740, -480], 92),
}
PARTS = {"nucleus": "Handsfull", "membrane": "Withastraw", "cytoplasm": ("Spoon", "whorl"), "sky": "Drifters"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
