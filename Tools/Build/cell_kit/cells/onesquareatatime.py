"""It can work out anything that can be worked out, and it does not know that it can.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onesquareatatime"
SEED = 2800
NAME = "One Square at a Time"
DESCRIPTION = "There is a paper tape, and it goes on for ever, and it is marked off in squares. There is a little machine that sits on it. It can only see the one square. It looks at what is there, and it looks at its list, and the list says rub that out and put this, and move along one, and now you are cross instead of cheerful, so use the other page. That is all it ever does. It has no idea what the sum was. But a young man who was lying in a meadow, having a rest from running, saw that if you gave it enough tape and enough time then it could do any sum that anybody could, and play chess, and answer the telephone. And then he saw that there were some things it could never tell you, and the first of them was whether it was ever going to stop."
SUBJECT = "A Turing machine, Alan Turing, universal computer, infinite paper tape divided in squares with symbols, read write head, table of rules, states, halting problem, computability, decidability, 1936 paper"
ORIGIN = {
    "maker": "somebody lying down in a meadow, who had stopped running for a minute",
    "today": "it is on page four of the list, and it is cross",
    "needs": "more tape",
}
TAPE, MARK, MACHINE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
PITCH, WIDE = 370.0, 150.0
STEP = 0.158                                    # one square


def road(t):
    """Where the tape is, t turns from the square that is being read. It has no ends, so both of them leave."""
    g = -math.pi / 2 + 0.62 + math.tau * t
    y = PITCH * t - 30
    out = max(0.0, abs(t) - 1.42)
    r = math.sqrt(max(0.0, 715.0 ** 2 - (0.62 * y) ** 2)) + 420 * out
    return np.array([math.cos(g) * r, y + math.copysign(120 * out, t), math.sin(g) * r])


def square(i):
    t = i * STEP / math.tau * 0.76
    c, d = road(t), road(t + 0.004) - road(t - 0.004)
    f = W.unit(d)
    o = W.unit(np.array([c[0], 0, c[2]]))
    o = W.unit(o - f * (o @ f))
    return c, f, o, np.cross(f, o), np.linalg.norm(road(t + 0.0095) - road(t - 0.0095))


def sign(w, c, f, o, u, kind):
    """What is written on it: a one, a nought, a cross, or nothing yet."""
    p = c + o * 17
    w.part = "sign"
    if kind == 1:
        for m in (-1, 0, 1):
            w.plate(p + u * 31 * m, o, u, (22, 13, 28), MARK)
    elif kind == 0:
        for k in range(8):
            g = math.tau * k / 8
            d = f * math.cos(g) * 0.72 + u * math.sin(g)
            w.plate(p + d * 41, o, np.cross(o, W.unit(d)), (15, 13, 27), MARK)
    elif kind == 2:
        for e in (-1, 1):
            for m in (-1.35, -0.45, 0.45, 1.35) if e == 1 else (-1.35, 1.35):
                d = W.unit(f * 0.7 * e + u)
                w.plate(p + d * 29 * m, o, d, (17, 13, 24), MARK)


def tape(w):
    rule = 0b0110100110010110
    for i in range(-200, 201):
        c, f, o, u, long = square(i)
        if not fits(c, 520, 1090):
            continue
        for e in (-1, 1):
            w.part = "tape"
            w.plate(c + u * e * WIDE * 0.25, o, u, (long * 0.9, 5, WIDE * 0.47), W.BLUE if i % 2 else TAPE)
            w.part = "hole"
            w.plate(c + u * e * (WIDE * 0.5 + 15), o, f, (17, 9, long * 0.5), TAPE)
        written = i < 34
        if written and i != 0:
            sign(w, c, f, o, u, (bin((i * 7919 + 13) & rule).count("1") + (i % 5 == 0)) % 3)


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


def machine(w):
    """It sits astride the tape on six little legs, and can see one square."""
    c, f, o, u, long = square(0)
    b = c + o * 170
    for a in range(-2, 3):                                                   # its body: a box with nothing much in it
        for m in range(-2, 3):
            for d in (-1, 1):
                w.part = "body"
                w.plate(b + f * 37 * a + u * 37 * m + o * 62 * d, o, u, (34, 14, 34), MACHINE if (a + m) % 2 or d < 0 else W.BLUE)
    for a in range(-2, 3):
        for d in (-1, 0, 1):
            for e in (-1, 1):
                w.part = "body"
                w.plate(b + f * 37 * a + o * 36 * d + u * e * 103, u, f, (32, 14, 34), MACHINE)
    for m in range(-2, 3):
        for d in (-1, 0, 1):
            for e in (-1, 1):
                w.part = "body"
                w.plate(b + u * 37 * m + o * 36 * d + f * e * 103, f, u, (32, 14, 34), MACHINE)
    for a in (-1, 0, 1):                                                     # legs, with feet in the holes
        for e in (-1, 1):
            hip = b + f * 72 * a + u * 112 * e
            knee = b + f * 100 * a + u * 176 * e - o * 30
            foot = c + f * 118 * a + u * 104 * e + o * 26
            w.part = "leg"
            T.limb(w, [hip, knee], 13, MACHINE, 25)
            T.limb(w, [knee, foot], 11, W.BLUE, 25)
    for m in range(4):                                                       # the one eye, that looks at one square
        w.part = "eye"
        n = 8
        for k in range(n):
            g = math.tau * k / n
            d = f * math.cos(g) + u * math.sin(g)
            w.plate(c + o * (92 - 21 * m) + d * (30 + 7 * m), d, o, (24 + 4 * m, 11, 20), MACHINE if m % 2 else W.BLUE)
    lamp = b + u * 128 - f * 62                                              # cross, or cheerful
    for q in W.fibonacci(16):
        w.part = "eye"
        w.plate(lamp + u * 24 + q * 25, q, W.tangent_pair(q)[0], (19, 10, 19), MARK)
    page = b + u * 170 + f * 40                                              # the list, held up where it can see it
    for a in range(-2, 3):
        for m in range(6):
            w.part = "list"
            w.plate(page + f * 31 * a + u * 29 * m - o * 0.03 * (29 * m) ** 1.35, o, u, (28 if m % 2 == 0 or a in (-2, 2) else 21, 11, 26 if m % 2 == 0 else 13), W.BLUE if m % 2 == 0 else TAPE)
    arm = [b + f * 98 + o * 74, b + f * 175 + o * 40 - u * 40, c + f * 150 + o * 70, c + f * 66 + o * 38]  # and the pencil
    w.part = "arm"
    T.limb(w, arm[:3], 12, MACHINE, 25)
    for m in range(4):
        w.part = "arm"
        w.plate(arm[2] + (arm[3] - arm[2]) * (m + 0.5) / 4, o, arm[3] - arm[2], (19 - 4 * m, 19 - 4 * m, 22), MARK)


def meadow(w):
    """The meadow it was thought of in, very small, and him lying down in it."""
    c = np.array([-560.0, -620.0, -470.0])
    u = W.unit(-c)
    a, b = W.tangent_pair(u)
    for i in range(150):
        r, g = 24 * math.sqrt(i + 0.5), i * W.GOLDEN
        d = a * math.cos(g) + b * math.sin(g)
        w.part = "meadow"
        w.plate(c + d * r * 0.9, u, d, (32, 10, 32), W.BLUE if i % 3 else TAPE)
        if i % 4 == 1 and r > 90:
            w.part = "grass"
            for m in range(3):
                w.plate(c + d * r * 0.9 + u * (18 + 22 * m), a, u, (9 - 2 * m, 8, 20), MARK if m == 2 and i % 8 == 1 else TAPE)
    man(w, c + u * 40 - a * 90, a, u, MARK, 1.0, ((-0.4, 0.9), (-0.4, 0.9)), part="man")


def build(w):
    machine(w)
    tape(w)
    meadow(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "man", "arm", "sign", "leg", "body", "list", "tape", "hole", "meadow", "grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 90, -1174], [0, 0, 0], 118),
    "head": eye([720, 330, -980], [330, -30, -760], 88),
    "side": eye([-1120, 160, -200], [0, 0, 0], 112),
    "meadow": eye([-160, -260, -1050], [-540, -600, -470], 84),
}
PARTS = {"nucleus": "Highstriker", "membrane": "Stitches", "cytoplasm": ("Star", "layers"), "sky": "Pencil"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
