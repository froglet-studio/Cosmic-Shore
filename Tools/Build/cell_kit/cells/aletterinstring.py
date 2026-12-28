"""It is a letter, and you can not read it, because it is string.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "aletterinstring"
SEED = 2908
NAME = "Mind You Do Not Undo It"
DESCRIPTION = "They had got the longest road in the world, and it went up and down mountains, and they had got a king and an army and a great many potatoes. And they had not got any writing. So people said, then they can not have been very clever. But they had got string. There is a fat one, that you hold, and there are all the others hanging off it, and there are knots in them. A knot down here is one, and a knot up there is ten, and up at the top is a thousand. And where there is not a knot then that is nothing, and they had thought of that all by themselves. So it says how many potatoes. And the string would be green, or red, or it would be a different animal, and it would go over or under. There was a man to do the knots, and a man to run. He ran as fast as he could to the next house, and he blew on a shell, so that the next one would be ready, and he gave it to him, and off that one went. It went two hundred miles in a day. Then some people came in boats and burned them, because they thought that they might be rude. There are about a thousand left. We can do the potatoes. But some of them are not sums. Some of them are saying something."
SUBJECT = "Quipu khipu, Inca knotted strings, chasqui runner, decimal knots, undeciphered Andean record keeping"
ORIGIN = {
    "maker": "a man to do the knots, and a man to run",
    "today": "it says how many potatoes, and then it says something else",
    "needs": "somebody who can still read it",
}
RED, GREEN, GOLD = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


def main(g):
    """The fat one, that you hold. It goes round in a ring over the core, and it hangs down a bit at the back."""
    return np.array([math.sin(g) * 700, 610 + 50 * math.cos(2 * g), -math.cos(g) * 700])


def rope(w, pts, r, dom, part, twist=0.0, every=2, bare=None):
    """A string, made of three."""
    for i in range(len(pts) - 1):
        d = pts[i + 1] - pts[i]
        L = np.linalg.norm(d)
        d = d / L
        a, b = W.tangent_pair(d)
        for k in range(3):
            g = math.tau * k / 3 + twist * i
            o = a * math.cos(g) + b * math.sin(g)
            p = (pts[i] + pts[i + 1]) / 2 + o * r * 0.62
            if fits(p, 440, 1168):
                w.part = part
                w.plate(p, o, d + np.cross(d, o) * 0.45, (r * 1.0, r * 0.62, L * 0.97), dom if k or bare is None else bare)


def knot(w, p, d, r, turns, dom):
    """A long one, with as many turns as it wants to say."""
    d = W.unit(d)
    a, b = W.tangent_pair(d)
    for t in range(turns):
        for i in range(6):
            g = math.tau * i / 6
            o = a * math.cos(g) + b * math.sin(g)
            q = p + d * (r * 0.92 * (t - (turns - 1) / 2)) + o * r * 1.35
            if fits(q, 440, 1168):
                w.part = "knot"
                w.plate(q, o, np.cross(d, o), (r * 0.80, r * 0.7, r * 1.3), dom)


def build(w):
    ring = [main(-2.75 + 5.5 * i / 100) for i in range(101)]
    rope(w, ring, 40, GOLD, "fat one", 0.5, bare=W.BLUE)
    for e, end in ((-1, ring[0]), (1, ring[-1])):
        knot(w, end, ring[1] - ring[0], 40, 2, GOLD)
        for j in range(6):
            pts = [end + UP * -30 + np.array([12.0 * (j - 2.5) + 5 * math.sin(m + j), -34.0 * m, 14 * math.sin(2.0 * j)]) for m in range(6)]
            rope(w, pts, 9, GOLD, "tassel", 0.8)
    n = 30
    for i in range(n):                                                       # and there are all the others, hanging off it
        g = -2.6 + 5.2 * (i + 0.5) / n
        if abs(g) < 0.20:
            continue
        top = main(g)
        o = W.unit(np.array([math.sin(g), 0, -math.cos(g)]))
        long = 860 + 210 * math.sin(2.1 * i) * math.cos(0.7 * i)
        dom = (RED, GREEN, GOLD)[(i // 3) % 3]
        steps = int(long / 40)
        pts = []
        for m in range(steps + 1):
            t = m / steps
            y = top[1] - 34 - long * t
            r = 700 + 95 * math.sin(math.pi * t) + 9 * math.sin(1.1 * m + i)
            pts.append(o * r + UP * y + np.cross(UP, o) * 13 * math.sin(0.55 * m + 1.7 * i))
        rope(w, pts, 14, W.BLUE, "string", 0.7, bare=dom)
        knot(w, top - UP * 4, np.cross(UP, o), 22, 2, dom)                   # it goes over, or it goes under
        for place, turns in ((0.22, (i * 7) % 4), (0.46, (i * 5 + 2) % 6), (0.70, (i * 3 + 1) % 8), (0.93, (i * 11 + 4) % 5)):     # a thousand, a hundred, ten, and one. Where there is not a knot, that is nothing
            m = int(place * steps)
            if turns:
                knot(w, pts[m], pts[m + 1] - pts[m], 19, turns, dom)
        if i % 5 == 2:                                                       # and some of them have got one of their own
            m = int(0.33 * steps)
            side = np.cross(UP, o) * (1 if i % 2 else -1)
            sub = [pts[m] + o * 26 + side * 30 * min(1, j / 3) + UP * -36.0 * j for j in range(11)]
            rope(w, sub, 10, (GREEN, GOLD, RED)[(i // 3) % 3], "string", 0.7)
            knot(w, sub[8], sub[9] - sub[8], 14, 1 + i % 4, (GREEN, GOLD, RED)[(i // 3) % 3])
    def road(t):                                                             # the longest road in the world, and it went up and down mountains
        g = -2.2 + 4.4 * t
        return np.array([math.sin(g) * 640 * (1 - 0.1 * math.cos(3 * g)), -800 + 75 * math.sin(6.0 * t + 1.0), -math.cos(g) * 640])
    for i in range(62):
        t = (i + 0.5) / 62
        p, d = road(t), W.unit(road(t + 0.004) - road(t))
        s = W.unit(np.cross(UP, d))
        for j in range(-2, 3):
            q = p + s * 45 * j
            if fits(q, 460, 1168):
                w.part = "road"
                w.plate(q, UP + d * 0.0, d, (42, 24, 40), GREEN if abs(j) == 2 and i % 2 else W.BLUE)
    for t, dom, k, arms, stride in ((0.44, RED, 1.35, ((0.7, 0.5), (-0.5, 0.2)), 1.0), (0.60, GREEN, 1.3, ((0.7, 0.9), (0.4, 0.1)), 0.3)):          # he ran, and he blew on a shell
        p, d = road(t), W.unit(road(t + 0.004) - road(t))
        man(w, p + UP * 16, UP, d, dom, k, arms, stride=stride, hat=GOLD, part="man")
        if stride > 0.5:
            for m in range(5):
                w.part = "shell"
                q = p + UP * (150 + 9 * m) + d * (54 + 15 * m)
                w.plate(q, UP, d, (12 + 8 * m, 14 + 5 * m, 14), GOLD)
    p, d = road(0.52), W.unit(road(0.524) - road(0.52))
    beast(w, p + UP * 16 + W.unit(np.cross(UP, d)) * 0, UP, d, W.BLUE, 1.05, legs=70, neck=(22, 86), ears=24, nose=26, tail=((-16, -2), (-8, -22)), trim=RED, part="llama")
    for i in range(18):                                                      # and a great many potatoes
        g = i * W.GOLDEN
        r = 20 + 60 * math.sqrt(i / 18)
        c = road(0.33) + np.array([r * math.cos(g), 46 + 46 * (1 - r / 80), r * math.sin(g)])
        for q in W.fibonacci(8):
            if fits(c + q * 17, 440, 1165):
                w.part = "potato"
                w.plate(c + q * np.array([20, 15, 17]), q, W.tangent_pair(q)[0], (19, 7, 19), GOLD if i % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "shell", "llama", "knot", "fat one", "string", "tassel", "road", "potato")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -20, -1175], [0, -40, 0], 122),
    "knots": eye([-640, 120, -760], [-520, 40, 0], 96),
    "runner": eye([-160, -560, -1060], [0, -760, -560], 88),
    "above": eye([240, 1060, -380], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Betterorworse", "membrane": "Doorstomanual", "cytoplasm": ("Firstline", "beads"), "sky": "Allintogether"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
