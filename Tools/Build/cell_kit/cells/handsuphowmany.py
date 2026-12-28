"""Somebody has put their hand up, and it is still up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "handsuphowmany"
SEED = 2898
NAME = "Hands Up Who Was Here"
DESCRIPTION = "You put your hand flat on the wall, and you must keep it still. And somebody else has got a mouthful of red mud and a bone with a hole down it, and they blow. And then you take your hand away. And there it is. It is not your hand, it is where your hand was not coloured in. There are hundreds of them, all over the top of each other, and they are nine thousand years old. They are nearly all of them left hands. So that is because they were holding the bone in the other one. And they are not very big. Some of it was children, and somebody has had to be picked up for that one, look where it is. There is one with six fingers. There are some llamas as well, but anybody can do a llama. Nobody knows what it is for. They have written a lot of books. But if you go in there with a school, and you say nothing at all, then every one of them does the same thing. They go up to it and they hold up their hand. And you have to say to them, do not touch it. And they are not going to touch it. They are only saying it back."
SUBJECT = "Hand stencils, Cueva de las Manos Patagonia, cave painting, negative handprints, blown ochre pigment, rock art"
ORIGIN = {
    "maker": "a mouthful of red mud, a bone, and everybody's left hand",
    "today": "somebody has come in with a lamp, nine thousand years on",
    "needs": "you to put yours up",
}
RED, OCHRE, BLACK = W.TEAMS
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

R = 1062.0


def outline(x, y, k, extra=0):
    """How far a place is from a hand, in the hand's own sizes. Under nought is inside it."""
    best = math.hypot(x / 0.95, (y + 0.12) / 1.05) - 0.36                    # the palm
    fingers = [(-0.27, 0.20, -0.42, 0.98), (-0.09, 0.26, -0.13, 1.16), (0.10, 0.26, 0.15, 1.11), (0.28, 0.18, 0.42, 0.88), (0.30, -0.16, 0.80, 0.26)]
    if extra:
        fingers.append((-0.33, 0.04, -0.72, 0.62))
    for x0, y0, x1, y1 in fingers:
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - x0 - dx * t, y - y0 - dy * t) - 0.092)
    t = max(0.0, min(1.0, (-0.35 - y) / 0.7))
    best = min(best, math.hypot(x, y + 0.35 + 0.7 * t) - 0.24)               # and a bit of arm
    return best


def build(w):
    hands = []                                                               # which way it is, which way up, how big, what colour, how many fingers
    spots = [(0.0, 0.62, 0.05, 330, RED, 0), (-0.72, 0.42, 0.3, 290, OCHRE, 0), (0.70, 0.46, -0.25, 300, BLACK, 0), (-1.30, 0.10, 0.1, 280, RED, 0), (1.28, 0.10, -0.1, 285, OCHRE, 0),
             (-0.62, -0.18, -0.1, 230, BLACK, 0), (0.62, -0.14, 0.15, 240, RED, 1), (-1.92, 0.40, 0.25, 270, BLACK, 0), (1.90, 0.42, -0.2, 265, RED, 0), (0.05, 1.18, 0.4, 250, OCHRE, 0),
             (-1.02, -0.52, 0.2, 170, OCHRE, 0), (1.04, -0.56, -0.1, 165, BLACK, 0), (-1.75, -0.30, 0.0, 200, RED, 0), (1.76, -0.32, 0.0, 200, BLACK, 0), (-1.0, 1.02, -0.4, 230, BLACK, 0), (1.05, 1.04, 0.5, 235, RED, 0)]
    for az, el, turn, k, dom, extra in spots:
        d = np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])
        right = np.array([math.cos(az), 0, -math.sin(az)])
        up = np.cross(d, right)
        up = up if up[1] > 0 else -up
        a = right * math.cos(turn) + up * math.sin(turn)
        b = up * math.cos(turn) - right * math.sin(turn)
        hands.append((d, a, b, k, dom, extra))
    rows = 62
    for i in range(rows):                                                    # the wall
        el = -0.92 + 2.35 * (i + 0.5) / rows
        n = max(6, int(5.0 * math.cos(el) * R / 43))
        for j in range(n):
            az = -2.5 + 5.0 * (j + 0.5 * (i % 2)) / n
            q = np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])
            if q[2] < -0.62:
                continue
            p = q * (R + 26 * math.sin(5 * q[0] + 3 * q[1]) * math.cos(4 * q[2]))
            near, who, inside = 9.0, None, False
            for d, a, b, k, dom, extra in hands:
                if q @ d < 0.7:
                    continue
                v = q * R - d * R
                h = outline((v @ a) / k, (v @ b) / k, k, extra)
                if h < near:
                    near, who = h, dom
            if near < 0:
                continue                                                     # it is where your hand was not coloured in
            blown = near < 0.10 or near < 0.30 and ((i * 7 + j * 13) % 10) / 10 > (near - 0.10) / 0.20
            if not blown and (i * 5 + j * 3) % 11 < 2 and near > 0.3:
                continue
            if fits(p, 700, 1172):
                w.part = "blown" if blown else "wall"
                w.plate(p, -q, np.cross(UP, q), (37, 17 if blown else 13, 41), who if blown else W.BLUE)
    c = np.array([0.0, -560.0, 640.0])                                       # anybody can do a llama
    for i, (az, el, k, dom) in enumerate(((-0.30, -0.62, 1.15, RED), (0.28, -0.60, 1.35, OCHRE), (0.0, 0.10, 1.5, BLACK))):
        d = np.array([math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)])
        beast(w, d * (R - 175) - UP * 70, UP, np.cross(UP, d) * (1 if i != 1 else -1), dom, k, legs=78, neck=(24, 92), ears=24, nose=26, tail=((-18, -4), (-8, -24)), part="llama")
    low = -770.0
    for i in range(420):
        g = i * W.GOLDEN
        r = 830 * math.sqrt((i + 0.5) / 420)
        p = np.array([r * math.sin(g), low - 40 + 18 * math.sin(r * math.sin(g) / 90) * math.cos(r * math.cos(g) / 70), r * math.cos(g)])
        if fits(p, 480, 1165):
            w.part = "floor"
            w.plate(p, UP + 0.2 * np.array([math.sin(i), 0, math.cos(2 * i)]), [math.cos(g), 0, -math.sin(g)], (62, 20, 54), W.BLUE if i % 9 else (RED, OCHRE, BLACK)[i // 9 % 3])
    for x, z, k, dom, arms in ((-430.0, 300.0, 1.7, OCHRE, ((0.2, 1.3), (0.3, 0.1))), (-250.0, 480.0, 1.6, RED, ((0.5, 0.9), (0.5, 0.8))), (420.0, 330.0, 1.05, BLACK, ((0.2, 1.4), (0.2, 0.0))), (560.0, 240.0, 1.0, RED, ((0.2, 1.4), (0.2, 0.1))), (300.0, 440.0, 0.95, OCHRE, ((0.2, 1.4), (0.2, 0.0)))):
        man(w, np.array([x, low, z]), UP, np.array([x * 0.4, 0, 1.0]) * np.array([1.0, 1, 400.0]), dom, k, arms, part="man")
    for m in range(5):                                                       # and a fire, so that they could see
        for i in range(7):
            g = math.tau * i / 7 + 0.5 * m
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = np.array([0.0, low - 5 + 32 * m, 640.0]) + o * (52 - 9 * m)
            if fits(p, 470, 1165):
                w.part = "fire"
                w.plate(p, o, UP * 1.0 - o * 0.4, (23, 11, 36), RED if m % 2 else OCHRE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "fire", "llama", "blown", "wall", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1120], [0, 80, 200], 124),
    "hands": eye([-160, 200, -640], [-420, 460, 900], 96),
    "inside": eye([520, -260, -560], [0, 60, 900], 104),
    "floor": eye([-560, -440, -420], [-200, -640, 480], 92),
}
PARTS = {"nucleus": "Andtheotherseven", "membrane": "Ammonites", "cytoplasm": ("Ash", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
