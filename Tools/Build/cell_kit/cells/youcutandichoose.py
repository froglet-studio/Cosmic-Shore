"""You do the cutting, and somebody else does the choosing, and nobody cries.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youcutandichoose"
SEED = 2869
NAME = "You Can Cut It, but I Am Choosing"
DESCRIPTION = "There is one bit of cake and there are two of you. If one of you cuts it and gives it out then there will be a row. If your mother does it there will be a row with your mother. So this is how you do it. You cut it, and I choose. You have never seen such cutting. You will get down with your eye on the table. You will think about the cherry. You will measure the icing, because it is not only how big it is, it is what is on it. And when you have done it you will not mind which one you get, that is the whole trick, and I will have the one that I like best. So we have both of us got the best half. It is in the Bible, with sheep. It works for two. When there are three of you it is a good deal harder, there is some trimming, and somebody has to do the bits that you trimmed off. And for any old number of people it took them until not very long ago, and it might need more cuts than there are bits of anything. So have two. Or have your own cake."
SUBJECT = "Fair cake cutting, divide and choose, I cut you choose, envy-free division, Abraham and Lot, Selfridge-Conway trimming procedure, Steinhaus"
ORIGIN = {
    "maker": "a cake, and two people who both want the big half",
    "today": "one of them has got an eye down on the table",
    "needs": "somebody else to choose",
}
ICING, CHERRY, KNIFE = W.TEAMS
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
LOW = -470.0
CUT = 0.0


def half(w, side):
    """Half of a cake: it has been moved over to its own side by a very little."""
    off = X * 46 * side
    for tier, (r, y0, y1) in enumerate(((760.0, -760.0, -520.0), (560.0, -505.0, -330.0))):
        rows = 5 if tier == 0 else 4
        n = 26 if tier == 0 else 20
        for i in range(n):                                                   # the outside
            g = math.pi * (i + 0.5) / n
            o = np.array([side * math.sin(g), 0, -math.cos(g)])
            for m in range(rows):
                y = y0 + (y1 - y0) * (m + 0.5) / rows
                p = off + o * r + UP * y
                if fits(p, 440, 1165):
                    w.part = "side"
                    w.plate(p, o, UP, (math.pi * r / n * 0.92, 15, (y1 - y0) / rows * 0.9), ICING if m == rows - 1 and i % 2 else W.BLUE)
            for m in range(1 + (i % 3)):                                     # icing, coming down
                p = off + o * (r + 17) + UP * (y1 - 40 - 30 * m)
                if fits(p, 440, 1165):
                    w.part = "drip"
                    w.plate(p, o, UP, (36 - 6 * m, 13, 28), ICING)
            p = off + o * (r - 26) + UP * (y1 + 26)                          # and piped round the edge
            for q in W.fibonacci(8):
                if fits(p, 440, 1165):
                    w.part = "piping"
                    w.plate(p + q * 25, q, W.tangent_pair(q)[0], (24, 11, 24), ICING if q[1] > 0 else W.BLUE)
        rings = int(r // 62)
        for k in range(rings):                                               # the top of it
            rr = 62 * (k + 0.5)
            if tier == 0 and rr < 540:
                continue
            m = max(2, round(math.pi * rr / 62))
            for i in range(m):
                g = math.pi * (i + 0.5) / m
                p = off + np.array([side * math.sin(g) * rr, y1, -math.cos(g) * rr])
                if fits(p, 440, 1165):
                    w.part = "top"
                    w.plate(p, UP, [math.cos(g) * side, 0, math.sin(g)], (57, 13, math.pi * rr / m * 0.92), ICING if (k + i) % 6 == 0 else W.BLUE)
        for z in range(-int(r // 56), int(r // 56) + 1):                     # and what it is like inside, where it was cut
            for m in range(rows):
                y = y0 + (y1 - y0) * (m + 0.5) / rows
                p = off + UP * y + Z * 56 * z
                if abs(56 * z) < r - 20 and fits(p, 440, 1165):
                    w.part = "crumb"
                    jam = m == rows // 2
                    w.plate(p, X, Z, ((y1 - y0) / rows * (0.45 if jam else 0.86), 14, 51), CHERRY if jam else W.BLUE)


def build(w):
    half(w, -1)
    half(w, 1)
    for i in range(12):                                                      # cherries. One of them is just exactly on the line
        g = math.tau * i / 12
        o = np.array([math.sin(g), 0, -math.cos(g)])
        p = o * 655 + UP * -478
        if fits(p, 440, 1160):
            for q in W.fibonacci(26):
                w.part = "cherry"
                w.plate(p + q * 40, q, W.tangent_pair(q)[0], (27, 16, 27), CHERRY)
            for m in range(4):
                w.part = "stalk"
                w.plate(p + UP * (50 + 23 * m) + X * 5 * m * m, Z, UP + X * 0.4 * m, (10, 10, 22), W.BLUE)
    c = np.array([0.0, -250.0, -640.0])                                      # the knife is still in it
    d = W.unit(np.array([0.0, 0.52, -0.62]))
    u = np.cross(X, d)
    if u[1] < 0:
        u = -u
    for m in range(-5, 7):
        for y in range(3):
            if m > -4 or y:
                p = c + d * 43 * m + u * (30 * (y - 1))
                if fits(p, 440, 1165):
                    w.part = "knife"
                    w.plate(p, X, d, (28, 20, 40), KNIFE)
    for m in range(4):
        for i in range(7):
            g = math.tau * i / 7
            o = X * math.cos(g) + u * math.sin(g)
            p = c + d * (306 + 36 * m) + o * 34
            if fits(p, 440, 1168):
                w.part = "handle"
                w.plate(p, o, d, (27, 12, 33), KNIFE if m % 2 else W.BLUE)
    low = -830.0
    man(w, np.array([-640.0, low + 60, -640.0]), UP, np.array([0.9, 0, 0.55]), KNIFE, 1.6, ((0.9, 0.1), (0.5, -0.2)), part="man")       # you cut it
    man(w, np.array([640.0, low + 60, -640.0]), UP, np.array([-0.9, 0, 0.55]), CHERRY, 1.6, ((0.8, 0.45), (0.3, -0.9)), part="man")     # and I choose
    for i in range(9):                                                       # and these are the people who are working out how to do it for any number of people
        g = 1.35 + (math.tau - 2.7) * (i + 0.5) / 9
        o = np.array([math.sin(g), 0, -math.cos(g)])
        c = o * 960 + UP * -560
        if not fits(c + UP * 190, 480, 1165):
            c = o * 930 + UP * -580
        man(w, c, UP, -o, (KNIFE, CHERRY, KNIFE)[i % 3], 0.95, ((0.7, 0.2), (0.6, 0.4)), part="man")
        for q in W.fibonacci(10):
            w.part = "plate"
            w.plate(c - o * 78 + UP * 104 + np.array([q[0], q[1] * 0.3, q[2]]) * 38, UP + q * 0.4, X, (23, 9, 23), W.BLUE)
    for r in range(5):                                                       # the stand
        for i in range(48):
            g = math.tau * i / 48
            rr = 640 + 66 * r
            p = np.array([rr * math.sin(g), -790 + 9 * r, -rr * math.cos(g)])
            if fits(p, 480, 1165):
                w.part = "stand"
                w.plate(p, UP, [math.cos(g), 0, math.sin(g)], (61, 13, math.tau * rr / 48 * 0.9), KNIFE if r == 4 and i % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "knife", "handle", "cherry", "stalk", "man", "plate", "piping", "drip", "side", "crumb", "top", "stand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 220, -1150], [0, -190, 0], 118),
    "knife": eye([-560, -40, -1010], [0, -420, -300], 96),
    "choose": eye([860, -160, -780], [180, -480, -260], 100),
    "above": eye([200, 1080, -400], [0, -200, 0], 108),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Bunting", "cytoplasm": ("Kitchen", "even"), "sky": "Hush"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
