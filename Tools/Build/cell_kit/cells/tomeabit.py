"""A block and tackle: two pulleys above the core and two beneath, the rope
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "tomeabit"
SEED = 2351
NAME = "To Me, To You"
DESCRIPTION = "It will not go round the stairs. They have measured the stairs, they have measured the piano, and they have had a sit down and a biscuit and measured the stairs again. So it is going up the outside. The core is hanging between two pairs of wheels, with one rope that goes over, and under, and over, and under, and that is the clever part, he has to pull four feet of rope to lift it one foot but he can do it with one hand and a sandwich in the other. Ride the rope. Over the big wheel at the top, there, and you are going down again. The piano has started to turn. It is playing something, all by itself, very quietly, every time that it bumps. Nobody is to stand underneath. To me. To you. To me a bit."
ORIGIN = {
    "maker": "somebody in Syracuse who said that he could move the world, and was asked to start with a boat",
    "today": "the second floor, with the window taken out",
    "needs": "wheels for a rope to change its mind on, and something that is much too heavy",
}
WHEEL, ROPE, PIANO = (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])
F = W.unit([0.30, 0.0, 0.954])
X = np.cross(UP, F)


def at(x, y, z):
    return X * x + UP * y + F * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def strand(w, pts, r, part, twist=0.55):
    """A rope of three strands, one of them pale."""
    P = np.array(pts, float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(2, int(L[-1] / 40))
    s = np.linspace(0, L[-1], n)
    Q = np.stack([np.interp(s, L, P[:, k]) for k in range(3)], axis=1)
    a = None
    for i in range(n - 1):
        g = W.unit(Q[i + 1] - Q[i])
        a = W.tangent_pair(g)[0] if a is None else W.unit(a - g * float(a @ g))
        b = np.cross(g, a)
        for k in range(3):
            f = math.tau * k / 3 + i * twist
            d = a * math.cos(f) + b * math.sin(f)
            p = Q[i] + d * r
            if ok(p):
                w.part = part
                w.plate(p, d, g + np.cross(g, d) * r * twist / 40, (r * 1.45, r * 0.9, 45), W.BLUE if k == 0 else ROPE)


TOP = [at(-150, 800, 130), at(190, 760, -170)]                               # the wheels, above and below, with their sizes
LOW = [at(-40, -640, 330), at(60, -620, -330)]
R = 215.0


def sheave(w, c, r, axis):
    """A wheel: a grooved rim, a face with round holes, a pin, and the two cheeks that hold it."""
    axis = W.unit(axis)
    u, v = W.tangent_pair(axis)
    for s in (-1, 1):
        m = int(math.tau * r / 60)
        for j in range(m):
            d = u * math.cos(math.tau * j / m) + v * math.sin(math.tau * j / m)
            p = c + d * (r + 12) + axis * s * 42
            if ok(p):
                w.part = "rim"
                w.plate(p, d - axis * s * 0.8, np.cross(axis, d), (46, 14, math.tau * r / m * 0.92), W.BLUE if j % 6 == 0 else WHEEL)
        for q, n in ((r * 0.74, 18), (r * 0.40, 9)):
            for j in range(n):
                if q > r * 0.6 and j % 3 == 0:
                    continue
                d = u * math.cos(math.tau * j / n) + v * math.sin(math.tau * j / n)
                p = c + d * q + axis * s * 30
                if ok(p):
                    w.part = "wheel"
                    w.plate(p, axis * s, d, (math.tau * q / n * 0.86, 13, r * 0.30), WHEEL)


def cheeks(w, c, r, axis, up):
    """The block: a long iron strap on each side of the wheel, with a pin through."""
    axis, up = W.unit(axis), W.unit(up)
    side = np.cross(axis, up)
    for s in (-1, 1):
        for i in range(-4, 5):
            for j in (-1, 0, 1):
                wide = 80 * math.cos(i * 0.26)
                p = c + axis * s * 82 + up * i * 60 + side * j * wide * 0.66
                if ok(p):
                    w.part = "block"
                    w.plate(p, axis * s, up, (wide * 0.60, 15, 56), W.BLUE if abs(i) == 4 else WHEEL if j else PIANO)
        p = c + axis * s * 104
        for j in range(6):
            d = up * math.cos(math.tau * j / 6) + side * math.sin(math.tau * j / 6)
            if ok(p + d * 24):
                w.part = "pin"
                w.plate(p + d * 24, d, axis, (25, 13, 36), ROPE)


def tackle(w):
    ax = W.unit(F * 0.98 + X * 0.2)
    for c, up in ((TOP[0], UP), (TOP[1], UP), (LOW[0], UP), (LOW[1], UP)):
        sheave(w, c, R, ax)
        cheeks(w, c, R, ax, up)
    side = np.cross(UP, ax)

    def over(c, s0, top):
        """Half way round a wheel, over the top or under the bottom."""
        return [c + (side * s0 * math.cos(t) + UP * (1 if top else -1) * math.sin(t)) * (R + 16) for t in np.linspace(0, math.pi, 14)]
    a = over(LOW[0], -1, False)
    b = over(TOP[0], 1, True)
    c = over(LOW[1], -1, False)
    d = over(TOP[1], 1, True)

    def join(p, q):
        out = []
        for t in np.linspace(0, 1, 26)[1:-1]:
            m = p + (q - p) * t
            z = np.linalg.norm(m)
            out.append(m * (505 / z) if z < 505 else m)
        return out
    end = at(-760, -640, 420)
    line = [at(-560, 700, 380)] + join(at(-560, 700, 380), a[0]) + a + join(a[-1], b[0]) + b + join(b[-1], c[0]) + c + join(c[-1], d[0]) + d + join(d[-1], end) + [end]
    strand(w, line, 24, "rope")
    coil = [end + (X * math.cos(t) + F * math.sin(t)) * (90 + 5 * t) + UP * 4 * t for t in np.linspace(0, 17, 70)]
    strand(w, [p for p in coil if ok(p, 470, 1130)], 20, "coil")
    beam = [at(x, 1040 - 0.00012 * x * x, -30) for x in np.linspace(-420, 430, 15)]
    for p in beam:                                                           # the beam that it all hangs from
        for s in (-1, 0, 1):
            q = p + F * s * 62
            if ok(q, 446, 1165):
                w.part = "beam"
                w.plate(q, UP, X, (57, 40, 56), W.BLUE if s else PIANO)


def piano(w):
    """The piano, on its hook, turning: an upright, lid up, eighty odd keys and some of them down."""
    o = at(560, -430, 470)
    g = W.unit(at(0.90, 0.14, 0.34))
    n = W.unit(at(-0.40, 0.10, 0.91))
    n = W.unit(n - g * float(n @ g))
    u = np.cross(n, g)
    u = u if u[1] > 0 else -u
    for i in range(-5, 6):
        for j in range(-3, 4):
            for s in (-1, 1):
                p = o + g * i * 62 + u * j * 66 + n * s * 78
                if ok(p) and not (s > 0 and j == 0):
                    w.part = "piano"
                    w.plate(p, n * s, g, (61, 13, 57), W.BLUE if j == 3 else PIANO)
    for i in range(-16, 17):
        down = (i * 7) % 11 == 0
        p = o + g * i * 20 + n * (118 - (6 if down else 0)) - u * (22 if down else 6)
        if ok(p):
            w.part = "key"
            w.plate(p, u - n * (0.22 if down else 0), n, (17, 12, 72), W.BLUE)
        if i % 7 not in (2, 6):
            q = o + g * (i * 20 + 10) + n * 106 + u * 12
            if ok(q):
                w.part = "key"
                w.plate(q, u, n, (10, 13, 44), PIANO)
    for s in (-1, 1):
        for i in (-1, 1):
            for j in range(3):
                p = o + g * s * 300 + n * i * 60 - u * (240 + 40 * j)
                if ok(p):
                    w.part = "leg"
                    w.plate(p, n, u, (34 - 6 * j, 30 - 6 * j, 38), PIANO)
    top = o + u * 235
    hook = LOW[0] - UP * 330
    hook = hook if ok(hook) else LOW[0] - UP * 290
    for s in (-1, 1):                                                        # the sling
        a = top + g * s * 260
        pts = [a + (hook - a) * t + UP * 30 * math.sin(math.pi * t) for t in np.linspace(0, 1, 22)]
        strand(w, [p for p in pts if ok(p, 470, 1130)], 13, "sling")
    rng = np.random.default_rng(SEED)
    for k in range(7):                                                       # the notes that get out when it bumps
        c = o + n * (190 + 60 * k) + u * (60 + 80 * k) + g * rng.uniform(-200, 200)
        for d in W.fibonacci(8):
            if ok(c + d * 24):
                w.part = "note"
                w.plate(c + d * 24, d, W.tangent_pair(d)[0], (24, 11, 24), PIANO)
        for i in range(3):
            p = c + g * 28 + u * (34 + 40 * i)
            if ok(p):
                w.part = "note"
                w.plate(p, n, u, (12, 12, 38), W.BLUE)


def street(w):
    """The front of the house on one side, with the window out, and the pavement."""
    for i in range(-9, 10):
        for j in range(-9, 11):
            p = at(i * 88 + (44 if j % 2 else 0), j * 62, -640 - 0.00008 * (i * 88) ** 2)
            window = abs(i * 88 - 400) < 190 and 60 < j * 62 < 420 or abs(i * 88 + 420) < 130 and -80 < j * 62 < 300
            if ok(p, 640) and not window:
                w.part = "brick"
                w.plate(p, F, X, (56, 12, 82), W.BLUE if (i * 3 + j * 5) % 7 == 0 else WHEEL)
    for i in range(-8, 9):
        for j in range(-6, 7):
            p = at(i * 96, -905, j * 96 + 120)
            if ok(p, 700):
                w.part = "slab"
                w.plate(p, UP, X, (90, 13, 90), W.BLUE if (i + j) % 2 else PIANO)


def build(w):
    tackle(w)
    piano(w)
    street(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "rope", "key", "piano", "leg", "sling", "rim", "wheel", "pin", "block", "beam", "coil", "note", "brick", "slab")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(-190, 30, 1120), at(30, 30, 0), 118),
    "piano": eye(at(160, -120, 1080), at(500, -380, 460), 96),
    "top": eye(at(-560, 860, 420), at(60, 660, -40), 104),
    "ride": eye(at(-930, -260, 480), at(60, -330, 60), 108),
}
PARTS = {"nucleus": "Stonehead", "membrane": "Windingthemoon", "cytoplasm": ("Spoon", "streams"), "sky": "Wishingwells"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hippo", "Mass", 2), ("Starling", "Space", 4), ("Raccoon", "Time", 3), ("Beetle", "Charge", 4))]
HIVES = []
