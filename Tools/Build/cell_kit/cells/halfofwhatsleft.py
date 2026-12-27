"""He has got half of it still to do, and then he will have half of it still to do.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "halfofwhatsleft"
SEED = 2804
NAME = "He Has Nearly Caught It"
DESCRIPTION = "He is the fastest man in the world, and he gave the tortoise a start, because it was only fair. By the time that he has got to where the tortoise was, it has gone on a bit. So he runs that bit. And by the time he has done that, it has gone on again. It is a smaller bit, but it is a bit. You can see where this is going, and it isn't. There is always one more bit to do. A man in a hot country said so, two and a half thousand years ago, and nobody could tell him what was wrong with it. They could all go outside and run past a tortoise. That was not the point. The tortoise knows that he is there. It is not hurrying. It has got a piece of lettuce in its mouth, and it has read the book."
SUBJECT = "Zeno's paradox, Achilles and the tortoise, dichotomy paradox, infinite series of halves, convergent geometric series, limit, Zeno of Elea, footrace that never ends"
ORIGIN = {
    "maker": "a man in a hot country, who could not see why anybody ever gets anywhere",
    "today": "he is half as far behind as he was a moment ago",
    "needs": "nobody to go outside and just run past it",
}
TRACK, RUNNER, SHELL = W.TEAMS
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
SHARE = 0.70                                    # each go is this much of the one before


def left(n):
    """How much there still is to do, after n goes."""
    return SHARE ** n


def road(t):
    """Where you are when t of it is left. It winds in, and stops at a place that nobody gets to."""
    g = 1.05 - 5.9 * t
    r = 560 + 500 * t ** 0.75
    return np.array([math.cos(g) * r, math.sin(g) * r, -40.0 - 330 * (1 - t) ** 2 + 60 * t])


def frame(t):
    c = road(t)
    f = W.unit(road(t - 0.002) - road(t + 0.002)) if t > 0.004 else W.unit(road(0.0) - road(0.004))
    u = np.array([-c[0], -c[1], 0.0])                                        # they run round the inside
    u = W.unit(u - f * (u @ f))
    return c, f, u, np.cross(u, f)


def size(t):
    return 0.10 + 1.22 * t ** 0.85


def track(w):
    t = 1.0
    i = 0
    while t > 0.004:
        k = size(t)
        c, f, u, s = frame(t)
        long = 52 * max(k, 0.24)
        for lane in range(-2, 3):
            p = c + s * lane * 47 * k
            if fits(p, 440, 1165):
                w.part = "track"
                w.plate(p, u, f, (43 * k, 11, long * 0.9), W.BLUE if lane % 2 else TRACK)
        for e in (-1, 1):
            if i % 2 == 0 and fits(c + s * e * 134 * k + u * 20 * k, 440, 1165):
                w.part = "kerb"
                w.plate(c + s * e * 134 * k + u * 14 * k, u, f, (24 * k, 30 * k, long * 1.35), TRACK if i % 4 else W.BLUE)
        t -= long / max(200.0, np.linalg.norm(road(t - 0.003 if t > 0.003 else 0) - road(t)) / 0.003)
        i += 1


def post(w, t, k):
    """A post with a flag, where the tortoise was when he started this bit."""
    c, f, u, s = frame(t)
    for e in (-1, 1):
        for m in range(8):
            w.part = "post"
            w.plate(c + s * e * 214 * k + u * (30 + 44 * m) * k, f, u, (19 * k, 19 * k, 41 * k), W.BLUE if m % 2 else SHELL)
    for i in range(-5, 6):
        w.part = "post"
        w.plate(c + s * 38 * i * k + u * (372 - 16 * math.cos(i * 0.3)) * k, f, s, (56 * k, 10, 35 * k), SHELL if i % 2 else W.BLUE)


def tortoise(w, t, k):
    """It is not hurrying."""
    c, f, u, s = frame(t)
    b = c + u * 34 * k
    for q in W.fibonacci(92):
        h = q @ u
        if h < -0.12:
            continue
        a = q @ f
        z = q @ s
        w.part = "shell"
        w.plate(b + (f * a * 104 + s * z * 82 + u * h * 84) * k, W.unit(f * a / 104 + s * z / 82 + u * h / 84), f, (30 * k, 14 * k, 30 * k), W.BLUE if (int(8 * a + 20) + int(8 * z + 20)) % 3 == 0 else SHELL)
    w.part = "tortoise"
    T.limb(w, [b + f * 104 * k + u * 12 * k, b + f * 150 * k + u * 46 * k, b + f * 186 * k + u * 62 * k], 21 * k, W.BLUE, 19 * k)
    w.plate(b + f * 212 * k + u * 58 * k, u, s, (17 * k, 7 * k, 54 * k), SHELL)  # lettuce
    for x in (-66, 66):
        for e in (-1, 1):
            T.limb(w, [b + (f * x + s * 74 * e) * k, b + (f * (x + 14 * e) + s * 104 * e - u * 22) * k], 17 * k, W.BLUE, 18 * k)
    w.plate(b - f * 120 * k + u * 2 * k, u, f, (12 * k, 9 * k, 28 * k), SHELL)


def runner(w, t, k):
    """The fastest man in the world."""
    c, f, u, s = frame(t)
    a = c + u * 22 * k
    man(w, a, W.unit(u + f * 0.22), f, RUNNER, 1.9 * k, ((1.0, 0.1), (-0.9, 0.0)), stride=1.55, part="runner")
    h = a + (u + f * 0.22) / np.linalg.norm(u + f * 0.22) * 186 * 1.9 * k
    for m in range(9):                                                       # the crest of his helmet
        g = -0.35 + m * 0.33
        d = f * math.cos(g + 0.6) + u * math.sin(g + 0.6)
        w.part = "crest"
        w.plate(h + d * 88 * k, d, np.cross(s, d), (17 * k, 44 * k, 22 * k), RUNNER if m % 3 else W.BLUE)
    p = a + s * 118 * k + u * 215 * k                                         # and his shield, which does not help
    for r, n in ((14, 1), (46, 9), (80, 15)):
        for j in range(n):
            g = math.tau * j / n
            d = f * math.cos(g) + u * math.sin(g)
            w.part = "shield"
            w.plate(p + d * (0 if n == 1 else r), s, d, (30 * k if n > 1 else 34 * k, 13 * k, 30 * k), RUNNER if n != 9 else W.BLUE)


def build(w):
    for n in range(7):
        k = size(left(n))
        if n < 6:
            runner(w, left(n) * 0.965, k)
        tortoise(w, left(n + 1) * 0.965 if n else left(1) * 0.965, size(left(n + 1)) * 1.45)
        post(w, left(n + 1) * 1.05, size(left(n + 1)))
    track(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "runner", "crest", "shield", "tortoise", "shell", "post", "kerb", "track")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "chase": eye([-420, -260, -960], [-300, -640, 60], 96),
    "side": eye([1130, 260, 120], [0, 0, 0], 112),
    "end": eye([420, 620, -960], [260, 420, -330], 80),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Divingboat", "cytoplasm": ("Halfandhalf", "streams"), "sky": "Blackboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
