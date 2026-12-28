"""He took it to bits, and he put the bits back, and now there are two.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nowtherearetwo"
SEED = 2873
NAME = "There Was Only One When I Started"
DESCRIPTION = "It is only a ball. You take it to bits, and you are careful, and you do not lose any and you do not put any more in. There are five bits. And you turn this one round a little, and you turn that one, and you push them back together. And there is your ball. And there are three bits left over, so you push those together, and there is your ball. It is just as big. They are both just as big as it was. There are not any gaps in them. You can count the bits again. Two men worked it out, and one of them was very fond of doing sums in a noisy café. It is quite all right, they have been over it and over it. It is only that you could never cut the bits. They are not that sort of bit. They are all dust and holes, they are so crinkly that you cannot say how big one is, not a small one or a large one, there is no answer. So it does not matter that it does not add up. You could do it to a pea and get the sun. You cannot do it to a real pea, it has got crumbs in it. I did ask."
SUBJECT = "Banach-Tarski paradox, one ball cut into five pieces and reassembled into two balls of the same size, axiom of choice, non-measurable sets, free group rotations, Scottish cafe"
ORIGIN = {
    "maker": "two men in a noisy café, and a ball",
    "today": "they are just pushing in the last bit",
    "needs": "bits that you could never really cut",
}
ONE, OTHER, OVER = W.TEAMS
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


def bit(q, turn):
    """Which of the five bits this place is on. They are very crinkly."""
    c, s = math.cos(turn), math.sin(turn)
    x, y, z = q[0] * c - q[2] * s, q[1], q[0] * s + q[2] * c
    v = math.atan2(z, x) + 1.1 * y + 0.42 * math.sin(7 * y + 2 * x) + 0.24 * math.sin(13 * x + 9 * z) + 0.15 * math.sin(23 * y - 11 * z)
    return int((v / math.tau % 1) * 5)


def ball(w, c, dom, turn, r0, part, apart=26.0):
    mids = [W.unit(np.array([math.cos(math.tau * (k + 0.5) / 5), 0.1, math.sin(math.tau * (k + 0.5) / 5)])) for k in range(5)]
    for r, n in ((r0, 330), (r0 * 0.70, 150), (r0 * 0.42, 54)):
        for q in W.fibonacci(n):
            k, near = bit(q, turn), bit(W.unit(q + 0.10 * W.tangent_pair(q)[0]), turn)
            if k != near and r == r0:                                        # the crack between them
                continue
            p = c + q * r + mids[k] * (apart if k != 4 else apart * 2.6)
            size = r * math.sqrt(4 * math.pi / n) * 0.90
            if fits(p, 440, 1165):
                w.part = part
                w.plate(p, q, W.tangent_pair(q)[0], (size, 13, size), dom if k in (0, 2) else OVER if k == 4 else W.BLUE)


def build(w):
    a, b = np.array([-690.0, -60.0, -260.0]), np.array([690.0, -60.0, -260.0])
    ball(w, a, ONE, 0.6, 262.0, "ball")
    ball(w, b, OTHER, 2.4, 262.0, "other ball")
    for i, q in enumerate(W.fibonacci(420)):                                 # where the first one was. There is not much of it left
        k = bit(q, 0.0)
        if k == 4 or (k % 2 and abs(q[0]) > 0.35) or q[2] < -0.72 or (i * 0.7549) % 1 < 0.35 + 0.5 * abs(q[0]):
            continue
        w.part = "first"
        w.plate(q * (560 + 16 * math.sin(5 * q[1] + 3 * q[0])), q, W.tangent_pair(q)[0], (56, 12, 56), (ONE if q[0] < 0 else OTHER) if k in (0, 2) else W.BLUE)
    for e, c, dom in ((-1, a, ONE), (1, b, OTHER)):                          # and the bits of it going over
        for i in range(150):
            t = ((i * 0.7549) % 1)
            q = W.fibonacci(150)[i]
            q = W.unit(q * np.array([0.25, 1.0, 0.8]) + X * e * 0.55)
            p0 = q * 560
            d = W.unit(p0 - c)
            p = p0 * (1 - t) + (c + d * 300) * t + UP * 150 * math.sin(math.pi * t) * (1 if q[1] > -0.1 else -1)
            if fits(p, 440, 1165):
                w.part = "going"
                s = 20 + 24 * (1 - t)
                w.plate(p, W.unit(q + 0.6 * W.tangent_pair(q)[0] * math.sin(9 * t)), W.unit(c - p0) + UP * 0.3 * math.sin(i), (s, 11, s * 1.5), dom if i % 3 else OVER)
    low = -800.0
    for e, c, dom in ((-1, a, ONE), (1, b, OTHER)):                          # the two of them
        man(w, np.array([430.0 * e, low, -560.0]), UP, np.array([0.8 * e, 0, 0.5]), OVER, 1.75, ((0.6, 1.1), (0.6, 0.9)), part="man")
    for x in range(-4, 5):                                                   # a table in a café, and they had written on it
        for z in range(-4, 5):
            r = math.hypot(x, z)
            if r < 4.4:
                p = np.array([64.0 * x, -640.0, -420 + 64.0 * z])
                if fits(p, 470, 1165):
                    w.part = "table"
                    w.plate(p, UP, X, (60, 18, 60), W.BLUE if r < 3.6 else OVER)
    for m in range(5):
        for i in range(8):
            g = math.tau * i / 8
            w.part = "leg"
            w.plate(np.array([24 * math.cos(g), -676 - 40 * m, -420 + 24 * math.sin(g)]), [math.cos(g), 0, math.sin(g)], UP, (17, 10, 37), W.BLUE if m % 2 else OVER)
    for i in range(46):                                                      # it went round and round, and on to the next line
        t = i / 46
        x = -210 + 420 * ((t * 4) % 1)
        p = np.array([x, -622.0, -570 + 66 * int(t * 4) + 16 * math.sin(i * 1.9)])
        w.part = "sum"
        w.plate(p, UP, [math.cos(i * 1.3), 0, math.sin(i * 1.3)], (9, 9, 30), ONE if int(t * 4) % 2 else OTHER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sum", "man", "ball", "other ball", "going", "first", "table", "leg")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, -60, 0], 122),
    "one": eye([-700, 120, -940], [-560, -60, -200], 92),
    "table": eye([120, -360, -1100], [0, -600, -380], 88),
    "behind": eye([420, 380, 1040], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Whoiswalkingwho", "membrane": "Constellation", "cytoplasm": ("Splinter", "even"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
