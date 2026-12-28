"""He has coloured in both sides, and there is another one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "anothersidetoit"
SEED = 2828
NAME = "It Has Got Another Side and It Is Not the Back"
DESCRIPTION = "You have got a bit of paper folded up with six sides, and you colour in the front, and you colour in the back. That is all there is of it. Now pinch it in at three of the corners, and it opens up from the middle like a flower, and there is another one. Nobody has coloured that. It was not there. You had both sides in your hand. So you colour it in, and pinch it again, and you have lost the blue. It has gone. You will have to go round to find it. A student in America had cut the edge off his paper because it would not go in his folder, and he was playing about with the strip. In a week nobody was doing any work. They made a committee. They had one with forty-eight. A man in a letter said that he had got the end of his tie caught in one, and that they had not been able to find him since."
SUBJECT = "The hexaflexagon, folded paper strip of triangles that flexes to show hidden faces, Arthur Stone, Princeton Flexagon Committee, Feynman, Martin Gardner, trihexaflexagon"
ORIGIN = {
    "maker": "a student whose paper would not go in his folder",
    "today": "it is just opening, and there is another one in there",
    "needs": "somebody to colour it in",
}
FRONT, NEXT, BACK = W.TEAMS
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
F = W.unit(np.array([0.10, 0.20, -1.0]))          # the way it faces
A = W.unit(np.cross(UP, F))
B = np.cross(F, A)


def tri(w, p, q, r, n, dom, line, part, size=47, holes=False):
    """A triangle of paper from p, q and r, with a coloured face and a pale edge."""
    n = W.unit(n)
    long = max(np.linalg.norm(q - p), np.linalg.norm(r - p), np.linalg.norm(r - q))
    m = round(long / size)
    up = W.unit(q - p)
    for i in range(m):
        for j in range(m - i):
            for flip in (0, 1):
                if flip and i + j > m - 2:
                    continue
                u, v = (i + (1 + flip) / 3) / m, (j + (1 + flip) / 3) / m
                c = p + (q - p) * u + (r - p) * v
                side = min(u, v, 1 - u - v) * m
                if not fits(c, 450, 1168):
                    continue
                pale = (i * 2 + j) % 5 == 0 if line == "stripe" else (i % 3 == 1 and j % 3 == 1) if line == "spot" else (i + 2 * j) % 7 == 0
                w.part = part
                w.plate(c, n, up, (size * 0.56, 12, size * 0.56), W.BLUE if side < 0.5 or pale else dom)


def build(w):
    cor = [math.radians(60 * i + 30) for i in range(7)]
    out = lambda g: A * math.cos(g) + B * math.sin(g)
    for i in range(6):
        a, b = cor[i], cor[i + 1]
        mid = (a + b) / 2
        up = i % 2                                                           # it goes in at three corners, and comes up at the other three
        rise = lambda k: 190.0 * (1 if k % 2 else -1)
        pa, pb = out(a) * 1010 + F * rise(i) * 0.75, out(b) * 1010 + F * rise(i + 1) * 0.75
        ia, ib = out(a) * 545 + F * (rise(i) * 1.1 + 60), out(b) * 545 + F * (rise(i + 1) * 1.1 + 60)
        n = np.cross(pb - pa, ia - pa)
        n = n * (1 if n @ F > 0 else -1)
        n = W.unit(n)
        tri(w, pa, pb, ia, n, FRONT, "stripe", "front")                      # what you were looking at
        n2 = np.cross(pb - ia, ib - ia)
        n2 = W.unit(n2 * (1 if n2 @ F > 0 else -1))
        tri(w, ib, ia, pb, n2, FRONT, "stripe", "front")
        tip = out(mid) * 640 + F * 560                                       # what is coming up from the middle
        tri(w, ia + F * 46, ib + F * 46, tip, W.unit(-out(mid) * 0.9 + F * 0.3), NEXT, "spot", "next")
        for m in (1,):                                                       # and what was on the back
            tri(w, pa - F * 74, pb - F * 74, (ia + ib) / 2 - F * 190, -n, BACK, "line", "back")
            tri(w, pb - F * 330 * 0.9, pa - F * 330 * 0.9, out(mid) * 640 - F * 520, W.unit(out(mid) + F * -0.6), BACK, "line", "back")
    c = out(cor[4]) * 760 + F * 330                                          # him, and his tie
    c = np.array([250.0, -700.0, -560.0])
    f = W.unit(np.array([-0.7, 0, -0.7]))
    s = np.cross(UP, f)
    man(w, c, UP, f, NEXT, 1.55, ((0.9, 0.6), (0.9, 0.2)), part="man")
    a = c + (UP * 150 + f * 30) * 1.55
    b = out(cor[4]) * 640 + F * 260
    for i in range(12):
        t = (i + 0.5) / 12
        p = a + (b - a) * t - UP * 60 * math.sin(math.pi * t)
        w.part = "tie"
        w.plate(p, F, b - a - UP * 188 * math.cos(math.pi * t), (15 + 13 * t, 12, np.linalg.norm(b - a) / 12 * 0.95), BACK if i % 3 else W.BLUE)
    rng = np.random.default_rng(39)
    for i in range(44):                                                      # bits he has cut off the edge
        p = W.unit(rng.normal(size=3)) * rng.uniform(620, 1080)
        if p @ F > 380 or p @ F < -420 and False:
            continue
        n = W.unit(rng.normal(size=3))
        w.part = "strip"
        w.plate(p, n, W.tangent_pair(n)[0], (17, 9, 74), W.BLUE if i % 2 else (FRONT, NEXT, BACK)[i // 2 % 3])
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "next", "front", "back", "tie", "strip")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([80, 180, -1165], [0, 0, 0], 118),
    "in": eye([-620, 420, -880], [0, 0, 0], 108),
    "back": eye([-240, 200, 1120], [0, 0, 0], 114),
    "tie": eye([160, -300, -1120], [230, -430, -400], 92),
}
PARTS = {"nucleus": "Puzzlecube", "membrane": "Itgoesonlikethat", "cytoplasm": ("Dart", "even"), "sky": "Patchwork"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
